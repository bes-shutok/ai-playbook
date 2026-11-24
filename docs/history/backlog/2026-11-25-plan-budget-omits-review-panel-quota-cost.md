---
worth: yes
reason: five quota-wall pauses in five weeks each stranded the run at or beside its certification round; the execution-budget line prices task shapes only and carries no review-panel pricing input
where: agents/skills/plans/plan-format.md
added: 2026-11-25
seen: 5
level: cause
---
# Backlog: the execution budget line prices task shapes only, so multi-panel runs reach the certification round at the quota pause threshold

- **Skill/step:** the plan-format execution-budget paragraph (`agents/skills/plans/plan-format.md`, the `Execution budget:` line and its task-shape weight table); the consumer side is the execute-plan Budget gate (`agents/skills/execute-plan/run-setup.md`, the `### Budget gate (quota-window pause and resume)` heading)

## Observed versus expected

Observed (five quota-wall pauses between 2026-10-31 and 2026-11-24, each stranding a run at or immediately before its certification or review phase; the freshest re-derived 2026-11-25 from the run's final report and kept branch): an execution run of a six-task plan declared a 3.5h execution budget against a roughly 5h quota window, executed all six tasks through their per-task intermediate reviews, ran the round-1 five-lens panel plus the full address round, and crossed the 92 percent pause threshold immediately before round 2 - the point where the branch carried six unlanded commits, a mirrored staging record, and the highest resume cost of the whole run. The same shape repeats across the earlier witnesses: 2026-10-31 a plan-authoring run paused at the wall with a task uncommitted; 2026-11-01 an execution run paused at the Phase 3 review wall; 2026-11-06 an authoring run paused at the wall with the plan certified but unlanded; 2026-11-07 an execution run paused with the Phase 3 review walled. In all five the declared budget priced implementation tasks only; the review panels that consumed the difference were never a line item, and every wall landed the pause at the step whose stranded state is most expensive to resume.

Expected: the budget-authoring guidance prices the plan's own prescribed review work - the round count times the panel composition - alongside the task-shape weights, so a plan whose true window cost exceeds its estimate is visible at authoring time and the author either widens the estimate, trims scope, or the run's ordering keeps the certification round inside the window. The weight table already declares itself "calibration defaults updated as landed runs provide data", which names the exact home this pricing input belongs in.

## Why it keeps happening

Why chain: quota walls repeatedly strand runs at the certification round, where the paused branch carries the most unreviewed work and the resume machinery (transfer-in, staging-record reconciliation, a fresh panel) costs the most (symptom); the execution budget line is estimated solely from the task-shape weight table, whose rows cover implementation shapes (prose-only, new module with selftest, large existing-file refactor) and carry no review-round or panel-composition row, while the Budget gate's pause decision keys on the quota window's own thresholds (max-used-percent, minutes-before-reset) and consumes the declared budget only as an advisory elapsed-versus-declared wall-time line that "adds no stop", so the plan's estimate and the window's accounting never reconcile and nothing compares the declared cost against the panel schedule the plan itself prescribes (mechanism); the weight table was calibrated on implementation task shapes when review rounds were shorter and fewer, panel composition grew to five-lens full panels without a matching pricing input, and the table's "not a gate" status kept the gap outside every validator's view, so each authoring run re-derives an optimistic estimate from incomplete weights (cause).

## Recurrence (2026-11-27)

Witness six, same shape, sharper datum: the wall landed inside the first review wave, not before round 2. A one-task lean plan in this repository declared `Execution budget: 0.5h total`. Its execute-plan Budget gate read the primary quota window at 52.0 percent used with 161 minutes to reset and decided continue. The round-1 full five-lens panel launched about two minutes later; roughly 14 minutes after that four of the five lens workers died on the usage wall (a provider error naming a five-hour limit), on a branch diff of 10 lines in one script. The window had already rolled over by the next probe, so no timed resume was needed; four hardened-probe relaunches closed the round 4 to 20 minutes later at 210k to 1.38M tokens each (about 3.0M for the four), with one Low non-blocking finding.

What this adds to the row: the Budget gate's continue decision was correct under its own thresholds and still bought only 14 minutes of panel time, because a single five-lens wave can consume about half a five-hour window even when the diff is tiny. The task-shape weight table cannot see this cost; the panel composition and the per-lens burn are the missing pricing inputs on both sides (authoring estimate and Budget gate).

Seen recount at this entry: `cause_check.py seen --repo . agents/skills/plans/plan-format.md` with this row excluded prints 0; the front matter value is left as its author recorded it.
