#!/usr/bin/env python3
"""List docs/history/backlog/*.md items with worth, where, and STALE flags.

Item front matter keys: worth (yes|later|no), reason, where (one or more
repo-relative path[:line[-end]] anchors separated by ';', ',', or 'and',
optionally with parenthetical notes or prose labels, or unknown), added,
optional plan; new items also carry seen and level. A `where` anchor is stale
when it is `unknown` or empty, no extracted anchor resolves to an existing
file or directory inside the repo, or any explicit target is outside the repo
(rejecting absolute paths, '~', '..', '.', and escaping symlinks), is missing,
pairs a line or range with a non-file, or cites a line < 1, inverted range,
or line > file length. Stale items are reported as stale, not as work.
"""
import re
import sys
from pathlib import Path

_LINE_SUFFIX_RE = re.compile(r"^(?P<path>.+?):(?P<start>\d+)(?:-(?P<end>\d+))?$")
_PATH_DOT_RE = re.compile(r"(?:^|/)\.[A-Za-z0-9_]|[A-Za-z0-9_]\.[A-Za-z0-9_]")


def front_matter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, val = line.partition(":")
        if sep:
            meta[key.strip()] = val.strip()
    return meta


def _strip_parentheticals(text):
    spans = []
    stack = []
    for idx, ch in enumerate(text):
        if ch == "(":
            stack.append(idx)
        elif ch == ")":
            if stack:
                start = stack.pop()
                if not stack:
                    spans.append((start, idx + 1))
            else:
                spans.append((idx, idx + 1))
    if not spans:
        return text
    out = []
    pos = 0
    for start, end in spans:
        out.append(text[pos:start])
        out.append(" ")
        pos = end
    out.append(text[pos:])
    return "".join(out)


def _is_safe_rel_path(path):
    if not path or path.startswith("~"):
        return False
    rel = Path(path)
    return not rel.is_absolute() and bool(rel.parts) and ".." not in rel.parts


def _resolve_in_repo(path, repo_root):
    if not _is_safe_rel_path(path):
        return None
    try:
        target = (repo_root / path).resolve()
    except (OSError, RuntimeError):
        return None
    if target == repo_root or not target.is_relative_to(repo_root):
        return None
    return target


def _extract_clause_anchor(clause, allow_bare_single):
    tokens = clause.strip().split()
    stripped_and = False
    if len(tokens) > 1 and tokens[0].lower() == "and":
        tokens = tokens[1:]
        stripped_and = True
    if not tokens:
        return None
    head = tokens[0].strip("`\"'")
    if not head:
        return None
    match = _LINE_SUFFIX_RE.match(head)
    if match:
        path = match.group("path").strip("`\"'")
        if not path:
            return None
        start = int(match.group("start"))
        end = int(match.group("end")) if match.group("end") else start
        return path, (start, end), True
    head = head.rstrip(":").strip("`\"'")
    if not head:
        return None
    explicit = (
        (allow_bare_single and not stripped_and and len(tokens) == 1)
        or "/" in head
        or bool(_PATH_DOT_RE.search(head))
    )
    return head, None, explicit


def _extract_anchors(segment):
    clauses = re.split(r"\s+and\s+", segment.strip(), flags=re.IGNORECASE)
    allow_bare_single = len(clauses) == 1
    anchors = []
    for clause in clauses:
        anchor = _extract_clause_anchor(clause, allow_bare_single)
        if anchor is not None:
            anchors.append(anchor)
    return anchors


def stale_reason(where, repo):
    raw = (where or "").strip()
    if not raw or raw.lower() == "unknown":
        return "unknown anchor"
    repo_root = Path(repo).resolve()
    resolved = 0
    for segment in re.split(r"[;,]", _strip_parentheticals(raw)):
        for path, line_range, explicit in _extract_anchors(segment):
            target = _resolve_in_repo(path, repo_root)
            if target is None or not target.exists():
                if explicit:
                    return "path missing"
                continue
            if line_range is not None:
                if not target.is_file():
                    return "not a file"
                start, end = line_range
                if min(start, end) < 1:
                    return "line 0 < 1"
                if end < start:
                    return f"line {start}-{end} invalid"
                with target.open("r", encoding="utf-8", errors="replace") as fh:
                    count = sum(1 for _ in fh)
                if end > count:
                    return f"line {end} > {count}"
            resolved += 1
    if resolved == 0:
        return "path missing"
    return None


def main(argv):
    repo = Path(argv[1] if len(argv) > 1 else ".").resolve()
    work, stale = [], []
    for item in sorted((repo / "docs/history/backlog").glob("*.md")):
        meta = front_matter(item.read_text(errors="replace"))
        why = stale_reason(meta.get("where", ""), repo)
        row = (item.name, meta.get("worth", "?"), meta.get("where", "?"))
        (stale if why else work).append(row + (why,))
    for name, worth, where, _ in work:
        print(f"{worth:6} {where}  {name}")
    for name, worth, where, why in stale:
        print(f"STALE  {worth:6} {where}  {name}  ({why})")
    print(f"summary: {len(work)} work, {len(stale)} stale")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
