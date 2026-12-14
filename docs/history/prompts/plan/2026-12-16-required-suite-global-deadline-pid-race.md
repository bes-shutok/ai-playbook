## required-suite-global-deadline-pid-race

Added: 2026-12-16

Terms:
- Global-deadline test: `test_global_deadline_and_signal_cancellation_write_complete_partial_reports` in `scripts/test_required_test_suite.py` (line 1510). It runs the runner with a one-second suite timeout and then reads a pid file that a slow child test writes.
- Pid file: `signal-descendant.pid`, written by the child test body after it starts.

Work-type verdict: plan-worthy. The item needs a test timing change plus a repeated saturated measurement window before it can land. It is not a one-line ad-hoc fix, so it does not pass the ad-hoc eligibility test named in `agents/skills/maintenance/SKILL.md`.

Origins:
- docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
- docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md (sibling, fifth recurrence witness on the grace change)

Cause check: the test reads the pid file at line 1531 with no guard. The runner cancels the suite at the one-second deadline (line 1525). A child that has not started by then writes no pid file. The read then raises `FileNotFoundError`. Under load, interpreter start-up can exceed one second. Lean claim: the test's timing budget is too short for a loaded host. Resolution: lean. Cause evidence: scripts/test_required_test_suite.py:1512, 1519, 1525, 1531; the quiet run on 2026-12-16 (run two failed this test with FileNotFoundError).

Roster: the two origins above. The grace change itself is not part of this entry; it is WIP commit 38ed216dc on the exec branch.

Prompt:
Plan a change to the global-deadline test only. Do not edit `scripts/run_required_test_suite.py`. Candidate fixes, in the plan's own words: (a) raise the test's `--suite-timeout` from 1 to a value that still stays below its per-script timeout of 5, so the child starts before the deadline; the plan must check that the test still proves the deadline cancels the child; (b) wait for the start marker with a bounded poll before the runner is cancelled. Pick one, state the assertion that proves the deadline still works, and set a saturated-window acceptance: five clean runs at host load above 60 with the edited test. Record the measured load beside each run.

Rejected alternatives:
- Skip the pid check when the file is missing. Rejected: it hides the cancellation proof the test exists to pin. Evidence: lines 1531-1532 assert the process group is reaped, in scripts/test_required_test_suite.py
- Change the runner's deadline handling. Rejected: the runner file is out of scope for the grace plan. Evidence: docs/history/plans/2026-12-15-self-test-inner-runner-cleanup-grace-under-load.md
- Raise the grace only. Rejected: the grace change does not fix this test. Evidence: ten saturated runs on 2026-12-16 failed it at grace 0.1 and at grace 1, see docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md
