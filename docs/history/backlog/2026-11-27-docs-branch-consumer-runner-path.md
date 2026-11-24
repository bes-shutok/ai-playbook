---
worth: yes
reason: the documented repo-relative sync command fails when the skill runs in a consumer repository
where: agents/skills/docs-branch/SKILL.md:43
added: 2026-11-27
seen: 3
level: cause
---
# Backlog: docs-branch cannot locate its shared runner from a consumer repository

## Problem

The docs-branch skill tells the caller to run `bash scripts/docs_branch_sync.sh` from the target repository root. A consumer repository without the shared playbook's `scripts/` directory cannot find that command, so the documented archive sync fails before it starts. The shared runner completes the sync when called by its full path while the target repository remains the current working directory.

## Suggested direction

Document how to locate the shared runner while keeping the target repository as the current working directory. Keep the runner as the single implementation. Confirm the documented command works from a consumer repository that does not contain the shared `scripts/` directory.

## Evidence

- `agents/skills/docs-branch/SKILL.md:43` documents the repo-relative command.
- Running that command from a consumer repository returned `No such file or directory`.
- Calling the shared runner by its full path with the consumer repository as the current working directory completed the archive sync.
- `cause_check.py seen` reports three historical records for this skill path. Those records cover different issues, so this item records a new cause.

## Why not fixed now

The closeout used the verified shared runner path and completed the archive sync. A change to the shared skill needs its own scoped implementation and review.

## Why it keeps happening

The runner lives in the playbook repository, but the skill resolves its path relative to the target repository. The skill does not say how to locate the shared runner while keeping the target repository as the current working directory.
