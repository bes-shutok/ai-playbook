# Plan: Give the runner self-tests a cleanup grace that survives a busy host

Backlog origin: docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md
Design input: docs/history/prompts/plan/2026-12-15-self-test-inner-runner-cleanup-grace-under-load.md
Driving force: reliability
Surface: scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md scripts/test_required_test_suite.py:47 scripts/run_required_test_suite.py:1056-1062 scripts/run_required_test_suite.py:68 b5f409892
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-15-plan-review-self-test-inner-runner-cleanup-grace-under-load-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.5h total, largest task 0.5h
Executed: yes
Re-scoped: 2026-12-16 after the saturated replay stayed red (see Re-scope record); completed under the operator acceptance bar (answer 1)

## Terms

- Inner runner: the real required-suite runner (`scripts/run_required_test_suite.py`) that a self-test starts as a child process through the `run_runner` helper.
- Cleanup grace: the time (`--cleanup-grace`) the runner gives a finished worker to leave no child processes. The runner sets the timeout of its process-tree snapshot (a process-listing call) from it: a quarter of the grace, at least 0.1 and at most 0.5 seconds, and never more than the time left in the grace (`scripts/run_required_test_suite.py:1056-1062`). That is about 0.075 seconds at grace 0.1, 0.25 at grace 1, and 0.5 at grace 2 or more. The runner also takes the grace out of the suite-timeout window, and it refuses a grace that is not less than the per-script timeout.
- Saturation: more busy processes than CPU cores. This host has 12 cores.
- Replay: a small script that builds a two-suite fixture and starts the inner runner with the same arguments as the first failing self-test, then prints the exit code and the shard outcomes.
- Net growth: non-test lines added to harness surfaces (paths under `agents/` or `scripts/`, and `AGENTS.md`) minus lines removed. A self-test file is not a harness surface.

## Why

The landing gate runs the runner's own self-tests inside the full required suite. Under a busy host, three of four full landing runs on 2026-12-15 failed in that file, and each earlier episode rotated through different tests. The tests pass alone. The cause was measured on 2026-12-15. The `run_runner` helper gives the inner runner `--cleanup-grace 0.1`. The runner's process-tree snapshot gets a quarter of that grace, so it has about 0.075 seconds. A busy host takes longer than 0.1 seconds, the snapshot times out, the shard reads `accounting_error` or `collection_error`, and the inner runner exits 1 while the test expects 0. Earlier fixes raised the helper's other budgets and left the grace at 0.1. The runner is not at fault: its own default grace is 2.0 seconds.

## Gist & Examples

TLDR: raise the cleanup grace that the self-tests give the inner runner, from 0.1 to 1 second where the test does not depend on a short grace, so the landing gate stops failing on a busy host. Driving force: reliability.

**Before:** the helper default is `--cleanup-grace 0.1`. Replay of the first failing test under 14 busy loops: grace 0.1 failed 2 of 2 runs, grace 0.3 failed 3 of 3.

**After:** the helper default is `--cleanup-grace 1` for every caller whose own timeouts allow it, the value that five sibling sites in the same file already use. A caller bounded by a short timeout keeps an explicit short grace. The same replay passed 5 of 5 runs at grace 1 (host load 177 to 199), and 2 of 2 at grace 5.

Examples:

- `test_proven_safe_suite_runs_before_queued_unknown_serial_suite` uses the helper default. After the change it passes under saturation, and its ordering assertions still compare the real start and end times.
- `test_global_deadline_and_signal_cancellation_write_complete_partial_reports` runs the helper default with `--suite-timeout 1`. The runner takes the grace out of that window, so grace 1 leaves no time to start the child (reproduced in plan review round 1: the pid file is never written). It gets an explicit `--cleanup-grace 0.1` and stays a known limit of its own design, noted on the origin row. The same holds for any other caller bounded by a short suite or per-script timeout.
- A test that pins cleanup behavior with its own explicit short grace (for example one that checks a term-ignoring child is killed) keeps its value. Task 1 sorts every explicit site into "pins grace behavior" or "needs only a short grace".
- A test named in the origin row's earlier witnesses that does not use a 0.1 grace is a different cause. The plan records it on the origin row and does not fix it.
- On a quiet host the suite behaves as before. The only cost is a longer worst case when a cleanup really hangs.

Rejected shapes, each with its evidence:

- Raise the helper's other budgets again (30s, 10s, 45s). The measured failure is the snapshot timeout under the grace, and the replay finished in about 3 seconds at grace 1 (commit `d4b48493e` added the load-margin comment).
- Make the runner's snapshot timeout independent of the grace. It changes a fail-closed cleanup check, and the product default of 2.0 already clears the snapshot (`scripts/run_required_test_suite.py:68`).
- Retry the inner run in the helper on `accounting_error`. It adds a retry loop to a test file and hides the 0.1 defect.
- Run the self-test file serially in the outer run. It changes the scheduler for a cost the measurement does not show.
- Delete the self-tests that use a short grace. They pin cleanup protections with witnessed incidents (`docs/history/plans/completed/2026-11-23-required-suite-self-test-red-on-main.md`).

## Outcome

Aim: the runner's self-tests no longer fail the landing gate because a busy host slows the cleanup snapshot.

- The helper default grace is 1 second.
- Every explicit short grace that a saturated replay fails, that does not pin grace behavior, and that its own timeouts allow, is raised.
- Every helper-default caller that grace 1 would break keeps an explicit short grace, so no test turns red from the helper change.
- The self-test file passes quiet, and the replay passes under saturation for every changed site.
- `scripts/run_required_test_suite.py` is not edited.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and removes none. It edits constants in a self-test file, so the net harness line delta is zero. Task 3 re-measures it with the numstat command.

## Re-scope record (2026-12-16)

Operator choice: re-scope with a cause pass (not land a partial fix, not drop the claim). Wip checkpoint `5fb055f13` holds the grace-2 change and is not landed.

Measured on this host:

- Quiet host (load about 9 to 133): 76 of 76 pass at grace 0.1 (baseline), 1 (with the deadline test at 0.1), and 2.
- Saturated (14 busy loops, host load 75 to 183): baseline grace 0.1 gives 27 failures; grace 1 gives 19, 18, and 10 in 3 runs (all red); grace 2 gives 13 to 18 in 5 of 5 runs (all red).

Cause pass, one saturated pass at grace 2 (load peak 183), classified by exception:

- Harness timeouts: 4 `subprocess.TimeoutExpired` from the test's own `timeout=` calls (the calls near lines 156, 1084, 1442, 1526, 2829). These are wall-clock limits of the test, not the runner grace.
- Runner outcome mismatches: 9 assertions where the inner runner reported `collection_error` where the test expects `passed`, `timeout`, or `cancelled`. The message behind each `collection_error` was not captured. The cause is not yet proven (candidates: the 10-second per-script budget during Python startup and discovery, or the 5 to 30 second suite budgets).
- Cleanup and process-group checks: 2 assertions (a process group that did not disappear, a snapshot expected to fail) and one missing `signal-descendant.pid` file.

Conclusion: the cleanup grace is one of several wall-clock budgets. The grace change lowers the failure count but does not clear it, so the grace-only premise of the Why section is incomplete.

Open items (not decided here):

- Acceptance bar (operator answer 1, 2026-12-16): five consecutive runs green at host load below 40, host load recorded per run. The threshold 40 was proposed by the agent and is not derived from the landing gate's load, which the plan does not record; check it against real landing loads before execution.
- Next measurement: capture each inner-runner message for every failing test under load, then classify each failure as harness budget, runner budget, or grace before any new constant changes.

Tasks 1 to 3 below are superseded by this record until plan review rewrites them.

## Acceptance result (2026-12-16)

Operator answer 1 sets the acceptance bar: five consecutive green runs at host load below 40, host load recorded per run. The helper default is grace 2 and the global-deadline test keeps an explicit 0.1.

| Run | Host load (1 min) before run | Result |
|---|---|---|
| 1 | 32.3 | 76 of 76 passed |
| 2 | 21.7 | 76 of 76 passed |
| 3 | 15.4 | 76 of 76 passed |
| 4 | 12.3 | 76 of 76 passed |
| 5 | 8.6 | 76 of 76 passed |

Scope limit: the saturated replay (14 busy loops, load above 40) is still red at grace 2 (13 to 18 failures per run). That load is outside the accepted bar. The cause pass in the re-scope record is incomplete: the empty `collection_error` path is not reproduced in isolation, and the runner drops the worker's `cleanup_error` field when it reports `collection_error`. A runner change for that is outside this plan's scope.

## Assumptions

- assume the grace is the failing input; basis: on 2026-12-15 the replay of the first failing test under 14 busy loops failed at grace 0.1 (2 of 2, one `accounting_error` with `worker process-tree snapshot failed: TimeoutExpired`, one `collection_error`) and at 0.3 (3 of 3), and passed at 1 (5 of 5) and 5 (2 of 2). The sample is small, so Task 3 repeats it per changed site.
- assume the three tests that failed the landing on 2026-12-15 all use the helper default; basis: their failing assertion is the exit-code check inside `run_runner` callers, at lines 566, 1419, and 1481 of `scripts/test_required_test_suite.py`.
- assume the explicit and default sites with grace 0.1 are near lines 47 (helper), 1084, 1134, 1442, 2634 (the helper default of a second test class), and 2828; basis: a search of the file on 2026-12-15 and plan review round 1. The sites at 1084 and 1442 use `--per-script-timeout 1`, and the runner refuses a grace that is not less than it (`scripts/run_required_test_suite.py:2835`), so they cannot take grace 1. Task 1 re-derives the list.
- assume grace 1 may leave a thin margin (a snapshot budget of 0.25 seconds); basis: 5 of 5 replay passes at load 177 to 199. If Task 3's window fails at 1, the helper default moves to 2 (budget 0.5 seconds, the product default), and the window restarts.
- assume every test named in the origin row's witnesses are not all covered; basis: they were not checked against the grace. Task 1 checks them and the result is recorded, not assumed.
- assume the runner's default grace of 2.0 is what production landing runs use; basis: `mise.toml` passes no `--cleanup-grace` and the default is set at `scripts/run_required_test_suite.py:68`.
- assume the host stays shared; basis: during measurement the load average was 80 to 200 with only 6 to 14 of those busy loops started by this session, so replay runs record the load beside each result and never assume a number.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the helper default is 1, and every changed explicit site is one whose test does not pin grace behavior.
- reliability: under saturation the replay passes at least five runs in a row per changed site, with no red in the window.
- simplicity: no retry loop, load gate, scheduling class, or new helper is added, and the runner file is unchanged.

**Done when:**
- The self-test file passes through the task runner on the current host.
- The saturated replay passes the prescribed window for every changed site.
- The origin row names the result and any test that has a separate cause.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- none: the change touches no production code.

**Tests:**
- `scripts/test_required_test_suite.py` (Tasks 1 and 2)

**Docs:**
- `docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md` (Task 3, one witness paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/run_required_test_suite.py`, `mise.toml`, and `scripts/land_squash.sh`; a snapshot timeout change, a retry loop, and a scheduling change are rejected alternatives.
- Tests with a separate cause; they go to the origin row.

## Validation Commands

```bash
mise run test:required -- --suite scripts/test_required_test_suite.py --workers 4
git diff --numstat "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py
git diff --numstat "$(git merge-base HEAD main)" -- scripts/test_required_test_suite.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/test_required_test_suite.py
```

Expected: the first command passes; the second prints nothing; the third shows only the changed constants; the fourth exits 0.

### Task 1: Sort every grace site and check the earlier-named tests

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py`

- [ ] List every call that reaches a real inner runner with a grace of 0.1: each caller of each helper default (the helper at line 47 and the one near line 2634) and each explicit site; the in-process runner calls that pass `cleanup_grace=0.1` (near lines 1053, 1153, 1189, 1236, 1285, 1296, 1330) are recorded as "coordinator snapshot, not grace-governed" and left alone; given the list, expects each marked "pins grace behavior", "bounded by its own timeouts" (a suite timeout or per-script timeout too short to take grace 1, or a grace that would not be less than the per-script timeout), or "free to raise", with a one-line reason from the test body. [class: IMPLEMENTATION_REQUIRED]
- [ ] For each of every test named in the origin row's witnesses, read which grace it uses; given the result, expects a recorded line per test: "uses 0.1" or "other cause". A test with another cause is added to the origin row as a new witness line and is not fixed. [class: IMPLEMENTATION_REQUIRED]
- [ ] Build the replay and run it at grace 0.1 under saturation (about 14 CPU-bound processes that stop themselves, host load recorded) for each site marked "free to raise"; given the runs, expects the sites that fail at 0.1 are named. A site that passes at 0.1 under saturation stays as it is. [class: IMPLEMENTATION_REQUIRED]
- [ ] Write the sorted list, the per-test lines, and the replay results into the execution record; Task 1 changes no file, so it makes no commit. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Raise the grace at the helper and at each failing site

Context surface: the plan's Terms, this task, and the Task 1 record; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py`

- [ ] Change the default `--cleanup-grace` from 0.1 to 1 in both helpers (`run_runner` near line 47 and the second helper near line 2634), and add an explicit `--cleanup-grace 0.1` to each helper-default caller that Task 1 marked "pins grace behavior" or "bounded by its own timeouts"; given a quiet run of the self-test file, expects it passes with no test turned red by the change. [class: IMPLEMENTATION_REQUIRED]
- [ ] Raise each explicit 0.1 site that Task 1 named as free to raise and as failing under saturation; given each, expects the test body unchanged apart from the constant. [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `test: raise the runner self-test cleanup grace above the snapshot timeout under load` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Prove the result under saturation

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py`
- `docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md`

- [ ] Run the replay at the new grace under saturation, at least five runs per changed site, with the host load recorded for each run; given the runs, expects all pass. A red run restarts the count, and the task stops without a further change if five clean runs cannot be reached. [class: REPOSITORY_TEST]
- [ ] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [ ] Append the measured result and any separate-cause test to the origin row (`docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md`); given the row, expects one new witness paragraph with the run counts. Also correct the row's cause paragraph: it cites `scripts/run_required_test_suite.py:1083` for the snapshot timeout, and the worker snapshot budget is at lines 1056-1062. [class: IMPLEMENTATION_REQUIRED]
