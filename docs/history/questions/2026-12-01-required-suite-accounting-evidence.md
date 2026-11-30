---
asked: 2026-12-01
for:
  - docs/history/backlog/2026-11-30-required-suite-accounting-error-under-load.md
answer: "ok"
---

# Question: Should the suite accounting repair wait for a captured failure, or should we close the historical report?

## Options

1. **Recommended:** Keep the report open until a failing worker result and its expected test list are available, so we can diagnose it without weakening the gate.
2. Close the historical report after the passing checks, accepting that the same failure may need a new report if it returns.

## What happened

On November 28 and 29, 2026, the required test runner reported accounting mismatches in several concurrent runs. The surviving summaries record the mismatch labels and varying counts. They do not show the worker record and expected identity list for an affected shard.

## Why it matters

A real accounting mismatch can mean some expected tests never ran. Passing the gate despite the mismatch would hide that case. Closing the report would also lose a known intermittent symptom.

## What I tried

The cause pass found no cause supported by a failing record. The current runner already reads its test identities and counts from the worker JSON marker. The original implementation in 84b29bb66 used the same parser. The later classifier change in 4f4086790 separates real test failures and retries certain completed shards with intact accounting. The environment isolation in d1ca45c2a fixes a different source of interference. This history rules out the proposed switch from output tails to the worker marker, but it does not identify which field first went wrong in the historical cases.

On December 1, the four focused accounting and retry tests passed. The runner's own focused suite also passed with four workers and eight workers, with 69 tests in each run, no failures or errors, and exact accounting on every shard. These runs do not reproduce the original host load. The missing evidence is either a malformed or absent worker marker, a valid marker with its differing identities or counts, or an exact marker whose result becomes a mismatch in the suite rollup. Those cases call for different changes. Removing the mismatch check would let an incomplete run pass. Broadening retries before identifying the failure could hide a genuine defect.

## Examples

- With the first option, a future failing shard comes with its raw worker record and expected identities, and the repair can replace the failing part once they are compared.
- With the second option, the historical item closes and a later occurrence must be filed with fresh evidence.

## Words used

- Accounting: matching the tests expected, collected and executed.
- Shard: the group of tests assigned to one worker.
- Worker JSON marker: the line containing the worker's structured result.
- Suite rollup: the summary combined from all shard results.
- Gate: the check that must pass before landing changes.
