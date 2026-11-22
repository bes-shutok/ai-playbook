---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Plan validation base-pin wording plus optional flag on own em-dash gate; no other-project witness
where: scripts/check-no-em-dash.sh
added: 2026-11-21
---
# Backlog: the em-dash added-lines scan pins --base main and main drift reverse-adds deleted lines into the scan

- **Skill/step:** `scripts/check-no-em-dash.sh` (added-lines base resolution); the covering plan's Validation Commands battery line `bash scripts/check-no-em-dash.sh added-lines --base main`

## Observed versus expected

Observed: the covering plan's validation battery scans `--base main`; main advances between authoring and execution, so the two-dot diff's added-line set includes main-side deletions run in reverse, and the scan's cost and false-positive surface grow with main-side churn unrelated to the run. Expected: the scan's base binds to the run's own recorded branch point, so the added-lines set is exactly the run's authored delta.

## Suggested direction

At execution of the covering plan, pin the battery's em-dash line to the run's recorded branch point (`6ac6ad0d2` for this run, or the executor's own recorded base) instead of the moving `main` ref, mirroring the sibling plan's fold of the identical pattern; optionally give `check-no-em-dash.sh` a recorded-base placeholder convention so plan batteries stop pinning moving refs.

## Machinery admission

No new gate: this is a base-pin wording fix at execution plus an optional script flag. The gate's blocking semantics are unchanged; review date none needed (the sibling fold is the priced precedent).
