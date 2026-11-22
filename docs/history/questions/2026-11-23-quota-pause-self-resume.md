---
asked: 2026-11-23
for:
  - docs/history/backlog/2026-11-23-quota-pause-self-resume-arm.md
answer: "Arm a resume always"
---
# Question: When a working session pauses itself because the provider quota is exhausted, should it schedule its own automatic resume before stopping?

## Options

1. Arm a resume always: the session schedules its own one-shot continuation at the projected reset
   time with a reload-and-re-derive payload. Recommended: it reuses the resume-carrier pattern the
   dispatch lanes already mandate and removes the daily manual resume toil. Cost: one more scheduled
   task per pause, and the retained-task limit already constrains the fleet.
2. Record only: the pause note names the next step and states that no carrier was armed; the
   operator resumes by hand. Cost: the manual toil stays, but the operator keeps full control of
   when work resumes.
3. No change: keep the current behavior where some pauses arm a carrier and some do not. Cost: the
   toil and the inconsistency both stay.

## What happened

On 2026-11-23 four in-session lanes stopped at provider quota walls. The operator typed bare
"resume" more than twenty times across them. Two pauses armed their own one-shot resume carrier and
resumed cleanly; the rest consumed only manual resumes. The dispatch lanes already pair every parked
queue with an armed resume carrier, so the continuity pattern exists in the repository and works
when a session uses it.

## Why it matters

Each manual resume costs an operator round trip and lost lane momentum. A paused lane without a
carrier waits silently until a human notices, and the resumed session depends on whoever typed the
resume remembering to ask for the skill reload and the state re-derivation.

## What I tried

The cause pass ended at ask condition A1 (no lean option fixes the cause): the recurring gap is that
pause continuity is discretionary for in-session authoring, and every arm that makes it consistent,
including the record-only arm, is a duty sentence, which the repository counts as machinery.
Machinery additions need an operator decision, so this question. The no-change arm deletes nothing
and fixes nothing; no removal candidate exists because no existing rule blocks the change.

## Examples

- Arm a resume always: a session stops at the wall, schedules its continuation for the reset time,
  and the continuation reloads the lane's skills, re-derives state from disk, and finishes the plan.
- Record only: the session stops and its report says "paused at the wall, next step is review
  round 3, no carrier armed"; the operator resumes it later by hand.
- No change: the next wall produces the same mix of armed and unarmed pauses, and the operator
  keeps typing "resume".

## Words used

- provider quota: the usage allowance that periodically blocks new model requests until it resets.
- resume carrier: a scheduled one-shot task whose payload tells a fresh session to continue the
  parked lane.
- duty sentence: a binding must-do instruction in skill text; the repository counts it as machinery.
- in-session authoring: the deciding session runs the plan-authoring loop itself instead of
  dispatching a child.
- park-with-carrier: the existing dispatch-lane rule that pairs a parked queue with an armed resume
  carrier.
- retained-task limit: the runtime cap on how many scheduled tasks may exist at one time.
- A1: the root-cause ask condition that sends a decision to the operator when no lean option fixes
  the cause.
