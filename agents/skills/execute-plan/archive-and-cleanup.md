## Phase 4: Archive Plan

Archive the completed plan per the `plans` skill lifecycle only after Phase 2 validation, the Phase 3 exit condition, and all task and review-iteration light boundaries are complete. Resolve the destination from the facts document's `{plans_completed_dir}`.

**Follow-up conversion step:** a run ending in a no-candidate outcome or a user-requested follow-up outcome whose result leaves still-viable follow-up work named in its own outputs converts each such item, before the archive move, either into a durable backlog origin carrying a ready-to-dispatch prompt or into a recorded rejected disposition with its ruling evidence. The conversion is a sanctioned non-finding capture source: created items use the `receiving-review` skill's Backlog capture item shape (including its `seen:` and `level:` fields and its recurrence rule). The finding-shaped fields remap for a non-finding lead: the Problem statement is composed as the investigation lead with its evidence pointer, Exact location points at the run outputs naming the lead, and Suggested fix is the ready-to-dispatch prompt; Why not fixed now is replaced by the chosen route (promotion or rejection) with its evidence, and the run's own outputs with the archived plan path substitute for the finding-shaped severity and source-reference fields. The capture hygiene scan runs before an item counts as captured. A follow-up disposition already filed at a pause counts as recorded only where the Park-time record filing paragraph's worktree arm committed the record with its tracked landing path; remaining still-viable follow-up work is verified for coverage rather than re-filed. A primary-placement parked-run filing note is an outstanding obligation, not a recorded disposition: the conversion materializes it (verifies the named record in the tree, or files the durable origin or rejected ruling itself, recording the vehicle) before the receipt refresh. The rejected-disposition arm names its durable home: the archived plan's disposition section (the one same-commit body edit the archive flow already governs, the section the plans lifecycle appends whenever rejected rulings or promotions exist, appended before the move, with the composed rejection rows passing the same capture hygiene scan before the body edit), so the ruling evidence survives session-tmp removal. The conversion step is placed before the `pre_archive_receipt` composition step below: when a disposition completes after the receipt was written, the receipt is refreshed before the commit is requested, so created origin paths are captured in `filed_row_paths` and `declared_paths`; the receipt's `plan_digest` is re-captured over the final plan bytes the archive commit will carry for the archived path after any same-commit plan body edit (the rejected-disposition rows and the promoted-backlog disposition section alike).

Before the archive commit is requested, ensure the run's session state file `{tmp_dir}/execute-plan/<PLAN_SLUG>/runtime_state.json` exists in the shape the closeout gate consumes (`workflow_state`, `tasks`, the run's `plan_slug`); the orchestrator parent owns creating and updating that file during the run (the adapter-backed runtime that previously owned the shape retired 2026-10-12; the session `manifest.md` stays the human-readable resume record and never substitutes for the state file). Then write `pre_archive_receipt` into that state file before the commit is requested: the declared archive pathset as `declared_paths` (the plan source path, the resolved archived destination as `archived_plan_path`, the promoted origin dispositions, and the run's filed-row paths as `filed_row_paths`, taken from the tree and from the session manifest's tracked-landing-path records when the manifest carries them, and the receipt unions the two sources; at closeout the run retires or re-vehicles each tracked-landing-path record its own landing satisfies), the plan digest at pre-archive as `plan_digest` (the sha256 of the active plan bytes before the move), the Phase 2 and Phase 3 evidence pointers as `evidence` (a non-empty list, for example the Phase 2 validation receipt and the Phase 3 exit record paths), and a recorded-at timestamp as `recorded_at`. The declared set handed to the closeout boundary is composed from the receipt's pathset. The runtime state, the receipt, and every boundary row and log the run writes carry the stable tuple (`run_session_id`, exact plan path, registered worktree), so a dead-run conversion re-binds ownership without re-binding the evidence.

The closeout boundary names the same two remedies this phase does. A receipt-free all-tasks-done refusal carries the re-enter-Phase-4 remedy verbatim: "remedy: re-enter the execute-plan continuation and finish Phase 4; the resumable-closeout checkpoint carries the resume". Beside it stands the bounded pre-archive arm: an all-tasks-done state carrying the well-formed `pre_archive_receipt` written above is admitted through the archive-commit closeout with one note naming the receipt and the declared archive destination, so the run's own archive transition never deadlocks against its own gate. A present-but-malformed receipt refuses naming the offending field with the same re-enter-Phase-4 remedy.

Before the archive move, confirm the exec note `<date>-plan-review-<slug>-exec-r<N>.md` that Step 3.5 wrote exists in the resolved reviews home. Run the Question-file closeout duty of agents/skills/plans/plan-lifecycle.md over the plan being archived before the move. Move the plan with `git mv`. Stop if any task checkbox remains unchecked.

Verify the active plan path is gone from the index and the archived path is present. The archive commit must be a rename or explicit source deletion, never an added copy beside a live plan. Include any `plans`-lifecycle promoted backlog disposition in the same commit. A plan header line naming a backlog row (`Backlog origin:`, `Cause evidence:`) keeps that row on disk until this commit; the row deletion is the archive commit own edit (the origin-flip invariant), never a pre-landing rider (lesson #623). Preserve the Phase 4.1 parent rollout tracker procedure below.

### Step 4.1: Update parent rollout tracker (when applicable)

If the plan header references a parent RFC, feature-note, or rollout doc that tracks phase status (look for `RFC:`, `Rollout plan`, or a phase-status table), update that parent artifact in the same change set as the archive move:

- Add a "Phase <N> landed" line in the parent's Status block or rollout table: the line names the phase's repo-relative artifact paths and the landing's subject, never the sha. Committed witness lines (disposition sections and Status lines) name repo-relative paths and dates, never a landing digest; the digest belongs to the commit message and the session-side receipts.
- Replace any "Phase <N> plan: <path>" link with the `completed/` path.
- Add review-rN links if the plan went through Phase 3.
- If a "NEXT:" pointer exists, advance it to the following phase.

Rationale: the parent rollout doc is the source of truth for "which phases have landed"; archiving the plan without updating it leaves a stale tracker and forces future agents to reconstruct status from git history. (Family D: single source of truth.)

Skip Step 4.1 when the plan has no parent rollout doc (standalone plan, no RFC reference).



### Bad-archive recovery (path-integrity failure)

When the active plan is missing from its resolved plans directory or sits outside it, run the pre-archive stage with the suspected path: the blocked reason (`unsupported archive location`) names the offending path. Record the relocation in `manifest.md`, then restore the plan to the supported active or completed path according to its actual evidence. Treat a move performed `without a gate receipt` as unsupported: the plan stays active and the ordered transition above re-runs from step 1. Never delete the plan and never rewrite its body to hide the lifecycle error.

**Terminal receipt (landed-archive verification):** before writing `terminal_receipt` into the session state file, verify the landed archive against the receipt's own records: the archived destination (`archived_plan_path`) exists and its bytes re-hash to the receipt's `plan_digest` in the working tree AND in the commit tree (the archive commit's HEAD entry names the recorded destination and its committed bytes re-hash to the digest: the archive is a landed commit, never working-tree residue the receipt claims landed). Record the archive commit sha into the receipt record as `last_commit_sha`, resolved at use (`git rev-parse HEAD`), never transcribed by hand. On the first unmet condition (the destination absent from the commit tree, or a digest mismatch in either tree), stop before writing `terminal_receipt` and name the resume remedy: "re-enter the execute-plan continuation and finish Phase 4; the resumable-closeout checkpoint carries the resume". The archive commit must land before the terminal receipt.

When Phase 4 completes, proceed to Phase 5.

## Phase 5: Remove session tmp files (success only)

Delete the execute-plan session directory **only after the full workflow succeeded**. This is the last orchestrator step. A run paused by the Budget gate never reaches Phase 5; tmp cleanup stays skipped until a resumed run completes the full workflow.

**Post-landing continuation duty:** after the closeout checks, an interactive turn follows the maintenance skill's execution-lane interactive continuation rule, defaulting to the closing report that names the next most urgent eligible open plan plus a ready-to-send continuation ask, and proceeding to the next most urgent eligible open plan only when a live continuation directive governs the session; the post-landing continuation duty references the rule and does not restate its conditions.

**Success checklist (all must be true before removal):**

1. Every plan task checkbox is `[x]`, with deferred items carrying their recorded disposition.
2. Phase 2 final validation passed with fresh output.
3. Phase 3 satisfied its documented exit condition on the current digest, or the user explicitly accepted a documented stop.
4. Every task and review iteration that changed files completed its required light boundary.
5. The plan is archived at the resolved completed path.
6. Placement closeout checks passed and every creation site the run created is verified removed, deliberately kept and reported in the completion report, or relocated per the exit-path audit: the worktree registration, the task branch, the gitignored artifact copies, scratch directories, and scratch git repositories. Under the worktrees resolution, the landing succeeded, worktree transfer-out verified the artifact copies in the primary checkout, the worktree registration and task branch were deleted, and every scratch directory and scratch git repository the run created is verified removed, deliberately kept and reported, or relocated. Under the primary resolution, the commit-and-report closeout completed with the task branch kept checked out and reported (never deleted, and no worktree or artifact copy exists), and every scratch directory and scratch git repository the run created is verified removed, deliberately kept and reported, or relocated.
7. Required review records, implementation logs, and telemetry have been preserved or migrated to their durable homes.

**If any item is false**, do not claim success or remove tmp files; preserve them for resumption. Continue the next authorized closeout action; if an evidenced obstacle blocks it, invoke `self-heal` before stopping. User-only decisions, failed integrity gates, and retained worktree/branch dispositions keep their existing outcomes.

**Exec-review note existence (before the final closeout's boundary closes):** every exec-review record the closeout claims (the review round the run's commit message names) must exist under `{reviews_dir}` in the primary checkout before the boundary closes. On a worktree placement, the run's review records migrate per the Transfer-out implementation before the check runs. A claimed record with no bytes behind it blocks completion: land or restore it, or record the reconstruction explicitly in the commit-visible record.

**Closeout gate:** Before Phase 5 cleanup, verify from repository state that the plan is archived, every task's and review iteration's `task_boundary:` manifest row is recorded, final validation and review exit conditions passed. Record the archived-plan path and final commit identity in `manifest.md`. This audit record does not replace any task, review, landing, or archive gate.

**Filed-row reconciliation (fail closed):** reconcile the receipt's `filed_row_paths` against `git status --short`: a run-filed durable row must land in the run's own archive transition (tracked in the tree) or carry a recorded tracked landing path; an untracked owned filing with no recorded tracked landing path fails the closeout. The tracked-landing-path record is the sanctioned alternative disposition (it names where and when the filing lands), never a second untracked terminal state. An owned filing failing this reconciliation blocks Phase 5 like any other false checklist item: preserve the session tmp files for resume.

**Exit-path throwaway-script cleanup (every terminal exit, not just success):** The success-only gate above is correct for `.md` logs (which have resume/`learn` value), but it is the wrong gate for throwaway scripts and scratch data. On ANY terminal exit (user interrupt, bounded intermediate-review stop, handoff, crash) where Phase 5 success cleanup did not run, the orchestrator (or the operator before the next `docs-branch` sync) must audit every place the run created state, not only `{tmp_dir}/execute-plan/<PLAN_SLUG>/`, for the throwaway `.py`/`.sh`/`.csv`/`.txt`/`__pycache__` files and scratch dirs such as `mutant-*` / `mutants/` (the session-directory classes this audit already covers), plus scratch directories and scratch git repositories wherever the run created them, and either delete them or relocate them to repo-root `tmp/` per `agent_workflow_guidelines.md` §50.3.1; the worktree registration, the task branch, and the gitignored artifact copies appear here only as cross-references to their owners (the Success checklist's placement closeout item and the Worktree-first standard's transfer-out-and-deletion), never as new audit duties. Reason: `docs-branch` is add-only and prunes only narrow ephemeral classes (stale cf-out snapshots, `__pycache__`, dirs orphaned by a completed doc-hierarchy migration), so throwaway state riding with the `.md` logs still lands on the docs branch and persists there until a later sweep, which is why the terminal-exit audit remains required. Keep the `.md` logs and `manifest.md`; drop the scripts, the scratch directories and trees, and any scratch git repository the run created (delete, or relocate to repo-root `tmp/` per `agent_workflow_guidelines.md` §50.3.1, as above).

**Worktree closeout (before any removal):** under the worktrees resolution, the run's worktree closeout is the Worktree-first standard's **Transfer-out-and-deletion implementation** (lifecycle steps 5 and 6). Under the worktrees resolution, after the landing (`land_squash.sh`, the done skill's Step 3) succeeded, the owning orchestrator copies the gitignored run artifacts to the primary checkout and verifies each copy with `cmp`, then removes the worktree (`git worktree remove`) and removes the landed task branch (`git branch -d`), and confirms in the final report that both owned creation sites, the worktree registration and the task branch ref, are gone. A copy failure keeps the worktree and its branch and reports the stranded paths. A stopped landing keeps the branch: under the worktrees resolution the run deletes its worktree after the transfer check and reports the kept branch name to the operator. Never delete a branch whose commits are not on the base branch except by this paragraph's kept-branch rule. Under the primary resolution, closeout follows the commit-and-report closeout in `agents/skills/execute-plan/worktree-first.md`. No run worktree transfer or removal runs, and no branch deletion runs. The orchestrator keeps the task branch checked out and reports it in the final report as normal success. A run that has no covering plan follows the same steps without plan artifacts. When this closeout answers a cleanup request spanning multiple resources, its report follows the Resource cleanup disposition contract (`## Resource cleanup disposition` in agents/skills/self-heal/SKILL.md).


**Removal (orchestrator runs directly; not a sub-agent; only after the closeout checks pass):** the removal is a path-guarded filesystem operation, never a recursive shell command: guarded command executors refuse blanket recursive deletion (witnessed 2026-11-21, a terminal closeout's cleanup delayed until a path-guarded removal was derived), so validate the exact run-scoped path first - the target is not a symlink, its resolved parent directory equals the configured execute-plan session root (`{tmp_dir}/execute-plan` resolved), and its final component equals this run's `<PLAN_SLUG>` - then remove only that directory with the runtime's supported filesystem operation and verify absence. A validation failure keeps the directory and reports the mismatch; never fall back to a broader command.

```bash
TMP_DIR="{tmp_dir}/execute-plan/<PLAN_SLUG>"
# Path-guarded removal: non-symlink target, resolved parent is the configured
# execute-plan directory, final component is this run's slug; then verify absence.
python3 - "$TMP_DIR" <<'PY'
import os, shutil, sys
target = sys.argv[1]
run_root = os.path.realpath("{tmp_dir}/execute-plan")
if not os.path.lexists(target):
    print("already absent:", target)  # idempotent success, not a refusal
    sys.exit(0)
if os.path.islink(target) or not os.path.isdir(target):
    sys.exit(f"refusing: target is a symlink or not a directory: {target}")
if os.path.realpath(os.path.dirname(target)) != run_root:
    sys.exit(f"refusing: resolved parent is not the execute-plan root: {target}")
if os.path.basename(target) != "<PLAN_SLUG>":
    sys.exit(f"refusing: final component is not this run's slug: {target}")
shutil.rmtree(target)
print("removed", target)
PY
test ! -e "$TMP_DIR" && echo "tmp cleanup OK"
```

**Verify:**

```bash
test ! -e "{tmp_dir}/execute-plan/<PLAN_SLUG>" && echo "tmp cleanup OK"
```

Report successful plan completion to the user, including the verified archive and commit identities, the Phase 3 fixed, dropped, and backlogged findings tally (backlog item paths for valid not-related findings not fixed on the branch), and that session tmp logs and any review diff snapshots under `{tmp_dir}/execute-plan/<PLAN_SLUG>/` were removed. Under the primary resolution, include the kept task branch name in the completion report. The exit report and any user-facing completion summary must carry every `release blocker owned elsewhere` row from the staging doc's `## Release-gate ledger` verbatim (the ledger is a handoff artifact, never authorization to expand the plan). Leave review staging docs under `{reviews_dir}` for their separate lifecycle. Name the substantive change evidenced by landed paths and the plan's `Outcome` and `Observable witness`, including deliberate removals; state when no implementation was produced.

**Queue-drain continuation (standing execution directive):** claim the next task by its task branch (`git branch exec/<plan-slug>-t<N> <resolved-base>`, the base per the **Base-branch resolution rule** (`agents/skills/execute-plan/worktree-first.md`); an existing branch means another run holds it, so stop) and execute it with the full execute-plan flow. Close out per the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`). Land with `scripts/land_squash.sh` under the worktrees resolution. Under the primary resolution, commit on the task branch, keep it checked out, and report it. Stop on an empty queue, a guard fire, or a user interrupt; never stop to ask for confirmation.

