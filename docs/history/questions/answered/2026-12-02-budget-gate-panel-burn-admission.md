---
asked: 2026-12-02
for: []
answer: "sure"
---

# Question: Should the execution budget gate add a report-only estimate of review-panel quota burn before launching a multi-worker review?

## Options

- Add report-only estimates before multi-worker reviews; keep them advisory until a true catch and a later review. Recommended because it measures the missing input without changing pause decisions.
- Keep current thresholds and clarify wall-time wording; a review wave could still exhaust quota after a continue decision.

## What happened

On 2026-11-27, the execution budget gate read 52% used with 161 minutes to reset. It chose to continue. Four of five workers stopped at the usage wall about 14 minutes into review. The record estimates four relaunches after reset spent about 3.0 million tokens.

On 2026-12-01, another one-task plan crossed quota windows during review and landing. It reached 95% account-wide before landing. The events are recorded in `docs/history/backlog/2026-12-02-budget-gate-review-panel-burn-pricing.md`.

## Why it matters

The current check can approve a review wave using only the quota reading. Planned review work may consume the remaining window. Workers can stop mid-review and spend substantial quota on relaunches. The run can remain unfinished.

## What I tried

The cause pass found a missing connection. The plan format can include review-worker hours in its total. The execution gate does not compare planned review work with remaining quota.

Commit `84b29bb66` introduced the gate in `agents/skills/execute-plan/run-setup.md`. The earlier review-cost change updated `agents/skills/plans/plan-format.md`, not the execution gate. `scripts/cause_check.py seen` reports 11 records for the execution setup surface in 60 days. Recurrence trigger T1 fires. The harness authored the gate. A new pre-launch estimate adds machinery, so trigger T2 also fires.

No open plan prescribes this remedy. `docs/history/plans/2026-12-02-amendment-origin-header-promotion.md` mentions the setup file only as a shared landing-lock surface.

Deleting the pause gate removes its protection against quota exhaustion and discards its resume path. Keeping it unchanged preserves that protection but leaves the observed gap.

Clarifying the wall-time line does not compare planned review work with available quota. It does not fix the cause. A pre-launch estimate is a new duty sentence and therefore machinery. No outside-project witness is recorded.

The repository allows a warning-only first landing. Promotion requires a true catch. The two quota incidents occurred within five days, but broader catch frequency is unknown. A false positive costs one extra advisory reading, with no pause. An answered operator question can witness the first landing. Review the warning by 2027-03-02. This run cannot authorize the new duty without the operator's answer. Root-cause ask condition A1 applies.

## Examples

- Before: the gate reads the current quota window and returns “continue” without estimating the review wave.
- After option one: the gate reports a review-wave estimate before launch. Existing pause thresholds still control whether the run pauses.
- After option two: the gate keeps its current quota thresholds. The wall-time sentence clarifies that elapsed clock time is compared with the declared execution total.

## Words used

- `agents/skills/execute-plan/run-setup.md`: the execution workflow instructions that contain the quota pause gate.
- `agents/skills/plans/plan-format.md`: the plan instructions that describe how to estimate execution work.
- `docs/history/backlog/2026-12-02-budget-gate-review-panel-burn-pricing.md`: the record of the quota incidents being investigated.
- `docs/history/plans/2026-12-02-amendment-origin-header-promotion.md`: an open plan that mentions the execution setup file for a separate landing-lock concern.
- `scripts/cause_check.py`: the command that counts related records and checks question files.
- `84b29bb66`: the commit that introduced the execution setup quota gate.
- `T1`: the root-cause trigger for repeated records on the same surface.
- `T2`: the root-cause trigger for adding machinery to a mechanism the harness built.
- `A1`: the root-cause ask condition for a fix that adds machinery or grows the harness.
- Report-only estimate: a displayed forecast that does not change the pause decision.
- True catch: an observed case where the estimate would have warned about insufficient remaining quota.
- Quota window: the account's five-hour usage allowance before its next reset.
- Machinery: a gate, check, validator, receipt, seal, pin, ledger, or required duty sentence.
