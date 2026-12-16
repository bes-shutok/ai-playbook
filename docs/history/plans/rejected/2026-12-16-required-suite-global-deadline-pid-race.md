# Plan: Give the global-deadline self-test time to start its child on a busy host

Backlog origin: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
Design input: docs/history/prompts/plan/2026-12-16-required-suite-global-deadline-pid-race.md
Driving force: reliability
Surface: scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md scripts/test_required_test_suite.py:1519 scripts/test_required_test_suite.py:1532 scripts/run_required_test_suite.py:2349-2355
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-16-plan-review-required-suite-global-deadline-pid-race-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2h total, largest task 1h

## Terms

- Global-deadline test: `test_global_deadline_and_signal_cancellation_write_complete_partial_reports` in `scripts/test_required_test_suite.py`. Its first half runs the runner with a short suite timeout and expects the slow child test to be cancelled. Its second half sends SIGTERM and SIGINT to a running runner.
- Suite timeout (`--suite-timeout`): the runner's whole-run deadline. The runner starts its clock when `run_async` begins, cancels the suite at that deadline minus a report reserve, and reports status `timeout` (`scripts/run_required_test_suite.py:2349-2355`, `:2361`, `:2429-2430`). The report reserve is a twentieth of the suite timeout, at least 0.1 and at most 2 seconds (`:1412`).
- Startup window: the time between runner start and the cancel instant. The child test must start, spawn its descendant, and write `signal-descendant.pid` inside it. At suite timeout 1 and a reserve of 0.1, the window is about 0.9 seconds.
- Pid file: `signal-descendant.pid`, written by the child test body after it spawns a term-ignoring descendant. The test reads it to prove the process group was reaped.
- Saturated: host load above 60 on this 12-core host, made by bounded busy processes that stop themselves.
- Run record: the saved per-test output of one run plus the host load read just before it.

## Why

The first half of the global-deadline test gives the runner a one-second deadline and expects the child test to write its pid file before the runner cancels it. Pytest start-up inside the child is estimated at about 0.3 seconds on a quiet host (probe on 2026-12-16: the pid file existed in 4 of 4 quiet runs at suite timeout 1, so start-up is below the 0.9 second window; the 0.3 figure is an inference from a probe at suite timeout 6, not a direct measure). On a busy host the start-up can pass 0.9 seconds. The runner then cancels first, the child writes no pid file, and the test fails with `FileNotFoundError` at the pid-file read. The test failed this way in a quiet full-file run on 2026-12-16, and in all five saturated runs at grace 1. After the cancel, the runner reaps the descendant group inside the pinned 0.1 second grace; this plan does not change that leg, and a slow reap would show in Task 2 as a red with a different error. The cleanup grace is not the input: the test pins its own `--cleanup-grace 0.1` and no grace value changes the window.

## Gist & Examples

TLDR: lengthen the global-deadline test's suite timeout so its child can always start before the deadline, and prove the deadline still cancels the child, so the landing gate stops failing on a busy host; driving force: reliability.

**Before:** the first half runs `--suite-timeout 1 --per-script-timeout 5` with an outer `timeout=5`. The startup window is about 0.9 seconds. Under saturation the pid file is missing in most runs (5 of 5 at grace 1 in the origin row's saved logs).

**After:** the first half runs a longer suite timeout (start at 4 seconds; the plan raises it to 6 only if the saturated window fails) with `--per-script-timeout 30`, so the child's own 20-second sleep can only end through the global deadline. The outer harness timeout moves to the helper default of 45 seconds, because the runner now needs the longer deadline plus cleanup. The test also asserts the report status is `timeout`, which only the global deadline sets. The startup window grows from about 0.9 seconds to about 3.8 seconds, about ten times the quiet start-up.

Examples:

- Quiet host: the first half now takes about 4 seconds instead of 1 second (probe: suite timeout 6 took 5.8 seconds). The cost is about 3 seconds per run of the file.
- Saturated host: the child starts inside the longer window, writes the pid file, is cancelled at the deadline, and its process group is reaped. The test passes.
- Deadline code removed from the runner: the child's 20-second sleep ends first with a passing suite, the return code is 0, and the test fails. Task 1 proves this against a copy of the runner with the deadline watcher disabled.
- The second half (SIGTERM and SIGINT) is not changed. It already polls for the start marker for up to 5 seconds before it sends the signal. If it fails under saturation, that is a separate cause and goes to the origin row.

Rejected shapes, each with its evidence:

- Skip the pid check when the file is missing. It hides the reaped-process-group proof the test exists to pin (`scripts/test_required_test_suite.py:1531-1532`).
- Wait for the start marker with a bounded poll before cancelling (candidate (b) of the design input). The deadline is the runner's own clock and starts at runner start, so the test cannot hold it back. The second half can poll because a signal is sent by the test; a deadline is not.
- Change the runner's deadline handling. The runner is out of scope here, and the runner is correct: it cancels at the deadline it was given.
- Raise the cleanup grace. The test already pins grace 0.1 and the window is set by the suite timeout, not the grace (`docs/history/plans/completed/2026-12-15-self-test-inner-runner-cleanup-grace-under-load.md`, its record of the grace 1 failure).

## Outcome

Aim: the first half of the global-deadline test no longer fails because a busy host starts its child late.

- The first half uses a suite timeout long enough that the startup window is about ten times the quiet start-up.
- The test still goes red when the runner's deadline is disabled.
- Five consecutive saturated runs of the test pass, with the host load recorded for each.
- `scripts/run_required_test_suite.py` is not edited.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and removes none. It edits constants and one assertion in a self-test file, so the net harness line delta is zero.

## Assumptions

- assume the child needs about 0.3 seconds to start on a quiet host; basis: probe on 2026-12-16 with the test's own fixture and runner arguments: pid file and marker present, run time 1.0 seconds at suite timeout 1 (two runs). Task 2 records the load beside every run, so the margin is measured and not assumed.
- assume status `timeout` is set only by the global deadline; basis: `scripts/run_required_test_suite.py:2349-2355` sets `cancel_reason = "timeout"` in the deadline watcher and `:2429-2430` maps it to status `timeout`. A per-script timeout is a shard outcome and does not set the run status. Task 1 checks this with a probe at per-script timeout 30 before relying on it.
- assume the measured runs must happen outside the Claude Code sandbox; basis: inside it the inner runner reported an empty `collection_error` for a fixture that passes outside it (probe on 2026-12-16), the known sandbox process-group limit (`docs/history/backlog/2026-12-13-py-guard-refuses-fresh-process-group-under-sandbox.md`).
- assume 4 seconds is enough; basis: about ten times the estimated quiet start-up. If the saturated window fails at 4, the value moves to 6 (the probe ran at 6) and the window restarts. A red run at 6 stops the task and records the finding without a further change. A red from a slow reap after the cancel (a different error from the missing pid file) is recorded as a separate cause and is not fixed here.
- assume the origin row's other failing test (the zero-failure-flap test) is a separate cause with its own entry; basis: `docs/history/prompts/plan/2026-12-16-required-suite-zero-failure-flap-live-attempt.md`. This plan does not touch it.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the edited test still fails when the runner's deadline is disabled, and its pid-file and reaped-group assertions are unchanged.
- reliability: five saturated runs in a row pass, with no red in the window.
- simplicity: the diff changes constants and adds one status assertion; no retry loop, poll, skip, or helper is added, and the runner file is unchanged.

**Done when:**
- The self-test file passes through the task runner on the current host.
- The saturated window passes at the chosen suite timeout.
- The red-proof against the disabled-deadline copy fails as expected.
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
- `scripts/run_required_test_suite.py`, `mise.toml`, and `scripts/land_squash.sh`; a deadline change, a retry loop, and a scheduling change are rejected alternatives.
- The zero-failure-flap test and the second half (signal) of the global-deadline test; they have separate causes and go to the origin row.

## Validation Commands

```bash
mise run test:required -- --suite scripts/test_required_test_suite.py --workers 4
git diff --numstat "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py
git diff --numstat "$(git merge-base HEAD main)" -- scripts/test_required_test_suite.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/test_required_test_suite.py
```

Expected: the first command passes; the second prints nothing; the third shows only the changed constants and the one added assertion; the fourth exits 0.

### Task 1: Lengthen the first half's deadline and pin it to the global deadline

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py`

- [ ] Probe the premise: run the test's fixture at per-script timeout 30 and suite timeout 4 outside the sandbox; given the run, expects report status `timeout`, the pid file present, and run time below the child's 20-second sleep. Record the result in the execution record. [class: REPOSITORY_TEST]
- [ ] In the first half of the global-deadline test, change `--suite-timeout` from 1 to 4 and `--per-script-timeout` from 5 to 30, drop the outer `timeout=5` so the helper default (45 seconds) applies, and add `self.assertEqual(report["status"], "timeout")` after the existing `report_complete` assertion; given a quiet run of the test, expects it passes and the pid-file and reaped-group assertions are unchanged. [class: IMPLEMENTATION_REQUIRED]
- [ ] Prove the test still detects a missing deadline: make a copy of the runner whose deadline watcher (`_cancel_after_deadline`) does nothing, run the edited test against that copy, and expect it to fail on the return-code or status assertion; given the original runner, expects it passes. The copy lives under the run's tmp directory and is not committed. [class: REPOSITORY_TEST]
- [ ] Commit: `test: give the global-deadline self-test a startup window that survives a busy host` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prove the result under saturation and record it

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py` (edited only if the suite timeout moves to 6)
- `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md`

- [ ] Run the global-deadline test five times in a row while host load is above 60, made by bounded busy processes that each stop themselves (about 24 busy loops, each ended by a 120 second timeout set at start); save each run's per-test output to disk before recording any result, and record the host load read just before each run; given the runs, expects five passes. Only a red in the first half (a missing pid file or a status other than `timeout`) restarts the count; a red in the unchanged signal half is recorded as a separate cause and the run is repeated without counting it. If the first half fails at 4 seconds, change the suite timeout to 6 and restart the count once (the only restart that changes the constant); a red run at 6 stops the task with the finding recorded and no further change. [class: REPOSITORY_TEST]
- [ ] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [ ] Append the measured result to the origin row: one witness paragraph with the run records (load and result per run), and name any other test that failed in the window as a separate cause without fixing it; given the row, expects one new witness paragraph. [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `backlog: record the global-deadline self-test saturated window` [class: IMPLEMENTATION_REQUIRED]
