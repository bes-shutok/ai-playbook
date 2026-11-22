---
worth: yes
reason: the execution lane's readiness gate can silently certify from a stale round when a plan's later review rounds carry the legacy run-id-infix record naming
where: scripts/plan_readiness.py
added: 2026-11-23
plan: (none yet)
---
# Backlog: plan_readiness.py record glob is blind to run-id-infix review record names

- **Skill/step:** `scripts/plan_readiness.py` `latest_review_round` (the glob `*-plan-review-<slug>-r*.md`)

## Observed versus expected

Expected: the gate resolves the plan header's authority rule ("the highest rN for this source-plan path is authoritative") over all r-rounds of the plan.

Observed (witnessed 2026-11-23, execution session exec/guard-header-int-claim-overbroad-t1 on plan guard-header-int-claim-overbroad): the glob requires the literal `-plan-review-<slug>-r` sequence, so the legacy run-id-infix names (`...-overbroad-pab355b0f-r2.md`, `-r3.md`, minted before the naming-simplification landing e7abdec40 deleted the mint producer) do not match; the gate fell back to r1 (`ready=no`) while the authoritative r3 said `ready=yes`, and the executing session had to run a fresh certification round (r4, canonical name) to pass the gate honestly.

## Suggested direction

Extend the glob (or its resolution) to tolerate an infix segment between the slug and `-r<N>` (the anchored-with-infix alternative other matchers already carry), or migrate any remaining infix-named series to canonical names; verify against the live reviews corpus so historical infix records are seen without picking up foreign plans' records.

## Origins

- Execution session exec/guard-header-int-claim-overbroad-t1 (2026-11-23).
