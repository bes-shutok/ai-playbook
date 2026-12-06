---
worth: yes
reason: the 09:00 WET restrict-worded exec carrier on 2026-12-07 read 0 eligible of 2 open plans, both claim-held by stalled holders, while the authoring lane held two unclaimed entries early in a fresh 5h window; it stood down with no lane switch and no follow-on armed
where: agents/skills/maintenance/SKILL.md (Starvation switch, Mode enforcement), agents/skills/maintenance/zcode-dispatch-ladder.md (Interactive dispatch template arming composition), agents/skills/maintenance/template-execution.md (EXECUTION CLAIM restrict-wording stand-down, SCOPED DRY-EXIT REPORT DUTY)
added: 2026-12-07
seen: 46
level: cause
---
# A restrict-worded exec carrier stands down instead of switching to the other lane

## Observed versus expected

At 09:00 WET on 2026-12-07 a one-shot exec carrier fired into a plans-only mandate. Its census: 0 eligible of 2 open plans. Both were claim-held by stalled holders (one parked needs-operator since 16:36Z the day before, one dark since 23:16Z). The authoring lane held two unclaimed plan-lane entries. They were filed 07:51Z and 07:53Z and first claimed by author sessions at 09:32Z and 09:49Z. The carrier exited early in a fresh 5h window (the prior window's reset fell at 08:43Z). The night arc it inherited ran at 19-54 percent used, as docs/history/questions/2026-12-07-claim-stall-release-approval.md records. It stood down 0/1 with no lane switch and no armed follow-on.

The night context rounds out the arc. The 02:00 one-shot executed the session-rem plan 1/1 (landed fdeeeba88). The 03:00 one-shot read 0 eligible of 3 open and stood down. Its prompt queues were empty on disk at that time. No lane switch was available to it. The 05:32 one-shot never spawned a session; the state records the fire showing no session. From 01:10Z through 07:30Z the recurring parent recorded about twenty ceiling-boundary turns with dispatch=none.

Expected: a carrier whose ordered lane has no dispatchable work switches to the other maintenance duties. The operator answered exactly this on 2026-12-05 in docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md:

> "even if operator ordered one thing it's ok for maintenance skill to switch to other duties if the ordered thing is not possible to process"

No carrier did.

## Why it keeps happening

Three texts compose without a rule for their interaction. Mode enforcement (agents/skills/maintenance/SKILL.md, Loop modes) resolves exec-mode D2 to D3 and closes the authoring lane. The Starvation switch in the same section lifts that exclusion only when the session invokes it, and nothing orders the invocation. The fired payload carries the operator's restrict wording ("Plans only", "Do not run prompt entries or ad-hoc backlog items"). It also carries a stop-clause classification naming no lane-switch arm. At the boundary the carrier resolves the conflict conservatively: it stands down. The two restrict-wording surfaces also disagree with each other. The dispatch-ladder composition reads "Plans only" as plans-first preference with segment fall-through. The EXECUTION CLAIM paragraph in template-execution.md reads the same wording as a hard stand-down with no fall-through. The arming composition answer (docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md) classifies stop clauses and automation prohibitions. It never composes restrict wording against the Starvation switch, and it never reconciles the two restrict-wording surfaces.

## Candidate directions

(a) Reconcile the conflicting restrict-wording surfaces and classify restrict wording as segment priority inside the ordered lane, not a lane fence. When the ordered lane has no dispatchable work, the carrier runs the Starvation switch into the other lane. The boundary covers the occupancy and starvation cases. The switch runs under the same guards. The exit report records the switch beside the operator's original words. (b) The payload template's stop-clause classification block gains an explicit lane-switch clause. The fired session then reads the switch as part of its contract rather than as a conflict. (c) Keep conservative stand-downs. Rejected by the operator's recorded direction above.

## Witness

The 09:00 WET carrier on 2026-12-07: 0/1 stand-down at a stalled-claims wall while two unclaimed authoring entries stood and quota was plentiful. No lane switch, no armed follow-on. The parent's ceiling-boundary coast (01:10Z-07:30Z, dispatch=none) is owned by the in-flight plan/ceiling-walk-rebind-leg entry. The 05:32 fire miss is the landed carrier-fire-failure-silent-gap class.
