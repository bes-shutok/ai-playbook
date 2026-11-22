---
worth: no
reason: declined 2026-11-23 under the meta freeze: adds a probe to the authoring pre-work gate (machinery on machinery); the walk it guards was simplified by e7abdec40
where: agents/skills/maintenance/template-authoring.md (the pre-work gate paragraph); agents/skills/maintenance/decisions.md (the D2 branch-claim consult and the prompt entry duties' race re-check)
added: 2026-11-22
---
# Backlog: the walk's availability check is blind to same-origin remediation landed without a plan

- **Skill/step:** the authoring blueprint's pre-work stand-down gates and the D2 selection's pick-time race re-check (`agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/decisions.md`)

## Observed versus expected

Observed: the 2026-11-22 authoring run picked the panel-mandate entry after its availability checks passed (no freeze, no claim branch or worktree, no covering plan at the plans root, origin row open). A peer commit landing the same morning (11:57Z, ahead of the pick) had already run a partial-lens focused panel over the entry's witness delta and folded fixes into four of the nine delta surfaces on main, leaving a stub record with no delta range and no verdict. Nothing in the walk's checks consults same-origin remediation work landed without a plan, so the authoring plan was authored unaware, and only the review's first round caught the stale premise (a blocking finding forced a dedupe-and-supersede fold).

Expected: before authoring for an entry, the pre-work gates probe the entry's named surfaces for recent same-origin remediation commits, and either hand the found remediation to the plan as a named input (the dedupe-and-supersede duty) or stand down with the recorded reason when the remediation already serves the entry.

## Suggested direction

1. One probe in the pre-work gate paragraph: derive the surface set from the entry's prompt and its origin row, run a bounded git log over those paths since the origin's added date, and surface any commit whose message names a panel, review, or fix for the same origin.
2. The probe is advisory input to the existing stand-down decision: no new state fields, ledgers, or blocking gates.

## Dedup probe

Surveyed the open backlog (2026-11-22) for rows owning walk-availability or pick-time race checks: none. The covering plan `docs/history/plans/2026-11-22-panel-mandate-first-landing-skipped-panel.md` owns the plan-level dedupe duty (its Task 1), not the walk-level probe this row asks for.
