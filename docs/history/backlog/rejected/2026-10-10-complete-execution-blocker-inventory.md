# Backlog: keep completed-plan blocker inventories aligned

- **Filed:** 2026-10-10
Status: rejected (2026-11-22; non-blocking review or certification residual with no witnessed incident; 2026-11-22 triage sweep under the Machinery admission protocol)
- **Workflow:** backlog
- **Priority:** low
- **Origin class:** fresh code review finding
- **Class:** documentation
- **Driving force:** traceability
- **Skill/step:** `docs/history/plans/completed/2026-10-10-plan-scope-gist-surface.md`

## Problem

The completed plan has two lists described as execution-blocker records. The earlier list omits `docs/history/backlog/2026-10-09-scheduler-turn-boundary-stops-live-lanes.md`, which appears in the later “Separate blocker records” list. Readers can mistake either list for the complete inventory.

## Expected

Keep one authoritative blocker inventory, or label the earlier references as a subset and link to the full list.

## Workaround

Use the later “Separate blocker records” list as the complete inventory; it includes the scheduler-turn-boundary record.

## Source

- 2026-10-10 fresh execute-plan Phase 3 contract-docs review, finding `consistency#divergent-blocker-inventories`.
