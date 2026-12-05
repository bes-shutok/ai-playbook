---
worth: yes
reason: the losing session of a same-slot carrier race dry-exits with the five-hour window almost unused while the warning-only follow-on arm never orders a create
where: agents/skills/maintenance/template-authoring.md (occupied-pick follow-on arm), agents/skills/maintenance/decisions.md (Occupied-lane chaining)
added: 2026-12-05
seen: 4
level: cause
plan: docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---
# Give a race-losing carrier a bounded armed follow-on at claim release

## Observed versus expected

When N carriers carrying the same exec ask fire one slot, the losers skip-
and-report each claim-held plan and then dry-exit: the eligible set is empty
for THEM, so conservation ends and the window idles. On 2026-12-05 at
17:55 WET three carriers raced two open plans; the loser exited 0/1 with
the primary quota at 1.0 percent and 292 minutes remaining, creating zero
worktrees and zero branches. The occupied-pick follow-on arm (landed
2026-12-04, warning-only, review 2027-03-04) anticipated exactly this
class ("witnessed twice in two nights") but is warning-only: it records a
proposal and orders no create, so the loser still exits and the slot's
remaining allowance is spent by nobody. The every-20-minutes parent turns
re-survey, but a scheduler turn that sees all claims held cannot dispatch
either, so nothing re-enters until a claim releases and a LATER turn or a
hand-armed carrier happens to fire.

Expected: the loser's exit leaves a bounded, fit-tested follow-on that
fires at the claim-release horizon, or the promoted arm orders that create
itself.

Witnessed again 2026-12-06: three same-family carriers (03:57, 04:00,
04:25 WET) raced a surface whose three open plans were all operator-held;
the 04:25 loser exited 0/0 with the primary window at 12 percent used and
roughly four hours remaining. The operator's promotion answer is recorded
in docs/history/questions/2026-12-05-promote-occupied-pick-follow-on-arm.md
(promote the arm, with the condition that a session ordered into an
impossible lane switches to the other maintenance duties); consumption of
that answer is tracked by
2026-12-06-answered-questions-sit-unconsumed-no-consumption-duty.md.

## Why it keeps happening

The 2026-12-04 admission deliberately landed the arm warning-only until a
landing promotes its mirror text to order the create. No promotion trigger
has been pulled: the arm never ordered a create, so it has never caught
anything, and the class it watches keeps repeating (twice in two nights at
admission, a third witness tonight). Promotion requires the operator's
net-growth answer per the machinery admission protocol.

## Candidate directions

Promote the occupied-pick follow-on arm to order the create: one bounded
follow-on one-shot at the claim-release horizon, fit-tested per the
chaining duty's slot arithmetic, no carrier when a standing armed retry
exists (the arm's own guards). Question
`docs/history/questions/2026-12-05-promote-occupied-pick-follow-on-arm.md`.
Alternative: keep warning-only and accept loser idles; the operator page
collapses duplicate carriers instead.

## Witness

The 2026-12-05 17:55 WET three-carrier race: loser dry exit 0/1 at 1.0
percent quota with 292 minutes remaining; both plans landed by the winning
sessions about one hour later.
