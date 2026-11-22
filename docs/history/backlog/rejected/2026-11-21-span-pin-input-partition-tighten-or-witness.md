---
worth: no
reason: declined 2026-11-23 (stale): done_sweep_gates_lib.py and span pin deleted in e7abdec40
where: unknown
added: 2026-11-21
---
# Backlog: span pin accepts any rev-parse expression while its prose promises a full commit oid



## Problem

The landing sweep's `--archive-span-base` contract prose says "a full commit oid, the caller's captured base" (usage error text, `_usage()`, the wrapper heredoc, the `_pin_transport_refusal` docstring), but the entry check resolves ANY rev-parse-resolvable expression (branch name, short oid, HEAD) and pins the resolved oid. After the Phase 3 r1 fix the resolved-oid pinning makes symbolic deliveries span-safe (verification and pin share one read, HEAD equality enforced on that value), but the documented partition (full oid only) is still not the accepted runtime representation, and the raw-to-resolved normalization path is unwitnessed - every suite case delivers a full 40-hex oid.

## Observed vs expected

Observed: a future caller passing a symbolic ref silently takes behavior the prose says is a usage error; the normalization path has no witness.
Expected: either tighten the lib entry check to the documented shape (a full-hex gate beside the empty-value check, refusing otherwise with the same exit-3 usage-error shape, mirroring the wrapper's `--expected-oid` parser), or witness the accepted partition with a case delivering a short oid and asserting the pinned ctx value equals the full resolved oid - one decision, made explicit in the usage text either way.

## Scope arms (fix)

1. Exactly one of the two arms lands (tighten or witness), with the usage text updated to match the implemented partition.
2. The current caller (done_run.sh EXPECTED_OID) is unaffected under either arm.
