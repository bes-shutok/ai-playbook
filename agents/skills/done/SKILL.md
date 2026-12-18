---
name: done
description: >
  Finalize a development session by running the learn workflow to capture lessons, then committing
  all uncommitted changes on the task branch and closing out per the Project worktree policy. Use
  when the user signals a session is complete (e.g. "done", "commit", "wrap up").
  This skill owns all git commits except learn's own learn-authored skills-repo artifacts
  (the learn skill's placement and skill-placement commit workflow), the release skill's own
  CHANGELOG notes commit (created inside a release run), and the intermediate light boundary's
  parent-owned plain commit with its sanctioned rider commits; other skills (review, etc.)
  make file changes but never commit.
---

# Done

`done` = learn, commit on the task branch, close out. Run learn to capture lessons and commit changes on the task branch. Resolve closeout via the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`) and load only the matching placement module (`placement-worktrees.md` or `placement-primary.md`). Do this for each repository touched in the session. Never report completion while a touched repository remains unverified or uncommitted.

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

Placement-specific landing helpers live in the loaded placement module resolved via `agents/skills/execute-plan/worktree-first.md`.

## Where the run commits

The run's placement resolves from `worktree_policy` via the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`), loading only the matching placement module. Every run, including direct-to-base writers (investigate entries, backlog capture, learn artifacts, plan checkpoints), follows that loaded placement module. A run starting on the base branch sets up its task branch and resolved placement before its first edit. A subagent or worker at its work boundary returns its learnings and issues to the parent session in its result. It edits no tracked corpus and commits nothing; the parent captures the learnings through `learn` and commits them.

## Step 1: Run Learn

Invoke the `learn` skill. Learn may commit its own artifacts (skills-repo backlog items and skill-placement edits) in the skills repository; that is expected and does not double-commit. Learn's project artifacts stay as working-tree changes on the task branch and go in Step 2.

**If `learn` reports a blocked state** (Step 6.6 user-corpus violation: a strict-tagged `UL#N` lesson without its `**Principle:** Family X` tag, or the gate script returned non-zero), stop and return `blocked` without committing. The operator fixes the user corpus out-of-band, by validator category on each listed `UL#N` (`duplicate` | `untagged` | `multiple-tags` | `invalid-family`):
- `duplicate`: inspect the colliding headings, choose a unique identifier, update same-corpus references by hand, re-run the validator.
- `untagged` / `invalid-family`: classify the lesson via learn/generalize, or run `lessons.py adopt --tag-unclassified <user_corpus>`.
- `multiple-tags`: classify first, then remove the competing family tags so one `**Principle:** Family X` line remains outside fenced blocks, then re-run the validator.

**After learn completes, continue to Step 2.**

## Step 2: Commit on the task branch

Run from the placement root resolved by the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`) and its loaded placement module.

1. Run `git status --short` (untracked included). List the paths this session created or changed.
2. Stage by explicit path only. Never use a directory-wide add. Never stage a gitignored file (use `git rm --cached -- <path>` to untrack a force-tracked one). Never stage or commit another session's paths.
3. Before the commit: run the repository's hygiene checks for the staged set, including the sensitive-data scan and the lesson-scope audit when a project lesson changed. For the em-dash scan, follow the repository's `docs/AGENTS.md` Em dashes rule if present. Otherwise use the pre-commit scan in `agent_workflow_guidelines.md` §39.4. The sensitive-data scan skips its content arms only when repo facts resolve `artifact_visibility` to `private` (case-insensitive) for any project type. It stays strict for public, absent, malformed, or unrecognized values. Its commit-message attribution audit and skills-repository hygiene scan still run for every profile, private included. The lesson-scope duplicate audit selects every changed post-edit project block (`check_lesson_scope.py <project_target> <company_master> --focus corpus:<line>` per changed block's current h1/h2 heading line; when `docs/maintenance/lessons/` exists, pass the changed shard file `docs/maintenance/lessons/family-<key>*.md`, or the concatenated shard stream for full scans (`cat docs/maintenance/lessons/*.md`), rather than the slim index file; a removed heading selects the merged block; the no-selector invocation is the full-mode option for complete scans). A duplicate result (exit 1) stops the commit; any checker `WARNING` is a path-resolution failure and stops the commit even when the checker exits 0; exit 2 is a tool error. A duplicated full rule in a lesson stops the commit for the user's classification.
4. For formatting-only candidates, inspect the full per-file diff and revert the formatting-only hunks. `git diff -w` is not enough.
   For skill changes, finish with the [discovery and pre-commit review checks](../how-to-write-skills/SKILL.md#testing-your-skills).
5. Commit with a why-first subject. Use the story key from the branch name when the branch has one; otherwise use a plain descriptive subject. Never add `Co-Authored-By:` trailers and never use `git commit --trailer` for agent attribution. Never use `--no-verify`. Never commit secrets, PII files, or personal or org-specific information into public repositories.
6. A commit reachable from the base branch is never amended. A correction lands as a new commit.
   On a kept branch (`agents/skills/execute-plan/placement-primary.md` **Kept-branch selection**), commit through `scripts/selected_commit.py` with the approved set from the run notes. Excluded pre-existing edits stay staged or unstaged as they were and are not dangling session work.
7. Dangling session-owned work (modified, staged, or untracked files the session owns) is a named stop: commit the listed paths or stand down with the list recorded.

When the session used a passive review workflow, report every tracked thread's disposition before completion. A local commit does not replace a required reviewer reply, and a reply does not imply a push.

## Step 3: Land the branch

Resolve Step 3 closeout through `agents/skills/execute-plan/worktree-first.md` and follow only the loaded placement module. Use **Landing and removal (done Step 3, worktrees arm)** (with **Lifecycle** steps 4 through 6) in `placement-worktrees.md`, or **Commit-and-report closeout** in `placement-primary.md`. Run the repository's required tests per the test-scope bullet below. When the loaded module invokes the landing helper, use this canonical invocation:

```bash
land_squash.sh land <task-branch> --test-cmd "<test command>" [--primary <path>] [--base main]
```

- Start the test command from the command the repository's own docs (its `AGENTS.md` or `README.md`) name for the required suite, and run it through the repository's task runner when one is named, so the test environment is set. Default to the full required inventory; narrow it to the changed paths only when the delta touches no witness-pinned surface (a directives record, a digest seal, a baseline blob a named-constant suite pins), since that surface's witness must run, and record any narrowing in the closeout report. When the full run fails, attribute before retrying: a red naming a witness target is real; timeout or collection errors with the delta green standalone are host load, so wait for the load to drop and retry once rather than narrowing (for a `hanging test suspected` stop, follow the next bullet instead).
- A `land_squash.sh` stop that reads `hanging test suspected: <suites> (timed out on 2 runs in a row); ...` (exit 1, branch kept) means the same suite stopped itself on its own time limit on two runs in a row. It differs from the `load flap after <n> retries` stop, which has no named suite. Run the named suite alone and check the machine load. If it passes alone, treat the stop as load and land again with no edit (at most one such re-land). If it hangs or fails alone, make one fix of the root cause, with the reproduction noted in the closeout report, when the test is related to the change (the suite imports or tests a file in the branch diff) and the fix is small (one file, about 20 changed lines); then land again. Never delete, skip, mark expected-to-fail or loosen the test, and never raise its time limit, as the fix. A second hang stop on the same suite, or a test that is not related or not small, means keep the branch, write a backlog item for the test per `receiving-review` Backlog admission, and report to the operator.
- For skill changes, include the [pre-landing review check](../how-to-write-skills/SKILL.md#5-finish-with-review) in `--test-cmd` so it checks the prepared tree after each rebase.
- On `archive without an execution note: <plan>` (exit 1, branch kept), the plan being archived has no execution note in the reviews home. Write the note (`<date>-plan-review-<slug>-exec-r<N>.md`) only when the review really ran, then land again. Do not write a note for a review that did not run. For a deliberate archive with no note (a bulk import, a hand-closed plan, a restore), stop and ask the operator. Land again with `--archive-no-note <plan-path>` only after the operator approves that exception; the landing then prints a warning line for that plan.
- On `needs-operator: lean-check <plan> <measure>` (ask condition A5 of the `root-cause` skill), write or extend the surface's question file with the measured values in `## What I tried`. Run `lint-question` on that file. Close out that file alone on a `q/<slug>-<date>-<n>` branch per the loaded placement module, using a fresh `<n>` per attempt. That branch carries no plan, so the lean check skips it. After the operator answers, switch the plan to `Resolution: operator` and close out again.
- When the landing's diff rewrites a directives record, or any other target a named-constant witness pins (this repository's instance: `SANCTIONED_LANDING_SHAS` and `SANCTIONED_PREAMBLE_LANDING_SHAS` in `scripts/test_quota_wall_doctrine.py` over `docs/maintenance/operator-directives.md`), the same change extends each pinning constant by one entry; the join is part of the fix, never a follow-up repair, and the witness suite's red names the constant to extend (lesson 473, `docs/maintenance/development_lessons.md`). A red naming a record this landing never wrote is the adjudication case, not a self-join: revert or take the operator sanction the precedent entries record. Admission witness: docs/history/questions/answered/2026-11-30-directive-join-landing-duty-net-growth.md.
- A personal or pet project is local only (see the global rules). Close out locally per the loaded placement module; do not fetch or push.

After landing, run the `docs-branch` skill when this repository uses the docs branch and the run produced review or metrics archives. Verify gitignored files are still on disk.

## Step 4: Side repositories

Process each dirty side repo (`skills_repo_path`, `shared_docs_dir`, facts or docs repos) the same way: classify each dirty path as session-attributed or foreign, ask the user before staging each session-attributed path, never stage foreign paths, stage by explicit path, re-run the sensitive-data scan over the staged set, commit on a branch there, and land it the same way when the repo has a worktree workflow. Never push.

## Step 5: Report outcome to the user

For each completed change affecting responsibilities, interfaces, location or workflow, run `python3 -I ~/.agents/skills/using-skills/extension.py report TOPIC REF...` from the resulting checkout once per revision and topic (see `using-skills` Step 0). Use a lowercase hyphenated topic and approved relative technical paths only. Skip planning, routine edits and extension-generated changes. Never include record values, diffs or messages.

Never end `/done` silently. Send a short summary:

- Project repo: report exactly one state: unlanded (pending branch and commit state), landed with residuals (base, verified commit, residual paths, reasons, next safe action) or fully closed (base and verified commit), plus the kept-branch report the loaded placement module requires. When nothing was landed, report **working tree clean** with `git log -1 --oneline`. When a choice between equal options affects users and a caller-listed log records its reason, add that reason in one sentence, for example: "We kept the old reader so existing exports still open during migration." Read no log the caller did not list.
- Skills and shared-docs repos: commits created or none.
- If `blocked` at learn or the lesson-scope audit: state why and what the user should run.
- Before a record-bearing claim (a statement about repository state that goes into a durable file), re-derive it with two independent commands (a filesystem probe and a git probe). A mismatch stops the record write.
- Under a standing queue-drain directive, state the turn-end reason: a guard fire, a landing hold, a lane hold, provider rate pressure, or an empty queue. A request for the user to confirm the next plan is not a sanctioned turn end.

## Integration Points

### With `execute-plan` skill
Invoked once per run at the final closeout. Step 3 follows the loaded placement module resolved via `agents/skills/execute-plan/worktree-first.md`. Execute-plan's teardown contract stays the source of record and this skill adds no duplicated procedure. The caller supplies the plan path, run context, a suggested commit subject, and the preceding-step log paths under `{tmp_dir}/execute-plan/<plan-slug>/`. Intermediate boundaries use the light boundary (execute-plan), not `done`. Read only the logs the caller listed.

### With `receiving-review` skill (review-thread closure gate)
When a review-thread marker (`docs/tmp/review-threads/<session-slug>.json`) whose recorded session identity matches the current session exists, run `python3 scripts/review_thread_gate.py --marker <path>` with an inventory source before Step 3. Exit 1 lists unclosed threads: report blocked and do not report completion. Human-authored threads are never auto-resolved.

### With `release` skill
During a `release` run, done neither commits nor pushes. The release run commits only its own CHANGELOG notes commit.

## Rules

- Always run learn before committing. Never skip learn even if the user says "just commit".
- Stage by explicit path only. Never commit a gitignored file.
- Never commit a new or substantially edited project lesson whose scope audit has not passed.
- Commit and close out only per the loaded placement module resolved via `agents/skills/execute-plan/worktree-first.md`. Never force a landing.
- **Visible blocking questions:** print any question that blocks the work in the run output before the workflow depends on the answer. Answer from records when the records can answer.
- Never hardcode personal paths, org domains, or project-specific identifiers in skill files.
- No silent gate-satisfying rewrites of human-authored prose. When a gate fails on prose the user wrote, make only the narrow edit the gate requires, only inside lines this run changed, and report it. When no minimal edit exists, stop and ask. Text you wrote this run is yours to fix.
