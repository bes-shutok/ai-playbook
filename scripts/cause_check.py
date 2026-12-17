#!/usr/bin/env python3
"""Cause check helpers for the root-cause skill (agents/skills/root-cause/SKILL.md).

Usage: cause_check.py <command> ...

Commands:
  seen --repo DIR [--until DATE] [--exclude PATH]... PATH...
      Print `seen: N`, the largest number over the given surface paths of backlog
      rows and plans added in the 60 days ending at --until (default: now) whose
      first 12 lines name the path as an exact token, then the matching items.
      Deleted and completed items count. Exit 3 on a git failure or a shallow clone.
  answered --repo DIR PATH
      Exit 0 when an answered question file lists PATH in its `for:` list, else 1.
  held --repo DIR
      Print every path named in the `for:` list of an unanswered question file.
  lint-question FILE
      Check FILE against the Question standard; exit 1 with one line per hard failure,
      and print warning-only `lint-question: warning:` lines (exit 0) for missing, empty,
      misordered, or buried leading `Recommended:` / `Why:` lines.
  add-for FILE PATH
      Add PATH to the `for:` list of FILE and change no other byte. Exit 0 when added or
      already listed; exit 1 with the file unchanged when the header block is not valid;
      exit 3 for a bad PATH (absolute, `..`, space, colon, not `.md` or a folder) or an
      unreadable FILE.
  digest --repo DIR
      Print each unanswered question in the open folder: question line, structured
      `recommended:` and optional `why:` lines (falling back to the first option when no
      leading `Recommended:` line is present), age, `for:` count, then answered residue:
      answered question files still standing in the open folder, then malformed question
      files: top-level `.md` files in the open folder whose front matter is missing or
      unclosed. Last, when a `for:` entry names a plan that was archived by a move (the live
      path is gone and a `completed/` or `rejected/` copy exists), print `stale for: entries: N`
      and one line per entry; no such entries means no such line.
  archive-check --repo DIR --arm completed|superseded|rejected PLAN
      Run before the archive move on the plan PLAN (a direct child `.md` of
      docs/history/plans/ or, for the completed arm after the move, of docs/history/plans/completed/).
      Print one line per problem and exit 1 on any: `archive-check:
      unchecked boxes: N` (completed arm; a box is kept by an `Unchecked-box waiver: <box
      text>; exercised: <tracked repo path or commit>` line), `archive-check: missing
      disposition section` (completed and superseded arms), `archive-check: unclosed code fence`, `archive-check: still listed in
      <question file>`. A bad argument or arm, a non-repo or a failing `git rev-parse` is exit 3; a failing `git ls-files` or commit lookup in the waiver check leaves the waiver unaccepted.
  lean-check --repo DIR --base REF --head REF --plan PATH [--operator-ack]
      Judge a `Resolution: lean` plan against the real diff. PATH is the base-side path.
      With --operator-ack, a matching entry in the operator-owned ack file
      (default ~/.ai-playbook/lean-check-acks.json; AI_PLAYBOOK_LEAN_CHECK_ACK_FILE
      overrides the path for tests) consumes the `net non-test harness lines +N`
      measure up to the entry's max_net_lines, never more than 10, and the gate
      passes printing `lean-check: ack consumed: <plan> net +<N> of <M>` (<M>
      is the effective bound, the entry's max_net_lines capped at 10). An
      entry is keyed by the repository's resolved primary-checkout path joined
      with the plan path (or its rename-resolved head path), shaped
      {"/primary/checkout/docs/history/plans/x.md": {"max_net_lines": 3}}. Any
      other measure still fails, and on a positive net-growth check a missing,
      unreadable, or malformed ack file reads as no qualifying entry (the
      default refusal at exit 1, never the tool-error exit 3); skipped and
      non-growing plans never read the ack file.

Consumers (plan_readiness.py, land_squash.sh, the maintenance survey) call this
script and never parse question files or diffs themselves. The pure helpers
`plan_header`, `parse_triggers` and `in_gate_scope` are the one home of the plan
header and Gate scope grammar.

Outcome contract (scripts/OUTCOME_CONTRACT.md): exit 0 pass, exit 1 fail, exit 3
tool error. Evidence lines come first; the last stdout line is `OUTCOME: <label>`,
which a caller that reads the lines (`held`) must skip.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))

import facts_paths

WINDOW_DAYS = 60
SEEN_THRESHOLD = 3
HEADER_LINES = 12
QUESTIONS_DIR = "docs/history/questions"
ANSWERED_DIR = QUESTIONS_DIR + "/answered"
PLANS_DIR = "docs/history/plans"
README = QUESTIONS_DIR + "/README.md"
SCAN_DIRS = ("docs/history/backlog", "docs/history/plans")
ARCHIVE_DIRS = ("completed", "deferred", "rejected")
PLACEHOLDERS = {"", "~", "null", "none", "tbd", "todo", "n/a"}
SECTIONS = ["Words used", "Options", "What happened", "Why it matters", "What I tried", "Examples"]
MAX_QUESTION_WORDS = 25
LABELS = {0: "pass", 1: "fail", 3: "tool_error"}
IDENTIFIER_RE = re.compile(r"\b[A-Z]{1,3}[0-9]+\b")
OPTION_RE = re.compile(r"^(\d+[.)]|[-*])\s+\S")
REC_LINE_RE = re.compile(r"^Recommended:(.*)$")
WHY_LINE_RE = re.compile(r"^Why:(.*)$")
BURIED_REC_RE = re.compile(r"\bRecommended\*{0,2}:")


class ToolError(Exception):
    """The check could not run reliably (exit 3)."""


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("%s: error: %s\nOUTCOME: tool_error\n" % (self.prog, message))
        raise SystemExit(3)


def _git(repo, *args, ok=(0,)):
    try:
        out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ToolError("git %s failed: %s" % (args[0], exc))
    if out.returncode not in ok:
        raise ToolError("git %s failed: %s" % (args[0], out.stderr.strip() or out.returncode))
    return out.stdout


def _check_repo(repo):
    if not Path(repo).is_dir():
        raise ToolError("repo is not a directory: %s" % repo)
    _git(repo, "rev-parse", "--git-dir")


def _check_complete(repo):
    if _git(repo, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise ToolError("shallow clone: the history is incomplete")


def _read(path) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ToolError("cannot read %s: %s" % (path, exc))


def _norm(path: str) -> str:
    path = path.strip().strip("`'\"")
    return path[2:] if path.startswith("./") else path


# ---------------------------------------------------------------- seen


def parse_until(value: str | None) -> int:
    """Epoch seconds of the window end; a bare date ends at the close of that day (UTC)."""
    if not value:
        return int(datetime.now(timezone.utc).timestamp())
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            moment = datetime.fromisoformat(value + "T23:59:59+00:00")
        else:
            moment = datetime.fromisoformat(value)
            if moment.tzinfo is None:
                moment = moment.replace(tzinfo=timezone.utc)
    except ValueError:
        raise ToolError("unreadable --until value: %r" % value)
    return int(moment.timestamp())


def _added_items(repo):
    """Yield (commit epoch, path, first header lines) for each file a commit added."""
    log = _git(
        repo, "-c", "core.quotePath=false", "log", "--no-color", "-M", "--diff-filter=A", "-p",
        "--format=@@COMMIT %H %ct", "--", *SCAN_DIRS,
    )
    ts, path, header, in_hunk = 0, None, None, False
    items = []

    def flush():
        if path is not None:
            items.append((ts, path, header or []))

    for line in log.splitlines():
        if in_hunk and (line.startswith("+") or line.startswith(("\\", " "))):
            if line.startswith("+") and len(header) < HEADER_LINES:
                header.append(line[1:])
            continue
        if line.startswith("@@COMMIT "):
            flush()
            ts, path, header, in_hunk = int(line.split()[2]), None, None, False
        elif line.startswith("diff --git "):
            flush()
            path, header, in_hunk = None, None, False
        elif not in_hunk and line.startswith("+++ b/"):
            path = line[6:]
        elif line.startswith("@@ ") and path is not None and header is None:
            header, in_hunk = [], True
    flush()
    return items


def _token_re(path: str):
    return re.compile(r"(?<![\w./-])" + re.escape(path) + r"(?![\w-]|\.\w)")


def _archive_free(path: str) -> str:
    return "/".join(p for p in path.split("/") if p not in ARCHIVE_DIRS)


def seen_count(repo, paths, until=None, exclude=()):
    """Return (largest per-path count, [(surface, item path)]) over the 60-day window."""
    _check_repo(repo)
    _check_complete(repo)
    if not _git(repo, "rev-parse", "--verify", "-q", "HEAD^{commit}", ok=(0, 1)).strip():
        return 0, []
    end = parse_until(until)
    start = end - WINDOW_DAYS * 86400
    skip = {_archive_free(_norm(p)) for p in exclude}
    patterns = [(_norm(p), _token_re(_norm(p))) for p in paths]
    hits = {surface: [] for surface, _ in patterns}
    seen_items = set()
    for ts, item, header in _added_items(repo):
        bare = _archive_free(item)
        if not start < ts <= end or item in seen_items or any(bare == k or bare.startswith(k + "/") for k in skip):
            continue
        seen_items.add(item)
        text = "\n".join(header)
        for surface, pattern in patterns:
            if pattern.search(text):
                hits[surface].append(item)
    best = max((len(v) for v in hits.values()), default=0)
    return best, [(s, i) for s, v in hits.items() for i in v]


def cmd_seen(args):
    count, matches = seen_count(args.repo, args.paths, args.until, args.exclude)
    print("seen: %d" % count)
    for surface, item in matches:
        print("match: %s %s" % (surface, item))
    return 0


# ---------------------------------------------------------------- question files


def parse_front_matter(text: str):
    """A small YAML subset: scalar keys, one block list (`for:`), one double-quoted `answer:`."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return None
    blocks = []
    for ln in lines[1:end]:
        m = re.match(r"^([A-Za-z_][\w-]*):(?:[ \t]+(.*))?$", ln)
        if m:
            blocks.append([m.group(1), (m.group(2) or "").strip(), []])
        elif blocks:
            blocks[-1][2].append(ln)
    data = {"for": [], "answer": None, "asked": ""}
    for key, first, rest in blocks:
        if key == "for":
            if first.startswith("["):
                data["for"] = [_norm(p) for p in first.strip("[]").split(",") if p.strip()]
            else:
                data["for"] = [_norm(m.group(1)) for r in rest if (m := re.match(r"^\s+-\s+(.*\S)\s*$", r))]
        elif key == "asked":
            data["asked"] = first
        elif key == "answer":
            data["answer"] = _quoted(" ".join([first] + [r.strip() for r in rest]).strip())
    return data


def _quoted(text: str):
    """The content of one double-quoted scalar, or None when the value is not one."""
    if not text.startswith('"'):
        return None
    out, i = [], 1
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            out.append(text[i + 1])
            i += 2
            continue
        if ch == '"':
            return "".join(out)
        out.append(ch)
        i += 1
    return None


def is_answered(data) -> bool:
    answer = data.get("answer")
    return answer is not None and answer.strip().lower() not in PLACEHOLDERS


def answered_dir(repo) -> str:
    """The repo-relative answered folder: the optional `questions_answered_dir` facts key,
    else the built-in default; a missing key or file takes the default with no error.
    A key value that escapes the repo, names the open folder, or does not resolve to an
    existing directory is ignored (default governs)."""
    raw = facts_paths.resolve_toml_key_raw(Path(repo), "questions_answered_dir")
    if raw:
        resolved = (Path(repo) / _norm(raw)).resolve()
        repo_root = Path(repo).resolve()
        if (
            repo_root in resolved.parents
            and resolved != (repo_root / QUESTIONS_DIR).resolve()
            and resolved.is_dir()
        ):
            return resolved.relative_to(repo_root).as_posix()
    return ANSWERED_DIR


def _scan_folder(repo, folder):
    """[(repo-relative path, front matter, text)] for every top-level `.md` file in
    `folder` except `README.md`; a file with missing or unclosed front matter comes
    back with `None` data instead of being dropped, and non-regular files (for
    example a directory named `*.md`) are skipped."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    out = []
    for path in sorted(folder.glob("*.md")):
        if path.name == "README.md" or not path.is_file():
            continue
        text = _read(path)
        out.append((path.relative_to(Path(repo)).as_posix(), parse_front_matter(text), text))
    return out


def question_files(repo):
    """[(repo-relative path, front matter, text)] for every parsed question file in the
    open folder and the answered folder (malformed files are excluded)."""
    open_dir = Path(repo) / QUESTIONS_DIR
    answered = Path(repo) / answered_dir(repo)
    folders = [open_dir]
    if answered.is_dir() and answered != open_dir:
        folders.append(answered)
    out = [entry for folder in folders for entry in _scan_folder(repo, folder) if entry[1] is not None]
    out.sort(key=lambda item: item[0])
    return out


def answered(repo, path: str) -> bool:
    _check_repo(repo)
    target = _norm(path)
    return any(target in d["for"] and is_answered(d) for _, d, _ in question_files(repo))


def held_paths(repo):
    _check_repo(repo)
    return sorted({p for _, d, _ in question_files(repo) if not is_answered(d) for p in d["for"]})


def cmd_answered(args):
    yes = answered(args.repo, args.path)
    print("answered: %s" % ("yes" if yes else "no"))
    return 0 if yes else 1


def cmd_held(args):
    for path in held_paths(args.repo):
        print(path)
    return 0


def _body(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            lines = lines[end + 1 :]
    return "\n".join(lines)


def _sections(body: str):
    """(question line or None, [(heading, [body lines])]) from `# Question:` and `## ` headings."""
    question, sections = None, []
    fenced = False
    for ln in body.splitlines():
        if ln.startswith("```"):
            fenced = not fenced
        if not fenced and question is None and ln.startswith("# Question:"):
            question = ln[len("# Question:") :].strip()
        elif not fenced and ln.startswith("## "):
            sections.append((ln[3:].strip(), []))
        elif sections:
            sections[-1][1].append(ln)
    return question, sections


def _options(lines):
    return [ln for ln in lines if OPTION_RE.match(ln)]


def _recommendation(option_lines):
    """Parse leading `Recommended:` / `Why:` lines before option 1 and buried labels after."""
    first_opt = next((i for i, ln in enumerate(option_lines) if OPTION_RE.match(ln)), len(option_lines))
    rec_idx, rec_val = None, ""
    why_idx, why_val = None, ""
    for i, ln in enumerate(option_lines[:first_opt]):
        if rec_idx is None and (m := REC_LINE_RE.match(ln)):
            rec_idx, rec_val = i, m.group(1).strip()
        elif why_idx is None and (m := WHY_LINE_RE.match(ln)):
            why_idx, why_val = i, m.group(1).strip()
    buried = any(BURIED_REC_RE.search(ln) for ln in option_lines[first_opt:])
    return {
        "rec_idx": rec_idx,
        "rec": rec_val,
        "why_idx": why_idx,
        "why": why_val,
        "buried": buried,
    }


def _labels(lines):
    labels = []
    for ln in lines:
        m = re.match(r"^\s*[-*]\s+(?:\*\*(.+?)\*\*|([^:]+):)", ln)
        if m:
            labels.append((m.group(1) or m.group(2)).replace("`", "").strip().lower())
    return labels


def _defined(term: str, labels) -> bool:
    t = term.replace("`", "").strip().lower()
    return any(t in label or (len(label) > 2 and label in t) for label in labels)


def _lint_question(text: str) -> tuple[list[str], list[str]]:
    body = _body(text)
    question, sections = _sections(body)
    problems, warnings = [], []
    names = [name for name, _ in sections]
    last = -1
    for name in SECTIONS:
        if name not in names:
            problems.append("missing section: %s" % name)
        elif names.index(name) < last:
            problems.append("section out of order: %s" % name)
        else:
            last = names.index(name)
    if question is None:
        problems.append("missing the `# Question:` line")
    else:
        words = len(question.split())
        if words > MAX_QUESTION_WORDS:
            problems.append("question line has %d words (limit %d)" % (words, MAX_QUESTION_WORDS))
        for ident in sorted(set(IDENTIFIER_RE.findall(question))):
            problems.append("identifier %s in the question line" % ident)
    by_name = dict(sections)
    if "Options" in by_name:
        option_lines = by_name["Options"]
        options = _options(option_lines)
        if not 2 <= len(options) <= 3:
            problems.append("%d option%s (need 2 or 3)" % (len(options), "" if len(options) == 1 else "s"))
        for ident in sorted(set(IDENTIFIER_RE.findall("\n".join(option_lines)))):
            problems.append("identifier %s in an option" % ident)
        rec = _recommendation(option_lines)
        if rec["rec_idx"] is None:
            if rec["buried"]:
                warnings.append("Recommended: is buried inside options; place it before option 1")
            else:
                warnings.append("missing leading Recommended: line before options")
        elif not rec["rec"]:
            warnings.append("leading Recommended: line is empty")
        if rec["why_idx"] is None:
            warnings.append("missing leading Why: line before options")
        elif not rec["why"]:
            warnings.append("leading Why: line is empty")
        if rec["rec_idx"] is not None and rec["why_idx"] is not None and rec["why_idx"] < rec["rec_idx"]:
            warnings.append("leading Recommended: line must precede Why: before options")
    labels = _labels(by_name.get("Words used", []))
    scan_lines, fenced = [], False
    in_words = False
    for ln in body.splitlines():
        if ln.startswith("```"):
            fenced = not fenced
        if not fenced and ln.strip() == "## Words used":
            in_words = True
            continue
        if in_words:
            if not fenced and ln.startswith("## "):
                in_words = False
            else:
                continue
        if not fenced:
            scan_lines.append(ln)
    scan = "\n".join(scan_lines)
    for term in sorted(set(re.findall(r"`([^`\n]+)`", scan)) | set(IDENTIFIER_RE.findall(scan))):
        if not _defined(term, labels):
            problems.append("term without a `Words used` entry: %s" % term)
    return problems, warnings


def lint_question_text(text: str) -> list[str]:
    return _lint_question(text)[0]


def cmd_lint_question(args):
    try:
        text = Path(args.file).read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolError("cannot read %s: %s" % (args.file, exc))
    problems, warnings = _lint_question(text)
    for problem in problems:
        print("lint-question: %s" % problem)
    for warning in warnings:
        print("lint-question: warning: %s" % warning)
    return 1 if problems else 0


ADD_FOR_KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):(?:[ \t]+(.*))?$")
ADD_FOR_ENTRY_RE = re.compile(r"^  - ([^\s:]+)$")
ADD_FOR_ANSWER_RE = re.compile(r'^"((?:[^"\\]|\\.)*)"$')


def _strict_header(text: str):
    """The header block under the question-file Terms, or (None, refusal reason)."""
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None, "no opening --- fence"
    end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end is None:
        return None, "no closing --- fence"
    counts, entries, answer, open_list = {}, [], None, False
    for_index = last_index = None
    for i in range(1, end):
        ln = lines[i]
        m = ADD_FOR_KEY_RE.match(ln)
        if m:
            key, value = m.group(1), (m.group(2) or "").strip()
            counts[key] = counts.get(key, 0) + 1
            open_list = key == "for" and value == ""
            if key == "for":
                if value not in ("", "[]"):
                    return None, "for: is neither [] nor a block list"
                for_index = last_index = i
            if key == "answer":
                am = ADD_FOR_ANSWER_RE.match(value)
                if am is None:
                    return None, "answer: is not one double-quoted string"
                answer = am.group(1)
            continue
        em = ADD_FOR_ENTRY_RE.match(ln)
        if em is None or not open_list:
            return None, "unexpected header line: %r" % ln
        entries.append(em.group(1))
        last_index = i
    if counts.get("answer") != 1 or answer is None:
        return None, "need exactly one answer: key"
    if counts.get("for") != 1:
        return None, "need exactly one for: key"
    return {"answer": answer, "for": entries, "for_index": for_index, "last_index": last_index}, None


def _add_for_path(raw: str) -> str:
    path = raw[2:] if raw.startswith("./") else raw
    if (
        not path
        or path.startswith("/")
        or ".." in path.split("/")
        or re.search(r"[\s:]", path)
        or not (path.endswith(".md") or path.endswith("/"))
    ):
        raise ToolError("add-for: %r is not a repo-relative .md or folder path" % raw)
    return path


def _replace_file(path: Path, text: str):
    mode = path.stat().st_mode & 0o777
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix="." + path.name + ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def cmd_add_for(args):
    new = _add_for_path(args.path)
    try:
        text = Path(args.file).read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolError("cannot read %s: %s" % (args.file, exc))
    head, problem = _strict_header(text)
    if problem:
        print("add-for: %s refused, %s; file unchanged" % (args.file, problem))
        return 1
    if new in head["for"]:
        print("add-for: %s already lists %s" % (args.file, new))
        return 0
    lines = text.splitlines(keepends=True)
    if head["for"]:
        lines.insert(head["last_index"] + 1, "  - %s\n" % new)
    else:
        lines[head["for_index"]] = "for:\n"
        lines.insert(head["for_index"] + 1, "  - %s\n" % new)
    updated = "".join(lines)
    check, problem = _strict_header(updated)
    if problem or check["answer"] != head["answer"] or check["for"] != head["for"] + [new]:
        raise ToolError("add-for: read-back of %s did not match; file unchanged" % args.file)
    _replace_file(Path(args.file), updated)
    print("add-for: added %s to %s" % (new, args.file))
    return 0


def cmd_digest(args):
    _check_repo(args.repo)
    answered_rel = answered_dir(args.repo)
    scanned = _scan_folder(args.repo, Path(args.repo) / QUESTIONS_DIR)
    malformed = [p for p, d, _ in scanned if d is None]
    standing = [
        (p, d, t)
        for p, d, t in scanned
        if d is not None and PurePosixPath(p).parent.as_posix() != answered_rel
    ]
    residue = [p for p, d, _ in standing if is_answered(d)]
    open_files = [(p, d, t) for p, d, t in standing if not is_answered(d)]
    if not open_files:
        print("digest: no open questions")
    for path, data, text in open_files:
        question, sections = _sections(_body(text))
        option_lines = dict(sections).get("Options", [])
        options = _options(option_lines)
        rec = _recommendation(option_lines)
        try:
            age = "%d days" % (date.today() - date.fromisoformat(data["asked"])).days
        except ValueError:
            age = "unknown"
        print("%s: %s" % (path, question or "(no question line)"))
        if rec["rec"]:
            print("  recommended: %s" % rec["rec"][:200])
            if rec["why"]:
                print("  why: %s" % rec["why"][:200])
        else:
            print("  recommended: %s" % (re.sub(r"^(\d+[.)]|[-*])\s+", "", options[0])[:200] if options else "(none)"))
        print("  age: %s; for: %d" % (age, len(data["for"])))
    if residue:
        print("answered residue: %d" % len(residue))
        for path in residue:
            print("  %s" % path)
    if malformed:
        print("malformed question files: %d" % len(malformed))
        for path in sorted(malformed):
            print("  %s" % path)
    stale = _stale_entries(args.repo)
    if stale:
        print("stale for: entries: %d" % len(stale))
        for qfile, entry in stale:
            print("  %s: %s" % (qfile, entry))
    return 0


def _stale_entries(repo):
    """[(question file, entry)] for every `for:` entry naming a plan archived by a move: the
    live path is gone and a `completed/` or `rejected/` copy exists."""
    out = []
    for qfile, data, _ in question_files(repo):
        for entry in data["for"]:
            m = re.fullmatch(re.escape(PLANS_DIR) + r"/([^/]+\.md)", entry)
            if m and not (Path(repo) / entry).exists():
                if any((Path(repo) / PLANS_DIR / arm / m.group(1)).exists() for arm in ("completed", "rejected")):
                    out.append((qfile, entry))
    return out


# ---------------------------------------------------------------- archive-check

ARMS = ("completed", "superseded", "rejected")
WAIVER_MARK = "Unchecked-box waiver:"
BOX_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\[ \]\s*(.*)$")
CLASS_TAG_RE = re.compile(r"\s*\[class:[^\]]*\]\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
DISPOSITION_RE = re.compile(r"^##\s+Disposition\b")
DISPOSITION_QUESTION_RE = re.compile(r"^##\s+Disposition of question file\s*$")
TOP_KEY_RE = re.compile(r"^[A-Za-z_][\w-]*:")
MIN_PREFIX = 12
FOR_REGION_LINES = 60


def _plan_argument(repo, arg, arm):
    """The repo-relative posix path of the plan `arg`, or a ToolError naming the cause. A direct child of `completed/` is accepted for the completed arm only."""
    root = Path(repo).resolve()
    path = (Path(arg) if os.path.isabs(arg) else root / arg).resolve()
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        raise ToolError("plan is outside the repo: %s" % arg)
    if not path.is_file():
        raise ToolError("plan file is missing: %s" % rel)
    if path.suffix != ".md":
        raise ToolError("plan is not a .md file: %s" % rel)
    allowed = [PLANS_DIR] + (["%s/completed" % PLANS_DIR] if arm == "completed" else [])
    if PurePosixPath(rel).parent.as_posix() not in allowed:
        raise ToolError("plan is not a direct child of %s (archived or deferred path?): %s" % (PLANS_DIR, rel))
    return rel


def _plain_git(repo, *args):
    """Like `_git`, but strips GIT_DIR, GIT_WORK_TREE and GIT_INDEX_FILE from the environment and returns (returncode, stdout) instead of raising."""
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    try:
        out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=120, env=env)
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return out.returncode, out.stdout


def _plan_lines(text):
    """([(line, in_fence, in_disposition_section)] for each line of a plan, True when a code fence is left open)."""
    out, fence, disposition = [], None, False
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            out.append((line, True, disposition))
        elif m:
            fence = m.group(1)
            out.append((line, True, disposition))
        else:
            if re.match(r"^#{1,2}\s", line):
                disposition = bool(DISPOSITION_RE.match(line))
            out.append((line, False, disposition))
    return out, fence is not None


def _where_ok(repo, where, tracked):
    """True when a waiver's where-field is a tracked repo path or a resolvable commit id."""
    if re.fullmatch(r"[0-9a-f]{7,40}", where):
        return _plain_git(repo, "rev-parse", "--verify", "--quiet", where + "^{commit}")[0] == 0
    if where.startswith(("-", "/")) or ".." in PurePosixPath(where).parts:
        return False
    return where in tracked()


def _unwaived_boxes(repo, lines):
    boxes = [
        CLASS_TAG_RE.sub("", m.group(1)).strip()
        for line, fenced, disposition in lines
        if not fenced and not disposition and (m := BOX_RE.match(line))
    ]
    cache = []

    def tracked():
        if not cache:
            code, out = _plain_git(repo, "ls-files", "-z")
            cache.append(set(out.split("\0")) if code == 0 else set())
        return cache[0]

    for line, fenced, _ in lines:
        if fenced or not line.startswith(WAIVER_MARK):
            continue
        start, sep, where = line[len(WAIVER_MARK):].partition("; exercised:")
        start, where = start.strip(), where.strip()
        if not sep or not start or not where or not _where_ok(repo, where, tracked):
            continue
        if start in boxes:
            boxes.remove(start)
        elif len(start) >= MIN_PREFIX:
            hits = [b for b in boxes if b.startswith(start)]
            if len(hits) == 1:
                boxes.remove(hits[0])
    return len(boxes)


def _for_region(text):
    """The `for:` line and its continuation lines of the front matter block (the first
    FOR_REGION_LINES lines when the block never closes)."""
    lines = text.splitlines()
    closed = lines and lines[0].strip() == "---"
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None) if closed else None
    out, inside = [], False
    for ln in lines[1:end] if end is not None else lines[:FOR_REGION_LINES]:
        if ln.startswith("for:"):
            inside = True
        elif TOP_KEY_RE.match(ln):
            inside = False
        if inside:
            out.append(ln)
    return "\n".join(out)


def _listing_files(repo, rel):
    """Question files (open and answered, malformed ones included) whose `for:` region names
    the plan's live, `completed/` or `rejected/` path. The folder list repeats `question_files`;
    change both together."""
    name = PurePosixPath(rel).name
    forms = ["%s/%s" % (PLANS_DIR, name)] + ["%s/%s/%s" % (PLANS_DIR, arm, name) for arm in ("completed", "rejected")]
    pattern = re.compile("|".join(r"(?<![\w/.-])(?:\./)?%s(?![\w/-]|\.\w)" % re.escape(f) for f in forms))
    open_dir = Path(repo) / QUESTIONS_DIR
    answered = Path(repo) / answered_dir(repo)
    folders = [open_dir] + ([answered] if answered.is_dir() and answered != open_dir else [])
    return sorted(
        qfile for folder in folders for qfile, _, text in _scan_folder(repo, folder) if pattern.search(_for_region(text))
    )


def cmd_archive_check(args):
    if args.arm not in ARMS:
        raise ToolError("unknown --arm %r (expected one of %s)" % (args.arm, ", ".join(ARMS)))
    _check_repo(args.repo)
    rel = _plan_argument(args.repo, args.plan, args.arm)
    lines, open_fence = _plan_lines(_read(Path(args.repo) / rel))
    problems = ["unclosed code fence"] if open_fence else []
    if args.arm == "completed":
        left = _unwaived_boxes(args.repo, lines)
        if left:
            problems.append("unchecked boxes: %d" % left)
    if args.arm != "rejected" and not any(DISPOSITION_QUESTION_RE.match(ln) for ln, fenced, _ in lines if not fenced):
        problems.append("missing disposition section")
    problems += ["still listed in %s" % q for q in _listing_files(args.repo, rel)]
    for problem in problems:
        print("archive-check: %s" % problem)
    return 1 if problems else 0


# ---------------------------------------------------------------- plan header and Gate scope


def plan_header(text: str):
    """`Key: value` lines before the first `## ` heading."""
    header = {}
    for ln in text.splitlines():
        if ln.startswith("## "):
            break
        m = re.match(r"^([A-Z][A-Za-z ]*?):\s*(.*\S)?\s*$", ln)
        if m and m.group(1) not in header:
            header[m.group(1)] = (m.group(2) or "").strip()
    return header


def parse_triggers(value: str):
    """{'T1': 'yes'|'no', ...} when all four triggers are present once, else None."""
    found = re.findall(r"(?:^|,)\s*(T[1-4])\s+(yes|no)\b", value or "")
    keys = [k for k, _ in found]
    return dict(found) if sorted(keys) == ["T1", "T2", "T3", "T4"] else None


def readme_enabled(readme_text: str | None):
    m = re.search(r"^\s*enabled:\s*(\d{4}-\d{2}-\d{2})", readme_text or "", re.MULTILINE)
    return date.fromisoformat(m.group(1)) if m else None


def in_gate_scope(rel_path: str, header, first_commit: date, readme_text: str | None) -> bool:
    """Gate scope: the README exists, the plan is top-level, and the plan was first
    committed on or after the README's `enabled:` date or carries a `Triggers:` line."""
    if readme_text is None:
        return False
    if any(part in ARCHIVE_DIRS for part in PurePosixPath(rel_path).parts[:-1]):
        return False
    enabled = readme_enabled(readme_text)
    return "Triggers" in header or (enabled is not None and first_commit >= enabled)


def _pathlike(token: str) -> bool:
    return bool(re.fullmatch(r"[\w.\-/]+", token)) and ("/" in token or bool(re.search(r"\.\w+$", token)))


def plan_surfaces(header, text: str):
    """The `Surface:` paths plus every backticked path in the tasks' `Files:` lines."""
    surfaces = {t for t in (_norm(x) for x in re.split(r"[,\s]+", header.get("Surface", ""))) if _pathlike(t)}
    in_files = False
    for ln in text.splitlines():
        if re.match(r"^\s*\*{0,2}Files:\*{0,2}", ln):
            in_files = True
        elif not ln.strip():
            in_files = False
        if in_files:
            surfaces.update(t for t in re.findall(r"`([^`\s]+)`", ln) if _pathlike(t))
    return surfaces


# ---------------------------------------------------------------- lean-check


def _is_test(path: str) -> bool:
    name = PurePosixPath(path).name
    return bool(
        re.fullmatch(r"test_.*\.py", name) or re.fullmatch(r".*_test\..*", name) or re.fullmatch(r".*\.test\..*", name)
        or "tests" in PurePosixPath(path).parts[:-1]
    )


def _is_harness(path: str) -> bool:
    return (path.startswith(("agents/", "scripts/")) or path == "AGENTS.md") and not _is_test(path)


def _diff_entries(repo, base, head):
    """[(status, old, new, added, removed)] for `git diff -M base head`."""
    names = _git(repo, "diff", "-M", "--name-status", "-z", base, head).split("\0")
    entries, i = [], 0
    while i < len(names) and names[i]:
        status = names[i]
        if status[0] in "RC":
            entries.append([status[0], names[i + 1], names[i + 2], 0, 0])
            i += 3
        else:
            entries.append([status[0], names[i + 1], names[i + 1], 0, 0])
            i += 2
    stats = _git(repo, "diff", "-M", "--numstat", "-z", base, head).split("\0")
    counts, i = {}, 0
    while i < len(stats) and stats[i]:
        add, rem, path = stats[i].split("\t", 2)
        if path == "":
            path, i = stats[i + 2], i + 2
        counts[path] = (0 if add == "-" else int(add), 0 if rem == "-" else int(rem))
        i += 1
    for entry in entries:
        entry[3], entry[4] = counts.get(entry[2], (0, 0))
    return [tuple(e) for e in entries]


def first_commit(repo, ref, path):
    """The committer time of the commit that first added `path` (None when no commit did).

    A plan keeps its first commit date when it moves between the plans folder and its
    `completed/`, `deferred/` and `rejected/` archives: the file name is looked up in each place.
    No similarity-based rename following is used, because it would date a new plan from an
    older plan with similar text."""
    _check_complete(repo)
    if not _git(repo, "rev-parse", "--verify", "-q", ref + "^{commit}", ok=(0, 1)).strip():
        return None
    posix = PurePosixPath(_archive_free(path))
    places = [str(posix)] + [str(posix.parent / folder / posix.name) for folder in ARCHIVE_DIRS]
    out = _git(repo, "log", ref, "-M", "--diff-filter=A", "--format=%cI", "--", *places).split()
    return min(datetime.fromisoformat(v) for v in out) if out else None


def _first_commit_date(repo, head, path) -> date:
    moment = first_commit(repo, head, path)
    return moment.date() if moment else date.today()


def git_toplevel(directory):
    """The git top level that contains `directory`, or None."""
    try:
        out = subprocess.run(["git", "-C", str(directory), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=30,
                             env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.SubprocessError) as exc:
        raise ToolError("git failed: %s" % exc)
    if out.returncode == 0 and out.stdout.strip():
        return Path(out.stdout.strip()).resolve()
    if "not a git repository" in out.stderr:
        return None
    raise ToolError("git rev-parse failed: %s" % out.stderr.strip())


def evidence_problem(repo, value: str):
    """None when every `Cause evidence:` token is an existing repo path (`path:line` allowed)
    or a commit that resolves; else the first token that does not."""
    for token in re.split(r"[,\s]+", value.replace("`", "").strip()):
        if not token:
            continue
        if re.fullmatch(r"[0-9a-f]{7,40}", token):
            found = subprocess.run(["git", "-C", str(repo), "cat-file", "-e", token + "^{commit}"],
                                   capture_output=True).returncode == 0
        else:
            target = (Path(repo) / re.sub(r":\d+(-\d+)?$", "", token)).resolve()
            found = target != Path(repo).resolve() and target.is_relative_to(Path(repo).resolve()) and target.exists()
        if not found:
            return token
    return None


def decision_problem(repo, plan_rel: str, decision: str):
    """None when the named question file (or its answered/ relocation) exists, lists the plan,
    and is answered; else the reason. The exact path takes precedence over the relocated copy."""
    decision = _norm(decision)
    path = (Path(repo) / decision).resolve()
    if not path.is_relative_to((Path(repo) / QUESTIONS_DIR).resolve()):
        return "question file %s is not under %s" % (decision, QUESTIONS_DIR)
    if not path.is_file():
        path = (Path(repo) / answered_dir(repo) / Path(decision).name).resolve()
    if not path.is_file():
        return "question file %s does not exist" % decision
    data = parse_front_matter(_read(path)) or {"for": [], "answer": None}
    if plan_rel not in data["for"]:
        return "%s does not list %s in its for: list" % (decision, plan_rel)
    if not is_answered(data):
        return "%s has no operator answer yet" % decision
    return None


LEAN_CHECK_ACK_FILE = Path("~/.ai-playbook/lean-check-acks.json").expanduser()
LEAN_CHECK_ACK_ENV = "AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"
LEAN_CHECK_ACK_CEILING = 10
NET_MEASURE_RE = re.compile(r"net non-test harness lines \+(\d+)\Z")


def repo_root_of_record(repo):
    """The repository's stable common root (the primary checkout, the root
    land_squash.sh resolves as PRIMARY): the parent of git's common dir, never
    a branch-worktree or temporary-worktree path handed as --repo."""
    raw = _git(repo, "rev-parse", "--git-common-dir").strip()
    common = Path(raw)
    if not common.is_absolute():
        common = Path(repo) / common
    return common.resolve().parent


def lean_check_ack_file():
    override = os.environ.get(LEAN_CHECK_ACK_ENV)
    return Path(override).expanduser() if override is not None else LEAN_CHECK_ACK_FILE


def lean_check_ack_bound(repo, plan, head_path):
    """The net-line bound an operator ack grants for this plan in this repository,
    or None when nothing qualifies. Reads the operator-owned ack file (the gate
    never writes it) and fails closed: a missing, unreadable, or malformed file,
    a non-object document, and a malformed entry all read as no qualifying entry.
    The key is the repository root of record joined with the plan path or its
    rename-resolved head path; the returned bound never exceeds the hard ceiling."""
    try:
        data = json.loads(lean_check_ack_file().read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    root = repo_root_of_record(repo)
    for rel in dict.fromkeys((plan, head_path)):
        entry = data.get(str(root / rel))
        bound = entry.get("max_net_lines") if isinstance(entry, dict) else None
        if isinstance(bound, int) and not isinstance(bound, bool) and bound > 0:
            return min(bound, LEAN_CHECK_ACK_CEILING)
    return None


def lean_check(repo, base, head, plan, operator_ack=False):
    """Return (messages, skipped_reason, ack_consumed). Messages are failing
    measures; ack_consumed is (net, bound) when the operator ack consumed the
    net-growth measure."""
    _check_repo(repo)
    plan = _norm(plan)
    for ref in (base, head):
        _git(repo, "rev-parse", "--verify", ref + "^{commit}")
    entries = _diff_entries(repo, base, head)
    head_path, deleted = plan, False
    for status, old, new, _, _ in entries:
        if status == "R" and old == plan:
            head_path = new
        elif status == "D" and old == plan:
            deleted = True
    text = _git(repo, "show", "%s:%s" % (base, plan)) if deleted else _git(repo, "show", "%s:%s" % (head, head_path))
    header = plan_header(text)
    has_readme = bool(_git(repo, "ls-tree", "--name-only", head, README).strip())
    readme = _git(repo, "show", "%s:%s" % (head, README)) if has_readme else None
    if not in_gate_scope(plan, header, _first_commit_date(repo, head, plan), readme):
        return [], "out of Gate scope", None
    triggers = parse_triggers(header.get("Triggers", ""))
    if not triggers or "yes" not in triggers.values():
        return [], "no trigger", None
    if header.get("Resolution", "").split(" ")[0] != "lean":
        return [], "not Resolution: lean", None
    surfaces = plan_surfaces(header, text)

    def covered(path):
        return path in surfaces or any(s.endswith("/") and path.startswith(s) for s in surfaces)

    messages, net = [], 0
    for status, old, new, added, removed in entries:
        if _is_harness(new) or _is_harness(old):
            for path in dict.fromkeys((old, new)):
                if _is_harness(path) and not covered(path):
                    messages.append("%s outside the plan surfaces" % path)
        if _is_harness(new):
            net += added - removed
            new_file = status == "A" or (status in "RC" and not _is_harness(old))
            if new_file and new.startswith(("scripts/", "agents/hooks/")):
                messages.append("adds non-test file %s" % new)
        elif status == "D" and _is_harness(old):
            net -= removed
    if net > 0:
        messages.append("net non-test harness lines +%d" % net)
    consumed = None
    if operator_ack:
        for message in messages:
            match = NET_MEASURE_RE.fullmatch(message)
            if match:
                bound = lean_check_ack_bound(repo, plan, head_path)
                if bound is not None and int(match.group(1)) <= bound:
                    messages = [m for m in messages if m != message]
                    consumed = (int(match.group(1)), bound)
                break
    return messages, None, consumed


def cmd_lean_check(args):
    messages, skipped, consumed = lean_check(args.repo, args.base, args.head, args.plan, args.operator_ack)
    if skipped:
        print("lean-check: skipped (%s)" % skipped)
        return 0
    if consumed and not messages:
        print("lean-check: ack consumed: %s net +%d of %d" % (args.plan, consumed[0], consumed[1]))
        return 0
    for message in messages:
        print("lean-check: fail: %s" % message)
    return 1 if messages else 0


# ---------------------------------------------------------------- entry point


def build_parser():
    parser = _Parser(description="Cause check helpers")
    sub = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    p = sub.add_parser("seen")
    p.add_argument("--repo", required=True)
    p.add_argument("--until")
    p.add_argument("--exclude", action="append", default=[])
    p.add_argument("paths", nargs="+")
    p.set_defaults(fn=cmd_seen)
    p = sub.add_parser("answered")
    p.add_argument("--repo", required=True)
    p.add_argument("path")
    p.set_defaults(fn=cmd_answered)
    p = sub.add_parser("held")
    p.add_argument("--repo", required=True)
    p.set_defaults(fn=cmd_held)
    p = sub.add_parser("lint-question")
    p.add_argument("file")
    p.set_defaults(fn=cmd_lint_question)
    p = sub.add_parser("add-for")
    p.add_argument("file")
    p.add_argument("path")
    p.set_defaults(fn=cmd_add_for)
    p = sub.add_parser("digest")
    p.add_argument("--repo", required=True)
    p.set_defaults(fn=cmd_digest)
    p = sub.add_parser("archive-check")
    p.add_argument("--repo", required=True)
    p.add_argument("--arm", required=True)
    p.add_argument("plan")
    p.set_defaults(fn=cmd_archive_check)
    p = sub.add_parser("lean-check")
    for flag in ("--repo", "--base", "--head", "--plan"):
        p.add_argument(flag, required=True)
    p.add_argument("--operator-ack", action="store_true")
    p.set_defaults(fn=cmd_lean_check)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        code = args.fn(args)
    except ToolError as exc:
        print("cause_check: %s" % exc, file=sys.stderr)
        code = 3
    except OSError as exc:
        print("cause_check: %s" % exc, file=sys.stderr)
        code = 3
    print("OUTCOME: %s" % LABELS[code])
    return code


if __name__ == "__main__":
    raise SystemExit(main())
