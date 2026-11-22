---
worth: no
reason: declined 2026-11-23 (stale): done_run.sh deleted in e7abdec40
where: scripts/done_run.sh
added: 2026-11-22
---
# Backlog: span pin's wrapper oid pre-filter bound lacks a malformed-oid wrapper witness



## Problem

The restored transport comment (`scripts/done_run.sh` ~2196-2200) bounds the unquoted `$SWEEP_PIN_ARGS` expansion by "the pre-stage guard's whole-string equality ... the `--expected-oid` parser pre-filters", and the pre-filter is real (`scripts/done_run.sh:1478-1480`, `^[0-9a-f]{40}$|^[0-9a-f]{64}$`, malformed input exits 3), but no wrapper shard case feeds a malformed oid through the commit path: every pin-transport case delivers a full 40-hex oid. A regression that loosens or removes the pre-filter would let the expansion carry arbitrary tokens toward the sweep argv with no failing test.

## Observed vs expected

Observed: the wrapper commit shard witnesses the pin delivery only for the well-formed 40-hex class (both `test_pair_commit_sweep_receives_captured_base_pin` and its no-pin sibling deliver full oids); the malformed-oid refusal arm (`done_run commit: --expected-oid: malformed expected starting OID`) has no wrapper-level witness. Expected: one commit-shard case driving a malformed expression (for example `main..HEAD`) through the commit-shard helper seam and asserting the commit-path refusal, so the cited bound stays a tested invariant rather than a comment claim.

Severity per the r2 panel: Low, blocking no (the reachable input class today is exactly 40/64-hex; the sole production caller byte-compares EXPECTED_OID against `git rev-parse --verify HEAD` before the pin is built).
