# Backlog: Codex maintenance treats a child-only primitive as a session-wide stop

- **Filed:** 2026-11-21, user-directed analysis of the interactive Codex maintenance turn
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class
- **Origin class:** self-serving
- **Driving force:** automation
- **Severity and source:** High; the 2026-11-21 maintenance turn stopped before dispatch or authoring despite 9% primary quota use and an abundant governor result; capture hygiene: `scan-public-hygiene --files` pass
- **Skill/step:** `agents/skills/maintenance/decisions.md` (D2), `agents/skills/maintenance/zcode-scheduling-primitives.md` (in-session authoring), and `agents/skills/maintenance/template-authoring.md` (child blueprint first action)
- **Cluster:** docs/history/backlog/2026-11-21-maintenance-unverified-thread-occupancy.md (same 2026-11-21 false-stop episode; this row owns the child-tool gate, the sibling owns unsupported occupancy evidence); docs/history/backlog/2026-10-31-maintenance-autopilot-zcode-session-per-pick.md (same D-17 continuation surface, but that row owns ZCode fresh-session dispatch)
- **Dedup probe:** searched open backlog names and Problem bodies for `D-17 false stop`, `Codex in-session authoring`, `missing automation primitives`, `child first action`, and `5h continuation`; nearest are `docs/history/backlog/2026-11-13-continue-loop-rerun-invisible-at-authoring-closeout.md` (authoring closeout omits its execution re-run) and the completed `docs/history/plans/completed/2026-11-07-maintenance-d17-false-terminal-stop.md` (D-17 scenario mapping); this row is the earlier lane-selection boundary where a child-only tool prerequisite prevented the in-session fallback from being considered.

## Problem

**Observed:** the 2026-11-21 Codex maintenance turn reported healthy quota (9% primary use; governor `abundant`) and found eligible work, but stopped before dispatch or authoring because it could not perform the authoring blueprint's automation re-arm first action. The operator clarified that no parallel Codex session was doing this work. The in-session authoring primitive already permits the deciding turn to run the blueprint when quota is usable and the session can carry the loop; the child re-arm-first action belongs to a child-dispatch path. The prior turn evaluated that child-only action before making the D2 lane decision.

**Expected:** choose the lane and dispatch mode from the maintenance decision and quota rules before evaluating child-only re-arm prerequisites. When D2 selects in-session authoring, run its in-session procedure and do not require automation listing or creation. Continue the loop after a successful landing while eligible work and quota allowance remain.

## Suggested fix

Clarify the decision ordering at the maintenance entry point and add a scenario to the existing D-17 maintenance continuation suite for abundant quota, dispatchable work, and absent automation primitives. The scenario should exercise the in-session path and preserve the ordinary child-dispatch prerequisite when a child is actually selected.

## Why not fixed now

This row is the user-directed capture for a fresh recurrence. The current turn is separating it from the independent false-occupancy signal before choosing the smallest shared plan; no code or skill change has been made yet.

## Machinery admission

No new gate, validator, lock, ledger, or required ceremony is recommended. Extend the existing continuation scenario suite; do not add a new blocking surface.
