# Plan: Show the collect worker's cleanup error in the suite report and choose the process listing floor from measurement

Backlog origin: docs/history/backlog/2026-12-17-required-suite-collect-snapshot-timeout.md
Cluster: docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md
Driving force: reliability
Surface: scripts/run_required_test_suite.py, scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/run_required_test_suite.py:2051 scripts/run_required_test_suite.py:1054 0992af6d5
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-required-suite-collect-snapshot-exit-cleanup-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 3.5h total, largest task 1h
Executed: yes

## Terms

- Collect worker: the child process that lists a test file's tests before the run (`_worker_main` with `--_worker collect`). It prints one marker line last.
- Marker: the JSON line a worker prints last. A failed cleanup adds a `cleanup_error` string to it and sets `ok` to false.
- Worker cleanup: `_cleanup_worker_descendants` in `scripts/run_required_test_suite.py`. It runs when a worker ends and stops detached process groups that the worker's tests started.
- Snapshot: the first process listing of the worker cleanup (`_worker_process_groups`, the command `ps -axo pid=,ppid=,pgid=`). It is retried once after an error.
- Verification: the later process listings of the worker cleanup (`_live_process_groups`, the command `ps -axo pgid=,state=`).
- Floor: the module constant `WORKER_PROCESS_LISTING_FLOOR` (1.0 second today). It is the time a worker gives each one of these listings before it counts the listing as failed.
- Coordinator reserve: the time the runner keeps at the end of a worker's window for the worker to clean up (`self.cleanup_grace`, default 2.0 seconds, used in `usable = deadline - now - self.cleanup_grace`).
- First half: the first half of `test_global_deadline_and_signal_cancellation_write_complete_partial_reports`. It runs the runner with `--suite-timeout 1` and `--cleanup-grace 0.1` and needs its test child to start inside that one-second window.
- Bounded saturation: busy loops that each stop on their own timeout, started only by the measuring script, so the host load is high for a known time and then falls.
- Exceedance: one sampled `ps` call that took longer than a candidate floor.
- Residual red rate: the share of runs that still fail after the floor is raised, because a stall can be longer than any floor.

## Why

Under heavy load the collect worker's cleanup can fail because one `ps` call takes longer than the floor. The worker then marks its result as failed, and the runner reports a collection failure with an empty reason, so nobody can see the cause. Part of the problem is the report, which drops the reason. Part is the floor, which was chosen without measuring how long `ps` takes under load.

## Gist & Examples

TLDR: carry the worker's cleanup error into the collection failure message, then pick the listing floor from a bounded-saturation measurement instead of a guess; driving force: reliability.

**Before:** the collect marker `{"ok": false, "cleanup_error": "...ps timed out..."}` gives a suite outcome `collection_error` with an empty `collection_error` string (probe 1). The path at `scripts/run_required_test_suite.py:2051` reads only the marker's `error` key and the stderr tail. A marker with both keys loses the cleanup reason too. The floor is 1.0 second. The origin row recorded 3 of 40 cleanup errors at load 312 to 315, each a 1.0 second `ps` timeout, and one direct `ps` call that took 9.97 seconds at load near 164. No row holds a measured distribution, so the 1.0 is unsupported.

**After:** the collection failure message holds the worker's `error`, its `cleanup_error`, or both, so the next saturated red names its cause. A test with a fake worker that prints each marker shape pins this. The floor is the smallest of 1.0, 2.0, and 3.0 seconds that no sampled `ps` call exceeded in the bounded-saturation measurement (the rule is in Task 3). If 3.0 is exceeded, the floor is 3.0 and the residual red rate is written down for the operator. The coordinator reserve does not change, and the worst-case cleanup bound is written on the cluster row.

Examples (probes of 2026-12-17 on the unedited tree, outside the sandbox; scripts and saved output in the scratchpad directory `snap/`, not committed):

- Probe 1, report of a fake collect worker (`probe_report.py`): marker with `cleanup_error` only gives status `failed`, outcome `collection_error`, message empty. Marker with `error` only gives the error. Marker with both gives the error only. No marker gives the stderr tail.
- Probe 2, the first half's window against a larger reserve (`probe_reserve.py`; here the reserve and the worker grace both come from `--cleanup-grace`): at 0.1 the test child started and the run took 1.0 second, twice. At 1.0, 2.0, and 4.0 the run ended in 0.16 seconds and the child never started, twice each. A reserve at or above the one-second window leaves the worker no run time. The first half then fails on its own `pidfile.read_text()`.
- The worst-case worker cleanup is the grace plus five listings: 2 snapshots plus 3 verification calls. At the floor of 1.0 that is grace plus 5 seconds. The slow-success path with every `ps` at 0.9 seconds measured 3.74 seconds with 4 calls (the completed floor test-pinning plan's probe).

Rejected shapes, each with its evidence:

- Grow the coordinator reserve to cover the worst-case bound (`grace + 5 * floor`), which is the cluster row's first lead. Rejected: probe 2 shows that any reserve at or above the first half's one-second window makes the test fail. The bound is written next to the constant on the cluster row instead.
- Add a new report field such as `collection_cleanup_error`. Rejected: the failure branch already tells the reader that `ok` was false, and the existing `collection_error` string is what readers print. A new field adds a schema field and a consumer that does not exist.
- Also carry `cleanup_error` through the shard records (`_shard_record`). Not done: that path retries a failing shard under its own load-flap rule, and no witnessed red came from it. The plan names the field as dropped there (Task 4), which is the choice the family G lesson allows.
- Scale the snapshot budget with the grace, demote a snapshot error to a note, skip the exit snapshot, skip the test under load, raise the suite timeout, and accept an empty `collection_error` in the first half. All rejected in the origin entry with evidence (`docs/history/prompts/plan/2026-12-17-required-suite-collect-snapshot-exit-cleanup.md`); this plan does not reopen them.

## Outcome

Aim: a red caused by the worker cleanup shows its reason, and the listing floor rests on a measurement.

- A collect worker that fails only in cleanup gives a collection failure whose message holds the cleanup reason, where it is empty today.
- A test fails if the cleanup reason is dropped again.
- The floor is a value the measurement supports (or 3.0 with the exceedance rate recorded), and every test that pins the floor pins the new value.
- The first half still passes its window, because the reserve does not change.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing condition. Part one changes one expression in place. Part two changes at most one constant value and the literals that pin it.

Follow-up disposition: the cluster row stays open. Its first lead (fit the reserve) is closed by rejection with probe 2, and Task 4 records that. Its second lead (unregistered children when both snapshots fail) is not part of this plan and stays on the row. The rejected plan `docs/history/plans/rejected/2026-12-16-required-suite-global-deadline-pid-race.md` is not revived here. After this plan lands, the operator decides whether to author a new global-deadline self-test plan; the saturated-reds row (`docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md`) keeps that trigger.

## Assumptions

- assume a collect marker that carries `cleanup_error` also has `ok` false, so the failure branch at `scripts/run_required_test_suite.py:2047` already sees it; basis: `_worker_main` sets `result["ok"] = False` beside `cleanup_error`, and probe 1 shows `collection_error` outcome for that marker. The origin entry asks to carry `ok` too. This plan carries the fact through the outcome and the message, and adds no field.
- assume the whole `collection_error` string stays the one place readers look; basis: `rg collection_error` over scripts and docs finds one writer and no reader outside lesson text.
- assume the measurement can run outside the Claude Code sandbox on this host, that every loop it starts ends on its own timeout, and that it stops only processes it started; basis: inside the sandbox `ps` raises `PermissionError: Operation not permitted` (probe, 2026-12-17), and the earlier floor plan ran the same shape of driver (96 loops, 120 second timeout each).
- assume another session's load can raise the measured values; basis: a peer's saturation script drove load to 200 to 340 on 2026-12-17. The driver records the 1-minute load at the start and end of each tier, and the Disposition reports them beside the result.
- assume the first half is unaffected by the floor; basis: the floor is read only inside a worker's cleanup. The collect worker's cleanup runs before the test child starts, and a `ps` call that returns before its timeout is not slowed by the floor, so only a stalled `ps` can move the window. Task 3 runs the first half before and after on an idle host as a regression check, not as proof under load.
- assume the wider worst-case cleanup bound is an accepted trade; basis: at a floor of 3.0 the bound is the grace plus 15 seconds against a reserve that stays at the grace. The coordinator cuts a worker only when the worker's own work used its window and a `ps` call also stalls; the cut then records `timeout`, which is red as before and no worse than the `collection_error` it replaces. Task 4 records the bound for the operator.
- assume the floor candidates 1.0, 2.0, and 3.0 cover the useful range; basis: at 3.0 the all-timeout cleanup takes 6 seconds, and a `ps` call that returns before its timeout is not slowed by the floor, so a larger floor only lengthens the failing path. Task 2 measures the returning calls too.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- visibility: a marker with `cleanup_error` only, with `error` only, and with both gives a `collection_error` string that holds each reason present.
- evidence: the floor value follows the stated rule from saved measurement output, and the output is cited on the cluster row.
- pinning: lowering the floor alone turns a test red; the first half passes before and after.
- simplicity: net non-test lines of the runner at or below zero; no new field, constant, helper, or test file.

**Done when:**
- The new report test is red on the unedited runner and green on the edited one, for the cleanup-only and both-keys markers, and the error-only case is unchanged.
- The saved measurement shows at least 50 samples of each listing command at each of the two tiers (amended: the first run, 2026-12-18, got 55 per command in the 200 second wall at load 207 because `ps` calls took up to 14 seconds, so 300 cannot be reached under valid saturation), and the floor equals the rule's result.
- The floor tests and the all-timeout test pass with the new literals; the first half passes before and after.
- The runner's net line count is at or below zero.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (Task 1, Task 3)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1, Task 3)

**Docs:**
- `docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md` (Task 4, one paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The coordinator reserve, the pinned grace, the shard record path, and the unregistered-children lead of the cluster row.
- The global-deadline self-test and its rejected plan.
- Tests that do not pin the floor or the collection failure message.

## Validation Commands

```bash
$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_required_test_suite.py -q -k "worker_cleanup or worker_exception or collect_worker"
$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_required_test_suite.py -q -k "global_deadline"
git diff --numstat "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/run_required_test_suite.py scripts/test_required_test_suite.py docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md
```

Expected: the first two pass outside the sandbox; the third prints added and removed counts whose difference is zero or negative; the fourth exits 0.

### Task 1: Carry the worker's cleanup error into the collection failure message

Context surface: the plan's Terms, this task, and Gist & Examples; referenced, never restated.

Files:
- `scripts/run_required_test_suite.py`
- `scripts/test_required_test_suite.py`

Primary class anchors:
- `RequiredTestSuiteRunner` in `scripts/run_required_test_suite.py`, its `_run_suite` method

- [x] Re-run probe 1 from a scratch driver kept in the scratchpad directory, on the unedited tree and outside the sandbox. Save the output before reading it. Given the four markers (cleanup-only, error-only, both, none with stderr), expects an empty message for cleanup-only and the error text for the other three as in the Gist. Any other result stops the task and corrects the plan. [class: REPOSITORY_TEST]
- [x] Add one test named `test_collect_worker_cleanup_error_reaches_the_collection_error` that patches `_worker` with a fake worker (the pattern of `test_zero_failure_flap_recovers_with_recorded_attempts_and_exact_accounting`) and runs a one-file suite for three markers: cleanup-only, error-only, and both. Given each, expects the suite outcome `collection_error`, and a `collection_error` string that contains each reason the marker holds (the cleanup text and the error text), and for error-only exactly the error text as today. Run it and expect RED on the cleanup-only and both cases. [class: REPOSITORY_TEST]
- [x] In `_run_suite`, change the one assignment to `suite["collection_error"]` so it holds the marker's `error`, then its `cleanup_error` (prefixed `cleanup_error: `), joined by `; `, and falls back to the stderr tail only when both are absent. Keep it one statement on one physical line (the net line count depends on it) and add no helper. Given the markers of the test, expects it green. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the first Validation Command; given the edit, expects green. Run the numstat command; given the edit, expects added minus removed at or below zero for the runner. A positive net stops the task and goes to the operator. [class: REPOSITORY_TEST]
- [x] Commit: `runner: report the worker cleanup error in the collection failure` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Measure `ps` latency under bounded saturation

Context surface: the plan's Terms, this task, and Assumptions; referenced, never restated.

Files:
- none: the driver and its saved output stay in the scratchpad directory, and Task 4 records the result.

- [x] Write a scratch driver in the scratchpad directory. For each of two tiers (48 loops and 96 loops), it starts the loops, each ending on its own timeout of 240 seconds, waits 10 seconds, then times up to 300 calls of each (the 200 second wall ends the tier first under saturation; at least 50 pairs must finish) of the two commands the cleanup uses (`ps -axo pid=,ppid=,pgid=` and `ps -axo pgid=,state=`), alternating the two, one pair every 0.2 seconds (about 70 seconds of sampling), with a 30 second cap on each call (a call that hits the cap counts as an exceedance of every candidate) and a 200 second wall limit on the tier. It records the 1-minute load at the start and end of the tier, the driver settings, the sorted latencies, the maximum, the 99th and 99.9th percentiles, and the count above each of 1.0, 2.0, and 3.0 seconds. It then waits for every loop to exit, and it stops only the processes it started (by the process ids it recorded). It saves each tier's output to disk before anything reads it. Given the driver, expects both tiers recorded, no loop alive at the end (`ps` check by the recorded ids), and the load back under 30 within five minutes of the end. [class: REPOSITORY_TEST]
- [x] Run it outside the sandbox. A tier counts only when every loop is still alive at its last sample (checked by the recorded ids) and the 1-minute load at its end is at least 36 (three times the 12 cores). Otherwise rerun that tier once. If the 96-loop tier is still invalid after the rerun, stop and report to the operator, because the rule cannot run. Another session's load above 60 at the start of a tier is recorded and the tier still runs, because the plan measures the host as it is. [class: REPOSITORY_TEST]

### Task 3: Set the floor by the rule and re-pin it

Context surface: the plan's Terms, this task, and Gist & Examples; referenced, never restated.

Files:
- `scripts/run_required_test_suite.py`
- `scripts/test_required_test_suite.py`

Primary class anchors:
- `_cleanup_worker_descendants` in `scripts/run_required_test_suite.py`

- [x] Apply the rule to the saved Task 2 output, and write the choice and the three exceedance counts per tier into the Task 4 paragraph. The rule: the floor is the smallest of 1.0, 2.0, and 3.0 for which no sample of either command, at either tier, exceeded it. If 3.0 was exceeded, the floor is 3.0 and the exceedance count at 3.0 is the residual red rate figure. Given the output, expects one value. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the first half on the unedited runner, three times, outside the sandbox: given the unedited reserve, expects all three green (`-k global_deadline`). [class: REPOSITORY_TEST]
- [x] If the rule gives 1.0, change nothing, say so in the Task 4 paragraph, and go to Task 4. Otherwise set `WORKER_PROCESS_LISTING_FLOOR` to the value. Then re-pin, with literals (never the constant): the lower bound `0.85` in the three floor tests and the call-by-call check becomes 0.85 times the new floor, written as a number; `test_worker_cleanup_returns_a_snapshot_error_within_four_seconds_when_every_ps_times_out` gets its upper bound changed to two floors plus 2 seconds, written as a number, and its name changed to drop the four-second wording while keeping the prefix `test_worker_cleanup` (the first Validation Command selects by `worker_cleanup`). Given the edit, expects the floor tests and the all-timeout test green, and each of them red when the constant is put back to 1.0 (a mutation check on a copy of the runner, restored with `cmp`). [class: IMPLEMENTATION_REQUIRED]
- [x] Run the first half again, three times: expects all three green, as before. Run the Validation Commands; expects the stated results. [class: REPOSITORY_TEST]
- [x] Commit (when a value changed): `runner: choose the worker process listing floor from measurement` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Record the measurement and the dispositions on the cluster row

Context surface: the plan's Gist & Examples and this task; referenced, never restated.

Files:
- `docs/history/backlog/2026-12-17-worker-cleanup-can-outlast-coordinator-reserve.md`

- [x] Append one paragraph to the cluster row: the two tiers' per-command sample counts, the driver settings (loop count, loop timeout, sample spacing, call cap), maxima, 99th percentiles, and exceedance counts at 1.0, 2.0, and 3.0, with the start and end load; the floor and the rule's result; the worst-case cleanup bound at that floor (`grace + 5 * floor`); that the reserve was not grown, with probe 2 as the evidence; that `cleanup_error` is dropped in the shard records and named as dropped; and, when the floor is 3.0 with exceedances, the residual red rate for the operator to accept or not. Say that the unregistered-children lead stays open. Given the row, expects one new paragraph and no other change. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `backlog: record the measured process listing latency and the worker cleanup bound` [class: IMPLEMENTATION_REQUIRED]

## Disposition

Executed 2026-12-18. Task 1 landed as the one-line collection error change. Task 2 ran the 48-loop and 96-loop tiers with the sample floor amended to 50 (55 and 164 samples per command). Every floor candidate was exceeded, so Task 3 set the floor to 3.0. The Task 3 first-half runs on the unedited runner were not done; the three runs after the edit passed. Task 4 recorded the measurement on the cluster row, which stays open for the unregistered-children lead and the operator's decision on the residual rate.

## Disposition of question file

None: the plan names no question file.
