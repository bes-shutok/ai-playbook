---
worth: yes
reason: the execute-plan Budget gate keys only on raw window thresholds and ignores planned review-panel composition and per-lens burn, so multi-worker review waves still hit the 5-hour quota wall mid-panel after a continue decision
where: agents/skills/execute-plan/run-setup.md
added: 2026-12-02
seen: 2
level: cause
---
# Backlog: execute-plan Budget gate does not price planned review-panel burn and wall-time overrun blends worker-hours with elapsed time

- **Skill/step:** the execute-plan Budget gate (`agents/skills/execute-plan/run-setup.md`, `### Budget gate (quota-window pause and resume)` and the `Wall-time overrun line` at line 143).
- **Split origin:** carved out from the completed authoring-guidance row `docs/history/backlog/2026-11-25-plan-budget-omits-review-panel-quota-cost.md` (which updated the advisory weight table in `agents/skills/plans/plan-format.md` to price planned execution review rounds in worker-hours). That ad-hoc change stayed off guard-bearing paths; this row tracks the unresolved execution-side Budget-gate half and its Machinery-admission boundary.

## Observed versus expected

Observed (carried from Witnesses 6 and 7 of the split origin):

1. **2026-11-27 (Witness 6):** A one-task lean plan with a 10-line script diff declared `Execution budget: 0.5h total`. Before Phase 3 review, the execute-plan Budget gate read the primary quota window at 52.0% used with 161 minutes to reset and decided `continue`. Roughly 14 minutes after launching the five-lens round-1 panel, four of the five lens workers died on the five-hour usage wall (~3.0M tokens across the four hardened-probe relaunches after reset).
2. **2026-12-01 (Witness 7):** A one-task citation-validator plan declared `0.5h` for implementation while authoring review and landing crossed separate quota windows (pre-review 17%, pre-round-2 74%, pre-landing 95% account-wide).

Expected: Before launching a multi-worker review wave, either the Budget gate accounts for expected panel burn (or an operator-approved policy settles whether to keep the current raw window thresholds and rely on post-wall pause/resume). In addition, `agents/skills/execute-plan/run-setup.md:143` (`Wall-time overrun line`) should clarify how it compares elapsed wall-clock time against `Execution budget: <total>h total` now that the weight table sums parallel review worker-hours into `total`.

## Constraints and admission

- Editing the Budget gate in `agents/skills/execute-plan/run-setup.md` touches a guard-bearing path (outside ad-hoc eligibility) and crosses into Machinery admission (`AGENTS.md`): adding a new blocking pause threshold or panel-burn gate requires a consumer-project witness outside this repository or an answered operator question file in `docs/history/questions/`.
- Any future investigation should evaluate the lean options first (for example, keeping raw-window pause/resume as-is and only clarifying the advisory `Wall-time overrun line` unit wording in `run-setup.md:143`, versus asking the operator via `root-cause` whether to admit a panel-burn pre-launch threshold).
