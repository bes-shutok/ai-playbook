## investigate-binds-standing-answered-question

Added: 2026-12-18

Terms: An answered file is a question file under `docs/history/questions/answered/` with a filled `answer:` field. The lookup is `python3 scripts/cause_check.py answered --repo . <path>`. It prints `answered: yes` when an answered file lists the path in `for:`. To bind an answer is to follow it and not ask again, as the A1 rule of the `root-cause` skill says. A live entry is a `for:` target that still needs work.

Work-type verdict: plan-worthy. The repair edits a stage duty in `agents/skills/investigate/SKILL.md`. It fails the no-guard-change clause of the eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`).

Origins:
- `docs/history/backlog/2026-12-18-investigate-misses-standing-answered-question.md`

Roster: one origin and no sibling that shares the mechanism. Three other open rows have an answered file and no plan or entry. They are separate rows, not group members. When Stage 2 runs the lookup, the next investigate pass over each row binds its answer.

Scope: Stage 2 found a second link. Commit `5c218141c` moved the 2026-12-14 answered file to `answered/` as a pure rename. Its `for:` row was still open and had no plan or entry. The disposition rule in `agents/skills/plans/plan-lifecycle.md` says to dispose only when the list holds no live entry. The move did not follow the rule as written. Not verified: which session ran that move, and why.

Cause check:
1. Seen: 47 for `agents/skills/investigate/SKILL.md`, `agents/skills/maintenance/survey-arms.md` and `agents/skills/answer/SKILL.md` together (the `cause_check.py seen` count with the origin row excluded). Most matches are other rows that touch those files. T1 is yes by the count.
2. Why chain: the run asked a question that a standing answer already covered. Stage 0 counts only an `Origins:` line or a `plan:` value as coverage, and Stage 2 searches only the plans root. No investigate step reads the answered folder. The lookup was added on 2026-11-22 (commit `d4b48493e`) and the A1 bind sentence on 2026-12-03 (commit `335f9da0d`). The consumption arm followed on 2026-12-05 (commit `5f75684bd`). No file under `agents/`, `scripts/` or `docs/maintenance/` calls the lookup. Each skill assumes another one routes the answer.
3. Level: cause. The missing link is the read at the investigate boundary. A rule against asking twice would be a symptom fix.
4. Self-made: yes. The harness built the investigate stages, the consumption arm and the sweep that moved the file.
5. Delete option: drop the Stage 2 path that writes a question file. Rejected below, because the ask conditions A1 to A5 are standing operator rules.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the repair reuses an existing command and an existing rule and adds no gate, check, script, field, or record. T4 is no because the row's `where:` names both surfaces.

Resolution: lean

Cause evidence: `agents/skills/investigate/SKILL.md` Stage 0 first bullet (coverage predicate). Also its Stage 2 plans-root search clause, and `agents/skills/root-cause/SKILL.md` A1 (the bind sentence). The `answered` function in `scripts/cause_check.py` has no caller.

Lean claim: no machinery; harness non-test lines <= 0.

Admission: not applicable to the recommended arm, which adds no gate, validator, ledger, or required ceremony. The arms that do are rejected below for a missing witness.

Prompt: Author a plan with one task and no new bullet, step, field, gate, script, or record. In `agents/skills/investigate/SKILL.md`, extend the Stage 2 clause that searches the plans root. For each origin row it also runs the lookup. On `answered: yes` the run reads that answered file and binds the answer under A1 of `agents/skills/root-cause/SKILL.md`. It emits the entry the answer approves, or reports the row as covered when the answer routes to an existing plan. It writes no new question about that row. Leave the Stage 0 coverage predicate as it is. Offset the added words with a deletion in the same file, so net growth is at most zero. Then read the disposition rule in `agents/skills/plans/plan-lifecycle.md` against a backlog row that has no `plan:` value and no entry. When the rule is already clear, change nothing and record that commit `5c218141c` did not follow it. When it is ambiguous, re-key the existing sentence and add no bullet. Acceptance witness: read the new Stage 2 clause against the 2026-12-04 row. The run ends in an entry that cites the 2026-12-14 answer, not in a question file. A grep for the command name alone could pass while the clause still says to ask, so the witness reads the outcome. Run `scripts/skill_text_budget.py --check`.

Rejected alternatives:
- Make `lint-question` refuse a question whose `for:` row an answered file already lists. Rejected as a new check with no witness outside this repository. One in-repo incident alone does not meet the Machinery admission protocol in `AGENTS.md`.
- Add a step to the answer skill that compares an operator reply with an earlier answer on the same `for:` target. Rejected as a new step. The conflict can exist only after a duplicate question is written, and the Stage 2 lookup removes that path. Evidence: `agents/skills/answer/SKILL.md`.
- Count answered files as coverage inside `scripts/backlog_list.py`. Rejected because it changes script behavior for a row that the Stage 2 bind already handles. It has no second witness. Evidence: `agents/skills/investigate/SKILL.md`.
- Add a routing record to the bulk move of answered files. Rejected as new machinery. The disposition rule already says to dispose only when no live entry remains. So the witnessed move was a miss against existing text. The lookup catches the three possibly orphaned answers at the next pass. Evidence: `agents/skills/plans/plan-lifecycle.md`.
- Remove the Stage 2 path that writes a question file, so every fired trigger routes lean. Rejected because A1 to A5 are standing operator rules. A lean claim with no operator answer is the shape that A3 and A5 guard. Evidence: `agents/skills/root-cause/SKILL.md`.
- Leave it and let the operator catch contradictions in chat. Rejected because the operator was asked to confirm an option opposite to their standing answer. Only a late self-check caught it. Evidence: commit 744ed4908 and its repair 988dcb551.
