# Plan: Load-aware required-suite gate

Backlog origin: none
Driving force: automation (primary) + efficiency (secondary)
Surface: scripts/run_required_test_suite.py, scripts/test_required_test_suite.py, scripts/land_squash.sh, scripts/test_land_squash.py, mise.toml, README.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-18-landing-gate-load-plans.md
Plan review record: the review series .ai-playbook/reviews/YYYY-MM-DD-plan-review-load-aware-required-suite-gate-r*.md
Execution budget: 6h total, largest task 2.5h
Executed: yes (96f99e36d)
Successors: docs/history/plans/2026-12-18-landing-skip-retest-unrelated-base.md (plan B, not written yet), then docs/history/plans/2026-12-18-corpus-only-landing-test-scope.md (plan C, not written yet)

## Terms

- Gate run: one `scripts/run_required_test_suite.py` run that `mise run test:required` starts.
- Slot: an exclusive `fcntl.flock` on one file under a machine-wide slot directory. A gate run holds one slot for its whole duration.
- Slot count N: the number of slots. Default `max(1, os.cpu_count() // 8)`; override with `AI_PLAYBOOK_TEST_SLOTS`.
- Held flag: the environment variable `AI_PLAYBOOK_TEST_SLOT_HELD=1`, set by a slot holder for its children, so a nested gate run does not wait for a slot its parent holds.
- Load flap: a finished gate run whose report status is `timeout` or `failed`, with zero test failures, zero test errors, no `inventory_drift` or `inventory_error` key, and every non-passed suite outcome in {`timeout`, `accounting_error`}. A `cancelled` run is never a load flap. The runner exits 76 for a load flap.
- Gate busy: the runner waited the full slot wait and got no slot; it prints `gate busy` and exits 75.
- In-run retry: the runner's existing zero-failure retry inside one gate run (`RETRY_BASE_DELAY_SECONDS = 5.0`, doubling, `RETRY_BUDGET_SECONDS = 600.0`), bounded by the 270 s run limit.
- Landing retry: a new retry in `scripts/land_squash.sh` that starts the whole test command again after a load flap.
- Run report: the JSON report a gate run writes. The runner names it `docs/tmp/test-reports/<UTC time>-<pid>.json` and, at run end, copies it to the old fixed path `docs/tmp/test-suite-fast-feedback-runner-report.json` (the latest copy) so existing readers keep working.
- Landing deadline: 45 minutes from the first test start in one `land_squash.sh` call; no landing retry starts after it.

## Why

On 2026-12-18 three landing attempts failed with no real test failure while the load average was 24 to 45, and each one needed the operator. Parallel gate runs make the load, and they also overwrite the one shared run report, so the cause of each failure is lost.

## Gist & Examples

TLDR: gate runs take a machine-wide slot, write their own report, and a load flap gets up to 3 landing retries with exponential backoff, for automation.

Before: two sessions land at the same time. Both gate runs start 8 workers on a loaded machine; one ends `failed` with 0 failures at 266 s, and the next run overwrites its report. The landing stops with "tests failed (before the lock)".

After: the second gate run waits for the slot (it prints `waiting for test slot`), then runs on a quieter machine. The runner's 270 s suite clock starts after the slot is held, and the mise task timeout grows to 2150 s (slot wait cap plus run), so it no longer kills a waiting run but still stops a hung one. If a run still ends as a load flap (exit 76), `land_squash.sh` prints `load flap: retry 1/3 in 37s` and starts the test command again. A real failure (a failure or error count above zero) stops at once, as today. A wait above 30 minutes stops with `gate busy` (exit 75, no retry). `land_squash.sh` reads only the exit code; it parses no output.

## Outcome

Gate runs on one machine no longer compete for CPU, and load flaps no longer need the operator.

- A landing that meets only load flaps lands without operator help, or stops after 3 retries with a clear "load flap" reason.
- Every gate run keeps its own report, so a failed landing shows its real cause.
- A real test failure still stops the landing on the first run.

Gate delta: adds one wait (the slot, max 30 minutes) and one bounded retry loop (max 3, inside a 45-minute landing deadline); removes one shared-report overwrite; net machinery +2 small mechanisms, priced against 3 operator restarts on 2026-12-18.

## Assumptions

- `fcntl.flock` locks are released by the kernel when the holder process dies; basis: POSIX flock semantics, to be pinned by a kill test in Task 1.
- The runner report's top-level `failures` and `errors` counts are exact for a finished run; basis: the `accounting_exact` field per suite in today's report.
- A nested gate run (a test that starts the runner) exists in `scripts/test_required_test_suite.py`; basis: that suite drives the runner. The held flag covers it.

- An unusable slot directory (cannot be created or locked, for example from a sandboxed session) fails open: the runner prints `slot dir unavailable, running without a slot: <reason>`, records `slot_index` null, and runs. Basis: a sandboxed agent must still be able to run the suite; the overload risk returns only for that caller, and the message makes it visible.

Decision points requiring a grill: none remain.

## Standing constraints

- Python standard library only; no new package.
- A real failure never retries, at either retry level.
- No em dash characters; ASD-STE100 prose in messages and docs.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a slot is always released when its holder exits, crashes, or is killed.
- Operability: each wait and retry prints one line with the reason and the delay.
- Safety: N=1 by default on this machine (ncpu // 8 rounds to 1).

**Done when:**
- The mise task timeout is `2150s`, and the runner rejects `AI_PLAYBOOK_TEST_SLOT_WAIT` above 1800 with exit 2.
- The slot tests pass when the parent environment has `AI_PLAYBOOK_TEST_SLOT_HELD=1` (as it has inside the real gate).
- After a gate-busy run or a runner-error run, no report exists at the old fixed path.
- With a held slot and a short wait override, `mise run test:required` ends with `gate busy` and exit 75, not a mise timeout kill.
- Two gate runs on N=1 run one after the other, proved by event order (the second run prints `waiting for test slot` before the first run ends), not by sleeps.
- A killed slot holder whose child process is still alive does not keep the slot.
- The runner exits 76 only for a load flap; a `cancelled` run, an `inventory_drift` run with zero failures, and a run with one failing test each exit with a code other than 76.
- `land_squash.sh` with a counting stub command: flap then pass lands after exactly 2 runs and 1 sleep; 4 flaps stop after exactly 4 runs and 3 sleeps; exit 75 stops after 1 run and 0 sleeps; a real failure stops after 1 run; each recorded sleep d meets 0 <= d <= min(240, 30 * 2^n) and equals the printed value.
- An end-to-end `land_squash.sh` test whose test command is the real runner on a fixture with one failing test runs the test command once.
- Each gate run writes its own report file, and the old fixed path holds a copy of the latest one.
- `mise run test:required` passes, and no new test sleeps longer than 2 s in total.

**Ship when:**
- Nothing outside this repository.

## Review Scope

**Explicit must-fix:**

**Production code:**
- `scripts/run_required_test_suite.py` (Task 1, Task 2)
- `scripts/land_squash.sh` (Task 3)
- `mise.toml` (Task 1, Task 2)
- `README.md` (Task 2)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1, Task 2)
- `scripts/test_land_squash.py` (Task 3)

**Plan-related extension:** findings causally related to this plan are in scope.

**Out of scope; reject unless plan-related:**
- Other runner scheduling (shard sizes, worker count); not part of the load problem.

## Validation Commands

```bash
mise run test:required
```

### Task 1: Machine-wide test slot in the runner

Execution budget: 2.5h. Context: Terms, this task, Standing constraints.

- [x] At runner start, before the suite clock starts, try `flock(LOCK_EX | LOCK_NB)` on slot files `0..N-1` under `AI_PLAYBOOK_TEST_SLOT_DIR` (default `~/.ai-playbook/runtime/test-slots/`). While none is free, print `waiting for test slot` once and poll every `AI_PLAYBOOK_TEST_SLOT_POLL` seconds (default 5), up to `AI_PLAYBOOK_TEST_SLOT_WAIT` (default 1800); then print `gate busy` and exit 75. Open the slot file with close-on-exec so children do not hold the lock. [class: IMPLEMENTATION_REQUIRED]
- [x] Raise the `timeout` of the `test:required` task in `mise.toml` from `295s` to `2150s` (1800 s slot wait cap plus 295 s plus margin), so a hung runner that holds the slot is still stopped. The runner rejects `AI_PLAYBOOK_TEST_SLOT_WAIT` above 1800 with exit 2. (README text: Task 2.) [class: IMPLEMENTATION_REQUIRED]
- [x] Create the slot directory with `mkdir(parents=True, exist_ok=True)` and open slot files with `O_CREAT | O_RDWR` and close-on-exec, so concurrent first runs do not race; on `OSError` follow the fail-open rule in Assumptions. A malformed `AI_PLAYBOOK_TEST_SLOTS` or wait value exits 2. [class: IMPLEMENTATION_REQUIRED]
- [x] Skip the acquire step when the held flag is set; `_child_env` adds the held flag for every child the runner starts. [class: IMPLEMENTATION_REQUIRED]
- [x] Record `slot_wait` seconds and the slot index in the run report. [class: IMPLEMENTATION_REQUIRED]
- [x] Classify the finished run: exit 76 for a load flap as defined in Terms, else today's exit codes. [class: IMPLEMENTATION_REQUIRED]
- [x] Tests: both `run_runner` helpers in `scripts/test_required_test_suite.py` pin `AI_PLAYBOOK_TEST_SLOT_DIR` to a per-test temporary directory and `AI_PLAYBOOK_TEST_SLOTS=1`, and remove `AI_PLAYBOOK_TEST_SLOT_HELD` from the child environment (only the held-flag test sets it). Update `test_mise_required_task_pins_venv_and_uses_single_bounded_command` to pin `timeout == "2150s"`. Event-ordered non-overlap of two runners; gate busy with WAIT=1 and POLL=0.1, also through `mise run test:required`; SIGKILL of a holder that has a live grandchild frees the slot; an env probe shows the held flag in a worker, and a runner started with the flag and an occupied slot does not print `waiting for test slot`; exit 76 for a zero-failure timeout and not for `cancelled`, `inventory_drift` or a failing test; a slot directory path under a regular file prints the fail-open message and the run proceeds. [class: REPOSITORY_TEST]

### Task 2: One report per gate run

Execution budget: 1h. Context: Terms, this task, Standing constraints.

- [x] The runner makes the per-run report name described in Terms when `--json-report` is the old fixed path or is omitted, adds the per-run path as a `report` field of its last JSON stdout line, right after argument validation and before any slot wait deletes the old fixed-path copy (a missing file is fine), and at run end copies the report to the old fixed path atomically (temporary file plus `os.replace`). [class: IMPLEMENTATION_REQUIRED]
- [x] At runner start, delete only `*.json` files older than 7 days in `docs/tmp/test-reports/`. [class: IMPLEMENTATION_REQUIRED]
- [x] Rewrite the README.md line 112 paragraph as one statement (this replaces the Task 1 README edit): the 270 s run clock starts after the slot is held; the mise guard is 2150 s; the slot directory must be writable; the `AI_PLAYBOOK_TEST_SLOT*` settings; exits 75 and 76; the per-run report directory and the latest-copy path. [class: IMPLEMENTATION_REQUIRED]
- [x] Tests: two runs write two different report files and the fixed path equals the later one; the fixed-path copy has the same content as the later report; the `report` field of the last stdout line names an existing file; with an old file already at the fixed path, a gate-busy run (occupied slot, WAIT=1, POLL=0.1) and a runner-error run leave no fixed-path file; the sweep with aged files (os.utime) removes only an 8-day-old report, not a 1-day-old report or a non-report file. [class: REPOSITORY_TEST]

### Task 3: Landing retry for load flaps

Execution budget: 2.5h. Context: Terms, this task, Standing constraints.

- [x] In `scripts/land_squash.sh`, branch on the test command's exit code only: 0 continues; 76 is a load flap; 75 stops with `gate busy`; any other code stops as today. [class: IMPLEMENTATION_REQUIRED]
- [x] On a load flap, before the landing deadline, wait `random(0, min(240, 30 * 2^attempt))` seconds (attempt 1, 2, 3) through `LAND_SQUASH_SLEEP_CMD` (default `sleep`), print `load flap: retry <n>/3 in <s>s`, and run the test command again; after 3 retries or past the deadline stop with `load flap after <n> retries`. `LAND_SQUASH_RETRY_BASE` overrides 30 for tests. The delay is `RANDOM % (cap + 1)` with cap = min(240, base * 2^attempt). The retry counter and the landing deadline belong to one `land_squash.sh` call and span both outer rebase attempts. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the `land_squash.sh` header comment (lines 11 to 14 and the Env list near line 48): load-flap retry, exits 75 and 76, `LAND_SQUASH_SLEEP_CMD`, `LAND_SQUASH_RETRY_BASE`. [class: IMPLEMENTATION_REQUIRED]
- [x] Tests with a counting stub test command and a recording sleep seam cover the `land_squash.sh` cases in Done when, plus a flap in attempt 1, a base move, and a flap in attempt 2 that share one counter; one end-to-end test uses the real runner on a fixture with a failing test, with `AI_PLAYBOOK_TEST_SLOT_HELD` removed from its environment and its own slot directory. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

None. The plan had no backlog origin (`Backlog origin: none`) and no rejected follow-up rulings.

## Disposition of question file

Resolution: operator. The operator answered "Yes, write them" in `docs/history/questions/answered/2026-12-18-landing-gate-load-plans.md`. The deciding commit is the commit that landed this plan (96f99e36d). Plans B and C named in that file stay in its `for:` list until they are written.

## Review record

Code review: `.ai-playbook/reviews/2026-12-18-load-aware-required-suite-gate-code-review-r1.md` (Verdict: ready=yes). Deferred findings: end-to-end exit 76 exclusion tests, a real-runner killed-holder test, a stricter flap rule for `failed` runs, a mise timeout margin test, a README note on `AI_PLAYBOOK_TEST_SLOT_HELD`, and small test hardening.
