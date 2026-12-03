#!/usr/bin/env python3
"""Behavior tests for scripts/plan_readiness.py (plan shape plus plain review verdict)."""

import ast
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import plan_readiness

SCRIPT = Path(__file__).resolve().parent / "plan_readiness.py"
PLAN_REL = "docs/history/plans/2026-11-23-demo.md"
QDIR = "docs/history/questions"
README_REL = QDIR + "/README.md"
ENABLED_DAY = "2026-11-23T12:00:00+00:00"
ROW_DAY = "2026-11-10T12:00:00+00:00"
BODY = "\n## Tasks\n\n### Task 1: do it\n\n%s- [ ] step\n"
NO_TRIGGER = "T1 no, T2 no, T3 no, T4 no"
FIRED = "T1 yes, T2 no, T3 no, T4 no"
CLAIM = "no machinery; harness non-test lines <= 0"


def plan_text(triggers=NO_TRIGGER, resolution="lean", evidence="none: no trigger", claim=CLAIM,
              decision=None, surface="scripts/unrelated.py", files=None, omit=()):
    """A plan carrying the cause-gate header lines (`omit` drops header keys)."""
    header = {"Surface": surface, "Fix level": "cause", "Triggers": triggers, "Resolution": resolution}
    if evidence is not None:
        header["Cause evidence"] = evidence
    if claim is not None:
        header["Lean claim"] = claim
    if decision is not None:
        header["Operator decision"] = decision
    lines = ["# Plan: x", ""] + ["%s: %s" % (k, v) for k, v in header.items() if k not in omit]
    block = "**Files:**\n- Modify: `%s`\n\n" % files if files else ""
    return "\n".join(lines) + "\n" + BODY % block


PLAN = plan_text()


def question(for_, answer='"yes, do it"'):
    return "---\nasked: 2026-11-23\nfor:\n%s\nanswer: %s\n---\n# Question: Keep it?\n" % (
        "\n".join("  - " + p for p in for_), answer)


class Repo:
    """A temp git repository with backdated commits."""

    def __init__(self, root):
        self.root = Path(root)
        self.env = dict(
            os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
            GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
        )
        self.git("init", "-q", "-b", "main")

    def git(self, *args, date=None):
        env = dict(self.env)
        if date:
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True,
                              text=True, env=env).stdout

    def commit(self, files, date=ENABLED_DAY):
        for rel, text in files.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c", date=date)

    @property
    def plan(self):
        return self.root / PLAN_REL


def run(plan, *extra, env=None):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *extra, str(plan)], capture_output=True, text=True, env=env
    )


class PlanReadinessTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        Repo(self.root)
        self.plans = self.root / "docs" / "history" / "plans"
        self.reviews = self.root / "reviews"
        self.plans.mkdir(parents=True)
        self.reviews.mkdir()
        (self.root / QDIR).mkdir(parents=True)
        (self.root / README_REL).write_text("# Questions\n\nenabled: 2026-01-01\n")
        self.plan = self.plans / "2026-01-01-demo.md"
        self.plan.write_text(PLAN)

    def tearDown(self):
        self._tmp.cleanup()

    def review(self, n, text):
        (self.reviews / ("2026-01-01-plan-review-demo-r%d.md" % n)).write_text(text)

    def gate(self):
        return run(self.plan, "--reviews-dir", str(self.reviews))

    def test_pre_round_passes_on_plan_shape(self):
        proc = run(self.plan, "--pre-round")
        self.assertEqual(proc.returncode, 0)
        self.assertTrue(proc.stdout.endswith("OUTCOME: pass\n"))

    def test_plan_without_task_heading_fails(self):
        self.plan.write_text("# Plan\n\nno tasks here\n")
        proc = run(self.plan, "--pre-round")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Task", proc.stderr)

    def test_rejected_directory_fails(self):
        (self.plans / "rejected").mkdir()
        rejected = self.plans / "rejected" / "2026-01-01-demo.md"
        rejected.write_text(PLAN)
        self.assertEqual(run(rejected, "--pre-round").returncode, 1)

    def test_missing_review_fails(self):
        proc = self.gate()
        self.assertEqual(proc.returncode, 1)
        self.assertIn("no plan review", proc.stderr)

    def test_ready_yes_passes(self):
        self.review(1, "## Summary\n\nready=yes\n")
        proc = self.gate()
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_ready_no_fails(self):
        self.review(1, "## Summary\n\nready=no\n")
        self.assertEqual(self.gate().returncode, 1)

    def test_latest_round_wins(self):
        self.review(1, "ready=yes\n")
        self.review(2, "ready=no\n")
        self.assertEqual(self.gate().returncode, 1)
        self.review(10, "ready=yes\n")
        self.assertEqual(self.gate().returncode, 0)

    def test_review_without_verdict_fails(self):
        self.review(1, "no verdict here\n")
        self.assertEqual(self.gate().returncode, 1)

    def test_missing_reviews_dir_is_tool_error(self):
        proc = run(self.plan, "--reviews-dir", str(self.root / "absent"))
        self.assertEqual(proc.returncode, 3)
        self.assertTrue(proc.stdout.endswith("OUTCOME: tool_error\n"))

    def test_usage_error_is_tool_error(self):
        proc = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 3)


class WorktreeFactsFallbackTests(unittest.TestCase):
    """Main-checkout facts fallback for linked-worktree readiness runs."""

    def _main_repo(self, facts_body):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        Repo(self.root)
        reviews = self.root / ".ai-playbook" / "reviews"
        reviews.mkdir(parents=True)
        (reviews / "2026-01-01-plan-review-demo-r1.md").write_text("ready=yes\n")
        (self.root / ".ai-playbook" / "facts.md").write_text("```toml\n" + facts_body + "```\n")
        plans = self.root / "docs" / "history" / "plans"
        plans.mkdir(parents=True)
        (plans / "2026-01-01-demo.md").write_text(PLAN)
        Repo(self.root).commit({"docs/history/plans/2026-01-01-demo.md": PLAN}, date=ENABLED_DAY)
        subprocess.run(["git", "worktree", "add", str(self.root / "wt"), "HEAD"],
                       capture_output=True, text=True, check=True, cwd=str(self.root))
        self.wt = self.root / "wt"
        shutil.rmtree(self.wt / ".ai-playbook", ignore_errors=True)
        (self.wt / "docs" / "history" / "plans").mkdir(parents=True, exist_ok=True)
        (self.wt / "docs" / "history" / "plans" / "2026-01-01-demo.md").write_text(PLAN)
        return self.wt / "docs" / "history" / "plans" / "2026-01-01-demo.md"

    def tearDown(self):
        self._tmp.cleanup()

    def test_linked_worktree_falls_back_to_main_reviews_dir(self):
        plan = self._main_repo('reviews_dir = ".ai-playbook/reviews/"\n')
        proc = run(plan)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.endswith("OUTCOME: pass\n"))

    def test_worktree_facts_without_reviews_dir_falls_back(self):
        plan = self._main_repo('reviews_dir = ".ai-playbook/reviews/"\n')
        (self.wt / ".ai-playbook").mkdir(parents=True, exist_ok=True)
        (self.wt / ".ai-playbook" / "facts.md").write_text('```toml\nmetrics_dir = "x"\n```\n')
        proc = run(plan)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_local_reviews_dir_used_and_fails_closed_when_missing(self):
        plan = self._main_repo('reviews_dir = ".ai-playbook/reviews/"\n')
        (self.wt / ".ai-playbook").mkdir(parents=True, exist_ok=True)
        (self.wt / ".ai-playbook" / "facts.md").write_text('```toml\nreviews_dir = ".ai-playbook/nope/"\n```\n')
        proc = run(plan)
        self.assertEqual(proc.returncode, 3)
        self.assertTrue(proc.stdout.endswith("OUTCOME: tool_error\n"))

    def test_explicit_reviews_dir_overrides_both(self):
        plan = self._main_repo('reviews_dir = ".ai-playbook/reviews/"\n')
        other = self.root / "other-reviews"
        other.mkdir()
        (other / "2026-01-01-plan-review-demo-r1.md").write_text("ready=yes\n")
        proc = run(plan, "--reviews-dir", str(other))
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_subdirectory_cwd_anchors_at_owning_checkout(self):
        plan = self._main_repo('reviews_dir = ".ai-playbook/reviews/"\n')
        sub = self.wt / "docs"
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), str(plan)], capture_output=True, text=True, cwd=str(sub)
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_absolute_main_reviews_dir_resolves_without_double_anchoring(self):
        # checkbox (e) tail: an absolute reviews_dir in the main checkout's
        # facts.md expands and resolves directly, never re-anchored under a
        # checkout root.
        plan = self._main_repo('metrics_dir = "x"\n')
        abs_reviews = self.root / "abs-reviews"
        abs_reviews.mkdir()
        (abs_reviews / "2026-01-01-plan-review-demo-r1.md").write_text("ready=yes\n")
        (self.root / ".ai-playbook" / "facts.md").write_text(
            "```toml\nreviews_dir = \"%s\"\n```\n" % abs_reviews
        )
        proc = run(plan)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.endswith("OUTCOME: pass\n"))


    def test_missing_in_both_checkouts_is_tool_error(self):
        plan = self._main_repo('metrics_dir = "x"\n')
        proc = run(plan)
        self.assertEqual(proc.returncode, 3)
        self.assertTrue(proc.stdout.endswith("OUTCOME: tool_error\n"))


class LatestReviewRoundTests(unittest.TestCase):
    """Selector fixtures at the function boundary: accepted forms, exclusions, tie-break."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.reviews = Path(self._tmp.name)

    def select(self, slug="demo"):
        return plan_readiness.latest_review_round(self.reviews, slug)

    def test_run_id_infix_round_outranks_an_older_canonical_round(self):
        canonical = self.reviews / "2026-11-20-plan-review-demo-r1.md"
        infix = self.reviews / "2026-11-21-plan-review-demo-pab355b0f-r3.md"
        canonical.write_text("ready=yes\n")
        infix.write_text("ready=yes\n")
        self.assertEqual(self.select(), infix)
        # multi-digit numeric ordering within the infix form (a string compare would pick r2)
        r10 = self.reviews / "2026-11-25-plan-review-demo-p1234abcd-r10.md"
        (self.reviews / "2026-11-24-plan-review-demo-p1234abcd-r2.md").write_text("ready=yes\n")
        r10.write_text("ready=yes\n")
        self.assertEqual(self.select(), r10)

    def test_canonical_series_kept_and_foreign_names_excluded(self):
        keep = self.reviews / "2026-11-20-plan-review-demo-r2.md"
        (self.reviews / "2026-11-19-plan-review-demo-r1.md").write_text("ready=yes\n")
        keep.write_text("ready=yes\n")
        excluded = [
            "2026-11-23-plan-review-demo-pXYZ-r4.md",        # malformed token
            "2026-11-23-plan-review-demo-p1234abc-r5.md",    # token too short
            "2026-11-23-plan-review-demo-p1234abcd5-r6.md",  # token too long
            "2026-11-23-plan-review-demo-pAB355B0F-r7.md",   # token not lowercase
            "2026-11-23-plan-review-demo-anything-r8.md",    # arbitrary infix
            "2026-11-23-plan-review-demo-r2-p1234abcd.md",   # token after the round
            "2026-11-23-plan-review-demo-r2.md.bak",         # backup
            "2026-11-23-plan-review-demo2-r9.md",            # neighboring slug prefix
            "2026-11-23-plan-review-demo-extra-r10.md",      # slug prefix, not exact
        ]
        for name in excluded:
            (self.reviews / name).write_text("ready=yes\n")
        self.assertEqual(self.select(), keep)
        # the neighboring slug stays selectable for its own slug
        self.assertEqual(self.select("demo2"),
                         self.reviews / "2026-11-23-plan-review-demo2-r9.md")

    def test_only_excluded_names_select_nothing(self):
        (self.reviews / "2026-11-23-plan-review-demo-anything-r2.md").write_text("ready=yes\n")
        self.assertIsNone(self.select())

    def test_same_round_tie_picks_greatest_filename(self):
        infix = self.reviews / "2026-11-24-plan-review-demo-p1234abcd-r2.md"
        canonical = self.reviews / "2026-11-24-plan-review-demo-r2.md"
        infix.write_text("ready=yes\n")
        canonical.write_text("ready=yes\n")
        self.assertEqual(self.select(), canonical)

    def test_regex_metacharacter_slug_selects_exactly(self):
        exact = self.reviews / "2026-11-24-plan-review-demo.v2-r1.md"
        exact.write_text("ready=yes\n")
        (self.reviews / "2026-11-25-plan-review-demoxv2-r5.md").write_text("ready=yes\n")
        self.assertEqual(self.select("demo.v2"), exact)

    def test_directory_shaped_record_name_is_skipped(self):
        keep = self.reviews / "2026-11-20-plan-review-demo-r1.md"
        keep.write_text("ready=yes\n")
        (self.reviews / "2026-11-25-plan-review-demo-p1234abcd-r5.md").mkdir()
        self.assertEqual(self.select(), keep)


class CauseGateTests(unittest.TestCase):
    """The readiness rule: Gate scope, header lines, Triggers grammar, computed T1, resolution."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Repo(self._tmp.name)

    def start(self, text, readme=True, plan_date=ENABLED_DAY, extra=None, enabled="2026-11-23"):
        files = dict(extra or {})
        files[PLAN_REL] = text
        if readme:
            files[README_REL] = "# Questions\n\nenabled: %s\n" % enabled
        self.repo.commit(files, date=plan_date)
        return self.repo.plan

    def check(self, plan=None, *extra):
        return run(plan or self.repo.plan, "--pre-round", *extra, env=self.repo.env)

    def assert_refused(self, proc, needle, operator=True):
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.strip().splitlines()[-1], "OUTCOME: fail")
        self.assertIn(needle, proc.stderr)
        self.assertEqual("needs-operator:" in proc.stderr, operator, proc.stderr)

    def rows(self, path, count, date=ROW_DAY, tag="r"):
        files = {"docs/history/backlog/%s%d.md" % (tag, i): "# Row\nwhere: %s\n" % path for i in range(count)}
        self.repo.commit(files, date=date)

    # header refusals

    def test_missing_header_line_is_refused(self):
        plan = self.start(plan_text(omit=("Fix level",)))
        self.assert_refused(self.check(plan), "Fix level", operator=False)

    def test_malformed_triggers_and_resolution_are_refused(self):
        plan = self.start(plan_text(triggers="T1 yes, T2 no"))
        self.assert_refused(self.check(plan), "Triggers", operator=False)
        plan.write_text(plan_text(resolution="maybe"))
        self.assert_refused(self.check(plan), "Resolution", operator=False)

    # trigger refusals

    def test_computed_t1_fires_while_declared_no(self):
        self.rows("scripts/hot.py", 3)
        plan = self.start(plan_text(surface="scripts/hot.py"))
        self.assert_refused(self.check(plan), "T1")

    def test_t1_counts_a_path_that_only_the_files_lines_name(self):
        self.rows("scripts/hot.py", 3)
        plan = self.start(plan_text(files="scripts/hot.py"))
        self.assert_refused(self.check(plan), "T1")

    def test_two_matches_do_not_fire_t1(self):
        self.rows("scripts/hot.py", 2)
        plan = self.start(plan_text(surface="scripts/hot.py"))
        self.assertEqual(self.check(plan).returncode, 0)

    # lean refusals

    def lean(self, **kw):
        kw.setdefault("triggers", FIRED)
        kw.setdefault("evidence", "scripts/foo.py:1")
        return self.start(plan_text(**kw), extra={"scripts/foo.py": "x\n"})

    def test_lean_with_t2_yes_is_refused(self):
        plan = self.lean(triggers="T1 no, T2 yes, T3 no, T4 no")
        self.assert_refused(self.check(plan), "T2")

    def test_lean_without_evidence_or_claim_is_refused(self):
        plan = self.lean(evidence=None)
        self.assert_refused(self.check(plan), "Cause evidence")
        plan.write_text(plan_text(triggers=FIRED, evidence="scripts/foo.py:1", claim=None))
        self.assert_refused(self.check(plan), "Lean claim")

    def test_lean_evidence_must_resolve(self):
        plan = self.lean(evidence="scripts/missing.py:3")
        self.assert_refused(self.check(plan), "scripts/missing.py")
        plan.write_text(plan_text(triggers=FIRED, evidence="deadbeef12345"))
        self.assert_refused(self.check(plan), "deadbeef12345")

    # operator refusals

    def test_operator_resolution_needs_an_existing_decision_file(self):
        plan = self.start(plan_text(triggers=FIRED, resolution="operator"))
        self.assert_refused(self.check(plan), "Operator decision")
        plan.write_text(plan_text(triggers=FIRED, resolution="operator", decision=QDIR + "/absent.md"))
        self.assert_refused(self.check(plan), QDIR + "/absent.md")

    def test_decision_file_must_list_the_plan(self):
        decision = QDIR + "/q.md"
        plan = self.start(plan_text(triggers=FIRED, resolution="operator", decision=decision),
                          extra={decision: question(["docs/history/plans/other.md"])})
        self.assert_refused(self.check(plan), decision)

    def test_each_placeholder_answer_is_refused(self):
        decision = QDIR + "/q.md"
        plan = self.start(plan_text(triggers=FIRED, resolution="operator", decision=decision),
                          extra={decision: question([PLAN_REL], '""')})
        for value in ['""', "~", "null", "none", "TBD", "TODO", "n/a"]:
            with self.subTest(value=value):
                (self.repo.root / decision).write_text(question([PLAN_REL], value))
                self.assert_refused(self.check(plan), decision)

    # passes

    def test_valid_lean_resolution_passes(self):
        self.assertEqual(self.check(self.lean()).returncode, 0)

    def test_answered_decision_file_passes(self):
        decision = QDIR + "/q.md"
        plan = self.start(plan_text(triggers=FIRED, resolution="operator", decision=decision),
                          extra={decision: question([PLAN_REL])})
        proc = self.check(plan)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip().splitlines()[-1], "OUTCOME: pass")

    def test_plan_with_no_fired_trigger_passes(self):
        self.assertEqual(self.check(self.start(plan_text())).returncode, 0)

    def test_grandfathered_plan_passes_without_headers(self):
        plan = self.start("# Plan: x\n" + BODY % "", plan_date="2026-10-01T12:00:00+00:00")
        self.assertEqual(self.check(plan).returncode, 0)

    def test_old_plan_with_a_triggers_line_is_checked(self):
        plan = self.start(plan_text(triggers="T1 maybe"), plan_date="2026-10-01T12:00:00+00:00")
        self.assert_refused(self.check(plan), "Triggers", operator=False)

    def test_repo_without_readme_passes(self):
        plan = self.start("# Plan: x\n" + BODY % "", readme=False)
        self.assertEqual(self.check(plan).returncode, 0)

    def test_plan_stays_passing_after_new_rows(self):
        # Dates are relative to now so that dropping --until (window ending now) would count the
        # late rows and refuse the plan: the late rows fall inside the last 60 days.
        now = datetime.now(timezone.utc)
        day = lambda days: (now - timedelta(days=days)).isoformat()
        self.rows("scripts/hot.py", 2, date=day(110))
        plan = self.start(plan_text(surface="scripts/hot.py"), plan_date=day(100), enabled="2026-01-01")
        self.assertEqual(self.check(plan).returncode, 0)
        self.rows("scripts/hot.py", 3, date=day(5), tag="late")
        self.assertEqual(self.check(plan).returncode, 0)

    def test_plan_first_committed_after_the_rows_is_refused(self):
        now = datetime.now(timezone.utc)
        self.rows("scripts/hot.py", 3, date=(now - timedelta(days=30)).isoformat())
        plan = self.start(plan_text(surface="scripts/hot.py"), plan_date=(now - timedelta(days=10)).isoformat(),
                          enabled="2026-01-01")
        self.assert_refused(self.check(plan), "T1")

    def test_uncommitted_plan_is_checked_against_today(self):
        self.repo.commit({README_REL: "enabled: 2026-01-01\n", "scripts/foo.py": "x\n"})
        plan = self.repo.plan
        plan.parent.mkdir(parents=True, exist_ok=True)
        plan.write_text(plan_text(omit=("Fix level",)))
        self.assert_refused(self.check(plan), "Fix level", operator=False)

    def test_none_no_trigger_evidence_is_refused_when_a_trigger_fired(self):
        for triggers in ("T1 no, T2 no, T3 yes, T4 no", "T1 no, T2 no, T3 no, T4 yes"):
            with self.subTest(triggers=triggers):
                plan = self.lean(triggers=triggers, evidence="none: no trigger")
                self.assert_refused(self.check(plan), "Cause evidence")

    def test_resolving_commit_and_bare_path_evidence_pass(self):
        plan = self.lean(evidence="scripts/foo.py")
        self.assertEqual(self.check(plan).returncode, 0)
        sha = self.repo.git("rev-parse", "HEAD").strip()
        plan.write_text(plan_text(triggers=FIRED, evidence=sha))
        self.assertEqual(self.check(plan).returncode, 0)

    def test_evidence_naming_the_repository_root_is_refused(self):
        plan = self.lean(evidence=".")
        self.assert_refused(self.check(plan), "Cause evidence")

    def test_decision_file_must_be_a_question_file(self):
        stray = "docs/history/notes/q.md"
        plan = self.start(plan_text(triggers=FIRED, resolution="operator", decision=stray),
                          extra={stray: question([PLAN_REL])})
        self.assert_refused(self.check(plan), stray)

    def test_evidence_outside_the_repository_is_refused(self):
        with tempfile.TemporaryDirectory() as other:
            target = Path(other) / "real.py"
            target.write_text("x\n")
            plan = self.lean()
            (self.repo.root / "link.py").symlink_to(target)
            for value in ("/etc/passwd", "../real.py", "link.py"):
                with self.subTest(value=value):
                    plan.write_text(plan_text(triggers=FIRED, evidence=value))
                    self.assert_refused(self.check(plan), value)

    # directory-shape plans, plans outside a repository, order, and scope edges

    def dir_plan(self, header_text, files_line):
        root = "docs/history/plans/2026-11-23-demo"
        self.repo.commit({
            README_REL: "enabled: 2026-11-23\n",
            root + "/PLAN.md": header_text + "\n## Terms\n\nx\n",
            root + "/tasks/01.md": "### Task 1: do it\n\n%s- [ ] step\n" % files_line,
        })
        return self.repo.root / root

    def test_directory_plan_counts_files_lines_from_its_task_files(self):
        self.rows("scripts/hot.py", 3)
        header = plan_text().split("\n## Tasks")[0]
        plan = self.dir_plan(header, "**Files:**\n- Modify: `scripts/hot.py`\n\n")
        self.assert_refused(self.check(plan), "T1")

    def test_directory_plan_does_not_count_its_own_files(self):
        self.rows("scripts/hot.py", 2)
        header = plan_text(surface="scripts/hot.py").split("\n## Tasks")[0]
        plan = self.dir_plan(header, "**Files:**\n- Modify: `scripts/hot.py`\n\n")
        proc = self.check(plan)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_plan_outside_a_repository_passes(self):
        with tempfile.TemporaryDirectory() as other:
            loose = Path(other) / "p.md"
            loose.write_text("# Plan: x\n" + BODY % "")
            env = dict(self.repo.env, GIT_CEILING_DIRECTORIES=str(Path(other).parent))
            proc = run(loose, "--pre-round", env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.strip().splitlines()[-1], "OUTCOME: pass")

    def test_missing_header_wins_over_a_fired_t1(self):
        self.rows("scripts/hot.py", 3)
        plan = self.start(plan_text(surface="scripts/hot.py", omit=("Fix level",)))
        self.assert_refused(self.check(plan), "Fix level", operator=False)

    def test_out_of_scope_plan_with_firing_rows_passes(self):
        self.rows("scripts/hot.py", 3)
        plan = self.start(plan_text(surface="scripts/hot.py", omit=("Triggers",)),
                          plan_date="2026-10-01T12:00:00+00:00")
        self.assertEqual(self.check(plan).returncode, 0)

    def test_grandfather_boundary_is_the_enabled_day(self):
        plan = self.start("# Plan: x\n" + BODY % "", plan_date="2026-11-22T23:00:00+00:00")
        self.assertEqual(self.check(plan).returncode, 0)
        # identical text, first committed on the enabled day: it must not borrow the older date
        plan2 = self.repo.root / "docs/history/plans/2026-11-23-second.md"
        self.repo.commit({"docs/history/plans/2026-11-23-second.md": "# Plan: x\n" + BODY % ""},
                         date="2026-11-23T00:30:00+00:00")
        self.assert_refused(self.check(plan2), "missing header line", operator=False)

    def test_moved_plan_keeps_its_grandfathering(self):
        old = "docs/history/plans/deferred/2026-10-01-old.md"
        self.repo.commit({README_REL: "enabled: 2026-11-23\n", old: "# Plan: x\n" + BODY % ""},
                         date="2026-10-01T12:00:00+00:00")
        new = self.repo.root / "docs/history/plans/2026-10-01-old.md"
        self.repo.git("mv", old, "docs/history/plans/2026-10-01-old.md")
        self.repo.git("commit", "-q", "-m", "mv", date="2026-11-24T12:00:00+00:00")
        self.assertEqual(self.check(new).returncode, 0)

    def test_shallow_clone_gives_a_tool_error_even_for_a_legacy_plan(self):
        legacy = self.start("# Plan: x\n" + BODY % "", plan_date="2026-10-01T12:00:00+00:00")
        self.repo.commit({"scripts/foo.py": "x\n"}, date="2026-11-24T12:00:00+00:00")
        clone = Path(self._tmp.name) / "clone"
        subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + str(self.repo.root), str(clone)],
                       check=True, capture_output=True, env=self.repo.env)
        proc = run(clone / PLAN_REL, "--pre-round", env=self.repo.env)
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertIn("shallow", proc.stderr)

    def test_unreadable_question_file_is_a_tool_error(self):
        decision = QDIR + "/q.md"
        plan = self.start(plan_text(triggers=FIRED, resolution="operator", decision=decision))
        (self.repo.root / decision).write_bytes(b"\xff\xfe\x00")
        proc = self.check(plan)
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.strip().splitlines()[-1], "OUTCOME: tool_error")

    # ordering and tool errors

    def test_needs_operator_comes_before_the_review_record_stage(self):
        plan = self.start(plan_text(triggers=FIRED, resolution="operator"))
        reviews = Path(self._tmp.name) / "reviews"
        reviews.mkdir()
        proc = run(plan, "--reviews-dir", str(reviews))
        self.assert_refused(proc, "needs-operator:")
        self.assertNotIn("no plan review", proc.stderr)

    def test_cause_check_tool_error_is_exit_3(self):
        self.repo.commit({"scripts/foo.py": "x\n"}, date=ROW_DAY)
        plan = self.start(plan_text())
        clone = Path(self._tmp.name) / "clone"
        subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + str(self.repo.root), str(clone)],
                       check=True, capture_output=True, env=self.repo.env)
        proc = run(clone / PLAN_REL, "--pre-round", env=self.repo.env)
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertIn("shallow", proc.stderr)
        self.assertEqual(proc.stdout.strip().splitlines()[-1], "OUTCOME: tool_error")


class HelpTextLimitTests(unittest.TestCase):
    """The --help description states the post-round-edit certification limit."""

    SENTENCE = "A pass covers the review verdicts, not edits made after the last round record."

    def test_docstring_and_help_render_carry_the_limit_sentence(self):
        doc = ast.get_docstring(ast.parse(SCRIPT.read_text(encoding="utf-8")))
        self.assertIsNotNone(doc)
        self.assertEqual(1, " ".join(doc.split()).count(self.SENTENCE))
        # COLUMNS=4000: the flattened post-implementation help description
        # measures under 2000 chars, so 4000 sits far above any wrap threshold
        # the formatter can apply; the sentence must survive unwrapped.
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True, text=True, env=dict(os.environ, COLUMNS="4000"),
        )
        self.assertEqual(0, proc.returncode)
        self.assertIn(self.SENTENCE, proc.stdout)


if __name__ == "__main__":
    unittest.main()
