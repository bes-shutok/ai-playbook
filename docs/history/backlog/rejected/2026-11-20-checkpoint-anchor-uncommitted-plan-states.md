---
worth: no
reason: declined 2026-11-23 (stale): Checkpoint-anchor arms gone from plan_readiness.py
where: scripts/plan_readiness.py
added: 2026-11-20
---
# Backlog: checkpoint-anchor probe blind to uncommitted plan states; staged-only shape gets a vacuous arm-2 message

- **Skill/step:** `scripts/plan_readiness.py` plan_checkpoint_anchor_warnings arms 1-2 (~1528-1559)
- **Dedup probe:** searched open rows for `staged`, `uncommitted`, `worktree state`; no existing row

## Observed versus expected

Observed: uncommitted modified bytes are invisible to both arms; staged-only plans get a partially vacuous warning line. Expected: the warning text names the actual state (staged-only vs committed-unanchored), and the uncommitted-modification blind spot is either covered or documented as out of the probe's contract.

## Suggested correction

Key the arm-2 message on whether any touching commit exists (distinct text for the staged-only cell); decide and document the uncommitted-modification posture; add a staged-only canary.
