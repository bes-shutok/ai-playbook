---
worth: no
reason: declined 2026-11-23 (stale): scripts/dirt_regression_gate.py deleted by e7abdec40
where: unknown
added: 2026-10-23
---
# Dirt classification reads HEAD the runner pins only after the gate

- Age: new (2026-10-23)

## What is owed

In the done runner's captured-tree landing, the gate classifies the captured tree against whatever HEAD is when the gate subprocess reads it, while the runner pins `head_oid` afterwards; a competing commit restoring base-era text between gate start and pin escapes classification yet the landing proceeds. The window is sub-second and done runs are lock-excluded (only a direct out-of-band commit can fire it), and the change narrows a much wider pre-existing gap, so this is a residual hardening row, not a defect.

## Witness

2026-10-23 Task 1 intermediate review (risk lens F3, Medium non-blocking, mechanism high-confidence).

## Suggested shape

Pass the runner-pinned base/head identity into the gate (new optional args), or re-classify if the pinned HEAD differs from the gate's observed HEAD.
