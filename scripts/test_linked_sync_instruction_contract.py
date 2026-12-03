"""Instruction-contract pins for the linked-sync and Seen-pointer clauses.

Durable witnesses for the four approved question fixes (plan
docs/history/plans/completed/ archive of 2026-11-28-four-approved-question-fixes):
the Task 3 sanctioned linked-copy adjudication clauses, the Task 4 Seen-pointer
centralization, and the Task 1 failed-run transfer-verified removal sentence.
Each pin quotes operative bytes; a dropped clause fails here, not only at the
next adjudication.
"""
from __future__ import annotations

import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
WORKTREE_FIRST = REPO_ROOT / "agents" / "skills" / "execute-plan" / "worktree-first.md"
IMPLEMENTATION_LOOP = REPO_ROOT / "agents" / "skills" / "execute-plan" / "implementation-loop.md"
DONE_SKILL = REPO_ROOT / "agents" / "skills" / "done" / "SKILL.md"
ROOT_CAUSE = REPO_ROOT / "agents" / "skills" / "root-cause" / "SKILL.md"
INVESTIGATE = REPO_ROOT / "agents" / "skills" / "investigate" / "SKILL.md"
RECEIVING_REVIEW = REPO_ROOT / "agents" / "skills" / "receiving-review" / "SKILL.md"
REVIEW_PLAN = REPO_ROOT / "agents" / "skills" / "review-plan" / "SKILL.md"


class LinkedSyncInstructionContractTest(unittest.TestCase):
    def read(self, path: Path) -> str:
        self.assertTrue(path.is_file(), f"missing instruction file: {path}")
        return path.read_text(encoding="utf-8")

    def test_worktree_first_names_the_sanctioned_sync_at_landing(self):
        text = self.read(WORKTREE_FIRST)
        self.assertIn("is the run's attributed copy, not foreign dirt", text)
        self.assertIn("resolves to that exact primary path", text)
        self.assertIn("full bytes equal the run branch's version of the same path", text)
        self.assertIn("sanctioned in-flight sync preserved through the worker phases", text)

    def test_worktree_first_preserves_the_dirty_path_refusal(self):
        text = self.read(WORKTREE_FIRST)
        self.assertIn("The helper's dirty-path refusal still stands at landing.", text)
        self.assertIn("re-verifies both conditions, restores only the attributed path", text)
        self.assertIn("verifies the restored copy against the landed bytes afterward", text)
        self.assertIn("the run reports the hold and preserves the copy", text)
        self.assertIn("keep the existing foreign-dirt adjudication", text)

    def test_implementation_loop_names_the_same_case_at_the_boundary(self):
        text = self.read(IMPLEMENTATION_LOOP)
        self.assertIn("is the run's attributed copy, not foreign dirt", text)
        self.assertIn("resolves to that exact primary path", text)
        self.assertIn("full bytes equal the current run branch's version of the same path", text)
        self.assertIn("Preserve it through the worker phases.", text)
        self.assertIn("The task's own status check stays rooted in the placement root's worktree.", text)
        self.assertIn("keep the existing foreign-dirt adjudication", text)

    def test_done_skill_conditions_failed_run_removal_on_verified_transfer(self):
        done = self.read(DONE_SKILL)
        standard = self.read(WORKTREE_FIRST)
        self.assertIn(
            "deletes its worktree under the worktrees resolution only after the run's "
            "gitignored artifacts are transferred out and verified", done)
        self.assertIn("when that transfer cannot be verified, the worktree remains "
                      "alongside the kept branch", done)
        # Both readings stay anchored in the lifecycle standard the sentence names.
        self.assertIn("Transfer the artifacts out and verify", standard)
        self.assertIn("after step 5 passes for its artifacts", standard)

    def test_root_cause_seen_block_shows_the_repeatable_exclusion(self):
        text = self.read(ROOT_CAUSE)
        self.assertIn("repeatable when several origins need separate exclusion", text)
        self.assertIn("python3 scripts/cause_check.py seen --repo .", text)
        self.assertIn("<surface>...", text)

    def test_investigate_pointer_keeps_a_copy_paste_safe_span(self):
        text = self.read(INVESTIGATE)
        self.assertIn("its counting semantics and trigger definitions live there", text)
        self.assertIn(
            "python3 scripts/cause_check.py seen --repo . "
            "--exclude <each origin item file> <surface>...", text)

    def test_receiving_review_recurrence_rule_points_at_the_t1_trigger(self):
        text = self.read(RECEIVING_REVIEW)
        self.assertIn("meets the `root-cause` skill's T1 recurrence trigger", text)
        self.assertIn("do not file a new symptom row", text)

    def test_review_plan_cause_inputs_name_the_seen_definition(self):
        text = self.read(REVIEW_PLAN)
        self.assertIn("the `root-cause` skill's Seen command for the plan's surfaces", text)
        self.assertIn("the Seen definition owns the counting semantics", text)

    def _ask_conditions_section(self, text: str) -> str:
        start = text.index("## Ask conditions")
        end = text.index("\n## ", start + 5)
        return text[start:end]

    def test_root_cause_ask_conditions_carry_the_repeat_offender_default(self):
        text = self.read(ROOT_CAUSE)
        section = self._ask_conditions_section(text)
        intro = " ".join(section.split("- **A1:**", 1)[0].split())
        self.assertIn(
            "surface with Seen 3 or more (a repeat-offender surface) never asks by itself",
            intro)
        self.assertIn("a passing lean fix goes ahead with `Resolution: lean`", intro)

    def test_root_cause_a1_binds_the_standing_policy_file_for_small_net_growth(self):
        text = self.read(ROOT_CAUSE)
        section = self._ask_conditions_section(text)
        a1 = " ".join(section.split("- **A1:**", 1)[1].split("- **A2:**", 1)[0].split())
        self.assertIn(
            "docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md",
            a1)
        self.assertIn("small priced net growth", a1)
        self.assertIn("binds it instead of asking again", a1)


if __name__ == "__main__":
    unittest.main()
