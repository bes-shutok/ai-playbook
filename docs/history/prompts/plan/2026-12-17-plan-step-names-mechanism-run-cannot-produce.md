## plan-step-names-mechanism-run-cannot-produce

Added: 2026-12-17

Terms:

- Fresh-context step: a plan step that needs a replay by an agent with no shared context. One worker cannot provide it, because the worker keeps its own context.
- Tick: the checkbox in a plan that marks a task step done.

Work-type verdict: plan-worthy. The item fails the eligibility clause "a body-named single-surface fix with no open design choice" (maintenance decisions.md, Ad-hoc backlog arm). It names two surfaces: the plans skill and the execute-plan implementation loop. It also leaves a design choice open: the check could sit in plan authoring, in the tick rule, or in both.

Origins:

- `docs/history/backlog/2026-12-17-plan-acceptance-criteria-unmeetable-in-run.md`

Roster note: single-origin group. The Stage 0 sweep found no open row on the same surfaces. The row `docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md` shares the tick-before-check pattern but names a different surface (the maintenance exec lane), so it is related and not grouped.

Cause check:

1. Seen: 21 on `agents/skills/execute-plan/implementation-loop.md` (the `cause_check.py seen` count, origin row excluded). Most matches are rows about other loop behavior. The count is not a count of this defect alone, so T1 is yes.
2. Why chain: symptom, a plan step is ticked done although the check it names never ran. Mechanism, the plan author wrote a requirement that one worker cannot meet. The execute-plan tick rule accepts the worker's own report as proof. Why this recurs: no rule asks the author to name which agent performs a fresh-context step.
3. Level: mechanism. The author-side wording and the tick-side wording are the two missing links.
4. Self-made: yes. The skill text allowed both the vague step and the tick before the check. The fix adds no machinery.
5. Delete option: remove the fresh-context step from plans. Rejected below, because the step gave a real check in this run.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix adds no gate or validator. T3 is no because the fix names both links in the chain. T4 is no because the origin row names the same two skill files as its surfaces.

Resolution: lean

Cause evidence: `docs/history/backlog/2026-12-17-plan-acceptance-criteria-unmeetable-in-run.md` (the origin row), `agents/skills/plans/SKILL.md` (task authoring), and `agents/skills/execute-plan/implementation-loop.md` (the tick rule).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one task that changes wording only. (1) In `agents/skills/plans/SKILL.md`, the task-authoring rule: a step that needs a fresh-context agent names that agent's launch mechanism. The author also does not write a byte budget that blocks a fix the step needs. (2) In `agents/skills/execute-plan/implementation-loop.md`, the tick rule: a step that names a mechanism is ticked only after that mechanism's output exists in the logs. Replace existing sentences where possible, so the net non-test line change is zero or less. Add no validator, flag, or gate.

Rejected alternatives:
- Add a validator that refuses a plan with a fresh-context step: rejected. No witnessed incident beyond the one run, so the machinery admission protocol is not met. Evidence: `docs/history/backlog/2026-12-17-plan-acceptance-criteria-unmeetable-in-run.md`
- Move the check into the worker prompt only: rejected. The worker cannot start a fresh context, so the check would rest on the same agent that wrote the result. Evidence: `docs/history/backlog/2026-12-17-plan-acceptance-criteria-unmeetable-in-run.md`
- Delete the fresh-context step wording from plans: rejected. The step found a real gap in the review record of this run. Evidence: `docs/history/plans/completed/2026-12-15-test-disputed-review-claims.md`
- Rely on the review panel to catch the tick: rejected. The panel did not catch it. The parent found it while reading the log. Evidence: `docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md`
