# Plan: Landing stops early on a hanging test, then the agent fixes it

Backlog origin: docs/history/backlog/2026-12-18-flap-check-retries-hanging-test-up-to-45-minutes.md
Driving force: efficiency (primary) + automation (secondary)
Surface: scripts/run_required_test_suite.py, scripts/test_required_test_suite.py, scripts/land_squash.sh, scripts/test_land_squash.py, scripts/OUTCOME_CONTRACT.md, agents/skills/done/SKILL.md, README.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-18-load-flap-rule-and-hanging-test.md
Plan review record: the review series .ai-playbook/reviews/2026-12-18-plan-review-landing-stop-early-on-hanging-test-r*.md
Execution budget: 4h total, largest task 2h
Executed: yes (af1fbfe7c86501a4d1579177efd082a8cb2abe32)

## Terms

- Runner: `scripts/run_required_test_suite.py`.
- Landing script: `scripts/land_squash.sh`.
- Gate run: one runner run that `mise run test:required` starts.
- Summary line: the single JSON line the runner prints last on standard output (`status`, `report`, `suite_count`, `collected`, `executed`, `duration`).
- Load flap: a finished gate run that the runner exits with code 76: status `timeout` or `failed`, zero test failures, zero test errors, no inventory drift, and every suite outcome `passed`, `timeout` or `accounting_error` (a `cancelled` outcome counts only when the status is `timeout` and the global deadline cancelled the run). The landing script retries a load flap up to 3 times.
- Landing retry: one more start of the whole test command inside one landing script call, after a load flap and a wait of at most 60, 120 or 240 seconds.
- Own-limit timeout: a suite with a shard that the runner stopped itself because the shard went silent (the health-silence stop: no heartbeat for 90 seconds, the stop the gate uses in its default routine context) or because it used its strict per-script wall (strict context only). A suite that never started, that the run-level deadline cut short, or that was cancelled is not an own-limit timeout.
- Hanging test: a test that never ends, so its suite has an own-limit timeout on every run whatever the machine load.
- Hang stop: the early stop this plan adds. The landing script prints `land_squash: stopped: hanging test suspected: <suites> (timed out on 2 runs in a row); ...; branch '<branch>' is kept for the operator` and exits 1. The skill and the tests match the text `hanging test suspected:`.
- Calling session: the agent session that ran the landing script. It continues on the kept branch after a hang stop.

## Why

A hanging test looks like a load flap, so the landing script runs the whole gate again up to 3 times and waits 60, 120 and 240 seconds between runs, about 10 to 25 minutes. Then it stops with "load flap after 3 retries", which blames the machine. The operator chose (2026-12-18) to stop early on a repeated timeout and to have the same session analyze and fix the test.

## Gist & Examples

TLDR: the landing script stops at once when the same suite hits its own time limit twice in a row, and the calling session then analyzes and fixes that test, for efficiency.

Before: `test_x.py` hangs on every run. The gate exits 76 three more times. The landing prints three `load flap: retry n/3` lines, waits, and ends with `stopped: load flap after 3 retries`. The operator looks at machine load, not at `test_x.py`.

After: the summary line carries `"timed_out": ["scripts/test_x.py"]`. When the first retry also names `scripts/test_x.py`, the landing prints the hang stop line and exits 1. The `done` skill tells the calling session to run that suite alone first. If it passes alone, the stop was load: land again with no edit. If it hangs or fails alone, the session makes one fix of the root cause on the task branch (when the test is related to the change and the fix is small) and lands again. It never deletes, skips or loosens the test. A second hang stop on the same suite means: keep the branch, write a backlog item, report to the operator.

Edge cases: a suite the run-level deadline cut short, or one that never started, is not listed (under load every never-started suite also reads `timeout`). A hung suite that keeps sending heartbeats until the run-level deadline is not listed either, so that rare shape keeps today's retries (accepted limit). Different suites on each run, no `timed_out` field, a malformed summary line, or a first timeout that clears on the retry keep today's behavior; when exit 76 comes with no usable summary line, the landing prints one note line, `land_squash: note: no usable summary line after exit 76; hang check skipped`, so a disabled check is visible (the text never contains `load flap: retry` or `load flap after`, which existing tests match). Accepted cost: one heavy suite can go silent for 90 seconds twice under heavy load; the landing then stops where retry 3 might have passed, and the session needs one extra landing start with no edit.

## Outcome

A hanging test costs one retry, not three, and the next step is a checked fix, not a guess about machine load.

- The landing stops after 2 runs that name the same suite and lists it.
- The calling session has one written, bounded next step: run it alone, fix once, land again.
- A real load flap (a deadline cut, different suites, or no list) still retries as before.

Gate delta: adds one summary-line field, one side copy of the test output with its cleanup, one summary parse, one stored previous set, one refusal class (`hanging test suspected`) and one skill bullet (about 6 small parts); removes up to 2 wasted retries and their waits per hanging test. The price rests on one witness (2026-12-18, a hang that looked like load) plus the operator's decision. Rejected cheaper options: naming suites only in the existing stop message (question option 3, not chosen); reading names from the report file (still needs the summary line for the path, so it saves one runner field and costs a second parse).

## Assumptions

- The summary line is the last non-empty standard-output line of the runner, and the landing script can read it from a side copy of the test command's output; basis: `run_required_test_suite.py` prints it last, and `land_squash.sh` runs the command with `bash -c` and no capture today. A composed test command that prints after it, or that prints no such line, simply gives no list (fail open).
- The field is read only when the test command exits 76, from the final non-empty line, and only when that line parses as a JSON object holding the runner's keys (`status`, `report`, `suite_count`); anything else counts as an empty list; basis: a test can print any JSON-looking line.
- A test command with no `timed_out` field (for example `true`, or a focused test command) never triggers the hang stop; basis: fail open keeps every current caller working.
- No new exit code: the hang stop uses the existing `stop` helper (exit 1, `OUTCOME: fail`); basis: checked 2026-12-18, only `scripts/land_squash.sh` and `scripts/test_land_squash.py` carry the stop texts, `scripts/OUTCOME_CONTRACT.md` lists the exit-1 stop reasons, and the done skill already keys on message prefixes (`archive without an execution note`).
- "Twice in a row" means: the set of the immediately preceding exit-76 run and the set of the current exit-76 run share at least one suite. The landing script keeps that previous set in one variable, replaces it on every exit-76 run (empty when there is no valid list), and clears it on a pass and at the start of each of the two landing attempts; basis: the operator answer, and a hang repeats one suite while load moves the others.
- `timed_out` lists a suite when its outcome is `timeout` and one of its shards carries an own-limit stop cause. The runner records that cause on the shard where it builds the result: `silence` at the health-silence stop, `wall` at the strict per-script wall stop (only when the shard deadline is the per-script wall, that is earlier than the run-level deadline minus the report reserve; a stop at the run-level deadline carries no cause even in strict context); every other `timeout` origin (deadline expired before launch or while waiting for a slot, run-level cancellation, run-level deadline expiry) carries no cause. The rule never reads the run-level `cancellation_reason` and never compares a duration with a budget; basis (verified in `run_required_test_suite.py`): the gate runs the default routine context, which does not enforce the 60 second per-script wall, so a hang ends by the 90 second silence stop; a run-level deadline gives outcome `timeout` to every running and never-started suite alike, so outcome alone cannot tell a hang from a queue tail. A silence stop in a run that the deadline later cancels still lists the suite, unless a sibling shard of the same suite was cancelled or the suite source changed (those keep today's retries).
- A test that keeps sending heartbeats while it hangs is not detected (it ends only at the run-level deadline); basis: the runner has no per-suite stop for it. Accepted limit: that shape keeps today's retries.
- The calling session fixes the hang on the task branch only when the test is related to the change and the fix is small. Related means the suite imports or tests a file in the branch diff. Small means one file and about 20 changed lines. Otherwise it keeps the branch, writes a backlog item for the test, and reports; basis: `receiving-review` Backlog admission (related findings are fixed, unrelated ones are backlogged).
- The stricter runner rule (backlog option: require a timeout) is not adopted; basis: a hang is a timeout, so it would not stop a hang.

Decision points requiring a grill: stop mechanism: question option 1, cross-retry comparison, operator answer in `docs/history/questions/2026-12-18-load-flap-rule-and-hanging-test.md`, 2026-12-18, Tasks 1 to 2; analyze and fix: the calling session works on the test after the stop, same answer, 2026-12-18, Task 3.

## Standing constraints

- Python standard library only; no new package.
- A real test failure still stops at once, at both retry levels. A first-time timeout still gets its retries.
- No em dash characters; ASD-STE100 prose in messages and docs.
- The landing script never analyzes or edits a test; the calling session does.
- The side copy of the test output is one private file per landing (created with `mktemp` before the first test run), removed by an added line in the existing `cleanup` function (the exit trap already runs it on every `stop`; a SIGKILL is not covered, accepted), and truncated at each landing retry. The capture is `bash -c "$TEST_CMD" | tee "$SIDE"` with the test command's exit status read at once from `PIPESTATUS[0]`; the file is read only after the pipeline ends, and only its final non-empty line. It never changes the exit status, the output bytes or their order; standard error is not piped. When `mktemp` fails, the landing runs the test command without a capture, exactly as today (fail open).

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the hang stop fires only when the same suite has an own-limit timeout on two exit-76 runs in a row; a deadline cut, a malformed or missing list, or different suites keep today's retries.
- Safety: exit codes 0, 1, 75 and 76 of the test command keep their meaning with the side copy in place.
- Bounded autonomy: the skill allows one fix per hang stop and forbids deleting, skipping or loosening the test.
- Operability: the stop line names each shared suite and says what to do next.

**Done when:**
- The summary line carries `timed_out` (sorted source paths, empty list when none), under the own-limit rule in Assumptions, and the report's shard records carry the stop cause.
- The landing script stops after the second run that shares a suite, with no further retry or wait, and leaves no temp file behind on any exit path.
- The landing script header comment, `scripts/OUTCOME_CONTRACT.md`, `done/SKILL.md` Step 3 and the README load-flap note describe the hang stop.
- The two touched script test files pass, and the full landing gate passes.

**Ship when:**
- none (local repository change only).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (Task 1)
- `scripts/land_squash.sh` (Task 2)
- `scripts/OUTCOME_CONTRACT.md` (Task 3)
- `agents/skills/done/SKILL.md` (Task 3)
- `README.md` (Task 3)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1)
- `scripts/test_land_squash.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, backlog it.

**Out of scope; reject unless plan-related:**
- `_is_load_flap` in `scripts/run_required_test_suite.py`; the flap rule stays as it is (question option 2 was not chosen).
- Any change to the gate's slot, timeout or retry timings.

## Validation Commands

```bash
cd scripts && AI_PLAYBOOK_TEST_SLOT_HELD=1 ~/.agents/venvs/ai-playbook-test/bin/python3 -m unittest test_required_test_suite test_land_squash
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: The runner records own-limit stops and names them in the summary line

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/run_required_test_suite.py`
- `scripts/test_required_test_suite.py`

Primary class anchors:
- `_ProcessResult` and `_run_process` in `scripts/run_required_test_suite.py` (where the stop cause is known)
- `main` in `scripts/run_required_test_suite.py` (the function that prints the summary line and returns the exit code)

- [x] A pure helper builds the `timed_out` list from suite records; tests feed it constructed records: a suite with outcome `timeout` and a shard cause `silence` is listed; cause `wall` is listed; outcome `timeout` with no cause (never started, deadline expiry, cancelled) is not listed; a mixed run (one cause, one `accounting_error`, one `cancelled`) lists only the cause suite; a suite whose final attempt passed after an in-run retry is not listed; the list is sorted and de-duplicated
- [x] Three real runner runs with stub suites and short limits (each far under the 60 second shard cap): routine context where the stub goes silent (patch the silence constant to 1 second, as the existing routine fixture does) expects the suite listed in the last standard-output line, with `timed_out` holding its source path; strict context with `--per-script-timeout 1 --suite-timeout 5 --cleanup-grace 0.1` (the runner rejects a grace at or above the per-script limit) and a hanging stub expects the same; a run the global deadline cancels, with never-started suites, expects an empty list
- [x] A passed run expects `timed_out` to be an empty list, and the other summary fields unchanged; a run with real test failures plus one own-limit timeout expects the field present (the landing script ignores it unless the exit code is 76)
- [x] Existing report-shape tests stay green with the added shard stop cause
- [x] Run, expect RED: the new tests fail because the field and the cause are absent
- [x] Write the minimal implementation
- [x] Run, expect GREEN
- [x] Commit: `scripts: runner records own-limit stops and names them in the summary line`

### Task 2: The landing script stops early on a repeated own-limit timeout

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/land_squash.sh`
- `scripts/test_land_squash.py`

Primary class anchors:
- `run_tests` and `cleanup` in `scripts/land_squash.sh`

- [x] Regression pins first: the exit-code cases (exit 0, 1, 75 and 76 from the test command, each with a summary line present, giving pass, `tests failed (before the lock)`, `gate busy` and a retry), the byte-for-byte output order of a stub that prints known standard-output and standard-error lines, and the leftover-file check described below; run them against the unchanged script and expect GREEN, then keep them GREEN through the change (they are not RED witnesses)
- [x] The flap harness stub may carry an output payload per code-list entry, still counts runs, and keeps the base-move sentinel working; the cases use the recording sleep seam and `LAND_SQUASH_RETRY_BASE` so no real wait occurs
- [x] `run_tests` delivers the hang stop: given a test command that exits 76 twice and prints a valid summary line with `"timed_out": ["scripts/test_x.py"]` both times, expects exit 1 after the second run, a stop line containing `hanging test suspected: scripts/test_x.py`, no third run, and no sleep after the second run
- [x] Table-driven cases, one row per scenario, each row asserting the run count, the retry count, and that the stop text is present or absent: runs `{a,b}` then `{b,c}` stop naming only `b`; several shared suites are sorted and comma separated; `a`, `b`, `a` does not stop; `a`, no list, `a` does not stop; two empty lists do not stop; a flap in attempt 1 and a flap in attempt 2 (after a base move) naming the same suite does not stop on those two runs; a pass between two flaps clears the set
- [x] Table-driven parse rows: no summary line, a malformed last line, a valid line followed by other output, a fake `timed_out` line earlier in the output, a non-list field, and a line without the runner's keys each keep today's retries and print the one note line; each negative row has a positive control with the same payload shape and a valid final line that does stop, so no negative passes because the payload was never emitted
- [x] Safety witness: exit 1 on run 2 with the same listed suite gives `tests failed (before the lock)`, not the hang stop
- [x] Leftover-file check: the harness sets `TMPDIR` in the repository environment to a dedicated empty directory that the stub also sees; after the pass, hang stop, retry-exhausted, `gate busy` and `tests failed` paths the directory is empty
- [x] One case builds the payload from a real exit-76 summary line: run the real runner once on a strict one-second hang fixture (with `--cleanup-grace 0.1`), take its last line (non-empty `timed_out`), feed it twice through the harness payload, and expect the landing to stop naming that suite; a field rename or last-line drift between the two scripts then fails a test
- [x] `cleanup` removes the side copy; the header comment of `scripts/land_squash.sh` documents the hang stop, the field it reads, the fail-open rule and its note line, and the side copy
- [x] Run, expect RED on the hang-stop, parse, state and real-runner cases
- [x] Write the minimal implementation
- [x] Run, expect GREEN
- [x] Commit: `scripts: landing stops early when the same suite times out twice`

### Task 3: The `done` skill, the outcome contract and the README say what happens next

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/done/SKILL.md`
- `scripts/OUTCOME_CONTRACT.md`
- `README.md`

Primary class anchors:
- `Step 3` landing-stop bullets in `agents/skills/done/SKILL.md`

- [x] `done/SKILL.md` Step 3 carries one bullet for the `hanging test suspected: <suites>` stop (exit 1, branch kept) that names the unchanged `load flap after <n> retries` stop beside it, so a reader can tell them apart
- [x] The bullet orders the session's steps: run the named suite alone and check the load; if it passes alone, treat the stop as load and land again with no edit (at most one such re-land); if it hangs or fails alone, make one fix of the root cause (with the reproduction noted in the closeout report) when the test is related to the change (the suite imports or tests a file in the branch diff) and the fix is small (one file, about 20 changed lines), then land again
- [x] The bullet forbids deleting, skipping, expecting-to-fail or loosening the test, or raising its time limit, as a fix; a second hang stop on the same suite, or a test that is not related or not small, means keep the branch, write a backlog item for the test per `receiving-review` Backlog admission, and report to the operator
- [x] The existing sentence in Step 3 that says a timeout with the delta green standalone is host load, so retry once, is scoped to a run with no hang stop
- [x] `scripts/OUTCOME_CONTRACT.md` lists the hang stop among the exit-1 stop reasons of `land_squash.sh`
- [x] The README load-flap note says the landing stops early when the same suite has an own-limit timeout on two runs in a row
- [x] `bash scripts/check-no-em-dash.sh touched` and the hygiene scan pass
- [x] Commit: `docs: done skill, outcome contract and README describe the hang stop`

## Disposition of migrated backlog items

The origin `docs/history/backlog/2026-12-18-flap-check-retries-hanging-test-up-to-45-minutes.md` is served by this plan and deleted in the archive commit. One follow-up row was filed from the code review: `docs/history/backlog/2026-12-18-land-squash-tee-blocks-on-orphan-holding-test-stdout.md` (the output copy can wait on an orphan process; reopen when a landing hangs after a suite leaves an orphan process).

## Disposition of question file

Resolution: operator. The operator answered "1 is ok, but can we also make the same thread analyze the test and see if it can be fixed instead of just stopping?" in `docs/history/questions/answered/2026-12-18-load-flap-rule-and-hanging-test.md`. The deciding commit is the commit that landed this plan.

## Review record

Code review: `.ai-playbook/reviews/2026-12-18-landing-stop-early-on-hanging-test-code-review-r1.md` (Verdict: ready=yes). Deferred finding: orphan process holding the test output pipe. Dropped: tee write failure (theoretical), four small simplification ideas.
