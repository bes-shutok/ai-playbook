## review-loop-ignores-panel-floor-and-unreviewed-head

Added: 2026-12-12

Terms:

- Review loop: the repeat review and fix cycle of `agents/skills/review-loop/SKILL.md`.
- Panel: the set of review workers that one round launches.
- Risk-signal floor: the section of `agents/skills/review-agents/review-panel-selection.md` that sets a minimum panel when a diff has a risk signal.
- Risk signal: a property of a diff, such as a public API change or a security boundary, that forces a wider panel.
- Targeted round: a round after fixes that runs only some workers.
- Final pass: the fresh review of the committed head that a loop runs before it exits.
- Unreviewed head: a branch head commit that no review record names as its reviewed head.
- Exit report: the loop's closing statement of rounds, counts, and findings left.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) fails this unit on two clauses. The no-open-design-choice clause fails because the risk-signal list and the place of the exit status are open. The machinery clause fails because the exit status is a new duty sentence. The publish row also names `agents/skills/doing-code-review/SKILL.md`. That arm bans the whole path and routes it by plan only. A fired trigger also forces the plan lane, because a fired trigger never produces an exec-lane entry.

Origins:

- `docs/history/backlog/2026-12-12-review-panel-downsized-on-risk-bearing-rounds.md`
- `docs/history/backlog/2026-12-12-branch-published-while-last-review-says-not-ready.md`

Roster note: both rows describe an internal review loop that reported clean, or ended unready, while the real risk stayed uncovered. They share one surface, `agents/skills/review-loop/SKILL.md`. Rule 2 matters for the panel row. The cap-and-exit text matters for the publish row. The group is these two rows. The other six rows of the 2026-12-12 batch have their own entry or question. Five are in `docs/history/prompts/plan/2026-12-12-review-catalog-lines-for-five-stack-run-gaps.md`. The sixth is in `docs/history/questions/2026-12-12-related-findings-that-break-a-project-rule.md`. A parallel session reading either origin row should treat it as claimed by this entry. One overlap needs care. `docs/history/prompts/plan/2026-12-09-review-duty-keyed-to-workflow-name.md` also edits `agents/skills/review-loop/SKILL.md`, in rule 3 and the step 3 row. The two entries touch different rules. The plan authored second reads the landed text of the first. Coverage check: the open plan `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md` works inside `agents/skills/execute-plan-stack/SKILL.md`. It checks the stack-final record and per-task records, warning-only. It does not edit the review loop, the panel floor, or a publish step, so it covers neither row. The open plan `docs/history/plans/2026-12-11-plan-premise-probes-and-rule-deviation.md` is about plan review and covers neither.

Cause check:

1. Seen: 4 on `agents/skills/review-loop/SKILL.md`. 7 on `agents/skills/review-agents/review-panel-selection.md`. 14 on `agents/skills/doing-code-review/SKILL.md`. The count is the `cause_check.py seen` output with the two origin rows excluded. T1 is yes.
2. Why chain: symptom, rounds with 4, 2, and 1 workers reported clean on consumer, shared-state, and log-redaction diffs. A branch was also published after its record said ready=no. Mechanism for the panel row: the floor already exists. But review-loop rule 2 says the final pass "uses the full panel selected for the change size" (`agents/skills/review-loop/SKILL.md` line 86). The floor's own text says plan size alone does not decide (`agents/skills/review-agents/review-panel-selection.md` line 5). The loop never points at the floor. The floor's signal list has no consumer, shared-state, lock, or fail-open entry. The concurrency and transactional marker sits only in the Tier H row (line 113), which only per-task selection reads. Mechanism for the publish row: loop exit rule 4 ends with one final pass and then fixes its findings. So the last fix commit is unreviewed by design. The exit report names only blocking findings left. Why this class recurs: each orchestrator restates its own panel and exit wording instead of pointing at one rule.
3. Level: cause for the panel row, because the loop contradicts and omits the single policy home. Mechanism for the publish row.
4. Self-made: yes. The harness wrote the loop's wording and its exit rule. The panel fix rewrites existing words. The exit-status fix adds a clause.
5. Delete option: delete the targeted-round allowance so every round runs the full panel. Rejected below, because the allowance is landed cost control.

Triggers: T1 yes, T2 yes, T3 no, T4 no. T2 is yes because the exit-status clause adds a duty sentence. T4 is no because both fixes stay on the review loop and the panel-selection file.

Resolution: operator

Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`

Scope paragraph: the panel arm alone is a lean fix. It is cause level, adds no machinery, and nets zero lines by rewording. The exit-status arm is small priced growth. So the plan binds the standing policy file named above and does not ask again. The two arms may land as separate tasks, so the lean arm stands without the other.

Prompt: first verify one premise in the origin rows, then author a plan with three small tasks. The premise: the rows say the thin rounds were review-loop rounds. But one row counts ten rounds, while the default cap in the Cap and exit table of `agents/skills/review-loop/SKILL.md` is three. One row also records that the run used another agent runtime. Read what the rows record about the loop's cap and rules before fixing. State in the plan which rule text the witnessed run followed. If the run followed text outside this repository, narrow the plan to the fixes that read as true on disk, and say so.

Task one, `agents/skills/review-loop/SKILL.md` rule 2. Replace "selected for the change size" with a pointer to the panel-selection file and its Risk-signal floor. State that the floor overrides the targeted-round allowance on every round that can publish. Hold the net line count at zero by rewording in place.

Task two, `agents/skills/review-agents/review-panel-selection.md`. The floor's signal list covers public APIs, cross-service calls, generated or nullable models, serializers, and security or rollout boundaries. Add the shapes the witnessed diffs had, as one clause. They are a message consumer, shared or persisted state, a lock or claim, a fail-open path, and log redaction. Delete the duplicate "concurrency or transactional mutator marker" wording from the Tier H row (line 113), so the two rows read one list. Tier H then reads "any risk signal". The plan states the cost. Rounds on consumer and state diffs run four or five workers instead of fewer. The admission line records that cost.

Task three, the exit report in `agents/skills/review-loop/SKILL.md` (the Cap and exit step 5). Add one clause: the report states whether the committed head is the head named by the last review record. Suppose a fix commit follows the last record, or the last verdict is ready=no. Then the report says "not ready to publish" and names the risk class. For a diff that matches the floor, the report recommends one more round before any push. Push stays an explicit user instruction (rule 5). The statement is a report line only, and it blocks nothing.

Admission line for tasks two and three. Witness: the consumer-project stacked run in the two origin rows (a project other than this repository). Three PRs were reviewed with 4, 2, and 1 workers, and external reviewers then found four issues in the omitted lenses. One security-sensitive fix was published after a ready=no record, and it then needed seven external rounds. Expected catch frequency: task two applies to each loop round on a diff with one of the added signals. Task three applies to each loop that ends with a fix after its final pass. Exit rule 4 makes that the normal case at the cap. False-positive cost: one or two extra workers on a flagged diff, and one report clause per loop. Review date: 2027-03-12. Both additions are report-only or panel-widening, so they add no blocker. The plan cites this entry as design input in prose and the two origin rows as scope of record. It binds the standing policy file in its header.

Rejected alternatives:
- A PR-creation gate that refuses on ready=no: rejected, it is a new blocker with one witnessed run (agents/skills/review-loop/SKILL.md)
- Put the exit status in the doing-code-review skill, the row's named surface: rejected, the loop consumes that verdict (agents/skills/maintenance/decisions.md)
- Fold both rows into the open stack-run-gates plan: rejected, no task touches the loop or the floor (docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md)
- Run the full panel on every round: rejected, the targeted-round allowance is landed cost control (agents/skills/review-agents/review-panel-selection.md)
- Extend only the floor's signal list: rejected, rule 2 never points at the floor (agents/skills/review-loop/SKILL.md)
- Take no action because the floor exists: rejected, the origin row records thin rounds on risky diffs (docs/history/backlog/2026-12-12-review-panel-downsized-on-risk-bearing-rounds.md)
- A ready field that a script reads before any push: rejected, no witnessed incident shows a hook catching more than a report line (AGENTS.md)

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
