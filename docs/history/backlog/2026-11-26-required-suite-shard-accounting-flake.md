---
worth: yes
reason: the required-suite runner fails nondeterministically under host load on identical bytes, intermittently burning the landing helper's single retry; a load-correlation guard or official retry semantics settles it
where: scripts/run_required_test_suite.py
added: 2026-11-26
seen: 6
level: mechanism
---

## Problem

The required-suite runner (scripts/run_required_test_suite.py) fails nondeterministically under host load, suite-independently: three distinct suites across three runs on identical bytes, each green standalone, each failing only as a shard inside the runner.

## Evidence

- test_required_test_suite.py: 3 failures under a ~50s queue wait at workers 8 in-runner; green standalone 52/52.
- test_review_agent_doors.py: shard classified `accounting_error` in-runner; green standalone 16/16.
- test_maintenance_d17_continuation_scenarios.py: shard `accounting_error` (f=0/e=0/sk=0, subtest-sharding artifact) in the 2026-11-24 run-placement execution's first gate-6 attempt; green standalone twice (13 passed + subtests); the bounded full-suite retry passed 1383/1383.
- Two fresh runs from the 2026-11-26 run-placement branch head failed on different suites with unchanged bytes; the docs-only diff was proven content-clean by the standalone greens.
- 2026-11-28 (plan-authoring landing): the runner reported `status: failed` with `failures: 0` and `errors: 0` across 1357 executed tests; the only non-passing suite was scripts/test_land_squash.py with shard `outcome: timeout` at the 60 second per-script budget (collected 0 of 27 discovered, queue wait 11.6 seconds, 8 workers); green standalone on the branch (27 passed, 27.0 seconds) and on main (27 passed, 26.6 seconds); the clean-scratch full-suite retry passed 1384 of 1384 and landed. First timeout-shaped witness; the earlier two were accounting-error classifications.
- 2026-11-28 (withdrawn-question landing, attempt at 13:53, load 6.6/6.2): the runner reported `status: failed` across 1384 executed tests at a load window that had passed an hour earlier; the per-suite report was lost with the landing helper's cleaned worktree, so only the top line survives; the branch was cleared by a solo full-suite run the same hour whose only failure was the land_squash timeout below, plus that suite's standalone green (27 passed, 24.77 seconds).
- 2026-11-28 (same landing, solo diagnostic at 14:00): scripts/test_land_squash.py shard `outcome: timeout` again, this time in a calm-ish solo run (collected 0 of 27, rc -15, queue wait 0.46 seconds, wall 58.05 seconds at the 60 second budget); standalone green on the branch (27 passed, 24.77 seconds) and the morning's full-suite pass on the same content. Second timeout-shaped witness for this suite; the flapper is not pinned to one suite or one load level.
- 2026-11-28 (same landing, 14:33, calm window 4.75/6.05 after a 31-minute load-gated wait): scripts/test_profile_skill_gate_consult.py shard `outcome: accounting_error` (rc 1) carried a real unittest error (`errors: 1` on PerConsultTimeoutTests.test_hanging_consult_is_killed_and_labeled_timed_out, counts exact, `FAILED (errors=1)` in the output tail) among 15 passing sibling shards; suite-level failures 1, errors 1 across 1403 executed tests; the suite passed standalone on the branch and on main (67 tests plus 6 subtests each, 14.27 and 14.14 seconds). First witness where the accounting-error label wraps a real failure; the diagnosis needed the shard's `output_tail`. Filed as its own row for the label defect: docs/history/backlog/2026-11-28-required-suite-shard-label-wraps-real-failures.md.

## Consequence

The done-gate and landing test command intermittently fails on shards unrelated to the landed diff, burning scripts/land_squash.sh's single retry (or, at the done gate, keeping branches standing on spurious failures) whenever the host is loaded - cost recovered today only by an ad-hoc bounded retry whose sanction lives in run logs, not in the gate's semantics.

## Suggested fix (options)

- In-runner retry: one retry for a shard classified `accounting_error` with f=0/e=0 and all exactness flags true (the no-failure, no-error, exactness-intact signature of a sharding artifact rather than a content failure), recorded explicitly in the JSON report so the retry is visible, never silent.
- Or name the current ad-hoc protocol as the gate's official semantics: standalone-green-then-full-retry, written into the runner's contract so the bounded retry is sanctioned behavior rather than an undocumented recovery.

## Source reference

Code review record .ai-playbook/reviews/2026-11-26-run-placement-must-honor-project-policy-code-review-r1.md, round r1, finding F12 (not-related, pre-existing runner debt; the diff does not touch scripts/, so the finding rides as a row per Backlog admission). Witness detail includes the 2026-11-24 execution's task-5 gate-6 disposition and the two fresh failing runs from this branch head. capture hygiene: scan not applicable (private owning repository).

## Why it keeps happening

Why chain: the shard classifier treats any non-green shard result as a suite failure, but under host load the sharding harness itself (queue waits, worker contention, subtest timing) produces non-green outcomes with zero real failures. Mechanism: the classification step reads the shard's outcome counts but has no load-correlation or exactness-crosscheck arm that distinguishes "the suite failed" from "the harness failed to account for passing work", so every load window re-converts harness noise into gate failures; the accounting-error class exists in the report but nothing consumes it as a retry signal.
