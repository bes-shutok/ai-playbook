---
asked: 2026-11-30
for:
  - docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md
  - docs/history/prompts/plan/2026-11-28-session-rem-isolate-manual-windows.md
answer: "Proceed with draft (Recommended)"
---

# Question: Should the drafted manual-digest fix proceed, should the often-patched digest reader be redesigned first, or should the overwrite behavior stay accepted?

## Options

1. Proceed with the drafted fix, because the plan draft is complete through four review rounds, reuses an existing output override, and adds no machinery; cost: one more patch on a surface that has drawn nine fixes in sixty days.
2. Redesign the reader's output layout first so daily and manual runs cannot share one folder at all; cost: a larger change to a script that many recent plans keep touching, with a longer review.
3. Accept the collision, so a manual run that ends on the same day as the daily run keeps overwriting the daily files; cost: lost daily evidence after each such manual run.

## What happened

On 2026-11-28 a backlog row recorded that a seven-day manual digest run replaced the 24-hour daily digest files when both windows shared an end date (`docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md`). The digest reader stores every run under one date-keyed folder and replaces same-window files on rerun, so a manual window that ends on the daily window's last day overwrites the daily files. An authoring entry (`docs/history/prompts/plan/2026-11-28-session-rem-isolate-manual-windows.md`) routed the fix to the plan lane, and a plan draft for it sits on the unmerged branch `plan/session-rem-isolate-manual-windows` after four review folds.

## Why it matters

Each manual run that shares an end date with the daily window silently erases that day's daily digest, so session evidence the digest workflow depends on is lost without any error.

## What I tried

The entry's cause check found the cause: the reader stores all runs under one date-keyed output root, so distinct windows can share an end date and replace one another. The drafted fix moves manual output to its own root using the existing override and points the companion reader at that same root; it adds no machinery. The authoring walk recomputed the recurrence count with the repository tool (`scripts/cause_check.py` with its `seen` command): 9 rows and plans named the reader script in the last 60 days (the entry itself claimed 0 for the narrow recipe, but the walk's rule takes the tool's count). Because the surface was touched more than three times in 60 days, the walk's recurrence rule sends this decision to you instead of authoring another fix.

## Examples

Option 1: a manual run for November 3 to 9 writes into the manual folder, so the November 9 daily files survive. Option 2: the reader gains separate daily and manual folder trees, and no run in either tree can erase the other; same result through a larger change. Option 3: a manual run for November 3 to 9 replaces the November 9 daily files, and that day's digest is gone.

## Words used

- digest reader: the session evidence reader under `agents/skills/session-rem/` that gathers daily digests from work sessions.
- `docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md`: the backlog row that recorded the overwrite incident.
- `docs/history/prompts/plan/2026-11-28-session-rem-isolate-manual-windows.md`: the plan-lane entry this question decides.
- `plan/session-rem-isolate-manual-windows`: the unmerged branch that holds the drafted plan for this item.
- `scripts/cause_check.py`: the repository's recurrence-counting tool.
- `seen`: the tool command that counts rows and plans naming a path in the last 60 days.
- `agents/skills/session-rem/`: the skill folder that owns the digest reader and its scripts.
