# Backlog: the em-dash added-lines scan pins --base main and main drift reverse-adds deleted lines into the scan

- **Filed:** 2026-11-21, authoring certification residual (plan `docs/history/plans/2026-11-21-known-red-baseline-stales-under-landing-traffic.md`, terminal round r3 staged finding, Low non-blocking, pattern `consistency#em-dash-base-ref-drift`, new_root)
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class
- **Origin class:** witnessed latent false-positive over-scan (review-panel verified from disk: `git merge-base HEAD main` = 6ac6ad0d2 while main's tip aa76e162f sits seventeen commits ahead, first advance 04:17:59 UTC d7a488eac; the script resolves the base as a two-dot `git diff -U0` against the named ref, so main-side deletions reverse into the added-line set, roughly ninety-eight deleted lines across ten commits; an empirical run exits 0 today, so the direction is over-scan noise, not a wrong refusal)
- **Skill/step:** `scripts/check-no-em-dash.sh` (added-lines base resolution); the covering plan's Validation Commands battery line `bash scripts/check-no-em-dash.sh added-lines --base main`
- **Cluster:** docs/history/backlog/2026-11-20-known-red-baseline-stales-under-landing-traffic.md (the covering plan's origin row); sibling precedent: the known-red-gates-consumed-baseline plan review staged the identical pattern Low non-blocking and folded it by pinning the recorded branch point

## Observed versus expected

Observed: the covering plan's validation battery scans `--base main`; main advances between authoring and execution, so the two-dot diff's added-line set includes main-side deletions run in reverse, and the scan's cost and false-positive surface grow with main-side churn unrelated to the run. Expected: the scan's base binds to the run's own recorded branch point, so the added-lines set is exactly the run's authored delta.

## Suggested direction

At execution of the covering plan, pin the battery's em-dash line to the run's recorded branch point (`6ac6ad0d2` for this run, or the executor's own recorded base) instead of the moving `main` ref, mirroring the sibling plan's fold of the identical pattern; optionally give `check-no-em-dash.sh` a recorded-base placeholder convention so plan batteries stop pinning moving refs.

## Machinery admission

No new gate: this is a base-pin wording fix at execution plus an optional script flag. The gate's blocking semantics are unchanged; review date none needed (the sibling fold is the priced precedent).
