---
worth: yes
reason: script/state-file drift - the script's listing-derived clear can erase a live bound's witness the rearm_note skip clause protects, so the bound's repair suppression loses its witness one touch early
where: scripts/rearm_on_touch.py:433
added: 2026-11-22
plan: docs/history/plans/2026-11-30-rearm-on-touch-live-bound-skip-gap.md
---

# Backlog: rearm_on_touch.py's armed-again clear lacks the rearm_note live-bound skip the field paragraph mandates

## Observed versus expected

**Observed:** the script's armed-again bookkeeping clears `rearm_note` unconditionally whenever the listing shows the parent armed again (the `updates["rearm_note"] = None` arm beside the `parent_absent_since` clear). The state-file `rearm_note` field paragraph's clearer lead clause requires every listing-derived armed-observation clear to SKIP a note carrying a live bound's structured first line (the same defect token and parent automation id as the repair this touch would attempt, recorded within the last cadence period), so no clear can erase an active bound's witness before it ages out. The script mirrors the paragraph's three bookkeeping edits but not that skip predicate.

**Expected:** the script's clear applies the same live-bound skip: a note whose structured first line names a live bound keeps its witness, and the clear applies only to unstructured notes and aged-out bounds, matching the field paragraph's clearer enumeration the script otherwise mirrors.

## Evidence

Witnessed 2026-11-22 by a Phase 3 review lens (correctness-completeness; a below-bar observation recorded in the run's lens log and surfaced in the run's final report): the gap is pre-existing - both the script and the skip clause pre-date the witnessed diff - so the lens staged nothing. The drift is corpus-visible on every armed-again touch that follows a live bound: for example a `reactivation-patch-unverified` bound recorded by the recipe's reactivation re-arm, whose witness a later turn's script-side clear alone would erase while the operative skill text still treats the bound as live.

## Environment context

Runtime: ZCode agent session, 2026-11-22, repo checkout at the simple-concurrency model's post-landing main. The script is the repo copy; the deployed runtime copy under the user runtime dir mirrors it and inherits the same gap.
