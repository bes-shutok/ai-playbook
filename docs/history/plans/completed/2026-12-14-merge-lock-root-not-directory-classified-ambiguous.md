# Plan: Report an invalid merge lock directory immediately

Backlog origin: docs/history/backlog/2026-12-12-merge-lock-root-not-directory-classified-ambiguous.md
Driving force: code-quality
Surface: scripts/done-lock.sh, scripts/test_done_lock_holder_visibility.sh
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-14-merge-lock-root-non-directory-lean-check.md
Plan review record: .ai-playbook/reviews/2026-12-14-plan-review-merge-lock-root-not-directory-classified-ambiguous-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (46019927889fb9b91a354179e28f97852d80ed35)

## Terms

- A merge lock lets one process at a time update a shared branch.
- The root is the directory that contains the lock. The holder owns the lock.
- An indeterminate result means the command cannot tell whether another process holds the lock.

## Why

The check added in aaefd4e10 tests write and execute access. A regular file can pass both tests but cannot contain a lock. Shortening the wait in scripts/docs_branch_sync.sh would leave direct acquisition broken. Removing the check would restore waits for permission errors.

## Gist & Examples

TLDR: Reject a file in place of the merge lock directory.

Before: Both merge commands can return an indeterminate result for an executable, writable file.
After: Both name the bad path and return a tool error without waiting.
Edge cases: Create a missing root as before. Keep real holders and incomplete locks on their current paths.

## Outcome

Gate delta: Refine the existing merge error condition. Reuse its diagnostic and exit path. Add no new check before creation. Pause if the change requires altering holder recovery.

## Assumptions

A directory reached through a symbolic link is valid. The existing permission error text must still pass the built-in test.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Correctness. Directory type matters even when both access tests succeed.
- Compatibility. Preserve all outcomes for valid directories and done mode.

**Done when**

- Both commands return 3 with no standard output or wait for the file case.
- A missing root still allows acquisition and release.

## Review Scope

**Explicit must-fix**

- Task 1 covers `scripts/done-lock.sh` and `scripts/test_done_lock_holder_visibility.sh`.

**Plan-related extension**

Include the existing permission and holder cases in validation.

**Out of scope**

Changes to callers, timeouts, stale lock recovery or done mode.

## Validation Commands

```bash
bash scripts/test_done_lock_holder_visibility.sh
bash scripts/done-lock.sh selftest
```

### Task 1: Refine the merge root failure condition

Context surface: scripts/docs_branch_sync.sh uses merge-wait-acquire. The built-in m9a test checks the permission diagnostic.

Files:
- `scripts/done-lock.sh`
- `scripts/test_done_lock_holder_visibility.sh`

- [x] In an isolated subshell use run_merge with MERGE_ROOT set to a temporary regular file. Set mode 700 and verify write and execute access. Capture merge-acquire and merge-wait-acquire separately with labels. Run the latter with --max-wait 0 and again with --max-wait 2 and MERGE_LOCK_POLL_SECS=1. Expect exit 3, empty stdout, the exact shell cannot write lock root diagnostic with the path in stderr, no waiting or holder message and final stderr line OUTCOME: tool_error. Confirm all three return 2 before the fix and the positive timeout emits a poll message. [class: REPOSITORY_TEST]
- [x] In try_acquire include ! -d "$LOCK_ROOT" in the existing permission disjunction after creation fails. Keep the merge and absent lock directory conditions. Retain the diagnostic naming the unusable root, exit 3 and the current line count. Do not classify all creation failures as tool errors. [class: IMPLEMENTATION_REQUIRED]
- [x] Exercise a missing root and a link to a valid directory in the isolated fixture. Acquire and release successfully for each. Run bash scripts/test_done_lock_holder_visibility.sh and bash scripts/done-lock.sh selftest. Check the existing live holder, incomplete lock, permission and done cases. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- Completed `docs/history/backlog/2026-12-12-merge-lock-root-not-directory-classified-ambiguous.md` in this archive commit.

## Disposition of question file

- Resolution: operator.
- Operator answer: "1" (approve the current change; accept the measured 64-line increase).
- Deciding commit: this archive and question closeout commit.
