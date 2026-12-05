---
asked: 2026-12-05
for:
  - docs/history/plans/2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md
answer: "1"
---
# Question: May the plan add a repair path for completed child records with missing fields and keep the checker strict?

## Words used

- **Child record**: one entry in the maintenance state that tracks a plan or execution session.
- **Completed record**: a child record whose outcome already says the work ended.
- **Repair path**: a permitted state writer that fills missing fields while preserving the record's owner, target, start time, and outcome.
- **Writer permission**: one sanctioned writer class allowed to change the maintenance state.
- **Checker**: `scripts/scheduler_state_verify.py`, the read-only check for the documented state shape.
- **State schema**: the required fields for each child record, shown in `agents/skills/maintenance/state-file.md`.
- **Scheduler state file**: `.ai-playbook/scheduler-state.json`, the local record of maintenance decisions and child work.
- **In-session run**: work performed by the current maintenance session, rather than a scheduled child.
- **Retention window**: the newest 20 child records kept in the state file.
- **Failure cap**: the rule that detects repeated unsuccessful child work.
- **UTC**: Coordinated Universal Time, used for the timestamps below.
- **T1**: a surface has at least three related backlog items or plans in the last 60 days.
- **T2**: the harness built the failure and the fix adds machinery.
- **Machinery**: a new gate, check, validator, writer permission, or duty sentence.
- **Root-cause family**: a catalogued shape of recurring failures, labeled A through H.
- **`agents/skills/maintenance/state-file.md`**: the maintenance state contract and write instructions.
- **`scripts/scheduler_state_verify.py`**: the read-only checker for the state file.
- **`requested_at`**: the requested fire time, or null when none applies.
- **`fire_at`**: the final scheduled time, or null for in-session work.
- **`outcome_checked_at`**: the time the child outcome was checked, or null when unknown.
- **`progress_mark`**: the last recorded progress stamp, or null when none exists.
- **`resume_count`**: the number of times the child work resumed.
- **`outcome_reason`**: the recorded reason for a child outcome, or null when no reason applies.

## Options

Recommended: Option 1, approve a narrow repair path.
Why: The checker fails on six completed records. It stays red until retention removes them.

1. **Approve a narrow repair path.** The plan may add one writer permission. It would fill only missing fields on completed records. It would use documented defaults or recorded evidence. It must preserve each record's owner, target, start time, final outcome, and note. The plan will also clarify the existing write instruction. Cost: one new permission and a small amount of ongoing maintenance text.
2. **Keep the existing writer permissions.** The plan may clarify the current write instruction. Old malformed records will stay until normal retention removes them. The checker stays red while they remain in the retention window.
3. **Remove the checker.** This makes the current report green by removing the read-only check. Risk: later malformed state and schema drift will pass without detection.

## What happened

On 2026-12-05 at 19:58 UTC, the checker reported six completed records with missing required fields. They are entries 10, 13, and 15 through 18 in the scheduler state file. The earliest shows 17:41 UTC. The latest shows 19:40 UTC. Each is an in-session authoring run. The state schema lists 15 required keys. The check lists the same keys. The entries lack fields such as `requested_at`, `fire_at`, `outcome_checked_at`, `progress_mark`, `resume_count`, and `outcome_reason`.

## Why it matters

The check correctly flags incomplete records. The listed state writers cannot repair a completed record from another session. These six records keep the check red. Missing outcome fields also weaken retry, progress, and failure-cap decisions.

## What I tried

A fresh recurrence scan found 20 matching items across the state-file module and checker. The source backlog row was excluded. Expected: each written record matches the documented schema. Observed: six completed entries miss fields, and the checker reports them. The write instruction says to record a standard entry. The full field list appears elsewhere in the state schema. The likely cause is the missing detail at the write point. The harness owns the write instructions and the failing records. T1 is yes. T2 is yes if the plan adds the proposed writer permission. The scope stays within the item's recorded surfaces. No root-cause family in the A-to-H catalog fits this write-time instruction gap.

Two alternatives were checked. First, the checker might be stale or stricter than the state contract. Its 15 required keys match the schema example, so this explanation is dropped. Second, a later edit might have removed fields from valid entries. The six records tie the missing shape to in-session authoring runs, but no separate edit evidence appears. This explanation is not proven. The write-time gap is directly visible. The delete option is to remove the checker. That would hide the defect instead of fixing it.

The full repair is not lean. It adds a writer permission. The only incident evidence is from this repository. The admission rule needs an external incident or an answered operator question for new machinery. The forward-only option avoids new machinery. The checker still fails until retention removes the malformed records. The repair would restore the six records if approved. Future instruction changes alone would leave them incomplete.

## Examples

- **Option 1:** Before, six completed records fail the check. After, the permitted writer fills missing fields from defaults and evidence. The check passes, and future writes follow the full shape.
- **Option 2:** Before, six records fail. After, new records are complete. The checker remains red until retention removes old entries.
- **Option 3:** Before, the checker reports missing fields. After, the checker is gone. Future malformed records remain invisible.
