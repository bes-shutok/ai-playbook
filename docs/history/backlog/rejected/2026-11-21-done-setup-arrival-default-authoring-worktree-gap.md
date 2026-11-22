---
worth: no
reason: declined 2026-11-23 (stale): done_run.sh deleted in e7abdec40
where: scripts/done_run.sh
added: 2026-11-21
---
# Backlog: done setup's arrival-default foreign classification does not absorb authoring-lane transferred reviews homes

- **Skill/step:** `scripts/done_run.sh` setup / `scripts/done_sweep_gates_lib.py` write-manifest classification (staging candidates: owned / foreign-by-arrival / unclaimed)

## Observed versus expected

Observed: in the witnessing authoring worktree (reviews home transferred in at phase 0, before any run-start marker), the first `done_run.sh setup` refused at the manifest write: thousands of transferred staging docs classified as "neither owned nor foreign", and the run had to run the pre-lock `--emit-foreign-candidates` enumeration, exclude its own three records (a path both owned and foreign refuses), and re-run setup with `--foreign-review-from` (the recipe worked first try; the class keeps costing one setup cycle per authoring closeout - sixth corpus witness). Expected: either the arrival default absorbs the authoring-lane transferred reviews home the way it absorbs fresh-provisioned execute-plan worktrees, or the authoring transfer-in records the transferred home so setup classifies it without the hand-carried list.

## Suggested direction

Diagnose why the arrival-default arm keys only on the execute-plan fresh-provisioning shape (likely the provisioning manifest or the take-created worktree marker the authoring lane lacks) and extend the classification to the authoring transfer-in evidence; alternatively have the authoring phase-0 transfer-in write the candidates snapshot the setup consumes.

## Machinery admission

No new gate; the hand-carried recipe is the sanctioned remedy and works (three clean witnesses since 2026-11-14). The fix retires a recurring setup cycle, not a safety gap; review date none needed.
