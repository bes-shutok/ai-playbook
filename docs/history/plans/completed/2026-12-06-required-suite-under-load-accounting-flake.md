# Plan: Record the required-suite under-load shape as a distinct flap outcome

Backlog origin: docs/history/backlog/2026-11-30-required-suite-accounting-error-under-load.md, docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md
Design input: docs/history/prompts/plan/2026-12-06-required-suite-under-load-accounting-flake.md
Driving force: reliability
Surface: scripts/run_required_test_suite.py, scripts/test_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-11-30-required-suite-accounting-error-under-load.md, docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md, scripts/run_required_test_suite.py:1784-1812, scripts/run_required_test_suite.py:1844-1863, scripts/run_required_test_suite.py:2183-2208
Evidence note: the classifier spans cover the exactness derivation and outcome branch, `_is_zero_failure_flap`, and the `accounting_ok` plus suite-level outcome branch; the grouping self-test flakes once in four full-suite runs with byte-identical code per the 2026-12-04 row.
Lean claim: no machinery. The widening edits the existing classifier branch and the existing flap predicate, plus the existing self-tests. Net non-test harness lines on `scripts/run_required_test_suite.py` stay at or below zero through in-file line payments (comment tightening or condition merging) in the same file, verified by the landing lean check. No protection with a witnessed incident is removed: silent truncation and foreign-id drift keep their hard `accounting_error`.
Execution budget: 2h total, largest task 45m
Executed: yes (c18b4cb7a)

## Terms

- **Shard**: one slice of a required-suite run in its own worker process; the worker prints one JSON marker line the runner parses.
- **Exactness flags**: `collection_exact`, `execution_exact`, `counts_exact` on a shard record; intact means each is true.
- **Under-load shape**: a worker marker whose id sets diverge from the scheduled set under host load while the worker reports zero failures and zero errors and valid counts, and the executed id set is a subset of the scheduled set (missing ids only; no foreign ids; no count drift).
- **Flap**: a zero-failure transient the runner retries inside the same run (`_is_zero_failure_flap`).
- **`load_flap`**: the new distinct shard outcome value for the under-load shape; it joins the flap retry path.
- **Grouping self-test**: `test_safe_unittest_methods_are_grouped_by_class_on_full_run` (`scripts/test_required_test_suite.py:531`), which verifies the full-run class-grouping schedule and flakes under load.

## Why

Under host load the shard worker's marker output truncates or interleaves. The runner parses a divergent id set, the exactness flags read false, and the outcome records `accounting_error`. `_is_zero_failure_flap` admits only intact flags, so the under-load shape gets no retry and the landing gate stops on `accounting_error` while zero tests failed. Witnessed 2026-11-30 and 2026-12-04. Separately, the grouping self-test flakes once in four full-suite runs with byte-identical code, so the same landing gate stops on a self-test flake. Earlier surface incidents (label misclassification 2026-11-23, stale scratch 2026-11-27) are fixed; this residual class is first widened here.

## Gist & Examples

TLDR: Teach the shard classifier to retry the under-load zero-failure shape as a distinct flap outcome, and deflake the full-run grouping self-test.

**Before:** a load-diverged zero-failure shard records `accounting_error` with broken exactness flags, gets no retry, and the suite-level check fails the landing gate; the grouping self-test flakes under full-suite load.

**After:** the same shape records `load_flap`, joins the existing flap retry path, and a recovered retry reads `passed`; foreign ids and count drift still record `accounting_error`, and an unrecovered `load_flap` still keeps the suite red through the unchanged exactness requirement. The grouping self-test passes under full-suite load.

**Edge cases:** the existing classifier branches (no worker, real failures, non-ok worker, skipped, passed) keep their outcomes. A worker that reports nothing stays `accounting_error`. A `load_flap` that exhausts the retry budget stays `load_flap` in the record and keeps `accounting_ok` false at the suite level, so the gate stays honest. The grouping self-test fix lands only after the run record names its cause.

## Outcome

A landing under host load no longer stops on a zero-failure accounting shape that retries clean; the runner records the shape distinctly, retries it with the existing flap machinery, and keeps every witnessed protection.

- The under-load shape (zero failures and errors, valid counts, executed set a subset of expected) records `load_flap` and retries.
- Foreign ids, count drift, a missing worker record, and real failures keep their existing outcomes.
- The grouping self-test passes under full-suite load, with the cause named in the execution record.
- The suite-level aggregation keeps requiring intact exactness flags for a green suite.

## Standing constraints

- Keep `scripts/run_required_test_suite.py`'s verdict truth-first ordering: content failures classify before any accounting verdict.
- Keep the retry budget, backoff, pre-pause, and cancellation semantics unchanged; the widening only changes which records enter the retry path.
- Run focused suites only; never the full inventory.
- Pay for every added non-test line in `scripts/run_required_test_suite.py` in the same file in the same task.
- Cite the entry and the two origin rows as design inputs; never edit the entry or origin rows' verdict text.

## Evaluation Criteria

- **Correctness**: a synthetic under-load record (broken flags, subset executed set, zero failures) retries and recovers to `passed`; a foreign-id record and a count-drift record stay `accounting_error` with no retry; an unrecovered `load_flap` keeps the suite outcome red.
- **No protection removed**: the flap classifier's existing timeout and intact-flags branches behave exactly as before; `accounting_ok` still requires intact flags for a green suite.
- **Self-tests**: the classifier table gains the new outcome rows; the grouping self-test passes under a simulated full-suite load repeatedly (at least the runs the deflake task prescribes).
- **Lean**: the landing lean check reports net non-test harness lines at or below zero against the merge base.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- scripts/run_required_test_suite.py
- scripts/test_required_test_suite.py

## Validation Commands

```bash
REPO="$(git rev-parse --show-toplevel)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest "$REPO/scripts/test_required_test_suite.py" -q || exit 1
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file \
  "$REPO/scripts/run_required_test_suite.py" \
  "$REPO/scripts/test_required_test_suite.py" || exit 1
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files \
  scripts/run_required_test_suite.py \
  scripts/test_required_test_suite.py || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 "$REPO/scripts/skill_text_budget.py" --check || exit 1
```

The landing lean check (`scripts/land_squash.sh`) measures the net non-test harness line delta against the merge base; Task 1's payment bullet keeps it at or below zero.

### Task 1: Widen the shard flap classification to the under-load outcome

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- scripts/run_required_test_suite.py

- [x] Premise gate: before drafting the widening, reproduce or capture the witnessed under-load record shape using the captured-record protocol the 2026-11-30 row records, and classify which shape the real load produces: (a) a parseable worker marker whose executed set is a subset of the scheduled set with valid int counts, or (b) a parse-broken worker (no marker line). Only shape (a) enters the widening below. If the witnessed records are shape (b), stop the widening without a fix, record the divergence and the captured evidence in the execution record, and file a backlog row carrying that evidence for an operator-routed entry amendment; Tasks 2 and 3 still run. [class: IMPLEMENTATION_REQUIRED]
- [x] In `_shard_record`'s completed branch, classify the under-load shape as a nested refinement evaluated only where the existing accounting branch condition (`not worker.get("ok") or not exact or not executed_exact or not counts_exact`) already holds: the worker reports `ok`, zero failures and zero errors, `collected` and `executed` are valid ints, `executed_ids` is a subset of the scheduled id set, and `executed` equals `len(executed_ids)`. Record outcome `load_flap` for that shape. Foreign ids (`executed_ids` not a subset), count drift (`executed` not equal to `len(executed_ids)`), a missing worker record, a worker that does not report `ok`, and real failures keep the existing outcomes. [class: IMPLEMENTATION_REQUIRED]
- [x] Widen `_is_zero_failure_flap` to return True for outcome `load_flap` (zero failures and errors hold by construction) and update its docstring to name the newly admitted outcome. Keep the existing `timeout` and intact-flags `accounting_error` branches byte-unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Pay for the added non-test lines with in-file payments in the same task (tighten the widened branch's own comments or merge adjacent conditions in the same functions) so the file's net non-test line delta against the merge base stays at or below zero. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `fix: record required-suite under-load zero-failure shape as load_flap` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Root-cause and deflake the grouping self-test under full-suite load

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- scripts/test_required_test_suite.py

- [x] Reproduce the flake of `test_safe_unittest_methods_are_grouped_by_class_on_full_run` under the recorded witness conditions of the 2026-12-04 row (full-suite runs of roughly 50-60 seconds at host load average 17-24; the row documents observations, not a load recipe), and name the cause in the execution record (the assertion span, the load-dependent input, and why byte-identical code diverges). Attempt at least 8 runs; a run set that cannot reproduce within 8 attempts records the attempted recipes and stops the task there without a fix. [class: IMPLEMENTATION_REQUIRED]
- [ ] Fix the flake at its named cause inside the self-test or its fixture only (no runner-contract change, no coverage removal), keeping the class-grouping schedule assertion intact. Prove the deflake with at least 8 consecutive green full-file runs under the same conditions (the witnessed rate is 1 red in 4, so 8 greens is meaningful evidence); a red run in the window restarts the count and the task stops without a fix if the window cannot be reached. [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `test: deflake full-run grouping self-test under load` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Extend the runner self-tests for the widened classification

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- scripts/test_required_test_suite.py

- [x] Extend the flap-classifier table tests for the new outcome: an under-load record (broken flags, subset executed set, zero failures, worker `ok`) classifies `load_flap` and is admitted by the retry gate predicate `_is_zero_failure_flap`; a foreign-id record and a count-drift record stay `accounting_error` and are not admitted; a not-ok zero-failure worker with empty executed ids stays `accounting_error`; an unrecovered `load_flap` keeps the suite-level outcome red with `accounting_exact` false. New tests use fabricated records and patched `_run_shard_once`; the suite-red case uses `retry_budget=0` or asserts only computed delays and attempt-count lower bounds; never assert measured durations or budget-expiry attempt counts. [class: REPOSITORY_TEST]
- [x] Commit: `test: cover load_flap classification and retry admission` [class: IMPLEMENTATION_REQUIRED]
