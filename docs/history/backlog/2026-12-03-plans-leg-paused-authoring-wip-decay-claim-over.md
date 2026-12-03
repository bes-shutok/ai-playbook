---
worth: yes
reason: the plans-leg held-root witness releases an authoring run's branch two hours after the last wip: checkpoint. A live-but-paused authoring run writes no checkpoints while paused. After two hours a successor can claim and check out over the paused run in the shared primary checkout.
where: agents/skills/execute-plan/worktree-first.md (the plans-leg witness arm of the held-root test: a plan/<slug> HEAD carrying wip: committed within two hours)
added: 2026-12-03
seen: 2
level: cause
---
# Backlog: plans-leg wip: decay can free a paused authoring run's branch to a successor claim

## Observed versus expected

Observed: the primary-resolution-landing-checkout run (2026-12-03) widened the `execute-plan` leg's held-root witness. It now reads `workflow_state` not `terminal` per the owning state table, with no stamp-age decay. Budget pauses outlast fixed windows. This run's own probe showed a 186-minute reset wait. The `plans` leg keeps its two-hour `wip:` commit-age decay by design. An authoring run's branch carries only commits, which have no state field, so commit age is that leg's only release signal for an ended run. The two dispositions collide for a live-but-paused authoring run. A budget-paused or quota-walled authoring run stops writing `wip:` checkpoints. After two idle hours its branch reads free. A waiting successor can claim the slot and check out its own branch in the paused run's root. The resume would flip the checkout back. Witnessed twice in this run's reviews. The Task 1 intermediate review's non-blocking finding and the Step 1.4b design review's finding F1 both routed to this capture.

Expected: the plans-leg witness derives liveness from an authoring-side state surface. That surface is the authoring run's manifest or state record naming its branch and a non-terminal workflow_state. Commit age stays only as the release signal for runs that left no state record. Stamp age never decays a holder that carries a live state record.

## Why it keeps happening

The state-backed fix is new machinery. It needs an authoring-side state field the claim step reads. The machinery admission protocol requires a witness from outside this repository or an answered question approving the net growth. This run's plan constrained itself to skill-text edits on the execute-plan leg. The collision was documented and routed here rather than fixed.

## Suspected root area

agents/skills/execute-plan/worktree-first.md, the plans-leg witness arm of the held-root test. Add the state-record witness for authoring runs that carry one. Keep the two-hour commit-age decay solely as the fallback for runs that left no state record. Admission per the Machinery admission protocol: witness, expected catch frequency, false-positive cost, sunset.
