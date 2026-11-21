# Backlog: ad-hoc landings that archive plans leave unchecked task boxes on the archived plan, depositing silent ceremony debt that blocks foreign log-writes

- **Filed:** 2026-11-21, interactive operator direction after the 13:41-13:48Z authoring stand-down
- **Status:** covered-pending-execution (docs/history/plans/2026-11-21-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md)
- **Workflow:** backlog
- **Priority:** high
- **Origin class:** self-serving
- **Class:** fix-class

Cluster: docs/history/backlog/2026-11-19-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md (the sibling debt class: completion receipts; same gate, same surfacing shape, same remedy family - that row's plan owns the receipt leg); docs/history/backlog/2026-11-21-log-write-sweep-span-ambient-manifest-misattribution.md (why the debt refused a foreign lane).

## Problem

The archive-ceremony gate checks archived plans for both missing completion receipts AND unchecked task boxes, but the check runs only on later gated rolling-log writes - an ad-hoc landing that archives a plan carrying an unchecked task box deposits silent debt that surfaces at the NEXT foreign log-write as a lane blocker.

Witnessed: the peer archive b39a0f5e2 (2026-11-21 13:24:08Z) archived docs/history/plans/completed/2026-11-21-rolling-log-prune-receipt-accumulation-completed.md with line 176's IMPLEMENTATION_REQUIRED commit box unticked even though the box's work had landed (81e15c422, 13:23:33Z, one minute earlier); the next gated log-write (the 13:44Z freeze attempt) refused on it, standing down a foreign authoring lane despite abundant quota.

## Observed vs expected

Observed: the archiving landing verifies neither receipts nor boxes at archive time; both debt classes ride silently until a foreign log-write trips the gate.
Expected: the ad-hoc landing closeout verifies, for each archived executed plan, that no task box is left unchecked, in the same front-run pass the sibling receipt leg uses: tick the box when the work verifies from disk (the D-20 pre-given repair shape), or land the marked backfill record per the archive-correction exception - as a landing rider, so the debt never outlives the landing.

## Scope arms (fix)

1. The ad-hoc landing closeout's archive front-run extends from receipts (sibling row) to unchecked task boxes: verify per archived executed slug, repair by verified ticking or marked backfill as a landing rider.
2. The archive-ceremony check and its refusal wording stay unchanged; no gate, validator, lock, or ledger is added.
