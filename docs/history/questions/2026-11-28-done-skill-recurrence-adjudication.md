---
asked: 2026-11-28
for:
  - docs/history/prompts/plan/2026-11-26-done-failed-run-sentence-artifact-precondition.md
  - docs/history/backlog/2026-11-26-done-failed-run-sentence-omits-artifact-transfer.md
answer: ""
---
# Question: How should the closeout instructions keep a stopped run's review records safe: reword the deletion sentence, consolidate the rule, or do nothing?

## Options

1. **Approve the one-sentence reword (recommended).** The deletion sentence gains the condition its two sibling copies already carry, the worktree is deleted only after the copied-out records verify elsewhere, at the same line count, because it is the smallest change that removes the loss risk today; the cost is one more edit to an instruction file you have had to fix often.
2. **Consolidate the rule into one home.** The three copies of the worktree-and-branch rule merge into a single referenced home so future wording drift cannot split them; the cost is a larger editing pass across three instruction files, with stopped-landing records still exposed until it lands.
3. **Do nothing.** The sentence stays as written; the cost is that a stopped landing can still lose the only copy of its untracked review records.

## What happened

- 2026-11-22: commit `e7abdec40` introduced the sentence "A failed run deletes its worktree and keeps its branch." in `agents/skills/done/SKILL.md`, without the precondition that the Worktree-first standard and the plans landing handoff carry (delete the worktree only after the artifact transfer verifies; keep the branch).
- 2026-11-26: the origin row `docs/history/backlog/2026-11-26-done-failed-run-sentence-omits-artifact-transfer.md` witnessed the gap, and the plan-lane entry `docs/history/prompts/plan/2026-11-26-done-failed-run-sentence-artifact-precondition.md` routed the fix (a fired trigger never produces an execution-lane entry).
- 2026-11-28: this authoring walk measured seen: 52 touching records in 60 days on `agents/skills/done/SKILL.md` (`scripts/cause_check.py`), so the recurrence rule applied: the entry is deleted and this question replaces the fix. The entry and its origin row are removed in the same landing that adds this file; if you approve a fix, both come back from git history as design input.
- Timing note: the open placement plan `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md` also conditions this file's placement wording, so whichever route you choose should re-derive against the tree it lands on.

## Why it matters

The closeout skill is read on its own at every closeout, so a reader who never opens the standard follows the unconditioned sentence, removes the worktree before verifying the transfer, and a stopped landing can lose the only copy of its gitignored review records.

## What I tried

The cause pass: symptom, a lossy restatement of the deletion rule sits beside two complete copies; mechanism, one sentence compresses a two-step closeout (transfer first, then delete) into a one-step rule; cause, three homes carry one rule and no consolidation pass compares them. Level: cause. The proposed reword adds no machinery, stays on one surface, and its net non-test line change on harness files is zero, so the lean test passes; the recurrence trigger fires first (52 records in 60 days) and the recurrence rule replaces the fix authoring with this question. Rejected alternatives from the entry: deleting the sentence outright (the closeout is read standalone, and a stopped landing loses both the warning and possibly its only records copy); moving the deletion into the landing helper (the helper documents that it writes no files, and a helper-side deletion would run before the session's artifact transfer); teaching the helper to copy the artifacts out first (new machinery on a recurrence surface with no admission witness).

## Examples

- Before: a landing stops mid-run; the closeout reads the unconditioned sentence, deletes the worktree, and the run's only review records, never committed, are gone with it.
- Option 1 after: the same closeout verifies the copied-out records elsewhere, keeps the branch, and only then removes the worktree.
- Option 2 after: one home states transfer-then-delete and the other two homes reference it, so a future edit cannot re-split the rule.
- Option 3 after: unchanged; the next stopped landing carries the same loss risk.

## Words used

- closeout skill: the skill a run follows when it finishes and lands.
- `agents/skills/done/SKILL.md`: the closeout skill's file, where the unconditioned sentence lives.
- Worktree-first standard: the standard whose step 6 already carries the conditioned deletion rule.
- plans landing handoff: the landing-handoff section of the plans skill that carries the same condition.
- review records: the per-run review files a landing writes and never commits (gitignored), so the only copy lives in the worktree.
- `docs/history/backlog/2026-11-26-done-failed-run-sentence-omits-artifact-transfer.md`: the origin row that witnessed the gap.
- `docs/history/prompts/plan/2026-11-26-done-failed-run-sentence-artifact-precondition.md`: the plan-lane entry this question replaces.
- recurrence rule: the rule that asks a question instead of landing another fix when a surface has three or more touching records in 60 days.
- recurrence trigger: the fired condition behind the recurrence rule.
- `scripts/cause_check.py`: the counter script that reports seen and lints questions.
- seen: the touching-record count reported for a surface over 60 days.
- lean test: the four-part check that a cause-level fix adds no machinery, does not grow harness files net, and stays inside the plan's surfaces.
- `e7abdec40`: the 2026-11-22 commit that introduced the unconditioned sentence.
- `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md`: the open placement plan that also conditions this file's wording.
