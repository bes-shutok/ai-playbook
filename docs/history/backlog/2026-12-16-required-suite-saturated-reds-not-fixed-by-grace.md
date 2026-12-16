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

## Scope extension (operator answer 1, 2026-12-16)

Operator answer 1: the self-test grace plan (`docs/history/plans/completed/2026-12-15-self-test-inner-runner-cleanup-grace-under-load.md`, landed `a8fd01173`) stays archived. This row analyzes every leftover red self-test under saturation, not only the two named above. Scope: each failing test is classified as flaky, race condition, harness budget, runner budget, or needs refactor or removal, and gets one disposition.

Evidence already recorded:

- The grace-2 bar (five green runs at host load below 40) is met. The saturated replay (14 busy loops, load above 40) is red in every run at grace 2: 13 to 18 failures per run.
- One saturated pass at grace 2 (load peak 183) gave 4 harness `subprocess.TimeoutExpired` (the test's own `timeout=` calls), 9 runner outcome mismatches (`collection_error` with an empty message, or outcomes that differ from `passed`, `timeout`, or `cancelled`), and 2 cleanup checks.
- The empty `collection_error` comes from `scripts/run_required_test_suite.py:2057-2059`: the parent reports only `error` and stderr, and drops the worker's `cleanup_error`. This hides the cause. The collect worker passed 15 of 15 under saturation at grace 2 on a small fixture. The worker's process-tree snapshot passed 40 of 40 at grace 1 and 2 (worst 0.42 s) and failed 37 of 40 at grace 0.1, so the snapshot is not the cause at grace 1 or 2.

Open:

- Surface `cleanup_error` in the runner's collection report (a runner change, so it needs its own plan).
- Classify every failing test in a saturated pass with its inner-runner message, then decide fix, refactor, or removal per test.
- Decide whether the harness `timeout=` values in these tests need a budget change or a redesign.

## Witness: zero-failure-flap self-test under saturation (2026-12-17)

Plan `docs/history/plans/2026-12-16-required-suite-zero-failure-flap-live-attempt.md`, Task 1 committed as `35f4cae7a` on `exec/required-suite-zero-failure-flap-live-attempt-t1` (collection and second attempt fabricated; no child process runs; claim branch not landed). Focused test run through the declared test venv (`~/.agents/venvs/ai-playbook-test`) with `scripts/` on `PYTHONPATH`, outside the sandbox. Records (host 1-minute load read before each run, 36 bounded busy loops):

- Quiet host: passed in 0.1 s.
- Red-proof (retry condition disabled in a scratch copy; the runner loaded from the copy, as the plan requires): red on status `failed`, as expected.
- Saturated runs 1 to 5 (load 212 to 225): all passed.

Not repeated in this session: the Task 1 pre-edit saturated probe, and the full-file validation run (the facts policy `focused-never-full` applies). The probe record of 2026-12-16 stands as the baseline. Other tests in the file were not run here, so no separate red is claimed or ruled out.

## Witness: five saturated full-file runs (2026-12-17)

Plan `docs/history/plans/completed/2026-12-17-required-suite-collect-snapshot-budget-completed.md`, Task 2, on the edited runner (`5fa37691e`). Each run used `$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_required_test_suite.py`, outside the sandbox, with the 1-minute load read before and after:

- Run 1: load 328.57 before, 171.28 after; 5 failed, 77 passed, exit 1.
- Run 2: load 171.28 before, 159.48 after; 5 failed, 77 passed, exit 1.
- Run 3: load 159.48 before, 155.68 after; 4 failed, 78 passed, exit 1.
- Run 4: load 155.68 before, 146.25 after; 3 failed, 79 passed, exit 1.
- Run 5: load 146.25 before, 136.43 after; 5 failed, 77 passed, exit 1.

No run was green; 22 reds in total. The two child-timeout tests (term-ignoring descendant, term-ignoring new-session descendant) and the global-deadline test failed in all five runs. Each of these failed once in the runs listed: focused-selection (runs 1 and 5), proven-safe-serial (run 1), flap-retry (run 2), inventory-drift (run 2), class-only sharding (run 3), hostile-environment pinning (run 5). None of the six tests added in Task 1 was red.

Worker `ps` timeout attribution over the 22 reds: yes 0; no 3 (global-deadline in runs 2 to 4, where `signal-descendant.pid` was missing, so the child did not start before the deadline); listed by name only 2 (global-deadline in runs 1 and 5, the test's own 5-second `subprocess.TimeoutExpired`); unattributable 17 (assertion mismatches where the parent drops `cleanup_error`, so no cause is named). No saved output names a snapshot or verification timeout. This window therefore shows neither the floor fixing these reds nor the floor causing them. The cluster stays Open.
## Witness: global-deadline first half under saturation (2026-12-17)

Plan `docs/history/plans/2026-12-16-required-suite-global-deadline-pid-race.md`, Task 1 committed as `b1f913648` on `exec/required-suite-global-deadline-pid-race-t1` (suite timeout 4, per-script timeout 30, outer timeout dropped, status assertion added; the claim branch is not landed). The focused test ran through the declared test venv (`~/.agents/venvs/ai-playbook-test`), outside the sandbox. Records (host 1-minute load read before each run):

- Quiet host: passed in 9 s, status `timeout`.
- Saturated run 1 (load 146): passed. Run 2 (load 182): passed.
- Saturated run 3 (load 188): red in 1.9 s, status `failed`, not `timeout`. The collect worker printed `ok: false` with `cleanup_error`; the runner reported an empty `collection_error`, the same shape as the origin evidence above.
- Instrumented scratch runner (not committed), pinned grace 0.1: red in 6 of 6 runs (load 137 to 151). Each collect marker carried `cleanup_error: worker process-tree snapshot failed: TimeoutExpired ... ps ... timed out after 0.075 seconds`.
- Scratch experiment, grace 2 (not committed): red in 3 of 3 runs (load about 220), status `failed`; the cause was not captured.
- Signal half: red once at load 207 (`active suite should start before signal`), a separate cause, not fixed here.
- Red-proof (deadline watcher disabled in a scratch copy): the edited test fails on status, as the plan requires.

Finding: the first-half red under saturation comes from the collect worker's process-tree snapshot budget at the pinned grace 0.1, before the child test starts. It is not the startup window the plan targets, so the 6-second step does not address it. The plan's premise that the cleanup grace is not an input holds for the child leg only. The five-pass bar is not met, and the plan stays open for an operator decision on the runner-side fix recorded above.

## Witness: global-deadline self-test saturated window, plan stop (2026-12-17)

Plan `docs/history/plans/2026-12-16-required-suite-global-deadline-pid-race.md`, Task 1 committed as `7405e172c` (suite timeout 4, per-script timeout 30). The saturated runs used 24 busy loops, each ended by its own 120 second timeout, with host load read just before each run.

Round 1, suite timeout 4 (load before each run in brackets):
- Run 1 [280]: signal-half red (SIGINT: `active suite should start before signal`; SIGTERM: descendant still live). Not counted.
- Run 2 [178]: first-half red (`signal-descendant.pid` missing, so the child did not start before the deadline). Counted as a restart.
- Run 3 [204]: signal-half red (same shape as run 1). Not counted.
- Run 4 [253]: first-half red (pid file missing). Counted as a restart.
- Run 5 [283]: passed.

Round 2, suite timeout 6, the one change the plan allows (load before each run in brackets):
- Run 1 [279]: passed.
- Run 2 [296]: first-half red (status `failed`, not `timeout`).
- Run 3 [275]: first-half red (pid file missing).
- Run 4 [237]: passed.
- Run 5 [276]: first-half red (pid file missing).

Three first-half reds at timeout 6 meet the plan's stop rule: the task stops with this finding recorded and no further change to the constant. The branch keeps the committed timeout of 4. The validation commands and the landing were not run.

Finding: at this load the first half fails in the test's own deadline path before the child starts, and a larger suite timeout does not fix it. This matches the snapshot-budget finding above, so the cause is the collect worker's process-tree snapshot budget, not the startup window. Fixing it is a separate task.
