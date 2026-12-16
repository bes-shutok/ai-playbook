# Plan: Give the worker's process-listing calls a time floor that does not depend on the cleanup grace

Backlog origin: docs/history/backlog/2026-12-17-required-suite-collect-snapshot-timeout.md
Cluster: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
Design input: docs/history/prompts/plan/2026-12-17-required-suite-collect-snapshot-budget.md
Driving force: reliability
Surface: scripts/run_required_test_suite.py, scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/run_required_test_suite.py:1053-1065 scripts/run_required_test_suite.py:1083-1102 d3c0aff04
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-required-suite-collect-snapshot-budget-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2.5h total, largest task 1h
Executed: yes (2e188eebc)

## Terms

- Worker: the child process the runner starts to collect or run tests (`--_worker collect` or `--_worker run`). When its work ends, on every exit path, it calls `_cleanup_worker_descendants` (`scripts/run_required_test_suite.py:1181`).
- Process listing: one `ps -axo` call made by the worker's cleanup. There are two kinds. The snapshot (`_worker_process_groups`, columns pid, ppid, pgid) finds detached groups that descend from the worker. The verification (`_live_process_groups`, columns pgid, state) checks whether those groups are still alive. Verification is called three times (lines 1083, 1089, 1102).
- Detached group: a process group that a test started in a new session, so killing the worker's own group would miss it.
- Grace (`--cleanup-grace`): the cleanup time the runner gives a worker. The default is 2.0 seconds. The self-tests pin 0.1 seconds in about a dozen places.
- Cleanup deadline: the instant `started + max(0.05, grace)` that bounds the signal and verification phase of the worker's cleanup.
- Effective timeout: the time a process listing may take. Today it is the smaller of the call's budget and the time left before the cleanup deadline minus a reserve. At grace 0.1 the snapshot's effective timeout is 0.075 seconds, not the 0.1 of its budget expression.
- Floor: a new constant, the least time any worker process listing may take before the worker counts it as failed. It starts at 1.0 second.
- Cleanup error: the `cleanup_error` text in the worker's result marker. It sets `ok` to false, so the shard fails. The parent runner drops it from the collection report, which leaves an empty `collection_error`.
- Saturated: host load above 60 on this 12-core host, made by bounded busy processes that stop themselves.
- Run record: the saved per-test output of one run plus the host load read just before it.

## Why

At the pinned grace of 0.1 seconds, a worker's `ps` snapshot may take only 0.075 seconds. Under saturation `ps` takes longer, so the worker reports a cleanup error and its shard fails before any test result counts. The verification `ps` calls have the same grace-derived limit, so a worker that must kill a stubborn detached group can give up and leave it running.

## Gist & Examples

TLDR: give every worker process listing a time floor that grace cannot shrink, and start the grace clock after the snapshot, so a slow `ps` under load no longer fails a shard or stops the kill of a detached group; driving force: reliability.

**Before:** the snapshot's budget is `min(0.5, max(0.1, grace / 4))` and its call is also capped by the cleanup deadline minus a reserve. At grace 0.1 the effective timeout is 0.075 seconds; at the default grace 2 it is 0.5 seconds. The three verification calls are capped at 0.2 seconds, the reserve (0.025 seconds at grace 0.1), and the time left. The witness in `d3c0aff04` records the snapshot timing out after 0.075 seconds in 6 of 6 saturated runs.

**After:** one module constant (the floor, 1.0 second to start) is the least time a snapshot or verification call may take, whatever the grace. The snapshot and its one retry each get the floor. The cleanup deadline starts after the snapshot phase, so the floor never eats the grace. Each verification call gets `max(floor, today's value)`. When `ps` answers fast nothing changes: the snapshot is one call and the walk ends as before. Worst case the cleanup now runs about 2.0 seconds when the snapshot fails twice, and about 4 seconds plus grace when every call runs just under the floor. The coordinator reserves only the grace for a worker (`scripts/run_required_test_suite.py:1692`), so a worker still cleaning up at the edge of that window is stopped and its shard records `timeout`. That replaces today's `failed` from a cleanup error, and it needs a slow `ps` together with a worker that finishes inside the last grace of its shard. The plan accepts that bound and pins the snapshot-failure case with a test.

Examples (all from the 2026-12-17 probe on the real function, `ps` slowed to 0.3 seconds by patching `subprocess.run`):

- Grace 0.1, slow snapshot, today: the call times out at 0.075 seconds and the cleanup returns a snapshot error. With only the budget expression at line 1058 replaced by 1.0, the timeout is still 0.075 and the error is the same, because the cleanup deadline binds. With the floor and the later deadline: the snapshot passes (0.34 seconds in total).
- Grace 0.1, a term-ignoring detached child, slow verification: with a snapshot-only fix the cleanup returns a verification error after 0.11 seconds and the child is still alive. With the floor on the verification calls too, the cleanup returns no error after 1.06 seconds and the child is dead. A term-killable child ends cleanly in 0.35 seconds.
- Grace 0.1, fast `ps`, a term-ignoring child: with the floor the cleanup returns no error in 0.156 seconds. Today, in the last of three quiet-host runs, it returned a verification timeout of 0.01 seconds, so the same defect shows on a quiet host.
- No detached group and a fast `ps`: one snapshot call, no retry, about 0.02 seconds, as today.

Rejected shapes, each with its evidence:

- Change only the budget expression at `scripts/run_required_test_suite.py:1058`. The call's timeout is also capped by the cleanup deadline minus the reserve, so the effective timeout stays 0.075 seconds at grace 0.1 (probe above, same error). The design input's "at most 0.1" reading misses that cap.
- Remove the worker's process-tree snapshot and kill only the worker's own group. A test that starts a new session escapes that group, and the kill-set tests (`scripts/test_required_test_suite.py:2880`, `:2963`) pin the reach. The docstring near line 1510 states the escape risk for the coordinator's own snapshot, and the worker's snapshot guards the same leak one level down. The snapshot dates from `b5f409892`.
- Raise the pinned grace in the self-tests. It changes the tests, not the runner. At the default grace 2 the effective snapshot timeout is 0.5 seconds against a worst saturated snapshot of 0.42 seconds (origin row, 40 of 40 runs at grace 1 and 2), so production keeps a thin margin. The grace-2 scratch experiment in `d3c0aff04` went red in 3 of 3 runs, but its cause was not captured, so this plan does not claim it was the snapshot.
- Take the snapshot earlier, before the cancel clock. The design input says normal runs would pay an extra `ps`. They already pay one: the worker calls the cleanup after every run (`scripts/run_required_test_suite.py:1181`), and the "abnormal paths only" docstring belongs to the coordinator's `_descendant_groups`. An earlier snapshot is rejected for a different reason: it runs before the test starts its descendants, so it sees none.

## Outcome

Aim: a worker's cleanup no longer fails, or gives up on a detached group, only because `ps` is slow while the host is saturated.

- At grace 0.1 a slow snapshot (0.3 seconds) passes, where today it fails at 0.075 seconds.
- A term-ignoring detached group is still killed when the verification `ps` is slow, where today the cleanup returns an error and leaves it alive.
- The normal path (fast `ps`, no detached group) makes one snapshot call and costs about the same.
- The direct saturated measures (40 snapshot calls and 40 verification runs) record zero worker `ps` timeouts in the snapshot runs and in the corrected edited-child run; one earlier edited-child run recorded 3 of 40 verification timeouts at load near 315 (origin row), so the verification result is partial, and five saturated runs of the self-test file add supporting evidence with every red listed by test name.

Gate delta: none. The plan adds one module constant, which is a tuning value and not a refusal class, hard gate, fence, protocol layer, schema field, or pausing condition. It removes the grace-derived snapshot budget expression. The probe's simulated edit added 7 runner lines and removed 12.

Follow-up disposition: the lead "surface the worker's `cleanup_error` in the collection report" stays an Open item on the cluster row, which is a durable backlog origin, and Task 2 adds a pointer to it if the attribution step needed it. The leads "classify every other red self-test" and "harness `timeout=` budgets" stay on the cluster row too. This plan closes none of them.

## Assumptions

- assume the snapshot's effective timeout at grace 0.1 is 0.075 seconds; basis: the witness text in `d3c0aff04` ("timed out after 0.075 seconds", 6 of 6 runs) and the probe, which recorded the timeouts passed to the real `_worker_process_groups` (0.075 at grace 0.1, 0.125 at 0.5, 0.25 at 1.0, 0.5 at 2.0 by the formula).
- assume the verification calls share the defect shape; basis: the probe, where a 0.3-second verification `ps` at grace 0.1 returned `worker cleanup verification failed: TimeoutExpired` and left a term-ignoring child alive after the snapshot-only fix.
- assume the worker's cleanup runs on every worker exit, not only abnormal ones; basis: `scripts/run_required_test_suite.py:1181` follows the `finally` block of `_worker_main`.
- assume the coordinator's own snapshot (`_cleanup_process`, line 1581, budget 0.5 to 1.0 seconds) is not grace-limited the same way and is out of scope; basis: the formula `min(1.0, max(0.5, grace))`.
- assume a floor of 1.0 second is enough; basis: the worst saturated snapshot recorded is 0.42 seconds (origin row, 40 of 40 runs at grace 1 and 2). The execution may raise the floor if its saturated window needs more. The floor never goes below twice the worst recorded snapshot; the tests pin 0.85 seconds, which is twice 0.42 rounded up.
- assume the measured runs must happen outside the Claude Code sandbox; basis: inside it `ps` fails with `PermissionError: Operation not permitted` (probe, 2026-12-17), and the origin row `docs/history/backlog/2026-12-13-py-guard-refuses-fresh-process-group-under-sandbox.md` records the same limit for the inner runner.
- assume the hold on `exec/required-suite-global-deadline-pid-race-t1` stays until this plan lands; basis: its saturated first half goes red on this cause (witness above), so its five-pass bar cannot be met first. This plan edits nothing on that branch. Its executor releases the claim after this plan lands and its own saturated window passes.
- assume the longer worker cleanup is acceptable; basis: it is finite (about 2.0 seconds when the snapshot fails twice, about 4 seconds plus grace when the snapshot succeeds first time, and about 5 seconds plus grace when it retries (2 seconds of snapshot calls before the grace clock, then up to 1 second per verification call past the deadline), by the arithmetic of `scripts/run_required_test_suite.py:1053-1110`), nothing changes with a healthy `ps`, and the coordinator outcome it can reach (`timeout` for a worker cut at the edge of its window, `scripts/run_required_test_suite.py:1692`) replaces the `failed` that the cleanup error gives today.
- assume the existing cleanup tests stay valid unchanged; basis: they call the function at grace 1.0 with real children (`scripts/test_required_test_suite.py:1679`, `:2880`, `:2963`), and the floor only widens time limits.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: with `ps` slowed to 0.3 seconds, the cleanup at grace 0.1 passes the snapshot and kills a term-ignoring detached group.
- safety: the escaped-group cleanup stays intact: no run leaves a detached group alive that the unedited runner would have killed.
- bounded: with every `ps` call timing out, the cleanup returns its snapshot error within 4 seconds at grace 0.1.
- cost: the fast-`ps`, no-descendant path makes one snapshot call and keeps its time (about 0.02 seconds in the probe).
- simplicity: one constant, no new module, helper, retry loop, or setting; net non-test lines of the runner at or below zero.

**Done when:**
- The snapshot floor, retry floor, snapshot pass, and safety tests fail on the unedited runner and on a copy with only line 1058 changed. They and the two guard tests (bound, normal path) pass on the edited runner.
- The existing cleanup tests pass unchanged.
- The direct saturated measures record zero worker `ps` timeouts on the edited runner, with the unedited baseline recorded. Result: met for the snapshot and for the corrected edited-child run; partial for verification, because one earlier edited-child run recorded 3 of 40 verification timeouts at load near 315 (origin row). The five full-file runs are recorded with every red listed by test name and marked as a worker `ps` timeout (yes, no, or unattributable); a witnessed other cause stays recorded on the origin rows.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (Task 1)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1)

**Docs:**
- `docs/history/backlog/2026-12-17-required-suite-collect-snapshot-timeout.md` (Task 2, one witness paragraph)
- `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md` (Task 2, one witness paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The coordinator's `_cleanup_process` and `_descendant_groups`, `mise.toml`, and `scripts/land_squash.sh`.
- Surfacing `cleanup_error` in the collection report, and every other red self-test; they stay Open on the cluster row.
- The branch `exec/required-suite-global-deadline-pid-race-t1` and the global-deadline test; they belong to the plan that owns them.

## Validation Commands

```bash
$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_required_test_suite.py -q
git diff --numstat "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py scripts/test_required_test_suite.py
```

Expected: the first command passes on a quiet host, outside the sandbox (it avoids the outer runner's 60-second shard budget, which is close to the file's 56-second quiet run; a red caused by another test is recorded as a separate cause and does not fail this plan's Done-when); the second prints added and removed counts whose difference is zero or negative; the third exits 0.

### Task 1: Floor the worker process listings and pin the floor

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `scripts/run_required_test_suite.py`
- `scripts/test_required_test_suite.py`

Primary class anchors:
- `_cleanup_worker_descendants` in `scripts/run_required_test_suite.py`

- [x] Probe the premise before any edit, outside the sandbox (inside it `ps` raises `PermissionError`; a red that shows that error instead of a timeout is a wrong-cause red and does not count; this holds for every run in this task): on the unedited runner at grace 0.1, with `subprocess.run` patched so each `ps` takes 0.3 seconds, and with a term-ignoring detached child and a fast `ps`, three runs each; given the runs, expects the snapshot to time out at 0.075 seconds, the slow-verification case to return an error with the child alive, and every result printed (all three, not the last). Save the output to disk. [class: REPOSITORY_TEST]
- [x] Add tests in `scripts/test_required_test_suite.py` that patch `subprocess.run` to slow only the `ps` calls and use real detached children, in the style of the existing cleanup tests. The patch raises `subprocess.TimeoutExpired` when its delay exceeds the call's `timeout` argument and sleeps the delay otherwise (a patch that only sleeps lets the unedited runner pass). A term-ignoring child writes a readiness file after it installs its SIGTERM handler, and the test waits for that file before the cleanup starts. Tests: (a) Snapshot floor: given grace 0.1 and a recording wrapper on `_worker_process_groups`, expects the first call's timeout to be at least 0.85 seconds (a literal, never read from the runner's constant). (b) Retry floor: given a wrapper that fails the first call as `fail_once` does at `scripts/test_required_test_suite.py:1679`, expects the retry's timeout to be at least 0.85 seconds too. (c) Snapshot pass: given a 0.3-second `ps` at grace 0.1, expects no cleanup error. (d) Safety witness: given a ready term-ignoring detached child, a 0.3-second verification `ps`, and grace 0.1, expects no cleanup error and the child's group dead afterwards. (e) Bound guard: given every `ps` call times out, expects the cleanup to return a snapshot error within 4 seconds at grace 0.1. (f) Normal-path guard: given a fast `ps` and no detached child, expects exactly one snapshot call and no error. [class: REPOSITORY_TEST]
- [x] Run the new tests; given the unedited runner, expects (a) to (d) RED with each failure naming its cause, and (e) and (f) green (guards that pass before and after; (e) is tighter today). Run them again against a copy of the runner with only the line-1058 expression replaced by 1.0; expects (a) to (d) still red (the effective timeout stays 0.075 seconds and the verification limits are untouched). Save both runs to disk. [class: REPOSITORY_TEST]
- [x] In `_cleanup_worker_descendants`, add one module constant for the floor (1.0 second) and use it so that: the snapshot and its single retry each get the floor; the cleanup deadline is computed after the snapshot phase, so the grace starts then; each of the three verification calls gets the larger of the floor and its present limit; the retry still happens only after a snapshot error. Change nothing else. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the new tests; expect GREEN. Run the existing cleanup tests (`test_worker_cleanup_retries_a_transient_process_snapshot_failure`, `test_worker_cleanup_extends_the_kill_set_from_its_own_registration_file`, `test_worker_exception_preserves_cleanup_error_in_result`, and the registration test at `:2963`); given the edit, expects them to pass unchanged. [class: REPOSITORY_TEST]
- [x] Measure the lean claim: given the diff against the merge base, expects the runner's added lines minus removed lines to be zero or negative (probe: 7 added, 12 removed). A positive net stops the task and goes to the operator. [class: REPOSITORY_TEST]
- [x] Commit: `runner: give the worker process listings a floor that grace cannot shrink` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prove the result under saturation and record it

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `docs/history/backlog/2026-12-17-required-suite-collect-snapshot-timeout.md`
- `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md`

- [x] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [x] Direct measures, outside the sandbox, are the deciding witness. Given about 24 busy loops that each end by a 120-second timeout set at start (host load above 60, read and saved before each pass), call `_cleanup_worker_descendants(0.1)` from a scratch driver on a copy of the unedited runner and then on the edited runner: (i) 40 calls with no detached child (the snapshot), (ii) 40 calls with a ready term-ignoring detached child (the verification and kill). Expects zero cleanup errors on the edited runner in both, and the child dead after every (ii) call. Result: zero errors in the edited no-child run and in the corrected edited-child run; one earlier edited-child run recorded 3 of 40 verification timeouts at load near 315 (origin row), so the expectation is partly met. Record the unedited counts as the baseline (origin row: 37 of 40 snapshot failures). The driver stays in the scratch directory and is not committed. [class: REPOSITORY_TEST]
- [x] Supporting evidence: run `$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_required_test_suite.py` five times in a row under the same saturation, outside the sandbox, saving each run's output to disk before recording any result, with the host load read just before each run. For each red record the test name and count and mark it as a worker `ps` timeout: yes when the saved output names a snapshot or verification timeout, no when it names another cause, unattributable when `collection_error` is empty (the parent drops `cleanup_error`, so a later rerun cannot attribute an earlier red). A red from a test's own `timeout=` call is listed by name only. Do not classify or fix the other reds; that lead stays Open on the cluster row. [class: REPOSITORY_TEST]
- [x] Append one witness paragraph to each of the two rows: the direct-measure counts, the five run records (load and the listed reds per run), and on the origin row the disposition of the held claim branch. The paragraph names `docs/history/plans/2026-12-16-required-suite-global-deadline-pid-race.md` as the plan whose executor releases the claim and rechecks its own window once this plan lands. Correct the origin row's stale `plans/completed/` path for that plan to `plans/`. Add a pointer to the `cleanup_error` Open item only if the attribution step needed it. Given the rows, expects one new witness paragraph in each and no stale path. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `backlog: record the worker process-listing floor saturated window` [class: IMPLEMENTATION_REQUIRED]
