---
worth: no
reason: declined 2026-11-23 (stale): test_done_run_wrapper.py deleted in e7abdec40
where: scripts/test_done_run_wrapper.py
added: 2026-11-21
---
# Backlog: doctored sweep seam comment's "and passes" lacks its object


## Problem

The wrapper commit shard's helper seam comment (`scripts/test_done_run_wrapper.py`, `DoneRunRollingLogRefBoundCommitTest` fixture region) says the doctored `done_sweep_gates.sh` "captures the sweep subprocess's argv one argument per line and passes"; "passes" has no object, and the script forwards nothing - it writes `$@` to `sweep-argv.txt` and echoes `OUTCOME: pass`.

## Observed vs expected

Observed: the sentence parses two ways (forwarding the captured argv, or passing the run through).
Expected: give the verb its object: "captures the sweep subprocess's argv one argument per line and exits pass," or equivalent.

## Scope arms (fix)

1. Comment-only edit inside the test file; no fixture or production change.
