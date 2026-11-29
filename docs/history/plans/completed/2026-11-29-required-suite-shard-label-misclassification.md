# Plan: required-suite flap retry and shard-label reorder

Backlog origins (scope of record):
- docs/history/backlog/2026-11-28-required-suite-shard-label-wraps-real-failures.md
- docs/history/backlog/2026-11-26-required-suite-shard-accounting-flake.md

Driving force: automation + code-quality
Surface: scripts/run_required_test_suite.py, scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-required-suite-zero-failure-flap-retry.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-required-suite-shard-label-misclassification-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 4.5h total, largest task 1.5h
Executed: yes

## Terms

- shard: one worker process the runner spawns for a slice of a test suite; its JSON record lands in the suite report.
- worker JSON: the result document a shard worker prints; carries collected and executed counts, failures, errors, and the ok flag.
- accounting_error: the outcome label for a shard whose accounting does not reconcile (missing worker JSON or count drift).
- suite-level zero-failure flap signature: an accounting_error with accounting flags intact and zero failures and zero errors at suite rollup, or the zero-failure arm of the stopped class; the landing's flap signature stays keyed on suite-level totals.
- unit-level zero-failure flap shape: the same shape detected on one shard record; it composes with, and never re-keys, the suite-level signature.
- per-script wall: the DEFAULT_PER_SCRIPT_TIMEOUT deadline (60.0 seconds) after which the runner kills a still-running shard.
- strict context: a runner invocation in script-update or testing shape (opt-in flag, and the campaign construction sites), where the per-script wall applies as today.
- routine context: the default gated-landing invocation shape, where the shard deadline re-bases to the run-level deadline and liveness comes from health updates instead of the wall.
- source_deadline: the per-shard deadline variable (`min(started_at + per_script_timeout, global_deadline - report_reserve)` today) feeding the shard kill, the collection worker, and the post-hoc suite timeout label; in routine context it re-bases to the run-level deadline so all three surfaces move together.
- health update: a progress emission a shard worker writes to its run-scoped liveness file each roughly 30 seconds, so liveness is pullable mid-run.
- liveness file: the run-scoped per-shard file the worker harness appends heartbeats to and the coordinator polls; its path is recorded in the JSON report. The runner's stdout contract (one final summary JSON line) is unchanged.
- health-silence bound: three missed cadence intervals (about 90 seconds without a fresh health update); the bound at which routine context stops a shard as its stopped-while-running arm.
- stopped-while-running class: the routine-context arm of the existing stopped outcome; it records the existing `timeout` outcome value so the suite rollup's stopping set and the retry detector know it unchanged.
- scaling retry: a rerun sequence for one unit whose waits grow between attempts, capped at a total budget of 10 minutes and enforced inside a run by the remaining run budget (the run-level cancel bounds the sequence); each attempt is recorded in the JSON report.

## Why

A shard record that carries a real test failure is labeled accounting_error whenever the worker exits non-zero, so the first thing a refusal diagnosis reads says harness noise where the output tail shows a content failure. A green landing also dies when a laptop-load flap slows one unit past the wall, and the runner has no way to recover a zero-failure flap itself.

## Gist & Examples

TLDR: the test runner recovers zero-failure load flaps with a bounded scaling retry and stops mislabeling real failures at shard level, because automation and code-quality want a landing that neither stalls on laptop load nor lies to a diagnosis.

Before: a shard exits non-zero with exact counts and one real failure; the record says accounting_error; the diagnosis re-reads the output tail to learn the truth. A slow unit passes 60 seconds under load; the runner kills it as timeout; the landing stops; a human reruns the whole suite and it passes.

After: the same real-failure shard record says failed. A zero-failure flap re-runs that unit inside the scaling budget (10-minute cap, in-run enforcement by the remaining run budget), with every attempt recorded outside the shards list, and the landing proceeds when the retry is green. In routine context the shard deadline re-bases to the run-level deadline, so a slow green suite rolls up passed instead of timeout; a worker that stops emitting health updates for three cadences (about 90 seconds) is stopped with the timeout outcome; a live worker past the old 60-second mark keeps running. Strict contexts (script updates, testing, and the campaign constructions) keep the wall byte-equivalent. Genuinely broken shards (missing worker JSON, count drift) keep the accounting_error label, and real failures still stop the landing.

## Outcome

The required-suite gate recovers its own load flaps and reports shard truth without human reruns.

- A real failure inside a shard classifies failed at shard level before any accounting check, so a diagnosis reads the truth first.
- A zero-failure flap recovers through the recorded scaling retry inside the same suite run, and the landing proceeds when the retry is green.
- Routine gated runs stop killing scripts that are alive and reporting health, and stop labeling slow green suites as timeout; the wall survives only in strict contexts.
- The suite-level rollup, the exactness accounting, and the stop on real failures are unchanged.

Gate delta: +1 recovery path on the gate (the zero-failure flap scaling retry with its JSON report recording), priced by the operator approval recorded in docs/history/questions/answered/2026-11-28-required-suite-zero-failure-flap-retry.md (admission witness: the operator's answer, plus the witnessed flaps of 2026-11-26 and 2026-11-28 in the origin rows); +1 prose duty on shard workers (the roughly 30-second health cadence via the worker harness in this same file; gated scripts stay untouched), same witness; -1 refusal (the routine-context per-script wall stops killing running shards and the post-hoc timeout label re-bases to the run deadline; the wall moves to strict contexts and the health-silence bound, sized to fire inside a valid run, replaces it as the wedge stop, same witness); +1 retry-record field family outside the shards list (keeps the exactness accounting untouched by construction); the shard label order correction is a fix to an existing classification arm, no new refusal class; suite rollup stopping set, exactness accounting, and real-failure stop unchanged.

## Assumptions

- assume routine gate runs stop a wedged shard on health-update silence past the health-silence bound (three missed cadences, about 90 seconds) rather than at the fixed wall; basis: the answer's health-pullability design plus the retained wedged-suite protection recorded in the retry entry's rejected alternatives, and the bound must fire inside a valid run (the run-level cancel bounds every invocation below 300 seconds).
- assume the health signal originates in the shard worker harness (the `--_worker` path in this same file): the worker appends a heartbeat to its run-scoped liveness file each roughly 30 seconds, and the coordinator polls that file for silence; gated scripts stay untouched; basis: the answer's own words ("it should produce logs or at least health updates each 30 seconds"), and a coordinator-side wall-clock timer can never express worker progress, which would void the wedge stop.
- assume the strict context is opt-in per invocation (script-update and testing shapes) and the default gated invocation is routine; basis: the answer's "Timeout should only be a thing during script updates and testing".
- assume the retry re-runs the one failed unit (shard) inside the same suite run; basis: the answered question's option-1 example (rerun that shard once, the landing proceeds if the rerun is green).
- assume the timeout arm of the flap signature covers a health-silence stop with zero failures and zero errors in routine context; basis: the silence stop records the existing timeout outcome (the stopped-while-running class is that class's routine-context arm), so the existing signature arms see it unchanged.
- assume the 10-minute retry budget cap composes with the run ceiling by in-run enforcement: the waits and reruns are bounded by the remaining run budget (the run-level cancel at global_deadline minus report_reserve, with suite_timeout capped below 300 seconds by the CLI validation); an invocation needing the full 10-minute budget raises its own run ceiling within the CLI cap; basis: the operator answer records both numbers ("total max of 10m" and "the full run gets 270 seconds") without reconciliation, and the in-run bound is the honest enforcement of the cap.

Decision points requiring a grill: none remain.

## Standing constraints

- The suite-level zero-failure flap signature stays keyed on suite-level totals; the unit-level retry predicate composes with it and never re-keys the signature (sibling composition recorded in both routed entries).
- Clear technical English per docs/AGENTS.md; no em dashes in task-prescribed text.
- The runner's stdout contract (one final summary JSON line) is unchanged; health observability rides the run-scoped liveness files.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the witnessed 2026-11-28 shape (worker JSON with exact counts, real failure, non-zero exit) classifies failed; genuinely broken shards stay accounting_error; self-test canaries cover both families and the passed-shard baseline.
- resilience: a zero-failure flap recovers through the recorded retry; the retry is bounded by the 10-minute cap and the remaining run budget, and every attempt lands in the JSON report outside the shards list.
- observability: a running shard shows liveness each roughly 30 seconds in its run-scoped liveness file, pullable mid-run without a wall-clock kill; the stdout contract is unchanged.
- safety: real failures still stop the landing; strict contexts keep the wall; the suite-level rollup and exactness accounting are unchanged, including after a green retry.

**Done when:**
- The runner self-test suite passes standalone with the new reorder, deadline re-basing, wedge-stop, health-cadence, and retry canaries.
- One full required-suite pass over the repository suites runs green on the branch in routine context at the pinned invocation shape.

**Ship when:**
- The next loaded-window landing meets the flap signature and recovers without a landing stop (operational observation; no checklist item).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- scripts/run_required_test_suite.py (Tasks 1, 2, 3, 4, 5)

**Tests:**
- scripts/test_required_test_suite.py (Tasks 1, 2, 3, 4)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- scripts/land_squash.sh and the done landing gates; reason: the plan changes the runner's internal classification and recovery, not the landing flow that consumes its exit status.
- The suite-level rollup semantics beyond keeping them unchanged; reason: the answered question keys the flap signature on suite-level totals precisely so the rollup stays honest.

## Validation Commands

Preamble (authoring-time record): the pinned pre-round checks ran green before round 1: the no-em-dash gate over the plan bytes (bash scripts/check-no-em-dash.sh added-lines --base main, exit 0), the public-hygiene scan (bash scripts/scan-public-hygiene.sh, exit 0), and the structural pre-round check (python3 scripts/plan_readiness.py --pre-round, exit 0). The pins suite is not run: its script was deleted repository-side by commit e7abdec40 and no deployed replacement exposes the pins command; recorded as known drift, not a gate.

The full required-suite pass below is this plan's own canonical-artifact exercise (the runner under change runs against the repository suites) at the landing-flow invocation shape (workers 8, explicit suite timeout inside the CLI cap); the repository's focused-never-full suite policy continues to own the project-wide final-boundary obligation separately.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 scripts/test_required_test_suite.py || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 scripts/run_required_test_suite.py --workers 8 --suite-timeout 285 || exit 1
```

### Task 1: Reorder the shard classifier's completed arm

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- scripts/run_required_test_suite.py
- scripts/test_required_test_suite.py

Primary class anchors:
- `_shard_record` in scripts/run_required_test_suite.py

- [ ] `_shard_record` delivers the failure-first classification: given a completed shard whose worker JSON carries exact counts, at least one failure or error, and a non-zero worker exit (the witnessed 2026-11-28 shape), expects outcome failed [class: IMPLEMENTATION_REQUIRED]
- [ ] `_shard_record` preserves the broken-shard labels: given a completed shard with no worker JSON, or with zero failures and count drift, expects outcome accounting_error [class: REPOSITORY_TEST]
- [ ] `_shard_record` preserves the healthy baselines: given a completed shard with exact counts, zero failures, and worker ok, expects passed or skipped as today [class: REPOSITORY_TEST]
- [ ] Run the new canaries → expect RED: the reorder is absent, so the witnessed shape reads accounting_error [class: REPOSITORY_TEST]
- [ ] Reorder the completed arm in `_shard_record` so the failures-or-errors branch precedes the ok and exactness checks, keeping the no-worker-JSON guard first [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the new canaries pass and the pre-existing self-test suite stays green, including both existing accounting_error canaries and the SIGKILL canary whose shapes the reorder preserves [class: REPOSITORY_TEST]
- [ ] Commit: `fix: classify real shard failures before accounting checks`

### Task 2: Move the per-script wall to strict contexts and re-base the routine deadlines

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- scripts/run_required_test_suite.py
- scripts/test_required_test_suite.py

Primary class anchors:
- `RequiredTestSuiteRunner` in scripts/run_required_test_suite.py

- [ ] The runner delivers the context switch: given a routine-context invocation (the default), a shard still running past DEFAULT_PER_SCRIPT_TIMEOUT with fresh health updates is not killed; given a strict-context invocation (opt-in flag, and the two campaign construction sites), the wall applies exactly as today [class: IMPLEMENTATION_REQUIRED]
- [ ] The context parameter is pinned for every caller: the constructor parameter is `timeout_context` with class-level default `routine`; the CLI flag maps onto it in `main()`; both campaign construction sites (the two direct `RequiredTestSuiteRunner(...)` constructions in `_run_matched_campaign`) pass `strict` explicitly, the campaign being a testing shape [class: IMPLEMENTATION_REQUIRED]
- [ ] The routine deadline contract is pinned: in routine context `source_deadline` re-bases to the run-level deadline (global_deadline minus report_reserve), so the shard kill deadline, the collection worker deadline, and the post-hoc suite timeout label all re-base together; strict contexts keep `source_deadline` exactly as today [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a routine-context shard whose worker writes no fresh health update past the health-silence bound (three missed cadence intervals, about 90 seconds), expects the runner stops that shard and its record carries outcome timeout (the stopped-while-running arm records the existing timeout value the rollup stopping set and the retry detector already know) [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a routine-context suite whose slow shard completes green after 70 seconds, expects the suite rolls up passed, not timeout [class: REPOSITORY_TEST]
- [ ] The cancelled-during-retry shape is pinned: given a run-level cancel that fires during a retry wait or rerun, expects the pending shard keeps the existing cancelled-record shape, the suite rolls up cancelled, the landing refuses, and the report's retry records show the attempt sequence up to the cancel [class: REPOSITORY_TEST]
- [ ] Run the new canaries → expect RED: no context switch exists, so the routine path still kills at the wall, still labels a slow green suite timeout, and no silence bound fires [class: REPOSITORY_TEST]
- [ ] Implement the context switch, the deadline re-basing, and the health-silence wedge stop; the strict path stays byte-equivalent in behavior [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the new canaries pass, and the three pre-existing per-script wall tests (the `--per-script-timeout` invocations near test_required_test_suite.py lines 915, 1021, and 1327) are updated to the strict invocation shape with their assertions unchanged; the suite-deadline test near line 1116 needs no change [class: REPOSITORY_TEST]
- [ ] Commit: `feat: bound the per-script wall to strict contexts with routine deadline re-basing`

### Task 3: Emit per-shard health updates each roughly 30 seconds

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- scripts/run_required_test_suite.py
- scripts/test_required_test_suite.py

Primary class anchors:
- `RequiredTestSuiteRunner` in scripts/run_required_test_suite.py

- [ ] The worker harness delivers the health cadence: given a routine-context shard running longer than 30 seconds, expects the shard worker (the `--_worker` path in this same file; gated scripts untouched) to append a heartbeat to its run-scoped liveness file each roughly 30-second interval, and the coordinator to poll that file, so liveness is pullable mid-run [class: IMPLEMENTATION_REQUIRED]
- [ ] The liveness file is pinned: one run-scoped per-shard file whose path the JSON report records; the runner's stdout contract (one final summary JSON line) stays unchanged [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the new canary → expect RED: no liveness file or heartbeat exists today [class: REPOSITORY_TEST]
- [ ] Implement the worker-side heartbeat emission and the coordinator-side polling (the silence signal feeds Task 2's wedge stop) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the health canary passes and the Task 1 and Task 2 canaries stay green [class: REPOSITORY_TEST]
- [ ] Commit: `feat: emit per-shard health heartbeats to run-scoped liveness files`

### Task 4: Add the zero-failure flap scaling retry

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- scripts/run_required_test_suite.py
- scripts/test_required_test_suite.py

Primary class anchors:
- `RequiredTestSuiteRunner` in scripts/run_required_test_suite.py

- [ ] The runner delivers the unit-level retry: given a unit result matching the unit-level zero-failure flap shape (an accounting_error with accounting flags intact and zero failures and zero errors, or a zero-failure timeout stop, which includes the routine-context silence stop), expects a rerun of that one unit inside the same suite run [class: IMPLEMENTATION_REQUIRED]
- [ ] The retry is bounded and scaled: given repeated shape hits, expects waits that grow between attempts, capped at a total budget of 10 minutes and enforced by the remaining run budget (the run-level cancel bounds the sequence), after which the unit keeps its failed classification [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a unit with a real failure (nonzero failures or errors), expects no retry and the landing still stops [class: REPOSITORY_TEST]
- [ ] The retry records are pinned outside the shards list: the final shard record carries an `attempts` array (one entry per attempt with the attempt number, the delay before it, and its outcome); `suite["shards"]` keeps exactly one final record per shard id in its original position; the exactness accounting sees no duplicate [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a suite that recovers through a green retry, expects `accounting_exact` true, the suite outcome passed, and the attempt records carrying attempt number, pre-attempt delay, and outcome [class: REPOSITORY_TEST]
- [ ] The pause option exists: given an invocation that sets the pre-rerun pause (about 1 minute, for suspected parallel landings), expects the pause applied before the first rerun [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the new canaries → expect RED: no retry machinery exists today [class: REPOSITORY_TEST]
- [ ] Implement the shape detection, the scaling retry, the attempt-record placement, and the pause option [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the new canaries pass and the Task 1 through Task 3 canaries stay green [class: REPOSITORY_TEST]
- [ ] Commit: `feat: retry zero-failure load flaps with a bounded scaling budget`

### Task 5: Record the report contract and run the validation battery

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- scripts/run_required_test_suite.py

Primary class anchors:
- `RequiredTestSuiteRunner` in scripts/run_required_test_suite.py

- [ ] The module docstring or report contract text records the reclassification rule and the retry fields: given the runner report contract documentation, expects the failure-first shard classification, the timeout-valued stopped-while-running arm, the liveness-file paths, and the `attempts` array record shape named [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the Validation Commands block green: the self-test suite passes standalone and one full required-suite pass over the repository suites completes in routine context at the pinned invocation shape [class: REPOSITORY_TEST]
- [ ] Commit: `docs: record the shard classification and retry contract`
