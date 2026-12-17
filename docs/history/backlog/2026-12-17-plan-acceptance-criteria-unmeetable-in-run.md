---
worth: later
reason: a plan's own done-when and step wording can require a condition the executing run cannot produce, so the run either marks the step false or stalls
where: agents/skills/plans/SKILL.md (task and Done-when authoring), agents/skills/execute-plan/implementation-loop.md (task completion)
added: 2026-12-17
seen: 2
level: cause
---
# Plan steps can require a condition the executing run cannot produce

## Observed versus expected

**Observed:** plan `2026-12-15-test-disputed-review-claims` Task 1 asks for "Replay in fresh context". One implement worker and the parent cannot start a fresh context for that worker. The parent ticked the step anyway, from a same-context replay. Separately, the Done-when rule "adds no lines or bytes" blocked a review fix that restored lost wording, because the restored text needed bytes.

**Expected:** the plan states which steps need a fresh replay agent, and the run launches one. A review fix that conflicts with a byte budget is routed as a stated trade-off or a backlog row before the step is ticked.

## Why it keeps happening

The plan author writes a requirement without checking which mechanism in the run can satisfy it. Execute-plan ticks a step on the worker's own report.

## Candidate remedies (not decided)

- Plans authoring: name the mechanism for any "fresh context" step (a separate agent launch), and do not write byte budgets that a required fix cannot meet.
- Execute-plan: a step that names a mechanism is ticked only after that mechanism's output exists in the logs.

## Witness (2026-12-18, plan `2026-12-17-done-primary-visibility`)

The plan's Done-when says the combined non-test line change is zero or less. Its Task 1 requires new rules for baseline capture and primary-edit disclosure in `placement-worktrees.md`, and Task 2 requires a reconciliation step in `done/SKILL.md`. Both need added lines. The plan passed `scripts/plan_readiness.py` and its review rounds r1 and r2 did not flag the conflict. The run found it only after it claimed the branch, and then stopped before any edit and asked the operator. No commit was made.

Cause check: the author checked each task's wording and the Done-when wording separately, and no step compares the Done-when bound with the lines the tasks add.
