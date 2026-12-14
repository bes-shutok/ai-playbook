---
worth: yes
reason: two runner self-tests stay red under host saturation even when the inner runner's cleanup grace is raised, so the grace change alone cannot clear the landing gate
where: scripts/test_required_test_suite.py (test_global_deadline_and_signal_cancellation_write_complete_partial_reports; test_zero_failure_flap_recovers_with_recorded_attempts_and_exact_accounting)
added: 2026-12-16
seen: 2
level: cause
---

# Backlog: required-suite self-tests stay red under saturation after the grace change

## Observed versus expected

Expected: after the cleanup-grace change in the runner self-tests (plan `docs/history/plans/2026-12-15-self-test-inner-runner-cleanup-grace-under-load.md`), the self-test file passes quiet, and it passes in saturated replays. Observed: at grace 1 (edited code), two tests failed in all five saturated runs. Both run at grace 0.1 before and after the edit, so the grace change cannot alter them.

## Witness (2026-12-16, saturated replay, unedited code)

Five unsandboxed runs with 14 busy loops (host load 14 to 313) recorded only a red count per run (10, 9, 9, 8, 9 of 10 red). Per-test results were not saved to disk, so this witness makes no per-test claim.

## Witness (2026-12-16, saturated replay, edited code at grace 1)

Five unsandboxed runs (host load 3 to 87). Failing tests per run, from the saved logs:

- Run 1: zero-failure-flap, global-deadline.
- Run 2: proven-safe-serial, unknown-shard-parallel, zero-failure-flap, global-deadline.
- Run 3: zero-failure-flap, global-deadline.
- Run 4: zero-failure-flap, global-deadline, registration-directory.
- Run 5: safe-unittest-class-grouping, zero-failure-flap, global-deadline, registration-directory.

Zero-failure-flap and global-deadline failed in all five runs. The other three failed in one or two runs each, and their cause is open.

## Witness (2026-12-16, quiet full-file run, edited code)

`python -m pytest scripts/test_required_test_suite.py` ran twice. Run one passed 76 of 76. Run two failed one test: test_global_deadline_and_signal_cancellation_write_complete_partial_reports, with `FileNotFoundError` on the `signal-descendant.pid` file under the test's temporary root. The same test passed alone on the edited code (1 passed in 7.42s) and on the unedited code (1 passed in 5.40s).

## Cause (suspected, not yet traced)

The global-deadline test sets a one-second suite timeout (`--suite-timeout 1`). The runner takes the cleanup grace out of that window. The test expects the child to write its pid file before the deadline. Under load the child can start later than one second, so the file is missing. The plan records the same limit: grace 1 leaves no time to start the child. The flap-recovery test builds its runner with `cleanup_grace=0.1` directly (`scripts/test_required_test_suite.py`, the flap test that ends near line 1221), so the helper default cannot reach it. Its failures were the status check at line 1214 (report status `failed`, suite `collection_error`) and, in one run, five recorded attempts where the test expects two (line 1220). That is a separate cause, not traced.

## Smallest proposed correction (not applied)

Investigate before any change. The first candidate is a pid-file wait that does not depend on the suite-timeout window. A second candidate is a longer suite timeout for this one test. Each candidate changes the test's assertions, so the choice needs the investigation evidence. Do not change the runner.

## Why it matters

The landing gate runs these self-tests in the full required suite. A saturated host can turn the gate red for a reason the grace change does not address.
