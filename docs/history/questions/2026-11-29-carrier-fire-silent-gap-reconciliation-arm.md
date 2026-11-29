---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-24-carrier-fire-failure-silent-gap.md
  - docs/history/plans/2026-11-30-carrier-fire-failure-silent-gap.md
answer: "Q1 -1"
---

# Question: May the fire-outcome census also reconcile the memory index's stale liveness records?

## Options

1. (Recommended) Approve the census extension: the survey's existing post-fire verification census gains a bounded reconciliation pass over the memory index's armed, paused, and in-flight liveness records, matching each record against the fire ledger and the plans root (its target plan archived, absent, or its resume carrier long fired), and appending the existing keyed correction entry shape beside the stale record; the cost is a bounded extension of an existing arm on harness surfaces (the survey module and the fire-outcomes script), no new task, field, or duty sentence.
2. Approve a periodic hygiene task instead: a registry audit task sweeps the same records on its weekly cadence; the cost is a new recurring task plus audit-charter growth, and a stale record can sit for up to a week before the sweep reaches it.
3. Decline: keep today's manual hygiene (targeted edits when a session happens to notice); the cost is that stale records persist for days to weeks, and a live session can cite a dead carrier as coverage, as the row witnessed on 2026-11-23.

## What happened

Backlog row docs/history/backlog/2026-11-24-carrier-fire-failure-silent-gap.md (filed 2026-11-24, `seen: 29`, recorded skip machinery-quarantine): scheduled carriers that fail at fire time leave no durable record, so memory-index liveness records keep claiming coverage they no longer have. The row's witnessed day (2026-11-23): two one-shot carriers died at fire time with no trace, and the 05:50 execution session's closing report still cited one of them as live coverage. The trigger census re-measures `seen: 28` today for agents/skills/maintenance/zcode.md (the row records 29).

Fresh instances verified on disk today (2026-11-29): the memory index still reads automation-41ea4420 "FIRED 2026-11-21 IN FLIGHT ... inter-review workers running; do NOT redo" over a plan that sits archived in docs/history/plans/completed/ since 2026-11-20; automation-5dd420ac "PAUSED quota wall ... resume via automation-bcb796f1" and automation-a51dee16 "PAUSED ... resume automation-2bd671a2" over plans landed 2026-11-06 (resume carriers fired 2026-11-07); automation-a3a0d400 "PAUSED ... REMAINING rebase, land-worktree, teardown; worktree KEPT" over a plan archived 2026-11-07, its worktree since reaped by the 2026-11-28 residue census; automation-17c2e9b0 "fires 05:36 WET 2026-11-22 ... scheduled not executed" with no fired, failed, or dropped record anywhere. The scheduler state file adds a state-side twin: two conflicting one-shot-fire-outcome notes for the same (automation_id, scheduled_at) key written today (error=none, then error=unknown).

## Why it matters

These records are the liveness evidence later sessions read: a session citing armed or paused records as coverage can proceed under a carrier that is dead, and a do-NOT-redo record over finished work makes the operator re-adjudicate completed plans. The class is not rare: the row's witnessed day logged 37 turn.failed events in the app log, and the correction machinery only repairs a record when a later session happens to notice the contradiction.

## What I tried

The keyed machinery already landed covers only keyed one-shot armed lines: the post-fire verification arm writes outcome notes and `fire-outcome-correction|` memory entries with read-side suppression, plus the zero-turn census and the dropped-carrier disposition. None of it reads the un-keyed record shapes (PAUSED, IN-FLIGHT narratives, armed lines without a scheduled_at key) or recurring-carrier failures, and no existing task sweeps them. The 2026-11-24 investigate pass recorded skip machinery-quarantine: any standing reconciliation is machinery on a liveness surface, the lean rule's zero-growth condition cannot be met, and the machinery-admission protocol admits in-repo incidents only through an answered question file, which is this ask.

## Examples

Option 1 before: the survey's census reads one-shot keys and stops; the four stale records above survive until a human notices. After: the same census pass also lists the armed/paused/in-flight records, matches each against the ledger and the plans root, and appends the keyed correction the existing suppression rule already honors. Option 2 before and after: same records, swept weekly instead of per survey. Option 3: the records stay until manual hygiene, as they have since 2026-11-06.

## Words used

- liveness record: a memory-index entry that claims a carrier is armed, paused, or in flight (the "scheduled not executed", PAUSED, and IN FLIGHT shapes).
- fire ledger: the task-index store the post-fire verification arm already reads for one-shot outcomes.
- keyed correction: the `fire-outcome-correction|` memory entry shape whose read-side suppression is already landed.
- census: the survey's existing post-fire verification census pass (scripts/maintenance_fire_outcomes.py).
- machinery-quarantine: the recorded skip reason from the row's 2026-11-24 investigate disposition, lifted only by an operator answer.
- fire-outcome-correction|: the keyed memory-entry prefix the post-fire verification arm writes beside a stale record; the landed read-side suppression rule reads it.
- seen: N: the trigger census count for the dispatch-ladder surface; the row records 29 at its 2026-11-24 filing, and this question's re-measure printed 28.
