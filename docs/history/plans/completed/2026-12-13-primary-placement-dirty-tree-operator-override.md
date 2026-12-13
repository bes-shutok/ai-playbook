# Plan: Choose existing edits on the current task branch

Backlog origin: docs/history/backlog/2026-12-11-execute-plan-primary-placement-operator-override.md
Driving force: code-quality
Surface: `agents/skills/execute-plan/subagent-prompts.md`, `agents/skills/execute-plan/launch-rules-and-gates.md`, `agents/skills/execute-plan/archive-and-cleanup.md`, `agents/skills/execute-plan/implementation-loop.md`, `agents/skills/execute-plan/placement-primary.md`, `agents/skills/execute-plan/worktree-first.md`, `agents/skills/execute-plan/run-setup.md`, `agents/skills/done/SKILL.md`
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-13-primary-placement-dirty-tree-operator-override.md
Plan review record: .ai-playbook/reviews/2026-12-13-plan-review-primary-placement-dirty-tree-operator-override-r*.md
Execution budget: 3h total, largest task 1.5h
Executed: yes

## Terms

- Primary placement uses the main checkout for the run.
- A task branch holds the work. The base branch receives finished work.
- The index holds staged file content. A working file can also have edits outside the index.

## Why

A run with two unrelated edits had to stop or bypass setup by hand. The same test treats existing edits and another active run as reasons to wait. Later steps assume a new branch even when the user wants to keep the current one.

## Gist & Examples

TLDR: Keep the task branch and let the user choose which existing changes enter the next commit.

Before: Two modified notes stop interactive execution in the main checkout.
After: The user selects one note. The next commit includes that note and the task changes. The other note stays as it was.
Edge cases: Another active run still holds the checkout. No reply means no commit. The run stays on the task branch without a squash merge.

## Outcome

Interactive execution can keep a dirty task branch without taking another run's work. One file choice covers one new commit.

Gate delta: Replace the dirty-only refusal for this case with a file choice. Keep the existing live-run hold. Use the operator decision above as the witness. Expect one question per eligible dirty start. An unnecessary question costs one reply. Review on 2027-01-11.

## Assumptions

The decision applies to interactive execute-plan under primary placement. The base branch already resolves through the existing bootstrap rule.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Correctness. Compare the commit, index and working files independently.
- Safety. Another run retains its branch and files. A user can exclude every old edit.

**Done when**

- Setup, resume and closeout agree on the same task branch.
- The next commit includes exactly the approved old content and intended new work. All excluded content retains its prior state.

## Review Scope

**Explicit must-fix**

- Task 1 covers launch-rules-and-gates.md, archive-and-cleanup.md, placement-primary.md, worktree-first.md and run-setup.md under agents/skills/execute-plan/.
- Task 2 covers subagent-prompts.md, implementation-loop.md, launch-rules-and-gates.md, agents/skills/done/SKILL.md and the same placement and setup instructions.

**Plan-related extension**

Include direct instructions that would force a branch switch or commit excluded edits in this flow.

**Out of scope**

Changes to unattended runs, authoring, worktree placement, merge options, bootstrap or manifest schema.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py scripts/test_linked_sync_instruction_contract.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines -- agents/skills/execute-plan/subagent-prompts.md agents/skills/execute-plan/launch-rules-and-gates.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/execute-plan/implementation-loop.md agents/skills/execute-plan/placement-primary.md agents/skills/execute-plan/worktree-first.md agents/skills/execute-plan/run-setup.md agents/skills/done/SKILL.md
bash scripts/scan-public-hygiene.sh
```

### Task 1: Keep the current task branch during setup

Context surface: Terms, the operator decision and the origin row.

Files:
- `agents/skills/execute-plan/launch-rules-and-gates.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/execute-plan/placement-primary.md`
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/run-setup.md`

- [x] Replace the dirty-only outcome in Held-root test for interactive execution on the user's current task branch. Check all live witnesses first. Keep the hold on another claim, uncertain ownership, another task's ended branch, detached HEAD, base branch or unresolved merge. Retain normal clean setup and all unattended holds. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the plan is current on the checked-out branch. Require the resolved base tip as an ancestor. Inspect the base-to-tip diff and history. Accept earlier commits only with evidence they belong to this task. Leave the Phase 3 review range intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the atomic exec/<slug>-t<N> branch claim from the resolved base as a reservation. Never check it out in this case. After claiming, rescan other active execution reservations and all live witnesses before publishing the branch-bound manifest. Recheck after publication before any work. A competitor or unknown reservation means stand down. Distinct starters can both yield. Keep the reservation through pauses. Release only this run's unchanged, unoccupied reservation after a failed start or verified terminal completion. Preserve ambiguous claims for recovery. Never delete the retained task branch. [class: IMPLEMENTATION_REQUIRED]
- [x] Route launch rule 1, checkout verification, resume and archive queue continuation through the placement rule. Record the actual branch and starting tip in the existing manifest. Preserve run_base. Verify the same owner, reservation, branch, expected tip, base checkbox and file state after the reply and before work. On a mismatch stop and apply the existing recovery rules. Close the run before a new queue pick. Never transfer approval to a new run. [class: IMPLEMENTATION_REQUIRED]
- [x] Replay the two-note incident and each hold. Interleave two starts at the claim and publication steps for identical and distinct plans. Expect at most one writer. Verify maintenance sees the reservation while paused and no stale reservation remains after success. Test a moved tip, completed checkbox, unrelated prior commit and valid earlier task commit. Verify no checkout or task edits on a hold. Ordinary clean claims still start from the resolved base. [class: REPOSITORY_TEST]

### Task 2: Limit the next commit to the user's selection and task work

Context surface: Task 1's retained branch and the operator decision.

Files:
- `agents/skills/execute-plan/launch-rules-and-gates.md`
- `agents/skills/execute-plan/subagent-prompts.md`
- `agents/skills/execute-plan/implementation-loop.md`
- `agents/skills/execute-plan/placement-primary.md`
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/done/SKILL.md`

- [x] Before edits, show staged, unstaged and untracked paths separately with their changes. Ask which whole files to include in the next task commit. Offer none. Explain that the final working version can omit staged edits. Pause for partial choices or ambiguity. Preserve ownership, ignore and sensitive-data exclusions. Record the choice and approved versions in existing run notes without copying sensitive content. [class: IMPLEMENTATION_REQUIRED]
- [x] Check overlap before each worker, scope expansion and review fix. Pause before touching an excluded edit. If task edits overlap selected content, show the combined result and renew consent. Compare staged and working versions with the approved state before staging and committing, even without a pause. Stop on drift for a fresh choice. Never stash or reset excluded work. [class: IMPLEMENTATION_REQUIRED]
- [x] Pass the same approved set into Step 1.2b Changed context and the intermediate review prompt alongside Files. Include untracked selections in full. Keep worker edit authority unchanged. Apply precommit inspection even when intermediate review is disabled. [class: IMPLEMENTATION_REQUIRED]
- [x] Put the candidate rule in primary placement. Route Step 1.4 Plain commit, checkpoints, review iterations, launch rule 26 and done Step 2 through it. Add approved files once to the first task commit's inspected and reviewed set. Exclude them from park and ancillary commits. Keep squash landing rules unchanged. Use explicit literal paths. For every retained-branch commit, even with no excluded staging, prepare a temporary Git index from HEAD containing only accepted entries. Check the exact staged blobs and modes against the approved result. Keep commit hooks enabled. Never reread working files into the commit. Compare and update accepted real index entries under one Git index lock. Leave the index untouched and report pending reconciliation if safe comparison or locking fails. Preserve newer edits and remove the temporary index on every exit. [class: IMPLEMENTATION_REQUIRED]
- [x] Bind the verified tree to the expected task branch and parent commit. After required hooks, publish only if the tree, branch and parent still match in one atomic operation. A prior check alone cannot protect the update. Verify the supported Git procedure with hooks in a disposable repository before use. If atomic publication with hooks is unavailable, pause before changing refs or the real index. [class: IMPLEMENTATION_REQUIRED]
- [x] After tree preparation, commit another file concurrently. Separately switch branches at the same tip. Expect no task commit on either mismatch. Verify the concurrent file and both branch tips survive. Run a hook that adds another file and expect no publication. On the unchanged branch demonstrate successful publication and a rejecting hook that prevents publication. [class: REPOSITORY_TEST]
- [x] Verify the commit and remaining files. Use the existing boundary record and first-parent history from the recorded start to detect a completed commit before retrying. After a verified interrupted commit, retry only safe pending index reconciliation. Ambiguous recovery pauses without replaying consent. Keep the task branch checked out. [class: IMPLEMENTATION_REQUIRED]
- [x] Replay Step 1.4 and done in a disposable repository. Stage a note and modify it again. Leave another note untracked. Select only the untracked note. Verify the out-of-plan note reaches intermediate review before committing it with a new task file. Compare committed paths, modes and blobs, the excluded note's index and working bytes, and the active branch. Repeat with none, all, a same-file conflict and a selected file edited after approval. Expect only the approved final version or a pause before commit. Test pause before commit, interruption just after commit, a second checkpoint and closeout. Stage a foreign path after verification and a newer selected version before index reconciliation. Verify both survive outside the commit, also after interrupted recovery. Expect no carryover and no merge. Run the validation commands. [class: REPOSITORY_TEST]
