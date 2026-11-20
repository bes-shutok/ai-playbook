## execute-plan tmp cleanup safe command

Added: 2026-11-21, learn capture from a terminal execute-plan closeout

Status: open
Priority: high
Origin class: self-serving
Class: fix-class
Driving force: efficiency + simplicity
Catch frequency: one witnessed command refusal; recurrence is unknown
False-positive cost: an overly broad cleanup command could remove another session's files
Consumer urgency: consumer projects using execute-plan need a cleanup instruction that works with guarded command execution; the skills-repo priority profile must not defer it as local-only formal hardening

## Skill and step

`agents/skills/execute-plan/archive-and-cleanup.md`, Phase 5 session-tmp cleanup.

## Problem statement

The success cleanup example uses recursive `rm -rf` on the run directory. The command executor refused that command and requested a safer approach, leaving the workflow's final cleanup step incomplete until a separately path-guarded removal was derived.

## Exact location

`agents/skills/execute-plan/archive-and-cleanup.md`, Phase 5, Removal and Verify blocks.

## Evidence

In the 2026-11-21 terminal closeout, the prescribed recursive removal command was refused with a request to use a safer approach. A path-guarded cleanup checked the exact resolved run directory and removed only that directory. The refusal occurred after the worktree and branch had already been removed.

## Suggested fix

Update the Phase 5 example with a runtime-neutral, exact-path cleanup method that checks the run directory is not a symlink, verifies it resolves directly under the configured execute-plan directory with the expected slug, removes only that directory, and verifies absence. Keep the existing success-only gate and preserve all other session directories.

## Why not fixed now

This learn and investigate pass captures the issue only. Changing the shared execute-plan skill is a separate implementation task.

## Dedup probe

Searched open backlog filenames and problem text for execute-plan session cleanup, recursive removal refusals, and safe tmp deletion. `docs/history/backlog/2026-11-02-agent-resource-cleanup-disposition.md` concerns ownership and inventory across user cleanup requests, not the Phase 5 command shape. No open item covers this command-executor refusal.

## Capture hygiene

The row describes a generic skill workflow and contains no personal paths, runtime identities, or project-specific data. Capture hygiene: `scan-public-hygiene --files` pass; em-dash scan pass.
