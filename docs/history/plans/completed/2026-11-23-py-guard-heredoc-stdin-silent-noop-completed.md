# Plan: py_guard.sh passes the caller's stdin to the wrapped command

Backlog origin: docs/history/backlog/2026-11-22-py-guard-heredoc-stdin-silent-noop.md
Driving force: code-quality + efficiency
Surface: scripts/py_guard.sh
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/py_guard.sh:141, scripts/test_py_guard.py:58
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-23-plan-review-py-guard-heredoc-stdin-silent-noop-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (9afee28e4)

## Terms

- **Guard**: `scripts/py_guard.sh`, the memory-ceiling wrapper that every agent-run Python command goes through.
- **Wrapped command**: the command after `--` that the guard starts and watches.
- **Process group**: the set of processes the guard starts the wrapped command in, so that one kill reaches the command and everything it spawns.
- **Launch line**: the guard statement that starts the wrapped command as a background job, so the wrapper can poll its memory.
- **Detach line**: the new guard statement that keeps a terminal stdin away from the wrapped command.
- **Stdin-fed script**: a Python program that the interpreter reads from standard input (`python3 -`), which is what a shell heredoc or a pipe produces.
- **Argv-fed command**: a wrapped command whose code travels on its command line, such as `python3 -c ...` or `python3 script.py`.
- **Terminal stdin**: standard input connected to a terminal.
- **Cap**: the guard's memory ceiling, 1024 MiB unless `--cap-mib` lowers or raises it.
- **Breach path**: the guard's response to a command that reaches the cap: the process group is killed, one incident line is recorded, and the guard exits 137.
- **Suite**: `scripts/test_py_guard.py`, the guard's own test file.
- **Admission note**: the header comment of `scripts/py_guard.sh` that cites the guard's witness, catch frequency, false-positive cost, and review date.
- **Machinery**: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence.
- **Meta freeze**: the `AGENTS.md` rule that new machinery needs an incident from a consumer project or an answered operator question.
- **Lean check**: the landing check in `scripts/land_squash.sh` that compares a `Resolution: lean` plan's claim with the real diff.

## Why

`scripts/py_guard.sh python3 -` with a script on standard input exits 0 and does nothing today. The launch line is a background job, and a non-interactive shell hands a background job `/dev/null` as its stdin unless a redirection says otherwise, so the interpreter reads an empty script. The guard's header and `AGENTS.md` both say heredocs run under the guard, and five sessions in one window lost edits and probes to the silent exit 0. Passing the caller's stdin on at the launch line removes the failure without adding machinery.

## Gist & Examples

TLDR: the guard's launch line hands the caller's stdin to the wrapped command, so a heredoc or piped script runs under the memory ceiling instead of exiting 0 with nothing done (code-quality + efficiency).

**Before (today):** a session runs `printf 'print("ran")\n' | scripts/py_guard.sh python3 -`. The wrapped interpreter reads an empty script from `/dev/null`, so the command prints nothing and exits 0. The same happens to a script that exits 7 (reported as 0) and to a script with a syntax error (reported as 0, with no error text), so a lost edit surfaces only when a later step fails.

**After (this plan):** the same command prints `ran`. A script that exits 7 still exits 7 through the guard, a script with a syntax error exits non-zero with the interpreter's message, and a stdin-fed script that holds more memory than the cap still goes down the breach path. Argv-fed commands that do not read standard input behave as before; one that does now sees the caller's piped or redirected stdin instead of end-of-file.

Edge cases: a wrapped command whose stdin is a terminal still sees end-of-file, because the detach line keeps the terminal away from a command that the guard moved into its own process group (such a command would otherwise be stopped by the terminal and the guard would wait forever); a caller whose stdin is already empty or closed changes nothing; a pipe held open by a writer that never ends holds the wrapped command and the guard's poll loop until the writer closes or the caller's own timeout fires, because the guard owns no wall-clock bound (its exits are child exit, cap, and storm), a pre-existing property this plan does not change; a memory spike that comes and goes between two polls can still be missed, a documented limit this plan does not touch.

## Outcome

A script fed to the guard on standard input runs under the memory guard and reports its real result.

- A stdin-fed script's output and exit code come back through the guard, including failures.
- The breach path still handles a stdin-fed script that reaches the cap, and the incident line still names the command.
- Argv-fed commands' output and exit codes behave as today; the one delta is that an argv-fed command that reads standard input now receives the caller's piped or redirected stdin instead of end-of-file, and a terminal stdin still yields end-of-file.

Gate delta: none; no gate, refusal class, fence, protocol layer, schema field, or task condition that pauses dispatch or later work is added, changed, or removed; blocking review-layer duties: none.

## Assumptions

- assume the background launch is the only thing that severs stdin; basis: with `<&0` added to the launch line a scratch copy of the guard ran a stdin-fed script and propagated exit 7 and a syntax error, while today's copy returned exit 0 with no output for all three (2026-11-23 probes).
- assume the wrapper does not read stdin itself on its default path; basis: `scripts/py_guard.sh` has no stdin-reading builtin or command outside the incident-recording heredoc, whose redirection applies to that one command.
- assume a terminal stdin must stay detached; basis: with `<&0` alone and a pseudo-terminal on stdin, a wrapped command that reads stdin left the guard running past a 5 second bound, and with the detach line the command saw end-of-file and the guard returned its exit code (2026-11-23 probe).
- assume the suite never feeds stdin today, so the new checks are the first executable pin of the advertised heredoc contract; basis: `run_guard` in the suite calls `subprocess.run` without an `input` or `stdin` argument, and all 13 existing tests are argv-fed.
- assume forwarding is the selected design over the two alternatives the origin row names; basis: a loud refusal adds a check, which the meta freeze does not admit without an operator decision or a consumer-project incident, and dropping the heredoc promise from the header and `AGENTS.md` leaves the silent exit 0 in place for the documented invocation shape; forwarding is one redirection token and keeps the documented contract.
- assume the two added lines are paid inside the same file; basis: the admission note restates its witness in three comment lines (`scripts/py_guard.sh` lines 51 to 53) and keeps all four of its fields in one line. Line accounting, measured 2026-11-23 at base `a8d2bed78` (blob `456857f8b29d`): `scripts/py_guard.sh` is 285 lines and 11226 bytes; the owning gate is the lean check, blocking at a net of more than zero non-test lines; this change adds 2 lines and removes 2, so the committed residual is a net of 0 and the file stays at 285 lines. The lesson #496 superseded note adds docs lines outside the harness surfaces, which the lean check excludes from its net.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: a stdin-fed script's output and exit code come back through the guard, for a clean exit, a failing exit, and a script that does not parse.
- safety: the breach path still fires for a stdin-fed script that holds more memory than the cap.
- compatibility: the existing argv-fed tests stay green, and a terminal stdin still yields end-of-file for the wrapped command.
- lean: the net non-test line change of `scripts/py_guard.sh` is zero or less.

**Done when:**
- The suite passes with the new stdin-fed checks.
- `scripts/py_guard.sh` has no more lines than at base `a8d2bed78` (285).
- `bash scripts/check-no-em-dash.sh added-lines --base a8d2bed78 scripts/py_guard.sh scripts/test_py_guard.py` exits 0 over the changed files (the lesson note is fenced verbatim in Task 1, so the lessons corpus needs no sweep).
- `bash scripts/scan-public-hygiene.sh` exits 0.

**Ship when:** none (local repository change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/py_guard.sh` (Task 1); in scope: the launch block (its comment, the detach line, the launch line) and the admission note. All other lines in this file are frozen; reject any review finding that touches them.

**Tests:**
- `scripts/test_py_guard.py` (Task 1)

**Documentation:**
- `docs/maintenance/development_lessons.md` (Task 1); in scope: the superseded note in lesson #496. All other lessons are frozen; reject any review finding that touches them.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `AGENTS.md`; reason: its guard mandate already says the wrapper covers heredocs, which becomes true as written, so no edit is needed.
- The loud-refusal arm of the origin row; reason: it adds a check and is not the selected design (see Assumptions).

## Validation Commands

Pinned-command outcomes recorded at authoring time (rule 29 record, 2026-11-23, plan bytes at the first `wip:` checkpoint): the suite command exits 0 with 13 passed against today's guard, so it is GREEN at baseline and turns RED only against the new stdin-fed checks named in Task 1; the line-count gate exits 0 at 285 lines; `check-no-em-dash.sh touched` exit 0 and `check-no-em-dash.sh added-lines --base a8d2bed78` exit 0 over the plan bytes; `scan-public-hygiene.sh` exit 0 with `OUTCOME: pass`; `plan_readiness.py --pre-round` exit 0 with `OUTCOME: pass`.

```bash
REPO="$(git rev-parse --show-toplevel)" &&
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_py_guard.py -q ) &&
( cd "$REPO" && test "$(wc -l < scripts/py_guard.sh | tr -d ' ')" -le 285 ) &&
( cd "$REPO" && bash scripts/check-no-em-dash.sh added-lines --base a8d2bed78 scripts/py_guard.sh scripts/test_py_guard.py ) &&
( cd "$REPO" && bash scripts/scan-public-hygiene.sh )
```

The line count 285 is the `wc -l` of `scripts/py_guard.sh` at base `a8d2bed78` (blob `456857f8b29d`), measured 2026-11-23; a mismatch at execution is source drift and is re-pinned through a plan correction, never by editing the guard.

### Task 1: Forward stdin at the launch line and pin stdin-fed behavior

Context surface: the plan's Terms, this task.

Files:
- `scripts/py_guard.sh`
- `scripts/test_py_guard.py`
- `docs/maintenance/development_lessons.md`

Primary class anchors:
- `CMD` in `scripts/py_guard.sh`, the command array the launch line starts
- `run_guard` in `scripts/test_py_guard.py`, the suite's guard launcher

Test-file guidance: `projects/.ai-playbook/python_guidelines.md`. The suite's launcher passes no standard input to the guard today; every new check feeds its standard input explicitly through the launcher via an added optional stdin/input parameter (`input=""` for the empty-stdin pin, the script text for the stdin-fed checks, a standard-library `pty` slave file descriptor for the terminal pin; the repository holds no pseudo-terminal fixture precedent, so the `pty` module is the default) rather than letting a check inherit the test process's own standard input.

- [x] `run_guard` runs a stdin-fed script: given a script on the guard's standard input that prints a marker and exits 0, expects the marker on stdout and exit code 0 [class: REPOSITORY_TEST]
- [x] `run_guard` propagates a stdin-fed script's failure: given a script on standard input that writes one line to stderr and exits 7, expects exit code 7 and that stderr line [class: REPOSITORY_TEST]
- [x] `run_guard` reports a stdin-fed script that does not parse: given a script on standard input with a syntax error, expects a non-zero exit code and the interpreter's error text on stderr [class: REPOSITORY_TEST]
- [x] `run_guard` forwards piped stdin to an argv-fed command that reads it: given `python3 -c` code that prints its standard input and explicit input bytes on the guard's standard input, expects those bytes on stdout [class: REPOSITORY_TEST]
- [x] Safety witness (the cap still binds a stdin-fed script): given a script on standard input that allocates past a small cap and holds the memory for longer than one poll interval, expects the breach path: exit code 137 and an incident line naming the stdin-fed command [class: REPOSITORY_TEST]
- [x] Terminal regression pin (passes today and must keep passing; it guards the detach line): given a terminal on the guard's standard input and a wrapped command that reads standard input to end-of-file, expects the command to see end-of-file and the guard to return its exit code without waiting for input [class: REPOSITORY_TEST]
- [x] Empty-stdin regression pin (passes today and must keep passing): given `python3 -` with an empty standard input (an empty pipe, as the explicit `input=""` produces; a genuinely closed fd 0 rides the same mechanism and is documented unchanged in the edge cases), expects exit code 0 and no output, because an empty script does nothing [class: REPOSITORY_TEST]
- [x] Run → expect RED at this point: the five forwarding checks fail on today's guard (no output and exit 0 for the first three, missing bytes for the argv-fed reader, no breach for the cap witness), while the two regression pins and the 13 existing argv-fed tests pass [class: REPOSITORY_TEST]
- [x] In `scripts/py_guard.sh`, make the launch block read exactly as the fenced block below, from its first comment line through `child=$!`: the comment gains one line, the detach line is new, and the launch line gains only the `<&0` before `&`; every other character of the launch line stays byte-identical [class: IMPLEMENTATION_REQUIRED]

```bash
# Launch in a fresh process group so the group kill can never reach this
# wrapper's own ancestors. <&0 hands the caller's stdin on (a plain `&` job
# reads /dev/null); a tty stays detached, since a re-grouped tty reader stops.
[ -t 0 ] && exec </dev/null
python3 -I -c 'import os, sys
os.setpgid(0, 0)
os.execvp(sys.argv[1], sys.argv[1:])' "${CMD[@]}" <&0 &
child=$!
```

- [x] In `scripts/py_guard.sh`, pay for the two added lines: replace the three comment lines of the admission note, from `# Machinery admission (operator-directed ad-hoc landing 2026-11-21): incident` through `# cost bounded by the ack path; review 2027-02-21.`, with exactly the one line in the fenced block below; the `#` separator line above it and the empty line after it, which ends the header comment, stay [class: IMPLEMENTATION_REQUIRED]

```bash
# Admission: the backlog row above; rare catch; false positives bounded by the ack path; review 2027-02-21.
```

- [x] In `docs/maintenance/development_lessons.md`, insert exactly the fenced paragraph below as the first paragraph of lesson #496, directly after its `## 496.` heading line and before `**Principle:**`; the rest of the lesson, including both witnesses and the See also line, stays byte-identical [class: IMPLEMENTATION_REQUIRED]

```markdown
**Superseded (2026-11-23):** `scripts/py_guard.sh` now hands the caller's
stdin to the wrapped command, so a `python3 -` heredoc or pipe runs under
the guard (plan `docs/history/plans/2026-11-23-py-guard-heredoc-stdin-silent-noop.md`).
The script-file recipe below stays the recommended invocation shape and
keeps incidents diagnostic (the incident line names the argv command); the
mechanism sentences below describe the pre-fix wrapper.
```

- [x] Run → expect GREEN at this point: the suite passes in full, the 13 existing argv-fed tests and the seven new checks [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block; expect exit 0 on all four commands [class: REPOSITORY_TEST]
- [x] Commit: `fix: py_guard.sh hands the caller's stdin to the wrapped command`

## Disposition

- Executed 2026-11-24 in one task (branch exec/py-guard-heredoc-stdin-silent-noop-t1; executed-work tip 9afee28e4, recorded in the header field). RED-first TDD witnessed the five forwarding checks failing on the pre-fix guard exactly as this plan predicted, then 20 passing after the launch-line fix; the line-count pin (285) and the base blob (456857f8b29d) held unchanged through landing.
- Correction to the Edge cases sentence "a caller whose stdin is already empty or closed changes nothing": the closed-fd-0 corner diverges. Live-verified on macOS bash 3.2.57 by three review workers (run review r1, finding F1): with fd 0 closed, the `<&0` dup is a silent no-op, so the child starts with fd 0 closed; a stdin-touching argv-fed command then dies rc 1 with a bare `sys.stdin = None` AttributeError, where the pre-fix guard returned rc 0 with EOF (the async /dev/null default). The pinned `python3 -` shape and all non-reader shapes are unchanged (live-verified). The loud deterministic failure is accepted (it matches the guard's observability purpose); this section supersedes the Gist sentence above for that corner. A guard-side fallback and a regression pin were rejected: both break this plan's byte-pinned launch fence and 285-line pin for a rare corner with no consumer-project incident.
- Residual filed at execution: the suite's signal-trap pin launches the guard outside the ambient-neutralization helper (review r3 Low; row docs/history/backlog/2026-11-24-py-guard-suite-ambient-env-launch-paths.md).
- Review: run review rounds r1 (full five-worker panel, 0 blocking, 3 Lows fixed, 1 Medium dropped with this disposition as its remedy), r2 (focused, 0 blocking, 2 Lows fixed), r3 (focused final pass, 0 blocking, 1 Low backlogged); records .ai-playbook/reviews/2026-11-24-py-guard-heredoc-stdin-silent-noop-code-review-r{1,3}.md and the run's review logs; exit note -exec-r3.md.
