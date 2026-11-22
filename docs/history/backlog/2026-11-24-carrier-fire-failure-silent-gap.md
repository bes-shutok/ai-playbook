---
worth: yes
reason: scheduled carriers that fail at fire time leave no durable record, so the memory index and liveness citations keep reporting them as pending coverage
where: agents/skills/maintenance/zcode.md
added: 2026-11-24
seen: 29
level: cause
---
# Backlog: a carrier that fails at fire time leaves the fleet state lying about coverage

- **Skill/step:** the scheduling recipe and memory-convention surfaces (`agents/skills/maintenance/zcode.md`, the scheduling primitives and liveness duties; the memory index arm-record convention)

## Observed versus expected

Observed (2026-11-23, one day): two scheduled one-shot carriers failed at fire time with no durable
trace. automation-f6ef2b26 (05:30 WET) died in a `turn.failed` app-log event; no session record
survives it, and the 05:50 execution session's final report still cited it as live coverage for
the day. automation-2c529783 (06:00 WET) produced a session that errored at its startup turn
(two turns total, no work), and its memory index row still reads "fires 06:00 WET 2026-11-23
... scheduled not executed" with no fired-or-failed record anywhere. The same window left two
more stale arm-record notes: the a33f9cbe and 68574c3e rows near the index top still say
"scheduled not executed" while their FIRED COMPLETE records sit at the index tail (appended per
the append-first convention, the stale notes never cleared). The app log records 37 `turn.failed`
events and 33 background turn failures for the day, plus 887 retried model requests, so the
failure class is not rare. Expected: a carrier's memory record reflects its actual outcome once
the outcome is observable, and a session citing armed carriers as liveness coverage verifies the
cited carrier's last outcome first.

## Suggested disposition (skip recorded; hygiene executed)

Investigate disposition: skipped, machinery-quarantine. The reconciliation-duty arm (a standing
duty sentence making every liveness citation outcome-verified and every fire observation clear the
arm record) adds machinery on a surface whose recurrence-arbitration is already spent, and the
machinery-admission protocol names no witnessed incident outside this repository; this row is the
incident record to cite if the class re-bites. The hygiene arm needed no row: the 2026-11-24
session-patterns harvest cleared the three stale arm-record notes and corrected the errored
carrier's record directly in the memory index (sanctioned targeted edits), so the specific false
records named above are fixed.

## Why it keeps happening

Why chain: provider-side failures kill carrier sessions at startup before any duty runs (symptom);
the arm-time memory record is written by the scheduling session and the fired-time record is
written by the fired session, and when the fired session dies at turn one nobody writes either
(mechanism); no reconciliation step compares armed-carrier records against observable fire
outcomes, and the append-first convention leaves the stale note standing beside the fresh record
(cause).
