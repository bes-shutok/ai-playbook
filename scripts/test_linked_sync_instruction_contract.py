"""Instruction-contract pins for the linked-sync and Seen-pointer clauses.

Durable witnesses for the four approved question fixes (plan
docs/history/plans/completed/ archive of 2026-11-28-four-approved-question-fixes):
the Task 4 Seen-pointer centralization and the Task 1 failed-run
transfer-verified removal sentence. Task 2 of the twin-sync plan
docs/history/plans/completed/ archive of 2026-12-05-symlinked-twin-sync-task-writes-primary-checkout
retired the sanctioned linked-copy dirt classification from worktree-first.md
and implementation-loop.md, so the linked-sync pins now witness the
post-retirement contract: the retired classification clauses stay absent from
both linked files while the kept rules stay present (the helper's dirty-path
refusal at landing, the status check rooted in the placement root's worktree,
the record-mirror `cmp` verification). Each pin quotes operative bytes; a
reintroduced retired clause fails here and a dropped kept clause fails here,
not only at the next adjudication. Task 1 of the twin-sync plan landed the
twin-sync real-path duty in agents/skills/plans/task-design.md; its pin
witnesses the prevention, so a dropped or watered duty sentence fails here too.
"""
from __future__ import annotations

import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
WORKTREE_FIRST = REPO_ROOT / "agents" / "skills" / "execute-plan" / "worktree-first.md"
# Re-aimed 2026-12-08 (plan docs/history/plans/2026-12-08-config-specific-instruction-loading.md
# Task 1): worktree_policy split out of worktree-first.md into conditional placement
# modules, so the worktrees-lifecycle positive assertions read placement-worktrees.md
# while the retired linked-sync negative assertions sweep all three files.
PLACEMENT_WORKTREES = (
    REPO_ROOT / "agents" / "skills" / "execute-plan" / "placement-worktrees.md"
)
PLACEMENT_PRIMARY = (
    REPO_ROOT / "agents" / "skills" / "execute-plan" / "placement-primary.md"
)
IMPLEMENTATION_LOOP = REPO_ROOT / "agents" / "skills" / "execute-plan" / "implementation-loop.md"
DONE_SKILL = REPO_ROOT / "agents" / "skills" / "done" / "SKILL.md"
ROOT_CAUSE = REPO_ROOT / "agents" / "skills" / "root-cause" / "SKILL.md"
INVESTIGATE = REPO_ROOT / "agents" / "skills" / "investigate" / "SKILL.md"
RECEIVING_REVIEW = REPO_ROOT / "agents" / "skills" / "receiving-review" / "SKILL.md"
REVIEW_PLAN = REPO_ROOT / "agents" / "skills" / "review-plan" / "SKILL.md"
TASK_DESIGN = REPO_ROOT / "agents" / "skills" / "plans" / "task-design.md"


class LinkedSyncInstructionContractTest(unittest.TestCase):
    def read(self, path: Path) -> str:
        self.assertTrue(path.is_file(), f"missing instruction file: {path}")
        return path.read_text(encoding="utf-8")

    def test_worktree_first_retires_the_sanctioned_sync_classification(self):
        # Re-aimed 2026-12-08 (plan
        # docs/history/plans/2026-12-08-config-specific-instruction-loading.md
        # Task 1): the retired classification stays absent from both the
        # choice-neutral resolver and the worktrees placement module it
        # dispatches to.
        for path in (WORKTREE_FIRST, PLACEMENT_WORKTREES, PLACEMENT_PRIMARY):
            text = self.read(path)
            self.assertNotIn("attributed copy", text)
            self.assertNotIn("sanctioned in-flight sync", text)
            self.assertNotIn("resolves to that exact primary path", text)
            self.assertNotIn("full bytes equal the run branch's version of the same path", text)
            # Cross-file-leakage canary, not a retirement witness: this variant's
            # retired home was implementation-loop.md; a hit here is engineered
            # or leaked text.
            self.assertNotIn(
                "full bytes equal the current run branch's version of the same path", text)
            self.assertNotIn("in-lock reconciliation", text)
            # Span-opening pin: a partial reintroduction that reuses the retired
            # clause's opening without its exact mid-clause substrings still fails.
            self.assertNotIn("A dirty primary path reached through a linked location", text)
            # worktree-first's retired span ended with the same fallthrough
            # opening the implementation-loop test pins; guard it here too.
            self.assertNotIn("Bytes that differ, an unrelated path, or an unresolved link", text)
            # Reintroduction-only canary, not a retirement witness: this sentence
            # never existed in worktree-first.md (its retired home was
            # implementation-loop.md); a hit here is cross-file leakage.
            self.assertNotIn("Preserve it through the worker phases.", text)

    def test_worktree_first_preserves_the_dirty_path_refusal_after_retirement(self):
        # Re-aimed 2026-12-08 (plan
        # docs/history/plans/2026-12-08-config-specific-instruction-loading.md
        # Task 1): the dirty-path refusal sentence moved with the lifecycle into
        # placement-worktrees.md; the retired-clone negatives sweep both files.
        text = self.read(PLACEMENT_WORKTREES)
        self.assertIn("The helper's dirty-path refusal still stands at landing.", text)
        for path in (WORKTREE_FIRST, PLACEMENT_WORKTREES, PLACEMENT_PRIMARY):
            text = self.read(path)
            self.assertNotIn("re-verifies both conditions, restores only the attributed path", text)
            self.assertNotIn("verifies the restored copy against the landed bytes afterward", text)
            self.assertNotIn("the run reports the hold and preserves the copy", text)
            self.assertNotIn("foreign-dirt adjudication", text)

    def test_implementation_loop_retires_the_classification_at_the_boundary(self):
        text = self.read(IMPLEMENTATION_LOOP)
        self.assertNotIn("attributed copy", text)
        self.assertNotIn("resolves to that exact primary path", text)
        # Cross-file-leakage canary, not a retirement witness: this variant's
        # retired home was worktree-first.md; a hit here is engineered or
        # leaked text.
        self.assertNotIn("full bytes equal the run branch's version of the same path", text)
        # Retirement witness: this variant's retired home is this file's own
        # retired span (implementation-loop.md).
        self.assertNotIn(
            "full bytes equal the current run branch's version of the same path", text)
        self.assertNotIn("Bytes that differ, an unrelated path, or an unresolved link", text)
        # Span-opening pin: a partial reintroduction that reuses the retired
        # clause's opening without its exact mid-clause substrings still fails.
        self.assertNotIn("tracked primary change already observed", text)
        self.assertNotIn("Preserve it through the worker phases.", text)
        self.assertNotIn("foreign-dirt adjudication", text)
        self.assertIn("The task's own status check stays rooted in the placement root's worktree.", text)
        self.assertIn("verify each pair with `cmp`", text)

    def test_task_design_carries_the_twin_sync_real_path_duty(self):
        text = self.read(TASK_DESIGN)
        self.assertIn(
            "resolves the runtime twin's real path (the twin is the "
            "out-of-repo skill copy the agent loads at run time) before it "
            "prescribes or performs the write", text)
        self.assertIn(
            "the task writes nothing before the landing, the landing carries "
            "the bytes", text)
        self.assertIn("verifies the twin with `cmp` after the landing", text)
        self.assertIn(
            "a real-copy twin, or a link resolving outside the primary "
            "checkout and outside every other repository and run worktree, "
            "keeps the sanctioned sync write", text)
        self.assertIn("a broken link performs no write and reports the unresolvable target", text)
        self.assertIn(
            "a link resolving, or a real copy located, outside the primary "
            "checkout but inside another repository or a run worktree is not "
            "sanctioned", text)
        self.assertIn("the task writes nothing and reports the unsanctioned target", text)

    def test_done_skill_conditions_failed_run_removal_on_verified_transfer(self):
        done = self.read(DONE_SKILL)
        # Re-aimed 2026-12-08 (plan
        # docs/history/plans/2026-12-08-config-specific-instruction-loading.md
        # Task 2): done/SKILL.md now delegates worktrees closeout to
        # placement-worktrees.md via worktree-first.md, so the failed-run
        # transfer-verified deletion sentences are asserted in
        # placement-worktrees.md alongside done/SKILL.md's delegation.
        standard = self.read(PLACEMENT_WORKTREES)
        # Step 3 scoping: the delegation pins read the Step 3 section, so a
        # future edit that drops delegation from Step 3 while the intro keeps
        # the names still fails here.
        step3 = done.split("## Step 3: Land the branch", 1)[1].split("\n## ", 1)[0]
        self.assertIn("agents/skills/execute-plan/worktree-first.md", step3)
        # Re-aimed 2026-12-18: commit 0728fed10 rewrote Step 3; the delegation
        # now names the Landing and removal section and Lifecycle steps 4-6.
        self.assertIn(
            "Use **Landing and removal (done Step 3, worktrees arm)** (with "
            "**Lifecycle** steps 4 through 6) in `placement-worktrees.md`",
            step3)
        self.assertIn(
            "A failed or stopped run deletes its worktree and keeps its branch, "
            "after step 5 passes for its artifacts.", standard)
        self.assertIn("When the transfer cannot be verified, or the branch still "
                      "carries commits the base branch lacks, keep both", standard)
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
