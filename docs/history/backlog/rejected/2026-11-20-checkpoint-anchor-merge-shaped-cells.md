---
worth: no
reason: declined 2026-11-23 (stale): Checkpoint-anchor arm 2 gone from plan_readiness.py
where: scripts/plan_readiness.py
added: 2026-11-20
---
# Backlog: checkpoint-anchor arm 2 merge-shaped cells - diff-body pollution and unpinned merge behavior

- **Skill/step:** `scripts/plan_readiness.py` arm 2 subject scan (lines ~1544-1553); `scripts/test_plan_readiness.py` PlanCheckpointAnchorWarningsTest (no merge-shaped cell)
- **Dedup probe:** searched open rows for `merge`, `diff-merges`, `wip scan`; no existing row

## Observed versus expected

Observed (empirically verified): merge output pollutes the subject-only scan (false silence) and the merge path is uncanaried. Expected: the arm scans only true commit subjects (e.g. `--no-diff-merges` or subject-only plumbing), and canaries pin both the merge-delivered-`wip:` silence and the first-parent simplification behavior.

## Suggested correction

Switch arm 2 to subject-only output (or filter diff lines), add merge-shaped canaries (silent when `wip:` arrives via --no-ff merge; documented first-parent simplification behavior).
