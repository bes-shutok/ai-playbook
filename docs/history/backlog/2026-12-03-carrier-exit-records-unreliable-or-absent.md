---
worth: yes
reason: four exit-recording failures in one night: two succeeded-no-landing carrier exits wrote nothing, one parent slot silently skipped, and two durable records attributed the wrong automation id or fire time; none was visible without ledger archaeology
where: agents/skills/maintenance/survey-arms.md (post-fire verification arm), agents/skills/maintenance/duties-core.md (closing report)
added: 2026-12-03
seen: 1
level: cause
plan: docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md
---
# Backlog: carrier exit records are absent or misattributed

## Observed versus expected

Expected: every carrier exit is visible in the state file with the right automation id, fire time, and outcome, so later turns and the operator read the night from records instead of the fire ledger. Observed (2026-12-03 night): the 01:00 exec carrier ran 15.6 minutes to a ledger outcome of succeeded, landed nothing, and wrote no state or memory record; the 03:12-fired one-shot's ledger session ran 8 minutes to succeeded with no landing and no note, while the plan it nominally owned was executed by a different session whose state note and memory note credited the same automation id with a 04:48 fire the ledger never recorded; the recurring parent produced no run row for its 02:15 slot (paused at the time, the re-enabling actor unresolved); and that same one-shot record was moved off its 04:48 cron slot to 03:12 by an actor no record identifies.

## Why it keeps happening

Carrier closing reports carry no obligatory outcome note when the run lands nothing, so a no-op exit is indistinguishable from a dropped one without querying the ledger; note writers derive automation ids and fire times from session context instead of the ledger row, so delivered-into-another-session fires and late deliveries inherit wrong attributions; and record mutations (reschedules, re-enables) leave no attribution trail.

## Candidate directions

Require every carrier's closing report to write its outcome note (landed or no-op plus the reason) to the state file notes through the existing bounded helper; flag succeeded-with-zero-landings as a finding class in the post-fire verification arm; derive automation id and fire time for any durable record from the ledger row, never session context; and append an attribution note naming the mutating session whenever an automation record is rescheduled or re-enabled. Each arm is a duty-sentence refinement of existing machinery, not a new gate. Keep-as-is is the rejected baseline; it prices one invisible idle per no-op exit and permanent attribution drift in durable records.
