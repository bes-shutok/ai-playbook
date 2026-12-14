## plan-probes-tool-behavior-only-at-ship-when

Added: 2026-12-16

Terms:

- Connector: the scheduled-tasks tool a plan uses to create, list, or delete a scheduled task.
- Ship when: the plan section that lists the live checks needed before the plan can close.
- Verification-first ordering: the task order in which checks run before any implementation task. The sentence that states it is in `agents/skills/plans/task-design.md` at line 11, under TDD Task Ordering.

Work-type verdict: plan-worthy. A fired trigger (T1) forces the plan lane. The ad-hoc eligibility test is not applied.

Origins:

- `docs/history/backlog/2026-12-16-plan-probes-tool-behavior-only-at-ship-when.md`

Roster note: single-origin group. The Stage 0 survey found no other open row about an unprobed plan assumption. The witness is the carrier-payload plan. Its only live check ran last, after five tasks. It refuted the fired-run path of the retirement rule.

Cause check:

1. Seen: 6 on `agents/skills/plans/task-design.md` and `agents/skills/plans/plan-format.md` (the `cause_check.py seen` maximum, origin row excluded), so T1 is yes. Most matches are plans that cite the files. The count is not a count of this defect.
2. Why chain: symptom, a rule built on a connector behavior was refuted only at its last live check. Mechanism, the verification-first sentence in task design is scoped to investigation plans. A rule plan therefore has no duty to probe first. Why this class recurs: the plan format accepts an assumption with a basis line. Ship when is the only required live evidence, so the live check lands last.
3. Level: cause. The scope words of the existing sentence are the missing link.
4. Self-made: partly. The scope words came from the harness. The fix changes those words in one existing sentence and adds no new duty, gate, or task type.
5. Delete option: remove the verification-first sentence. Rejected below, because it would drop the ordering duty that investigation plans already use.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix adds no machinery. T3 is no because the fix sits at the scope clause that is the cause link. T4 is no because the edit stays in one skill file.

Resolution: lean

Cause evidence: `agents/skills/plans/task-design.md:11` (the sentence scoped to investigation plans) and `docs/history/backlog/2026-12-16-plan-probes-tool-behavior-only-at-ship-when.md` (the witness: the live check ran after five tasks).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. The task edits one sentence at `agents/skills/plans/task-design.md` line 11. It replaces the scope words "for investigation plans" with words covering any plan whose task depends on a tool or connector behavior. The rest of the sentence stays. The line count stays the same.

Rules for the wording:

- Change only the scope words in that one sentence.
- Add no checklist, validator, task type, or new sentence.
- Do not edit `plan-format.md` in this plan.
- Probe before the plan states a fact: confirm the line 11 wording at the base branch tip with `git show`. Confirm no other sentence in `task-design.md` orders verification first.

Rejected alternatives:
- Add a required probe task to the plan format: rejected. It adds a duty sentence and a required task type, and the only witness is one plan. Evidence: docs/history/backlog/2026-12-16-plan-probes-tool-behavior-only-at-ship-when.md
- Add a validator that checks Assumptions for a probe: rejected. It is new machinery, and the witness is one plan (no witnessed incident beyond the origin row). Evidence: docs/history/backlog/2026-12-16-plan-probes-tool-behavior-only-at-ship-when.md
- Delete the verification-first sentence: rejected. It serves investigation plans now. Evidence: agents/skills/plans/task-design.md
