---
worth: later
reason: two verification ps calls in the worker cleanup wrap a grace-derived term inside max(floor, min(...)). The inner term is always below the 1.0 second floor, so the expression always resolves to the floor. The dead arithmetic hides that the timeout is a constant. Found in review round 1 of the process-listing floor plan; non-blocking, behavior is correct.
where: scripts/run_required_test_suite.py
added: 2026-12-17
seen: 1
level: symptom
driving_force: simplicity
---

# Worker cleanup verification timeouts hide a constant behind dead min and max

## Observed versus expected

Observed: `scripts/run_required_test_suite.py` line 1079 passes `timeout=max(WORKER_PROCESS_LISTING_FLOOR, min(0.2, max(0.01, remaining)))` to the deadline-loop verification, and line 1087 passes `timeout=max(WORKER_PROCESS_LISTING_FLOOR, min(verify_reserve, max(0.01, deadline - time.monotonic())))` to the post-loop verification. `min(0.2, ...)` is at most 0.2, and `verify_reserve` is at most 0.15. Both are below the 1.0 second floor, so each call always gets exactly the floor. The `remaining`, `verify_reserve`, and `min` arithmetic inside those two calls has no effect.

Expected: the code states the constant directly, or the comment says that verification calls are intentionally not bound by the grace deadline.

The test helper `spawn_term_ignoring_child` (`scripts/test_required_test_suite.py` line 1731) also repeats an inline SIGTERM-ignoring spawn pattern that appears at other sites in the same file. The helper has one caller.

## Why it keeps happening

The floor plan (`docs/history/plans/completed/2026-12-17-required-suite-collect-snapshot-budget-completed.md`) gives the constant as the design. The grace-derived expression was kept as a leftover. Review round 1 (design-simplicity and correctness lenses, same site) flagged it as Low. Changing it is a code change, so it needs a fresh review round. The behavior does not change, so the round was not spent on it.

## Trigger to revisit

The next edit to these two calls, or a review round that already changes `scripts/run_required_test_suite.py` for another reason. Replace the expression with `timeout=WORKER_PROCESS_LISTING_FLOOR` at both sites, keep `max` only at the final verification call (line 1100), and inline the helper or leave it as the preferred spawn.
