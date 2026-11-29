---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-24-pending-dispatch-single-value-collision.md
answer: "Q4 ok"
---

# Question: May a demoted park intent gain a scheduler-state record so the second park is never silently dropped?

## Options

1. (Recommended) Approve the notes[] demotion arm: when a park writer (the successor chain's both-legs-fail rung, or any later discharging actor) finds the single `pending_dispatch` slot occupied by a foreign owner's live park, the demoted intent becomes a structured scheduler-state `notes[]` record (a `park-demoted|` prefix beside the existing record-class pattern), and a bounded Step 1 reader duty surfaces it, re-parking or dispatching it once the slot clears; the cost is one structured record class plus its read-back sentences on the survey module, no new state field, no queue, no schema change.
2. Approve the bounded queue arm: `pending_dispatch` becomes a small ordered array, each entry carrying its paired payload copy; the cost is a state-schema change plus an update to every reader and writer of the field across the maintenance modules and the loop's dispatch paths.
3. Decline: keep the single-value field; the cost is that a demoted target's dispatchability rests on the selection duty's re-derivation and a memory note alone, the exact shape the loop's own records describe as insufficient.

## What happened

Backlog row docs/history/backlog/2026-11-24-pending-dispatch-single-value-collision.md (filed 2026-11-24, `seen: 1`): witnessed 2026-11-24 in this repository. Two parks stood when an execution run ended (a `pending_rearm` park and an audit-kind `pending_dispatch` park decided by the 15:26Z scheduler turn). The run's closing duties then needed the same field twice more, and the successor target (a plan selected by D1 over three oracle-passing candidates) could not be parked without overwriting the scheduler turn's audit park, a foreign owner record on a single-valued field. The session kept the foreign park and demoted its own intent to a memory note only, the shape the loop's records call insufficient for dispatchability. The trigger census prints `seen: 1` for the surface, below the recurrence trigger; the ask stands on its own growth condition.

## Why it matters

The successor chain's both-legs-fail rung still writes `pending_dispatch` (the state-file module's writer enumeration names it with its payload-copy duty), and any future discharging actor hits the same choice: discard a foreign owner's live park, or leave the new target without any mechanically dispatchable record. When the second choice wins, the loop loses a decided dispatch and can idle past its own target until a human re-derives it.

## What I tried

The only landed mitigation is the stop-threshold park's supersession arm (2026-10-29): the emergency brake displaces an occupied slot and the displaced park's consult re-parks once the slot clears. It covers the stop park only; the successor rung and every other park writer have no occupied-slot protocol. The smallest repair that removes the witnessed cost (the notes[] demotion) still adds a structured record class and reader sentences on harness surfaces, so the lean rule's zero-growth condition cannot be met, and no deleting option exists because the single-value field itself must stay for every existing reader. No arm is chosen in the row: it is capture, and the choice between the arms is the operator's.

## Examples

Option 1 before: the successor rung meets an occupied slot and the target survives only as a memory note. After: the same moment writes a `park-demoted|` record the next survey read-back re-parks when the slot clears. Option 2: the same moment appends to the array, no demotion at all, at the price of a schema migration. Option 3: today's behavior, unchanged.

## Words used

- park writer: any sanctioned surface that writes `pending_dispatch` (the successor both-legs-fail rung, the quota-pause resume arm, the audit-lane park, the stop-threshold park).
- foreign owner record: a park written by a different session that is still live when the second writer needs the slot.
- demoted intent: the decided dispatch that cannot take the slot and would otherwise survive only as a memory note.
- notes[] record class: the structured-prefix pattern the state file already carries (`one-shot-fire-outcome|`, `carrier-liveness|`), not a new field.
- both-legs-fail rung: the successor duty's branch that parks a target when neither the parent re-create nor the child dispatch leg could run.
- D1: the loop's dispatch-selection rule; it re-derives the next dispatch target from the open plans when no record names one.
- pending_dispatch: the single-valued scheduler-state field that holds the next decided dispatch target and its payload copy.
- pending_rearm: the sibling scheduler-state field that holds a carrier-restoration intent.
- park-demoted|: the structured notes[] record prefix a demoted park intent writes beside the existing record-class pattern.
- seen: N: the trigger census count for the pending_dispatch surface; it printed 1 at this question's filing.
