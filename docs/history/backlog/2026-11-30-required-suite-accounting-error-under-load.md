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

## Disposition (adjudicated 2026-12-01; evidence wait)

The operator answered this row's question file (docs/history/questions/answered/2026-12-01-required-suite-accounting-evidence.md, answer "ok", recommended option accepted 2026-12-01): keep this row open until a failing worker result with its expected test list is captured, then repair the failing part; no gate weakening and no retry broadening before then. That cause pass adjudicated all three directions: the tail-parsing premise is ruled out (identity already reads the worker JSON marker the worker emits, scripts/run_required_test_suite.py:1195, parsed at :1756, unchanged since 84b29bb66); 4f4086790 separates real failures from zero-failure flaps and retries the latter (tests at scripts/test_required_test_suite.py:840, :882, :1120); the 2026-12-01 load attempts (4 and 8 workers, exact accounting) did not reproduce host load. The 2026-12-03 idle authoring run re-derived this disposition from current source and wrote no plan: no implementable scope exists under the answer. This row stays the incident record to cite when a captured failing shard arrives.

