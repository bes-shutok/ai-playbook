---
worth: yes
reason: a plan built a retirement rule on an unprobed connector behavior; the only live check ran last, after five tasks, and refuted the rule's fired-run path
where: agents/skills/plans/plan-format.md (Assumptions and Ship when); agents/skills/plans/task-design.md (TDD Task Ordering)
added: 2026-12-16
seen: 1
level: cause
---
# A plan builds on an unprobed tool behavior and probes it only at Ship when

## Observed versus expected

Observed: the carrier-payload plan (`docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md`) recorded as assumptions that the scheduled-tasks connector refuses a delete from a run that did not create the task, and that a fired one-shot still lists with the recognition title. Steps 2 and 4 of the retirement rule were written and landed on those assumptions. The only live round trip sat in Ship when. On 2026-12-16 it refused the delete from the fired run, so the rule's core path failed after its tasks were done. A creator gate and a new task were then needed.

Expected: when a rule's core path depends on a tool behavior, the plan runs a cheap live probe early, before the rule text is written, so the design can change while little text depends on it.

## Why it keeps happening

The plan format accepts an assumption with a basis line, so an unverified assumption looks handled. Ship when is the only place that requires live evidence, and it runs last. The general rule to verify tool behavior before relying on it already exists in the user instructions; the plan format does not turn it into a task-order step.

## Scope and related rows

Related: `2026-12-16-plan-restates-rule-text-in-gist-examples-assumptions` (same plan, text duplication).
