---
asked: 2026-12-17
for:
  - docs/history/plans/2026-12-14-retire-boundary-learn.md
answer: "Option 1: keep the gate at 2026-12-23."
---

# Question: Should the shadow-week gate for the boundary-learn retirement stay at 2026-12-23?

## Words used

- **Shadow week:** seven daily session-rem runs, run while boundary learn still runs, that the plan compares before it removes boundary learn.
- **session-rem:** the skill whose daily pass reads recent agent sessions and files the patterns it finds.
- **Learn:** the skill that files lessons into the corpus.
- **Day folder:** the published output of one default daily session-rem window. Since the profiles change it sits under the session-rem profiles folder. Manual runs do not count.
- **Gate:** the date in the plan's External gate line. The plan does not run before that date.
- **Watermark:** the saved end time of the last window that a session-rem run covered.

## Options

Recommended: Keep the gate at 2026-12-23.
Why: Two day folders count now. One window per day from 2026-12-18 through 2026-12-22 gives seven, so the run on 2026-12-23 can check the week.

1. Keep the gate at 2026-12-23. Task 1 runs that day. It needs one window per day from 2026-12-18 with no gap. Cost: if any day slips, the gate moves too.
2. Move the gate to 2026-12-24. Task 1 runs one day later, with a one-day margin for a missed window. Cost: boundary learn runs one more day.
3. Hold the plan with no date and check each day. Cost: the plan waits until you set a date.

## What happened

The Part 1 plan landed at commit eb58f6357 on 2026-12-16 09:46 UTC. Session-rem now writes day folders under its profiles folder. Two of them start after the landing and join without a gap:

- the window 2026-12-16 16:44 to 2026-12-17 00:00 UTC;
- the window 2026-12-17 00:00 to 21:26 UTC.

Both carry the consolidated marker. The folder for 2026-12-16 00:00 to 16:44 starts before the landing, so it does not count. The earlier default folder, 2026-12-16T114319Z, starts before the landing too.

## Why it matters

Task 1 writes no shadow report until seven counted day folders exist. Until then, boundary learn keeps running at every step, and this plan stays held. The plan still defines a day folder by the old layout, so Task 1 must read that wording against the profiles folder.

## What I tried

Not a cause question. The stop is a count of day folders, not a design choice. I checked the landing commit, the window bounds and consolidated markers of each profiles folder, and the current session-rem skill. The skill places day folders under the profiles folder. The plan and the skills are unchanged.

## Examples

Before: the External gate reads 2026-12-23, and the week has no counted folders.
After option 1: the External gate stays at 2026-12-23, and Task 1 counts seven folders by then.
After option 2: the External gate reads 2026-12-24, and Task 1 runs on that day.
