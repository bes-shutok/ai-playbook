---
worth: yes
reason: two consecutive touches recorded parent-sync-unverified bounds because the fleet listing truncates before the oldest records, so verify-first re-arm could not decide for the whole night while the parent was in fact alive and firing
where: the ZCode runtime fleet-listing primitive (no pagination, filter, or per-record read); agents/skills/maintenance/zcode-recurring-recipe.md (verify-first re-arm)
added: 2026-12-06
seen: 2
level: cause
plan: docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---
# Parent verification needs a listing that can see the parent record

## Observed versus expected

The automation listing returns the fleet as one array, and the session display budget truncates it; the oldest records - the recurring parent among them - never render. On 2026-12-06 the 04:04:56Z touch and the 04:25:38Z touch both recorded parent-sync-unverified bounds and both suppressed the drift-sync repair, because the recipe forbids the mutation without a listing-confirmed parent and an unreadable listing is cannot-decide. The parent was alive all along (its 0800z turn wrote next_turn_at into the state file), but no listing could confirm it, and state-side evidence has no recognized path back into the verify-first duty.

Expected: the runtime exposes a per-record read, pagination, or a filter on the listing primitive (operator-side runtime ask; no in-repo code can fix this), or the recipe accepts a state-attested liveness witness - a parent turn's own state write inside one cadence period - as listing-equivalent for the verification step, with the truncation recorded in the bound.
