---
worth: yes
reason: budget_pause records pinned in agents/skills/plans/budget-gate.md omit a pause-recorded timestamp and window-binding field, preventing immediate fleet-cap wall release and primary-vs-secondary discrimination
where: agents/skills/plans/budget-gate.md:104-108
added: 2026-12-03
seen: 1
level: cause
---

# Backlog: budget_pause record omits pause-recorded timestamp and window binding

## Problem statement

The `budget_pause` record schema pinned in `agents/skills/plans/budget-gate.md:104-108` records only the runtime, the reset epoch and ISO time, the thresholds used, the next step, and `resume_scheduled: no`. It omits both the pause-recorded instant and the binding window (`primary` vs `secondary`), even though weekly secondary pauses append to the same `{tmp_dir}/plan-requirements-<slug>.md` sink (step 2).

## Exact location

`agents/skills/plans/budget-gate.md:102-108` (pause protocol steps 2-3) and its downstream reader `scripts/execute_plan_runtime.py:1051-1063` (which currently reads the first ISO timestamp in the file, matching the future reset time).

## Observed consequence

During Phase 3 Round 2 review of `docs/history/plans/2026-12-03-fleet-cap-progress-evidence-live-count.md`, `agents/skills/maintenance/guards.md:16` required a resolvable pause-recorded instant (never the future `reset_at_epoch`) and primary-window binding to release a quota-walled worker's fleet-cap slot immediately under newest-evidence-wins. Because `budget_pause` records omit both fields today, `guards.md:16` must treat such `budget_pause` records as undecidable (failing closed and releasing only via the 2-hour recency-window staleness arm instead of immediately), whereas quota-pause park records (`pending_dispatch.decided_at`) and timestamped `rate_limited:` manifest stop lines release immediately.

## Suggested fix

Add two explicit fields to the `budget_pause` record schema in `agents/skills/plans/budget-gate.md` step 3: `paused_at: <UTC ISO timestamp>` (the pause-recorded instant) and `binding: primary|secondary`, and update `scripts/execute_plan_runtime.py:1051-1063` (plus focused tests) to parse `paused_at` rather than the first ISO timestamp in the file.

## Why not fixed now

`agents/skills/plans/budget-gate.md` is explicitly fenced out of scope by `docs/history/plans/2026-12-03-fleet-cap-progress-evidence-live-count.md` (Review Scope Out of scope line 102: "the append-only `budget_pause` sink stays as-is, read-only as wall-record evidence"). Captured per `receiving-review` Backlog capture.

## Source reference and hygiene

- Source: `execute-plan` Phase 3 Round 2 code review (`risk` F1 High blocking / F3 Low) of `docs/history/plans/2026-12-03-fleet-cap-progress-evidence-live-count.md` on 2026-12-03.
- Suggested driving force: efficiency.
- Capture hygiene: checked with `bash scripts/check-no-em-dash.sh file` and `bash scripts/scan-public-hygiene.sh`.
