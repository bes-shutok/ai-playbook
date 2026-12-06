---
worth: yes
reason: the quota-wall doctrine suite's two directives-history witnesses have failed at base since the D-11 suspension landing rewrote a standing record without joining SANCTIONED_LANDING_SHAS, so every full required-inventory run exits non-zero and each landing that runs the suite unscoped must re-adjudicate the same red instead of a scoped change owning its own gates
where: scripts/test_quota_wall_doctrine.py (SANCTIONED_LANDING_SHAS constant join); docs/maintenance/operator-directives.md (record D-11)
added: 2026-12-07
seen: 1
level: cause
---
# The doctrine suite's directives-history witnesses need the D-11 constant join

## Observed versus expected

The two directives-history witnesses in `scripts/test_quota_wall_doctrine.py` fail on current main. A live run on 2026-12-07 returned 2 failed, 26 passed. Both failures name record D-11 rewritten in 8d6157eb4 without a constant join. The assertion text ends: extend `SANCTIONED_LANDING_SHAS` or revert. The red predates the day. Commit 8d6157eb4 is the D-11 restore-clause suspension, an operator-decision landing. It rewrote record D-11 on main's ancestry without adding its sha to `SANCTIONED_LANDING_SHAS`. The suite's own docstring names this red as the designed signal for exactly that miss. The defect is not the suite; it is the unadjudicated landing. A later directives rewrite (`d014bd59d`, the D-19 area) landed on main without growing the red. A live run at that tip still returns the same two failures naming D-11 only. The red to adjudicate is the D-11 join.

Expected: a red naming a record a landing never wrote is the adjudication case, not a self-join. The landing owner either reverts the rewrite or completes the constant join in a corpus-directed repair. That duty lives in the done skill's landing rule and lesson 473. Neither has happened for D-11. The full required inventory cannot exit 0. Every plan or landing that runs the suite unscoped inherits the red. The red was witnessed twice on 2026-12-07. A plan's second review round ran the suite and hit the red at base. Its repair scoped its own invocation to the ladder-anchored selection and named the parked red. The third round re-derived the same red against the newer tip.

The corpus-directed repair follows the D-21 precedent. That precedent is `docs/history/plans/completed/2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale.md`, Executed yes. A lean plan extends the constant with the unjoined landing sha. That completes the lesson 473 join duty. Reverting the suspension wording stays the priced alternative. The D-11 rewrite's own operator decision (the suspension) is recorded in that landing. The join repairs the mechanical miss, not the decision.
