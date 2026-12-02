---
worth: yes
reason: an unresolved idle-time author child held every authoring target while the Codex session had 283 minutes to reset and an abundant quota reading
where: agents/skills/maintenance/guards.md
added: 2026-12-03
seen: 14
level: cause
plan: docs/history/plans/2026-12-03-same-runtime-idle-listing-work-conservation.md
---
# Backlog: unavailable same-runtime idle listing blocks independent work

## Observed versus expected

Expected: keep an unlistable idle child's outcome pending and its target protected. Allow distinct targets through the existing guards when safe.

The interactive author-mode maintenance turn at 2026-12-03 08:17Z had used 1 percent of primary quota. It had 283 minutes to reset and an abundant governor reading. A pending idle author child targeted `docs/history/backlog/2026-11-30-required-suite-accounting-error-under-load.md`. The child was recorded at 06:23Z. The Codex toolset had no idle-task listing, so G1a held and no candidate was authored. Author mode excluded execution. The 10:41Z neighboring dual-mode turn had 175 minutes to reset. It independently stopped at the three-worker cap, so it does not show this hold caused that no-op.

## Why it keeps happening

The idle-child rule treats unavailable status as a lane-wide hold. Without a listing, it cannot distinguish running work from queued work. It also lacks a target-scoped fallback for independent authoring. Missing evidence therefore blocks all authoring despite abundant quota.

## Candidate directions

Keep the idle child pending and protect its same target. When status is unavailable, allow distinct targets through existing worktree, merge-lock, fleet-cap, and lane guards. Keep audit and re-triage exclusivity unchanged. Alternatively, add a Codex idle-task listing capability. That adds integration machinery without an outside-project incident witness. Keep the current lane-wide hold as the rejected baseline; it can idle independent work for the entire listing gap.

Source reference: the interactive `$maintenance auth` turn recorded at 2026-12-03T08:17:04Z in the scheduler state snapshot. Operator direction: continue until the queue is empty or the five-hour quota wall applies. Capture hygiene: scan not applicable (private owning repository).
