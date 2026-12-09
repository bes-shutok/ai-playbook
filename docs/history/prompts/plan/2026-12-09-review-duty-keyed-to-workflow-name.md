## review-duty-keyed-to-workflow-name

Added: 2026-12-09

Terms:

- Review duty: a sentence that orders a review step at a named moment.
- Direct implementation: a same-session "implement X" request that runs outside execute-plan and outside any review-fix flow.
- Focused panel: the review panel the panel-selection policy picks for the changed files, run over the final diff.
- Fix-risk triage: the receiving-review procedure that classifies each finding and decides fix or drop before more fixes are folded.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) fails this unit on its single-surface clause: the two rows span `docs/AGENTS.md`, `agents/skills/receiving-review/SKILL.md`, and `agents/skills/review-loop/SKILL.md`. It also fails the "no open design choice" clause, because the trigger threshold and the owning surface are open, and the fix touches duty sentences, which the test counts as machinery. A fired trigger independently forces the plan lane, since a fired trigger never produces an exec-lane entry.

Origins:

- `docs/history/backlog/2026-12-09-no-focused-panel-before-reporting-direct-implementation.md`
- `docs/history/backlog/2026-12-09-review-loop-fix-reflection-not-required.md`

Roster note: this entry covers two rows of a four-row group as one unit. The shared defect class is a review duty whose trigger is a workflow name (a review-fix flow, a regeneration event) instead of a property of the change or the finding. The other two group rows are `docs/history/backlog/2026-12-09-em-dash-gate-invocation-undocumented.md` and `docs/history/backlog/2026-12-09-review-catalog-lacks-hook-fail-open-patterns.md`, each with its own entry. A parallel session reading either origin row should treat it as claimed by this entry.

Cause check:

1. Seen: 12 on `docs/AGENTS.md`, 14 on `agents/skills/receiving-review/SKILL.md`, 3 on `agents/skills/review-loop/SKILL.md` (the `cause_check.py seen` count with the origin rows excluded), so T1 is yes. Related earlier fixes: the interactive-mandate bullet at `AGENTS.md` line 92 (landed 2026-11-21, plan `docs/history/plans/completed/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md`) and the Focused panel pass handoff in `agents/skills/receiving-review/SKILL.md` (commit `00864c792`).
2. Why chain: symptom, a direct implementation was reported done with no panel and a review-loop first fix round had no reflection on fix harm or design root cause; the user had to ask each time. Mechanism, the panel duty fires only in review-fix flows, execute-plan Phase 3, and for operative text in this repository (`AGENTS.md` line 92 names "machinery or operative text"), and the fix-risk triage fires only on regeneration (`agents/skills/review-loop/SKILL.md` rule 3). Why this class recurs: each earlier fix named the workflow where the gap was witnessed, so the next workflow stays uncovered.
3. Level: cause for the trigger keying. A one-off sentence per workflow would be a symptom fix.
4. Self-made: yes, the harness wrote each narrow trigger. The fix re-keys existing sentences and adds none.
5. Delete option: drop the panel and triage duties. Rejected below; both carry witnessed protective value.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix re-keys existing duty sentences. T4 is no because the surfaces are those the two rows name.

Resolution: lean

Cause evidence: `AGENTS.md` line 92 (workflow and path scope of the panel mandate), `agents/skills/review-loop/SKILL.md` rule 3 (regeneration-only trigger), and `agents/skills/receiving-review/SKILL.md` line 179 (Focused panel pass, review-fix flows only).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with two small tasks that re-key existing duties and add no new bullet, step, field, gate, or record. Task one: widen the panel trigger in the cross-project `docs/AGENTS.md` (amend the Verify goals bullet or the Skill maintenance summary sentence, whichever the plan finds fits) so a non-trivial direct implementation gets a focused panel over its final diff before it is reported done, without the user asking. Reuse the blast-radius test from `AGENTS.md` line 92 by pointer. Trivial wording, typo, and formatting fixes stay outside. Do not invent a second threshold. Task two: run the existing fix-risk triage classification on every fix round of `agents/skills/review-loop/SKILL.md`, not only after regenerated findings, by amending rule 3 and the step 3 row in place. Record the result as one line per finding in the existing `## Fixes applied (r<N>)` section. Map "not fixed, by design" onto the existing drop outcome `not important now` and say so in one clause. Hold net harness lines at zero or less by rewording or trimming adjacent text in the same files. Fallback when the plan cannot hold that: bind the standing policy file `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` instead of asking. Carry these admission fields. Witness: a consumer-project session recorded in the two origin rows (a project other than this repository). Expected catch frequency: every non-trivial direct implementation and every review-loop fix round. False-positive cost: one focused panel on a mid-size change, and one line per finding. Review date: 2027-03-09. The plan cites this entry as design input in prose and the two origin rows as scope of record.

Rejected alternatives:
- A new standalone always-on hard rule bullet for the panel duty: rejected, it adds a duty sentence where widening the existing trigger is enough, and it would restate the panel semantics owned by agents/skills/maintenance/decisions.md
- Move the duty into the receiving-review skill by widening its Focused panel pass to direct implementations: rejected, that skill owns addressing existing review feedback, so a plain implementation request never loads it, as the origin row shows in docs/history/backlog/2026-12-09-no-focused-panel-before-reporting-direct-implementation.md
- A hook or gate that blocks a done report without a panel record: rejected, it is new machinery with one witnessed bite and no second witness under the Machinery admission protocol in AGENTS.md
- A new mandatory per-finding reflection field and step in the review-loop record: rejected, the existing triage classes and the Fixes applied section already hold the data, and the origin row prices no harm from a missing field in docs/history/backlog/2026-12-09-review-loop-fix-reflection-not-required.md
- Keep both duties as they are and let the operator ask: rejected, the origin rows record the operator asking in both sessions, and the first panel then found real defects in docs/history/backlog/2026-12-09-no-focused-panel-before-reporting-direct-implementation.md
- Remove the regeneration trigger so triage never runs unless asked: rejected, the trigger is the landed protection from a witnessed thrash class, recorded in agents/skills/receiving-review/SKILL.md

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
