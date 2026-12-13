<!-- Primary placement module: loaded ONLY after worktree-first.md resolves the primary resolution; it never requires placement-worktrees.md. -->

Worktree-first.md resolves the placement and dispatches here. This module carries the whole primary-placement lifecycle and adds no worktrees-resolution rule.

## Held-root test

Under the primary resolution the placement root reads free only when its tree is clean and no live-run witness stands.

- A held root waits or stands down at the claim step.
- A dirty tree alone does not hold the root for an interactive run on the user's current task branch. That case takes **Kept-branch selection** below. Every other dirty tree still holds the root.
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

- First run the Held-root test above before creating or checking out a branch. If the root is held, wait or stand down without creating a claim. An eligible dirty start uses **Kept-branch selection** instead of this checkout.
- The claim is the branch itself: `git branch <task-branch> <base>` per the resolver's Branch naming and Base-branch resolution rule.
- After creating it, re-read the plan checkbox on the base branch and delete the branch if the task is already done.
- The claim never reuses another run's ended branch. It always starts from the resolved base, so no run stacks on an ended branch's unmerged commits.
- If the root becomes held before checkout, delete the branch this run just created and stand down.

The setup then checks the claimed branch out in the primary checkout. The primary checkout on that claimed branch is the placement root.

- Verify before proceeding that the placement root is on the run's claimed task branch.
- A placement root on any other branch is a setup failure. It stands the run down per the resolver's stand-downs.

## Kept-branch selection

Eligible start: an interactive run, primary placement, the placement root on a non-detached task branch (not the base branch) with a dirty tree. Every other start keeps the Held-root test and the claimed branch checkout above. Unattended runs never take this path.

**Setup.**

- Check all live witnesses first. Hold (wait or stand down, no checkout, no edits) on: another run's manifest or claim for this branch, uncertain ownership, another task's ended branch, an unresolved merge or rebase, or a missing base-tip ancestor check below.
- The plan must be current on the checked-out branch. Require the resolved base tip as an ancestor of `HEAD`. Inspect the base-to-tip diff and history. Accept earlier commits only with evidence they belong to this task (their subjects or paths name this plan). Leave the Phase 3 review range as `run_base..HEAD` of the task's own commits.
- Keep the `exec/<slug>-t<N>` claim as a reservation only: `git branch exec/<slug>-t<N> <base>` atomically, never checked out here. After the claim, rescan other active execution reservations and all live witnesses before publishing the branch-bound manifest, and again after publication before any work. A competitor or unknown reservation means stand down; two distinct starters can both yield. Keep the reservation through pauses so maintenance sees it. Release it (delete the reservation branch) only when this run's reservation is unchanged and unoccupied after a failed start or a verified terminal completion. Preserve an ambiguous reservation for recovery. Never delete the retained task branch.
- Record the actual branch and starting tip in the existing manifest. Preserve `run_base`. Launch rule 1, checkout verification, resume and archive queue continuation use this branch as the placement branch. Before work, and after the user reply, verify the same owner, reservation, branch, expected tip, base checkbox and file state. On a mismatch stop and apply the recovery rules. Close the run before a new queue pick; approval never transfers to a new run.

**Selection.** Before edits, show staged, unstaged and untracked paths separately with their changes. Ask which whole files to include in the next task commit. Offer "none". State that the committed version of a staged file is its final working version, so staged-only edits can be left out. Pause on partial choices or ambiguity. Ownership, ignore and sensitive-data exclusions still apply. Record the choice and, for each selected path, the approved blob, mode and prior index state in existing run notes, never the content of sensitive files. No reply means no commit.

**Overlap.**

- Before each worker, scope expansion and review fix, check overlap. Pause before touching an excluded edit.
- If task edits overlap selected content, show the combined result and ask again.
- Compare staged and working versions with the approved state before staging and committing, even without a pause. On drift stop for a fresh choice.
- Never stash or reset excluded work.

**Selected commit.** The caller hashes each task and approved path into the spec (blob, mode, `index_prior`). Every commit this run makes on a retained branch (Step 1.4 Plain commit, checkpoints, review-iteration commits, launch rule 26, done Step 2) goes through `scripts/selected_commit.py`, even when no edit is excluded.

- Add the approved files once, to the first task commit's inspected and reviewed set. Exclude them from park and ancillary commits. Squash landing rules are unchanged.
- The script uses literal paths and builds a temporary Git index from `HEAD` holding only accepted entries, checks staged blobs and modes against the approved result, runs the pre-commit and commit-msg hooks (never `--no-verify`), and refuses if a hook changed the prepared tree. It never rereads working files.
- Publication happens under the `HEAD` and branch-ref locks and publishes only if the checked-out branch, branch tip and parent still match. If it refuses, no ref or real index changes. Pause and report.
- Afterwards it updates accepted real-index entries under the index lock, only those still in their approved-at-consent state. Newer or foreign index edits survive and are reported as pending. If the lock is busy, the index is untouched and the pending list is reported.
- Recovery: use the boundary record and first-parent history from the recorded start to detect a completed commit before retrying. After a verified interrupted commit, run `selected_commit.py reconcile` only. Ambiguous recovery pauses without replaying consent.
- The task branch stays checked out. Nothing merges into the base branch.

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
