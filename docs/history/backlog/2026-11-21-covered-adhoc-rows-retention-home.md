# Backlog: a plan-less (ad-hoc) covered backlog row has no sanctioned terminal home; the memory-guard dossier lingers covered in the standard folder

- **Filed:** 2026-11-21, operator direction in the memory-guard review-panel session ("I think we shouldn't keep backlogs that are covered, not in the same folder anyway. If there is no other artefact to keep the history that the feature is completed we can still keep those backlogs in completed folder otherwise for ones fixed in plans we have completed plans as a leftover and shouldn't keep those backlogs at all.")
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class (record-lifecycle convention amendment + mechanical move; plan-shaped — it reconciles a landed plan's disposition with a new operator carve-out and has an open design choice on the origins gate)
- **Origin class:** witnessed defect (the memory-guard row sits `Status: covered` in `docs/history/backlog/` under a recorded retention deviation, commits d45527f21 and bd167a63a)
- **Skill/step:** the repository guidelines' commit rule for completed rows (AGENTS.md Commit & Pull Request Guidelines, the "When a change completes a backlog row" bullet); the origins gate's completed-directory posture (`scripts/check_plan_origins_closed.py`)
- **Cluster:** docs/history/backlog/2026-10-13-covered-stub-rows-pending-disposal.md (same defect class: terminal-state backlog artifacts the closing boundary leaves behind; that row owns top-level covered stubs whose plans executed, this row the plan-less carve-out and the dossier-citation home)
- **Cluster:** docs/history/backlog/2026-11-08-backlog-completed-dir-regrowth.md (same defect class; that row's landed plan made `completed/` a must-stay-empty directory — the rule this row's carve-out amends for the plan-less case)

## Observed versus expected

Observed: the retention rule set has no terminal shape for an ad-hoc-covered row whose content is cited operative history. AGENTS.md's rule says an ad-hoc landing deletes the row and that a `docs/history/backlog/completed/` twin is "a legacy state awaiting the sibling sweep, never a citation home for new records"; the executed plan `docs/history/plans/completed/2026-11-08-backlog-completed-dir-regrowth.md` (Executed: yes, 71ba50ce7) emptied `completed/` (0 files today) on the operator's 2026-10-01 direction "integrate into completed plans, do not keep completed backlog separately"; the origins gate warns on any parking there (`COMPLETED_DIR_POSTURE = "warning"`). Yet the memory-guard row is exactly the orphan case: the guard leg landed ad-hoc with no covering plan, the row itself is the incident dossier cited by operative text (AGENTS.md Runtime Safety admission line, `scripts/py_guard.sh` header, `scripts/test_py_guard.py` docstring, and the user-level AGENTS.md outside the repo), so deleting it orphans three in-repo citations, keeping it as a covered stub inflates the open census (the 2026-10-13 row's surface), and parking it in `completed/` trips the warning and the "never a citation home" clause. The row lingered under a recorded deviation ("foldable at next sweep").

Expected (operator direction 2026-11-21): a covered backlog row never stays in the standard folder. When no other artifact carries the history (an ad-hoc fix with no covering plan), the row's sanctioned terminal home is `docs/history/backlog/completed/` with citations re-pointed at it. When a covering plan exists, the completed plan is the leftover and the row is not kept at all (fold-then-delete, unchanged).

## Suggested direction

One plan with two arms. (1) Convention amendment: AGENTS.md's completed-row bullet gains the plan-less carve-out — an ad-hoc-covered row whose history no other artifact carries moves to `docs/history/backlog/completed/` in the landing change (covered flip plus the witness commit named), citations re-pointed in the same commit; the "never a citation home" clause narrows to plan-covered rows, for which the completed plan's twin remains the only citation home and fold-then-delete stands unchanged; the executed 2026-11-08 plan's "completed/ stays empty" rule is explicitly amended for the plan-less case (the supersession named in this row's entry and in the plan), and the origins gate's warning posture reconciles with the sanctioned class (design choice: warning detail text naming the sanctioned case versus a plan-less detector keyed on the row's Status lacking a covering-plan path — any gate change carries the machinery admission fields). (2) Mechanical application: move the memory-guard row to `docs/history/backlog/completed/` with the covered flip, re-point the three in-repo citations (AGENTS.md Runtime Safety admission line, `scripts/py_guard.sh` header, `scripts/test_py_guard.py` docstring) and the user-level AGENTS.md citation, and tidy Cluster pointers per the standing rule.

## Machinery admission

- Concrete incident: this row (the covered dossier lingering in the standard folder; three operative-text citations pointing at a living-path row the conventions tell sessions to delete).
- Expected catch frequency: every ad-hoc-covered row with cited history (rare; the memory-guard row is the first witnessed instance).
- False-positive cost: a sanctioned plan-less parking emits the gate's posture warning until the gate arm lands — bounded by arm 1 preceding arm 2 in the same plan.
- Sunset/review date: 2027-02-21, aligned with the memory-guard machinery review.

## Dedup probe

Searched open rows for covered stub, completed dir, retention, dossier: `2026-10-13-covered-stub-rows-pending-disposal.md` owns top-level stubs whose plans executed (quarantined 2026-10-27); `2026-11-08-backlog-completed-dir-regrowth.md` owns the completed/ regrowth channel and is covered by its executed plan. Neither owns the plan-less carve-out or the dossier-citation orphaning. No open row owns this defect.
