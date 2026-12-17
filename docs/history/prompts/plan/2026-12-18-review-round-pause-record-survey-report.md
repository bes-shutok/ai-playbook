## review-round-pause-record-survey-report

Added: 2026-12-18

Terms: A pause record is the `budget_pause` note that the Budget gate writes when a plan review stops at a quota pause. It names the reset time and says `resume_scheduled: yes` or `no`. The sink is the file that holds it. The survey is the first step of each maintenance turn. A consult is one survey read that reports and changes nothing. The 2026-12-14 answer is the operator's "Option 1" in `docs/history/questions/answered/2026-12-14-review-round-park-stranded-no-durable-resume.md`.

Work-type verdict: plan-worthy. The fix adds a survey consult and moves a sink in two harness files. It adds machinery, so it fails the no-guard-change clause of the eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`).

Origins:
- `docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md`

Cause check:
1. Seen: 9. The count covers `agents/skills/plans/budget-gate.md` and excludes the origin row. Earlier fixes hardened the record order and fields. None changed who reads a stranded pause.
2. Why chain: a review round stopped at a quota pause on 2026-12-01 and left no record, no carrier, and no scheduler entry. It resumed on 2026-12-04 only through an operator census. The sink is `{tmp_dir}/plan-requirements-<slug>.md` in the run's worktree, so a teardown deletes the record. The reconcile step reads a record marked `resume_scheduled: no` only inside a resume path. The pause protocol keeps its state inside the owning session, and no survey step reads it.
3. Level: cause. The fix changes the sink and adds the missing reader.
4. Self-made: yes. The playbook built the pause protocol and the fix adds one consult. The operator's 2026-12-14 answer is the admission witness.
5. Delete option: removing the pause record removes the only input a resume path has. It reopens the gap closed by `docs/history/plans/completed/2026-12-01-budget-gate-pause-record-after-carrier-order.md`.

Triggers: T1 yes, T2 yes, T3 no, T4 no.

Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-14-review-round-park-stranded-no-durable-resume.md

Admission (Machinery admission protocol in `AGENTS.md`):
- Witness: the 2026-12-14 answer, and the 2026-12-01 stall that a three-day census closed.
- Expected catch frequency: rare. One stall in the life of the pause module.
- False-positive cost: one report line for an old record whose round was resumed by hand. The consult starts no work.
- Review date: 2027-02-18. Remove the consult when it has caught no stranded pause by then.

Prompt: Author a plan with text changes in two files. First, in `agents/skills/plans/budget-gate.md`, move the sink of the pause record out of the worktree scratch file. The new sink is the primary checkout's `.ai-playbook/` home, one file per plan slug. A worktree teardown then keeps it. Update every line in that file that names the old sink for the pause record. Leave the `budget_skip` note where it is. Second, in `agents/skills/maintenance/survey-arms.md`, add one consult beside the Branch-claim consult. It lists the pause records that carry `resume_scheduled: no` and whose plan is not archived. The consult is report-only. It starts no work, takes over no claim, and writes nothing. State the admission fields above in the plan. Cite the 2026-12-14 answer as `Operator decision:` and record `Resolution: operator`. Add the plan path to that answered file's `for:` list with `cause_check.py add-for`. Verify by grep that the new sink path is in the budget gate file. Verify that the consult is in the survey file. Check that the sink name in `agents/skills/maintenance/quota-policy.md` still reads correctly. Check the same in `agents/skills/maintenance/template-execution.md`. Run `scripts/skill_text_budget.py --check`, and offset any net growth by a deletion in the same files.

Rejected alternatives:
- Keep the stale-claim report and the census as the only catch. Rejected because the operator chose the check on 2026-12-14 and the census took three days. Evidence: `docs/history/questions/answered/2026-12-14-review-round-park-stranded-no-durable-resume.md`.
- Move the sink only and add no reader. Rejected because a record that nothing reads changes no outcome. Evidence: `agents/skills/plans/budget-gate.md`.
- Resume the stranded review automatically from the consult. Rejected because the operator's answer says the check starts no work, and an automatic resume adds a second carrier path. Evidence: `docs/history/questions/answered/2026-12-14-review-round-park-stranded-no-durable-resume.md`.
- Sweep the gitignored review records for park sentences. Rejected because the sentence is free text with no field to match, so the sweep has no stable witness. Evidence: `docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md`.
- Remove the pause record. Rejected because resume paths lose their input. Evidence: `docs/history/plans/completed/2026-12-01-budget-gate-pause-record-after-carrier-order.md`.
