---
worth: later
reason: a plan's own done-when and step wording can require a condition the executing run cannot produce, so the run either marks the step false or stalls
where: agents/skills/plans/SKILL.md (task and Done-when authoring), agents/skills/execute-plan/implementation-loop.md (task completion)
added: 2026-12-17
seen: 1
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
