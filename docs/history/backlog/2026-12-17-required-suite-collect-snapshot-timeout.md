# Required-suite collect worker snapshot timeout under saturation

Surface: scripts/run_required_test_suite.py (collect worker, process-tree snapshot)
Driving force: reliability
Added: 2026-12-17

## Cause evidence

The global-deadline plan (`docs/history/plans/2026-12-16-required-suite-global-deadline-pid-race.md`, Task 1 committed as `b1f913648`) found that under saturation the first half fails before the child test starts. The collect worker's `ps` process-tree snapshot times out at 0.075 seconds (grace 0.1), so the collect marker reports `cleanup_error` and status `failed`. Witness: commit `d3c0aff04`, backlog row `docs/history/backlog/2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md`.

## Open

- Decide whether the snapshot budget should scale with the pinned grace, or the snapshot should move off the grace path.
- Decide the fate of the claim branch `exec/required-suite-global-deadline-pid-race-t1`: keep it as the hold until the runner change lands, or release it.
- Plan the runner fix through the normal authoring path; the global-deadline plan stays open until then.

## Witness: saturated direct measures (2026-12-17)

Plan `docs/history/plans/completed/2026-12-17-required-suite-collect-snapshot-budget-completed.md`, Task 2. Host has 12 cores; 1-minute load ran 78 to 330 during the passes. Each pass started 96 bounded spinners (24 outer launches, 4 inner each; the plan said about 24 loops), each ending by its own 120-second timeout. `_cleanup_worker_descendants(0.1)` ran 40 times per condition. Unedited runner, no child: 39 of 40 cleanup errors (snapshot timeout at 0.075 s; slowest call 0.21 s). Unedited runner, ready term-ignoring child: 40 of 40 cleanup errors, and the child group stayed alive after all 40 calls (slowest 0.51 s). Edited runner (`5fa37691e`), no child: 0 of 40 errors (slowest 0.82 s). Edited runner, ready term-ignoring child: 0 of 40 errors, child alive after 0 of 40 calls, slowest 2.09 s (the corrected driver run). An earlier edited-child run, taken before the driver's zombie-reap fix (so its child-alive column is not reliable), gave 3 of 40 errors, each `TimeoutExpired: ps -axo pgid=,state= timed out after 1.0 seconds` at load about 312 to 315. The plan's zero-error expectation held in one edited-child run and not in the other, so the 1.0 second verification floor is exceeded under load near 315. The unedited snapshot baseline (39 of 40) is higher than the 37 of 40 recorded in the saturated-reds row. Held claim: `exec/required-suite-global-deadline-pid-race-t1` stays in place until this plan lands; the executor of `docs/history/plans/2026-12-16-required-suite-global-deadline-pid-race.md` then releases the claim and rechecks that plan's window.
