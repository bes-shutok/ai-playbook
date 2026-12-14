## plan-restates-rule-text-in-gist-examples-assumptions

Added: 2026-12-16

Terms:

- Context surface: the part of a task that names what the worker reads. Defined in `agents/skills/plans/plan-format.md`, line 105.
- Restated rule: the same rule sentence written again in a second section of the plan.

Work-type verdict: plan-worthy. A fired trigger (T1) forces the plan lane. The ad-hoc eligibility test is not applied.

Origins:

- `docs/history/backlog/2026-12-16-plan-restates-rule-text-in-gist-examples-assumptions.md`

Roster note: single-origin group. The related row `2026-12-16-plan-probes-tool-behavior-only-at-ship-when` has a different mechanism and fix surface, so it has its own entry. The witness is the carrier-payload plan. One rule change was made by hand in six places: Terms, Gist, Examples, two Assumptions, Ship when, and a new task.

Cause check:

1. Seen: 6 on `agents/skills/plans/plan-format.md` and `agents/skills/plans/task-design.md` (the `cause_check.py seen` maximum, origin row excluded), so T1 is yes. Most matches are plans that cite the files. The count is not a count of this defect.
2. Why chain: symptom, one rule was written into five sections and each copy was edited by hand. Mechanism, the plan format says "referenced, never restated" only for a task's Context surface (line 105). Gist, Examples, Assumptions, and Ship when carry no such rule. Why this class recurs: an author makes each section self-contained, so the rule text repeats.
3. Level: cause. The scope of the existing rule is the missing link.
4. Self-made: partly. The scope came from the harness. The fix rewords the same line and adds no duty sentence.
5. Delete option: remove the "referenced, never restated" sentence. Rejected below, because it is the rule that stops restatement in tasks.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix adds no machinery. T3 is no because the fix sits at the scope of the existing rule. T4 is no because the edit stays in one skill file.

Resolution: lean

Cause evidence: `agents/skills/plans/plan-format.md:105` (the rule covers task Context surfaces only) and `docs/history/backlog/2026-12-16-plan-restates-rule-text-in-gist-examples-assumptions.md` (the witness: five hand edits).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. The task edits line 105 of `agents/skills/plans/plan-format.md`. It widens "referenced, never restated" to cover Gist & Examples, Examples, Assumptions, and Ship when. Those sections then name the step and point to the one place the rule text lives. The line count stays the same.

Rules for the wording:

- Change only that one line. Net line change is zero.
- Add no checker, section, or task type.
- Probe before the plan states a fact: confirm line 105 at the base branch tip with `git show`. Confirm the origin row names the same sections.

Rejected alternatives:
- Add a lint that flags repeated rule text across sections: rejected. It is new machinery, and the witness is one plan (no witnessed incident beyond the origin row). Evidence: docs/history/backlog/2026-12-16-plan-restates-rule-text-in-gist-examples-assumptions.md
- Delete the Context surface sentence: rejected. It is the rule that stops restatement in tasks today. Evidence: agents/skills/plans/plan-format.md
- Keep the restatement and rely on review to catch it: rejected. The five edits were made by hand, so review did not stop the repeated text. Evidence: docs/history/backlog/2026-12-16-plan-restates-rule-text-in-gist-examples-assumptions.md
