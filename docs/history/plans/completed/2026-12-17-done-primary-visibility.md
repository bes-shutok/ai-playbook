# Plan: Show where edits live and finish local cleanup

Backlog origin: docs/history/backlog/2026-12-17-done-primary-visibility.md
Driving force: reliability
Surface: agents/skills/execute-plan/worktree-first.md, agents/skills/execute-plan/placement-worktrees.md, agents/skills/done/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: ec1c1fba5 agents/skills/execute-plan/worktree-first.md:5 agents/skills/done/SKILL.md:94
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-17-plan-review-done-primary-visibility-r2.md
Execution budget: 2h total, largest task 1h
Executed: yes

## Terms

- Primary means the user's usual checkout on the base branch, typically main.
- A task worktree is a separate checkout on the branch claimed for this job.
- Baseline means each checkout's branch, commit, staged changes in Git's index, unstaged changes on disk and untracked paths.
- A fixture is temporary test data. Evidence is a record required after the task.
- Squash means combining task commits into one local base commit. Teardown removes the finished task worktree and branch.

## Why

A draft appeared on main before the first status report. A temporary copy survived a successful squash. A clean Git status alone answers neither where the draft was made nor what survived outside Git.

## Gist & Examples

- Title: Show where edits live and finish local cleanup.
- TLDR: Name both checkouts before editing and verify the result and leftovers separately.
- Before: The user hears "ready" while files remain uncommitted on main.
- After: "Uncommitted draft in /task on branch work/example. Main is clean." Later, "Landed on main at abc1234. Task branch, checkout and temporary fixture removed."
- Edge cases: Pause affected work on unclear ownership or failed checks. Keep recovery data. Replace redundant status prose and avoid real data copies. Add no new hook.

## Outcome

Interactive work under the worktrees policy gives the user a location and commit state at handoff. A successful close proves what reached the base and accounts for every known disposable path.

## Assumptions

The placement module owns teardown, including any changes from docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md. Recheck that work on the execution base before editing. Use its current procedure once. Report any remaining resources.

## Standing constraints

Keep primary-policy and intentionally kept branches unchanged. Preserve existing landing refusals, evidence transfers and protected paths. No remote operations, force removal, mass cleanup, new persistent state or new enforcement step.

## Evaluation Criteria

**Quality dimensions:**
- A reader can locate pending work and tell whether it is committed.
- Unrelated files, index entries and archives survive every outcome.

**Done when:**
- Both task walkthroughs pass and the combined non-test line change is zero or less.

**Ship when:**
- Focused review passes on final wording and existing landing checks pass. If growth is required, reopen the lean decision before proceeding.

## Review Scope

**Explicit must-fix:**
- Any silent primary edit, unsafe cleanup or false success in the walkthroughs.

**Production code:**
- The three skill documents in Surface, limited to placement, resource handling and reporting.

**Tests:**
- Disposable local Git examples and review of resulting messages.

**Plan-related extension:** Follow direct references if wording moves on the execution base.

**Out of scope; reject unless plan-related:**
- Changes to the squash helper, scheduler, primary policy or branch removal algorithm.

## Validation Commands

Run on the committed task branch before landing.

```bash
git diff --check main...HEAD
git diff --numstat main...HEAD -- agents/skills
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/execute-plan/worktree-first.md agents/skills/execute-plan/placement-worktrees.md agents/skills/done/SKILL.md
```

Expect clean checks and total additions no greater than deletions across non-test skills. Inspect each disposable checkout with git status --porcelain=v1 -uall, git diff --cached, git diff, git rev-parse HEAD and git worktree list --porcelain. Compare relevant file contents, modes and branch refs before and after each case.

### Task 1: Locate edits before the first write

Context surface: Terms, Standing constraints and the placement rules below.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/placement-worktrees.md`

- [x] Trace a new untracked skill through the current interactive entry point. Record where a first write can precede disclosure. Rewrite the resolver's tracked-file wording to cover intended additions before creation and point to the existing placement module. Keep policy selection unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] In worktrees placement capture primary baseline before setup and task baseline before edits. Verify actual write root and branch after setup and each shell reset. Use the first pre-edit update for path, branch and primary state. At any pending handoff state location, commit state and what remains. [class: IMPLEMENTATION_REQUIRED]
- [x] On discovering edits on primary, disclose paths and state immediately. Preserve the baseline. Copy only provably owned changes to a clean task destination and verify bytes, modes and staging separately. With overlap, missing baseline or changed destination leave both versions untouched and identify the blocker. Under the current primary mutation restriction pause for an informed override before restoring any duplicate. Recheck identity and contents before any permitted restoration. [class: IMPLEMENTATION_REQUIRED]
- [x] In a disposable repo pair a staged user file with a late, known untracked draft. Expect an identical task copy, preserved index and a named primary blocker without an override. Repeat with user and task edits in one file. Expect no transfer or restoration. Check a primary-policy run still reports its kept branch. [class: REPOSITORY_TEST]
- [x] Commit the placement edits with measured line counts. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Reconcile temporary files and report the actual landing

Context surface: Task 1, Validation Commands and done Steps 3 and 5.

Files:
- `agents/skills/execute-plan/placement-worktrees.md`
- `agents/skills/done/SKILL.md`

- [x] At worktree setup instruct authors to use minimal synthetic data, remember exact owned temporary paths in session context and dispose of them when released, including on failure. Preserve intentional archives, changed or shared paths, links of uncertain destination and recovery material. Never scan a shared root for candidates. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace overlapping Step 3 prose with reconciliation of remaining known paths. Verify required evidence at its destination before teardown. On transfer failure retain the source and pause teardown. Use the existing tested local squash and loaded teardown once. After helper success and before teardown, capture the exclusively owned task branch tip and tree. Verify the primary checkout is on the expected base and git merge-base --is-ancestor confirms that tip on the base. Report that tested task commit even if a peer has advanced the base. If ownership or ancestry is uncertain, preserve the branch and investigate. Compare baseline dirt, worktree registration, directory and branch existence after cleanup. Treat unverifiable results as unresolved. [class: IMPLEMENTATION_REQUIRED]
- [x] Update Step 5 to distinguish unlanded, landed with residuals and fully closed. Give base and verified commit when landed, pending branch and commit state otherwise, plus residual paths, reasons and next safe action. Never retry a successful squash to repair cleanup. Preserve the existing kept-branch report. [class: IMPLEMENTATION_REQUIRED]
- [x] Exercise the real helper in a disposable local repository without remotes. Two commits and a passing test must yield one new base commit with the tested tree. Check branch and checkout removal. Repeat with a peer commit added to the base just after helper success. Expect the earlier task commit in the report and the peer commit intact. With a failing test expect unchanged base and recoverable task work. Simulate retained checkout after success and expect the landed commit plus residual path, with no second squash. [class: REPOSITORY_TEST]
- [x] Pair an external synthetic fixture with a neighboring archive. Verify only the fixture disappears on release. Simulate failed evidence transfer and verify the original survives. Inspect commands for remote activity and forced deletion. [class: REPOSITORY_TEST]
- [x] Commit closeout wording, run Validation Commands and record combined line delta. Review the exact skill diff before landing. [class: IMPLEMENTATION_REQUIRED]

## Disposition

Executed 2026-12-18. The placement and closeout wording landed with a net of 7 added and 10 removed skill lines. The real landing helper was exercised in a disposable local repository: two commits and a passing test gave one base commit; a failing test left the base unchanged and the branch kept; a peer commit after success left the task tip an ancestor of the advanced base; the helper keeps the branch and checkout, which the report states as residuals. The two instruction-only walkthroughs (a late primary draft beside a staged user file, and a fixture beside an archive) have no helper to run and were not exercised mechanically; the review read them against the wording instead.

## Disposition of question file

None: the plan names no question file.
