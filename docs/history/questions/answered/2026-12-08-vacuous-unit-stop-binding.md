---
asked: 2026-12-08
for: []
answer: "analyze why this and neighbor session didn't proceed with execution or authoring while there were a lot of 5h allowance. Create backlogs on how to make maintenance working indefinitely (until no tasks or 5h limit, in latter case just schedule right after 5h). Then investigate these"
---

# Question: Should a stop order after one unit still end the session when the unit completes nothing?

## Words used

- **Unit**: the counted work a payload names, for example one authored plan.
- **Stop order**: payload wording such as "then stop" that ends the session after the named unit.
- **Vacuous unit boundary**: the boundary reached with zero units completed because the scoped source held nothing to pick.
- **Across-surface verification**: the check listing open plans, unclaimed prompt entries, and investigate-eligible uncovered backlog rows together.
- **Reset-anchored successor**: the carrier armed to fire right after the five-hour quota reset.
- **Indefinite default**: the answered 2026-12-04 arming rule for asks without explicit full-stop orders.
- **Starvation switch**: the maintenance rule that switches an empty lane to workable items in the other lane.
- **Loop carve-out**: the arming rule keeping the loop's own re-arm, successor, and quota-pause duties callable despite a non-loop automation ban.
- **`AGENTS.md`**: the repository guidelines file housing the Arming composition rule.
- **`agents/skills/maintenance/SKILL.md`**: the maintenance skill file housing the Starvation switch and queue-empty invariant.
- **`docs/history/prompts/plan/`**: the directory holding queued authoring prompt entries.
- **`docs/history/backlog/`**: the directory holding open backlog rows.
- **`docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md`**: the answered 2026-12-04 question setting the indefinite default for asks without explicit full-stop orders.
- **`docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md`**: the answered 2026-12-05 question backing starvation-switch precedence over plans-only wording.
- **`docs/history/backlog/2026-12-04-interactive-exec-error-endings-stall-fleet-dispatch.md`**: an uncovered backlog row ready on commit `e7d15d198` and picked later that morning.
- **`docs/history/backlog/2026-12-07-children-writer-shape-drift-recurred-post-remedy.md`**: a second uncovered backlog row ready on commit `e7d15d198` and worked earlier that morning.
- **`agents/skills/answer/SKILL.md`**: the skill owning how operator chat replies are recorded into question files.
- **`plan:`**: the backlog front-matter field naming a covering plan when one exists.
- **`worth: yes`**: the backlog front-matter marker indicating an actionable row.
- **`automation-2e618cfb`**: the scheduled one-shot author carrier that fired at 02:39`Z`.
- **`automation-23a2f9b5`**: the scheduled one-shot author carrier that fired at 03:00`Z`.
- **`automation-bea65421`**: the scheduled one-shot execution carrier that fired at 07:40`Z` and recorded its uncovered-backlog pick at 07:50`Z`.
- **`e7d15d198`**: the `main` branch tip across the overnight 02:39, 03:00, and 07:40 fires.
- **`1d711d56e`**: the foreign branch commit standing checked out in the primary worktree during those runs (`e7d15d198` plus one question-held row).
- **`7a3094ba1`**: the evening commit that emptied the queued authoring entries directory.
- **`557073797`**: the next morning commit that added a new queued authoring entry.
- **`2fd536c83`**: the repository tip used when computing the 60-day recurrence counts.
- **`2ffce01c9`**: the commit filing a peer question from an uncovered backlog row on the overnight tree.
- **`queue-empty`**: the exit token meaning fresh across-surface listings found zero dispatch-eligible work.
- **`WET`**: Western European Time, the host local timezone.
- **`Z`**: UTC timestamp suffix.

## Options

Recommended: Option 1.
Why: The operator directed indefinite operation until no task remains or the wall, and the witnessed idling missed ready backlog work at a vacuous boundary.

1. **Stop binds on completed units only.** A stop order after one unit ends the session only after that unit completes with real work. A vacuous unit boundary continues service under the indefinite default. That service verifies across surfaces and runs until no task remains anywhere or the five-hour wall. At the wall, the reset-anchored successor schedules the resume right after reset. A scoped dry exit verifies across surfaces before claiming an empty queue, or labels its narrower scope beside the exit token. The quota snapshot lands beside the decision. Cost: an explicit-stop ask runs past its literal unit count when the first unit resolves vacuously, and dry walks run one extra listing.
2. **Keep the stop hard at every boundary.** Sessions exit at a vacuous unit exactly as the literal wording reads. Cost: the witnessed class repeats. Any night whose scoped source is empty at fire time idles a fresh five-hour window even when uncovered backlog rows sit ready.

## What happened

On 2026-12-08 at 02:39 and 03:00 `WET`, `automation-2e618cfb` and `automation-23a2f9b5` fired into a fresh five-hour window.
The window held about 100 and 97 percent allowance.
Across both fires, `main` stood at `e7d15d198` while the primary checkout sat on `1d711d56e`.
`docs/history/prompts/plan/` held zero files from `7a3094ba1` until `557073797`, and both open plans were branch-claimed by live worktrees.
On `e7d15d198`, `docs/history/backlog/` held 15 rows without a `plan:` pointer: 14 carried `worth: yes`, and 1 was question-held.
Commit `1d711d56e` added one question-held row, leaving the same ready uncovered set.
At 07:40`Z`, `automation-bea65421` fired, claimed at `e7d15d198`, switched lanes, and at 07:50`Z` picked `docs/history/backlog/2026-12-04-interactive-exec-error-endings-stall-fleet-dispatch.md`.
Earlier at 04:02`Z`, a peer worked `docs/history/backlog/2026-12-07-children-writer-shape-drift-recurred-post-remedy.md` and filed question `2ffce01c9`.
Both overnight payloads carried the loop carve-out and the stop text "after that one authoring completes (plan landed)".
Both exited with "0 entries, 0 declined, 0 skipped, 0 picked" and no quota snapshot.
At 02:39, `automation-2e618cfb` ran an across-surface census and avoided `queue-empty`, yet declined conversion solely on "then stop" (digest 02:44`Z`).
At 03:00, `automation-23a2f9b5` walked only `docs/history/prompts/plan/` and recorded `queue-empty` without checking the backlog (digest 03:03`Z`).
Zero authorings completed, so the stop predicate never fired.

## Why it matters

Every overnight one-shot with a stop order idles its whole window when the scoped source is empty.
Uncovered backlog rows sit ready on the same commit while paid five-hour allowance goes unused.
Recording `queue-empty` from one directory also hides that dispatchable work in the fleet records.

## What I tried

The cause pass ran on both surfaces at base `2fd536c83`.
Seen is 27 for `AGENTS.md` and 44 for `agents/skills/maintenance/SKILL.md` in 60 days.
Both counts sit far past the recurrence trigger.
`docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md` defaults asks without explicit full-stop orders to indefinite operation.
`AGENTS.md` binds explicit full-stop orders as session boundaries, yet neither document covers "then stop" or zero-completion boundaries.
`agents/skills/maintenance/SKILL.md` keeps explicit full-stop orders above the starvation switch (citing `docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md`).
Removing the stop family would erase deliberate bounded sessions.
A standalone exit validator would add machinery with no witnessed consumer-project incident.
Amending the composition and scoped-walk exit duty sentences grows or modifies harness rules, so no lean option fixes the cause without approval.

## Examples

Option 1 before: the 02:39 carrier finds the scoped queue empty and exits at 02:44`Z` while uncovered backlog rows wait.
Option 1 after: the same carrier verifies across surfaces, switches to ready uncovered backlog work, and runs until no task remains or the wall.
Option 2 before: the 02:39 carrier finds the scoped queue empty and exits at 02:44`Z` with zero units done.
Option 2 after: the same carrier still exits at 02:44`Z` with zero units done, leaving the window idle and the backlog untouched.

## Answer

The operator directed indefinite operation in-chat on 2026-12-08 in the fired carrier's continuation session.
Recorded operator direction follows (spelling fixed silently per `agents/skills/answer/SKILL.md`).
"analyze why this and neighbor session didn't proceed with execution or authoring while there were a lot of 5h allowance. Create backlogs on how to make maintenance working indefinitely (until no tasks or 5h limit, in latter case just schedule right after 5h). Then investigate these"
This answers Option 1.
