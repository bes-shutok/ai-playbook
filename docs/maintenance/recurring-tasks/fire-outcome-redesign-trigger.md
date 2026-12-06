```toml
id = "fire-outcome-redesign-trigger"
kind = "trigger"
```

# Recurring task: fire-outcome redesign trigger

This standing trigger carries the 30-day read-layer redesign trigger for `scripts/maintenance_fire_outcomes.py` that the operator approved on 2026-11-25. It was relocated here on 2026-11-28 from the question file `docs/history/questions/2026-11-24-fire-outcome-script-recurrence.md`; that file was removed under the question-file disposition rule once this file became the answer's durable verbatim home. The header's `kind` sits outside the registry consult's closed set (`audit|rider`; see the maintenance skill's survey arms), so the consult skips this file each turn with the reason recorded and never dispatches it as a cadence lane; the trigger is conditional, so the header carries no `cadence_days`.

## Trigger rule

A seventh defect row on `scripts/maintenance_fire_outcomes.py` landing within 30 days of the fix starts the read-layer redesign without a new question. The 30-day horizon reads as before 2026-12-24, the date the removed question file's Examples section pinned (recovery: docs/history/plans/completed/2026-11-28-question-file-disposal-regrowth-stop.md Task 5). Measure the recurrence counter with `scripts/py_guard.sh python3 scripts/cause_check.py seen --repo . scripts/maintenance_fire_outcomes.py` (it counts the defect rows and plans naming the surface in the last 60 days; the newest counted defect row must land inside the 30-day horizon for the trigger to fire, so the raw count alone never meets the trigger).

## Decision record

Decision record (2026-11-25, operator, interactive; question file `docs/history/questions/2026-11-24-fire-outcome-script-recurrence.md`; deciding evidence: the 2026-11-24 post-fire verification read that nearly recorded a live carrier as lost, carried by the origin row `docs/history/backlog/2026-11-24-fire-outcome-read-misses-running-census-row.md` and the declined author-lane entry, both preserved in git history as the fix's design input). The operator's answer, carried verbatim:

Fix now + 30-day redesign trigger (2026-11-25, interactive): the pending targeted fix - the keyed read separates a still-running carrier from a truly missing record before any lost-run verdict, and the shared cross-record session link is demoted to ambiguous - is approved to land as a plan; the declined 2026-11-24 entry and origin row return from git history as its design input. The 30-day trigger is approved with it: a seventh defect row on scripts/maintenance_fire_outcomes.py landing within 30 days of the fix starts the read-layer redesign without a new question. Answered interactively 2026-11-25.
