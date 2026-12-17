---
worth: later
reason: the process-listing floor lets a worker cleanup run past the coordinator's cleanup reserve; a slow ps under saturation can then cut a worker at its window edge, which the coordinator records as a timeout. Accepted as a residual by the floor plan; not yet witnessed.
where: scripts/run_required_test_suite.py
added: 2026-12-17
seen: 1
level: symptom
driving_force: reliability
---

# Worker cleanup can outlast the coordinator's cleanup reserve

## Observed versus expected

Observed: after the worker process-listing floor (1.0 second per listing), a worker cleanup under slow `ps` can take up to about grace plus 5 seconds (2 seconds of snapshot calls before the grace clock, then up to 1 second per verification call past the deadline; the plan's assumption at line 78 gives about 4 seconds plus grace when the snapshot succeeds first time). The coordinator reserves only `cleanup_grace` (default 2.0 seconds) for a worker at the edge of its shard window (`scripts/run_required_test_suite.py`, the `usable = deadline - now - self.cleanup_grace` line and its consumers).

Expected: the worker cleanup's upper bound fits the coordinator's reserve, or the bound is documented where the reserve is computed.

## Why it keeps happening

The floor plan (`docs/history/plans/completed/2026-12-17-required-suite-collect-snapshot-budget-completed.md`) accepts the trade-off: the snapshot phase runs before the grace clock, and each of the deadline loop, the post-loop verification, and the final verification can run up to 1 second past the deadline. The plan's bound test covers only the all-timeout path (2 seconds, error returned). No test bounds the slow-success path.

## Second residual: snapshot failure leaves unregistered children

When both snapshot attempts fail, `_cleanup_worker_descendants` returns the error before any kill (`scripts/run_required_test_suite.py` line 1066, `if error or not groups`). Registered groups are read but not signalled in the worker. The coordinator then kills only the worker pid and the registered groups. A child that is not registered and has moved into its own process group can stay alive. The error is still reported as `cleanup_error`, so the failure is visible. Review round 1 (risk lens) flagged it as Low. The unedited runner had the same return path, so this is not new in the floor change.

## Trigger to revisit

A shard that reads as `timeout` where the worker's result was a cleanup outcome, or a worker cut mid-cleanup at the window edge in a saturated run.

The slow-success path was measured with a probe that slowed every ps call to 0.9 seconds and used the real process-tree snapshot (a probe setting, not the pinned test's stub). It measured 3.74 seconds with 4 ps calls (1 snapshot, 3 verification) for a term-ignoring child, and 1.85 seconds with 2 calls for a term-killable child. The test `test_worker_cleanup_kills_a_term_ignoring_detached_group_when_verification_ps_is_slow` now pins the verification calls' floor after a successful snapshot. It asserts at least two verification calls, because a loaded host can skip the verification loop. The open leads of this row stay open.

Measurement of 2026-12-18 (plan `2026-12-17-required-suite-collect-snapshot-exit-cleanup`): CPU busy loops of 240 seconds each, 10 seconds of settling, one snapshot call (`ps -axo pid=,ppid=,pgid=`) and one verification call (`ps -axo pgid=,state=`) every 0.2 seconds, 30 second call cap, 200 second wall per tier. The wall ended both tiers before 300 samples because calls took up to 14 seconds, so the sample floor was amended to 50 per command. The 48-loop tier ran 55 samples per command at load 43 to 208: maxima 14.04 and 13.995 seconds, 99th percentiles 14.01 and 13.99 seconds, and counts above 1.0, 2.0, 3.0 seconds of 17, 12, 9 (snapshot) and 10, 6, 5 (verification). The 96-loop tier ran 164 samples per command at load 11 to 323: maxima 10.03 and 11.06 seconds, 99th percentiles 2.21 and 5.98 seconds, and counts above 1.0, 2.0, 3.0 seconds of 17, 3, 1 (snapshot) and 15, 6, 4 (verification). Every candidate was exceeded, so by the rule the floor is 3.0 seconds (was 1.0). Residual rate: 19 of 438 sampled calls (about 4.3 percent) exceeded 3.0 seconds under saturation that is far above normal use, so a saturated red from a stalled `ps` stays possible. The worst-case worker cleanup bound is the grace plus 5 * 3.0 = grace plus 15 seconds. The coordinator reserve was not grown: a reserve at or above the first half's one-second window leaves the test child no run time (probe 2 of the plan). `cleanup_error` is still dropped in the shard records (`_shard_record`) and is named here as dropped. The lead on unregistered children when both snapshots fail stays open. The operator accepted the residual rate on 2026-12-18 (floor 3.0 kept; no reserve change). The row stays open for the unregistered-children lead.
