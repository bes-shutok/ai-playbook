---
worth: no
reason: declined 2026-11-23 (stale): done_run.sh deleted in e7abdec40
where: scripts/done_run.sh
added: 2026-11-21
---
# Backlog: span pin's env -u (empty declared-channel) sweep arm never witnessed carrying the pin


## Problem

The step-12 commit sweep delivery was added to BOTH invocation lines (`scripts/done_run.sh`: the channel arm and the `env -u DONE_SWEEP_DECLARED_STAGE_PATHS` arm), but both wrapper-shard witnesses stage `PLAN_LOG` via `--stage`, so `compose_declared_channel` always composes a non-empty channel and only the channel arm is exercised. The env -u arm carries a pin only when channel composition fails while `EXPECTED_OID` stays set - a rare error path where a pair-carrying transaction still commits.

## Observed vs expected

Observed: a dropped or typo'd `$SWEEP_PIN_ARGS` on the env -u line would pass every test while silently falling back to the ambient span on exactly the error path where a pair-carrying transaction still commits.
Expected: a third shard case forcing the empty channel under a pair (a declared path containing an embedded newline is excluded from the channel with one warning, leaving the channel empty with the pair intact), asserting the captured argv still carries `--archive-span-base <oid>`; or collapsing the two invocation lines into one.

## Scope arms (fix)

1. The witness (or the collapse) stays inside the wrapper commit shard; no production behavior change beyond what the collapse itself would make.
2. The rare-error-path semantics (empty channel under a live pair) stay fail-closed to the ambient span only when no pin is delivered.
