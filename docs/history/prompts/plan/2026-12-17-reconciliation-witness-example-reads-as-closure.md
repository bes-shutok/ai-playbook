## reconciliation-witness-example-reads-as-closure

Added: 2026-12-17

Terms:

- Witness row: the row of the recurrence map in the review-reconciliation skill that says what proves a claim closed.
- Byte budget: the file size the origin plan set for its edit (no added lines or bytes). The skill file is 11611 bytes now, against an original size of 11618 bytes.

Work-type verdict: plan-worthy. The item fails the eligibility clause "a body-named single-surface fix with no open design choice" (maintenance decisions.md, Ad-hoc backlog arm). The surface is one skill file. The origin row names two arms: a scope clause in the Witness row, or a rule in the Decision requests section. The choice depends on a byte cost that the plan must weigh.

Origins:

- `docs/history/backlog/2026-12-17-reconciliation-witness-example-residual.md`

Roster note: single-origin group. The Stage 0 sweep found no other open row on `agents/skills/review-reconciliation/SKILL.md` that names this mechanism. The row `docs/history/backlog/2026-12-14-test-disputed-review-claims.md` is the origin of the skill's test-disputed claim pattern, not a sibling of this gap.

Cause check:

1. Seen: 5 on `agents/skills/review-reconciliation/SKILL.md` (the `cause_check.py seen` count, origin row excluded). The matches are rows about other reconciliation behavior, so T1 is yes by count only.
2. Why chain: symptom, the Witness row example can be read as one passing trial closing a claim covering several write paths. Mechanism, the example names one branch-move trial with no scope clause. Why this recurs: the byte budget of the edit that added the example left no room for a scope clause. So the scope was left out.
3. Level: mechanism. The missing scope clause sits in the Witness row itself.
4. Self-made: yes. The edit that added the example set the budget that blocked the scope clause. The fix adds no machinery.
5. Delete option: remove the example from the Witness row. Rejected below, because the example carries the no-move case that the replay step checked.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix is skill text. T3 is no because the Witness row is the deepest link the chain names. T4 is no because the edit stays in one file.

Resolution: lean

Cause evidence: `agents/skills/review-reconciliation/SKILL.md` (the Witness row) and `docs/history/backlog/2026-12-17-reconciliation-witness-example-residual.md` (the origin row).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one task. Choose one arm and state its byte cost in the plan. Arm A: add a short scope clause to the Witness row, so one trial closes only the path it tried. Arm B: move the scope rule into the Decision requests section and leave the Witness row as it is. Keep the example's no-move case. Restore the round-level parenthetical only if the chosen arm leaves room within the byte budget. Record the byte count before and after with `wc -c`.

Rejected alternatives:
- Restore the round-level parenthetical in the same change: rejected. It adds bytes over the budget the origin plan set. Evidence: `agents/skills/review-reconciliation/SKILL.md`
- Delete the example from the Witness row: rejected. The example records the no-move case that the replay checked, so removing it removes that decision. Evidence: `docs/history/plans/completed/2026-12-15-test-disputed-review-claims.md`
- Leave the example as it is: rejected. The Phase 3 review of the origin change found the scope gap as a Medium finding. Evidence: `docs/history/backlog/2026-12-17-reconciliation-witness-example-residual.md`
- Add a validator that checks Witness rows for a scope clause: rejected. No witnessed incident beyond this one row, so the machinery admission protocol is not met. Evidence: `docs/history/backlog/2026-12-17-reconciliation-witness-example-residual.md`
