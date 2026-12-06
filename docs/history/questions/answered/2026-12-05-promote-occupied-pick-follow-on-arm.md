---
asked: 2026-12-05
for:
  - docs/history/backlog/2026-12-05-race-loser-idles-window-no-armed-follow-on.md
  - docs/history/plans/2026-12-07-starved-carrier-lane-switch.md
answer: "sure we can promote, but if all plans are taken and there is nothing to execute the session should switch to authoring instead. The idea of maintenance be able to exec and auth was that it will consciously select what is more appropriate now. So even if operator ordered one thing it's ok for maintenance skill to switch to other duties if the ordered thing is not possible to process"
---

# Question: should the occupied-pick follow-on arm be promoted from warning-only to ordering the create?

## Options

1. **Promote (recommended).** The arm orders the create it already
proposes: when the re-survey reads all-claims-held and the quota probe
reads continue, the session arms one bounded follow-on one-shot at the
claim-release horizon, fit-tested per the Occupied-lane chaining duty's
slot arithmetic, with the arm's existing guards unchanged (no proposal
when a standing armed retry for the lane exists, one proposal per
boundary). The race loser hands its unused window to a real carrier
instead of ending.
The cost: one extra dispatch when a claim releases early (the admission's
priced false-positive), now armed rather than report-only.
2. **Keep warning-only.** Losers keep exiting at the dry boundary; the
parent's next turns and hand-armed carriers own the pickup.
The cost: the witnessed class repeats; the 2026-12-05 loser idled 292
minutes at 1.0 percent quota while both plans landed about an hour later.

## What happened

The arm landed 2026-12-04 warning-only, admitted on the answered
indefinite-operation question with the class "witnessed twice in two
nights". On 2026-12-05 at 17:55 WET three carriers raced two open plans;
the loser exited 0/1 with the eligible set empty for it and the window
almost unused. The arm recorded its proposal; no create was ordered. This
is the third witness of the class and the first time the arm's own
promotion gate has something to promote.
