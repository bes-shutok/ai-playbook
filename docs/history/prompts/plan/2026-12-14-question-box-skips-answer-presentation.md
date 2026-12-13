## question-box-skips-answer-presentation

Added: 2026-12-14

Terms:

- Question box: the short question field that a host app draws, with a few buttons for the answers.
- Presentation: Stage 1 of the `answer` skill. It shows the dictionary, the full question file, and the recommendation with its reason.

Work-type verdict: plan-worthy. A fired trigger (T1) forces the plan lane. The eligibility test in the maintenance skill's Ad-hoc backlog arm bullet therefore cannot send this item to the exec lane.

Origins:

- `docs/history/backlog/2026-12-14-question-asked-in-app-box-without-answer-presentation.md`

Roster note: single-origin group. The Stage 0 survey found no open row or entry about how a question reaches the operator.

Cause check:

1. Seen: 6 on `agents/skills/answer/SKILL.md` (origin row excluded), so T1 is yes. The earlier fixes changed what a presentation holds (the recommendation block, answer recording, dispatch). None covers the moment the question is put to the operator.
2. Why chain: symptom, the operator got a bare question in a question box. Mechanism, one sentence sends a session to the `answer` skill for the presentation. It does not say that a question box counts. Why this class recurs: a host tool can ask a question without any skill loaded.
3. Level: cause, for the arm below. It edits the sentence that a session reads when it files a question. This link is inferred: the record does not show which skill text was loaded at the moment of the ask.
4. Self-made: partly. The harness wrote both sentences. The question box belongs to the host app.
5. Delete option: drop the presentation requirement. Rejected below.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix rewords one existing sentence and adds no step, check, or record.

Resolution: lean

Cause evidence: `agents/skills/root-cause/SKILL.md` lines 155 to 156 (the pointer to the presentation) and `agents/skills/answer/SKILL.md` line 12 (the run condition).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. The origin row has one witness and `worth: later`, so keep the task to one reworded sentence. In the "How to ask" paragraph of `agents/skills/root-cause/SKILL.md`, reword the last pointer. It must say to run Stage 1 of the `answer` skill before the question reaches the operator. It must also say that a host question box does not replace Stage 1. Keep the edit on the existing lines. Add no hook, gate, script, or record.

Probes before the plan states a fact: read the two cited places at the base branch tip. Check the byte headroom of `agents/skills/root-cause/SKILL.md` in `scripts/skill_text_budget_caps.json`. Run `git grep` for a test that pins the old wording.

Admission fields, because the sentence is a duty sentence. Witness: the origin row, one run of 2026-12-14. Expected catch frequency: each filed question in a host with a question box. False-positive cost: a longer chat message for a small question. Review date: 2027-03-14. The plan may defer the arm until a second witness appears.

Rejected alternatives:
- A hook that blocks a question-box call until the `answer` skill ran: rejected. It is new machinery on a single witness, and it would depend on one host's tool names. Evidence: docs/history/backlog/2026-12-14-question-asked-in-app-box-without-answer-presentation.md
- A new always-on rule in the shared instructions file: rejected. It grows a file that every task loads, for a case that only arises after a question is filed. Evidence: docs/AGENTS.md
- Reword only the run condition in the `answer` skill: rejected. A session that has not loaded that skill never reads it. Evidence: agents/skills/answer/SKILL.md
- Remove the presentation requirement (the remove arm): rejected. In the witnessed case the operator asked for the presentation by name, so it has a use. Evidence: docs/history/backlog/2026-12-14-question-asked-in-app-box-without-answer-presentation.md

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
