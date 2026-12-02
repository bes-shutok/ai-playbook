---
asked: 2026-12-03
for:
  - docs/history/backlog/2026-11-26-primary-resolution-landing-base-checkout-vs-operator-direction.md
answer: "yes"
---

# Question: In primary checkout projects, should closeout stay on the task branch or switch to the base branch?

## Options

Recommended: Keep the task branch checked out and commit there without switching to or merging into the base branch.
Why: This honors your earlier direction and stops closeout from switching branches unexpectedly.

1. **Stay on the task branch and skip base-branch merging.** Commit on the active task branch and leave the checkout there. Cost: one small skill update; base-branch merges stay manual or pull-request driven.
2. **Keep base-branch merging and withdraw your earlier direction.** Keep switching to the base branch, squash-merging, and staying there. Risk: every closeout flips the working checkout back to the base branch.
3. **Add a task-branch mode to the landing helper.** Teach the landing helper to land without switching the primary checkout to the base branch. Cost: more shell code, tests, and a second mode to maintain.

## What happened

On 2026-11-25, commit `9b2349d8c` recorded your direction on `docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md`.
Your note said `primary` selects the primary checkout, not the base branch.
It directed runs to keep the task branch checked out and never switch to or merge into base.
On 2026-11-26, a plan landed a conflicting clause in `agents/skills/execute-plan/worktree-first.md` (line 22).
That clause switches the primary checkout to the base branch, invokes `scripts/land_squash.sh`, stays on base, and deletes the task branch.
Commit `602ecc41f` deleted the origin row carrying your direction without resolving the conflict.
Code review then filed `docs/history/backlog/2026-11-26-primary-resolution-landing-base-checkout-vs-operator-direction.md`.
In `scripts/land_squash.sh`, `merge_locked()` (lines 96 to 97) stops whenever `HEAD` in the primary checkout is not base.

## Why it matters

In any consumer project using `worktree_policy = "primary"`, every closeout flips the working checkout to the base branch.
That contradicts your 2026-11-25 direction.
No unattended session can decide whether to override your direction or modify the shared landing helper.

## What I tried

I ran the `root-cause` cause pass under `investigate` Stage 2 on `agents/skills/execute-plan/worktree-first.md` and `scripts/land_squash.sh`.
`scripts/cause_check.py seen` returned `seen: 24`, firing `T1` yes (`T2` no, `T3` no, `T4` yes).
Symptom: primary-placement closeout switches the checkout to the base branch.
Mechanism: the landed closeout rule satisfies `merge_locked()` in `scripts/land_squash.sh` while ignoring the direction in backlog prose.
Cause: two authority surfaces disagree because operator direction lived in a deleted backlog row while the helper invariant governed skill text.
Ask condition `A3` holds because either fix changes closeout behavior seen by consumer projects using primary placement.
Ask condition `A1` also holds: adding a mode to `scripts/land_squash.sh` grows the harness, while withdrawing your direction needs approval.

## Examples

- Option 1 before/after: closeout now switches to base and merges. After Option 1, closeout commits on the task branch and stays there.
- Option 2 before/after: closeout keeps switching to base and merging, and your 2026-11-25 direction is explicitly withdrawn.
- Option 3 before/after: `scripts/land_squash.sh` gains a task-branch mode so closeout lands without switching the working checkout to base.

## Words used

- `602ecc41f`: commit that deleted `docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md`.
- `9b2349d8c`: commit that recorded the 2026-11-25 operator direction on primary checkout branch semantics.
- `A1`: `root-cause` ask condition when no lean option fixes the cause without growing the harness or needing approval.
- `A3`: `root-cause` ask condition when a fix changes behavior seen by other projects.
- `HEAD`: Git pointer to the currently checked-out branch or commit.
- `T1`: `root-cause` recurrence trigger (three or more touching records in 60 days).
- `T2`: `root-cause` machinery-on-machinery trigger.
- `T3`: `root-cause` shallow-fix trigger.
- `T4`: `root-cause` scope trigger.
- `agents/skills/execute-plan/worktree-first.md`: shared skill file defining worktree lifecycle and `worktree_policy` placement rules.
- `docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md`: deleted backlog row that carried the 2026-11-25 operator direction.
- `docs/history/backlog/2026-11-26-primary-resolution-landing-base-checkout-vs-operator-direction.md`: open backlog row recording the conflict between the landed clause and the operator direction.
- `investigate`: pre-authoring investigation skill (`agents/skills/investigate/SKILL.md`).
- `merge_locked()`: function in `scripts/land_squash.sh` that requires the primary checkout on base before fast-forward merging.
- `primary`: `worktree_policy` value that runs work in the primary checkout without a separate worktree.
- `root-cause`: cause-pass and question-standard skill (`agents/skills/root-cause/SKILL.md`).
- `scripts/cause_check.py seen`: command that counts touching records over a 60-day window.
- `scripts/land_squash.sh`: shared landing helper script that squashes, rebases, tests, and fast-forward merges a task branch.
- `seen: 24`: 60-day touching-record count reported across `agents/skills/execute-plan/worktree-first.md` and `scripts/land_squash.sh`.
- `worktree_policy`: project facts key selecting between `worktrees` and `primary` placement.
