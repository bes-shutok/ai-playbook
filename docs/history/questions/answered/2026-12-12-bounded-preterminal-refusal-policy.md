---
asked: 2026-12-12
for: []
answer: "I don't like pausing and stopping idea. Why can't the same agent take and fix the refusal instead as a blocker to the plan? I'd rather prefer active attempt to solve the problem rather then asking operator to act each time.\nWe should always prefer active problem solving if possible, operator should only be ever asked if there is a real conuncdrum or uncertainty how to move on.\nmoreover, can we get rid the source of refusal or at least mark it as a potential blocker not helper for removal"
---
# Question: Should the plan pause new work while a refusal has no readable end time?

## Words used

- **Refusal row:** the child-ledger entry written when a gate stops a branch landing.
- **Child ledger:** the scheduler state's `children[]` rows for child runs and creation permits.
- **Task-index event:** the stored end time for a launched child run.
- **Unobserved refusal:** a refusal row whose task-index event is not readable yet.
- **Dispatch hold:** a rule that stops starting new child work until a condition clears.
- **Reader window:** the 24-hour period after a failed task-index run ends when the liveness check can use its child row.
- **`outcome_checked_at`:** an existing child-row timestamp selected as the terminal evidence retention anchor.
- **`docs/history/plans/2026-12-12-child-ledger-lifecycle-cleanup.md`:** the plan whose execution is waiting for this decision.
- **`docs/history/questions/2026-12-12-preterminal-refusal-retention.md`:** the earlier operator decision that selected retention until the event is readable.
- **Option 1:** pause new child work while any refusal is unobserved.
- **Option 2:** keep the plan parked while its owner designs another bounded evidence policy.

## Options

Recommended: Option 1.
Why: It preserves the full reader window and bounds new refusal rows by work already in flight.

1. Add a dispatch hold while an unobserved refusal remains. Cost: maintenance can pause for the full outage, and it can stay paused if the event never becomes readable.
2. Keep the plan parked while its owner designs a bounded evidence store and reader rule. Cost: the plan is delayed and may need a wider implementation scope.

## What happened

On 2026-12-12, the fresh plan review found that the chosen policy retains each refusal without `outcome_checked_at` until the task-index event becomes readable. The plan also removes the child-row count cap and permits dispatch to continue. The review therefore found that refusals can accumulate without a bound during a long outage. The operator selected the retention tradeoff in `docs/history/questions/2026-12-12-preterminal-refusal-retention.md`, but the review readiness rule still blocks an unbounded resource path.

## Why it matters

Without a bound, the child ledger can grow until scheduler-state reads or writes become unusable. A local release time can remove evidence before the reader window closes. A dispatch hold or a different bounded evidence design can preserve the reader window and limit additional rows.

## What I tried

- Cause check: Seen was 69 for the plan's scoped surfaces. The gate-refusal writer runs before its task-index event exists. `outcome_checked_at` cannot use that event time until the event is readable. Removing the count cap while retaining unobserved rows and continuing dispatch leaves no release boundary.
- Level: cause. The producer's refusal write precedes the reader's terminal event, so the lifecycle needs a bounded policy for that interval.
- Self-made: yes. The maintenance instructions write the refusal before the task-index run ends; this plan removes the cap that currently bounds retained rows.
- Delete option: remove task-index failure evidence and release by retry age alone. This can lose a failed run that the strand-liveness reader still needs during its 24-hour window.
- Option 1 keeps the full evidence window and bounds additional refusals by in-flight work, but can stop maintenance until recovery.
- Option 2 keeps the work held while a bounded evidence design is developed, but delays this plan and can expand its scope.

## Examples

1. Before: a refusal has no readable task-index event, and new children continue to start. After: the dispatch hold stops new starts until the event is readable. Existing in-flight children can finish, so their number bounds additional rows.
2. Before: the retention rule has no release time and no dispatch bound. After: the plan stays parked until a bounded evidence store and reader rule are designed. The change takes longer and may touch more paths.
