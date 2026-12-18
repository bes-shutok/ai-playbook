---
worth: yes
reason: the required suite runs the landing script's own test file as one serial shard that takes about 220 seconds in the gate, close to the 270-second suite budget, so landings fail on timeout even when the code and tests are green
where: scripts/run_required_test_suite.py (per-script and suite budgets, shard scheduling), scripts/test_land_squash.py (the single shard)
added: 2026-12-18
seen: 1
level: cause
---
# The landing script's test file cannot finish inside the required-suite budget

## Observed versus expected

**Observed:** on 2026-12-18 four landing attempts for the learn and investigate branches stopped at the required suite. Each run reported `status: timeout` or `failed` with timeouts only (no assertion failures). In one run `scripts/test_land_squash.py::LandSquashTest` reported `timeout`. In a later run the same shard passed in 220.6 seconds. Standalone, under `unittest` at load about 10, the same 75 tests took 357.6 seconds and passed.

**Expected:** a green branch lands on the first attempt when the host is not saturated. The gate's budgets fit the suites it runs.

## Why it keeps happening

The runner classifies `scripts/test_land_squash.py` as `isolated-fixture pytest` and gives it one shard (`scripts/test_land_squash.py::LandSquashTest`). The profile suite, by contrast, is `unittest` and is split into method batches that run in parallel. So the landing suite runs serially in one worker, and its duration sets a floor near 220 seconds. Nothing compares a suite's measured duration with the budgets: the suite budget is 270 seconds and the per-script budget is 60 seconds.

## Candidate remedies (not decided)

- Measure which tests in the file dominate the time, then cut that cost (fixture setup or lock polling, not test coverage).
- Let the runner split this file into parallel batches, as it does for the unittest suites.
- Raise the suite budget. This adds wait time to every landing and keeps the single serial shard.
- Narrow the gate for landings whose change touches only corpus files. This needs a per-file check of which suites read the live corpus.
- Remove the test gate for corpus-only landings. This removes a gate, so it needs an operator decision.
