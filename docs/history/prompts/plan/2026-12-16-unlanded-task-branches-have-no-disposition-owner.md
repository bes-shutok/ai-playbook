## unlanded-task-branches-have-no-disposition-owner

Added: 2026-12-16

Terms: A claim is a task branch (`plan/*`, `work/*`, `exec/*`, `fix/*`, `adhoc/*`) that marks an item as taken. A stalled claim is a claim with no recent progress. The stall-release arm may release a stalled claim. A disposition is one of three verdicts for an unlanded branch. The verdicts are: landed; removed, with its tip kept in a verified archive; or kept, with a named owner and reason.

Work-type verdict: plan-worthy. The eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) excludes this item. The fix has an open design choice: which step owns the disposition (the survey, the plans skill, or the done closeout). The entry routes to `docs/history/prompts/plan/`.

Origins:
- `docs/history/backlog/2026-12-16-unlanded-task-branches-have-no-disposition-owner.md`

Roster: one origin. The teardown row `docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md` is a related row, not a sibling: it covers branches that reached a landing.

Cause check:
1. Seen: `cause_check.py seen` printed 47 over `agents/skills/maintenance/survey-arms.md`, origin excluded. Triggers are not evaluated in this entry. The authoring session runs the cause pass before it frames a fix.
2. Why chain: the stall-release arm (`docs/history/plans/completed/2026-12-07-claim-stall-release-arm.md`) releases a claim only when its binding set classifies it as stalled. An empty binding set counts as unknown, never vacuous (`agents/skills/maintenance/survey-arms.md`, Branch-claim consult). The review-duty branch is five days old and still occupied. The arm either never classified it or classified it unknown. The first check is the binding set for `plan/review-duty-keyed-to-workflow-name` in the scheduler state file. This is unverified.
3. Level: cause. No step owns the disposition of an unlanded branch whose session has stopped.
4. Self-made: yes. The claim-as-branch design and the empty-binding rule were both chosen on purpose.
5. Delete option: stop using branches as claims. Rejected, because the branch claim is the shared contract for plans and maintenance (`agents/skills/plans/SKILL.md`).

Prompt: Plan a disposition step for unlanded task branches. First, read the stall-release rule in `agents/skills/maintenance/survey-arms.md` and its two completed plans under `docs/history/plans/completed/`. Then check the binding set for `plan/review-duty-keyed-to-workflow-name` in the scheduler state file. Record whether the arm classified it, and why. Choose one owner for the disposition: the survey, the plans skill, or the done closeout. The plan adds one verdict rule with the three dispositions above. A removal needs a verified archive of the branch tip first. Verify with a fixture branch that the rule classifies a stalled claim and leaves an active one untouched. Do not change the empty-binding rule without a plan that states the stall case it fixes.

Rejected alternatives:
- Delete stale claim branches automatically. Rejected, because it can remove unmerged work without an archive. Evidence: `docs/history/backlog/2026-12-14-execution-child-closeout-and-unmerged-delete.md`.
- Keep reporting stale claims to the operator only. Rejected, because the witnessed cost is an occupied item that nothing releases. Evidence: `docs/history/backlog/2026-12-16-unlanded-task-branches-have-no-disposition-owner.md`, Witness.
- Add a claim lease file with timestamps. Rejected for now: it adds a new state surface. No witnessed incident beyond the two branches in the row. Admission fields do not apply, because the entry does not add a gate, validator, lock, or ledger yet.
