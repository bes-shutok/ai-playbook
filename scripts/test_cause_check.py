#!/usr/bin/env python3
"""Behavior tests for scripts/cause_check.py (seen, answered, held, lint-question, digest, archive-check, lean-check)."""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "cause_check.py"
sys.path.insert(0, str(SCRIPT.parent))

UNTIL = "2026-11-22"
IN_WINDOW = "2026-11-10T12:00:00+00:00"
OUT_OF_WINDOW = "2026-08-01T12:00:00+00:00"
QDIR = "docs/history/questions"
PLAN = "docs/history/plans/2026-11-22-demo.md"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def outcome(proc):
    return proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""


class Repo:
    """A temp git repository with backdated commits."""

    def __init__(self, root):
        self.root = Path(root)
        self.env = dict(
            os.environ,
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="t",
            GIT_AUTHOR_EMAIL="t@example.invalid",
            GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@example.invalid",
        )
        self.git("init", "-q", "-b", "main")

    def git(self, *args, date=None):
        env = dict(self.env)
        if date:
            env["GIT_AUTHOR_DATE"] = date
            env["GIT_COMMITTER_DATE"] = date
        return subprocess.run(
            ["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True, env=env
        ).stdout

    def commit(self, files, date=IN_WINDOW, msg="c"):
        """files maps a path to text (write) or None (delete)."""
        for rel, text in files.items():
            path = self.root / rel
            if text is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg, date=date)

    def move(self, old, new, date=IN_WINDOW):
        (self.root / new).parent.mkdir(parents=True, exist_ok=True)
        self.git("mv", old, new)
        self.git("commit", "-q", "-m", "mv", date=date)


def row(*mentions, body_after=0):
    lines = ["# Row", "where: " + " ".join(mentions), ""]
    lines += ["filler"] * body_after
    return "\n".join(lines) + "\n"


class TempRepoCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Repo(self._tmp.name)

    def seen(self, *paths, until=UNTIL, exclude=()):
        args = ["seen", "--repo", str(self.repo.root), "--until", until]
        for ex in exclude:
            args += ["--exclude", ex]
        return run(*args, *paths)


class SeenTests(TempRepoCase):
    def test_header_mention_counts_and_body_only_does_not(self):
        self.repo.commit(
            {
                "docs/history/backlog/a.md": row("scripts/x.py"),
                "docs/history/backlog/b.md": "\n".join(["l"] * 20 + ["scripts/x.py"]) + "\n",
            }
        )
        proc = self.seen("scripts/x.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("seen: 1", proc.stdout)
        self.assertIn("a.md", proc.stdout)
        self.assertNotIn("b.md", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_deleted_row_counts(self):
        self.repo.commit({"docs/history/backlog/a.md": row("scripts/x.py")})
        self.repo.commit({"docs/history/backlog/a.md": None}, date="2026-11-15T12:00:00+00:00")
        self.assertIn("seen: 1", self.seen("scripts/x.py").stdout)

    def test_item_outside_window_does_not_count(self):
        self.repo.commit({"docs/history/backlog/old.md": row("scripts/x.py")}, date=OUT_OF_WINDOW)
        self.repo.commit({"docs/history/backlog/new.md": row("scripts/x.py")})
        proc = self.seen("scripts/x.py")
        self.assertIn("seen: 1", proc.stdout)
        self.assertNotIn("old.md", proc.stdout)

    def test_excluded_path_does_not_count(self):
        self.repo.commit({PLAN: row("scripts/x.py"), "docs/history/backlog/a.md": row("scripts/x.py")})
        self.assertIn("seen: 1", self.seen("scripts/x.py", exclude=[PLAN]).stdout)

    def test_exclude_matches_a_plan_moved_to_completed(self):
        self.repo.commit({PLAN: row("scripts/x.py")})
        self.repo.move(PLAN, "docs/history/plans/completed/2026-11-22-demo.md")
        self.assertIn("seen: 0", self.seen("scripts/x.py", exclude=[PLAN]).stdout)

    def test_excluding_a_directory_excludes_the_files_under_it(self):
        self.repo.commit({"docs/history/plans/p/PLAN.md": row("scripts/x.py"),
                          "docs/history/plans/p/tasks/01.md": row("scripts/x.py"),
                          "docs/history/backlog/a.md": row("scripts/x.py")})
        proc = self.seen("scripts/x.py", exclude=["docs/history/plans/p"])
        self.assertIn("seen: 1", proc.stdout)

    def test_prefix_collision_does_not_count(self):
        self.repo.commit(
            {
                "docs/history/backlog/a.md": row("scripts/x.pyc"),
                "docs/history/backlog/b.md": row("scripts/x.py.bak"),
                "docs/history/backlog/c.md": row("scripts/xx.py"),
                "docs/history/backlog/d.md": row("see scripts/x.py."),
            }
        )
        proc = self.seen("scripts/x.py")
        self.assertIn("seen: 1", proc.stdout)
        self.assertIn("d.md", proc.stdout)

    def test_unrelated_path_gives_zero(self):
        self.repo.commit({"docs/history/backlog/a.md": row("scripts/x.py")})
        proc = self.seen("scripts/unrelated.py")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("seen: 0", proc.stdout)

    def test_maximum_over_given_paths(self):
        self.repo.commit(
            {
                "docs/history/backlog/a.md": row("scripts/x.py", "scripts/y.py"),
                "docs/history/backlog/b.md": row("scripts/x.py"),
            }
        )
        self.assertIn("seen: 2", self.seen("scripts/x.py", "scripts/y.py").stdout)

    def test_move_to_completed_keeps_the_original_date(self):
        self.repo.commit({PLAN: row("scripts/x.py")})
        self.repo.move(PLAN, "docs/history/plans/completed/2026-11-22-demo.md", date="2026-11-21T12:00:00+00:00")
        self.assertIn("seen: 1", self.seen("scripts/x.py", until="2026-11-12").stdout)

    def test_shallow_clone_is_a_tool_error(self):
        self.repo.commit({"docs/history/backlog/a.md": row("scripts/x.py")})
        self.repo.commit({"docs/history/backlog/b.md": row("scripts/x.py")})
        clone = Path(self._tmp.name) / "clone"
        subprocess.run(
            ["git", "clone", "-q", "--depth", "1", "file://" + str(self.repo.root), str(clone)],
            check=True,
            capture_output=True,
            env=self.repo.env,
        )
        proc = run("seen", "--repo", str(clone), "scripts/x.py")
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(outcome(proc), "OUTCOME: tool_error")

    def test_repository_without_commits_gives_zero(self):
        proc = self.seen("scripts/x.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("seen: 0", proc.stdout)

    def test_not_a_repository_is_a_tool_error(self):
        proc = run("seen", "--repo", str(Path(self._tmp.name) / "missing"), "scripts/x.py")
        self.assertEqual(proc.returncode, 3)


def question(answer='""', for_=(PLAN,), asked="2026-11-22"):
    lines = ["---", "asked: " + asked, "for:"] + ["  - " + p for p in for_] + ["answer: " + answer, "---"]
    return "\n".join(lines) + "\n# Question: Keep it?\n\n## Options\n\n1. **Yes.** Fine.\n2. **No.** Bad.\n"


class AnsweredAndHeldTests(TempRepoCase):
    def answered(self, path=PLAN):
        return run("answered", "--repo", str(self.repo.root), path)

    def write(self, name, text):
        path = self.repo.root / QDIR / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_each_placeholder_fails(self):
        for value in ['""', "~", "null", "none", "TBD", "TODO", "n/a", '"none"', '"TBD"', '"n/a"', '"  "']:
            with self.subTest(value=value):
                self.write("q.md", question(value))
                proc = self.answered()
                self.assertEqual(proc.returncode, 1, value)
                self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_quoted_multi_line_answer_passes(self):
        self.write("q.md", question('"Approved: go\n  on with it."'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_unquoted_sentence_is_not_a_quoted_statement(self):
        self.write("q.md", question("approved"))
        self.assertEqual(self.answered().returncode, 1)

    def test_path_missing_from_for_fails(self):
        self.write("q.md", question('"yes"', for_=["docs/history/plans/other.md"]))
        self.assertEqual(self.answered().returncode, 1)

    def test_missing_question_directory_fails(self):
        self.assertEqual(self.answered().returncode, 1)

    def test_readme_is_not_a_question_file(self):
        self.write("README.md", question('"yes"'))
        self.assertEqual(self.answered().returncode, 1)

    def test_held_lists_exactly_the_paths_of_unanswered_files(self):
        self.write("a.md", question('""', for_=["docs/history/plans/p1.md", "docs/history/backlog/r2.md"]))
        self.write("b.md", question('"yes"', for_=["docs/history/plans/p3.md"]))
        proc = run("held", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0)
        lines = [ln for ln in proc.stdout.splitlines() if not ln.startswith("OUTCOME:")]
        self.assertEqual(sorted(lines), ["docs/history/backlog/r2.md", "docs/history/plans/p1.md"])
        self.assertEqual(outcome(proc), "OUTCOME: pass")


class DecisionProblemTests(TempRepoCase):
    """The cert leg: exact-path precedence and the answered/ relocation fallback."""

    def setUp(self):
        super().setUp()
        import cause_check

        self.decision_problem = cause_check.decision_problem

    def write(self, rel, text):
        path = self.repo.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_exact_hit_certifies_unchanged(self):
        self.write(QDIR + "/q.md", question('"yes"'))
        self.assertIsNone(self.decision_problem(str(self.repo.root), PLAN, QDIR + "/q.md"))

    def test_relocated_answered_copy_certifies_through_the_fallback(self):
        self.write(QDIR + "/answered/q.md", question('"yes"'))
        self.assertIsNone(self.decision_problem(str(self.repo.root), PLAN, QDIR + "/q.md"))

    def test_path_outside_the_questions_tree_still_refuses(self):
        self.write("docs/elsewhere/q.md", question('"yes"'))
        decision = "docs/elsewhere/q.md"
        self.assertEqual(
            self.decision_problem(str(self.repo.root), PLAN, decision),
            "question file %s is not under %s" % (decision, QDIR),
        )

    def test_containment_runs_before_the_fallback_rebind(self):
        self.write(QDIR + "/answered/q.md", question('"yes"'))
        decision = "docs/elsewhere/q.md"
        self.assertEqual(
            self.decision_problem(str(self.repo.root), PLAN, decision),
            "question file %s is not under %s" % (decision, QDIR),
        )

    def test_exact_miss_without_an_answered_copy_keeps_the_refusal(self):
        decision = QDIR + "/q.md"
        self.assertEqual(
            self.decision_problem(str(self.repo.root), PLAN, decision),
            "question file %s does not exist" % decision,
        )

    def test_open_exact_twin_decides_over_an_answered_copy(self):
        self.write(QDIR + "/q.md", question('""'))
        self.write(QDIR + "/answered/q.md", question('"yes"'))
        decision = QDIR + "/q.md"
        self.assertEqual(
            self.decision_problem(str(self.repo.root), PLAN, decision),
            "%s has no operator answer yet" % decision,
        )

    def test_answered_copy_failing_the_content_checks_refuses_through_the_fallback(self):
        decision = QDIR + "/q.md"
        cases = [
            (
                "for-list-miss",
                question('"yes"', for_=["docs/history/plans/other.md"]),
                "%s does not list %s in its for: list" % (decision, PLAN),
            ),
            ("placeholder-answer", question('""'), "%s has no operator answer yet" % decision),
        ]
        for label, text, expected in cases:
            with self.subTest(case=label):
                self.write(QDIR + "/answered/q.md", text)
                self.assertEqual(self.decision_problem(str(self.repo.root), PLAN, decision), expected)

    def test_override_configured_relocation_certifies_through_the_resolver(self):
        self.write(
            ".ai-playbook/facts.md",
            "```toml\nquestions_answered_dir = \"" + QDIR + "/answered-alt\"\n```\n",
        )
        self.write(QDIR + "/answered-alt/q.md", question('"yes"'))
        self.assertIsNone(self.decision_problem(str(self.repo.root), PLAN, QDIR + "/q.md"))


QUESTION_LINE = "# Question: Should agents ask before they add a new rule?"

GOOD = """---
asked: 2026-11-22
for:
  - docs/history/plans/x.md
answer: ""
---
# Question: Should agents ask before they add a new rule?

## Words used

- **`done` skill**: the workflow file that closes a work session.
- **T1**: the rule that fires when a file was named three times in 60 days.

## Options

1. **Yes (recommended).** Agents ask first. Cost: some work waits.
2. **No.** Agents add rules freely. Risk: the rule count keeps growing.

## What happened

- On 2026-11-22 the `done` skill grew again (see rule T1 above).

## Why it matters

The same files are repaired again and again.

## What I tried

I looked for a lean option and found none.

## Examples

- Option 1: the agent writes a question.
- Option 2: the agent adds the rule.
"""

GOOD_NEW = GOOD.replace(
    "## Options\n\n1. **Yes (recommended).**",
    "## Options\n\nRecommended: Option 1, ask first.\nWhy: Rules should wait for approval before they grow.\n\n1. **Yes, ask first.**",
)


class LintQuestionTests(TempRepoCase):
    def lint(self, text):
        path = Path(self._tmp.name) / "q.md"
        path.write_text(text)
        return run("lint-question", str(path))

    def assert_fails(self, text, needle):
        proc = self.lint(text)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(needle, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_backticked_term_inside_words_used_does_not_self_flag(self):
        text = GOOD.replace(
            "- **T1**: the rule that fires when a file was named three times in 60 days.",
            "- **T1**: the rule in `scripts/t1_rule.md` that fires when a file was named three times in 60 days.",
        )
        proc = self.lint(text)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_legacy_words_used_last_shape_fails(self):
        lines = GOOD.splitlines()
        wu = lines.index("## Words used")
        end = lines.index("## Options")
        block = lines[wu:end]
        legacy = "\n".join(lines[:wu] + lines[end:]).rstrip("\n") + "\n" + "\n".join(block) + "\n"
        self.assert_fails(legacy, "out of order")

    def test_term_after_fenced_sample_containing_words_used_heading_is_flagged(self):
        fenced_examples = (
            "## Examples\n\n```\n# Question: sample?\n## Words used\n- **Sample**: an entry.\n```\n\n"
            "- Option 1: the agent writes a question.\n- Option 2: the agent adds the rule.\n\n"
            "After the sample the `scripts/x.py` tool runs.\n"
        )
        text = GOOD.replace(
            "## Examples\n\n- Option 1: the agent writes a question.\n- Option 2: the agent adds the rule.\n",
            fenced_examples,
        )
        self.assert_fails(text, "scripts/x.py")

    def test_fenced_block_inside_words_used_keeps_later_terms_reportable(self):
        dictionary_fence = (
            "## Words used\n\n- **`done` skill**: the workflow file that closes a work session.\n\n"
            "```\n## A sample heading\nthe `scripts/fence_only.py` tool\n```\n\n"
            "- **T1**: the rule in `scripts/t1_rule.md` that fires when a file was named three times in 60 days.\n"
        )
        text = GOOD.replace(
            "## Words used\n\n- **`done` skill**: the workflow file that closes a work session.\n"
            "- **T1**: the rule that fires when a file was named three times in 60 days.\n",
            dictionary_fence,
        )
        text = text.replace("grew again", "grew in `scripts/x.py`")
        proc = self.lint(text)
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")
        self.assertIn("term without a `Words used` entry: scripts/x.py", proc.stdout)
        self.assertNotIn("scripts/fence_only.py", proc.stdout)
        self.assertNotIn("scripts/t1_rule.md", proc.stdout)

    def test_empty_words_used_section_flags_body_terms(self):
        empty = GOOD.replace(
            "- **`done` skill**: the workflow file that closes a work session.\n"
            "- **T1**: the rule that fires when a file was named three times in 60 days.\n",
            "",
        )
        self.assert_fails(empty, "T1")

    def test_good_example_passes(self):
        proc = self.lint(GOOD)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_missing_section_fails(self):
        self.assert_fails(GOOD.replace("## Examples", "## Samples"), "missing section: Examples")

    def test_out_of_order_sections_fail(self):
        text = GOOD.replace("## Why it matters", "## TMP").replace("## What happened", "## Why it matters")
        text = text.replace("## TMP", "## What happened")
        self.assert_fails(text, "out of order")

    def test_long_question_line_fails(self):
        long_q = "# Question: " + " ".join(["word"] * 26) + "?"
        self.assert_fails(GOOD.replace(QUESTION_LINE, long_q), "26 words")

    def test_twenty_five_words_pass(self):
        q = "# Question: " + " ".join(["word"] * 25) + "?"
        self.assertEqual(self.lint(GOOD.replace(QUESTION_LINE, q)).returncode, 0)

    def test_one_option_fails(self):
        self.assert_fails(GOOD.replace("2. **No.** Agents add rules freely. Risk: the rule count keeps growing.\n", ""), "1 option")

    def test_four_options_fail(self):
        extra = "3. **Maybe.** Wait.\n4. **Never.** Stop.\n"
        self.assert_fails(GOOD.replace("\n## What happened", extra + "\n## What happened"), "4 options")

    def test_backticked_term_without_entry_fails(self):
        self.assert_fails(GOOD.replace("grew again", "grew in `scripts/x.py`"), "scripts/x.py")

    def test_identifier_without_entry_fails(self):
        self.assert_fails(GOOD.replace("rule T1 above", "rule T1 and A5 above"), "A5")

    def test_identifier_in_question_line_fails(self):
        self.assert_fails(GOOD.replace("add a new rule?", "add rule T1?"), "question line")

    def test_identifier_in_option_fails(self):
        self.assert_fails(GOOD.replace("Agents ask first.", "Agents ask first (T1)."), "option")

    def test_readme_worked_example_passes(self):
        readme = (SCRIPT.parent.parent / QDIR / "README.md").read_text()
        fenced = readme.split("```markdown\n", 1)[1].split("\n```", 1)[0]
        proc = self.lint(fenced + "\n")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(proc.stderr, "")
        self.assertNotIn("warning:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_front_matter_is_not_linted(self):
        proc = self.lint(GOOD.replace("asked: 2026-11-22", "asked: 2026-11-22\nref: `T9`"))
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_valid_new_format_passes_without_warnings(self):
        proc = self.lint(GOOD_NEW)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertNotIn("warning:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_missing_leading_recommended_warns_and_exits_zero(self):
        text = GOOD_NEW.replace("Recommended: Option 1, ask first.\n", "")
        proc = self.lint(text)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertIn("lint-question: warning: missing leading Recommended:", proc.stdout)
        self.assertNotIn("buried inside options", proc.stdout)
        self.assertNotIn("Why:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_missing_leading_why_warns_and_exits_zero(self):
        text = GOOD_NEW.replace("Why: Rules should wait for approval before they grow.\n", "")
        proc = self.lint(text)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertIn("lint-question: warning: missing leading Why:", proc.stdout)
        self.assertNotIn("Recommended:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_buried_recommended_warns_distinctly_and_exits_zero(self):
        no_leading = GOOD_NEW.replace("Recommended: Option 1, ask first.\n", "")
        cases = [
            ("mid-paragraph", no_leading.replace("Agents ask first.", "Agents ask first. Recommended: Option 1.")),
            ("bold-colon-inside", no_leading.replace("1. **Yes, ask first.**", "1. **Recommended:** Yes, ask first.")),
            ("bold-colon-outside", no_leading.replace("1. **Yes, ask first.**", "1. **Recommended**: Yes, ask first.")),
        ]
        for label, text in cases:
            with self.subTest(case=label):
                proc = self.lint(text)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertEqual(proc.stderr, "")
                self.assertIn("lint-question: warning:", proc.stdout)
                self.assertIn("buried inside options", proc.stdout)
                self.assertNotIn("missing leading Recommended:", proc.stdout)
                self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_empty_and_misordered_recommendation_slot_warn_distinctly(self):
        cases = [
            (
                "empty-recommended",
                GOOD_NEW.replace("Recommended: Option 1, ask first.", "Recommended:"),
                "lint-question: warning: leading Recommended: line is empty",
            ),
            (
                "whitespace-why",
                GOOD_NEW.replace("Why: Rules should wait for approval before they grow.", "Why:   \t "),
                "lint-question: warning: leading Why: line is empty",
            ),
            (
                "why-before-recommended",
                GOOD_NEW.replace(
                    "Recommended: Option 1, ask first.\nWhy: Rules should wait for approval before they grow.",
                    "Why: Rules should wait for approval before they grow.\nRecommended: Option 1, ask first.",
                ),
                "lint-question: warning: leading Recommended: line must precede Why:",
            ),
        ]
        for label, text, expected in cases:
            with self.subTest(case=label):
                proc = self.lint(text)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertEqual(proc.stderr, "")
                self.assertIn(expected, proc.stdout)
                self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_identifier_in_leading_recommended_or_why_fails(self):
        cases = [
            ("recommended", GOOD_NEW.replace("Option 1, ask first.", "Option 1 (rule T1).")),
            ("why", GOOD_NEW.replace("before they grow.", "when rule T1 fires.")),
        ]
        for label, text in cases:
            with self.subTest(field=label):
                self.assert_fails(text, "identifier T1 in an option")

    def test_combined_hard_error_and_missing_recommendation_slot_exits_one(self):
        proc = self.lint(GOOD.replace("## Examples", "## Samples"))
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertIn("lint-question: missing section: Examples", proc.stdout)
        self.assertIn("lint-question: warning: missing leading Recommended:", proc.stdout)
        self.assertIn("lint-question: warning: missing leading Why:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_missing_options_section_emits_no_recommendation_warning(self):
        without_options = GOOD.split("## Options\n", 1)[0] + "## What happened\n" + GOOD.split("## What happened\n", 1)[1]
        proc = self.lint(without_options)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("lint-question: missing section: Options", proc.stdout)
        self.assertNotIn("lint-question: warning:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_python_api_preserves_hard_error_return_while_internal_helper_returns_warnings(self):
        import cause_check

        self.assertEqual(cause_check.lint_question_text(GOOD), [])
        problems, warnings = cause_check._lint_question(GOOD)
        self.assertEqual(problems, [])
        self.assertTrue(warnings, "expected non-empty warnings for legacy question text")
        self.assertTrue(any("Recommended:" in w for w in warnings), warnings)
        self.assertTrue(any("Why:" in w for w in warnings), warnings)


class DigestTests(TempRepoCase):
    def write(self, name, text):
        path = self.repo.root / QDIR / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_digest_prints_open_questions_only(self):
        asked = (date.today() - timedelta(days=5)).isoformat()
        self.write("open.md", GOOD.replace("asked: 2026-11-22", "asked: " + asked))
        self.write("answered/done.md", GOOD.replace('answer: ""', 'answer: "yes"'))
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Should agents ask before they add a new rule?", proc.stdout)
        self.assertIn("recommended: **Yes (recommended).**", proc.stdout)
        self.assertNotIn("  why:", proc.stdout)
        self.assertIn("age: 5 days", proc.stdout)
        self.assertIn("for: 1", proc.stdout)
        self.assertNotIn("done.md", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_digest_prints_structured_recommended_and_why(self):
        asked = (date.today() - timedelta(days=2)).isoformat()
        self.write("open.md", GOOD_NEW.replace("asked: 2026-11-22", "asked: " + asked))
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("  recommended: Option 1, ask first.\n", proc.stdout)
        self.assertIn("  why: Rules should wait for approval before they grow.\n", proc.stdout)
        self.assertIn("age: 2 days", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_digest_recommended_without_why_omits_why_line(self):
        text = GOOD_NEW.replace("Why: Rules should wait for approval before they grow.\n", "")
        self.write("open.md", text)
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("  recommended: Option 1, ask first.\n", proc.stdout)
        self.assertNotIn("  why:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_digest_missing_or_empty_recommended_falls_back_without_why(self):
        no_opts = GOOD_NEW.replace(
            "1. **Yes, ask first.** Agents ask first. Cost: some work waits.\n"
            "2. **No.** Agents add rules freely. Risk: the rule count keeps growing.\n",
            "",
        )
        cases = [
            (
                "why-without-recommended",
                GOOD_NEW.replace("Recommended: Option 1, ask first.\n", ""),
                "  recommended: **Yes, ask first.** Agents ask first. Cost: some work waits.\n",
            ),
            (
                "empty-recommended",
                GOOD_NEW.replace("Recommended: Option 1, ask first.", "Recommended:   "),
                "  recommended: **Yes, ask first.** Agents ask first. Cost: some work waits.\n",
            ),
            (
                "why-without-recommended-no-options",
                no_opts.replace("Recommended: Option 1, ask first.\n", ""),
                "  recommended: (none)\n",
            ),
            (
                "empty-recommended-no-options",
                no_opts.replace("Recommended: Option 1, ask first.", "Recommended:"),
                "  recommended: (none)\n",
            ),
        ]
        for label, text, expected_rec in cases:
            with self.subTest(case=label):
                self.write("open.md", text)
                proc = run("digest", "--repo", str(self.repo.root))
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertIn(expected_rec, proc.stdout)
                self.assertNotIn("  why:", proc.stdout)
                self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_digest_truncates_recommended_and_why_at_200_chars(self):
        long_rec = "R" * 240
        long_why = "W" * 240
        text = GOOD_NEW.replace("Option 1, ask first.", long_rec).replace(
            "Rules should wait for approval before they grow.", long_why
        )
        self.write("open.md", text)
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = proc.stdout.splitlines()
        rec_line = next(ln for ln in lines if ln.startswith("  recommended: "))
        why_line = next(ln for ln in lines if ln.startswith("  why: "))
        self.assertEqual(rec_line, "  recommended: " + "R" * 200)
        self.assertEqual(why_line, "  why: " + "W" * 200)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_digest_with_no_open_question(self):
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0)
        self.assertIn("no open questions", proc.stdout)

    def test_digest_reports_malformed_files_in_sorted_order(self):
        self.write("z-missing.md", "# Question: no fence at all\n\nBody only.\n")
        self.write(
            "a-unclosed.md",
            "---\nasked: 2026-11-22\nfor:\n  - docs/history/plans/x.md\n# Question: fence never closes\n",
        )
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(outcome(proc), "OUTCOME: pass")
        self.assertIn("digest: no open questions", proc.stdout)
        self.assertIn("malformed question files: 2", proc.stdout)
        self.assertIn("  " + QDIR + "/a-unclosed.md", proc.stdout)
        self.assertIn("  " + QDIR + "/z-missing.md", proc.stdout)
        self.assertLess(
            proc.stdout.index(QDIR + "/a-unclosed.md"),
            proc.stdout.index(QDIR + "/z-missing.md"),
        )

    def test_digest_orders_open_residue_and_malformed_sections(self):
        asked = (date.today() - timedelta(days=5)).isoformat()
        self.write("open.md", GOOD.replace("asked: 2026-11-22", "asked: " + asked))
        self.write("done.md", question('"yes"'))
        self.write("broken.md", "no fence here\n")
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(outcome(proc), "OUTCOME: pass")
        self.assertIn("answered residue: 1", proc.stdout)
        self.assertIn("malformed question files: 1", proc.stdout)
        self.assertLess(
            proc.stdout.index("Should agents ask before they add a new rule?"),
            proc.stdout.index("answered residue: 1"),
        )
        self.assertLess(
            proc.stdout.index("answered residue: 1"),
            proc.stdout.index("malformed question files: 1"),
        )
        self.assertEqual(proc.stdout.count(QDIR + "/done.md"), 1)
        self.assertEqual(proc.stdout.count(QDIR + "/broken.md"), 1)

    def test_digest_ignores_readme_directories_and_answered_folder_malformed(self):
        self.write("README.md", "just the folder readme\n")
        (self.repo.root / QDIR / "bad.md").mkdir()
        (self.repo.root / QDIR / "notes.txt").write_text("not a question\n")
        self.write("answered/orphan.md", "unclosed: ---\nno closer\n")
        proc = run("digest", "--repo", str(self.repo.root))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(outcome(proc), "OUTCOME: pass")
        self.assertNotIn("malformed question files:", proc.stdout)

    def test_held_and_answered_skip_malformed_and_directory_siblings(self):
        self.write("open.md", question('""', for_=[PLAN]))
        self.write("answered/other.md", question('"yes"', for_=["docs/history/plans/other.md"]))
        self.write("broken.md", "no fence here\n")
        (self.repo.root / QDIR / "bad.md").mkdir()
        held = run("held", "--repo", str(self.repo.root))
        self.assertEqual(held.returncode, 0, held.stderr)
        self.assertEqual(outcome(held), "OUTCOME: pass")
        self.assertEqual(
            [ln for ln in held.stdout.splitlines() if not ln.startswith("OUTCOME:")], [PLAN]
        )
        other = run("answered", "--repo", str(self.repo.root), "docs/history/plans/other.md")
        self.assertEqual(other.returncode, 0, other.stderr)
        self.assertIn("answered: yes", other.stdout)
        self.assertEqual(outcome(other), "OUTCOME: pass")
        plan = run("answered", "--repo", str(self.repo.root), PLAN)
        self.assertEqual(plan.returncode, 1)
        self.assertIn("answered: no", plan.stdout)
        self.assertEqual(outcome(plan), "OUTCOME: fail")


class ResidueAndDualFolderTests(TempRepoCase):
    """The answered-residue digest view and question lookups that resolve both folders."""

    def write(self, rel, text):
        path = self.repo.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def digest(self):
        return run("digest", "--repo", str(self.repo.root))

    def answered(self, path=PLAN):
        return run("answered", "--repo", str(self.repo.root), path)

    def test_digest_lists_answered_file_in_open_folder_as_residue(self):
        self.write(QDIR + "/done.md", question('"yes"'))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("answered residue", proc.stdout)
        self.assertIn(QDIR + "/done.md", proc.stdout)
        self.assertNotIn("Keep it?", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_residue_omits_a_file_after_its_move_to_the_answered_folder(self):
        self.write(QDIR + "/done.md", question('"yes"'))
        standing = self.digest()
        self.assertIn("answered residue", standing.stdout)
        self.write(QDIR + "/answered/.keep", "\n")
        (self.repo.root / QDIR / "done.md").rename(self.repo.root / QDIR / "answered" / "done.md")
        moved = self.digest()
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertNotIn("answered residue", moved.stdout)
        self.assertNotIn("done.md", moved.stdout)
        self.assertEqual(outcome(moved), "OUTCOME: pass")

    def test_answered_lookup_resolves_a_file_in_the_answered_folder(self):
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_facts_key_questions_answered_dir_overrides_the_answered_folder(self):
        self.write(
            ".ai-playbook/facts.md",
            "```toml\nquestions_answered_dir = \"" + QDIR + "/done\"\n```\n",
        )
        self.write(QDIR + "/done/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)
        digest = self.digest()
        self.assertNotIn("answered residue", digest.stdout)
        self.assertNotIn("moved.md", digest.stdout)

    def test_facts_without_the_key_uses_the_default_answered_folder(self):
        self.write(".ai-playbook/facts.md", "```toml\ntmp_dir = \"docs/tmp/\"\n```\n")
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("answered: yes", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_residue_stays_silent_about_an_unanswered_files_plan_path(self):
        self.write(QDIR + "/open.md", question('""'))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("answered residue", proc.stdout)
        self.assertNotIn(PLAN, proc.stdout)

    def test_digest_stays_blind_free_when_the_key_names_the_open_folder(self):
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = \"" + QDIR + "\"\n```\n")
        self.write(QDIR + "/open.md", question('""'))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("open.md", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_escaping_facts_key_is_ignored_and_the_default_folder_governs(self):
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = \"../outside\"\n```\n")
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_in_repo_ancestor_key_binds_and_is_scanned_for_questions(self):
        # Verified acceptance shape of the guards: a value inside the repo that is not
        # the open folder binds, so a top-level docs/*.md front-matter file enters
        # lookups (reachable only by misconfiguration).
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = \"docs\"\n```\n")
        self.write("docs/stray.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)

    def test_digest_partition_ignores_an_existing_ancestor_facts_key(self):
        # An in-repo ancestor of the open folder that exists as a directory must
        # not mask the open folder: the digest partition is folder membership,
        # not a string prefix.
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = \"docs\"\n```\n")
        self.write(QDIR + "/open.md", question('""'))
        digest = self.digest()
        self.assertEqual(digest.returncode, 0, digest.stderr)
        self.assertIn("open.md", digest.stdout)
        self.assertNotIn("no open questions", digest.stdout)

    def test_unparseable_file_in_the_answered_folder_is_skipped(self):
        # A file without front matter in the answered folder is not a question
        # file: lookups skip it silently and the digest keeps the open view.
        self.write(QDIR + "/answered/broken.md", "plain text with no front matter\n")
        self.write(QDIR + "/open.md", question('""'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("answered: no", proc.stdout)
        self.assertEqual(proc.stderr, "")
        digest = self.digest()
        self.assertEqual(digest.returncode, 0, digest.stderr)
        self.assertIn("open.md", digest.stdout)
        self.assertNotIn("broken.md", digest.stdout)

    def test_non_canonical_facts_spelling_still_excludes_answered_residue(self):
        self.write(
            ".ai-playbook/facts.md",
            "```toml\nquestions_answered_dir = \"docs/history//questions/answered\"\n```\n",
        )
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        digest = self.digest()
        self.assertEqual(digest.returncode, 0, digest.stderr)
        self.assertNotIn("answered residue", digest.stdout)
        self.assertNotIn("moved.md", digest.stdout)
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)

    def test_single_quoted_facts_key_binds(self):
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = '" + QDIR + "/kept'\n```\n")
        self.write(QDIR + "/kept/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)
        digest = self.digest()
        self.assertNotIn("answered residue", digest.stdout)

    def test_same_answered_basename_in_both_folders_lists_only_the_open_copy(self):
        self.write(QDIR + "/twin.md", question('"yes"'))
        self.write(QDIR + "/answered/twin.md", question('"yes"'))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("answered residue: 1", proc.stdout)
        self.assertIn(QDIR + "/twin.md", proc.stdout)
        self.assertNotIn(QDIR + "/answered/twin.md", proc.stdout)

    def test_placeholder_answer_in_the_answered_folder_is_omitted_but_held(self):
        self.write(QDIR + "/answered/draft.md", question('""'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 1)
        self.assertIn("answered: no", proc.stdout)
        digest = self.digest()
        self.assertNotIn("draft.md", digest.stdout)
        self.assertNotIn("answered residue", digest.stdout)
        held = run("held", "--repo", str(self.repo.root))
        self.assertEqual(held.returncode, 0, held.stderr)
        self.assertIn(PLAN, held.stdout)

    def test_facts_key_outside_a_toml_fence_is_ignored(self):
        self.write(".ai-playbook/facts.md", "questions_answered_dir = \"" + QDIR + "/elsewhere\"\n")
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("answered: yes", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_existing_escaping_key_is_rejected_and_the_default_governs(self):
        sibling = self.repo.root.parent / (self.repo.root.name + "-out")
        sibling.mkdir()
        self.addCleanup(shutil.rmtree, sibling, True)
        (sibling / "moved.md").write_text(question('"yes"'))
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = \"../answered-out\"\n```\n")
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("answered: yes", proc.stdout)

    def test_nonexistent_in_repo_key_falls_back_to_the_default_folder(self):
        self.write(".ai-playbook/facts.md", "```toml\nquestions_answered_dir = \"" + QDIR + "/missing\"\n```\n")
        self.write(QDIR + "/answered/moved.md", question('"yes"'))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("answered: yes", proc.stdout)
        digest = self.digest()
        self.assertNotIn("answered residue", digest.stdout)

    def test_norm_strips_wrapping_quotes_from_for_list_entries(self):
        self.write(QDIR + "/answered/moved.md", question('"yes"', for_=("'" + PLAN + "'",)))
        proc = self.answered()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("answered: yes", proc.stdout)


def plan_text(triggers="T1 yes, T2 no, T3 no, T4 no", resolution="lean", surface="scripts/foo.py, agents/skills/foo/SKILL.md",
              files=("scripts/foo.py",)):
    return (
        "# Plan: demo\n\n"
        "Surface: %s\nFix level: cause\nTriggers: %s\nResolution: %s\n"
        "Cause evidence: scripts/foo.py:3\nLean claim: no machinery; harness non-test lines <= 0\n\n"
        "## Tasks\n\n### Task 1: x\n\n**Files:**\n%s\n\n- [ ] step\n"
        % (surface, triggers, resolution, "\n".join("- Modify: `%s`" % f for f in files))
    )


BODY = "\n".join("line %d" % i for i in range(20)) + "\n"


class LeanCheckTests(TempRepoCase):
    def setUp(self):
        super().setUp()
        self.repo.commit(
            {
                QDIR + "/README.md": "# Questions\n\nenabled: 2026-11-01\n",
                PLAN: plan_text(),
                "scripts/foo.py": BODY,
                "scripts/other.py": BODY,
                "agents/skills/foo/SKILL.md": BODY,
            },
            date="2026-11-22T12:00:00+00:00",
        )

    def lean(self, files, plan=PLAN):
        self.repo.commit(files, date="2026-11-22T13:00:00+00:00")
        return run("lean-check", "--repo", str(self.repo.root), "--base", "HEAD~1", "--head", "HEAD", "--plan", plan)

    def assert_skips(self, proc, reason):
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: skipped (%s" % reason, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_net_negative_diff_passes(self):
        proc = self.lean({"scripts/foo.py": "\n".join("line %d" % i for i in range(15)) + "\nnew\n"})
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_new_non_test_script_fails(self):
        self.repo.commit({PLAN: plan_text(files=("scripts/foo.py", "scripts/bar.py"))}, date="2026-11-22T12:30:00+00:00")
        proc = self.lean({"scripts/bar.py": "x\n", "scripts/foo.py": "line 0\n"})
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("adds non-test file scripts/bar.py", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_net_positive_skill_diff_fails(self):
        proc = self.lean({"agents/skills/foo/SKILL.md": BODY + "a\nb\nc\n"})
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("net non-test harness lines +3", proc.stdout)

    def test_test_file_growth_alone_passes(self):
        proc = self.lean({"scripts/test_foo.py": BODY * 3, "docs/note.md": BODY})
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_harness_path_outside_surfaces_fails(self):
        proc = self.lean({"scripts/other.py": BODY.replace("line 1\n", "")})
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("scripts/other.py outside the plan surfaces", proc.stdout)

    def test_directory_surface_covers_its_files(self):
        self.repo.commit({PLAN: plan_text(surface="scripts/foo.py, scripts/")}, date="2026-11-22T12:30:00+00:00")
        proc = self.lean({"scripts/other.py": BODY.replace("line 1\n", "")})
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_untriggered_plan_skips(self):
        self.repo.commit({PLAN: plan_text(triggers="T1 no, T2 no, T3 no, T4 no")}, date="2026-11-22T12:30:00+00:00")
        self.assert_skips(self.lean({"agents/skills/foo/SKILL.md": BODY + "a\n"}), "no trigger")

    def test_operator_resolved_plan_skips(self):
        self.repo.commit({PLAN: plan_text(resolution="operator")}, date="2026-11-22T12:30:00+00:00")
        self.assert_skips(self.lean({"agents/skills/foo/SKILL.md": BODY + "a\n"}), "not Resolution: lean")

    def test_out_of_scope_plan_skips(self):
        self.repo.commit({QDIR + "/README.md": None}, date="2026-11-22T12:30:00+00:00")
        self.assert_skips(self.lean({"agents/skills/foo/SKILL.md": BODY + "a\n"}), "out of Gate scope")

    def test_plan_moved_to_completed_is_still_checked(self):
        done = "docs/history/plans/completed/2026-11-22-demo.md"
        (self.repo.root / done).parent.mkdir(parents=True, exist_ok=True)
        self.repo.git("mv", PLAN, done)
        proc = self.lean({"agents/skills/foo/SKILL.md": BODY + "a\n"})
        self.assertEqual(proc.returncode, 1, proc.stdout)

    def test_moved_plan_is_judged_by_its_head_side_header(self):
        done = "docs/history/plans/completed/2026-11-22-demo.md"
        (self.repo.root / done).parent.mkdir(parents=True, exist_ok=True)
        self.repo.git("mv", PLAN, done)
        (self.repo.root / done).write_text(plan_text(resolution="operator"))
        self.assert_skips(self.lean({"agents/skills/foo/SKILL.md": BODY + "a\n"}), "not Resolution: lean")

    def test_deleted_plan_is_read_from_the_base_side(self):
        proc = self.lean({PLAN: None, "agents/skills/foo/SKILL.md": BODY + "a\n"})
        self.assertEqual(proc.returncode, 1, proc.stdout)

    def test_bad_ref_is_a_tool_error(self):
        proc = run("lean-check", "--repo", str(self.repo.root), "--base", "nope", "--head", "HEAD", "--plan", PLAN)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(outcome(proc), "OUTCOME: tool_error")


def grown(n):
    return BODY + "".join("extra %d\n" % i for i in range(n))


class LeanCheckAckTests(TempRepoCase):
    """The lean-check operator ack input: flag, ack file, binding, ceilings."""

    def setUp(self):
        super().setUp()
        self.repo.commit(
            {
                QDIR + "/README.md": "# Questions\n\nenabled: 2026-11-01\n",
                PLAN: plan_text(),
                "scripts/foo.py": BODY,
                "scripts/other.py": BODY,
                "agents/skills/foo/SKILL.md": BODY,
            },
            date="2026-11-22T12:00:00+00:00",
        )
        self.ack_path = Path(self._tmp.name) / "acks.json"

    def key(self, rel=PLAN):
        return str(Path(self.repo.root).resolve() / rel)

    def write_ack(self, mapping=None, raw=None):
        if raw is not None:
            self.ack_path.write_text(raw)
        else:
            self.ack_path.write_text(json.dumps(mapping))

    def lean_acked(self, files, plan=PLAN, flag=True, repo=None):
        self.repo.commit(files, date="2026-11-22T13:00:00+00:00")
        return self.run_acked(plan=plan, flag=flag, repo=repo)

    def run_acked(self, plan=PLAN, flag=True, repo=None):
        args = ["lean-check", "--repo", str(repo or self.repo.root), "--base", "HEAD~1", "--head", "HEAD", "--plan", plan]
        if flag:
            args.append("--operator-ack")
        env = dict(os.environ, AI_PLAYBOOK_LEAN_CHECK_ACK_FILE=str(self.ack_path))
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env)

    def assert_default_refusal(self, proc, net):
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("lean-check: fail: net non-test harness lines +%d" % net, proc.stdout)
        self.assertNotIn("ack consumed", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def run_main_acked(self, plan=PLAN):
        """Drive main() in-process with a non-delegating spy on the bound lookup."""
        import cause_check

        calls = []
        original = cause_check.lean_check_ack_bound
        saved = os.environ.pop("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE", None)
        os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = str(self.ack_path)
        cause_check.lean_check_ack_bound = lambda *args: calls.append(args)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                code = cause_check.main([
                    "lean-check", "--repo", str(self.repo.root), "--base", "HEAD~1",
                    "--head", "HEAD", "--plan", plan, "--operator-ack",
                ])
        finally:
            cause_check.lean_check_ack_bound = original
            if saved is None:
                os.environ.pop("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE", None)
            else:
                os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = saved
        return code, buf.getvalue(), calls

    def bound(self):
        import cause_check

        saved = os.environ.get("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE")
        os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = str(self.ack_path)
        try:
            return cause_check.lean_check_ack_bound(str(self.repo.root), PLAN, PLAN)
        finally:
            if saved is None:
                os.environ.pop("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE", None)
            else:
                os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = saved

    def worktree(self):
        wt = Path(self._tmp.name) / "wt"
        self.repo.git("worktree", "add", "-q", "-b", "wtbranch", str(wt))
        return wt

    def test_ack_file_default_path_is_absolute_and_overridable_by_env(self):
        import cause_check

        self.assertTrue(cause_check.LEAN_CHECK_ACK_FILE.is_absolute())
        self.assertEqual(cause_check.LEAN_CHECK_ACK_FILE.name, "lean-check-acks.json")
        self.assertEqual(cause_check.LEAN_CHECK_ACK_ENV, "AI_PLAYBOOK_LEAN_CHECK_ACK_FILE")

    def test_ack_file_default_used_when_env_unset(self):
        import cause_check

        saved = os.environ.pop("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE", None)
        try:
            self.assertEqual(
                cause_check.lean_check_ack_file(),
                Path.home() / ".ai-playbook" / "lean-check-acks.json")
        finally:
            if saved is not None:
                os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = saved

    def test_repo_root_of_record_is_the_common_root(self):
        import cause_check

        self.assertEqual(cause_check.repo_root_of_record(str(self.repo.root)), Path(self.repo.root).resolve())

    def test_bound_helper_reads_a_matching_entry(self):
        self.write_ack({self.key(): {"max_net_lines": 5}})
        self.assertEqual(self.bound(), 5)

    def test_bound_helper_caps_at_the_hard_ceiling(self):
        self.write_ack({self.key(): {"max_net_lines": 50}})
        self.assertEqual(self.bound(), 10)

    def test_bound_helper_accepts_the_rename_resolved_head_path(self):
        import cause_check

        done = "docs/history/plans/completed/2026-11-22-demo.md"
        self.write_ack({self.key(done): {"max_net_lines": 5}})
        saved = os.environ.get("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE")
        os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = str(self.ack_path)
        try:
            self.assertEqual(cause_check.lean_check_ack_bound(str(self.repo.root), PLAN, done), 5)
        finally:
            if saved is None:
                os.environ.pop("AI_PLAYBOOK_LEAN_CHECK_ACK_FILE", None)
            else:
                os.environ["AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"] = saved

    def test_bound_helper_fails_closed(self):
        cases = {
            "missing-file": None,
            "malformed-json": "not json {{{",
            "json-array": "[]",
            "value-not-an-object": json.dumps({self.key(): 5}),
            "bound-missing": json.dumps({self.key(): {}}),
            "bound-not-an-int": json.dumps({self.key(): {"max_net_lines": "5"}}),
            "bound-boolean": json.dumps({self.key(): {"max_net_lines": True}}),
            "bound-nonpositive": json.dumps({self.key(): {"max_net_lines": 0}}),
        }
        for label, raw in cases.items():
            with self.subTest(case=label):
                if raw is None:
                    self.ack_path.unlink(missing_ok=True)
                else:
                    self.ack_path.write_text(raw)
                self.assertIsNone(self.bound())

    def test_qualified_ack_passes_with_the_pinned_consumption_line(self):
        self.write_ack({self.key(): {"max_net_lines": 5}})
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +2 of 5" % PLAN, proc.stdout)
        self.assertNotIn("lean-check: fail:", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_ceiling_caps_the_bound_the_pass_grants(self):
        self.write_ack({self.key(): {"max_net_lines": 50}})
        proc = self.lean_acked({"scripts/foo.py": grown(3)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +3 of 10" % PLAN, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_ack_leaves_the_surfaces_measure_standing(self):
        self.write_ack({self.key(): {"max_net_lines": 5}})
        proc = self.lean_acked({"scripts/foo.py": grown(2), "scripts/other.py": BODY.replace("line 1\n", "")})
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("scripts/other.py outside the plan surfaces", proc.stdout)
        self.assertNotIn("net non-test harness lines", proc.stdout)
        self.assertNotIn("ack consumed", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_ack_leaves_the_new_file_measure_standing(self):
        self.repo.commit({PLAN: plan_text(files=("scripts/foo.py", "scripts/bar.py"))}, date="2026-11-22T12:30:00+00:00")
        self.write_ack({self.key(): {"max_net_lines": 10}})
        proc = self.lean_acked({"scripts/bar.py": "x\n", "scripts/foo.py": grown(3)})
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("adds non-test file scripts/bar.py", proc.stdout)
        self.assertNotIn("net non-test harness lines", proc.stdout)
        self.assertNotIn("ack consumed", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def test_default_refusal_preserved_without_the_flag(self):
        self.write_ack({self.key(): {"max_net_lines": 5}})
        proc = self.lean_acked({"scripts/foo.py": grown(2)}, flag=False)
        self.assert_default_refusal(proc, 2)

    def test_refusal_when_no_entry_matches_this_plan(self):
        self.write_ack({self.key("docs/history/plans/other.md"): {"max_net_lines": 5}})
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assert_default_refusal(proc, 2)

    def test_flag_with_missing_ack_file_reads_as_no_qualifying_entry(self):
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assert_default_refusal(proc, 2)
        self.assertNotEqual(proc.returncode, 3)

    def test_malformed_ack_file_refuses_fail_closed(self):
        self.write_ack(raw="not json {{{")
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assert_default_refusal(proc, 2)

    def test_net_above_the_entry_bound_refuses(self):
        self.write_ack({self.key(): {"max_net_lines": 1}})
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assert_default_refusal(proc, 2)

    def test_net_above_the_hard_ceiling_refuses(self):
        self.write_ack({self.key(): {"max_net_lines": 50}})
        proc = self.lean_acked({"scripts/foo.py": grown(11)})
        self.assert_default_refusal(proc, 11)

    def test_net_equal_to_the_entry_bound_passes(self):
        self.write_ack({self.key(): {"max_net_lines": 2}})
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +2 of 2" % PLAN, proc.stdout)

    def test_net_equal_to_the_hard_ceiling_passes(self):
        self.write_ack({self.key(): {"max_net_lines": 10}})
        proc = self.lean_acked({"scripts/foo.py": grown(10)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +10 of 10" % PLAN, proc.stdout)

    def test_empty_ack_override_reads_as_no_qualifying_entry(self):
        self.write_ack({self.key(): {"max_net_lines": 5}})
        self.repo.commit({"scripts/foo.py": grown(2)}, date="2026-11-22T13:00:00+00:00")
        args = ["lean-check", "--repo", str(self.repo.root), "--base", "HEAD~1", "--head", "HEAD", "--plan", PLAN, "--operator-ack"]
        env = dict(os.environ, AI_PLAYBOOK_LEAN_CHECK_ACK_FILE="")
        proc = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env)
        self.assert_default_refusal(proc, 2)

    def test_entry_for_another_repository_root_does_not_apply(self):
        other = Path(self._tmp.name) / "other-repo"
        other.mkdir()
        self.write_ack({str(other / PLAN): {"max_net_lines": 5}})
        proc = self.lean_acked({"scripts/foo.py": grown(2)})
        self.assert_default_refusal(proc, 2)

    def test_worktree_path_key_does_not_apply(self):
        self.repo.commit({"scripts/foo.py": grown(2)}, date="2026-11-22T13:00:00+00:00")
        wt = self.worktree()
        self.write_ack({str(wt.resolve() / PLAN): {"max_net_lines": 5}})
        proc = self.run_acked(repo=wt)
        self.assert_default_refusal(proc, 2)

    def test_primary_root_key_matches_a_worktree_lookup(self):
        self.repo.commit({"scripts/foo.py": grown(2)}, date="2026-11-22T13:00:00+00:00")
        wt = self.worktree()
        self.write_ack({self.key(): {"max_net_lines": 5}})
        proc = self.run_acked(repo=wt)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +2 of 5" % PLAN, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_ack_keyed_by_the_pre_move_path_applies_after_rename(self):
        done = "docs/history/plans/completed/2026-11-22-demo.md"
        self.write_ack({self.key(): {"max_net_lines": 5}})
        proc = self.lean_acked({PLAN: None, done: plan_text(), "scripts/foo.py": grown(2)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +2 of 5" % PLAN, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_ack_keyed_by_the_renamed_head_path_applies(self):
        done = "docs/history/plans/completed/2026-11-22-demo.md"
        self.write_ack({self.key(done): {"max_net_lines": 5}})
        proc = self.lean_acked({PLAN: None, done: plan_text(), "scripts/foo.py": grown(2)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("lean-check: ack consumed: %s net +2 of 5" % PLAN, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_skipped_plan_never_reads_the_ack(self):
        self.repo.commit({PLAN: plan_text(resolution="operator")}, date="2026-11-22T12:30:00+00:00")
        self.write_ack({self.key(): {"max_net_lines": 5}})
        code, out, calls = self.run_main_acked()
        self.assertEqual(code, 0)
        self.assertIn("lean-check: skipped (not Resolution: lean)", out)
        self.assertNotIn("ack consumed", out)
        self.assertEqual(calls, [])

    def test_net_at_or_below_zero_never_reads_the_ack(self):
        self.write_ack({self.key(): {"max_net_lines": 5}})
        self.repo.commit(
            {"scripts/foo.py": "\n".join("line %d" % i for i in range(15)) + "\nnew\n"},
            date="2026-11-22T13:00:00+00:00",
        )
        code, out, calls = self.run_main_acked()
        self.assertEqual(code, 0)
        self.assertNotIn("ack consumed", out)
        self.assertEqual(calls, [])
        self.assertEqual(out.strip().splitlines()[-1], "OUTCOME: pass")


class HeaderParsingTests(unittest.TestCase):
    def setUp(self):
        import cause_check

        self.cc = cause_check

    def test_plan_header_stops_at_the_first_section(self):
        header = self.cc.plan_header(plan_text() + "Triggers: T1 no\n")
        self.assertEqual(header["Resolution"], "lean")
        self.assertEqual(header["Triggers"], "T1 yes, T2 no, T3 no, T4 no")

    def test_triggers_grammar(self):
        parse = self.cc.parse_triggers
        self.assertEqual(parse("T1 yes, T2 no, T3 no, T4 yes")["T4"], "yes")
        self.assertEqual(parse("T1 no (checked), T2 no, T3 no, T4 no")["T1"], "no")
        for bad in ["T1 yes, T2 no, T3 no", "T1 maybe, T2 no, T3 no, T4 no", "T1 yes, T1 no, T3 no, T4 no", ""]:
            self.assertIsNone(parse(bad), bad)

    def test_gate_scope(self):
        scope = self.cc.in_gate_scope
        readme = "enabled: 2026-11-10\n"
        top = "docs/history/plans/p.md"
        self.assertTrue(scope(top, {}, date(2026, 11, 10), readme))
        self.assertFalse(scope(top, {}, date(2026, 11, 9), readme))
        self.assertTrue(scope(top, {"Triggers": "x"}, date(2026, 11, 9), readme))
        self.assertFalse(scope(top, {}, date(2026, 11, 20), None))
        for sub in ("completed", "deferred", "rejected"):
            self.assertFalse(scope("docs/history/plans/%s/p.md" % sub, {}, date(2026, 11, 20), readme))


ARCH = "docs/history/plans/2026-12-01-arch.md"
ARCH_DONE = "docs/history/plans/completed/2026-12-01-arch.md"
ARCH_REJ = "docs/history/plans/rejected/2026-12-01-arch.md"
OTHER = "docs/history/plans/2026-12-02-other.md"
DISP = "\n## Disposition of question file\n\nnone\n"
BOX_A = "Implement the alpha thing"
BOX_B = "Implement the beta thing"
ARMS_ALL = ("completed", "superseded", "rejected")


def stale_lines(stdout):
    return [ln for ln in stdout.splitlines() if ln.startswith("stale for:") or ln.startswith("  " + QDIR)]


class StaleDigestTests(TempRepoCase):
    def write(self, rel, text="# plan\n"):
        path = self.repo.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def digest(self):
        return run("digest", "--repo", str(self.repo.root))

    def test_moved_away_entries_are_counted_and_listed(self):
        done_a, done_b = "docs/history/plans/a.md", "docs/history/plans/b.md"
        rej, done_c, done_d = "docs/history/plans/r.md", "docs/history/plans/c.md", "docs/history/plans/d.md"
        for name in ("a", "b", "c", "d"):
            self.write("docs/history/plans/completed/%s.md" % name)
        self.write("docs/history/plans/rejected/r.md")
        self.write(QDIR + "/open.md", question(for_=[done_a]))
        self.write(QDIR + "/answered/ans.md", question('"yes"', for_=[rej]))
        self.write(QDIR + "/answered/two.md", question('"yes"', for_=[done_c, done_d]))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = proc.stdout.splitlines()
        self.assertIn("stale for: entries: 4", lines)
        self.assertIn("  %s/open.md: %s" % (QDIR, done_a), lines)
        self.assertIn("  %s/answered/ans.md: %s" % (QDIR, rej), lines)
        self.assertIn("  %s/answered/two.md: %s" % (QDIR, done_c), lines)
        self.assertIn("  %s/answered/two.md: %s" % (QDIR, done_d), lines)
        self.assertNotIn(done_b, proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_live_deferred_missing_other_and_archived_form_entries_are_not_stale(self):
        self.write("docs/history/plans/live.md")
        self.write("docs/history/plans/deferred/def.md")
        self.write("docs/history/plans/completed/done.md")
        entries = [
            "docs/history/plans/live.md",
            "docs/history/plans/def.md",
            "docs/history/plans/nowhere.md",
            "docs/other/x.md",
            "docs/history/plans/completed/done.md",
        ]
        self.write(QDIR + "/answered/ans.md", question('"yes"', for_=entries))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(stale_lines(proc.stdout), [])
        self.assertNotIn("stale for", proc.stdout)
        self.assertEqual(outcome(proc), "OUTCOME: pass")

    def test_a_live_plan_with_an_archived_copy_is_not_stale(self):
        self.write("docs/history/plans/twin.md")
        self.write("docs/history/plans/completed/twin.md")
        self.write(QDIR + "/answered/ans.md", question('"yes"', for_=["docs/history/plans/twin.md"]))
        proc = self.digest()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(stale_lines(proc.stdout), [])
        self.assertEqual(outcome(proc), "OUTCOME: pass")


class ArchiveCheckTests(TempRepoCase):
    def put(self, rel, text):
        path = self.repo.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def check(self, arm="completed", plan=ARCH, repo=None):
        return run("archive-check", "--repo", str(repo or self.repo.root), "--arm", arm, plan)

    def plan(self, body, tail=DISP, rel=ARCH):
        self.put(rel, "# Plan\n\n" + body + tail)

    def assertClean(self, proc):
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.splitlines(), ["OUTCOME: pass"])

    def assertRefused(self, proc, line):
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("archive-check: " + line, proc.stdout.splitlines())
        self.assertEqual(outcome(proc), "OUTCOME: fail")

    def assertToolError(self, proc, text):
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertEqual(outcome(proc), "OUTCOME: tool_error")
        self.assertIn(text, proc.stderr)
        self.assertNotIn("invalid choice", proc.stderr)

    # ---- boxes

    def test_unchecked_boxes_are_counted_without_waivers(self):
        self.plan("- [ ] %s [class: X]\n- [x] done\n- [ ] %s\n" % (BOX_A, BOX_B))
        self.assertRefused(self.check(), "unchecked boxes: 2")

    def test_checked_boxes_pass(self):
        self.plan("- [x] %s\n" % BOX_A)
        self.assertClean(self.check())

    def test_a_waiver_waives_its_box_only(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        self.plan("- [ ] %s [class: X]\n- [ ] %s\n" % (BOX_A, BOX_B),
                  "\nUnchecked-box waiver: %s; exercised: notes/evidence.txt\n" % BOX_A + DISP)
        self.assertRefused(self.check(), "unchecked boxes: 1")

    def test_waiver_where_field_cases(self):
        self.repo.commit({"notes/evidence.txt": "e\n", "-dash.txt": "d\n", ".gitignore": "ignored.txt\n"})
        (self.repo.root / "ignored.txt").write_text("i\n")
        commit = self.repo.git("rev-parse", "HEAD").strip()
        tree = self.repo.git("rev-parse", "HEAD^{tree}").strip()
        cases = [
            ("notes/evidence.txt", True),
            (commit, True),
            (commit[:7], True),
            ("", False),
            ("<repo path or commit>", False),
            ("n/a", False),
            ("none", False),
            ("tbd", False),
            ("notes/missing.txt", False),
            ("ignored.txt", False),
            ("../evidence.txt", False),
            ("notes/../notes/evidence.txt", False),
            ("notes/*", False),
            ("notes", False),
            ("-dash.txt", False),
            (tree, False),
            ("1234567890abcdef1234567890abcdef12345678", False),
            ("notes/evidence.txt and more", False),
            ("notes/evidence.txt; exercised: notes/evidence.txt", False),
        ]
        for where, waives in cases:
            with self.subTest(where=where):
                self.plan("- [ ] %s\n" % BOX_A, "\nUnchecked-box waiver: %s; exercised: %s\n" % (BOX_A, where) + DISP)
                proc = self.check()
                if waives:
                    self.assertClean(proc)
                else:
                    self.assertRefused(proc, "unchecked boxes: 1")

    def test_waiver_form_cases_that_waive_nothing(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        ok = "%s; exercised: notes/evidence.txt" % BOX_A
        cases = {
            "fenced": "```\nUnchecked-box waiver: %s\n```" % ok,
            "bullet": "- Unchecked-box waiver: %s" % ok,
            "quote": "> Unchecked-box waiver: %s" % ok,
            "indented": "  Unchecked-box waiver: %s" % ok,
            "no separator": "Unchecked-box waiver: %s" % BOX_A,
            "empty start": "Unchecked-box waiver: ; exercised: notes/evidence.txt",
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.plan("- [ ] %s\n" % BOX_A, "\n" + text + "\n" + DISP)
                self.assertRefused(self.check(), "unchecked boxes: 1")

    def test_waiver_inside_disposition_section_counts(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        self.plan("- [ ] %s\n" % BOX_A, DISP + "\nUnchecked-box waiver: %s; exercised: notes/evidence.txt\n" % BOX_A)
        self.assertClean(self.check())

    def test_prefix_waivers(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        where = "; exercised: notes/evidence.txt\n"
        self.plan("- [ ] %s\n" % BOX_A, "\nUnchecked-box waiver: %s%s" % (BOX_A[:11], where) + DISP)
        self.assertRefused(self.check(), "unchecked boxes: 1")
        self.plan("- [ ] %s\n" % BOX_A, "\nUnchecked-box waiver: %s%s" % (BOX_A[:12], where) + DISP)
        self.assertClean(self.check())

    def test_a_prefix_matching_two_boxes_waives_nothing(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        self.plan("- [ ] %s\n- [ ] %s\n" % (BOX_A, BOX_B),
                  "\nUnchecked-box waiver: Implement the ; exercised: notes/evidence.txt\n" + DISP)
        self.assertRefused(self.check(), "unchecked boxes: 2")

    def test_each_waiver_is_used_once(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        waiver = "Unchecked-box waiver: %s; exercised: notes/evidence.txt\n" % BOX_A
        self.plan("- [ ] %s\n- [ ] %s\n" % (BOX_A, BOX_A), "\n" + waiver + DISP)
        self.assertRefused(self.check(), "unchecked boxes: 1")
        self.plan("- [ ] %s\n- [ ] %s\n" % (BOX_A, BOX_A), "\n" + waiver + waiver + DISP)
        self.assertClean(self.check())

    def test_boxes_outside_the_counted_area_are_ignored(self):
        self.plan("```\n- [ ] in a fence\n```\n~~~~\n- [ ] in a tilde fence\n~~~~\n`- [ ] begins with a backtick`\n",
                  "\n## Disposition of question file\n\n- [ ] in the disposition section\n")
        self.assertClean(self.check())

    def test_nested_indented_and_numbered_boxes_are_counted(self):
        self.plan("- parent\n  - [ ] nested box\n    * [ ] deeper box\n1. [ ] numbered box\n")
        self.assertRefused(self.check(), "unchecked boxes: 3")

    def test_a_box_after_a_later_heading_counts_beyond_the_disposition_section(self):
        self.plan("text\n", DISP + "\n## Later section\n\n- [ ] a real open box\n")
        self.assertRefused(self.check(), "unchecked boxes: 1")

    def test_a_tracked_path_waiver_counts_with_git_dir_set_to_another_repo(self):
        self.repo.commit({"notes/evidence.txt": "e\n"})
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        Repo(other.name)
        self.plan("- [ ] %s\n" % BOX_A, "\nUnchecked-box waiver: %s; exercised: notes/evidence.txt\n" % BOX_A + DISP)
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "archive-check", "--repo", str(self.repo.root), "--arm", "completed", ARCH],
            capture_output=True, text=True, env=dict(os.environ, GIT_DIR=str(Path(other.name) / ".git")),
        )
        self.assertClean(proc)

    def test_an_unclosed_code_fence_is_refused(self):
        self.plan("text\n", DISP + "\n```\n- [ ] hidden box\n")
        for arm in ARMS_ALL:
            with self.subTest(arm):
                self.assertRefused(self.check(arm), "unclosed code fence")

    def test_other_arms_ignore_unchecked_boxes(self):
        self.plan("- [ ] %s\n" % BOX_A)
        for arm in ("superseded", "rejected"):
            with self.subTest(arm):
                self.assertClean(self.check(arm))

    # ---- closeout witnesses

    def test_missing_disposition_section_refuses_completed_and_superseded(self):
        for body in ("text\n", "```\n## Disposition of question file\n```\n"):
            self.plan(body, tail="")
            for arm in ("completed", "superseded"):
                with self.subTest(arm=arm, body=body):
                    self.assertRefused(self.check(arm), "missing disposition section")
            with self.subTest(arm="rejected", body=body):
                self.assertClean(self.check("rejected"))

    def test_a_listing_question_file_refuses_each_plan_form(self):
        self.plan("text\n")
        for form in (ARCH, ARCH_DONE, ARCH_REJ):
            for folder in ("", "/answered"):
                with self.subTest(form=form, folder=folder):
                    rel = "%s%s/q.md" % (QDIR, folder)
                    self.put(rel, question('"yes"' if folder else '""', for_=[OTHER, form]))
                    self.assertRefused(self.check(), "still listed in " + rel)
                    (self.repo.root / rel).unlink()

    def test_the_listing_refusal_holds_for_every_arm_with_a_clean_twin(self):
        for arm in ARMS_ALL:
            with self.subTest(arm=arm):
                self.plan("text\n")
                self.assertClean(self.check(arm))
                rel = QDIR + "/q.md"
                self.put(rel, question(for_=[OTHER, ARCH]))
                self.assertRefused(self.check(arm), "still listed in " + rel)
                (self.repo.root / rel).unlink()

    def test_a_dot_slash_prefixed_entry_is_a_listing(self):
        self.plan("text\n")
        for form in (ARCH, ARCH_DONE):
            with self.subTest(form=form):
                rel = QDIR + "/dot.md"
                self.put(rel, question(for_=["./" + form]))
                self.assertRefused(self.check(), "still listed in " + rel)
                (self.repo.root / rel).unlink()

    def test_lookalike_names_are_not_a_listing(self):
        self.plan("text\n")
        for lookalike in (ARCH + "-old", ARCH + "x", ARCH + ".bak", ARCH + "/x", "old-" + ARCH, "x" + ARCH, "../" + ARCH):
            with self.subTest(lookalike=lookalike):
                self.put(QDIR + "/look.md", question(for_=[lookalike]))
                self.assertClean(self.check())

    def test_listing_is_found_in_broken_and_wrapped_front_matter(self):
        self.plan("text\n")
        broken = "---\nasked: 2026-12-01\nfor:\n  - %s\n# Question: no closing marker\n" % ARCH
        wrapped = "---\nfor: [%s,\n  %s]\nanswer: \"\"\n---\n# Q\n" % (OTHER, ARCH)
        for name, text in (("broken", broken), ("wrapped", wrapped)):
            with self.subTest(name):
                rel = "%s/%s.md" % (QDIR, name)
                self.put(rel, text)
                self.assertRefused(self.check(), "still listed in " + rel)
                (self.repo.root / rel).unlink()

    def test_non_listing_question_files_pass(self):
        self.plan("text\n")
        self.put(QDIR + "/quote.md", question('"see %s for details"' % ARCH, for_=[OTHER]))
        self.put(QDIR + "/open.md", question(for_=[OTHER, "docs/history/plans/2026-12-09-anticipated.md"]))
        self.put(QDIR + "/answered/a.md", question('"yes"', for_=[OTHER]))
        self.assertClean(self.check())

    # ---- safety

    def test_bad_arguments_are_tool_errors(self):
        self.plan("text\n")
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        (Path(outside.name) / "p.md").write_text("# p\n")
        self.put("docs/history/plans/notes.txt", "x\n")
        self.put("docs/history/plans/completed/2026-12-01-arch.md", "# p\n")
        self.put("docs/history/plans/deferred/2026-12-01-arch.md", "# p\n")
        cases = [
            (self.check(plan=str(Path(outside.name) / "p.md")), "outside the repo"),
            (self.check(plan="docs/history/plans/missing.md"), "missing"),
            (self.check(plan="docs/history/plans/notes.txt"), "not a .md file"),
            (self.check(arm="superseded", plan=ARCH_DONE), "direct child"),
            (self.check(plan="docs/history/plans/deferred/2026-12-01-arch.md"), "direct child"),
            (self.check(arm="archived"), "unknown --arm"),
            (self.check(repo=outside.name), "git"),
        ]
        for proc, text in cases:
            with self.subTest(text=text):
                self.assertToolError(proc, text)

    # ---- a plan already at its completed path

    def test_a_completed_path_plan_is_read_under_the_completed_arm(self):
        self.plan("- [x] done\n", rel=ARCH_DONE)
        self.assertClean(self.check(plan=ARCH_DONE))

    def test_a_completed_path_plan_with_an_unticked_box_is_refused(self):
        self.plan("- [ ] open\n", rel=ARCH_DONE)
        self.assertRefused(self.check(plan=ARCH_DONE), "unchecked boxes: 1")

    def test_a_completed_path_plan_is_refused_when_its_live_path_is_listed(self):
        self.plan("text\n", rel=ARCH_DONE)
        rel = QDIR + "/q.md"
        self.put(rel, question(for_=[OTHER, ARCH]))
        self.assertRefused(self.check(plan=ARCH_DONE), "still listed in " + rel)

    def test_completed_path_is_a_tool_error_outside_the_completed_arm_or_nested(self):
        self.plan("text\n", rel=ARCH_DONE)
        self.plan("text\n", rel="docs/history/plans/completed/sub/x.md")
        self.assertToolError(self.check(arm="rejected", plan=ARCH_DONE), "direct child")
        self.assertToolError(self.check(plan="docs/history/plans/completed/sub/x.md"), "direct child")

    def test_control_valid_plan_passes_for_every_arm(self):
        self.plan("- [x] done\n")
        for arm in ("completed", "superseded", "rejected"):
            with self.subTest(arm):
                self.assertClean(self.check(arm))


ADD_OPEN = (
    '---\nasked: 2026-11-22\nanswer: ""\nfor:\n'
    "  - docs/history/plans/a.md\n  - docs/history/backlog/b.md\n---\n# Question\n\nBody line.\n"
)
ADD_NEW = "docs/history/plans/c.md"


class AddForTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "q.md"

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, text):
        self.path.write_text(text, encoding="utf-8")

    def add(self, path=ADD_NEW, file=None):
        return run("add-for", str(file or self.path), path)

    def assertUnchanged(self, before):
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)

    def test_adds_entry_after_last_entry_and_changes_no_other_byte(self):
        self.write(ADD_OPEN)
        proc = self.add()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(outcome(proc), "OUTCOME: pass")
        expected = ADD_OPEN.replace(
            "  - docs/history/backlog/b.md\n",
            "  - docs/history/backlog/b.md\n  - " + ADD_NEW + "\n",
        )
        self.assertEqual(self.path.read_text(encoding="utf-8"), expected)

    def test_empty_inline_list_becomes_block_list(self):
        self.write(ADD_OPEN.replace("for:\n  - docs/history/plans/a.md\n  - docs/history/backlog/b.md\n", "for: []\n"))
        proc = self.add()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("for:\n  - " + ADD_NEW + "\n", self.path.read_text(encoding="utf-8"))
        self.assertNotIn("for: []", self.path.read_text(encoding="utf-8"))

    def test_bare_for_line_becomes_block_list(self):
        self.write(ADD_OPEN.replace("for:\n  - docs/history/plans/a.md\n  - docs/history/backlog/b.md\n", "for:\n"))
        self.assertEqual(self.add().returncode, 0)
        self.assertIn("for:\n  - " + ADD_NEW + "\n", self.path.read_text(encoding="utf-8"))

    def test_repeat_add_is_a_no_op(self):
        self.write(ADD_OPEN)
        self.assertEqual(self.add("docs/history/plans/a.md").returncode, 0)
        self.assertUnchanged(ADD_OPEN)
        self.assertEqual(self.add(ADD_NEW).returncode, 0)
        once = self.path.read_text(encoding="utf-8")
        self.assertEqual(self.add(ADD_NEW).returncode, 0)
        self.assertEqual(self.path.read_text(encoding="utf-8"), once)

    def test_dot_slash_prefix_is_stored_without_it(self):
        self.write(ADD_OPEN)
        self.assertEqual(self.add("./" + ADD_NEW).returncode, 0)
        text = self.path.read_text(encoding="utf-8")
        self.assertIn("  - " + ADD_NEW + "\n", text)
        self.assertNotIn("./", text)
        self.assertEqual(self.add(ADD_NEW).returncode, 0)
        self.assertEqual(self.path.read_text(encoding="utf-8"), text)

    def test_bad_path_is_a_tool_error_and_leaves_file_unchanged(self):
        self.write(ADD_OPEN)
        for bad in ("/abs/x.md", "docs/../x.md", "docs/a b.md", "docs/a:b.md", "docs/a.txt"):
            with self.subTest(bad=bad):
                proc = self.add(bad)
                self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
                self.assertEqual(outcome(proc), "OUTCOME: tool_error")
                self.assertUnchanged(ADD_OPEN)

    def test_missing_question_file_is_a_tool_error(self):
        proc = self.add(file=Path(self._tmp.name) / "absent.md")
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)

    def test_invalid_header_is_refused_and_file_unchanged(self):
        cases = {
            "answer joined to a list line": ADD_OPEN.replace(
                "  - docs/history/backlog/b.md\n", '  - docs/history/backlog/b.mdanswer: "x"\n'
            ),
            "two entries on one line": ADD_OPEN.replace(
                "  - docs/history/backlog/b.md\n", "  - docs/history/backlog/b.md docs/x.md\n"
            ),
            "missing closing fence": ADD_OPEN.replace("---\n# Question", "# Question"),
            "no answer key": ADD_OPEN.replace('answer: ""\n', ""),
            "text after closing quote": ADD_OPEN.replace('answer: ""', 'answer: "x" trailing'),
            "no for key": ADD_OPEN.replace("for:\n  - docs/history/plans/a.md\n  - docs/history/backlog/b.md\n", ""),
        }
        for label, text in cases.items():
            with self.subTest(label):
                self.write(text)
                proc = self.add()
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn(self.path.name, proc.stdout)
                self.assertEqual(outcome(proc), "OUTCOME: fail")
                self.assertUnchanged(text)

    def test_file_mode_is_kept_and_no_temp_file_is_left(self):
        self.write(ADD_OPEN)
        os.chmod(self.path, 0o640)
        self.assertEqual(self.add().returncode, 0)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o640)
        self.assertEqual(sorted(p.name for p in Path(self._tmp.name).iterdir()), ["q.md"])


if __name__ == "__main__":
    unittest.main()
