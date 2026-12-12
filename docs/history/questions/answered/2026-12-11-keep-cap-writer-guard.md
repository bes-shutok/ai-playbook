---
asked: 2026-12-11
for: []
answer: "2"
---
# Question: Should I keep the child ledger's 20-row cap, replace it with lifecycle cleanup, or remove the ledger?

## Words used

- **Child run:** a maintenance worker session. It may author or execute a plan, audit or re-triage repository work, do ad-hoc work, or unblock a plan.
- **Child ledger:** the `children` array in `.ai-playbook/scheduler-state.json`, with one row per child run or creation permit.
- **Children array:** the list of child ledger rows in the scheduler state file.
- **In-session child:** a worker run performed in the current session; it has no scheduled automation ID.
- **Creation permit:** a temporary ledger row that reserves a target before worker creation and is finalized after the create attempt.
- **Lane guard:** the maintenance check that prevents conflicting or duplicate workers from running on the same target.
- **Failure cap:** the maintenance check that stops further scheduling after repeated child runs fail to make progress.
- **Retention cap:** the maximum number of child-ledger rows kept; 20 rows are allowed.
- **Safe prune:** remove a terminal row that no lane, liveness, permit, or retry decision needs.
- **Write-side guard:** code that prevents a successful append from leaving more than 20 rows, after safe pruning.
- **Runtime-specific limit:** a limit imposed by one agent or scheduling runtime, rather than a shared data-retention rule.
- `fire_at`: the recorded time when a scheduled child is due to start.
- `G1a` and `G1e`: the authoring and execution lane guards in `agents/skills/maintenance/guards.md`.
- `G2`: the failure-cap guard in `agents/skills/maintenance/guards.md`.
- `ZCode`: the scheduling runtime whose automation actions are described in `agents/skills/maintenance/zcode.md`.
- `scripts/scheduler_state_verify.py`: the read-only checker for the scheduler state file.
- `scripts/maintenance_fire_outcomes.py`: shared code that appends child rows, creates child permits, and trims safe old rows.
- `children keep-cap exceeded: 21 entries recorded, cap 20`: the verifier finding when the array has 21 rows.
- `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`: the record of two writes that exceeded the cap.
- `docs/history/plans/completed/2026-09-13-maintenance-scheduler-skill.md`: the original maintenance scheduler plan that introduced the 20-row retention cap.

## Options

Recommended: Option 2.
Why: The ledger supports live coordination, and some completed rows still carry recent evidence. The policy preserves terminal rows inside a 24-hour fire-time window for retry lineage. This makes immediate deletion unsafe. It does not show that a fixed cap of 20 is needed. First define the row lifecycle and identify every reader after completion.

1. Keep the ledger and the 20-row cap. Plan a write-side guard for every append path. This preserves current retention behavior. Cost: new code to maintain. The exact choice of 20 has no recorded rationale. Safe trimming can defer dispatch when all rows are protected.
2. Keep the ledger, remove the numeric cap, and define lifecycle cleanup. Retain active runs and unresolved permits. After completion, remove a row only when lane, outcome, and retry readers no longer need it. The current code protects terminal rows with a parseable `fire_at` for 24 hours. Cleanup must preserve or replace that evidence. Cost: update every writer and reader. Missed cleanup can accumulate rows. Early cleanup can lose retry or completion evidence.
3. Remove the ledger and replace its consumers with other evidence. This removes the retention rule. Cost: broad redesign. In-session children lack automation-listing entries, so their lane and outcome evidence needs another source.

## What happened

On 2026-12-09, two writes checked the `children` array before appending. Each checked for at most 20 rows, then left 21. `scripts/scheduler_state_verify.py` reported `children keep-cap exceeded: 21 entries recorded, cap 20` and failed. The checker is read-only; it does not trim the file. Each write was repaired by removing an old terminal row after confirming it was safe to prune. The recurrence is recorded in `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`.

The original maintenance scheduler plan first sets the 20-row cap: `docs/history/plans/completed/2026-09-13-maintenance-scheduler-skill.md`. It gives no reason for the number. The current rule keeps the newest 20 rows. Writers preserve unresolved permits and rows needed for lane or liveness decisions. If no row is safe to prune, the append and child creation are deferred.

## Why it matters

The maintenance workflow uses the ledger. `G1a` and `G1e` read rows to see if work is in flight. The Step 1 outcome check reads pending rows. It records progress or failure. `G2` stops scheduling after repeated failures. Child permits reserve a slot during worker creation. These uses help prevent duplicate work and expose failed or unfinished workers. An in-session execution row is one example. It can name a plan target, have no automation ID or fire time. It stays pending until its outcome is recorded.

The 20-row number bounds retained history. It does not cap ZCode tasks. In-session children also use the array and have no automation ID. The workflow has a separate concurrent-worker limit. Shared append helpers already trim safe rows. The reported writes checked first and still left 21. Removing the cap alone does not force growth if writers also delete rows. However, no general “delete on completion” rule exists today. Some completed rows remain for up to 24 hours as retry-lineage evidence.

## What I tried

- The original plan and current rule set 20 as a shared retention cap. Neither links it to ZCode task limits or explains the number.
- Current consumers use rows for lane occupancy, outcomes, failure counts, and unresolved permits. In-session workers have no automation-listing entry.
- `scripts/maintenance_fire_outcomes.py` trims safe rows and defers when none can be pruned. The reported writes bypassed that path and checked before appending.
- A write-side guard is new machinery. The recurrence is from this repository, so the admission rule does not support adding it on that evidence alone. Lifecycle cleanup also needs a complete reader-and-writer map before its rule can be designed.

## Examples

1. **Keep the ledger and cap; add a guard.** Before: 20 rows include one pending child and 19 old rows. A new append must preserve the pending row. It may prune only a safe terminal row. After: the write leaves 20 rows, or defers when no safe row exists. A pre-append check can still miss the 21st row.
2. **Remove the cap and clean up by lifecycle.** Before: an execution row is pending. The run finishes and its outcome is recorded. After: keep the row only while a reader needs it. A terminal fire-time row remains useful during the 24-hour retry window. Alternatively, move that reader to another source. With complete cleanup, storage can track active work plus the evidence window.
3. **Remove the ledger; replace its consumers.** Before: a pending in-session execution row holds its lane. After: the automation listing cannot show that run. Another source must prevent duplicate work and record its outcome.
