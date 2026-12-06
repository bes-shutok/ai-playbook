---
worth: yes
reason: an in-session dual serving idles the authoring lane during exec-lane background validation windows while eligible plan entries wait; witnessed 2026-12-06 (a required-suite execution ran 8 induced-load full-file reproduction runs across roughly 9 minutes and an 8-run proof window on top, with six unclaimed eligible plan-lane entries untouched, quota at 67-83 percent used)
where: agents/skills/maintenance/decisions.md (Step 3 dual lane decisions; in-session dispatch modes); agents/skills/execute-plan/SKILL.md (validation waits)
added: 2026-12-06
seen: 1
level: cause
---
# In-session dual serving idles the authoring lane during exec validation waits

## Observed versus expected

Observed: a dual-mode interactive session executing a plan runs long exec-lane validation windows as blocking boundaries (background load runs, multi-attempt reproduction proofs, full-file suite runs of a minute or more each). During those windows it records waiting states ("standing by for the reproduction run set") and picks no authoring work, so the authoring lane's eligible entries wait out the exec-lane's wall-clock validation time on a session with abundant quota and context headroom.

Expected: the work-conservation rule the operator set (work until no tasks or the 5h wall) reads a background validation wait as available authoring time: between exec-lane wait points the session re-runs the authoring lane decision and serves the most urgent eligible entry, interleaving the lanes instead of serializing them. Integrity boundaries stay: the merge landing lock, the done lock, and any audit-lane exclusivity hold as today, and an entry picked during a wait completes before the exec unit's landing phase.

## Why it keeps happening

The in-session dispatch shapes bind one lane per unit boundary; nothing in the dual-mode text licenses interleaving mid-unit, so sessions treat their own background waits as unit-internal dead time rather than schedulable authoring windows.
