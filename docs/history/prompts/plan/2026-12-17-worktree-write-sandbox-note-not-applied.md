## worktree-write-sandbox-note-not-applied

Added: 2026-12-17

Updated: 2026-12-18. A later recurrence on the origin row widens the prompt scope. See the Recurrence entry there. The prompt states only the observed refusal and marks the rest as inferred.

Terms:

- Sandbox write allowlist: the paths the Claude command sandbox lets commands write to. The worktrees root is not on it.
- Worktree creation step: lifecycle step 1 of the worktrees placement module.

Work-type verdict: plan-worthy. The item fails the eligibility clause "a body-named single-surface fix with no open design choice" (maintenance decisions.md, Ad-hoc backlog arm). The repair touches two surfaces. It also leaves an open choice of where the step sits. The entry routes to `docs/history/prompts/plan/`.

Origins:

- `docs/history/backlog/2026-12-17-worktree-write-retried-inside-sandbox.md`
- `docs/history/backlog/2026-12-13-claude-sandbox-blocks-skill-gate-marker-write.md`

Roster note: a group of two. The shared mechanism is a harness-owned write path outside the sandbox write allowlist. The refusal happens at the moment of use. The 2026-12-13 row is the marker-store sibling. It has the same operator-owned root fix. The Stage 0 sweep found no other open row on the worktrees placement module.

Cause check:

1. Seen: `cause_check.py seen` on `agents/skills/maintenance/claude.md` with the phrase "Worktree notes" gives 10 matches. Most rows cite that file for other reasons. T1 is yes by count only.
2. Why chain: symptom, worktree git writes were refused in three sessions on 2026-12-17. Mechanism, the worktrees root is outside the sandbox write allowlist. `agents/skills/maintenance/claude.md` line 73 states this. Why it still happens: the worktree creation step in `agents/skills/execute-plan/placement-worktrees.md` does not repeat the note.
3. Level: mechanism. The sandbox boundary is outside this repository. The instruction gap is in the placement module.
4. Self-made: no. The allowlist is set in the operator's sandbox settings.
5. Delete option: delete the runtime note. Rejected below, because it is the only record that the write needs the sandbox disabled.

Resolution: lean. Cause evidence: `agents/skills/maintenance/claude.md` lines 70 to 73. The Recovery disposition of `docs/history/backlog/2026-12-13-claude-sandbox-blocks-skill-gate-marker-write.md` says only the operator changes sandbox access. Lean claim: the sandbox allowlist is the cause, and this repository cannot change it. The repository-side fix places the sandbox-disabled call at the worktree creation step.

Prompt:

Plan a change to the worktree creation step of `agents/skills/execute-plan/placement-worktrees.md` (lifecycle step 1). For a runtime whose sandbox refuses the worktrees root, the `git branch` and `git worktree add` calls run with the sandbox disabled for that call. `agents/skills/maintenance/claude.md` line 73 states this. The step also names the first index write (`git add`) as needing the same bypass. On the 2026-12-18 recurrence, `git add` in a new worktree was refused. Whether later writes in it need the bypass is inferred, not observed, so the step words them as likely to need it. Keep that note unchanged. Do not add a probe, gate, or validator. Do not change any sandbox setting. Other runtimes leave the step unchanged. Done when the lifecycle step names the sandbox-disabled call for creation and for the first index write. It also words later writes in that worktree as likely to need it. The maintenance note stays unchanged, and a read of both files confirms the wording. Prose changes need no test suite.

Rejected alternatives:
- Widen the sandbox write allowlist to the worktrees root: sandbox access belongs to the operator (docs/history/backlog/2026-12-13-claude-sandbox-blocks-skill-gate-marker-write.md)
- Add a preflight probe or gate for sandbox writes: no witnessed incident of a wrong outcome; a refusal costs one call (docs/history/backlog/2026-12-17-worktree-write-retried-inside-sandbox.md)
- Delete the worktree creation step or the worktrees policy: the worktrees resolution depends on this step (agents/skills/execute-plan/worktree-first.md)
- Keep the maintenance note only: the note exists, and three sessions still hit the refusal on 2026-12-17 (agents/skills/maintenance/claude.md)
- Add a hook that runs worktree writes outside the sandbox: it would change a guard-bearing hook path that the eligibility test excludes (agents/hooks/skill-gate/README.md)
