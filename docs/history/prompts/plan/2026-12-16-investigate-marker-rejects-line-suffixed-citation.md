## investigate-marker-rejects-line-suffixed-citation

Added: 2026-12-16

Terms:

- Evidence-basis marker: the citation at the end of a rejected-alternative line. The entry checker accepts it as evidence.
- Line suffix: the `:11` or `:11-14` tail that follows a file path in a citation.

Work-type verdict: plan-worthy. A fired trigger (T1) forces the plan lane. The ad-hoc test is not applied.

Origins:

- `docs/history/backlog/2026-12-16-investigate-marker-rejects-line-suffixed-citation.md`

Roster note: single-origin group. The Stage 0 survey found no other open row about the checker's marker. The witness is the first write of this session's entries, which failed on a citation with a line number.

Cause check:

1. Seen: 3 on `scripts/check_investigate_entries.py` (the `cause_check.py seen` count, origin row excluded), so T1 is yes. Some matches are rows about other checker behavior. The count is not a count of this defect alone.
2. Why chain: symptom, a valid citation that ends in a line number fails the checker. Mechanism, the span test in `_span_names_file_evidence` sees the path with its `:11` tail. That text neither ends in `.md` nor names a file. Why this class recurs: the checker strips citation punctuation but not the line suffix that authors often add.
3. Level: mechanism. The span test is the missing link.
4. Self-made: partly. The checker's own test built the failure. The fix adds no machinery.
5. Delete option: remove the path marker. Rejected below, because the marker is the checker's evidence floor.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix adds no machinery. T3 is no because the fix sits at the span test that causes the failure. T4 is no because the edit stays in one script and its test file.

Resolution: lean

Cause evidence: `scripts/check_investigate_entries.py` (`_span_names_file_evidence` and `_has_path_marker`) and `scripts/test_check_investigate_entries.py` (the existing checker tests).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. In `scripts/check_investigate_entries.py`, strip a trailing line suffix (`:<digits>` or `:<digits>-<digits>`) from the matched span before the `.md` test and the file test. Add two cases to `scripts/test_check_investigate_entries.py`. One case: a disposition that ends in `path.md:11` passes. The other case: a path with a colon and no digits does not gain a pass. Net non-test line change is zero or less.

Rules for the wording:

- Change only the span handling in the checker and add the two test cases.
- Add no new checker, flag, or marker type.
- Probe before the plan states a fact: run the checker at the base branch tip on a disposition that ends in `agents/skills/plans/task-design.md:11`. Confirm it fails.

Rejected alternatives:
- Delete the path marker: rejected. It is the checker's evidence floor, and removing it lets any text pass. Evidence: scripts/check_investigate_entries.py
- Accept any text at the line end: rejected. It removes the evidence check for every entry. Evidence: docs/history/backlog/2026-12-16-investigate-marker-rejects-line-suffixed-citation.md
- Tell authors to drop line numbers from citations: rejected. It moves a checker defect into every author's habit, and the checker would still fail on a valid cite. Evidence: docs/history/backlog/2026-12-16-investigate-marker-rejects-line-suffixed-citation.md
