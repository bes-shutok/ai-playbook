## review-plan-in-session-path-runtime-scope

Added: 2026-12-16

Source: `docs/history/questions/2026-12-15-review-panel-in-session-path-never-expires.md` (answered 2026-12-16, option 1).

Terms:

- In-session path: one reviewer runs all five sets of checks alone, inside its own session.
- Degraded coverage: the label a review record carries when the in-session path was used instead of five workers.
- Session-start failure: a worker launch that fails before the worker reads its task, on both the first try and the one retry.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) excludes the item on its "no open design choice" clause. The answer picks the direction and leaves open how a runtime is known to fail at session start. A fired trigger (T1) also forces the plan lane.

Origins:

- `docs/history/backlog/2026-12-15-review-plan-subagent-template-forbids-its-own-workers.md`

Roster note: single-origin group. The Stage 0 survey found no other open row on this surface.

Cause check:

1. Seen: 31 on `agents/skills/review-plan/SKILL.md` (the `cause_check.py seen` maximum, origin row excluded), so T1 is yes. The count measures path mentions on a file that many plans edit. It is not a count of this defect. The defect itself has 14 degraded plan review records from 2026-12-12 to 2026-12-15.
2. Why chain: symptom, plan reviews run on one reader and record degraded coverage. Mechanism, the last sentence of Step 2 makes the in-session path primary while any record carries degraded coverage. The records are the only input. Why this class recurs: each degraded record keeps the condition true, and the review record has no runtime field, so the sentence written for one runtime binds every runtime.
3. Level: cause. The sentence is the deepest link the repository can change.
4. Self-made: yes. The harness wrote the sentence and the records that feed it. The fix rewords the sentence and adds no machinery.
5. Delete option: remove the sentence. Rejected below, because a runtime whose launch fails at session start would pay two failed launches per panel.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix rewords one sentence and adds no step, field, or record. T4 is no because the edit stays on the two skill files named here.

Resolution: operator

Operator decision: `docs/history/questions/2026-12-15-review-panel-in-session-path-never-expires.md` (option 1, answered 2026-12-16: launch the workers wherever launching works, and keep the in-session path only where launching fails).

Cause evidence: `agents/skills/review-plan/SKILL.md:53` (the Step 2 sentence whose condition reads records). Also `agents/skills/plans/plan-quality-gate.md:42` and `agents/skills/plans/plan-quality-gate.md:47` (the template sentences that bar nested agents without naming who they bind).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task that rewords two sentences and adds no line.

Rules for the wording:

- In `agents/skills/review-plan/SKILL.md` Step 2, replace the last sentence. The new sentence says a review launches the workers first. It falls back to the in-session path, and records degraded coverage, only when a launch fails at session start on both tries. Old records never decide the path.
- In `agents/skills/plans/plan-quality-gate.md`, reword the template sentence at line 47 and the matching sentence at line 42. They must bar the workers from launching nested review agents. They must not bar the review sub-agent, which launches the panel.
- Do not add a validator, a record field, or a new step. Hold net non-test harness lines at zero or less.
- Decide inside the plan how a runtime is known to fail at session start. The fallback must not make a runtime whose launch is verified failing pay two failed launches on every panel. Read `projects/.ai-playbook/agent-runtime-layout.md` and the answered file `docs/history/questions/answered/2026-12-03-review-panel-headless-model-selection.md` before choosing. Name the choice and its evidence in the plan.

Probes before the plan states a fact: read line 53 of `agents/skills/review-plan/SKILL.md` and lines 36 to 50 of `agents/skills/plans/plan-quality-gate.md` at the base branch tip. Check the byte headroom of both files in `scripts/skill_text_budget_caps.json`. The caps are 18997 and 23847 bytes. The files were 12094 and 16739 at the entry date. Run `git grep` for "deliberate primary path" to find every copy of the sentence, and for any test that pins its text.

Admission fields: not needed. The recommended fix rewords a sentence and adds no gate, validator, ledger, or ceremony.

Rejected alternatives:
- Keep the rule as it is (option 2 of the question): rejected by the operator's answer. Evidence: docs/history/questions/2026-12-15-review-panel-in-session-path-never-expires.md
- Launch the workers only when the request asks for a full panel (option 3 of the question): rejected by the operator's answer, because a full panel would become opt-in. Evidence: docs/history/questions/2026-12-15-review-panel-in-session-path-never-expires.md
- Remove the in-session sentence (the remove arm): rejected, because a runtime whose launch fails at session start would pay two failed launches and retries on every panel. Evidence: docs/history/questions/answered/2026-12-03-review-panel-headless-model-selection.md
- Add a runtime field to the review record and read it at panel time: rejected. It is a new record field and a new reader, and the reworded sentence removes the dependence on records. Evidence: agents/skills/review-staging/SKILL.md
- A validator that refuses a plan whose last review record says degraded: rejected. It is new machinery, and it would block plans on a runtime where launching fails and the degraded label is correct. Evidence: scripts/plan_readiness.py

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
