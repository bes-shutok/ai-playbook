# Backlog: done setup's arrival-default foreign classification does not absorb authoring-lane transferred reviews homes

- **Filed:** 2026-11-21, learn Step 1.8 (witness: an authoring closeout's setup refused claim-or-foreign over 10,461 transferred staging docs; lesson `docs/maintenance/development_lessons.md` #166 re-witness)
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class
- **Origin class:** witnessed runner gap (the arrival-default arm landed 2026-10-24 to retire the classification flag for fresh provisioning, but an authoring-lane worktree whose reviews home was transferred in by the run's own transfer-in still refused)
- **Skill/step:** `scripts/done_run.sh` setup / `scripts/done_sweep_gates_lib.py` write-manifest classification (staging candidates: owned / foreign-by-arrival / unclaimed)
- **Cluster:** docs/history/backlog/2026-11-21-plans-phase0-round-record-naming-identity-token.md (same authoring run's closeout, different family)

## Observed versus expected

Observed: in the witnessing authoring worktree (reviews home transferred in at phase 0, before any run-start marker), the first `done_run.sh setup` refused at the manifest write: thousands of transferred staging docs classified as "neither owned nor foreign", and the run had to run the pre-lock `--emit-foreign-candidates` enumeration, exclude its own three records (a path both owned and foreign refuses), and re-run setup with `--foreign-review-from` (the recipe worked first try; the class keeps costing one setup cycle per authoring closeout - sixth corpus witness). Expected: either the arrival default absorbs the authoring-lane transferred reviews home the way it absorbs fresh-provisioned execute-plan worktrees, or the authoring transfer-in records the transferred home so setup classifies it without the hand-carried list.

## Suggested direction

Diagnose why the arrival-default arm keys only on the execute-plan fresh-provisioning shape (likely the provisioning manifest or the take-created worktree marker the authoring lane lacks) and extend the classification to the authoring transfer-in evidence; alternatively have the authoring phase-0 transfer-in write the candidates snapshot the setup consumes.

## Machinery admission

No new gate; the hand-carried recipe is the sanctioned remedy and works (three clean witnesses since 2026-11-14). The fix retires a recurring setup cycle, not a safety gap; review date none needed.
