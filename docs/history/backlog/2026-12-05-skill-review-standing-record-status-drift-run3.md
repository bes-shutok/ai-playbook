---
worth: yes
reason: weekly-skill-review run 3 semantic pass found two standing records presenting retired duties as current, with no retirement or correction marker (directive D-11's 01:53 restore clause and the review-metrics-log header discipline)
where: docs/maintenance/operator-directives.md, docs/maintenance/review-metrics-log.md
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: standing-record status drift (D-11 restore clause, review-metrics-log discipline)

## Observed versus expected

- **Skill/step:** `docs/maintenance/operator-directives.md` D-11 (lines 116-124); `docs/maintenance/review-metrics-log.md` header (lines 1-3)

**Observed:** (a) directive D-11 (issued 2026-10-09) still presents the 01:53 authoring cadence's "restore is owed by a fresh/interactive operator chat" as a current duty, with no witness correction since 2026-10-10, roughly eight weeks dark; sibling D-4 recorded each of its restorations and disappearances, so the home's own convention shows what an updated record looks like. (b) the review-metrics-log header presents live append discipline ("Aggregates only; per-run reports live under `~/.ai-playbook/review-telemetry/reports/`"), but its producing pass and script (`summarize_review_stats.py`) were removed from the weekly-measurement-rider by e7abdec40 (2026-11-22) with no retirement marker anywhere; nothing appends to the log anymore.

**Expected:** (a) one listing read verifies whether a 01:53 recurring carrier exists; the D-11 record gains a correction line recording restoration (with the automation id as witness) or marking the cadence clause suspended pending operator decision, per the directives home's own record format. (b) the review-metrics-log header gains a one-line retired/dormant status naming the removing change, or the log moves to history with a pointer.

**Witnessed cost:** a session honoring D-11 arms a cadence the operator may no longer want, or reports a restore duty that expired months ago; a reader of the metrics log expects new aggregates that will never come.

## Root area

Record maintenance: removals and expiries in standing records land as edits to the producing surface without sweeping the records that present the removed duty as live.
