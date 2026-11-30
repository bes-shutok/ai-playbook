---
worth: yes
reason: standing recurring parent retains stale pre-fill-to-cap prompt indefinitely because verify-first re-arm forbids updating a live parent, and the 2h recurring cadence plus bound-session CronCreate cap leaves up to 2 hours idle after a 5h reset or early exit
where: agents/skills/maintenance/zcode-recurring-recipe.md
added: 2026-12-02
seen: 13
level: cause
---
# Backlog: live recurring parent prompt drift and post-reset cadence dead zones interrupt indefinite maintenance

## Problem

Two carrier-lifecycle gaps prevent maintenance from running continuously until no tasks remain or the five-hour limit and resuming right after the five-hour reset:

1. **Live recurring parent prompt drift never heals:** The standing recurring carrier `automation-8714ad41-6760-42b8-855e-d124dd417586` still runs the obsolete pre-2026-11-24 prompt (`"decide per lane and schedule at most one execution and one authoring child per the skill"`) rather than the current template in `agents/skills/maintenance/zcode-recurring-recipe.md:9` (`"decide per lane and dispatch children fill-to-cap per the skill"`). Because `agents/skills/maintenance/zcode-recurring-recipe.md:16` (`Turn-start carrier re-arm duty`) verifies a live parent only by recognition title, opening phrase, and repo root, and never patches body drift on an ENABLED parent, the drifted single-child prompt persists across dozens of turns (79 runs as of 2026-12-02).
2. **Two-hour cadence dead zones and bound-session reset-wake gap:** `agents/skills/maintenance/zcode-recurring-recipe.md:3` pins the steady-state recurring backbone to `15 */2 * * *` (every 2 hours). Meanwhile, `agents/skills/maintenance/zcode-dispatch-ladder.md:30` (standing-parent carve-out + ZCode automation-born create cap) prevents a parent-bound session from calling `CronCreate` for a reset-anchored one-shot at `reset_at_epoch + 10 min`, forcing fallback to `pending_dispatch` plus a host launchd job (or waiting on the `:15 */2` backbone). Whenever a 5h window resets between ticks (for example `07:40:17Z`, waiting until `08:15Z`), or a one-shot finishes early or hits a covered stand-down (for example `02:40Z` waiting until `04:15Z`, `06:16Z` waiting until `08:15Z`), up to two hours of fresh 5h quota sit idle.

## Evidence

- Observed 2026-12-02 in live `CronList`: `automation-8714ad41-6760-42b8-855e-d124dd417586` (`15 */2 * * *`, `runCount: 79`) carries `"schedule at most one execution and one authoring child per the skill"` instead of `agents/skills/maintenance/zcode-recurring-recipe.md:9` (`"dispatch children fill-to-cap per the skill"`).
- Observed 2026-12-02 quota probe and scheduler state: primary 5h window reset at `07:40:17Z` while next recurring backbone tick was `08:15:00Z` (`35` minutes idle without manual one-shots); earlier `02:40Z` dry exits and `06:16Z` false dry exit left `95` to `119` minutes idle until the next `:15 */2` tick.
- `CronUpdate` is explicitly ungated by the ZCode automation-born create cap (`agents/skills/maintenance/zcode-dispatch-ladder.md:24`), yet no recipe arm uses it to reconcile a drifted standing parent prompt or align a post-reset wake.

## Suggested fix

Because fixing both halves either adds a prompt-drift reconciliation duty (`CronUpdate` check on live parent body drift) or changes the backbone cadence / post-reset wake mechanism on harness-internal surfaces with `seen: 13`, route the design choice through an operator question under `docs/history/questions/` (ask condition A1: machinery/cadence choice on a recurring surface):
- Option 1: allow verify-first re-arm to patch a drifted standing parent prompt in place via `CronUpdate`, and tighten the backbone / post-reset wake path (for example a shorter cadence or verified reset-aligned wake) so maintenance resumes within minutes after every 5h reset.
- Option 2: one-time manual `CronUpdate` of the live parent prompt and keep the `15 */2 * * *` cadence with launchd reset-wake fallback only.

## Why not fixed now

Adding a prompt-sync duty or changing the recurring carrier cadence adds/modifies harness machinery on a surface with `seen: 13` (T1 yes, T2 yes), which requires operator approval under the Machinery admission protocol (`AGENTS.md`) and `root-cause` ask condition A1.

## Why it keeps happening

Symptom: the live scheduler parent keeps running stale `"at most one"` instructions and fresh 5h quota windows sit idle up to 2 hours between `:15 */2` ticks. Mechanism: `zcode-recurring-recipe.md:16` checks only recognition prefix and never reconciles template body drift, while `zcode-recurring-recipe.md:3` fixes a 2-hour polling cadence and `zcode-dispatch-ladder.md:30` blocks bound-session `CronCreate` for reset-anchored wakes. Cause: the 2026-11-24 standing-backbone redesign (`docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md`) stopped recreating the parent on every turn without adding prompt-drift sync or a bound-session-safe reset wake that does not rely on `CronCreate`.
