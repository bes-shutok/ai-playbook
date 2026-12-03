#!/usr/bin/env python3
"""Plan readiness check: is this plan reviewed and ready to execute?

Usage: plan_readiness.py [--pre-round] [--reviews-dir DIR] <plan-path>

Checks, in order:
1. the plan operand exists and has at least one `### Task N` heading;
2. the plan is not under a `rejected/` directory;
3. the cause-gate rule, for a plan in Gate scope (see agents/skills/root-cause/SKILL.md):
   the header lines, the Triggers grammar, the computed T1, and a valid resolution
   (a lean resolution with evidence, or an answered operator question). A refusal
   about a trigger or resolution prints `needs-operator: <question file or reason>`;
   a missing or malformed header line is plain `not ready: <reason>`. A tool error
   in `scripts/cause_check.py` (a shallow clone, a git failure) is exit 3;
4. (skipped with --pre-round) the latest review round file
   `*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md` under {reviews_dir} exists and its last
   `ready=yes` or `ready=no` token says yes.

A review record is a plain markdown file. The script performs no sidecar,
digest, seal, or schema check. A pass covers the review verdicts, not edits made after
the last round record. {reviews_dir} resolves from `.ai-playbook/facts.md`
(key reviews_dir) unless --reviews-dir is given; when the plan's checkout owns no
facts.md or no reviews_dir key, the main checkout (first `worktree ` line of
`git worktree list --porcelain`) supplies it, relative values anchoring at the
checkout whose facts.md declared them.

Outcome contract (scripts/OUTCOME_CONTRACT.md): exit 0 pass, exit 1 fail
(the first failed condition is printed on stderr), exit 3 tool error (usage,
missing reviews_dir). The last stdout line is `OUTCOME: <label>`.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cause_check
import facts_paths
import plan_shape

LABELS = {0: "pass", 1: "fail", 3: "tool_error"}
VERDICT_RE = re.compile(r"\bready\s*=\s*(yes|no)\b", re.IGNORECASE)
TASK_RE = re.compile(r"^#{2,4} Task \d+", re.MULTILINE)
NO_TRIGGER_EVIDENCE = "none: no trigger"
NEEDS_OPERATOR = "needs-operator: "


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("%s: error: %s\nOUTCOME: tool_error\n" % (self.prog, message))
        raise SystemExit(3)


def feature_slug(plan_path: Path) -> str:
    """Plan filename stem minus its leading date, lowercased."""
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", plan_path.stem, count=1).lower()


def latest_review_round(reviews_dir: Path, slug: str) -> Path | None:
    pattern = re.compile(r"-plan-review-%s(?:-p[0-9a-f]{8})?-r(\d+)\.md$" % re.escape(slug))
    best: tuple[int, str, Path] | None = None
    for path in reviews_dir.glob("*-plan-review-*.md"):
        if path.is_file() and (match := pattern.search(path.name)):
            key = (int(match.group(1)), path.name, path)
            if best is None or key[:2] > best[:2]:
                best = key
    return best[2] if best else None


def verdict(review_text: str) -> str | None:
    tokens = VERDICT_RE.findall(review_text)
    return tokens[-1].lower() if tokens else None


def cause_gate(plan_path: Path, shape) -> str | None:
    """The cause-gate rule. Returns the first failed condition, or None.

    May raise cause_check.ToolError (exit 3 in main)."""
    plan = plan_path.resolve()
    repo = cause_check.git_toplevel(plan.parent if plan.is_file() else plan)
    if repo is None:
        return None
    rel = plan.relative_to(repo).as_posix()
    readme = repo / cause_check.README
    readme_text = cause_check._read(readme) if readme.is_file() else None
    header = cause_check.plan_header(shape.charter_text)
    first = cause_check.first_commit(repo, "HEAD", rel)
    day = first.date() if first else date.today()
    if not cause_check.in_gate_scope(rel, header, day, readme_text):
        return None
    for key in ("Surface", "Fix level", "Triggers", "Resolution"):
        if not header.get(key):
            return "missing header line: %s:" % key
    triggers = cause_check.parse_triggers(header["Triggers"])
    if triggers is None:
        return "malformed Triggers line (all of T1 to T4, each yes or no)"
    resolution = header["Resolution"].split()[0]
    if resolution not in ("lean", "operator"):
        return "malformed Resolution line (lean or operator)"
    surfaces = sorted(cause_check.plan_surfaces(header, shape.charter_plus_tasks_text()))
    seen = 0
    if surfaces:
        seen, _ = cause_check.seen_count(repo, surfaces, first.isoformat() if first else None, [rel])
    if seen >= cause_check.SEEN_THRESHOLD and triggers["T1"] == "no":
        return NEEDS_OPERATOR + "T1 fires (Seen %d) but the Triggers line says T1 no" % seen
    fired = seen >= cause_check.SEEN_THRESHOLD or "yes" in triggers.values()
    if resolution == "operator":
        decision = header.get("Operator decision", "").strip()
        if not decision:
            return NEEDS_OPERATOR + "Resolution operator needs an Operator decision line"
        reason = cause_check.decision_problem(repo, rel, decision)
        return NEEDS_OPERATOR + reason if reason else None
    if fired and triggers["T2"] == "yes":
        return NEEDS_OPERATOR + "Resolution lean is not allowed when T2 is yes (the fix adds machinery)"
    evidence = header.get("Cause evidence", "").strip()
    if not evidence:
        return NEEDS_OPERATOR + "Resolution lean needs a Cause evidence line"
    if not (evidence == NO_TRIGGER_EVIDENCE and not fired):
        bad = cause_check.evidence_problem(repo, evidence)
        if bad:
            return NEEDS_OPERATOR + "Cause evidence %s does not resolve" % bad
    if not header.get("Lean claim"):
        return NEEDS_OPERATOR + "Resolution lean needs a Lean claim line"
    return None


def check(plan_path: Path, reviews_dir: Path | None) -> str | None:
    """Return the first failed condition, or None when ready."""
    try:
        shape = plan_shape.resolve_plan_operand(plan_path)
    except plan_shape.PlanShapeRefusal as refusal:
        return str(refusal)
    if not TASK_RE.search(shape.charter_plus_tasks_text()):
        return "plan has no '### Task N' heading"
    if "rejected" in plan_path.resolve().parent.parts:
        return "plan is in a rejected/ directory"
    gate = cause_gate(plan_path, shape)
    if gate:
        return gate
    if reviews_dir is None:
        return None
    slug = feature_slug(plan_path)
    review = latest_review_round(reviews_dir, slug)
    if review is None:
        return "no plan review round for slug %r under %s" % (slug, reviews_dir)
    token = verdict(review.read_text(encoding="utf-8"))
    if token != "yes":
        return "latest review %s does not say ready=yes (found %s)" % (
            review.name,
            "ready=" + token if token else "no verdict",
        )
    return None


def _primary_root(checkout_root: Path) -> Path | None:
    """Return the main checkout root, or None when git cannot answer."""
    try:
        out = subprocess.run(
            ["git", "-C", str(checkout_root), "worktree", "list", "--porcelain"],
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    for line in out.stdout.splitlines():
        if line.startswith("worktree "):
            return Path(line[len("worktree "):]).resolve()
    return None


def _resolve_reviews_dir(plan_path: Path) -> Path | None:
    """Resolve reviews_dir for the plan's checkout, falling back to the main checkout."""
    start = plan_path if plan_path.is_dir() else plan_path.parent
    checkout_root: Path | None = None
    try:
        out = subprocess.run(
            ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            checkout_root = Path(out.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        checkout_root = None
    if checkout_root is None:
        try:
            out = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=5
            )
            checkout_root = (
                Path(out.stdout.strip()).resolve()
                if out.returncode == 0 and out.stdout.strip()
                else Path.cwd().resolve()
            )
        except (OSError, subprocess.SubprocessError):
            checkout_root = Path.cwd().resolve()

    def anchored(root: Path, raw: str) -> Path:
        candidate = Path(raw).expanduser()
        if not candidate.is_absolute():
            candidate = root / candidate
        return candidate.resolve()

    raw = facts_paths.resolve_toml_key_raw(checkout_root, "reviews_dir")
    if raw is not None:
        return anchored(checkout_root, raw)
    primary_root = _primary_root(checkout_root)
    if primary_root is not None and primary_root != checkout_root:
        raw = facts_paths.resolve_toml_key_raw(primary_root, "reviews_dir")
        if raw is not None:
            return anchored(primary_root, raw)
    return None


def _repo_root() -> Path:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=5
        )
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        pass
    return Path.cwd().resolve()


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description=__doc__)
    parser.add_argument("plan_path")
    parser.add_argument("--pre-round", action="store_true", help="check plan shape only")
    parser.add_argument("--reviews-dir", help="override {reviews_dir}")
    args = parser.parse_args(argv)

    plan = Path(args.plan_path).expanduser()
    reviews_dir: Path | None = None
    if not args.pre_round:
        if args.reviews_dir:
            reviews_dir = Path(args.reviews_dir).expanduser().resolve()
        else:
            reviews_dir = _resolve_reviews_dir(plan)
        if reviews_dir is None or not reviews_dir.is_dir():
            print("readiness FAILED: reviews_dir is missing or not a directory", file=sys.stderr)
            print("OUTCOME: tool_error")
            return 3
    try:
        problem = check(plan, reviews_dir)
    except cause_check.ToolError as exc:
        print("readiness FAILED: %s" % exc, file=sys.stderr)
        print("OUTCOME: tool_error")
        return 3
    if problem:
        print("not ready: %s" % problem, file=sys.stderr)
        print("OUTCOME: fail")
        return 1
    print("ready: %s" % plan)
    print("OUTCOME: pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
