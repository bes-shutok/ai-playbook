---
worth: yes
reason: a shard records a green test set with a mismatched collected/executed identity set under host load, misreporting the outcome as accounting_error; witnessed during the same landing attempts as the cap row
where: scripts/run_required_test_suite.py
added: 2026-11-30
seen: 1
level: cause
---
# Backlog: accounting_error under host load misreports a green shard set

## Observed versus expected

Expected: a shard whose tests all pass reports passed, and the suite outcome reflects the tests. Observed (2026-11-28, during the three refused landings): a shard recorded `accounting_error` with a green test set - the identity bookkeeping (collected/executed sets against the inventory, the block near scripts/run_required_test_suite.py:1665 shard-side and :1983 suite-side) mismatched under host load while every test passed. Re-witnessed 2026-11-29 with a pristine-main differential showing 4 failing shards where a pinned branch failed 1-2.

## Why it keeps happening

The identity bookkeeping reads shard output whose under-load behavior (truncated or interleaved test-id reporting) diverges from the standalone form; the accounting check treats the mismatch as an error outcome on the suite record even when every executed test passed.

## Candidate directions

Derive the identity comparison from the shard JSON contract line the suite already emits (`__AI_PLAYBOOK_REQUIRED_SUITE_JSON__`) rather than parsed output tails; quantify the mismatch class with a load fixture; decide whether a green-set accounting mismatch downgrades to a warning with the mismatch recorded.
