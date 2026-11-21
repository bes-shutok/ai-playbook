# Backlog: time-bounded lane-block stand-downs arm no resume carrier, leaving the maintenance loop dark despite abundant quota

- **Filed:** 2026-11-21, interactive operator direction after the 13:41-13:48Z authoring stand-down
- **Status:** covered-pending-execution (docs/history/plans/2026-11-21-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md)
- **Workflow:** backlog
- **Priority:** high
- **Origin class:** self-serving
- **Class:** fix-class

Cluster: docs/history/backlog/2026-11-19-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md (the debt family that produced the witnessed block); docs/history/backlog/2026-11-21-log-write-sweep-span-ambient-manifest-misattribution.md (the misattribution amplifier, filed alongside); agents/skills/maintenance/quota-policy.md Step 4 (the existing quota-wall resume-carrier arm this row generalizes); docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md (the strand family this row's carrier-continuity arm shares).

## Problem

A maintenance session that stands down on a TIME-BOUNDED integrity block parks its state and ends, and nothing schedules its own resumption. The quota-wall path already arms a resume carrier at the reset (`agents/skills/maintenance/quota-policy.md` Step 4, witnessed 2026-11-06), but the sibling time-bounded block class - a decay-window age floor - has no carrier arm. The loop then stays dark until an unrelated carrier or pickup happens to run.

Witnessed: 2026-11-21 13:41-13:48Z, session sess_b42cfbcf-19fe-498a-b943-925bfca6c16b (interactive author mode, abundant 5h allowance, no parallel occupancy) stood down at the Phase 0 entry freeze on the archive-ceremony sweep refusal over peer record state; D-20 (docs/maintenance/operator-directives.md) condition (3) failed at 22 min age against the 2 h floor, so the pre-given repair was forbidden. The session parked the claim state and ended. The block self-clears at 15:24Z by pure elapsed time - a property no surface consumed: no carrier was armed for it, and the 5h window kept burning idle.

## Observed vs expected

Observed: the stand-down report records the parked-state path and the decay condition; the loop's next activity depends on an unrelated future pickup reading the parked state.
Expected: a stand-down whose blocking condition carries a known future resolution time arms a one-shot resume carrier scheduled just past that bound (D-20 age floor: floor + margin; quota wall: the reset time), the carrier prompt naming the parked-state path and the re-verified gate order, mirroring the quota-policy Step 4 shape. Explicit operator stops and non-time-bounded failures keep standing down without a carrier.

## Scope arms (fix)

1. One duty sentence at the existing time-bounded stand-down surfaces (quota-policy Step 4's neighborhood and the D-20-consuming Phase 0 landing-sweep arm): a stand-down on a condition with a known future resolution time arms exactly one one-shot resume carrier past the bound, carrying the parked-state path; non-time-bounded stops arm nothing.
2. No new gate, validator, lock, ledger, or required ceremony; the carrier uses the existing one-shot scheduling primitive and the D-17 stop classes stay byte-intact.
