---
asked: 2026-12-18
for:
  - docs/history/plans/2026-12-18-landing-skip-retest-unrelated-base.md
  - docs/history/plans/2026-12-18-corpus-only-landing-test-scope.md
answer: "Yes, write them"
---

# Question: Should the landing gate get a test slot with backoff retry, a retest skip, and a corpus-only scope, as three plans?

## Words used

- Landing gate: the `mise run test:required` run that `scripts/land_squash.sh` starts before it merges a branch.
- Slot: a lock file that lets only a set number of gate runs use the machine at the same time.
- `docs/tmp/test-suite-fast-feedback-runner-report.json`: the gate's JSON report; all runs write the same path.
- `scripts/test_land_squash.py`: the landing helper's test suite.
- `work/land-squash-shardable-2026-12-18`: the branch that split that suite across workers.
- Load flap: a gate failure with zero test failures and zero test errors, caused by machine load.

## Options

Recommended: Option 1, three plans in the order A, then B, then C.

Why: the gate failed on 2026-12-18 three times with no real test failure while the load average was 24 to 45, and the operator had to restart each landing by hand.

1. Plan A: one machine-wide slot (default 1, override by environment), a report file per run, and at most 3 landing-level retries of load flaps with a random delay of 0 to min(240, 30 * 2^attempt) seconds; slot wait up to 30 minutes, then stop with "gate busy".
2. Plan B (after A): when the base moved under the lock, skip the retest if the base commits touch no path the tests read.
3. Plan C (after B): a branch that changes only corpus paths runs only the corpus-lint suites.

## What happened

On 2026-12-18 the branch `work/land-squash-shardable-2026-12-18` failed the gate twice. The suite passed alone (1950 tests, 214 s) and then landed on the third attempt at load average 43. A parallel run overwrote the shared report `docs/tmp/test-suite-fast-feedback-runner-report.json`, so the failure cause was lost.

## Why it matters

Each load flap stops the landing and needs the operator. Parallel sessions make the load, and they also make the flaps more frequent.

## What I tried

- Made `scripts/test_land_squash.py` split across workers: its serial shard went from about 220 s to about 28 s. Flaps continued under load.
- The runner's own in-run retry (5 s base, doubling, 600 s budget) is cut short by the 270 s run limit, so it does not help under heavy load.

## Examples

- Load average 43: two gate runs at the same time fail; with one slot, the second run waits and then passes.
