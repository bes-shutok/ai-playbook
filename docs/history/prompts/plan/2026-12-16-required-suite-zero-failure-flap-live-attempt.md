## required-suite-zero-failure-flap-live-attempt

Added: 2026-12-16

Terms:
- Zero-failure-flap test: `test_zero_failure_flap_recovers_with_recorded_attempts_and_exact_accounting` in `scripts/test_required_test_suite.py` (line 1184). It fakes the first attempt as an accounting error. It then runs the second attempt for real, as a child pytest run on a one-test file.
- Live attempt: that second, real run. Its result depends on the host load at the moment it runs.
- Saturated: the host load that the replay runs created on purpose.

Work-type verdict: plan-worthy. The fix changes test assertions and needs a repeated saturated measurement window. It is not a one-line ad-hoc fix, so it does not pass the ad-hoc eligibility test named in `agents/skills/maintenance/SKILL.md`.

Origins:
- docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
- docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md (sibling; fifth recurrence witness on the grace change)

Roster: the two origins above. The global-deadline test is a separate cause and has its own entry: docs/history/prompts/plan/2026-12-16-required-suite-global-deadline-pid-race.md.

Cause check: `cause_check.py seen` reports 6 matches for the test file. They include completed plans from 2026-11-23, 2026-11-29, 2026-11-30, and 2026-12-06, each about a runner load flake. The cause-pass trigger fired. Resolution: lean. Cause evidence: the test asserts status `passed` (line 1214) and exactly two attempts (line 1220). The live attempt runs through `_run_shard_once`, and the retry logic in `scripts/run_required_test_suite.py` (attempt list at line 1906, retry budget at line 1914) records every extra attempt. In one saturated run the list held five attempts. Lean claim: the recurring reds come from pass conditions that count wall-clock behavior (attempt counts, fixed windows). The runner already guarantees exact accounting. The test should check that guarantee, not the timing.

Prompt:
Plan a change to the zero-failure-flap test only. Do not edit `scripts/run_required_test_suite.py`. The test must keep its purpose: prove that a failed first attempt is retried and that the final accounting is exact. Candidate changes, in the plan's own words: (a) return the second attempt from the same fake result as the first, so no live subprocess runs in this test; (b) assert the invariant instead of a fixed count: final outcome `passed`, attempts recorded in order, the delay of each retry equal to the computed backoff, and exact accounting. For either candidate, prove the test still goes red when the retry logic is removed, using a copy of the runner with retry disabled. Then run the file five times under saturation. Use bounded load processes only, each with its own stop rule, and save each run's per-test output to disk before recording any result. Done when five runs in a row pass and the saved outputs name the outcome of each test.

Rejected alternatives:
- Raise `per_script_timeout` for this test. Rejected: a live attempt can still exceed a fixed window under the saved-run host load (up to 87), so the window moves the failure and does not remove it. Evidence: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
- Raise `retry_budget` for this test. Rejected: a larger budget hides load-caused failures and keeps the exact-two-attempt assertion. Evidence: scripts/test_required_test_suite.py
- Skip the test or mark it load-sensitive. Rejected: it removes a required check of the retry accounting, so the gate gets weaker. Evidence: scripts/test_required_test_suite.py
- Change the runner's retry logic. Rejected for this entry: the runner is outside this test's scope and the grace plan forbids editing it. Evidence: docs/history/plans/2026-12-15-self-test-inner-runner-cleanup-grace-under-load.md
- Accept the flake. Rejected: the required suite stays red under load, so the landing gate can fail for a reason that is not a product defect. Evidence: docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
