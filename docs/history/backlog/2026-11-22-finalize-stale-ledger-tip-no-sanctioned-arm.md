# Backlog: a mid-finalize rebase defeats the deferred-squash closeout's ledger validation with no sanctioned re-bind arm, so every session improvises

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class
- **Origin class:** witnessed defect class met twice in one day with two divergent ad-hoc responses
- **Skill/step:** the done closeout's deferred-squash finalize sequence (`agents/skills/done/SKILL.md`; the closeout seal/ledger validation arm)

## Observed versus expected

Observed: two authoring closeouts on 2026-11-21 hit the same defect after a mid-finalize rebase moved main under them: the finalize's ledger/seal validation read a pre-rebase ledger tip and refused, and no documented arm existed for re-binding. The first session searched for a sanctioned re-bind arm, found none, and proceeded on the independent teardown gates as a named deviation; the second session hand-repaired by appending the post-commit-stage tip to the ledger. Two divergent responses to one defect class in one day - exactly the shape a missing recovery path takes. Expected: one sanctioned arm (re-bind the seal/ledger tip to the post-rebase bytes with the recorded digest chain, or an explicit proceed-on-independent-gates arm whose recording the deviation already demonstrates) so the response is uniform and auditable.

## Mechanism

The finalize validates its ledger tip against bytes captured before the landing; fleet concurrency makes a rebase between capture and finalize routine (five landings rebased in the window's landing band), so the refusal fires often enough to matter, and the docs' silence turns each occurrence into an improvisation with its own audit shape.

## Expected

The closeout docs name the arm: after a rebase that moved the base between the seal capture and the finalize, re-derive the ledger tip from the landed commit and record the re-bind (digests before/after) in the run record, or proceed on the independent teardown gates with the named-deviation recording as the fallback. Either choice is fine; the point is one documented answer instead of two improvisations.

## Suggested correction

Add the arm to the done skill's closeout/finalize section beside the existing lock-release and stale-ledger remedies, with the witnessed deviations as its two candidate shapes.

## Evidence

- The two witnessed closeouts and their divergent responses (named deviation with no arm found; hand ledger append), from the window's midday authoring-run mining (2026-11-21 12:04 and 12:37 closeouts).
- The concurrency context that makes the trigger routine: five landings in the 04:00-08:50 band each needed a rebase-onto-moved-main loop.

## Rejected alternatives

- Leave it to per-session judgment: rejected - that is the witnessed state, and it produced two different audit shapes for one defect class (evidence basis: this row's Observed section).
- Automatic ledger rewrite by tooling on rebase detection: rejected - machinery for what the witnessed hand repair shows is a one-line recorded append; the protocol prices duty text over new tooling (evidence basis: the repository guidelines' Machinery admission protocol section).
- Make the case an operator-gated park: rejected - the runs were otherwise complete; parking a finished closeout costs a full resume cycle to save one recorded decision (evidence basis: the window's resume-carrier costs).
