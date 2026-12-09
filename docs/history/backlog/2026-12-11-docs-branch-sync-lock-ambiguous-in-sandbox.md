---
worth: yes
reason: a sandboxed docs-branch sync waited the full 300 s lock timeout and ended indeterminate, then the same command outside the sandbox held the lock for 0.4 s and landed, so the wait was spent on a lock the sandbox could not adjudicate
where: scripts/done-lock.sh (classify_held_outcome, acquire wait loop) as called by scripts/docs_branch_sync.sh; agents/skills/docs-branch/SKILL.md Step 2
added: 2026-12-11
seen: 1
level: cause
plan: docs/history/plans/2026-12-11-merge-lock-acquire-unwritable-root-fails-fast.md
---
# docs-branch sync lock wait ends indeterminate inside the agent sandbox

## Which skill and step

`docs-branch` Step 2 (sync), through `docs_branch_sync.sh` and its runner-owned merge-lock span in `done-lock.sh`. Invoked from `done` Step 3 after landing.

## Observed versus expected

Observed (2026-12-11, Claude runtime, macOS sandbox on): the sync printed alternating `waiting for lock (poll 30s)` and `free` lines for five minutes, then `timed out after 300s ... holder state ambiguous (cannot adjudicate)` and `OUTCOME: indeterminate`, exit 1. No other session was running a done or docs-branch step in that repository. Re-run outside the sandbox at once: `merge-lock: held 0.4s`, sync landed.

Expected: either the acquire succeeds when the lock is in fact free, or it fails fast with a message that names the sandbox as the likely cause, instead of a five-minute wait and an indeterminate outcome.

## Suspected root area

Verified 2026-12-11: a sandboxed `mkdir` under the merge lock root fails with `Operation not permitted`. `try_acquire` silences that error (`2>/dev/null`) and treats it as a held lock; with no lock directory present the holder check returns ambiguous, and the acquire loops until timeout. Investigated in `docs/history/prompts/plan/2026-12-11-merge-lock-acquire-unwritable-root-fails-fast.md`.

## Why it keeps happening

The lock and the sync are correct on an unsandboxed shell, so the gap appears only on sandboxed runtimes, and each run pays the full timeout before falling back. Same environment class as the skill-gate marker write item (2026-12-11), but a different script and failure (a wait, not an immediate error).
