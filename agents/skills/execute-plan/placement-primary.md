<!-- Primary placement module: loaded ONLY after worktree-first.md resolves the primary resolution; it never requires placement-worktrees.md. -->

Worktree-first.md resolves the placement and dispatches here. This module carries the whole primary-placement lifecycle and adds no worktrees-resolution rule.

## Held-root test

Under the primary resolution the placement root reads free only when its tree is clean and no live-run witness stands.

- A held root waits or stands down at the claim step.
- These witnesses use existing runtime surfaces only. They never read `done-lock.sh`, which governs only release and docs-branch runs.

For `execute-plan`, the witness is the manifest `{tmp_dir}/execute-plan/<PLAN_SLUG>/manifest.md` with `run_branch` matching the checked-out branch.

- It holds while `workflow_state` is not `terminal` (the state table in invocation-and-orchestration.md).
- Stamp age does not decay this witness: budget pauses outlast two hours.
- A dead run's non-terminal manifest resolves through the recovery path instead.

For `plans`, a `children[]` entry matching the branch holds the root first.

- The entry holds when its primary-resolution completion evidence is absent per failure-cap.md.
- Stamp age does not decay that entry witness.
- A `plan/<slug>` branch `HEAD` carrying a `wip:` commit made within two hours stays the witness only for a run that left no entry.
- The root also stays held when `{tmp_dir}/plan-requirements-<slug>.md` changed within two hours before any non-`wip:` closeout commit.

For `maintenance`, the witness is a `children[]` entry matching the branch whose primary-resolution completion evidence is absent per failure-cap.md.

## Claimed branch checkout

Under the primary resolution the claimed task branch alone carries the run, with no worktree and no transfer-in.

- First run the Held-root test above before creating or checking out a branch. If the root is held, wait or stand down without creating a claim.
- The claim is the branch itself: `git branch <task-branch> <base>` per the resolver's Branch naming and Base-branch resolution rule.
- After creating it, re-read the plan checkbox on the base branch and delete the branch if the task is already done.
- The claim never reuses another run's ended branch. It always starts from the resolved base, so no run stacks on an ended branch's unmerged commits.
- If the root becomes held before checkout, delete the branch this run just created and stand down.

The setup then checks the claimed branch out in the primary checkout. The primary checkout on that claimed branch is the placement root.

- Verify before proceeding that the placement root is on the run's claimed task branch.
- A placement root on any other branch is a setup failure. It stands the run down per the resolver's stand-downs.

## Park-time record filing (primary arm)

The shared Park-time record filing paragraph in `run-setup.md` owns pause-time commits. This arm adds only the primary Phase 4 materialization rule.

- A primary-placement parked-run filing note is an outstanding obligation, not a recorded disposition.
- The Phase 4 follow-up conversion materializes the note before the `pre_archive_receipt` refresh.
- Materializing verifies the named record in the tree, or files the durable origin or rejected ruling itself, recording the vehicle.

## Commit-and-report closeout

Under the primary resolution the closeout commits on the task branch in the placement root.

- End at the task-branch commit. Keep the task branch checked out, and report the branch in the completion report as normal success.
- Never check out the base branch. Never invoke `land_squash.sh`. Never delete the task branch.
- No run worktree exists, so no worktree transfer or removal runs, and no worktree registration is created.
- `wip:` checkpoint commits stay on the kept task branch in the placement root. No separate worktree holds them.
- Direct-to-base writers end with the same closeout on their own task branch. No class of edit is exempt.
- A kept branch reads as normal success, not a stopped landing. Report the verified task-branch commit and branch name.

## Continuity probe

`run-setup.md` owns the continuity-probe trigger (`scripts/check_run_continuity.py`) and non-pass stop rule.

- Under the primary placement, pass `--skip-worktree-checks` (contract in `scripts/OUTCOME_CONTRACT.md`).

## Persisted-primary branch choice

Applies to any primary-resolution authoring run, whatever the profile type.

- Before the first plan write, resolve the branch choice once. Resolve it by asking the operator once.
- The choice: keep the claimed `plan/<slug>` branch, or take a named task branch from the current HEAD. Never the base branch.
- On an unattended run with no operator directive, default to the claimed `plan/<slug>` branch the setup checked out.
- Record that applied default with the evidence that no operator directive existed.
- Record the chosen or defaulted branch where the authoring run records placement (the session's placement report).

This section is the plans-authoring Step 0.2 rule. The plans skill's phase module points here instead of restating it.
