---
worth: yes
reason: weekly-skill-review run 3 semantic pass found the fire-outcome redesign trigger mixing a 30-day firing horizon with a 60-day counting window, leaving the firing condition ambiguous between the two
where: docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: fire-outcome trigger's window wording is ambiguous

## Observed versus expected

- **Skill/step:** `docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md:12`

**Observed:** the trigger rule mixes two windows: the redesign fires when a seventh defect row lands "within 30 days of the fix", but the recurrence counter is measured with a 60-day `cause_check.py seen` window, and the closing clause "a new defect row must land inside the window for the trigger to fire" does not name which window it means; a reader can apply either.

**Expected:** the firing clause names its window explicitly (for example "a new defect row must land inside the 30-day horizon"), keeping the 60-day counting window as the measurement instrument only.

**Witnessed cost:** the trigger is the operator-approved automation gate for a redesign; a mis-read fires it one month late or evaluates the wrong window, either way silently changing when the redesign decision happens.

## Root area

Task-body wording: the trigger condensed an operator answer that carried both windows and kept two "window" nouns without disambiguation.
