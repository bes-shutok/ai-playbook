---
worth: later
reason: the six new worker cleanup tests pin the process-listing floor, but four pinning gaps remain. Tests a, b, and f depend on live process state. Tests c and d do not check that the slow path ran. The bound guard covers only the snapshot phase. The post-loop and final verification floors are not pinned one by one. Found in review round 1; non-blocking because the assertions that exist still fail on the unedited runner.
where: scripts/test_required_test_suite.py
added: 2026-12-17
seen: 1
level: symptom
driving_force: reliability
---

# Worker cleanup floor tests depend on live processes and miss some call sites

## Observed versus expected

Observed, four gaps:

- Ambient state (tests at `scripts/test_required_test_suite.py` lines 1754, 1771, and 1798 approximately): tests a, b, and f call the real `_cleanup_worker_descendants` in the pytest process and forward to the real `_worker_process_groups`. Any detached process group that descends from the pytest process can be signalled, and a term-ignoring one turns a `remain live` assertion red. Test f asserts `len(calls) == 1`, which fails on a loaded host when the first real `ps` exceeds 1.0 second, because the retry then makes a second call. The failure looks like a floor regression.
- No precondition check (test c at line 1791, test d inside line 1798): `slow_ps_run` keeps `ps_calls` in a closure that the test cannot read. If the patch stops reaching the runner, test c passes without the 0.3 second path running. Test d is guarded only indirectly, by the SIGKILL return code.
- Bound guard covers one phase (test e at line 1808): it bounds the all-timeout snapshot path (about 2 seconds). No test bounds the verification phase, where a slow `ps` on the third or fourth call can add up to one floor each.
- Unpinned call sites: the three verification calls each get the floor, but only the deadline-loop call is clearly exercised. A revert of the post-loop or final call alone keeps the suite green.

Expected: the snapshot is deterministic in tests a, b, and f (return `(set(), None)` from the patched snapshot). Each slow-path test asserts that the slow `ps` ran (`ps_calls >= 1` or `>= 2`). A phase-coverage variant of the bound guard asserts a total under `grace + 3 * WORKER_PROCESS_LISTING_FLOOR`. Each verification call records its timeout and is asserted to receive at least 0.85 seconds at grace 0.1.

## Why it keeps happening

The six tests were added in the plan that introduced the floor. Review round 1 (testing and correctness lenses) found the gaps. None of them makes the suite wrong today. They lower the chance that a later edit breaks the floor and goes unnoticed, and they add a flake risk on a loaded host.

## Trigger to revisit

A red run of tests a, b, or f with no worker `ps` timeout in its record, or a change to the verification calls in `scripts/run_required_test_suite.py`. Apply the four changes above in one commit, with a fresh review round.
