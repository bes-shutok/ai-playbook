---
asked: 2026-12-11
for:
  - docs/history/backlog/2026-12-11-docs-branch-sync-lock-ambiguous-in-sandbox.md
  - docs/history/plans/2026-12-11-merge-lock-acquire-unwritable-root-fails-fast.md
answer: "1"
---

# Question: May the merge-lock acquire add a write-permission check that fails fast when the sandbox cannot create a lock?

## Words used

- **Merge-lock acquire:** the step that creates a shared lock before a repository change.
- **Sandbox:** a shell environment that limits which paths it can write.
- **Write-permission check:** a check that determines whether a directory can accept a new lock.
- **Lock root:** the directory that stores the shared merge lock.
- **Indeterminate result:** an outcome that means the script could not decide whether another run holds the lock.
- **Regression case:** a test that repeats a failure and checks its fix.
- **Mutual exclusion:** a rule that lets one session at a time use a shared lock.
- **Machinery:** a gate, check, validator, receipt, seal, pin, ledger, or duty sentence.
- `T1`: the root-cause recurrence trigger, which fires when the surface has three or more prior mentions.
- `A1`: the root-cause ask condition for a cause fix that adds machinery or grows the harness.
- `scripts/done-lock.sh`: the script that creates, checks, and releases repository locks.
- `scripts/docs_branch_sync.sh`: the script that syncs the documentation branch.
- `agents/skills/docs-branch/SKILL.md`: the workflow instructions for documentation-branch changes.
- `docs/history/backlog/2026-12-11-docs-branch-sync-lock-ambiguous-in-sandbox.md`: the incident record for the delayed sync.
- `scripts/cause_check.py`: the script that counts earlier work on a path and checks root-cause question files.

## Options

Recommended: Option 1, approve the check.

Why: it identifies an unwritable lock root before the sync spends five minutes waiting.

1. **Approve the check.** When lock creation fails and no lock exists, check whether the lock root is writable. If not, report the path and stop with a tool error. Add a regression case to the existing self-test. Document that the sync must run outside the sandbox or the operator must allow the lock root. Cost: one extra permission check after a failed lock creation.
2. **Decline the check.** Keep the current behavior. A sandboxed sync may wait five minutes, end without a clear result, and require a manual rerun outside the sandbox.

## What happened

On 2026-12-11, a sandboxed documentation-branch sync waited for its full 300-second timeout. It ended indeterminate. No other session held the lock. Outside the sandbox, it acquired the lock in 0.4 seconds. The record says lock-root directory creation failed with “Operation not permitted.” The script treated that as a lock hold. The incident is `docs/history/backlog/2026-12-11-docs-branch-sync-lock-ambiguous-in-sandbox.md`.

## Why it matters

Without a permission check, every sandboxed sync can spend five minutes waiting on a lock path it cannot write. The operator then needs a manual rerun outside the sandbox.

## What I tried

- `T1` fired. `scripts/cause_check.py seen` reported three earlier references to the lock script, excluding this incident.
- The acquire path hides the directory-creation error. It then treats a missing lock as an indeterminate holder.
- Moving the lock under a session-only temporary directory breaks mutual exclusion between sessions. Shortening the timeout still delays real holders. Removing the lock removes protection for documentation-branch changes. Documentation alone leaves the five-minute wait.
- The only cause-level repair adds a write-permission check to a lock guard. A check is machinery under the root-cause rules, so this is ask condition `A1`. No plan was written.
- The incident is the witness for the proposed change. Expected catch: each sandboxed sync whose lock root is unwritable. False-positive cost: one permission check after a failed lock creation. Review date: 2027-03-11.

## Examples

### Option 1: approve the check

Before: lock creation fails in the sandbox. The script waits five minutes and returns an indeterminate result.

After: the script detects the unwritable lock root and reports it before entering the wait loop.

### Option 2: decline the check

Before: lock creation fails in the sandbox. The script waits five minutes and returns an indeterminate result.

After: the script keeps its current behavior. The operator reruns the sync outside the sandbox.
