---
worth: yes
reason: a fired exec carrier died in 3 seconds with zero turns inside its own slot and left no successor, state note, or memory record; detection came 79 minutes later from a stranger turn, and post-reset coverage held only because unrelated pre-armed carriers happened to exist
where: agents/skills/maintenance/survey-arms.md (post-fire verification arm), agents/skills/maintenance/quota-policy.md
added: 2026-12-03
seen: 3
level: cause
plan: docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md
---
# Backlog: zero-turn fired carrier dies silently inside its slot with no successor

## Observed versus expected

Expected: a fired carrier that cannot start still leaves its slot covered, either by its own park-and-resume duties or by an immediate successor from the first turn that observes the death. Observed (2026-12-03): the exec carrier armed for 03:00:00Z fired into a window 11 minutes from reset (the probe had read 98 percent at 02:00); its session lived 3 seconds (ledger row created 1796266808294, updated 1796266811891, outcome failed, zero turns) and wrote nothing. The next observation was a stranger turn's bookkeeping note at 04:18:40Z (carrier-liveness zero-turn). The post-reset queue stayed covered only because unrelated pre-armed carriers fired at 03:12, 03:21, and 03:30. Prior witnesses in the same class: the 2026-11-23 startup-turn provider failure (carrier errored before any duty, slot uncovered) and the 2026-11-17 host-asleep skipped drops.

## Why it keeps happening

A session that dies before its first turn cannot run its own quota leg, quota-pause resume arm, or any park duty; those defenses all assume the session started. The post-fire verification arm that does observe the death is warning-only and runs on other turns' schedules, so the failed fire produces a note instead of a successor, and the slot stays dark until some unrelated carrier happens to fire.

## Candidate directions

Promote the observation to arming: the post-fire verification arm, or any touching turn reading a failed or zero-turn fire inside its own slot, arms the blocked-retry successor immediately in the D-18 blocked-retry arm shape, one bounded retry at a fit-checked slot. This is net growth on a harness-internal surface, so it carries the admission fields in the entry: the same-repo witness stack above plus the operator's 2026-12-03 indefinite-operation direction as the explicit net-growth approval, warning-only first landing with promotion on a true catch. An arming-time alternative (avoid scheduling exec one-shots into a known-exhausted tail) is priced as a partial: the arming session cannot foresee the fire-time window state, so it only shrinks the class. Keep-warning-only is the rejected baseline; it prices one dark slot per zero-turn death with detection latency bounded only by other turns' cadence.
