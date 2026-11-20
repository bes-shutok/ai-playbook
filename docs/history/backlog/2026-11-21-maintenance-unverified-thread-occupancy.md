# Backlog: an unrelated active Codex thread was treated as maintenance lane occupancy

- **Filed:** 2026-11-21, user-directed correction of the interactive Codex maintenance turn
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class
- **Origin class:** self-serving
- **Driving force:** automation
- **Severity and source:** High; the user confirmed no parallel Codex session was working on the maintenance task; capture hygiene: `scan-public-hygiene --files` pass
- **Skill/step:** `agents/skills/maintenance/decisions.md` (runtime-scoped occupancy and same-target holds) and `agents/skills/maintenance/guards.md` (lane occupancy evidence)
- **Cluster:** docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md (same 2026-11-21 false-stop episode; this row owns unsupported occupancy evidence, the sibling owns the child-tool gate)
- **Dedup probe:** searched open backlog names and Problem bodies for `active thread`, `parallel Codex session`, `runtime scoped occupancy`, `same-target maintenance`, and `unverified occupant`; nearest are the completed `docs/history/plans/completed/2026-10-31-maintenance-runtime-scoped-capacity.md` (known cross-runtime ordinary occupants) and `docs/history/backlog/2026-11-06-raced-pick-ordering-precedence-tension.md` (authoring race and coverage ordering); this row concerns using thread presence without evidence of an owned target or lane claim.

## Problem

**Observed:** the 2026-11-21 maintenance analysis treated an active Codex thread as a possible parallel maintenance worker, although the user confirmed no parallel session was working on this task. That possibility contributed to the false-stop analysis without evidence that the thread held a maintenance claim, selected the same target, or occupied the relevant lane. Maintenance's occupancy rules already distinguish runtime capacity, same-target holds, and audit/re-triage exclusivity; an unrelated active thread is not itself proof of any of those conditions.

**Expected:** derive occupancy from the maintenance state, claims, worktrees, and runtime-owned evidence named by the guard. Treat a thread as a blocker only when the prescribed evidence proves the relevant same-target or exclusive-lane condition; otherwise continue with the normal lane decision.

## Suggested fix

Clarify the occupancy evidence boundary in the existing maintenance decision procedure and add a companion scenario to the existing continuation suite: an unrelated active thread with no matching claim or target does not block, while a proven same-target claim still does.

## Why not fixed now

This row records the operator's correction as a separate cause from the child-only primitive false stop. Investigation will determine whether one plan can address both without adding a gate or duplicating existing occupancy rules.

## Machinery admission

No new gate, validator, lock, ledger, or required ceremony is recommended. Extend the existing continuation scenario suite; do not add a new blocking surface.
