---
asked: 2026-11-23
for:
  - docs/history/backlog/2026-11-23-template-authoring-rider-origin-deletion-conflicts-plan-lifecycle.md
answer: "Author the alignment (Recommended): fix the sentence now, changing nothing else."
---
# Question: Should the authoring blueprint's conflicting origin-file disposal sentence be fixed now, or get a blueprint design review first?

## Options

1. Fix the sentence now: align the blueprint's pre-landing rider to the plans lifecycle's disposal shape by reference, changing nothing else. Recommended: the defect is one witnessed sentence that misfires at the very next authoring landing that reads it. Risk: it is the twentieth point change to a blueprint already touched by nineteen recorded work items in 60 days.
2. Design review first: review the blueprint's disposal section as a whole, then land the aligned sentence with it. Cost: the conflicting clause stands until the review lands.
3. Leave both homes: execution-time judgment keeps absorbing the conflict. Cost: every authoring landing repeats the witnessed conflict.

## What happened

The 2026-11-22 no-shared-files landing introduced two disposal sentences in the same commit: the authoring blueprint's pre-landing rider orders deleting the plan's origin item file as a rider commit on the authoring branch, while the plans lifecycle orders each origin item file to stay in place carrying the plan path in plan: front matter, with the landing deleting only its own dispatch entry. Byte-verified 2026-11-23 at agents/skills/maintenance/template-authoring.md (the rider paragraph) and agents/skills/plans/plan-lifecycle.md (the landing closeout). Landed practice the same night already follows the lifecycle shape (origin rows standing as covered-pending-execution, dispatch entries pruned), and the authoring walk's covered-or-gone detection reads those standing rows. The blueprint surface's recurrence count is 19 rows and plans in 60 days; the fix entry was declined on that trigger (commit f6266bff9).

## Why it matters

An authoring session that follows the blueprint literally deletes rows the lifecycle keeps, breaking the front-matter chain and the covered-state reads that the walk's availability checks and the pre-provision probes depend on; the clause misfires at the next authoring landing that reads it.

## What I tried

The standard pre-pick vetting cleared the entry: the fix removes a stale clause and aligns by reference, adding no machinery, and no open plan overlaps the blueprint. The recurrence trigger then fired at 19, routing the decision here: nineteen recorded work items on this blueprint in 60 days is the pattern the recurrence rule asks you to arbitrate, with the one-sentence fix as the immediate arm and the design review as the systemic arm.

## Examples

- Fix now: the rider reads the lifecycle disposal by reference; the next authoring landing keeps origin rows standing with the plan path in plan: front matter and deletes only its own dispatch entry.
- Design review first: the disposal section is reviewed against every consumer (the walk, the probes, the scheduler state) and one coherent disposal shape lands.
- Leave both homes: the next authoring session reconciles the two sentences by judgment, as the witnessed session did.

## Words used

- authoring blueprint: the authoring child dispatch template at agents/skills/maintenance/template-authoring.md.
- pre-landing rider: the blueprint paragraph of extra duties an authoring session performs just before its landing.
- plans lifecycle: the plan lifecycle module at agents/skills/plans/plan-lifecycle.md.
- plan: front matter: the front-matter key by which an origin row records the path of the plan that covered it.
- dispatch entry: the prompt entry file under docs/history/prompts/ whose prompt authored a given plan.
- origin item file: the backlog row a plan was authored from.
- covered-or-gone detection: the authoring walk's availability check that classifies an entry by whether its origin row still stands.
- authoring landing: the squash landing of an authoring run's branch.
- recurrence count: the number of backlog rows and plans under docs/history that name a surface within 60 days; 3 or more is the repository's recurrence trigger.
- Pruned for-list members on 2026-11-24 (plan task 3): docs/history/prompts/plan/2026-11-23-template-authoring-rider-origin-deletion-conflicts-plan-lifecycle.md.
