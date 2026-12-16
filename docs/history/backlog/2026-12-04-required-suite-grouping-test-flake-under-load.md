---
worth: yes
reason: the required-suite runner's own suite flaked once under full-suite load, and the runner backs the landing gate, so an untraced flake there can make landing verdicts nondeterministic
where: scripts/test_required_test_suite.py (test_safe_unittest_methods_are_grouped_by_class_on_full_run)
added: 2026-12-04
seen: 4
level: cause
plan: docs/history/plans/2026-12-06-required-suite-under-load-accounting-flake.md
---

# Backlog: required-suite grouping test flakes under full-suite load

## Observed versus expected

Expected: every focused-suite run of `scripts/test_required_test_suite.py` passes deterministically. The runner it tests backs the landing gate. Observed: on 2026-12-04, one full-suite run failed `test_safe_unittest_methods_are_grouped_by_class_on_full_run`. That run counted 1 failed and 71 passed in about 50.6s. The code under test was byte-identical to the preceding and following green runs.

## Witness

Four full-suite runs during one execute-plan boundary. Three were green (50.21s, 50.62s, 50.30s; 72 passed + 10 subtests). One was red with only this test failed. The failing test passes in isolation in 0.43s. It passed in the immediate full-suite re-run with no code change between runs. Suspected area: load-sensitive timing or cross-test state in the full-run grouping path. The root cause is untraced.

## Witness (second recurrence, 2026-12-04)

Recaptured 2026-12-04 during Task 2 verification of the duration-evidence plan. Two further full-suite runs of scripts/test_required_test_suite.py each failed one or two timing tests. Run one failed test_cancel_during_retry_wait_records_cancelled_shape_and_attempts and test_flap_retry_scales_waits_respects_budget_and_skips_real_failures. Run two failed test_flap_retry_scales_waits_respects_budget_and_skips_real_failures and test_inventory_drift_and_zero_collection_fail_closed. All three tests passed in isolation. A third full run was green (74 passed, 25 subtests, 60.52s). The code under test was byte-identical across the red and green runs. Same suspected class: timing assertions under full-suite load, no product change involved.

Phase 2 validation minutes later churned two more red full runs under the same load. Run one failed four timing tests. Only test_proven_safe_suite_runs_before_queued_unknown_serial_suite was captured by name. The other three names were lost to truncated output, an operator-side capture gap. Run two failed test_global_deadline_and_signal_cancellation_write_complete_partial_reports. Six distinct tests were seen failing across the episode: the four named above plus these two. The isolation run selected five of the six (all but the grouping test). It passed in 9.81s. The closing full run was green (74 passed, 25 subtests, 54.39s). The code under test stayed byte-identical across all runs.

## Witness (landing-gate churn, 2026-12-04)

The duration-evidence landing gate refused four runs in one hour. Host load averages sat at 17 to 24 throughout. Attempt one failed three tests: test_flap_retry_scales_waits_respects_budget_and_skips_real_failures. It also failed test_pytest_mixed_suite_reports_each_node_id_and_counts_failures_and_skips. It also failed test_zero_failure_flap_recovers_with_recorded_attempts_and_exact_accounting. Attempt two failed test_child_timeout_kills_a_term_ignoring_descendant_and_writes_failure_report. It also failed test_flap_retry_scales_waits_respects_budget_and_skips_real_failures again. It also failed test_global_deadline_and_signal_cancellation_write_complete_partial_reports. Attempt three failed the spawn-registration bootstrap test and one other timing test not captured by name. Attempt four failed test_pytest_mixed_suite_reports_each_node_id_and_counts_failures_and_skips alone. Every named test passed in isolation in under three seconds. Attempt five ran green with the host load falling (74 passed, 25 subtests, 55.84s) and the landing merged. The code under test was byte-identical across all five attempts.

## Witness (third recurrence, 2026-12-06)

Captured during the under-load-accounting-flake plan's Task 2 reproduction: eight induced-load full-file runs (26 CPU hogs, load 7-13, 65-73 seconds each, byte-identical code shas across all runs). The grouping self-test itself never failed (0 mentions in any run log). Run 7 failed instead: test_load_tests_entrypoint_uses_unittest_protocol plus one more test, both passing in isolation and in the surrounding runs; runs 1-6 and 8 were green. Same rotating timing class under load; the specific grouping assertion did not reproduce within the 8 attempts the plan's stop arm prescribes.

## Witness (fourth recurrence, 2026-12-15)

A landing of a docs-only branch ran the full required suite (`mise run test:required`, 8 workers) four times. Three runs failed inside the self-test file. One earlier run on the same source passed. Attempts one and three failed the same three tests: test_proven_safe_suite_runs_before_queued_unknown_serial_suite, test_large_fixture_safe_unittest_methods_use_bounded_batches, and test_unknown_suite_parallelizes_only_proven_independent_class_shards. Attempt two failed with a collection error. Host load was 9 to 26 during those runs. The delta was one plan file and one deleted prompt entry, so it could not reach these tests. The file passed alone twice (76 of 76, about 55s). The landing then used a narrowed doc-surface suite set, as the done skill allows.

## Cause (measured 2026-12-15)

All three tests call the `run_runner` helper (`scripts/test_required_test_suite.py:35-51`). The helper starts the real runner with `--cleanup-grace 0.1`. The runner uses the remaining grace as the timeout of its process-tree snapshot (the worker snapshot budget at `scripts/run_required_test_suite.py:1056-1062`). Under CPU saturation the snapshot call exceeds 0.1s. The runner then records `worker process-tree snapshot failed: TimeoutExpired` and the shard reads `accounting_error` or `collection_error`. The inner runner exits 1 and the test asserts exit 0. The product default grace is 2.0 (`scripts/run_required_test_suite.py:68`), so production runs do not take this path.

Measured on a 12-core host with 14 busy loops added (host load 80 to 199), replaying the inner call of the first test with a fixed fixture: grace 0.1 failed 2 of 2, grace 0.3 failed 3 of 3, grace 1 passed 5 of 5, grace 5 passed 2 of 2. Quiet runs with 6 busy loops passed in about 3s. Not yet checked: whether the six earlier-named tests (flap retry, global deadline, and others) use the same 0.1 grace.

## Witness (fifth recurrence, 2026-12-16, grace change)

The grace change was applied on the exec branch (WIP commit 38ed216dc, not landed). Five saturated replays at grace 1 (host load 3 to 87) failed in every run for two tests, global-deadline and zero-failure-flap. Neither test takes the helper default: the flap test builds its runner with `cleanup_grace=0.1` directly, and the global-deadline test runs at grace 0.1 before and after the edit. So the helper change cannot move them. Four other changed sites failed in some runs at grace 1: proven-safe-serial, unknown-shard-parallel, and safe-unittest-class-grouping (one run each), and registration-directory (two runs). Per-test results for unedited code were not saved to disk, so the grace change's effect on those four is not established. A quiet full-file run of the edited file passed once (76 of 76) and failed once on global-deadline with a missing pid file. The two tests that fail in every run move to `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md`. The grace change alone cannot clear the gate.

## Why it keeps happening

The grouping test exercises the full-run classification path with real subprocess work. That work sits near the suite's timing envelope, so a host-load slowdown can flip the test without any product change. The duration-evidence block this plan added will record the ratio when it happens again. Nothing yet distinguishes a flake from a regression in the landing verdict.

## Disposition (investigate skip, 2026-12-04)

Investigated 2026-12-04. Anchored learn invocation, single-origin scope. Roster examined: the accounting_error row keeps its own operator-adjudicated evidence-wait disposition. It is not grouped. The governing record is the completed self-test plan's execution note (docs/history/plans/completed/2026-11-23-required-suite-self-test-red-on-main.md). That note says a 0-3-test load tail was known to remain under the heaviest runs. Further sizing rides its captured-evidence protocol only when a landing blocks again. This row's witness is the protocol's first captured recurrence. It did not block a landing: isolation and the immediate re-run were green. Rejected now: a sizing or determinism pin for this test. Evidence basis: the protocol's trigger has not fired, per the execution note's own wording. Also rejected: a new flake gate. No witnessed landing refusal stands behind it. Held to the protocol: capture each recurrence here. Act on the protocol's trigger. No prompt entry routed.

Update (2026-12-04, post-landing): the protocol's trigger has now fired. Four landing refusals of the same rotating class stand in the landing-gate witness above. The captured-evidence protocol's sizing follow-through is now due in its own lane. This row records the trigger event only. The sizing is not improvised here.

## Witness (acceptance, 2026-12-16, grace 2 with test-file change)

The self-test file (`scripts/test_required_test_suite.py`) passed five consecutive runs through the project task runner at grace 2 (helper default; the global-deadline test keeps an explicit 0.1). Host load before each run: 32.3, 21.7, 15.4, 12.3, 8.6; 76 of 76 passed in each run. This meets the operator's acceptance bar. The saturated replay (14 busy loops, load above 40) is still red at grace 2 (13 to 18 failures per run); that load is outside the bar. The runner logic is unchanged. Open: the runner drops the worker's `cleanup_error` field when it reports `collection_error`, so the empty `collection_error` cause is not yet classified.
