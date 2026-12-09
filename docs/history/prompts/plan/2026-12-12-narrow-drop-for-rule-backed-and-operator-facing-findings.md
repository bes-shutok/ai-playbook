## narrow-drop-for-rule-backed-and-operator-facing-findings

Added: 2026-12-12

Terms:

- Related finding: a valid review finding about a file, behavior, contract, or record that the current change creates or modifies.
- Drop: the triage outcome `not important now`. The finding stays in the review record only and no one fixes it.
- Backlog admission: the rule in `agents/skills/receiving-review/SKILL.md` that gives a related finding exactly two outcomes, fix or drop.
- Guideline pack: the company and project rule documents that a review loads before it judges a change.
- Operator-facing contract: a metric, an alert, a flag, a config default, or an operations document that people outside the code rely on.
- Rule-backed finding: a related finding that cites a rule of the loaded guideline pack, or that touches an operator-facing contract.
- Home of a rule: a file that states the rule or a pointer to it. The pointers are the places that name the drop outcome.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) fails this unit on two clauses. The no-open-design-choice clause fails because the wording of the narrowed outcome and its link to the fix-risk drop rules are open. The machinery clause fails because the change adds a duty sentence to harness text. A fired trigger also forces the plan lane. The operator's answer in the question file below sets the direction. It does not set the wording.

Origins:

- `docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md`

Roster note: no sibling row shares this mechanism. The other rows of the 2026-12-12 batch are in `docs/history/prompts/plan/2026-12-12-review-catalog-lines-for-five-stack-run-gaps.md` and `docs/history/prompts/plan/2026-12-12-review-loop-ignores-panel-floor-and-unreviewed-head.md`. A parallel session reading the origin row should treat it as claimed by this entry. Coverage check: the open plan `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md` checks stack review records warning-only. It does not edit the drop outcome, so it does not cover this row. The entry `docs/history/prompts/plan/2026-12-09-review-duty-keyed-to-workflow-name.md` edits `agents/skills/review-loop/SKILL.md` rule 3 and the step 3 row. This entry touches rule 5 of the same file. The plan authored second reads the landed text of the first.

Cause check:

1. Seen: 16 on `agents/skills/receiving-review/SKILL.md` and `agents/skills/review-agents/severity-calibration.md` together, from `python3 scripts/cause_check.py seen` with the origin row excluded. T1 is yes.
2. Why chain: symptom, external review repeated six findings that the internal review had already raised and dropped. Mechanism: Backlog admission (`agents/skills/receiving-review/SKILL.md`, line 383) lets any non-blocking related finding be dropped. Severity is also calibrated without the loaded pack. The table in `agents/skills/review-agents/severity-calibration.md` rates a missing metric Low (line 78). Why this class recurs: the drop path is the cheapest outcome, and the severity default ignores the rules that the same review already loaded.
3. Level: cause. The drop rule is too wide for one class of finding.
4. Self-made: yes. The harness wrote the drop rule and the table default.
5. Delete option: remove the drop outcome altogether. Rejected below, because it also removes the safe way to close a finding that is not worth a fix.

Triggers: T1 yes, T2 yes, T3 no, T4 no. T2 is yes because the change adds a duty sentence.

Resolution: operator

Operator decision: `docs/history/questions/2026-12-12-related-findings-that-break-a-project-rule.md`. The answer is "Option 1: Narrow the drop outcome". The operator's 2026-11-22 direction on Backlog admission is changed for this one class, and this answer is the approval.

Scope paragraph: three arms were investigated. Arm (a) narrows the drop outcome. Arm (b) raises severity by one level for a missing metric or a flag default that a loaded rule requires. Both stay in scope. Arm (c), a carry-forward note for a finding deferred to a later stack task, stays out. It needs a new record format, and the operator's answer excludes it.

Prompt: author a plan with three tasks.

Task one, the canonical home. In `agents/skills/receiving-review/SKILL.md`, Backlog admission, change the two-outcome rule. A related finding that is rule-backed is never dropped as `not important now`. The run fixes it or asks the operator. Other related findings keep fix or drop. State the class by the two tests in the Terms above and nothing more. Keep the blocking-finding sentence and the tie-break. Update line 403 so it does not say that every related finding is fixed or dropped.

Task two, severity. In `agents/skills/review-agents/severity-calibration.md`, add one clause beside the Metrics row (line 78). A missing metric, or a flag default, that a loaded guideline rule requires rates one level higher than the table default. Point at the rule that makes the item required, and do not copy it. Check that the clause does not collide with the same table's Document calibration rule.

Task three, every other home of the drop outcome, in one consistent pass. The plan must update all of them and must check this list with `git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/`. The known homes are:

- `AGENTS.md`, the Backlog admission bullet in the Machinery admission protocol section (around line 85). Make it a short pointer to the canonical home. Do not restate the class.
- `agents/skills/receiving-review/SKILL.md`: line 185, and the fix-risk rules 2 and 3 (around lines 515 to 519). Rules 2 and 3 drop a finding as `not important now`. Decide in the plan how a rule-backed finding leaves those rules: it takes the ask arm, not the drop. State that choice once.
- `agents/skills/review-loop/SKILL.md` rule 5 (line 54).
- `agents/skills/review-plan/SKILL.md` line 109.
- `agents/skills/execute-plan/phase-3-review.md` line 93, `agents/skills/execute-plan/recovery-and-integration.md` line 41, `agents/skills/execute-plan/invocation-and-orchestration.md` line 138, and `agents/skills/execute-plan/subagent-prompts.md` around lines 416 to 432. These carry the drop reason and its report counts. Make each one a pointer to the canonical home, and add a count line only when the subagent report needs one for the asked findings.

The one-canonical-home rule governs task three: each non-canonical home points at Backlog admission and does not restate the class. If a pointer already says "related ones are dropped", reword it so it stays true for the narrowed class. If a pointer can be deleted without loss, delete it. The plan states its net line count and keeps it near zero by rewording in place. It also decides whether a pins-suite test needs a change when a pinned phrase moves, and names the test path it checked.

Admission line. Witness: one stacked run in a consumer project. Six related findings were dropped, left to a later task, or fixed with a doc line only. External reviewers then raised all six. The operator's answer in the question file above also approves the change and its growth. Expected catch frequency: each review run that meets a related finding that cites a loaded rule or an operator-facing contract. False-positive cost: more fixes per run, and one operator question when a run cannot fix. Review date: 2027-03-12. The change narrows an outcome and adds no gate or validator.

The plan cites this entry as design input in prose, and the origin row as scope of record. It binds the answered question file in its header. The plan may land under another date. Then replace the anticipated plan path in that file's `for:` list with the landed path before the first pre-round.

Rejected alternatives:
- Raise severity only and keep Backlog admission as written: rejected, a non-blocking finding can still be dropped at any severity (docs/history/questions/2026-12-12-related-findings-that-break-a-project-rule.md)
- Change nothing: rejected, the same six findings reached external review again (docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md)
- Remove the drop outcome for every related finding: rejected, it removes the safe close for a minor finding (agents/skills/receiving-review/SKILL.md)
- Carry-forward note for findings deferred to a later stack task, arm (c): rejected, it needs a new record format that the answer excludes (docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md)
- Script that fails a review record on a dropped rule-backed finding: rejected, no witnessed incident shows a script catching more than the rule text (AGENTS.md)
- Restate the narrowed class in each pointer home: rejected, the one-canonical-home rule keeps full text in one place (AGENTS.md)
- Fold the change into the open stack-run-gates plan: rejected, that plan edits stack record checks and not the drop outcome (docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md)
