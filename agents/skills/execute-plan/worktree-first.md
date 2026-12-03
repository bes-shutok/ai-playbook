<!-- Worktree-first standard: the canonical lifecycle of a run worktree. Consumers reference it; they do not restate it. -->

Every plan-authoring and plan-execution run, and every other run that writes tracked files (investigate entries, backlog capture, learn artifacts, plan checkpoints), resolves its placement from the project facts' persisted `worktree_policy` key under the Project worktree policy below: under the worktrees resolution the run works in its own worktree on its own branch, and under the primary resolution it works in the primary checkout on its task branch with no run worktree. Under the worktrees resolution the primary checkout changes only when `scripts/land_squash.sh` runs `git merge --ff-only` inside the merge lock.

## Terms

- **Primary checkout**: the repository root checkout; under the worktrees resolution it sits on the base branch between runs, and under the primary resolution it stays on the ended run's task branch between runs, until the next claim checks out that run's own new branch.
- **Task branch**: the run's own branch. Execution: `exec/<plan-slug>-t<N>`. Authoring: `plan/<slug>`. Other runs: a short unique name such as `work/<slug>`.
- **Claim**: the task branch itself. `git branch <name> <base>` is the claim. Git refuses when the branch exists, and a refused run stands down and writes nothing.

## Lifecycle

1. **Claim and create the worktree.** Run `git branch <task-branch> <base>`. After it succeeds, re-read the plan checkbox on the base branch and delete the new branch if the task is already done. Create the worktree with `git worktree add <path> <task-branch>` at a path outside the primary checkout and outside every other repository, unique per run (use the facts key `worktree_root` as the location rule when it exists). Report the worktree path and branch name. Before you create a worktree, run `git worktree list --porcelain` and look for one already bound to the same plan, run, or entry. Adopt it under the adoption rule below, or stand down when a live peer holds it. A worktree with uncommitted edits, or with a commit that is not yet on the base branch, is a live peer hold.
2. **Transfer the inputs in.** Copy the run's gitignored inputs into the worktree before any work (see Transfer-in implementation).
3. **Work in the worktree, on its branch.** Make all edits and commits there. Make checklist-only progress edits there too. Do not create a worktree only for a progress edit. A plan checkpoint commit (`wip:`) stays on the authoring branch.
4. **Land.** Run `land_squash.sh land <task-branch> --test-cmd <cmd>` from the done skill (Step 3). The helper squashes the branch to one commit, rebases it onto the base branch, runs the tests outside the lock, and inside the merge lock checks that the primary checkout is on the base branch and runs `git merge --ff-only`. When the base branch moved, the primary checkout is dirty on a landed path, or the merge refuses, it releases the lock, rebases, tests again, and retries once. After the second failure the run stops and reports the kept branch to the operator. Never force, and never edit the primary checkout by hand. A dirty primary path reached through a linked location (a runtime twin symlinked into the primary checkout) is the run's attributed copy, not foreign dirt, when the linked location resolves to that exact primary path and the copy's full bytes equal the run branch's version of the same path. Such a copy is a sanctioned in-flight sync preserved through the worker phases. The helper's dirty-path refusal still stands at landing. An authorized in-lock reconciliation, when one exists, re-verifies both conditions, restores only the attributed path, and verifies the restored copy against the landed bytes afterward; with no such operation available the run reports the hold and preserves the copy. Bytes that differ, an unrelated path, or an unresolved link keep the existing foreign-dirt adjudication.
5. **Transfer the artifacts out and verify.** Before cleanup, copy the run's gitignored artifacts (review records, telemetry, the metrics archive copy) from the worktree to the primary checkout's homes and verify each copy is byte-equal (`cmp`). Gitignored artifacts never ride the branch, so the primary checkout is their only durable home. Never overwrite a newer primary-home file. A failed copy is reported, never dropped silently.
6. **Delete after verification.** After a landed run and a verified transfer, run `git worktree remove <path>` and `git branch -d <task-branch>`. A failed or stopped run deletes its worktree and keeps its branch, after step 5 passes for its artifacts. Report the kept branch to the operator. Confirm with `git worktree list --porcelain` that no registration remains. Never delete a branch whose commits are not on the base branch except as this step states.

## Project worktree policy

The persisted project facts key `worktree_policy` selects the placement resolution: `"worktrees"` keeps the lifecycle above (the run's worktree is the placement root, and the provisioned-worktree adoption rule below is a worktrees-resolution arm); `"primary"` keys the primary checkout as the placement root on the run's task branch with no run worktree, one run holding the placement root at a time while other runs wait or stand down at the claim step; an absent key keeps the documented consumer defaults (ordinary work in the primary checkout, plan lanes in worktrees). The facts keys `base_branch` and `worktree_root` keep their meanings under every resolution. Held-root test (claim step, primary resolution): the placement root reads free only when its tree is clean and no live-run witness stands. Any live-run witness or any uncommitted work holds the root, and a held root waits or stands down at the claim step. For `execute-plan`, the witness is the manifest `{tmp_dir}/execute-plan/<PLAN_SLUG>/manifest.md` with `run_branch` matching the checked-out branch. It holds while `workflow_state` is not `terminal` (the state table in `invocation-and-orchestration.md`); stamp age does not decay this witness, because budget pauses outlast two hours, and a dead run's non-terminal manifest resolves through the recovery path instead. For `plans`, the witness is a `plan/<slug>` branch `HEAD` carrying a `wip:` commit made within two hours. The root also stays held when `{tmp_dir}/plan-requirements-<slug>.md` changed within two hours before any non-`wip:` closeout commit. For `maintenance`, the witness is a `children[]` entry matching the branch whose primary-resolution completion evidence is absent per `failure-cap.md`. These witnesses use existing runtime surfaces only; `done-lock.sh` is not one, because it governs only release and docs-branch runs. Landing under the worktrees resolution always runs through `scripts/land_squash.sh` and its merge lock from the placement root. Under the primary resolution the closeout commits on the task branch, keeps it checked out, and reports the branch. No primary closeout step checks out the base branch or invokes the helper. The helper never runs under the primary resolution, because its merge lock requires the primary checkout on the base branch. Direct-to-base writers (investigate entry files, backlog capture, learn, and plan checkpoint commits) follow the same resolution. Under the worktrees resolution they land the same way as lifecycle step 4. Under the primary resolution they end with the same commit-and-report closeout on their own task branch. No class of edit is exempt.

## Provisioned-worktree adoption

When the session already runs inside a worktree provisioned for it, adopt it instead of creating a second one. Verify all of these, and stand the run down on any failure:

- It is a linked worktree: `git rev-parse --git-dir` and `git rev-parse --git-common-dir` resolve to different paths.
- It is on a branch (not detached) named as in Branch naming, or ordered by the dispatching payload.
- It has no tracked dirt (`git status --porcelain --untracked-files=no` is empty).
- No other live run names the same worktree.
- Its gitignored inputs (the facts file) are absent or byte-identical to the primary checkout's source.

## Transfer-in implementation

A fresh worktree starts with empty gitignored directories. From the worktree root, copy the facts file (no clobber) from the primary checkout, and create the run's reviews and tmp directories empty. Resolve `reviews_dir` and `tmp_dir` from the facts file's TOML fence and refuse the run when one is missing or empty. When the run has a named plan whose header carries the `Plan review record:` series line, copy the primary checkout's review records for that series into the worktree's reviews home, matched by plan slug and round suffix with no date pin (`*plan-review-<plan-slug>-r*.md`, plus `*plan-review-<plan-slug>-p*-r*.md` for the bounded legacy tokened form review-staging documents): review records take their review day, so a certifying round can sit outside the header's date pin, and copying by the header glob alone loses it; nothing else is copied. A run with no named plan leaves the reviews home empty: the run's own staging records land there as produced and move to the primary checkout's homes at closeout per the standard's transfer-out step.

```bash
if [ -f .git ]; then
  PRIMARY="$(git worktree list --porcelain | sed -n 's/^worktree //p' | head -1)"
  mkdir -p .ai-playbook
  test -f .ai-playbook/facts.md || cp "$PRIMARY/.ai-playbook/facts.md" .ai-playbook/facts.md
  # Resolve REVIEWS_DIR_CFG, TMP_DIR_CFG from .ai-playbook/facts.md; exit 1 when one is empty.
  mkdir -p "$REVIEWS_DIR_CFG" "$TMP_DIR_CFG"
fi
```

When the readiness gate reports a missing plan, the plan bytes are on an unlanded authoring branch: cherry-pick only the plan-authoring commit onto the run branch, drop sibling plan files from it, and run the gate again. When no single worktree matches `plan/<slug>`, report and stop for the operator.

An operator-provided input that a plan declares is delivered by the operator to `{tmp_dir}/execute-plan/<PLAN_SLUG>/` in the primary checkout before the consuming task. The run reads it there, records fields it cannot verify as unavailable, and keeps the plan's own stop response when the input is absent.

## Transfer-out-and-deletion implementation

Before removing a worktree, copy every gitignored run artifact it created or changed to the primary checkout (same relative path under the primary homes, `cp -p`, no overwrite of a newer file), verify each pair with `cmp`, and write the list of copied paths in the session manifest. Do this before step 4 when the run parks with its worktree standing, so the resume contract survives worktree loss. If the primary checkout is mid-merge or mid-rebase, wait and retry. Remove the worktree only after every pair verifies. Report the first mismatch and keep the worktree and its branch.

Before removal, run `git status --porcelain` in the worktree. A worktree with uncommitted owned files is not removed: make a `wip:` checkpoint commit on the task branch (it stays on that branch) or copy the file to its primary home first.

## Stand-downs (fail closed)

- A worktree creation failure stands the run down without writing anything.
- A transfer-out verification failure keeps the worktree and its branch and reports the stranded path.
- A stopped landing keeps the branch and reports it to the operator.

## Branch naming

Authoring: `plan/<slug>`. Execution: `exec/<plan-slug>-t<N>`. Other runs: `work/<slug>`.

## Base-branch resolution rule

The base branch is the confirmed `base_branch` fact (TOML key in `.ai-playbook/facts.md`) or the owning skill configuration's equivalent. Never hardcode a repository name in shared prose and never derive it from a project class or root. The confirmed base governs worktree creation and every landing, whatever the operator's checkout state is. When the value cannot be resolved, stand the run down like a creation failure and route the missing fact through the `bootstrap-ai-playbook` profile interview. The run resumes only after the fact exists. The maintenance payloads pin the default branch.

## Reference contract

The plans skill's authoring placement setup, the done skill's landing step, and the maintenance child payloads run under this standard and do not restate its steps. Each carries only its payload-critical literals. When this section changes, update the consumers by reference.
