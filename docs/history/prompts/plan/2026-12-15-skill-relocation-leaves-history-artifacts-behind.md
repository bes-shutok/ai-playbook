## skill-relocation-leaves-history-artifacts-behind

Added: 2026-12-15

Terms:

- Relocation: moving a skill from this repository to another repository, so the skill is no longer served here.
- Keyed artifact: a file that names the skill but is not the skill. Examples are an open question file, a backlog row, an open plan, a catalog row, and a reference in another skill.
- Closed history: completed, rejected, and deferred plans and answered questions. They record what happened and stay where they are.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) excludes the item on its "no open design choice" clause. The row names two candidate homes for the rule and does not pick one. A fired trigger (T1) also forces the plan lane.

Origins:

- `docs/history/backlog/2026-12-13-skill-relocation-leaves-history-artifacts-behind.md`

Roster note: single-origin group. The Stage 0 survey found no other open row about relocation. The row now has two witnesses. The second one is a session on 2026-12-15 where the operator asked for a move "with all relevant artefacts except historical". The first pass moved only the skill and its answer. The operator then asked three times for the question file, the backlog row, and the destination repository's own records. The operator then asked for a rollback.

Cause check:

1. Seen: 8 on `agents/skills/how-to-write-skills/SKILL.md` (the `cause_check.py seen` maximum, origin row excluded), so T1 is yes. The count measures path mentions on a file that many plans edit. It is not a count of this defect. The row itself records two witnesses.
2. Why chain: symptom, the artifacts keyed to a moved skill stayed in the old repository and the operator had to ask for them. Mechanism, no skill text names a relocation sweep, so the move covers the skill directory and nothing that names it. Why this class recurs: a skill move is rare. The guide for skill edits has a rename rule and a migration paragraph about path layout. It has nothing for a move to another repository.
3. Level: cause. The missing owner is the cause, and one sentence in the skill-editing guide supplies it.
4. Self-made: no. Nothing was built that fails. A gap in guidance failed. The fix adds one sentence to the guide and trims one clause, so the harness surface does not grow.
5. Delete option: do nothing and keep answering operator requests. Rejected below, because two witnesses cost three correction turns and a rollback in the second.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the harness built no failing mechanism. T4 is no because the edit stays on one skill file.

Resolution: lean

Cause evidence: `agents/skills/how-to-write-skills/SKILL.md:439` (the migration paragraph, which covers moving a tracked package between path layouts and says nothing about a move to another repository). Also `docs/AGENTS.md:103` (the rename rule, which stops at front matter, title, and self-references).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. The task adds one sentence to `agents/skills/how-to-write-skills/SKILL.md`, next to the migration paragraph at line 439. The sentence says what a relocation must cover.

Rules for the wording:

- Before a skill leaves this repository, search for its name in the open question files, backlog rows, open plans, and other skills. Move or re-point each keyed artifact. Leave closed history in place.
- Add the skill's catalog row and any destination-side record to the destination repository, then run the hygiene scan in both repositories.
- Keep it to one sentence or one short bullet. Do not add a checklist section, a script, or a validator.
- Hold net non-test harness lines at zero or less by trimming a restated clause in the same file.

Probes before the plan states a fact: read line 439 and its paragraph at the base branch tip. Confirm with `git grep` that no other skill already covers relocation. Check the byte headroom of the file in `scripts/skill_text_budget_caps.json` (the cap is 42716 bytes and the file was 38432 at the entry date). Re-read the origin row's two witnesses.

Admission fields, because the sentence is a duty sentence. Witness: two sessions, one on 2026-12-13 and one on 2026-12-15, both in the origin row. Expected catch frequency: each skill relocation, which has happened twice in three days. False-positive cost: one search by skill name per move. Review date: 2027-03-15.

Rejected alternatives:
- A script that lists every artifact naming a skill: rejected. It is new machinery on two witnesses, and a search by name finds the same files. Evidence: docs/history/backlog/2026-12-13-skill-relocation-leaves-history-artifacts-behind.md
- Put the rule in the maintenance skill: rejected. That skill runs the unattended loop and does not guide skill edits. Evidence: agents/skills/maintenance/SKILL.md
- Put a checklist in the README: rejected. The README is the catalog index and links to detail, so a checklist there would drift from the guide. Evidence: CLAUDE.md
- Extend the rename rule in the user-level instruction file instead: rejected. That file is shared across projects and only points to the skill-editing guide for detail. Evidence: docs/AGENTS.md
- Do nothing (the delete arm): rejected. The second witness cost three correction turns and a rollback. Evidence: docs/history/backlog/2026-12-13-skill-relocation-leaves-history-artifacts-behind.md

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
