---
worth: later
reason: a plan recorded a decision that conflicted with a repository rule, and reviewers checked the change against the plan without checking the rule
where: agents/skills/review-plan/SKILL.md:55
added: 2026-12-10
seen: 28
level: mechanism
plan: docs/history/plans/2026-12-11-plan-premise-probes-and-rule-deviation.md
---

# A plan that deliberately breaks a repo rule is read as conforming

## Observed versus expected

Observed: an implementation followed a plan decision that conflicted with a repository rule. Plan and code review passed. A later review that checked the repository rules found the conflict.

Synthetic example: a plan chooses a feature flag default that conflicts with the repository convention.

Expected: a plan decision that contradicts a repo hard rule is surfaced as an operator decision before execution, whoever wrote the plan.

## Why it keeps happening

Symptom: a rule violation passes because the plan authorizes it.

Mechanism: `review-plan` hands workers the project `CLAUDE.md`, but its blocking list and worker framing ask about completeness, ordering, and witnesses. No check compares a recorded plan decision to the repo's stated rules. Code review treats the plan as the spec. A deliberate deviation is therefore the one rule violation both reviews are built to accept.

## Candidate fix

Investigate one `review-plan` question and one code-review note: "does any plan decision contradict a stated repo rule; if so, is there an operator decision recorded for it". Check the `consistency` lens first; it may already own plan-versus-rule drift, in which case only the plan-decision case needs a line.

Source: generalized account of a plan execution. Why not fixed now: single witness; kept as `later` until a second plan-sanctioned deviation appears.
