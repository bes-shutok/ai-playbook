# Plan: Make the zero-failure-flap self-test independent of host load

Backlog origin: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
Cluster: docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md
Design input: docs/history/prompts/plan/2026-12-16-required-suite-zero-failure-flap-live-attempt.md
Driving force: reliability
Surface: scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md scripts/test_required_test_suite.py:1184 scripts/test_required_test_suite.py:1210 scripts/run_required_test_suite.py:1901-1936
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-16-plan-review-required-suite-zero-failure-flap-live-attempt-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2h total, largest task 1h
Executed: yes (5921e6364f7afbb44738019ea199df213433bb7f)

## Terms

- Zero-failure-flap test: `test_zero_failure_flap_recovers_with_recorded_attempts_and_exact_accounting` in `scripts/test_required_test_suite.py` (line 1184). It makes the first attempt of a one-test shard return a fake `accounting_error`, and expects the runner to retry once and pass.
- Live attempt: the second attempt of that shard today. It runs a real child pytest on a one-test file, through the original `_run_shard_once` (bound at `scripts/test_required_test_suite.py:1192`, called at `:1210`).
- Retry loop: `_run_shard` in `scripts/run_required_test_suite.py` (lines 1901-1936). It retries while the last record is a zero-failure flap, with delay `retry_base_delay * 2^(attempt-1)`, until the retry budget ends.
- Fabricated collection: the collection worker result the sibling test `test_unrecovered_load_flap_keeps_suite_red` builds by patching `_worker` (`scripts/test_required_test_suite.py:1238-1256`), so no collection child runs.
- Fabricated attempt: a shard record the test builds itself, in the shape the first fake attempt already uses, with outcome `passed`. No child process runs for it.
- Saturated: host load above 60 on this 12-core host, made by bounded busy processes that stop themselves.
- Run record: the saved per-test output of one run plus the host load read just before it.

## Why

The test needs the second attempt to pass, so it runs a real child, and it also runs a real collection child before any attempt. Under load the real child itself ends in `accounting_error`. The retry loop then retries again, as it must, and records more than two attempts. Probe on 2026-12-16 with 24 busy loops (load 28 to 175), three runs of this test alone: run 1 recorded five attempts, all `accounting_error`, with the delays 0.05, 0.1, 0.2 and 0.4 (the budget ended the loop) and status `failed`; run 3 failed with status `failed`; run 2 recorded three attempts where the test expects two. The origin row also records an empty `collection_error` from the runner under saturation (its scope-extension paragraph), the same failure mode in the collection child. On a quiet host the test passed in two of two runs (about 0.6 seconds each). The test is right that the runner retries on a flap. It is wrong to make the pass condition depend on how a real child behaves at the moment of the retry. The assertions on attempt count and on final status count wall-clock behavior, not the retry logic.

## Gist & Examples

TLDR: replace the real collection child and the real second attempt of the zero-failure-flap test with fabricated results, so the test checks the retry loop and the accounting and no longer depends on host load; driving force: reliability.

**Before:** attempt 1 is a fake `accounting_error`; attempt 2 runs a real child pytest. Under load attempt 2 can also flap, so the loop records three to five attempts and the final status can be `failed`. The test fails in every saturated run of the origin row.

**After:** the collection worker result is fabricated (the sibling test's pattern), attempt 1 is fabricated as today, and attempt 2 is a fabricated `passed` record of the same shape. No child runs at all. The existing assertions stay exact: final status `passed`, one final shard record, `accounting_exact`, exactly two attempts, attempt 1 `{attempt 1, delay 0.0, accounting_error}`, attempt 2 delay `0.05` and outcome `passed`. They are now deterministic, because only the retry loop runs.

Examples:

- Quiet host: the test passes as before, faster (no child runs).
- Saturated host: the test passes, because nothing in it depends on a real child.
- Retry logic removed (the loop never retries): the first fake `accounting_error` is the only attempt, the status is not `passed`, and the test fails. Task 1 proves this against a copy of the runner with the retry condition disabled.
- Backoff changed (delay no longer `retry_base_delay * 2^(attempt-1)`): the `0.05` assertion fails.
- A real passing child's accounting is not asserted by this test any more; the runner computes `accounting_exact` from the shard flags and a passing status requires it (see Assumptions).

Rejected shapes, each with its evidence:

- Keep the live attempt and assert the invariant instead of a fixed count (candidate (b) of the design input). A real child that flaps under load can leave the final status `failed` (probe run 1: five attempts, all `accounting_error`, status `failed`), so no assertion on the final outcome can be safe while the attempt is live.
- Raise `per_script_timeout` or `retry_budget`. The failing attempts end in `accounting_error`, not in a timeout, and a larger budget only records more attempts (probe run 1).
- Skip the test or mark it load-sensitive. It removes the only check of the retry accounting (`scripts/test_required_test_suite.py:1217`).
- Change the runner's retry logic. The runner is correct: it retried because the record was a flap. It is out of scope.
- Keep the collection worker real. The origin row records an empty `collection_error` under saturation for this self-test file, and a collection flake would still fail the edited test, so five saturated passes could not be reached. The sibling test already fakes the worker for the same reason (`scripts/test_required_test_suite.py:1238-1256`). The probe's three runs all got past collection, so the real attempt flap is the larger cause, and both are removed together.

## Outcome

Aim: the zero-failure-flap test no longer fails because a real child flaps under load.

- The test runs no child process (collection or attempt), and its assertions on attempts, delay, status, and accounting are unchanged.
- The test still goes red when the runner's retry is disabled.
- Five consecutive saturated runs of the test pass, with the host load recorded for each.
- `scripts/run_required_test_suite.py` is not edited.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and removes none. It replaces one real call with one fabricated record in a self-test, so the net harness line delta is zero or negative.

## Assumptions

- assume the load failures have two real-child causes, the attempt flap and the collection flap; basis: the probe on 2026-12-16 (24 busy loops, load 28 to 175, three runs) shows the attempt flap in every red run, and the origin row records the empty `collection_error`. Fabricating both removes both; Task 1 records, from one saturated run before the edit, which of the two appeared.
- assume the runner computes `accounting_exact` from the shard record flags only, so a fabricated passing record with true flags and matching ids yields `accounting_exact`, and a passing run status requires `accounting_exact` (`scripts/run_required_test_suite.py:2723-2726`). No other test asserts `accounting_exact` on a live passing child (checked on 2026-12-16 by the plan review: `:2483` is a fabricated report helper). This plan does not add one; it records the gap in the origin row.
- assume the retry loop condition is `timeout_context == "routine"` plus the zero-failure-flap predicate, and the fabricated first record already satisfies it; basis: the unchanged first attempt passes today on a quiet host (probe, two of two).
- assume the measured runs must happen outside the Claude Code sandbox; basis: inside it the inner runner reports an empty `collection_error` (`docs/history/backlog/2026-12-13-py-guard-refuses-fresh-process-group-under-sandbox.md`).
- assume the global-deadline test is a separate cause with its own plan; basis: `docs/history/prompts/plan/2026-12-16-required-suite-global-deadline-pid-race.md` (landed as `docs/history/plans/2026-12-16-required-suite-global-deadline-pid-race.md`).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the edited test still fails when the retry logic is disabled, and its assertions on attempts, delay, status, and accounting are unchanged.
- reliability: five saturated runs in a row pass, with no red in the window.
- simplicity: the diff replaces one call by a fabricated record built like the first; no retry loop, poll, skip, or helper is added, and the runner file is unchanged.

**Done when:**
- This test passes through the task runner on the current host, and the file run shows no new red caused by this edit.
- The saturated window passes five runs in a row.
- The red-proof against the retry-disabled copy fails as expected.
- The origin row records the measured result.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- none: the change touches no production code.

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1)

**Docs:**
- `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md` (Task 2, one witness paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/run_required_test_suite.py`, `mise.toml`, and `scripts/land_squash.sh`; a retry-logic change and a budget change are rejected alternatives.
- The global-deadline test, the collection step, and every other self-test; they have separate causes and go to the origin row.

## Validation Commands

```bash
mise run test:required -- --suite scripts/test_required_test_suite.py --workers 4
git diff --numstat "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py
git diff --numstat "$(git merge-base HEAD main)" -- scripts/test_required_test_suite.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/test_required_test_suite.py
```

Expected: the first command passes (a red in another test of the file is recorded in the origin row as a separate cause and does not fail this plan's Done-when, which names this test); the second prints nothing; the third shows only the replaced call and any removed lines; the fourth exits 0.

### Task 1: Fabricate the second attempt and pin the retry logic

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py`

- [ ] Probe the premise: run the test once alone on a saturated host (bounded busy loops) outside the sandbox before the edit; given the run, expects a red (more than two attempts, status `failed`, or `collection_error`), saved to disk with its kind named. A pass is recorded and does not stop the task; the edit stands on the origin row's witnesses. [class: REPOSITORY_TEST]
- [ ] In the test, patch `_worker` with a fabricated collection result as the sibling test does (a collection marker for `test_flap.py` with one test id; the flap file is pytest-policy, so the group's `shard_id` and test id are the node id `scripts/test_flap.py::test_flappy` as `_source_shards` expects at `scripts/run_required_test_suite.py:1297-1315`, not the unittest-shaped ids of the sibling), make `flaky_once` return a fabricated record with outcome `passed` on its second call, in the shape of the first fake record (`failures 0`, `errors 0`, `executed 1`, exact flags true, `executed_ids` equal to the shard's test ids) instead of calling `original_run_once`, and remove the `original_run_once` binding if it is then unused; given a quiet run, expects the test passes with every assertion unchanged. [class: IMPLEMENTATION_REQUIRED]
- [ ] Prove the test still detects missing retry: make a copy of the runner whose retry condition never holds (the `while` in `_run_shard` does not enter), run the edited test against that copy by running `python3 -m unittest` with a copied `scripts/` directory (holding the disabled-retry runner and the edited test) as the working directory, and save `runner_module.__file__` in the run record (the test imports `run_required_test_suite` inside its body; `PYTHONPATH` does not work, since the working directory comes first and the task runner overwrites it). A proof run whose recorded path is not the copy is void. Expect it to fail on the status or attempt assertion; given the original runner, expects it passes. The copy lives under the run's tmp directory and is not committed. [class: REPOSITORY_TEST]
- [ ] Commit: `test: make the zero-failure-flap self-test independent of a live child` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prove the result under saturation and record it

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md`

- [ ] Run the zero-failure-flap test five times in a row while host load is above 60, made by about 24 busy loops that each end by a 120 second timeout set at start; save each run's per-test output to disk before recording any result, and record the host load read just before each run; given the runs, expects five passes. A red caused by this test restarts the count once and stops the task with the finding recorded on a second red. [class: REPOSITORY_TEST]
- [ ] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [ ] Append the measured result to the origin row: one witness paragraph with the run records (load and result per run), and name any other test that failed in the window as a separate cause without fixing it; given the row, expects one new witness paragraph. [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `backlog: record the zero-failure-flap self-test saturated window` [class: IMPLEMENTATION_REQUIRED]
