## closeout-learn-completion-and-command-checks

Added: 2026-12-17

Terms: The closeout is the done skill's final run: learn, commit, land, remove the worktree and branch, report. The completion checklist is the list at the end of the learn skill's `step-completion.md` module. A command chain is a shell line joined with `&&` and `;`.

Work-type verdict: plan-worthy. The eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) excludes this item, because the fix chooses where learn's completion check is enforced (in the done skill, a hook, or a closeout check). That choice is a design decision.

Origins:
- `docs/history/backlog/2026-12-17-done-closeout-skipped-steps.md`

Roster: one origin. The open plan `docs/history/plans/2026-12-17-done-primary-visibility.md` covers the worktree teardown and Step 5 report part of the origin (its Step 3 reconciliation and teardown tasks). This entry covers only the parts that plan does not name: the learn completion check and the command-chain check.

Cause check:
1. Seen: `cause_check.py seen` printed 7 matches over the done skill, placement module, and learn completion module, origin excluded. Triggers are not evaluated in this entry. The authoring session runs the cause pass before it frames a fix.
2. Why chain: the closeout reported complete after landing. The agent had read the done skill's Step 3 pointer but not the placement module's removal steps, and it ran learn's modules partially without the completion checklist. The task list was treated as the end condition.
3. Level: symptom for the learn part (the checklist is written but not read at closeout); cause for the reporting part (the end condition is the task list, not the skill's checklist).
4. Self-made: yes. The done skill points to the placement module without repeating its removal steps, by design, so the check has to be a step the closeout runs.
5. Delete option: remove learn's completion checklist. Rejected, because the checklist carries the Step 6.6 corpus gate and the counter reset that the closeout depends on. Evidence: `agents/skills/learn/step-completion.md`.

Prompt: Plan a closeout completion check for the done skill. Read `agents/skills/done/SKILL.md` Steps 3 and 5, `agents/skills/learn/step-completion.md`, and the Landing and removal section of `agents/skills/execute-plan/placement-worktrees.md`. Decide where the check runs. Options: a required final done step that lists open worktrees and branches the run created and any learn checklist item without a result, or a validator the closeout calls. Choose the smallest arm that removes the witnessed skip. Leave the placement removal algorithm alone, since the open plan owns it. Add a repeatable dry run that shows a closeout with a left-over worktree reports open, not complete. Add one shell rule: check each command exit status before the next command, and never join a commit to a failed step with `;`.

Rejected alternatives:
- Rely on the task list as the end condition. Rejected, because it allowed the closeout to end before the removal steps ran. Evidence: `docs/history/backlog/2026-12-17-done-closeout-skipped-steps.md`.
- Add a new hook that blocks turn end. Rejected for now: it adds a new enforcement surface. No witnessed incident beyond the one closeout in the origin row. Admission fields do not apply, because this entry does not recommend a gate, and the plan arm must add the admission fields if it chooses a gate.
- Repeat the full placement removal steps inside the done skill. Rejected, because it duplicates the placement module, which the open plan already reworks. Evidence: docs/history/plans/2026-12-17-done-primary-visibility.md
