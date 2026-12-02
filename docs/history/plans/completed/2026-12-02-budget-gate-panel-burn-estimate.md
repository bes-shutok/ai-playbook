# Plan: Add a report-only review-panel quota estimate

Backlog origin: docs/history/backlog/2026-12-02-budget-gate-review-panel-burn-pricing.md
Driving force: token-usage
Surface: agents/skills/execute-plan/run-setup.md, scripts/quota_window_probe.py, scripts/test_quota_window_probe.py
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-02-budget-gate-panel-burn-admission.md
Plan review record: .ai-playbook/reviews/2026-12-02-plan-review-budget-gate-panel-burn-estimate-r*.md
Execution budget: 4.0h total, largest task 1.5h
Executed: yes (d0a123d20)

## Terms

- **Comparable review interval:** Two actual review-panel launches in the current execution loop with the same worker and lens shape, whose immediately preceding quota probes use the same runtime, binding, and reset epoch.
- **Report-only plan cost:** An advisory forecast reported by the quota probe that is not passed into pause-decision evaluation.
- **Observed interval cost:** The change in quota used-percent between comparable review-launch observations. It can include synthesis and other account use between launches, so it is a proxy for panel burn, not a panel-only measurement.
- **True catch:** An observed review wave where the estimate would have warned that the available quota was insufficient.
- **Quota window:** The account usage allowance until its next reset.
- **Worker-hour:** The summed review-worker effort unit used in an execution budget; it is not elapsed wall-clock time.

## Why

The execute-plan Budget gate can continue into a multi-worker review without showing likely review-cycle quota cost, and two recent runs hit quota walls during review or landing. A report-only estimate makes the observed usage visible while preserving existing pause thresholds and decisions.

## Gist & Examples

TLDR: Show an advisory review-panel quota estimate before multi-worker review, reducing token-usage surprises without changing pause decisions.

Before: the Budget gate reports current quota and its pause decision, but does not show likely panel burn.

After: when the current run has a comparable prior review interval, the gate reports its observed quota change as an approximate panel-cost input before the next multi-worker review. The interval may include review synthesis or other account use, so the estimate says what it measures. When no comparable interval exists, it reports that the estimate is unavailable. Neither result changes the pause decision.

The first review launch in a run has no prior interval. At each actual review launch, the existing run log records the pre-launch probe output and the launch's worker/lens shape. The gate pairs only the Budget-gate report recorded immediately before an actual panel launch with that launch's record. At a later launch, it finds the latest two completed launches with the same worker/lens shape and matching quota runtime, binding, and reset epoch. The difference in their used-percent readings is an interval proxy for the next panel. A probe that does not directly precede an actual launch, including a Step 3.5 probe that launches no panel, is excluded. If the pairing is ambiguous, a matching pair does not exist, the window resets, values are unavailable, or attribution is uncertain, the estimate is unavailable. No extra probe or cross-run cost store is added.

The existing `--plan-cost` continues to mean a cost included in the existing fit and pause calculation. The report-only input is separate. This plan is measurement-only: it does not prevent a review wave whose cost exceeds remaining quota, and quota exhaustion remains possible.

The wall-time overrun line compares elapsed clock time with the declared execution budget as an advisory signal. The declared budget can sum parallel worker-hours, so the two values use different units and must be labeled as such.

## Outcome

The Budget gate surfaces a report-only estimate derived from available current-run review intervals while retaining the current quota pause and resume behavior; it does not resolve quota exhaustion during review.

- Operators can see a comparable interval-based estimate or an explicit unavailable result before review launch.
- Report-only cost cannot change `pause_decision` or arm the guard flag.
- The wall-time sentence distinguishes elapsed clock time from declared worker-hours.

Gate delta: add one report-only probe input/output path and one advisory instruction to pair existing pre-launch probe reports with actual panel launches and derive a same-run interval, witnessed by the answered operator question `docs/history/questions/2026-12-02-budget-gate-panel-burn-admission.md`; expected catch frequency is unknown beyond two incidents within five days, false-positive cost is one extra advisory reading with no pause, review by 2027-03-02; no extra probe, blocking behavior, pause threshold, refusal class, persistent store, ledger, or schema state is added, and existing `--plan-cost` semantics stay unchanged.

## Assumptions

- The existing run log of quota-probe observations and Phase 3 panel launch records can be paired by their order at each launch boundary. Panel records provide the launched worker and lens shape; probe reports provide runtime, binding, used-percent, and reset epoch.
- For a panel launch, use only the probe report recorded immediately before its actual launch in that Phase 3 boundary. Exclude every Budget-gate probe that does not directly precede an actual panel launch.
- The latest interval is eligible only when its two launch records have the same worker/lens shape and their paired probes have the same quota runtime, binding, and reset epoch. Compute the interval as the later probe's used-percent minus the earlier probe's used-percent. A negative delta or any ambiguous/missing pair is unavailable.
- The delta includes work and other account use between panel launches. Report it as an approximate interval proxy, not worker-only consumption.
- If there is no preceding interval, the window resets, the binding or panel shape differs, probe data is unknown, or attribution is uncertain, report unavailable.
- The estimate remains warning-only. Promotion requires a true catch followed by a later review; this plan does not promote it.
- The operator answered `sure` to the recommended report-only option in `docs/history/questions/2026-12-02-budget-gate-panel-burn-admission.md`. This is the operator decision for A1; the question records the incident history and admission terms.
- No external tracker was consulted. The backlog row and its linked incident evidence are the scope source.
- Decision points requiring a grill: none remain.

## Design Invariants

- This is a measurement-only follow-up and does not resolve or prevent the quota-wall cause.
- Existing pause thresholds, pause-decision semantics, flag writing, and resume protocol remain unchanged.
- The existing `--plan-cost` input retains its current fit and pause-decision semantics.
- The report-only estimate is computed and displayed separately from pause-decision evaluation.
- Missing or uncertain cost data is reported as unavailable and never blocks review launch.
- No extra quota probe or persistent cross-run panel-cost store is introduced.
- The wall-time line remains advisory and adds no stop, ask, watcher, or new field.
- Main-CLI tests pin environment, runtime, configuration and flag paths, quota transport, and clock; they never contact a live quota endpoint or modify host-global files.

## Tasks

### Task 1: Add a separate report-only cost path to the quota probe

Files:
- `scripts/quota_window_probe.py`
- `scripts/test_quota_window_probe.py`

Primary class anchors: `evaluate_pause`, `build_report`, and `main` in `scripts/quota_window_probe.py`.

- [x] Add focused behavioral coverage for a supplied report-only cost, absent cost, and independence from `pause_decision`. Compare equivalent invocations with and without report-only cost using a temporary flag path, then assert flag-file state is absent or byte-for-byte unchanged in both cases. Retain coverage that legacy `--plan-cost` continues to influence its existing fit decision. Keep any `main()` CLI test hermetic: pass an explicit runtime and temporary config and flag paths, patch the quota transport with local fixture data (or patch `run_probe` at the established seam), pin the environment, and patch the report clock. Do not contact a live quota endpoint or touch host-global files. [class: REPOSITORY_TEST]
- [x] Add the `--report-only-plan-cost <percent>` CLI input and `report_only_plan_cost_percent` report field. Keep the new value out of `evaluate_pause` inputs. Preserve the existing `--plan-cost` validation and behavior. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify a report-only value cannot change pause decision or guard-flag behavior, including when a guard flag is requested, and that absent data is represented as unavailable without a new pause. [class: REPOSITORY_TEST]

**Evidence:** With identical quota windows and thresholds, changing only `--report-only-plan-cost` changes the advisory cost output but not `pause_decision`; a temporary flag-path comparison confirms the flag state is absent or byte-for-byte unchanged. An incorrect implementation that passes the report-only value into `evaluate_pause` would change the decision at a boundary case and fail this check. Existing `--plan-cost` continues to affect the existing fit behavior. The `main()` test uses an explicit runtime, temporary paths, a local quota transport fixture, a pinned environment, and a fixed clock; a live endpoint or host-global path is unreachable.

### Task 2: Connect matched review intervals to launch reporting and clarify time units

Files:
- `agents/skills/execute-plan/run-setup.md`

Primary anchor: `### Budget gate (quota-window pause and resume)` and the `Wall-time overrun line` under `### Context budget checkpoints`.

- [x] At each actual Phase 3 panel launch, identify the existing run-log probe report recorded immediately before that launch and pair it with the launch's review record, which names its worker and lens shape. Exclude probes at boundaries that do not directly precede a panel launch. [class: IMPLEMENTATION_REQUIRED]
- [x] Before launch, derive the latest eligible interval from two completed launches with identical worker/lens shape and matching quota runtime, binding, and reset epoch. Compute later used-percent minus earlier used-percent. Label the result as an interval proxy that may include synthesis or other account use. [class: IMPLEMENTATION_REQUIRED]
- [x] When an eligible interval exists, pass it through `--report-only-plan-cost <percent>` and display the resulting `report_only_plan_cost_percent` with the current quota report. When no interval is eligible or pairing is uncertain, omit the input and display unavailable. Keep the existing pause decision authoritative. [class: IMPLEMENTATION_REQUIRED]
- [x] State that the estimate is advisory and does not participate in pause, resume, launch, or guard-flag decisions. State that this measurement-only change does not prevent quota exhaustion during review. [class: IMPLEMENTATION_REQUIRED]
- [x] Clarify the wall-time line compares elapsed wall-clock duration with the declared worker-hour total, labels the units explicitly, and remains advisory only. [class: IMPLEMENTATION_REQUIRED]

**Evidence:** With two matching panel-launch records and their immediately preceding same-window probes, the gate passes the computed delta to the report-only input and displays the returned field before the next launch. A probe that does not directly precede an actual panel launch cannot supply an estimate; ambiguous pairing, mismatched panel/window data, or no prior matched pair displays unavailable and does not change `pause_decision`. The report names possible intervening usage and does not attribute the full interval to workers. The wall-time sentence names both units; a reading that equates elapsed hours and worker-hours fails this check.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope and must be reviewed and fixed when valid.

**Production code:**
- `scripts/quota_window_probe.py` (Task 1)
- `agents/skills/execute-plan/run-setup.md` (Task 2)

**Tests:**
- `scripts/test_quota_window_probe.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above when a finding causally implements or completes a task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changes. Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/plan-format.md`; reason: the worker-hour estimation table is not changed by this plan.
- Other quota thresholds, scheduling, and resume mechanics; reason: the plan preserves their current behavior.
- Persistent panel-cost history; reason: estimation uses observations from the current run only.

## Validation Commands

```bash
scripts/py_guard.sh python3 -m unittest discover -s scripts -p 'test_quota_window_probe.py' -v
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/plan_readiness.py docs/history/plans/2026-12-02-budget-gate-panel-burn-estimate.md
```

## Evaluation Criteria

- **Quality dimensions:** Report-only behavior stays separate from pause evaluation; existing `--plan-cost` stays compatible; interval cost is disclosed as an approximate proxy; ambiguous or unknown data remains non-blocking; wall-time and worker-hour units remain distinct.
- **Done when:** Every task checkbox is complete, the focused quota-probe suite passes, the plan's listed validators pass, and the final plan review is `ready=yes` with no unresolved blocking finding.
- **Ship when:** No external deployment or human-owned release condition applies. The repository changes can land after the local completion criteria above pass.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-budget-gate-review-panel-burn-pricing.md`: completed and deleted on 2026-12-03 when this plan executed and archived.

## Disposition of question file

- `docs/history/questions/2026-12-02-budget-gate-panel-burn-admission.md`: moved to `docs/history/questions/answered/2026-12-02-budget-gate-panel-burn-admission.md` with `for: []` on 2026-12-03 (standing approval cited by `agents/skills/execute-plan/run-setup.md`).
