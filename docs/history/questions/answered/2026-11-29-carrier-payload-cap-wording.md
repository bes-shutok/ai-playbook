---
asked: 2026-11-29
answer: "Normalize at arming (Recommended)"
for:
  - docs/history/backlog/2026-11-29-carrier-payload-stated-caps-defeat-conservation.md
  - docs/history/plans/2026-11-29-carrier-payload-cap-wording-normalization.md
---

# Question: may the arming step treat stated stop clauses in schedule-ask payloads as report-only defaults under the conservation doctrine?

## Options

1. **Normalize at arming (recommended).** The payload assembly in the arming step composes the conservation default into every schedule-ask payload: a stop clause lands as a report requirement (the fired session still reports the dry boundary and its outcome), the work continues until the eligible set is empty through switched-lane reach or the five-hour wall, and only explicit cap wording such as "at most N" or "stop after the first" stays a hard boundary, named in the armed record beside the operator's original wording. The cost is one arming-time composition step and armed payloads that no longer match the operator's literal ask text.
2. **Keep verbatim payloads.** Sessions keep reading stated stop clauses as hard boundaries; the operator edits each ask's wording by hand when indefinite behavior is wanted. The cost is the witnessed class repeating: every legacy-worded ask arms a capped carrier, and a fresh window idles whenever the pick runs dry.

## What happened

On 2026-11-29 at 08:05Z the one-shot exec carrier automation-dd10f101 fired with a payload armed the previous evening, after the conservation landing: "execute exactly one plan ... stop when it has landed. Plans only: if no plan is dispatchable, stop with a report." The primary window was fresh (the reset boundary 08:04:31Z had just passed); both open plans were claim-held by live peer sessions; the session read the stated clauses as the hard boundaries the landed doctrine prescribes and stood down 0/1 with the standing-parent exemption. The same shape recurred across the fleet: the 2026-11-24 05:15Z carrier stood down 0/1 on a dry pick, the 2026-11-04 00:00Z carrier stood down 0/1 on an empty candidate set, and the 2026-11-27/28 night fleet converted five armed slots into at most one unit each. The operator re-issued the indefinite direction the same morning, pointing at the idled window.

## Why it matters

The conservation machinery (the continuation duty, the reset-anchored wall successor, the strand detector) landed on 2026-11-28 and engages uncapped sessions, because the operator's answer made stated caps hard boundaries. The asks keep stating caps out of habit, so the doctrine the operator approved never engages for exactly the carriers the operator arms by hand; each legacy-worded ask converts a five-hour window into one unit or zero.

## What I tried

The lean option first: delete the cap wording at its source. The wording lives in the operator's ask messages, re-baked verbatim into each payload by the arming session; no durable repository text carries it, so there is nothing to delete (the 2026-11-27 sibling question for the authoring rows proved the same shape). Restating the ask-side verb contract as documentation-only was checked next: a convention the fired session cannot read from the payload changes nothing at fire time, so the durable fix has to land in the payload itself, which makes the arming-time composition a duty sentence and this question the admission witness.

## Examples

Option 1 after: the same 08:05Z payload arms as "execute plans by urgency until the eligible set is empty or the wall; report each landing and the dry boundary". The session works through the claim-held set with a bounded recheck, converts to the plan-prompt entry or the investigate queue, keeps working until the wall, and arms the reset-anchored successor.
Option 2 after: the next hand-armed ask with legacy wording repeats the 08:05Z stand-down whenever the pick runs dry.

## Words used

- `stated cap`: explicit unit or stop wording in the operator's ask ("at most N", "stop when it has landed", "if no plan is dispatchable, stop").
- `report-only clause`: the same wording landed as a report requirement instead of a work boundary.
- `arming step`: the session or surface that turns a schedule ask into the armed carrier payload.
