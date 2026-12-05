---
asked: 2026-12-05
for:
  - docs/history/backlog/2026-12-05-g2-alert-freezes-loop-dispatch-fleet-wide.md
answer: "Lane-scoped freeze (Recommended)"
---

# Question: how should the G2 child-cap alert bind when quota is abundant?

## Options

1. **Lane-scoped freeze (recommended).** The alert blocks scheduling into
the failing child's lane or kind only; other lanes keep dispatching with
the existing per-dispatch guard set re-run at every dispatch. One lineage's
failures no longer idle unrelated lanes, while the failing lane stays
frozen until a human clears it (agents never self-clear, unchanged).
The cost: a failing pattern that spans lanes needs a human sooner, since
the healthy lanes keep consuming quota the operator may want conserved.
2. **Bounded auto-downgrade.** The alert stays fleet-wide for N turns and
then downgrades to lane-scoped, operator-visible in the alert object,
never self-clearing to zero. Covers the operator-away case without a
permanent scope change.
The cost: the fleet resumes partially without a human in the loop, which
is exactly what the human-clear rule was written to prevent.
3. **Status quo plus operator-away question file.** The freeze stays
fleet-wide, human-clear-only; the trip additionally writes a question file
so the next interactive session can serve the operator's choice.
The cost: abundant quota keeps idling until a human happens to look; the
witnessed stand-downs were all verify-clean idles.

## What happened

On 2026-12-05 the G2 alert tripped at 15:46Z and stood until the operator
cleared it by answer in a later interactive session. Every scheduler turn
in between stood down verify-clean (15:40Z through 17:00Z recorded) while
the primary window ran at 1 percent used with hundreds of minutes
remaining. The same blocked-parent root defeats context-ceiling exits: the
200k dual exit (automation-c830f1ab) armed no resume because the standing
parent carries the loop, and a blocked parent cannot.
