---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Asks for an emission-boundary mechanism on maintenance dispatch loop; no other-project witness
where: agents/skills/maintenance/zcode-dispatch-ladder.md
added: 2026-11-23
---
# Backlog: the FIRST ACTION emission loop fired after both sanctioned pre-mutation listings were consumed, with narrated self-recognition defied twice

- **Skill/step:** the maintenance dispatch discipline's loop surface (`agents/skills/maintenance/zcode-dispatch-ladder.md`, "Dispatch discipline and loop stand-down") plus the child FIRST ACTION's step-3 confirm listing (`agents/skills/maintenance/duties-core.md`)

## Observed versus expected

Observed (2026-11-23 04:42-04:45Z, the 04:40 authoring carrier automation-ff3e9f42's session; development_lessons #59 fifth ordinal): the session wrote the decision-first park (`pending_rearm` plus its paired payload copy) state-first, then performed exactly the one duty-mandated step-3 confirm listing, resolved the decision from it (no ENABLED recognition match; the four armed exec children failed the containment conjunct so the armed-child hold did not trip), and then emitted FOUR identical listing calls with the decided parent create never sent. The session recognized the loop signature in its own narration between the third and fourth listing (an explicit "I stop listing now and emit the recorded mutation") and still emitted the fourth listing. Recovery came only through the loop guard's own stand-down state write (the `rearm_note` recorded, the automation-primitive surface closed for the rest of the session), after which zero primitive calls occurred and the session completed its remaining non-primitive lanes in full (walk, authoring, review rounds, landing c8d1b611c, teardown). Expected: the discipline already pins that after a decision-first park "the only permitted next primitive calls are the recorded mutations" and that a duty-mandated listing "precedes or intervenes between the mutations without being the loop signature" - so the call after the confirm listing should have been the create, and the deviation should have been caught at the second listing, not the fourth.

## Mechanism

The discipline's enforcement point is session judgment at exactly the moment the pathology lives: nothing at emission time distinguishes "the one confirm listing the duty mandates" from "one more confirm listing", the one-recorded-mutation carve-out never engages because the looped session never attempts any mutation at all, and in-context rule text plus self-narrated recognition demonstrably fail (this witness and the 2026-11-03 witnesses agree). The sanctioned recovery contained the damage completely: the loop cost only the parent create, which both the parked intent and the armed sibling carriers covered.

## Suggested direction

Price an emission-boundary mechanism for the post-park window on the owning surface: after a decision-first park records a decided automation mutation, the session's next automation-primitive call is validated against the recorded decision by a readable surface rather than by session judgment (the shape question is the design input; the repository guidelines' Machinery admission protocol prices any proposal, and the standing answer - park plus guard stand-down plus sibling re-arm, damage bounded to the one parked mutation - may be the accepted terminal with the witness appended to #59 instead). The row records the witness and the question; it pre-decides neither.

## Evidence

- `.ai-playbook/scheduler-state.json`: the `pending_rearm` record (decided_at 2026-11-23T04:42:45Z) and the `rearm_note` (2026-11-23T04:45:00Z) naming four identical listing emissions with the create never emitted
- The session's own turn output narrating the signature between the third and fourth listing, then emitting the fourth
- The completed run: the plan 2026-11-23-finalize-stale-ledger-tip-no-sanctioned-arm.md landed c8d1b611c with the authoring lanes unimpaired (the stand-down's surface scoping worked as designed)

## Rejected alternatives

- Append a fifth witness directly to `docs/maintenance/development_lessons.md` #59: rejected; the corpus lesson already carries four recurrences and the recurrence route (learn Step 1.8/1.9) routes third-plus ordinals to the owning surface's backlog instead of corpus growth
- Treat the same-second twin-carrier fire as part of this family: rejected; both twins fired and the branch claim arbitrated cleanly (no dropped-carrier incident); that shape belongs to the delivered twin-recording duty, not the emission-loop family
