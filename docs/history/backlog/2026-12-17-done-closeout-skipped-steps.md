---
worth: later
reason: after the collect snapshot budget landing, the closeout ended before the done skill's Step 3 removal and Step 5 transfer steps and before learn's completion checklist. The skipped steps were found only when the user asked. Found in one closeout run; the cause is in how the agent read the skill text, not in the skill text.
where: agents/skills/done/SKILL.md
added: 2026-12-17
seen: 1
level: symptom
driving_force: reliability
---

# Closeout stopped before the done skill's removal and learn steps

## Observed versus expected

Observed, in one run:

- The agent marked the closeout complete and ended the turn after landing. It did not read `agents/skills/execute-plan/placement-worktrees.md` (Landing and removal) and did not transfer the gitignored review record or remove the worktree and branch. The user found this.
- Learn ran only partway. The agent read the extraction module and not the completion checklist, did not place or defer each lesson with a receipt, and did not delete the learn counter file. It reported no lesson without the checklist.
- One shell command chained `&&` and `;` in a way that ran a commit after a failed `git add`. The commit was amended locally before landing.

Expected: after landing, the closeout reads the placement module's removal steps, runs them, and reports the removal. Learn runs its completion checklist before it reports. Each command is checked for exit status before the next one runs.

## Why it keeps happening

The done skill names the placement module for Step 3 but does not repeat its removal steps. The agent relied on memory for the sequence and treated the task list as the end condition. Learn's modules are long, and the agent did not map each checklist item to a result before ending.

## Coverage

The worktree and branch teardown part, and the Step 5 report of the removal, are covered by the open plan docs/history/plans/2026-12-17-done-primary-visibility.md. The learn completion check and the command-chain check are covered by the entry docs/history/prompts/plan/2026-12-17-closeout-learn-completion-and-command-checks.md.

## Trigger to revisit

A closeout that reports complete while a worktree, branch, or learn checklist item is still open. Fix options: repeat the removal and transfer steps inside the done skill's Step 3, or add a closeout check that lists the worktrees and branches the run created and fails while any remain.
