---
worth: yes
reason: a certified plan task prescribes a fail-first test step, a test count, and an implementation that a later direct landing already satisfied, so an executor would stop at a step that cannot fail
where: docs/history/plans/2026-11-25-session-rem-skill.md
plan: docs/history/plans/2026-11-25-session-rem-skill.md
added: 2026-11-26
seen: 0
level: cause
---
# Backlog: the session-rem plan's Task 2 is stale after the streaming fix landed outside the plan

- **Skill/step:** `docs/history/plans/2026-11-25-session-rem-skill.md` Task 2 (bound the friction reader's log phase), with Task 1 and validation gates V11 and V15 naming the same test file

## Observed versus expected

Observed (2026-11-26, playbook repo): the plan was certified against a tree whose reader read each log file whole. Commit 585a3adc8 then landed the streaming rewrite at the old path with two new tests (a memory-bound test and a count-parity test), so the file now holds 8 tests. Three Task 2 steps no longer hold: the fail-first step (the plan's gate V15 already passes on `main`), the "6 tests" characterization counts in Tasks 1 and 2, and the "write minimal implementation" step.

Expected: a plan's fail-first steps and counts describe the tree the executor meets, or the plan is amended in the same change that makes them stale.

## Why it keeps happening

Why chain: an executor would meet a step that cannot fail (symptom); tasks are certified against one tree and re-checked at pick time only for finished checkboxes (mechanism); nothing ties a direct landing to the open plans whose tasks it satisfies, so the stale task is found only by an executor who then has to stop (cause).

## Suggested direction

Amend Task 2 before execution: Task 1 moves the streamed reader and its 8 tests; Task 2 keeps the move's verification, adds the whole-file-read witness test if it is missing, and drops the fail-first and implementation steps. The same change updates the two count references. The linking gap itself was the sibling row `docs/history/backlog/2026-11-26-direct-fix-and-question-routes-skip-open-plans.md`, closed on 2026-11-26: the open-plans check now lives in `agents/skills/self-heal/SKILL.md` Recovery steps 2 and 3 and `agents/skills/investigate/SKILL.md` Stage 2.
