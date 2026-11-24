---
worth: yes
reason: the lesson-scope audit's full-corpus run became compute-bound (>30 CPU-minutes without completing) as the corpora grew, so the pre-commit duplicate gate no longer fits its lane's runtime envelope and the sanctioned skip-with-report posture is the de-facto path; the O(n^2) SequenceMatcher pair loop needs the gate's own cheap-prefilter extended (length floor already exists; an identical-heading or shared-n-gram prefilter, an incremental delta mode keyed on the run's added block, or a persisted block-similarity index), with the skip-with-report evidence shape (delta-scoped same-algorithm run) promoted from improvisation to the gate's own documented mode.
where: scripts/check_lesson_scope.py

Also touched: agents/skills/learn/step-6-instruction-updates.md (Step 6.6 corpus gates), agents/skills/done/SKILL.md (Step 2.3 lesson-scope audit mention); the pair loop is find_duplicates.
added: 2026-11-24
seen: 1
level: defect
---

Witnessed 2026-11-24 (playbook repo, the state-edit-corruption-inline-recovery-gap execution's learn tail): `python3 scripts/check_lesson_scope.py docs/maintenance/development_lessons.md projects/.ai-playbook/development_lessons.md` consumed over 30 CPU-minutes at ~98% without completing (project corpus 7407 lines / ~530 blocks, company master 9231 lines; the length-ratio prefilter passes enough mid-size blocks to leave tens of thousands of `difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()` calls on multi-KB texts). The same-algorithm delta-scoped run (the run's one added block vs the full master, the gate's own `parse_blocks` + `find_duplicates` + thresholds) completed in seconds and is the evidence the landing used under the bounded-repair skip-with-report posture (learn-tail landing of lesson 518, commit recorded in the run's manifest); the full-corpus run was left completing in the background with its result to be reported as a correction if it ever disagrees.

Admission note: gate-runtime finding inside this repository; the admission witness rule's cross-project incident requirement does not apply because this row asks for a runtime repair plus a documented incremental mode of EXISTING machinery, not net-new blocking machinery (no new gate, no new field; the promotion ask is documentation of an evidence shape already practiced).
