---
asked: 2026-12-12
for: []
answer: "1"
---
# Question: How should cleanup handle a refusal before its task-index run becomes terminal during an outage?

## Words used

- **Task-index run:** the database record for a launched child and its status.
- **Terminal event:** the task-index timestamp written when a child run ends.
- **`outcome_checked_at`:** an existing child-row timestamp selected as the terminal evidence retention anchor.
- **Reader window:** the 24-hour period after a failed task-index run ends when the liveness check can use its child row.
- **Gate-refusal row:** the child state entry written when a gate stops a branch landing.
- **Preterminal refusal:** a gate refusal recorded before its own task-index run has ended.
- **`docs/history/plans/2026-12-12-child-ledger-lifecycle-cleanup.md`:** the plan whose execution is waiting for this decision.
- **`agents/skills/maintenance/template-unblock.md`:** the instructions that currently write the gate-refusal row.
- **`Seen: 69`:** the count of recent history items on the plan's scoped surfaces.
- **`.ai-playbook/reviews/2026-12-12-plan-review-child-ledger-lifecycle-cleanup-r14.md`:** the review record that found the early-release risk.
- **`.ai-playbook/reviews/2026-12-12-plan-review-child-ledger-lifecycle-cleanup-r15.md`:** the review record that found the outage-growth risk.

## Options

Recommended: Option 1.
Why: It keeps the full reader window and adds no dispatch hold. Rows can grow during a long outage.

1. Retain each refusal row until its terminal event is readable. Then stamp it and keep it through the full reader window. Cost: repeated refusals can grow the ledger during a long outage.
2. Stamp the refusal with local time and release it after 24 hours, even if the task index is unreadable. Cost: if the terminal event is later, cleanup can remove evidence before the reader window ends.
3. Stop dispatching new children while an unobserved refusal remains, then resume after the event is readable. Cost: maintenance pauses during the outage and this adds a new dispatch hold to the plan.

## What happened

On 2026-12-12, execution found a timing gap in `docs/history/plans/2026-12-12-child-ledger-lifecycle-cleanup.md`. The `agents/skills/maintenance/template-unblock.md` instructions tell a child to record failure before it exits. The task-index event is written after exit. The plan uses `outcome_checked_at` as the 24-hour evidence anchor. That field cannot hold an event timestamp before the event exists.

Plan review r14 found that a local refusal timestamp can expire before the later reader window ends. Plan review r15 found that waiting for the event can let rows accumulate during a long outage. See `.ai-playbook/reviews/2026-12-12-plan-review-child-ledger-lifecycle-cleanup-r14.md` and `.ai-playbook/reviews/2026-12-12-plan-review-child-ledger-lifecycle-cleanup-r15.md`.

## Why it matters

The cleanup needs both a safe release time and a way to bound storage during an outage. A local time can be too early for the reader. Waiting for the event can retain rows for an unbounded time.

## What I tried

- Cause check: `Seen: 69` across the plan's scoped surfaces. The refusal writer runs before its task-index record ends. The reader window starts at the later event. One existing field must anchor the window. The cause is this timing difference.
- Level: mechanism. The plan needs a clear owner for the first refusal update and the later terminal observation.
- Self-made: yes. The maintenance instructions write a terminal outcome before the task-index run ends. The selected retention rule needs the later event time.
- Delete option: remove the task-index evidence window and release by the retry window alone. This can lose a failed run that the strand-liveness reader still needs after an outage.
- Option 1 avoids early deletion without new machinery, but it does not bound storage during a persistent outage.
- Option 2 bounds storage without new machinery, but it can delete evidence inside the selected reader window.
- Option 3 can bound refusal growth and preserve evidence. It adds a dispatch hold and pauses maintenance. That work extends the plan's scope.

## Examples

1. Before: the task index is unavailable and a refusal row has no terminal timestamp. After: cleanup keeps it. Once the event is readable, cleanup stamps the row and starts 24 hours. A continuing outage can accumulate rows.
2. Before: a refusal has a local timestamp, but the task index stays unavailable for 24 hours. After: cleanup releases it. If the event was later, the reader window can still be open.
3. Before: one refusal row is waiting for its terminal event. After: maintenance dispatches no new child until the event is readable, then cleans and resumes. The outage reduces maintenance throughput.
