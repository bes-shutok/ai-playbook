## done-landing-removes-landed-run-worktree
Added: 2026-11-28, investigate over the session-rem 7-day digest (zcode sessions sess_09fdccef and sess_9fbd10ba, day folder 2026-11-28)

Work-type verdict: ad-hoc-able under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): the item carries a body-named single-surface fix with no open design choice (one clause in the done landing step that reuses an existing execute-plan step), on a tracked skill surface (`agents/skills/done/SKILL.md`), not a guard-bearing path; the clause admitting it is the single-surface body-named-fix clause.

Origins:
- docs/history/backlog/2026-11-28-run-worktrees-and-branches-need-manual-operator-sweeps.md

Group roster: single origin.

Cause check: Seen 2 (operator sweep requests of 2026-11-23 and 2026-11-25); Why chain: runs landed through `done` leave their worktree and branch because the done landing step names deletion only for a failed run, while execute-plan step 6 owns the landed-run arm; Level: mechanism, add the missing landed-run clause at its owner; Self-made: yes, a repository-authored skill omission and the fix adds no machinery; Delete option: deleting the worktree-per-run standard would remove the isolation the done skill requires. T1 no, T2 no, T3 no, T4 no.

Scope: in `agents/skills/done/SKILL.md` landing bullets, add one bullet: after a successful landing, remove the run's worktree with `git worktree remove` and delete the task branch with `git branch -d`, by reference to the landed-run deletion step of `agents/skills/execute-plan/worktree-first.md` (cite that step, do not restate it). Add no script, gate, or sweep task.

Rejected alternatives:
- A recurring worktree sweep script or recurring task: rejected; the removal duty already has an owner and only its landed-run arm is missing, and a sweep adds machinery with no witnessed incident beyond two manual operator requests (evidence basis: agents/skills/execute-plan/worktree-first.md step 6; agents/skills/done/SKILL.md landing bullets)
- Make `scripts/land_squash.sh` delete the run worktree: rejected for this pass; the script runs from inside the run worktree and its own cleanup removes only a temporary worktree, so self-removal needs a design choice (evidence basis: scripts/land_squash.sh worktree-remove call at the temporary-worktree cleanup)
- Do nothing, keep the operator-run sweeps: rejected; each sweep costs a full session and the stock regrows (evidence basis: docs/history/backlog/2026-11-28-run-worktrees-and-branches-need-manual-operator-sweeps.md)

Prompt: Run the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) for docs/history/backlog/2026-11-28-run-worktrees-and-branches-need-manual-operator-sweeps.md: add the one landed-run removal bullet to the landing bullets of agents/skills/done/SKILL.md as the Scope paragraph states, keep the diff to that file, run the arm's review, hygiene, and pin requirements, and delete the origin row and this exec entry in the same fix commit.
