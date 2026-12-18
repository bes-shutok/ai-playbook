## landing-suite-shard-exceeds-per-script-budget

Added: 2026-12-18

Terms:

- Required suite: the runner `scripts/run_required_test_suite.py`, run by `mise run test:required`. It is the test command the landing script runs.
- Shard: one unit the runner schedules. A pytest file is one shard. A unittest file is split into method batches.
- Budget: the suite timeout (270 seconds) and the per-script timeout (60 seconds) in the runner.

Work-type verdict: plan-worthy. The runner decides whether a landing proceeds, so it is a guard-bearing path. The ad-hoc eligibility test fails on that clause.

Origins:

- `docs/history/backlog/2026-12-18-landing-suite-shard-exceeds-per-script-budget.md`

Roster note: single-origin group. Three open runner rows have other mechanisms. They keep their own items: `docs/history/backlog/2026-12-17-required-suite-collect-snapshot-timeout.md` (collect-worker snapshot), `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md` (two self-tests under saturation), and `docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md` (one grouping self-test). The completed plan `docs/history/plans/completed/2026-11-14-required-test-suite-five-minute-residual.md` covered runner setup cost. It did not cover this file.

Cause check:

1. Seen: 2 on `scripts/run_required_test_suite.py` and 2 on `scripts/test_land_squash.py` (the `cause_check.py seen` count, origin row excluded). The runner family already has three open rows, so the family recurs. T1 is treated as yes.
2. Why chain: the symptom is a landing refused on timeout while the tests pass. The mechanism: the runner gives `scripts/test_land_squash.py` one pytest shard. That shard runs about 220 seconds inside the gate. The suite budget is 270 seconds, so little room remains for the other 72 suites. Standalone, the same file under `unittest` at load about 10 took 357.6 seconds. Why it was not caught: nothing compares a file's measured duration with the budgets. The fixture also rebuilds a git repository in every test. See `class Repo` in `scripts/test_land_squash.py`. Setup therefore repeats for each of the 75 tests.
3. Level: cause. The budget and the shard layout were set for a smaller suite.
4. Self-made: yes. The runner's shard rule and the fixture shape are both repository choices.
5. Delete option: remove the landing test file from the gate. Rejected below, because that file tests the landing itself.

Triggers: T1 yes (the count and the family in point 1). T2 no: the lean fix adds no gate or state. T3 no: the fix stays in one test file and, if needed, one runner rule. T4 no: the change is one file in the test area.

Resolution: lean

Cause evidence: `scripts/run_required_test_suite.py` (the budgets and the shard rule for pytest files) and `scripts/test_land_squash.py` (the per-test `Repo` fixture).

Lean claim: no new gate, no budget change, no new state. The change is in the test fixture, and in the runner only if the first task shows batching is needed. The claim is not yet measured. The plan's first task measures the test file before certification. See `docs/history/prompts/plan/2026-12-14-lean-claim-unmeasured-before-certification.md`.

Prompt: author a plan with three tasks.

Task 1, measure. Run `pytest scripts/test_land_squash.py --durations=15` at a recorded load. Record each test's time. Record the share spent in sleeps or lock waits. Sources: `time.sleep` in the file, and the landing script's lock polls. Record the result in the plan.

Task 2, cut the avoidable cost. Change only the fixture setup or the waits in `scripts/test_land_squash.py`. For example, build the base repository once per process and copy it per test. Keep every assertion byte-identical. Target: the file finishes in 90 seconds or less at the load Task 1 recorded.

Task 3, decide batching. Read `_scheduling_class` in `scripts/run_required_test_suite.py` to see why a pytest file gets one shard. If each test owns its temporary repository, as `Repo` does, propose a split. Split the file into method batches, as the runner does for unittest files. Record the decision and the reason.

Rules for the wording:

- Do not change `DEFAULT_SUITE_TIMEOUT` or `DEFAULT_PER_SCRIPT_TIMEOUT`.
- Do not change the landing script's behavior, its stop on test failure, or the merge lock.
- Do not remove a test.

Rejected alternatives:
- Retry the landing when the load drops. Rejected: the same shard passed at 220.6 seconds in one attempt. It timed out in another, so a retry is a coin flip. Evidence: docs/history/backlog/2026-12-18-landing-suite-shard-exceeds-per-script-budget.md
- Raise `DEFAULT_SUITE_TIMEOUT` only. Rejected: every landing waits longer, and the file stays one serial shard. Evidence: scripts/run_required_test_suite.py
- Narrow the gate for corpus-only landings to the suites that read the live corpus. Rejected for now: eleven test files reference the corpus directories, and none has been checked for live reads. Evidence: scripts/test_backlog_list.py
- Remove the test gate for corpus-only landings. Rejected: it removes the only check before a landing, and it needs the operator's decision. The landing script stops on test failure by design. Evidence: scripts/land_squash.sh
