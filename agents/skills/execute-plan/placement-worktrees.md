<!-- Worktrees placement module: loaded ONLY after worktree-first.md resolves the worktrees resolution; it never requires placement-primary.md. -->

Worktree-first.md resolves the placement and dispatches here. This module carries the whole worktrees lifecycle and adds no primary-resolution rule. Under the worktrees resolution, the primary checkout changes only when the landing helper runs `git merge --ff-only` inside the merge lock.

## Lifecycle

1. **Claim and create the worktree.**

   - Run `git branch <task-branch> <base>`. After it succeeds, re-read the plan checkbox on the base branch.
   - Delete the new branch if the task is already done.
   - Create the worktree with `git worktree add <path> <task-branch>`.
   - Verify before proceeding that the worktree is on its named branch and not a detached HEAD.
   - A detached worktree or missing named branch is a worktree creation failure.
   - Put the path outside the primary checkout and outside every other repository. Keep it unique per run.
   - Location rule: use the facts key `worktree_root` when it exists. Without the key, fall back to a sibling of the primary checkout, unique per run.
   - Before you create a worktree, run `git worktree list --porcelain` and look for one already bound to the same plan, run, or entry.
   - Adopt it under the adoption rule below, or stand down when a live peer holds it.
   - A worktree with uncommitted edits, or with a commit that is not yet on the base branch, is a live peer hold.
   - Report the worktree path and branch name.

2. **Transfer the inputs in.**

   - Copy the run's gitignored inputs into the worktree before any work (see Transfer-in implementation below).

3. **Work in the worktree, on its branch.**

   - Capture the primary baseline (branch, commit, index, unstaged and untracked paths) before setup and the task baseline before edits. After setup and each shell reset, verify the write root and branch. At each handoff state the location, the commit state and what remains.
   - Make all edits and commits there. Make checklist-only progress edits there too.
   - On discovering edits on primary, disclose the paths and state at once and keep the baseline. Copy only provably owned changes to a clean task destination, verifying bytes, modes and staging. On overlap, a missing baseline or a changed destination, leave both versions and name the blocker. Restoring a duplicate on primary needs the operator's informed override and a fresh identity and content check.
   - Use minimal synthetic data. Record the exact paths this run created and dispose of only those when released, also on failure, never following links. Keep archives, shared or changed paths, links of uncertain destination and recovery material. Never scan a shared root for candidates.
   - Do not create a worktree only for a progress edit.
   - A plan checkpoint commit (`wip:`) stays on the authoring branch.

4. **Land.**

   - Run `land_squash.sh land <task-branch> --test-cmd <cmd>` from the done skill (Step 3).
   - The helper squashes the branch to one commit and rebases it onto the base branch.
   - It runs the tests outside the lock. Inside the merge lock it checks that the primary checkout is on the base branch and runs `git merge --ff-only`.
   - When the base branch moved, the primary checkout is dirty on a landed path, or the merge refuses, it releases the lock.
   - It then rebases, tests again, and retries once. After the second failure the run stops and reports the kept branch to the operator.
   - Never force, and never edit the primary checkout by hand. The helper's dirty-path refusal still stands at landing.

5. **Transfer the artifacts out and verify.**

   - Before cleanup, copy the run's gitignored artifacts from the worktree to the primary checkout's homes and verify each copy is byte-equal (`cmp`).
   - The artifacts are the review records, telemetry, and the metrics archive copy.
   - Gitignored artifacts never ride the branch, so the primary checkout is their only durable home.
   - Never overwrite a newer primary-home file. A failed copy is reported, never dropped silently.

6. **Delete after verification.**

   - After a landed run and a verified transfer, run `git worktree remove <path>` and `git branch -d <task-branch>`.
   - A failed or stopped run deletes its worktree and keeps its branch, after step 5 passes for its artifacts.
   - Report the kept branch to the operator.
   - Never delete a branch whose commits are not on the base branch except as this step states.

## Provisioned-worktree adoption

When the session already runs inside a worktree provisioned for it, adopt it instead of creating a second one.

Verify all of these, and stand the run down on any failure:

- It is a linked worktree: `git rev-parse --git-dir` and `git rev-parse --git-common-dir` resolve to different paths.
- It is on a branch (not detached) named as in Branch naming, or ordered by the dispatching payload.
- It has no tracked dirt (`git status --porcelain --untracked-files=no` is empty).
- No other live run names the same worktree.
- Its gitignored inputs (the facts file) are absent or byte-identical to the primary checkout's source.

## Transfer-in implementation

A fresh worktree starts with empty gitignored directories. Copy the run's gitignored inputs in from the worktree root before any work.

Copy the facts file (no clobber) from the primary checkout, and create the run's reviews and tmp directories empty.

Resolve `reviews_dir` and `tmp_dir` from the facts file's TOML fence. Refuse the run when one is missing or empty.

When the run has a named plan whose header carries the `Plan review record:` series line, copy that series' records into the worktree's reviews home.

- Match records by plan slug and round suffix with no date pin (`*plan-review-<plan-slug>-r*.md`).
- Also copy the bounded legacy tokened form (`*plan-review-<plan-slug>-p*-r*.md`) that review-staging documents use.
- Review records take their review day, so a certifying round can sit outside the header's date pin.
- Copying by the header glob alone loses it. Nothing else is copied.

A run with no named plan leaves the reviews home empty.

- The run's own staging records land there as produced.
- They move to the primary checkout's homes at closeout per the transfer-out step below.

```bash
if [ -f .git ]; then
  PRIMARY="$(git worktree list --porcelain | sed -n 's/^worktree //p' | head -1)"
  mkdir -p .ai-playbook
  test -f .ai-playbook/facts.md || cp "$PRIMARY/.ai-playbook/facts.md" .ai-playbook/facts.md
  # Resolve REVIEWS_DIR_CFG, TMP_DIR_CFG from .ai-playbook/facts.md; exit 1 when one is empty.
  mkdir -p "$REVIEWS_DIR_CFG" "$TMP_DIR_CFG"
fi
```

## Transfer-out-and-deletion implementation

Before removing a worktree, copy every gitignored run artifact it created or changed to the primary checkout.

- Copy to the same relative path under the primary homes, with `cp -p`, and never overwrite a newer file.
- Verify each pair with `cmp`, and write the list of copied paths in the session manifest.
- Do this before step 4 when the run parks with its worktree standing, so the resume contract survives worktree loss.
- If the primary checkout is mid-merge or mid-rebase, wait and retry.
- Remove the worktree only after every pair verifies.
- Report the first mismatch and keep the worktree and its branch.

Before removal, run `git status --porcelain` in the worktree.

A worktree with uncommitted owned files is not removed.

- Make a `wip:` checkpoint commit on the task branch (it stays on that branch), or copy the file to its primary home first.

## Stand-downs (fail closed, worktrees resolution)

- A worktree creation failure stands the run down without writing anything.
- A transfer-out verification failure keeps the worktree and its branch and reports the stranded path.
- A stopped landing keeps the branch and reports it to the operator.

## Park-time record filing (worktrees arm)

The shared Park-time record filing paragraph in `run-setup.md` owns pause-time commits and durable-vehicle rules. This arm adds only the worktrees Phase 4 disposition.

- Phase 4 counts a follow-up as filed only when a pause commit landed it on the run branch with a tracked landing path.
- Remaining still-viable follow-up work is verified for coverage rather than re-filed.

## Second-worktree consult

When the session is not already inside a worktree, consult the session manifest's identity block before creating one.

- A `run_worktree` identity field naming an existing worktree of this run re-enters through the provisioned-worktree adoption rule instead of a second creation.
- This consult stays dormant until the manifest identity block lands by its own closeout-group plan.

## Empty worktree stand-down removal

A run that stands down before its first plan-file write also removes its own empty worktree and branch.

## Landing and removal (done Step 3, worktrees arm)

The done skill's Step 3 runs `## Lifecycle` steps 4 through 6 from the placement root with these Step 3 rules.

- Inside the merge lock, the helper verifies `git symbolic-ref HEAD` is `refs/heads/<base>` before `git merge --ff-only <branch>`.
- Resolve the landing helper with `"${LAND_SQUASH_SCRIPT:-${HOME}/.ai-playbook/scripts/land_squash.sh}"`. Override `LAND_SQUASH_SCRIPT` for local testing only.
- Never force, never retry in a loop, and never edit in the primary checkout.
- Never hand-release another process's merge-lock hold. If the helper reports a held lock, wait or report `blocked` with the holder evidence.

After a successful landing, run `## Lifecycle` steps 5 and 6 to transfer artifacts out and delete the worktree and branch.

- After helper success and before teardown, capture the owned task branch tip and tree, and confirm with `git merge-base --is-ancestor` that the primary, on the expected base, contains the tip. Report that tested commit even when a peer advanced the base. On uncertain ownership or ancestry keep the branch and investigate.
- Reconcile the remaining known temporary paths and verify required evidence at its destination before teardown. On a transfer failure keep the source and pause teardown. Afterward compare baseline dirt, registration, directory and branch; an unverifiable result is unresolved. Never retry a successful squash to repair cleanup.
- When the transfer cannot be verified, or the branch still carries commits the base branch lacks, keep both and report why.

Admission witness: the answered question docs/history/questions/answered/2026-11-29-done-landing-run-tail-retirement.md.
