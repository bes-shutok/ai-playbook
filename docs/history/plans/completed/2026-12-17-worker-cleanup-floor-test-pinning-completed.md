# Plan: Make the worker cleanup floor tests deterministic and drop the dead budget expressions

Backlog origins (scope of record):
- docs/history/backlog/2026-12-17-worker-cleanup-test-pinning-gaps.md
- docs/history/backlog/2026-12-17-worker-cleanup-dead-budget-expression.md
Cluster: docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md
Driving force: reliability
Surface: scripts/test_required_test_suite.py, scripts/run_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/test_required_test_suite.py:1754-1840 scripts/run_required_test_suite.py:1079 scripts/run_required_test_suite.py:1087 5fa37691e
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-worker-cleanup-floor-test-pinning-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2.0h total, largest task 1h
Executed: yes (fd29f0e7e)

## Terms

- Worker cleanup: `_cleanup_worker_descendants` in `scripts/run_required_test_suite.py`. It runs when a worker ends and stops detached process groups that the worker's tests started.
- Floor: the module constant `WORKER_PROCESS_LISTING_FLOOR` (1.0 second). It is the least time a worker process listing may take before the worker counts it as failed.
- Snapshot: the first process listing (`_worker_process_groups`). It finds the detached groups under the worker. It is retried once after an error.
- Verification: the three later process listings (`_live_process_groups`). The first is inside the wait loop, the second follows the loop, and the third follows the SIGKILL.
- Slow `ps` stand-in: the test helper `slow_ps_run` (`scripts/test_required_test_suite.py:1709`). It replaces `subprocess.run` and makes `ps` calls slow from a chosen call on.
- Floor tests: the six tests at `scripts/test_required_test_suite.py:1754` to `:1827`. They are named in the plan as tests a to f: (a) snapshot floor, (b) retry floor, (c) slow snapshot passes, (d) term-ignoring child with slow verification, (e) every `ps` times out within four seconds, (f) normal path makes one snapshot call.
- Dead expression: a `min(...)` term inside `max(FLOOR, min(...))` whose value is always below the floor, so the `max` always returns the floor. Three exist, at `scripts/run_required_test_suite.py:1079`, `:1087`, and `:1100`. The third wraps `remaining_time`. The wait loop ends once less than `verify_reserve` (at most 0.15) is left before the deadline, so `remaining_time` is at most 0.15 at every grace.
- Ambient state: process state the test did not create. Here it is the live process tree under the pytest process, which the real snapshot reads.
- Precondition check: an assertion that the slow path ran. Without it a test passes even when its patch never reaches the runner.
- Pre-floor expression: the verification timeout before commit `5fa37691e` (`min(0.2, max(0.01, remaining))`, `min(verify_reserve, max(0.01, deadline - time.monotonic()))`, and `remaining_time`). A mutation check puts one of these back.

## Why

The floor plan added six tests for the process-listing floor. Review found that three of them depend on the live process tree, and one asserts a single snapshot call that fails whenever the first real `ps` takes more than 1.0 second. That is the saturated-host condition the floor was built for, so the test can go red for the reason it guards against and look like a floor regression. Two tests also pass when their slow `ps` never ran. Separately, all three verification calls hide the constant floor behind arithmetic that has no effect.

## Gist & Examples

TLDR: make the floor tests independent of the live process tree, make each slow-path test prove its slow `ps` ran, and write the three always-floor verification timeouts as the constant; driving force: reliability.

**Before:** tests a, b, and f call the real snapshot. On a saturated host a first real `ps` over 1.0 second makes the snapshot fail once and retry, so test f sees two calls and fails (probe: first `ps` slowed to 1.2 seconds gave 2 snapshot calls and no error). Tests c and d have no check that the slow `ps` ran: with no slowdown at all the cleanup returned no error, the child died by SIGKILL, and both tests' assertions held (probe: 5 `ps` calls, none slowed). Lines 1079, 1087, and 1100 pass `max(WORKER_PROCESS_LISTING_FLOOR, ...)` where the inner term is at most 0.2, 0.15, and 0.15, so all three calls always get exactly the floor. Test d also still reads the real snapshot, so on a saturated host a snapshot retry shifts its call indices.

**After:** tests a, b, and f stub the snapshot (`(set(), None)`, and one error first in b), so they read no process state and fail only if the floor argument is wrong. The slow `ps` stand-in counts its calls and the calls it slowed and records each call's timeout. Test c asserts at least one slowed call. Test d stubs the snapshot to return the child's group (`({child.pid}, None)`), then asserts exactly 3 `ps` calls, all slowed, and each of the 3 verification timeouts at least 0.85 seconds, so a failure names the call that lost its floor and no snapshot retry can shift the count. The three dead expressions become `timeout=WORKER_PROCESS_LISTING_FLOOR`, and the `remaining_time` assignment that only fed the third is removed. Runner behavior does not change. Net runner lines go down by about 7.

Examples (probes of 2026-12-17 on the real function, outside the sandbox):

- Test d with the floor taken off one verification call at a time (each put back to its pre-floor expression): all three runs go red, with a `verification failed: TimeoutExpired` error at 0.075, 0.01, and 0.01 seconds. The origin row says a revert of the post-loop or final call alone keeps the suite green. That is wrong for these reverts, so the plan adds no per-site test.
- Every `ps` slowed to 0.9 seconds, a term-ignoring child, grace 0.1: the cleanup takes 3.74 seconds with 4 `ps` calls and no error. A term-killable child takes 1.86 seconds with 2 calls. The origin row proposes a bound of `grace + 3 * floor` (3.1 seconds), which this path exceeds, so that bound would go red on a healthy runner. The plan pins the verification call count instead: exactly 3 calls after a successful snapshot, so the worst case is 4 listings by construction.
- Test f with a first `ps` of 1.2 seconds: 2 snapshot calls, no error, so `len(calls) == 1` fails.
- Every verification timeout of the unedited runner, with a ready term-ignoring child, at graces 0.1, 0.5, 1.0, and 2.0: all of them equal 1.0, including the final call (3, 5, 6, and 10 recorded calls). That confirms the third expression is dead too. The grace-2.0 run also hit a real `ps` timeout at the floor (host load near 340) and left the child alive, which shows the saturated-host verification error is still reachable; the floor value is outside this plan.

Rejected shapes, each with its evidence:

- A new test per verification call site. Test d is already red for each of the three reverts (probe above). The recorded per-call timeouts in d give the same attribution without a new test.
- The row's bound `grace + 3 * floor`. The slow-success path measures 3.74 seconds (probe above). A wall-clock bound also adds a timing risk on a loaded host. The count pin has neither problem and adds no test time.
- A comment that says verification calls ignore the grace deadline. It adds lines and leaves the dead arithmetic. The constant is shorter and cannot drift.
- Moving the other inline SIGTERM-ignoring spawns in the test file onto the helper. It is a refactor of tests this change does not touch. The helper keeps its one caller, test d, and this plan adds none.
- Merging tests a and f, which both read the first snapshot call once the snapshot is stubbed. They fail for different reasons (a wrong floor value against a retry on a healthy first call), and each keeps its own failure message.
- Keeping the final `max(floor, remaining_time)` as live at the default grace of 2.0. Review round 1 showed the loop exit bounds `remaining_time` by `verify_reserve`, so the term is dead at every grace.

## Outcome

Aim: the floor tests fail only when the floor is wrong, and each one proves the path it claims to test.

- Tests a, b, and f pass with the first real `ps` slowed to 1.2 seconds, where f fails today.
- Tests c and d fail when the slow `ps` stand-in slows nothing, where they pass today.
- Test d names the verification call that lost its floor.
- Lines 1079, 1087, and 1100 state the constant. Every recorded verification timeout equals the floor, at graces 0.1, 0.5, 1.0, and 2.0, before and after the edit.

Gate delta: none. The plan adds no constant, refusal class, hard gate, fence, protocol layer, schema field, or pausing condition. It removes three dead expressions and one assignment.

Follow-up disposition: the cluster row (`worker-cleanup-can-outlast-coordinator-reserve`) stays open. Task 3 adds one paragraph with the measured slow-success bound. Its two open leads (document or fit the bound where the coordinator computes its reserve; the unregistered-children residual on snapshot failure) are not part of this plan.

## Assumptions

- assume the origin row's fourth gap (unpinned verification call sites) does not hold; basis: the probe, where test d went red for each of the three pre-floor reverts.
- assume the origin row's bound formula `grace + 3 * floor` is wrong for a slow-success path; basis: the probe, 3.74 seconds for 4 calls at 0.9 seconds each.
- assume that stubbing the snapshot in tests a, b, and f loses no coverage; basis: the real snapshot is exercised by the existing cleanup tests that use real children (`test_worker_cleanup_retries_a_transient_process_snapshot_failure`, `test_worker_cleanup_extends_the_kill_set_from_its_own_registration_file` at `:3012`, and `test_worker_exception_still_cleans_detached_child`) and by the real `ps` calls of the verification phase in test d.
- assume test d's counts are deterministic once the snapshot is stubbed: with every `ps` slowed 0.3 seconds at grace 0.1, the wait loop makes exactly one verification call, because that call alone passes the cleanup deadline, and then the post-loop and final calls follow. Basis: the probe (the same 3 verification calls inside 4 total), and the deadline arithmetic at `scripts/run_required_test_suite.py:1059` and `:1076`.
- assume the third verification timeout is dead too; basis: review round 1 read the loop. The loop runs while `now < deadline - verify_reserve`, and the post-loop call starts at or after that point, so `deadline - now` at the final call is at most `verify_reserve`, which is at most 0.15. The Task 2 recording checks it at four graces (every timeout equals the floor).
- assume all measured runs happen outside the Claude Code sandbox; basis: inside it `ps` raises `PermissionError: Operation not permitted` (probe, 2026-12-17).
- assume the existing cleanup tests stay valid unchanged; basis: they pass in the baseline run (6 floor tests passed in 3.58 seconds) and the plan edits only the six floor tests.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- determinism: tests a, b, and f read no live process state; each passes with the first real `ps` slowed to 1.2 seconds.
- pinning: tests c and d fail when no `ps` is slowed; test d fails when any one verification call loses its floor.
- equivalence: every recorded verification timeout equals the floor at graces 0.1, 0.5, 1.0, and 2.0, before and after the runner edit.
- simplicity: net non-test lines of the runner at or below zero; no new test, helper, or constant.

**Done when:**
- The mutation checks of Task 1 give the stated results: tests c and d red with no slowdown, test d red under each of the three pre-floor reverts, tests a, b, and f green under a 1.2-second first `ps`.
- The six floor tests and the existing cleanup tests pass on the edited runner.
- Every recorded verification timeout equals the floor, at the four graces, before and after the runner edit.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (Task 2)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1)

**Docs:**
- `docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md` (Task 3, one paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The worker cleanup's behavior, the floor value, and the coordinator's cleanup reserve.
- The other test sites that spawn a SIGTERM-ignoring child inline.
- The branch `exec/required-suite-global-deadline-pid-race-t1` and its test.

## Validation Commands

```bash
$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_required_test_suite.py -q -k "worker_cleanup or worker_exception"
git diff --numstat "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py scripts/test_required_test_suite.py docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md
```

Expected: the first command passes outside the sandbox; the second prints added and removed counts whose difference is zero or negative; the third exits 0.

### Task 1: Make the floor tests deterministic and pin their preconditions

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `scripts/test_required_test_suite.py`

Primary class anchors:
- `slow_ps_run` in `scripts/test_required_test_suite.py`

- [x] Re-run the three probes of the Gist outside the sandbox on the unedited tree, from scratch driver scripts that stay in the scratchpad directory and are not committed (one script writes each pre-floor revert into a copy of the runner and runs test d against it; one slows every `ps` to 0.9 seconds with a term-ignoring and a term-killable child; one slows the first `ps` to 1.2 seconds). Save each run's output next to its script before reading any result. Given the runs, expects test d red for each revert, 4 `ps` calls in about 3.7 seconds for the 0.9-second case, and 2 snapshot calls for the 1.2-second case. Any other result stops the task and corrects the plan. [class: REPOSITORY_TEST]
- [x] Change `slow_ps_run` so the caller can read its state: return the stand-in with a state mapping that holds the `ps` call count, the count of calls it slowed (incremented only when the stand-in actually sleeps its delay or raises the timeout), and the list of each call's `timeout` argument. Given the helper, expects tests that ignore the state to behave as before. [class: IMPLEMENTATION_REQUIRED]
- [x] In tests a and f, patch `_worker_process_groups` with a stub that records its `timeout` and returns `(set(), None)`. In test b, return the error as `fail_once` does for the first call and `(set(), None)` for the second. Keep each test's present assertion (a: first timeout at least 0.85; b: two calls and the second at least 0.85; f: exactly one call and no error). Given the stubs, expects no read of the live process tree. [class: IMPLEMENTATION_REQUIRED]
- [x] Test c asserts the slowed-call count is at least 1 before it asserts no error. Test d patches `_worker_process_groups` to return `({child.pid}, None)` (the child starts its own session, so its group id is its pid), slows every `ps` (`slow_from_call=1`), and asserts exactly 3 `ps` calls, exactly 3 slowed calls, and that each of the 3 verification timeouts is at least 0.85 (a literal, never read from the runner's constant), each with a message that names the call. Given the asserts, expects both tests green on the unedited runner. [class: IMPLEMENTATION_REQUIRED]
- [x] Mutation checks, outside the sandbox. First copy `scripts/run_required_test_suite.py` and `scripts/test_required_test_suite.py` to the scratchpad directory, and after each check restore both files from the copies and confirm with `cmp` that the working files equal the copies (the test edits are not committed yet, so `git checkout` would lose them). Save each run to disk. (i) Put each of the three pre-floor expressions back in the runner, one site at a time: given each, expects test d red and naming the call. (ii) Make the stand-in slow nothing (delay 0): expects tests c and d red on the slowed-call assertion. (iii) Slow the first real `ps` to 1.2 seconds around tests a, b, and f: expects all three green. No mutation is committed. [class: REPOSITORY_TEST]
- [x] Run the six floor tests and the existing cleanup tests (`test_worker_cleanup_retries_a_transient_process_snapshot_failure`, `test_worker_cleanup_extends_the_kill_set_from_its_own_registration_file`, `test_worker_exception_preserves_cleanup_error_in_result`, `test_worker_exception_still_cleans_detached_child`); given the edit, expects all green and the existing ones unchanged. [class: REPOSITORY_TEST]
- [x] Commit: `tests: make the worker cleanup floor tests deterministic and pin their slow path` [class: IMPLEMENTATION_REQUIRED]

### Task 2: State the constant in the three dead verification expressions

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `scripts/run_required_test_suite.py`

Primary class anchors:
- `_cleanup_worker_descendants` in `scripts/run_required_test_suite.py`

- [x] Before the edit, record the verification timeouts at graces 0.1, 0.5, 1.0, and 2.0 with a ready term-ignoring detached child: patch `_live_process_groups` with a recorder that forwards to the real function, from a scratch driver that stays in the scratchpad directory. Save the lists. Given the unedited runner, expects every recorded timeout to equal 1.0 at every grace (the number of loop calls varies with real `ps` latency, so the check is per call, never list against list). A timeout other than 1.0 stops the task and corrects the plan. [class: REPOSITORY_TEST]
- [x] In `_cleanup_worker_descendants`, replace the timeout of each of the three verification calls with `WORKER_PROCESS_LISTING_FLOOR`, and delete the `remaining_time` assignment that only fed the third. Leave `remaining` and `verify_reserve`, which the loop still uses. Change nothing else. [class: IMPLEMENTATION_REQUIRED]
- [x] Record the timeouts again at the same four graces; given the edit, expects every recorded timeout to equal 1.0, as before. Any other value stops the task. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands and the full cleanup subset; given the edit, expects green and a runner net line count at or below zero (probe: about 7 lines fewer). A positive net stops the task and goes to the operator. [class: REPOSITORY_TEST]
- [x] Commit: `runner: state the worker verification floor directly` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Record the measured slow-success bound on the cluster row

Context surface: the plan's Gist & Examples and this task; referenced, never restated.

Files:
- `docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md`

- [x] Append one paragraph to the cluster row: the slow-success path with every `ps` at 0.9 seconds measured 3.74 seconds with 4 `ps` calls (1 snapshot, 3 verification) for a term-ignoring child, and 1.86 seconds with 2 calls for a term-killable child; test d now pins the 3 verification calls after a successful snapshot. Say that the row's open leads stay open. Given the row, expects one new paragraph and no other change. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `backlog: record the measured worker cleanup slow-success bound` [class: IMPLEMENTATION_REQUIRED]

## Disposition

Executed: all three tasks landed on branch `exec/worker-cleanup-floor-test-pinning-t1` (commits 71b9f3f80, a8362c44e and 8401f1734), then the review fix fd29f0e7e. The runner's net line count is -7 (3 insertions, 10 deletions), as the plan's validation command measures.

Deviations from the spec text, made by fd29f0e7e:
- Test d asserts at least 2 verification `ps` calls, not exactly 3. The verification loop is skipped when the SIGTERM pass overruns its margin under load, so an exact 3 could fail on a correct floor. Every call that runs still gets the floor check.
- Tests a, b and d compare against the literal 0.85, not the constant. Round 2 restored the literal (see below), so lowering the constant alone turns them red.
- The backlog paragraph names the test in full and says the 0.9 s measurements came from a probe, not the pinned stub.

Measurement check: a rerun of the Task 1 probe (scratchpad `p1/probe_bc_rerun.out`) gave 3.74 s with 4 calls for a term-ignoring child and 1.85 s with 2 calls for a term-killable child. The paragraph's 1.86 s is from the first run.

Review round 1 (five lenses; payloads under `docs/tmp/code-review/worker-cleanup-floor-r1/`, except the docs payload, which could not be written and is recorded here):
- correctness: Medium, the exact call count in test d can flake under load. Fixed in fd29f0e7e. Low, the backlog label and the unreproducible numbers. Fixed.
- testing: Low, the literal 0.85 bound. Fixed. Low, the exact call count couples to the loop shape. Fixed by the same change. No Critical, High or Medium.
- design: Low, the `slowed` counter duplicates `ps_calls`. Declined: `slowed` is the only witness that the slow stand-in ran.
- risk: no findings.
- docs: Low, the undefined label "floor test d". Fixed. Low, the probe measurements presented as test values. Fixed.

Review round 2 on fd29f0e7e (three lenses: correctness, testing, docs; payloads under `docs/tmp/code-review/worker-cleanup-floor-r2/`):
- correctness: Low, test d's `slowed == ps_calls` cannot fail, because the stub slows every call. Fixed: assertion removed. Low, the tests compared against the constant. Fixed: literal 0.85 restored in tests a, b and d.
- testing: Low, lowering the constant alone keeps the tests green. Fixed by the literal restoration above.
- docs: Low, the backlog figure 1.86 s differed from the saved rerun (1.85 s). Fixed.
- No Critical, High or Medium findings.

## Disposition of question file

- Question file: none. The plan's header is `Resolution: lean`, so no operator question was raised for it.
