---
worth: yes
reason: one child-cap alert from one lineage froze all scheduler child dispatch for hours while the primary quota sat near zero used, until a human cleared it by answer
where: agents/skills/maintenance/guards.md, agents/skills/maintenance/failure-cap.md
added: 2026-12-05
seen: 2
level: cause
---
# Scope the G2 child-cap freeze so abundant quota does not idle behind one alert

## Observed versus expected

The G2 rule stops SCHEDULING CHILDREN fleet-wide when consecutive no-
progress failures reach three, and only a human clears the alert; agents
never self-clear (only the bookkeeping queued-execution-starved class has a
self-clear path). On 2026-12-05 the alert tripped at 15:46Z and stood until
the operator cleared it by answer in a later interactive session: every
scheduler turn from 15:40Z through the clear stood down identical verify-
clean context-ceiling frames (15:40Z, 16:00Z, 16:20Z, 16:40Z, 17:00Z
recorded), while the primary window ran at 1 percent used with hundreds of
minutes remaining. The evening exec carriers could work only because they
were hand-armed user-directed payloads, not scheduler dispatches. Expected:
the freeze prevents runaway failure loops without idling every lane behind
one lineage's failures when quota is abundant.

Related blocked-parent class, same root: session exits that hand work back
to the standing parent assume the parent can serve. The 200k context-
ceiling dual exit (automation-c830f1ab, ~172k, loop-exit:context-wall)
explicitly arms no resume because "the standing parent carries the loop
past it"; a G2-blocked parent defeats that handoff, so the ceiling exit
also idles. Any fix here should cover both exits.

## Why it keeps happening

The cap's design goal (stop a runaway no-progress loop) and its scope
(fleet-wide, human-clear-only) are one sentence. There is no middle state
between "all scheduling continues" and "all scheduling stops", and no
bounded de-escalation, so one alert freezes every lane for as long as the
operator is away.

## Candidate directions

1. Lane-scoped freeze: the alert blocks scheduling into the failing child's
   lane (or kind) only; other lanes continue with the existing per-dispatch
   guard set re-run at each dispatch.
2. Bounded auto-downgrade: after N consecutive healthy turns the alert
   downgrades from fleet-wide to lane-scoped, operator-visible in the alert
   object, never self-clearing to zero.
3. Status quo (fleet-wide, human-clear-only) plus an operator-away path:
   the trip writes a question file the next interactive session serves.
Every option is a guard change and needs the operator's choice: question
`docs/history/questions/2026-12-05-g2-freeze-scope-when-quota-is-abundant.md`.

## Witness

The 2026-12-05 15:46Z trip through the operator's manual clear: five verify-
clean stand-down turns, abundant quota, zero loop dispatches; the operator
re-issued the indefinite-operation directive the same evening.
