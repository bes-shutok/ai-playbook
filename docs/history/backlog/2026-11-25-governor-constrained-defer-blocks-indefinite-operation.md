---
worth: yes
reason: the account governor's constrained dispatch verdict (defer when headroom is below the 30-point floor, i.e. used above 70 percent) outranks the probe's continue decision and the operator's indefinite-work doctrine, so both lanes idle across the roughly 70-95 percent band of every five-hour window and a retained audit dispatch cannot run in-session during the same band
where: agents/skills/maintenance/quota-policy.md
added: 2026-11-25
seen: 31
level: cause
plan: docs/history/plans/2026-11-26-governor-constrained-defer-doctrine-conflict.md
---

# Backlog: governor constrained defer idles the loop while the five-hour window has hours left

## Observed versus expected

**Observed:** the interactive scheduler turn of 2026-11-25 ~12:15Z held a usable probe reading (primary 85 percent used, 234 minutes to reset, `pause_decision: continue`), an evidence-passing live-directive carve-out (five recent comparable execution runs of 28 to 110 minutes against the selected plan's 1.5-hour budget), and still deferred BOTH lanes on the account governor's `constrained` class: verdict `defer` for execution ("pressure constrained; execution deferred") and `defer` for authoring ("headroom 15 below floor 30"; headroom is 100 minus used = 15, so the floor defers whenever used exceeds 70 percent). Zero dispatches landed with roughly four hours of usable window left. The overdue retained retriage dispatch (due 2026-11-09) could not run either: its idle leg was refused by the host (idle-time task quota exhausted) and its in-session fallback leg conditions were keyed on the same authoring-floor defer.

**Expected:** under the operator's standing doctrine the loop works until the eligible queue is empty or the five-hour limit is actually low: D-6 (2026-10-09, "You are not supposed to stop the maintenance work executing or authoring unless 5h limit is low"), D-17 (2026-10-31 autopilot continuation), D-18 (2026-11-10, every exit arms its successor or records its exemption; the quota-wall exit arms the reset-anchored successor at `reset_at_epoch` plus the arming margin, which is exactly the "schedule right after the 5h reset" behavior). The probe is the per-window truth and its own usage gate pauses only at the 90 percent threshold (`DEFAULT_PERCENT_THRESHOLD = 90`, scripts/quota_window_probe.py). The governor's telemetry (pressure_class recording) keeps its value; its lane-stopping dispatch verdicts for `tightening` and `constrained` conflict with that doctrine and were never reconciled against it.

## Evidence

Witnessed 2026-11-25 12:11-12:18Z interactive scheduler turn: probe `continue` at 85 percent / 234 minutes; governor consult class `constrained`, both lane verdicts `defer`; near-reset branch mechanical defer (234 < 240) overridden by the mode carve-out's evidence test, then overridden back by the governor verdict interpreted as binding ("obey each lane's dispatch verdict", the Account governor policy paragraph in agents/skills/maintenance/quota-policy.md); D3 both lanes, 0 dispatches. The probe's usage gate constant: scripts/quota_window_probe.py line 56 (`DEFAULT_PERCENT_THRESHOLD = 90`). Doctrine dates post-date the governor: the governor plan docs/history/plans/completed/2026-09-28-account-quota-governor.md (2026-09-28, log-mined 429-storm load shaping) predates D-6 (2026-10-09), D-17 (2026-10-31), and D-18 (2026-11-10). Sibling surface witnessed the same day: the retained retriage entry's in-session leg failed its quota conditions on the same constrained authoring defer (state note `RETAIN-EVIDENCE 2026-11-25T12:17Z` in `.ai-playbook/scheduler-state.json`). The `exhausted` class is the only class the near-reset carve-out names as an integrity defer; `constrained` is not named there, and no text defines what `constrained` should do when the probe says `continue` and the carve-out's evidence test passes.

## Environment context

Runtime: ZCode interactive scheduler turn, dual mode, personal profile. Surfaces: the Account governor policy paragraph in agents/skills/maintenance/quota-policy.md; the Quota-aware lane decisions (near-reset branch and live-directive carve-out) and the D1/D2 quota-signal branches in agents/skills/maintenance/decisions.md; the registry consult's audit-dispatch in-session leg conditions in agents/skills/maintenance/survey-arms.md; scripts/quota_governor.py (verdict producer); scripts/quota_window_probe.py (pause decision, the per-window truth). Adjacent row (retention side, not verdict side): docs/history/backlog/2026-11-25-quota-deferred-dispatch-no-retention-on-occupied-park-slot.md.
