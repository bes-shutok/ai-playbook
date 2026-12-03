---
worth: yes
reason: quota_governor classifies primary used_percent >= 95 as exhausted even when >= 30 window minutes remain, deferring both lanes despite the probe returning continue
where: scripts/quota_governor.py:29,170-173
added: 2026-12-03
seen: 1
level: cause
---

# Backlog: quota governor exhausted percent ignores the 30-minute start floor

## Problem statement

`scripts/quota_governor.py` classifies any primary window reading with `used_percent >= EXHAUSTED_PERCENT` (95.0) as `exhausted`, causing both execution and authoring lanes to receive integrity `defer` verdicts even when at least 30 minutes remain in the five-hour window and `scripts/quota_window_probe.py` returns `pause_decision: "continue"`.

## Exact location

`scripts/quota_governor.py:29` (`EXHAUSTED_PERCENT = 95.0`) and `scripts/quota_governor.py:170-173` (`evaluate_pressure`).

## Observed consequence

Verified directly on 2026-12-03 during `execute-plan` Step 1.2b review of `docs/history/plans/2026-12-03-quota-pause-start-floor-vs-token-percent.md`: feeding the probe's `96.0% used, 101m remaining` `continue` report into `quota_governor.py` produced `class: exhausted` (`primary used_percent 96.0 at or above 95.0`) and `verdicts: {'execution': {'verdict': 'defer'}, 'authoring': {'verdict': 'defer'}}`. Live maintenance turns that consult the governor at 96% used with 101 minutes remaining will still defer both lanes under the governor's integrity-defer arm.

## Suggested fix

Align `scripts/quota_governor.py:evaluate_pressure` (and its focused test suite `scripts/test_quota_governor.py`) with the 30-minute primary-window start floor so `exhausted` fires only at an actual provider wall (`used_percent >= 100.0`) or when `used_percent >= 95.0` with fewer than 30 minutes remaining on the primary window. Keep `constrained` and secondary-window reporting unchanged.

## Why not fixed now

Explicitly fenced out of scope by `docs/history/plans/2026-12-03-quota-pause-start-floor-vs-token-percent.md` (Outcome line 41 and Review Scope Out of scope line 91: "Changes to secondary-window reporting, pricing, or the governor's exhausted class"). Captured per `receiving-review` Backlog capture.

## Source reference and hygiene

- Source: `execute-plan` Step 1.2b intermediate review (`correctness-completeness` F2, High, non-blocking, plan-related: no) of `docs/history/plans/2026-12-03-quota-pause-start-floor-vs-token-percent.md` on 2026-12-03.
- Suggested driving force: automation.
- Capture hygiene: checked with `bash scripts/check-no-em-dash.sh file` and `bash scripts/scan-public-hygiene.sh`.
