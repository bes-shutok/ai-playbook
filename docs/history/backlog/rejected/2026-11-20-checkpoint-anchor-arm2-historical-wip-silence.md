---
worth: no
reason: declined 2026-11-23 (stale): Checkpoint-anchor arms no longer exist in plan_readiness.py (205 lines after e7abdec40/a637b4ac1)
where: scripts/plan_readiness.py:1546
added: 2026-11-20
---
# Backlog: checkpoint-anchor arm 2 permanently silenced by any historical wip: commit, missing later unanchored edits

- **Skill/step:** `scripts/plan_readiness.py:1546-1552` arm 2
- **Dedup probe:** searched open rows for `historical`, `any wip`; no existing row

## Observed versus expected

Observed: the arm detects only the never-anchored state. Expected: decide whether the arm should also flag newest-bytes-unanchored states (e.g. newest touching commit unanchored and non-landing-shaped despite historical wip), or document the existence-keying as the intended contract.

## Suggested correction

Either add a newest-edit arm or document the existence-keying in the docstring and registry note as the designed posture.
