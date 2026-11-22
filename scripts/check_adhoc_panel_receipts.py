#!/usr/bin/env python3
"""Warning-only audit naming receipt-less operative-text landings.

The interactive ad-hoc panel mandate (AGENTS.md, Machinery admission protocol,
the interactive operator-directed ad-hoc bullet) requires a receipt line on
landing commits that touch operative text. This audit walks the history after
and excluding the mandate's own landing and prints one advisory warning line
per receipt-less operative-text landing. It never changes any exit status for
findings: findings are advisory stdout warnings (exit 0); a git failure is a
tool error (nonzero exit, no findings output).
"""

from __future__ import annotations

import argparse
import subprocess
import sys

MANDATE_LANDING = "a8250f245be13ba37471294b137cf14d37b4c038"

OPERATIVE_TEXT_PREFIXES = (
    "AGENTS.md",
    "agents/skills/",
    "agents/hooks/",
    "scripts/",
    "docs/maintenance/",
    "projects/.ai-playbook/",
)

RECEIPT_LINE_PREFIX = "Ad-hoc-panel-pass:"
PLAN_DIR_REF = "docs/history/plans/"
REVIEWS_RECORD_REF = ".ai-playbook/reviews/"


def git(*args: str, cwd: str | None = None) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True)


def touches_operative_text(commit: str, cwd: str | None = None) -> bool:
    names = git("show", "--name-only", "--format=", commit, cwd=cwd).splitlines()
    return any(name.startswith(OPERATIVE_TEXT_PREFIXES) for name in names)


def carries_covered_shape(message: str) -> bool:
    return any(
        marker in message
        for marker in (RECEIPT_LINE_PREFIX, PLAN_DIR_REF, REVIEWS_RECORD_REF)
    )


def receipt_less_landings(boundary: str = MANDATE_LANDING, cwd: str | None = None) -> list[str]:
    """Return the warned set: receipt-less operative-text commits after (and
    excluding) the boundary landing."""
    commits = git("log", "--format=%H%x00%B%x1e", f"{boundary}..HEAD", cwd=cwd).split("\x1e")
    warned: list[str] = []
    for entry in commits:
        entry = entry.strip("\n")
        if not entry:
            continue
        commit, _, message = entry.partition("\x00")
        if not commit:
            continue
        if touches_operative_text(commit, cwd=cwd) and not carries_covered_shape(message):
            warned.append(commit)
    return warned


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="repository to scan")
    parser.add_argument(
        "--boundary", default=MANDATE_LANDING, help="exclusive history boundary commit"
    )
    args = parser.parse_args(argv)
    try:
        warned = receipt_less_landings(boundary=args.boundary, cwd=args.repo)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"tool error reading history: {exc}", file=sys.stderr)
        return 2
    for commit in warned:
        subject = git("log", "--format=%s", "-1", commit, cwd=args.repo)
        print(f"warning: receipt-less operative-text landing {commit[:12]} {subject}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
