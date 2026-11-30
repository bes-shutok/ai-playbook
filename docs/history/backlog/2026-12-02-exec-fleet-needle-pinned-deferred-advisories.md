---
worth: yes
reason: review rounds across the 2026-12-01/02 execution fleet deferred four skill-text improvements because the landing-relevant bytes are pinned occurrence-exact by their own plans' validation blocks, and the deferrals survive only in gitignored review records
where: agents/skills/plans/budget-gate.md, agents/skills/maintenance/zcode-quota-effort.md, agents/skills/maintenance/template-unblock.md
added: 2026-12-02
seen: 5
level: cause
---
# Backlog: needle-pinned deferred advisories from the execution fleet lack a tracked fix surface

The improvements are real (each round's reviewer verified the redundancy or ambiguity against current bytes: `agents/skills/plans/budget-gate.md:102` step-2 `resume_scheduled: no` residual, `agents/skills/maintenance/zcode-quota-effort.md:24-25` plan-billed scope ambiguity / inline 0.4x copy / schema-restating parenthetical, and `agents/skills/maintenance/template-unblock.md:57` prepend cover-set pointer alignment reverted out-of-surface), but every fix edits text pinned by a landed plan's validation block or sits outside a single plan's surface (lesson 582). The fix path is a small amendment plan whose declared scope covers the three surfaces.

## Why it keeps happening

Symptom: review-verified simplifications and pointer alignments stay unapplied across executions. Mechanism: in-run folds cannot mutate plan-pinned needles without breaking the run's own validation (lesson 560) and cannot edit sibling files outside the plan's declared Review Scope without tripping lean-check (lesson 582). Cause: deferred needle-pinned advisories have no tracked amendment plan grouping them cleanly.
