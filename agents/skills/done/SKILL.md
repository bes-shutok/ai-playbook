---
name: done
description: >
  Finalize a development session by running the learn workflow to capture lessons, then committing
  all uncommitted changes on the task branch and closing out per the Project worktree policy
  (under the worktrees resolution, landing that branch on the base branch; under the primary
  resolution, keeping the task branch checked out and reporting it without deleting it). Use when
  the user signals a session is complete (e.g. "done", "commit", "wrap up").
  This skill owns all git commits except learn's own learn-authored skills-repo artifacts
  (the learn skill's placement and skill-placement commit workflow), the release skill's own
  CHANGELOG notes commit (created inside a release run), and the intermediate light boundary's
  parent-owned plain commit with its sanctioned rider commits; other skills (review, etc.)
  make file changes but never commit.
---

# Done

`done` = learn, commit on the task branch, close out. Run learn to capture lessons and commit changes on the task branch. Close out per the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`). Under the worktrees resolution, land that branch on the base branch with `scripts/land_squash.sh`. Under the primary resolution, end at the task-branch commit, keep the branch checked out, and report it without deleting it. Do this for each repository touched in the session. Never report completion while a touched repository remains unverified or uncommitted.

For dated reports or relative dates ("today", "next Monday"), read the current date from the system environment at the start of the task. Do not infer it from conversation timing or a previous filename.

## Invocation (read first)

`done`, `learn`, and `docs-branch` are **markdown skills**, not shell commands. There is no runner for them and no `/learn` executable.

- **Do not** run `done`, `learn`, `docs-branch`, `SKILL.md`, or `/learn` as shell commands.
- **Do not** delegate this workflow to a subagent that tries to exec a skill path.
- **Do** read each skill file (`~/.agents/skills/<name>/SKILL.md`) and execute its steps in **this** agent session.
- **Edit discipline:** Read a file in this session before the first edit to it. Read it again after any external change (a peer commit, a formatter run, a `modified since read` failure).

The workflow is one continuous sequence: learn (Step 1), commit (Step 2), land (Step 3), side repos (Step 4), report (Step 5). After each step, continue to the next without waiting for user input. Stop only when a step fails or needs user clarification. An empty working tree is not a stop condition: still run Step 3 if the task branch has commits that are not on the base branch, and finish with Step 5.

**Uncertain stop handoff:** before you decide that a failure is unrecoverable, invoke `self-heal` under this workflow's existing gates. A learn block (Step 1) stays with the user.

## Configuration (from facts document)

| Key | Purpose | Fallback |
|-----|---------|----------|
| `skills_repo_path` | Path to the skills repository | ask the user |
| `shared_docs_dir` | Shared guidelines repository | skip the side-repo leg |

Landing helper under the worktrees resolution (override with `LAND_SQUASH_SCRIPT` for local testing; unused under the primary resolution):

```bash
"${LAND_SQUASH_SCRIPT:-${HOME}/.ai-playbook/scripts/land_squash.sh}"  # worktrees resolution only
```

## Where the run commits

The run's placement resolves from the project facts' persisted `worktree_policy` key under the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`): under the worktrees resolution agents never commit in the primary checkout, and every run, including a direct-to-base writer (an investigate entry, a backlog capture, a learn artifact, a plan checkpoint), works on its own branch in its own worktree and lands the same way; under the primary resolution the primary checkout is the placement root on the run's task branch, one run holding it at a time. Under the primary resolution, closeout ends at the task-branch commit, keeps the branch checked out, and reports it. A run that started on the base branch in the primary checkout creates a task branch, and a worktree under the worktrees resolution, before its first edit. A subagent or worker at its work boundary returns its learnings and issues to the parent session in its result. It edits no tracked corpus and commits nothing; the parent captures the learnings through `learn` and commits them.

## Step 1: Run Learn

Invoke the `learn` skill. Learn may commit its own artifacts (skills-repo backlog items and skill-placement edits) in the skills repository; that is expected and does not double-commit. Learn's project artifacts stay as working-tree changes on the task branch and go in Step 2.

**If `learn` reports a blocked state** (Step 6.6 user-corpus violation: a strict-tagged `UL#N` lesson without its `**Principle:** Family X` tag, or the gate script returned non-zero), stop and return `blocked` without committing. The operator fixes the user corpus out-of-band, by validator category on each listed `UL#N` (`duplicate` | `untagged` | `multiple-tags` | `invalid-family`):
- `duplicate`: inspect the colliding headings, choose a unique identifier, update same-corpus references by hand, re-run the validator.
- `untagged` / `invalid-family`: classify the lesson via learn/generalize, or run `lessons.py adopt --tag-unclassified <user_corpus>`.
- `multiple-tags`: classify first, then remove the competing family tags so one `**Principle:** Family X` line remains outside fenced blocks, then re-run the validator.

**After learn completes, continue to Step 2.**

## Step 2: Commit on the task branch

Run from the placement root the Project worktree policy resolves: the task worktree under the worktrees resolution, never the primary checkout; the primary checkout on the run's task branch under the primary resolution.

1. Run `git status --short` (untracked included). List the paths this session created or changed.
2. Stage by explicit path only. Never use a directory-wide add. Never stage a gitignored file (use `git rm --cached -- <path>` to untrack a force-tracked one). Never stage or commit another session's paths.
3. Before the commit: run the repository's hygiene checks that apply to the staged set (for example `check-no-em-dash.sh`, the sensitive-data scan, the lesson-scope audit when a project lesson changed). The lesson-scope duplicate audit selects every changed post-edit project block (`check_lesson_scope.py <project_target> <company_master> --focus corpus:<line>` per changed block's current h1/h2 heading line; when `docs/maintenance/lessons/` exists, pass the changed shard file `docs/maintenance/lessons/family-<key>*.md`, or the concatenated shard stream for full scans (`cat docs/maintenance/lessons/*.md`), rather than the slim index file; a removed heading selects the merged block; the no-selector invocation is the full-mode option for complete scans). A duplicate result (exit 1) stops the commit; any checker `WARNING` is a path-resolution failure and stops the commit even when the checker exits 0; exit 2 is a tool error. A duplicated full rule in a lesson stops the commit for the user's classification.
4. For formatting-only candidates, inspect the full per-file diff and revert the formatting-only hunks. `git diff -w` is not enough.
   For skill changes, finish with the [discovery and pre-commit review checks](../how-to-write-skills/SKILL.md#testing-your-skills).
5. Commit with a why-first subject. Use the story key from the branch name when the branch has one; otherwise use a plain descriptive subject. Never add `Co-Authored-By:` trailers and never use `git commit --trailer` for agent attribution. Never use `--no-verify`. Never commit secrets, PII files, or personal or org-specific information into public repositories.
6. A commit reachable from the base branch is never amended. A correction lands as a new commit.
7. Dangling session-owned work (modified, staged, or untracked files the session owns) is a named stop: commit the listed paths or stand down with the list recorded.

When the session used a passive review workflow, report every tracked thread's disposition before completion. A local commit does not replace a required reviewer reply, and a reply does not imply a push.

## Step 3: Land the branch

Under the primary resolution, Step 3 follows the commit-and-report closeout in `agents/skills/execute-plan/worktree-first.md`. Run the repository's required tests on the task branch per the test-scope bullet below. End at the task-branch commit, keep the branch checked out, report it in Step 5, and never delete it. Do not check out the base branch and do not invoke the landing helper.

Under the worktrees resolution, land with the landing helper. It squashes the task branch to one commit, rebases it onto the base branch, runs the tests outside the lock, and then inside the merge lock checks that the primary checkout's `git symbolic-ref HEAD` is `refs/heads/<base>` and runs `git merge --ff-only <branch>`.

```bash
land_squash.sh land <task-branch> --test-cmd "<test command>" [--primary <path>] [--base main]  # worktrees resolution only
```

- Give the test command the repository's own required tests. Default to the full required inventory; narrow it to the changed paths only when the delta touches no witness-pinned surface (a directives record, a digest seal, a baseline blob a named-constant suite pins), since that surface's witness must run, and record any narrowing in the closeout report. When the full run fails, attribute before retrying: a red naming a witness target is real; timeout or collection errors with the delta green standalone are host load, so wait for the load to drop and retry once rather than narrowing.
- For skill changes, include the [pre-landing review check](../how-to-write-skills/SKILL.md#5-finish-with-review) in `--test-cmd` so it checks the prepared tree after each rebase.
- Under the worktrees resolution, if the base branch moved, the primary checkout is dirty on a landed path, or the merge refuses, the helper releases the lock, rebases, tests again, and retries once. After the second failure it stops and reports the branch. Report that branch to the operator. Never force, never retry in a loop, and never edit in the primary checkout.
- A failed run deletes its worktree under the worktrees resolution only after the run's gitignored artifacts are transferred out and verified per the worktree-first standard's transfer-out step; when that transfer cannot be verified, the worktree remains alongside the kept branch. Report the kept branch name and the reason.
- Under the worktrees resolution, after a successful landing, remove the run: transfer out and verify the run's gitignored artifacts exactly per the failed-run bullet's transfer-out step, then remove the run's own worktree and delete the task branch with the safe delete, completing the worktree-first standard's step 6 arm; when the transfer cannot be verified, or the branch still carries commits the base branch lacks, keep both and report the kept branch and the reason; never force; confirm with git worktree list --porcelain that no registration remains. Under the primary resolution, keep the task branch checked out, report it, and never delete it (no run worktree exists). Admission witness: the answered question docs/history/questions/answered/2026-11-29-done-landing-run-tail-retirement.md.
- Under the worktrees resolution, on `needs-operator: lean-check <plan> <measure>` (ask condition A5 of the `root-cause` skill), write or extend the surface's question file with the measured values in `## What I tried`, and run `lint-question` on it. Land that file alone on a `q/<slug>-<date>-<n>` branch through this helper, with a fresh `<n>` for each attempt (that branch carries no plan, so the lean check skips it). After the operator answers, switch the plan to `Resolution: operator` and land again. Under the primary resolution, commit that question file on `q/<slug>-<date>-<n>` and report it per the primary arm.
- When the landing's diff rewrites a directives record, or any other target a named-constant witness pins (this repository's instance: `SANCTIONED_LANDING_SHAS` and `SANCTIONED_PREAMBLE_LANDING_SHAS` in `scripts/test_quota_wall_doctrine.py` over `docs/maintenance/operator-directives.md`), the same change extends each pinning constant by one entry; the join is part of the fix, never a follow-up repair, and the witness suite's red names the constant to extend (lesson 473, `docs/maintenance/development_lessons.md`). A red naming a record this landing never wrote is the adjudication case, not a self-join: revert or take the operator sanction the precedent entries record. Admission witness: docs/history/questions/answered/2026-11-30-directive-join-landing-duty-net-growth.md.
- Under the worktrees resolution, never hand-release another process's merge-lock hold. If the helper reports a held lock, wait or report `blocked` with the holder evidence.
- A personal or pet project is local only (see the global rules). Under the worktrees resolution, the helper lands on the local base branch. Under the primary resolution, closeout stays on the local task branch. Do not fetch or push.

After landing, run the `docs-branch` skill when this repository uses the docs branch and the run produced review or metrics archives. Verify gitignored files are still on disk.

## Step 4: Side repositories

Process each dirty side repo (`skills_repo_path`, `shared_docs_dir`, facts or docs repos) the same way: classify each dirty path as session-attributed or foreign, ask the user before staging each session-attributed path, never stage foreign paths, stage by explicit path, re-run the sensitive-data scan over the staged set, commit on a branch there, and land it the same way when the repo has a worktree workflow. Never push.

## Step 5: Report outcome to the user

Never end `/done` silently. Send a short summary:

- Project repo: under the worktrees resolution, report the landed commit hash, or the kept branch name and reason when landing stopped. Under the primary resolution, report the kept task branch name and commit hash (normal success). Otherwise report **working tree clean** with `git log -1 --oneline`.
- Skills and shared-docs repos: commits created or none.
- If `blocked` at learn or the lesson-scope audit: state why and what the user should run.
- Before a record-bearing claim (a statement about repository state that goes into a durable file), re-derive it with two independent commands (a filesystem probe and a git probe). A mismatch stops the record write.
- Under a standing queue-drain directive, state the turn-end reason: a guard fire, a landing hold, a lane hold, provider rate pressure, or an empty queue. A request for the user to confirm the next plan is not a sanctioned turn end.

## Integration Points

### With `execute-plan` skill
Invoked once per run at the final closeout. Under the worktrees resolution, the landing step retires the run's own worktree and branch per the worktree-first standard's step 6 arm (the landed-tail bullet in Step 3). Under the primary resolution, Step 3 ends at the task-branch commit, keeps the branch checked out, and reports it without deleting it. Execute-plan's teardown contract stays the source of record and this skill adds no duplicated procedure. The caller supplies the plan path, run context, a suggested commit subject, and the preceding-step log paths under `{tmp_dir}/execute-plan/<plan-slug>/`. Intermediate boundaries use the light boundary (execute-plan), not `done`. Read only the logs the caller listed.

### With `receiving-review` skill (review-thread closure gate)
When a review-thread marker (`docs/tmp/review-threads/<session-slug>.json`) whose recorded session identity matches the current session exists, run `python3 scripts/review_thread_gate.py --marker <path>` with an inventory source before Step 3. Exit 1 lists unclosed threads: report blocked and do not report completion. Human-authored threads are never auto-resolved.

### With `release` skill
During a `release` run, done neither commits nor pushes. The release run commits only its own CHANGELOG notes commit.

## Rules

- Always run learn before committing. Never skip learn even if the user says "just commit".
- Stage by explicit path only. Never commit a gitignored file.
- Never commit a new or substantially edited project lesson whose scope audit has not passed.
- Under the worktrees resolution never commit in the primary checkout, and land only with `land_squash.sh` run from the placement root. Under the primary resolution commit in the placement root on the run's task branch. Keep that branch checked out, report it, and never invoke the landing helper or delete the branch. Never force a landing.
- **Visible blocking questions:** print any question that blocks the work in the run output before the workflow depends on the answer. Answer from records when the records can answer.
- Never hardcode personal paths, org domains, or project-specific identifiers in skill files.
- No silent gate-satisfying rewrites of human-authored prose. When a gate fails on prose the user wrote, make only the narrow edit the gate requires, only inside lines this run changed, and report it. When no minimal edit exists, stop and ask. Text you wrote this run is yours to fix.
