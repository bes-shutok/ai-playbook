---
asked: 2026-12-02
for:
  - docs/history/backlog/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity-gap.md
answer: ""
---
# Question: Should the recurring scheduler repair its own drifted prompt and tighten post-reset wake timing?

## Options

1. **Allow in-place prompt sync and tighten post-reset wake timing (recommended).** Recommended because it keeps the live scheduler aligned with current rules and avoids two-hour idle gaps after a five-hour limit resets; the cost is adding one small update duty and changing the polling schedule on a recurring surface.
2. **Repair the live prompt once by hand and keep the two-hour schedule.** This fixes the current prompt mismatch without adding new rules, at the cost of repeating manual repairs after future template edits and accepting up to two hours of idle time after each five-hour reset.
3. **Keep the current rules unchanged.** Nothing new is added to the harness, at the cost of the live scheduler continuing to run its older single-child wording and leaving fresh five-hour windows idle between two-hour ticks.

## What happened

- On 2026-12-02, the live recurring scheduler record `automation-8714ad41-6760-42b8-855e-d124dd417586` (79 runs) still carried the pre-2026-11-24 instruction "schedule at most one execution and one authoring child per the skill" instead of the current template in `agents/skills/maintenance/zcode-recurring-recipe.md:9` ("dispatch children fill-to-cap per the skill"). Because `agents/skills/maintenance/zcode-recurring-recipe.md:16` verifies a live parent only by title, opening phrase, and repository root and never updates a verified parent, body drift persists indefinitely.
- On the same date, the five-hour quota window reset at 07:40:17 UTC, while the recurring `15 */2 * * *` cadence did not fire again until 08:15:00 UTC (35 minutes idle without manual one-shots). Earlier 02:40 UTC dry exits and the 06:16 UTC false dry exit left 95 to 119 minutes idle before the next two-hour tick. Under `agents/skills/maintenance/zcode-dispatch-ladder.md:30`, a session bound to the standing parent cannot call `CronCreate` for a reset-anchored one-shot and must fall back to `pending_dispatch` plus a host `launchd` job or wait for the next two-hour tick.

## Why it matters

Even after selection fall-through and survey accuracy are repaired, two structural gaps still leave hours of each five-hour allowance unused: a drifted live parent quietly caps dispatch below the approved fill-to-cap policy, and a two-hour polling grid leaves fresh windows sitting idle between reset time and the next tick whenever a bound session cannot arm a direct reset wake.

## What I tried

Cause pass on `agents/skills/maintenance/zcode-recurring-recipe.md` and `agents/skills/maintenance/zcode-dispatch-ladder.md` (`seen: 13`, triggers `T1` yes, `T2` yes):
- Why chain: fresh quota sits idle between ticks and the live parent runs stale wording (symptom) -> verify-first re-arm never checks body drift and the standing-parent carve-out blocks bound-session `CronCreate` while the backbone polls on `15 */2 * * *` (mechanism) -> the 2026-11-24 standing-backbone redesign (`docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md`) stopped recreating the parent on every turn without adding an in-place `CronUpdate` sync arm or a bound-session-safe post-reset wake (cause).
- Lean test failed (ask condition `A1`): deleting the standing-parent carve-out reintroduces the deleted-parent darkness class that `docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md` eliminated; fixing the cause requires adding a `CronUpdate` prompt-sync duty and/or changing the recurring cadence or post-reset wake rule on a harness surface with `seen: 13`, which is new or expanded machinery requiring operator approval under `AGENTS.md`.

## Examples

- Option 1 after: when a scheduler turn sees that `automation-8714ad41-6760-42b8-855e-d124dd417586` carries older template text, it patches the prompt in place via `CronUpdate` (which is ungated by the create cap) and uses the tighter cadence or verified reset-aligned wake so work resumes within minutes of a five-hour reset.
- Option 2 after: the operator patches the live prompt once now; future template edits drift again until noticed, and resets between `15 */2 * * *` ticks wait up to 119 minutes unless a host `launchd` job fires.
- Option 3 after: the live parent stays on the older single-child prompt and fresh windows keep idling between two-hour ticks.

## Words used

- `15 */2 * * *`: the cron schedule that runs the recurring scheduler at minute 15 every two hours.
- `A1`: the root-cause ask condition that triggers an operator question when no lean zero-machinery option fixes the cause.
- `AGENTS.md`: the repository guidelines file containing the machinery admission protocol.
- `CronCreate`: the runtime tool that creates a new scheduled automation record (blocked inside a bound automation session).
- `CronUpdate`: the runtime tool that edits an existing automation record in place (not blocked by the bound-session create cap).
- `T1`: the recurrence trigger, fired when a surface has three or more touching records in 60 days.
- `T2`: the machinery-on-machinery trigger, fired when a fix adds a rule, gate, or duty sentence to a harness surface.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`: the dispatch ladder module defining the standing-parent carve-out and bound-session scheduling rules.
- `agents/skills/maintenance/zcode-recurring-recipe.md`: the recurring carrier recipe defining the scheduler cadence, template prompt, and verify-first re-arm duty.
- `automation-8714ad41-6760-42b8-855e-d124dd417586`: the active recurring scheduler automation record in this workspace.
- `docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md`: the completed plan that introduced the standing recurring scheduler backbone.
- `launchd`: the macOS background job scheduler used as the out-of-session resume fallback.
- `pending_dispatch`: the scheduler state field that stores a parked dispatch intent when a session cannot create an automation directly.
- `seen`: the 60-day count of backlog rows and plans touching a surface, reported by `scripts/cause_check.py`.
- `verify-first re-arm`: the turn-start check that confirms the live recurring scheduler record exists before doing lane work.
