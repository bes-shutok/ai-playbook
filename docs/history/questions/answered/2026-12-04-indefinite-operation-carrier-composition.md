---
asked: 2026-12-04
answer: "Indefinite default at arming; habitual count wording lands report-only and the automation prohibition gains a loop carve-out"
for:
  - docs/history/backlog/2026-12-04-carrier-payload-composition-defeats-indefinite-operation.md
  - docs/history/backlog/2026-12-04-occupied-pick-boundary-idles-window-no-follow-on.md
  - docs/history/plans/2026-12-04-indefinite-operation-carrier-composition.md
  - docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---

# Question: should the arming step default schedule-ask payloads to indefinite operation?

## Options

1. **Indefinite default (recommended).** A schedule ask with no explicit full-stop order arms a payload with no unit cap.
Its stop clauses land report-only.
Its automation prohibition carves out the loop's own re-arm, successor, and quota-pause duties.
Habitual count wording such as "exec 1 plan" lands as a report expectation.
It is never a hard cap.
It sits beside the operator's original words.
The occupied pick exit arms one bounded follow-on carrier at a claim-release horizon.
The cost: armed payloads no longer match the ask's literal unit count.
A second cost: one redundant follow-on dispatch when a claim releases early.
2. **Keep explicit caps hard.** The arming step keeps composing verbatim caps and the blanket prohibition.
The operator writes uncapped asks by hand when indefinite behavior is wanted.
The cost: the witnessed class repeats, and every legacy-worded ask converts a five-hour window into at most one unit.
A prohibition-only payload arms nothing at any exit.

## What happened

On 2026-12-04 at 08:45 WET the one-shot exec carrier automation-7069f589 fired with a payload armed the previous evening.
The operator's habitual wording "exec 1 plan ... stop when it has landed" composed as a hard cap.
Beside it sat the arming boilerplate "Never create, schedule, patch, or delete automations".
All five open plans were claim-held by live peer sessions.
The session stood down 0/1 about one minute into a fresh five-hour window and could arm nothing.
The parent's 09:55Z echo turn then held both lanes at the fleet cap, at 4>=3.
The fourth slot was the ended rule29 claim under the conservative unknown-record rule.
Quota stood at 68 percent with 230 minutes to reset, and three authoring prompts sat queued.
The answered 2026-11-29 cap-wording decision made stated stop clauses report-only but kept explicit caps hard.
The asks kept stating caps, so the doctrine never engaged for hand-armed carriers.

## Answer

The operator directed indefinite operation in-chat the same morning.
Verbatim direction: "analyze why this and neighbor session didn't proceed with execution or authoring while there were a lot of 5h allowance. Create backlogs on how to make maintenance working indefinetely (untill no tasks or 5h limit, in later case just schedule right after 5h). Then investigate these".
This answers Option 1.
The loop works until no task remains or the five-hour wall.
At the wall, the existing reset-anchored successor schedules the resume right after reset.
