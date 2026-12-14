## ad-hoc-landing-leaves-worktree-and-branch

Added: 2026-12-14

Terms: A landing is the squash merge of a task branch onto main, run by `scripts/land_squash.sh`. A worktree is a second checkout of the repository under the worktrees root. A teardown step removes the run's own worktree and its merged branch, then checks that both are gone.

Work-type verdict: plan-worthy. The eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) excludes this item on two clauses. The fix touches the landing path, which the test's never-a-guard-bearing-path clause excludes. The fix also has an open design choice: which step owns teardown. The entry routes to `docs/history/prompts/plan/`.

Origins:
- `docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md`

Roster: one origin. No sibling item shares this mechanism.

Cause check:
1. Seen: `cause_check.py seen` printed 74 over `scripts/land_squash.sh` and `agents/skills/maintenance/decisions.md`, origin excluded. This run did not reread the root-cause skill, so the count's meaning is not judged here. Triggers are not evaluated in this entry. The authoring session runs the cause pass before it frames a fix.
2. Why chain: the landing script removes only its own temporary worktree (`scripts/land_squash.sh`, the `TMP_WT` cleanup). The Ad-hoc backlog arm names the landing and no teardown step. The run's own worktree and merged branch fall between the two.
3. Level: cause. The arm does not name an owner for teardown.
4. Self-made: yes. The maintenance skill owns the arm.
5. Delete option: remove the worktree-first placement for ad-hoc runs. Rejected, because it removes the isolation the arm relies on (`agents/skills/execute-plan/worktree-first.md`).

Prompt: Author a plan that adds a teardown step to the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md`. The plan names the owner of the step: the arm itself, or the closeout step in `agents/skills/done/SKILL.md`. The step runs three commands. Remove the run's own worktree with `git worktree remove`. Delete the merged branch with `git branch -d`. Confirm both are absent with `git worktree list` and `git branch --list`. The worktrees root is outside the write allowlist, so those commands need the sandbox off. Do not change `scripts/land_squash.sh`. Verify by grep that the arm names the teardown step. Then run `bash scripts/scan-public-hygiene.sh` and the em-dash check on the changed files.

Rejected alternatives:
- Change `scripts/land_squash.sh` so it also removes the branch's own worktree. Rejected, because the script's cleanup sits on the merge-lock landing path. The change would touch a guard-bearing path for one witness. Evidence: `agents/skills/maintenance/decisions.md`.
- Leave the arm as it is and rely on operator questions. Rejected, because the witnessed cost is a stale worktree and branch that the operator found by asking. Evidence: `docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md`.
- Add a residue-check script after landing. Rejected, because it adds a validator on one witness and no witnessed incident beyond it. Evidence: `docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md`.

Admission: the recommended resolution adds no gate, validator, lock, or ledger, so the admission fields do not apply.
