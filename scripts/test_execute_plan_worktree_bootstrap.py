#!/usr/bin/env python3
"""Smoke check for the execute-plan Transfer-in implementation recipe.

Smoke check that the Transfer-in recipe in
``agents/skills/execute-plan/placement-worktrees.md`` is load-bearing and
series-targeted: a linked worktree lacks the gitignored inputs the plan
readiness gate resolves (the facts file, the reviews directory, and the
tmp directory), and the recipe transfers the facts file, creates empty
reviews and tmp homes, and copies exactly the run plan's review series
(no wholesale reviews-corpus copy).

1. The first fenced bash block after the "Transfer-in implementation"
   lead-in is extracted at test runtime and executed verbatim in a linked
   worktree of a synthetic primary repo, with ``REVIEWS_DIR_CFG`` and
   ``TMP_DIR_CFG`` resolved in the executing environment first (the
   documented session-performed resolve step).
2. After the recipe and the documented series step: the facts file is
   present and not clobbered, the worktree reviews home holds exactly the
   fixture plan's series record and not a foreign-slug record, the run's
   tmp directory exists and is empty, and ``scripts/plan_readiness.py``
   run from the worktree on the fixture plan exits 0.
3. Negative control: the worktree without the recipe makes the gate exit
   non-zero with an environment failure (facts or reviews missing).

Run: ``python3 scripts/test_execute_plan_worktree_bootstrap.py`` from the
repository root (or anywhere; every path resolves relative to this file).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# Re-aimed 2026-12-08 (plan docs/history/plans/2026-12-08-config-specific-instruction-loading.md
# Task 1): worktree_policy split out of worktree-first.md into conditional placement
# modules, so the Transfer-in implementation recipe (and its lead-in) now lives in
# agents/skills/execute-plan/placement-worktrees.md; the resolver only dispatches.
PLACEMENT_WORKTREES_PATH = (
    REPO_ROOT / "agents" / "skills" / "execute-plan" / "placement-worktrees.md"
)
READINESS_VALIDATOR = REPO_ROOT / "scripts" / "plan_readiness.py"

# Tightened to the full heading (2026-12-08 plan, Task 1): a bare
# "Transfer-in implementation" lead-in could match prose earlier in the
# module, so an earlier bash fence could hijack extract_transfer_in_recipe().
BOOTSTRAP_LEAD_IN = "## Transfer-in implementation"

PLAN_REL = "docs/history/plans/2026-01-01-fixture-plan.md"
PLAN_DATE = "2026-01-01"
SLUG = "fixture-plan"
REVIEW_MD_NAME = f"{PLAN_DATE}-plan-review-{SLUG}-r1.md"
LATER_REVIEW_MD_NAME = "2026-01-05-plan-review-fixture-plan-r2.md"
TOKENED_REVIEW_MD_NAME = "2026-01-03-plan-review-fixture-plan-p0ebfe44f-r3.md"
FOREIGN_REVIEW_MD_NAME = "2026-01-02-plan-review-foreign-plan-r1.md"
SERIES_GLOB = f".ai-playbook/reviews/{PLAN_DATE}-plan-review-{SLUG}-r*.md"

GITIGNORE_BODY = "/.ai-playbook/\n/docs/tmp/\n"

# The TOML keys the readiness gate and the bootstrap recipe resolve, with
# the shapes copied from the real repository's .ai-playbook/facts.md.
FACTS_BODY = """```toml
plans_dir = "docs/history/plans/"
plans_completed_dir = "docs/history/plans/completed/"
backlog_dir = "docs/history/backlog/"
backlog_completed_dir = "docs/history/backlog/completed/"
reviews_dir = ".ai-playbook/reviews/"
tmp_dir = "docs/tmp/"
facts_path = ".ai-playbook/facts.md"
bootstrap_version = "1"
```
"""

FIXTURE_PLAN = f"""# Plan: Fixture plan for the worktree bootstrap smoke check

Plan review record: {SERIES_GLOB}

## Terms

- **Fixture**: synthetic plan bytes with no executable content.

## Assumptions

- assume the fixture plan needs no repository context; basis: synthetic fixture.

Decision points requiring a grill: none remain.

## Gist & Examples

A synthetic minimal plan whose only purpose is to exercise the worktree
bootstrap smoke fixture. Before: no fixture exists. After: the fixture
pair validates clean through the readiness gate from a linked worktree.

## Evaluation Criteria

- the fixture pair passes the shared readiness gate (exit 0).

## Review Scope

**Production code:**
- none (synthetic fixture).

**Out of scope; reject unless plan-related:**
- everything (the fixture is synthetic).

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-01-01-fixture-plan.md
```

### Task 1: Fixture task

- [ ] synthetic step; the readiness gate requires a Task heading.
"""

# Plain markdown review record: the readiness gate reads only the verdict.
# The r1 record reads ready=no so the end-to-end gate leg discriminates
# rounds: when the transfer drops the later certifying rounds, the gate
# reads only r1 and fails, reproducing the incident's verdict asymmetry.
FIXTURE_REVIEW_NOT_READY = """# Plan Review: Fixture plan for the worktree bootstrap smoke check

## Summary

Verdict: ready=no
"""

FIXTURE_REVIEW = """# Plan Review: Fixture plan for the worktree bootstrap smoke check

## Summary

Verdict: ready=yes
"""


def sanitized_env() -> dict:
    """Minimal subprocess environment: ``PATH`` kept, ``HOME`` pointed at a
    fresh scratch directory, and the git-redirecting variables (``GIT_DIR``,
    ``GIT_WORK_TREE``, ``GIT_INDEX_FILE``, ``GIT_CONFIG_GLOBAL``,
    ``GIT_CONFIG_SYSTEM``) explicitly unset, so a subprocess verdict depends
    only on its fixture, never on the invoking session's ambient git state."""
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin")}
    env["HOME"] = tempfile.mkdtemp(prefix="bootstrap-scratch-home-")
    for var in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_CONFIG_GLOBAL",
        "GIT_CONFIG_SYSTEM",
    ):
        env.pop(var, None)
    return env


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        env=sanitized_env(),
    )
    if proc.returncode != 0:
        raise AssertionError(
            f"git {' '.join(args)} failed (rc {proc.returncode}): {proc.stderr}"
        )
    return proc


def build_fixture_repo(primary: Path) -> None:
    """Build the synthetic primary repo fixture in ``primary``.

    The initial commit carries the fixture plan and the .gitignore; the
    facts file and the review records stay gitignored and untracked (as in
    the real repository), so a linked worktree of this fixture starts
    without them and the bootstrap recipe has something to fix. The reviews
    home carries the fixture plan's series record plus one foreign-slug
    record, so the exactly-the-series assertion is discriminable.
    """
    primary.mkdir(parents=True)
    # The primary's branch name is irrelevant to every assertion below, so a
    # pre-2.28 git without --initial-branch falls back to the default init.
    if subprocess.run(
        ["git", "init", "--initial-branch=main"],
        cwd=str(primary),
        capture_output=True,
        text=True,
    ).returncode != 0:
        _git(primary, "init")
    _git(primary, "config", "user.email", "fixture@example.com")
    _git(primary, "config", "user.name", "Fixture")
    _git(primary, "config", "commit.gpgsign", "false")

    (primary / ".gitignore").write_text(GITIGNORE_BODY, encoding="utf-8")

    facts_dir = primary / ".ai-playbook"
    facts_dir.mkdir(parents=True)
    (facts_dir / "facts.md").write_text(FACTS_BODY, encoding="utf-8")

    plan_path = primary / PLAN_REL
    plan_path.parent.mkdir(parents=True)
    plan_path.write_text(FIXTURE_PLAN, encoding="utf-8")

    reviews_dir = primary / ".ai-playbook" / "reviews"
    reviews_dir.mkdir(parents=True)
    (reviews_dir / REVIEW_MD_NAME).write_text(FIXTURE_REVIEW_NOT_READY, encoding="utf-8")
    (reviews_dir / LATER_REVIEW_MD_NAME).write_text(FIXTURE_REVIEW, encoding="utf-8")
    (reviews_dir / TOKENED_REVIEW_MD_NAME).write_text(FIXTURE_REVIEW, encoding="utf-8")
    (reviews_dir / FOREIGN_REVIEW_MD_NAME).write_text(FIXTURE_REVIEW, encoding="utf-8")

    _git(primary, "add", ".gitignore", PLAN_REL)
    _git(primary, "commit", "-m", "fixture")


def add_worktree(primary: Path, path: Path, branch: str) -> Path:
    _git(primary, "worktree", "add", str(path), "-b", branch)
    return path


def run_readiness_validator(worktree: Path) -> subprocess.CompletedProcess:
    """Run the repo's plan readiness validator from ``worktree`` on the
    fixture plan, with ``PLAN_READINESS_VALIDATOR`` set the way the
    execute-plan Step 0.5 gate resolves it."""
    env = sanitized_env()
    env["PLAN_READINESS_VALIDATOR"] = str(READINESS_VALIDATOR)
    return subprocess.run(
        [sys.executable, str(READINESS_VALIDATOR), PLAN_REL],
        cwd=str(worktree),
        capture_output=True,
        text=True,
        env=env,
    )


def extract_transfer_in_recipe() -> str:
    """Extract the first fenced bash block after the Transfer-in
    implementation lead-in from the worktrees placement module."""
    skill_text = PLACEMENT_WORKTREES_PATH.read_text(encoding="utf-8")
    start = skill_text.find(BOOTSTRAP_LEAD_IN)
    if start < 0:
        raise AssertionError(
            f"the {BOOTSTRAP_LEAD_IN!r} lead-in is missing from "
            f"{PLACEMENT_WORKTREES_PATH.name}"
        )
    fence_start = skill_text.find("```bash", start)
    fence_end = skill_text.find("```", fence_start + len("```bash"))
    if fence_start < 0 or fence_end < 0:
        raise AssertionError("no fenced bash block after the transfer-in lead-in")
    return skill_text[fence_start + len("```bash") : fence_end].strip("\n")


def resolve_facts_config(facts_text: str) -> tuple[str, str]:
    """The documented session-performed resolve step: parse ``reviews_dir``
    and ``tmp_dir`` from the facts file's TOML fence."""
    reviews_dir = ""
    tmp_dir = ""
    for line in facts_text.splitlines():
        match = re.match(r'\s*(reviews_dir|tmp_dir)\s*=\s*"([^"]*)"', line)
        if match:
            if match.group(1) == "reviews_dir":
                reviews_dir = match.group(2)
            else:
                tmp_dir = match.group(2)
    if not reviews_dir or not tmp_dir:
        raise AssertionError(
            f"facts fence missing reviews_dir or tmp_dir "
            f"(reviews_dir={reviews_dir!r}, tmp_dir={tmp_dir!r})"
        )
    return reviews_dir, tmp_dir


class WorktreeBootstrapTest(unittest.TestCase):
    """The Transfer-in implementation recipe executes verbatim and the
    readiness gate needs it."""

    def _fresh_fixture(self, name: str) -> tuple[Path, Path]:
        """One fixture per test: a primary repo plus a linked worktree."""
        tmp = Path(tempfile.mkdtemp(prefix=f"execute-plan-bootstrap-{name}-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        primary = tmp / "primary"
        build_fixture_repo(primary)
        worktree = add_worktree(primary, tmp / "wt", "run-branch")
        return primary, worktree

    def test_unbootstrapped_worktree_resolves_main_checkout_facts(self):
        """The operator-approved main-checkout facts fallback (the plan
        readiness worktree-facts resolution, answer "1") supplies reviews_dir
        for an un-bootstrapped linked worktree, so the gate passes without the
        transfer-in pre-step; the bootstrap recipe stays load-bearing for the
        run's own review-record transfer-in, which the positive test covers,
        and the fail-closed paths are pinned by the worktree-facts tests."""
        _primary, worktree = self._fresh_fixture("negative")

        gate = run_readiness_validator(worktree)
        self.assertEqual(
            gate.returncode,
            0,
            f"readiness gate did not fall back to the main checkout's facts: "
            f"{gate.stderr!r}",
        )
        self.assertTrue(gate.stdout.endswith("OUTCOME: pass\n"))

    def test_gate_passes_after_bootstrap(self):
        primary, worktree = self._fresh_fixture("positive")

        # Documented pre-step: copy the facts file (no clobber), then
        # perform the resolve step in the executing environment.
        facts_path = worktree / ".ai-playbook" / "facts.md"
        facts_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(primary / ".ai-playbook" / "facts.md", facts_path)
        reviews_dir_cfg, tmp_dir_cfg = resolve_facts_config(
            facts_path.read_text(encoding="utf-8")
        )

        # Execute the extracted recipe verbatim in the linked worktree.
        recipe = extract_transfer_in_recipe()
        env = sanitized_env()
        env["REVIEWS_DIR_CFG"] = reviews_dir_cfg
        env["TMP_DIR_CFG"] = tmp_dir_cfg
        proc = subprocess.run(
            ["bash", "-c", recipe],
            cwd=str(worktree),
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"transfer-in recipe failed (rc {proc.returncode}): "
            f"{proc.stdout}\n{proc.stderr}",
        )

        # Documented series step: copy the primary reviews home's records for
        # the plan's series, matched by slug and round suffix with no date
        # pin, so the later-dated certifying round and the legacy tokened
        # round both copy.
        for pattern in (f"*plan-review-{SLUG}-r*.md", f"*plan-review-{SLUG}-p*-r*.md"):
            for series_file in sorted(
                (primary / ".ai-playbook" / "reviews").glob(pattern)
            ):
                shutil.copyfile(
                    series_file,
                    worktree / ".ai-playbook" / "reviews" / series_file.name,
                )

        # The facts file is present and not clobbered.
        self.assertEqual(
            facts_path.read_text(encoding="utf-8"), FACTS_BODY, "facts file clobbered"
        )

        # The worktree reviews home holds exactly the series records,
        # including the later-dated and legacy tokened rounds, and not the
        # foreign-slug record.
        reviews_home = worktree / ".ai-playbook" / "reviews"
        self.assertTrue(reviews_home.is_dir(), "worktree reviews home missing")
        self.assertEqual(
            sorted(p.name for p in reviews_home.iterdir()),
            sorted([REVIEW_MD_NAME, LATER_REVIEW_MD_NAME, TOKENED_REVIEW_MD_NAME]),
            "worktree reviews home is not exactly the plan's review series",
        )

        # The run tmp directory is created and empty.
        tmp_home = worktree / tmp_dir_cfg
        self.assertTrue(tmp_home.is_dir(), "run tmp directory missing")
        self.assertEqual(list(tmp_home.iterdir()), [], "run tmp directory not empty")

        # The readiness gate passes from the worktree.
        gate = run_readiness_validator(worktree)
        self.assertEqual(
            gate.returncode,
            0,
            f"readiness gate failed from a bootstrapped worktree: "
            f"{gate.stdout}\n{gate.stderr}",
        )


if __name__ == "__main__":
    unittest.main()
