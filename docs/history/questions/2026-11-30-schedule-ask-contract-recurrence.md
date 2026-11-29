---
asked: 2026-11-30
for:
  - docs/history/backlog/2026-11-30-schedule-prefix-executes-maintenance-payload.md
  - docs/history/backlog/2026-11-30-schedule-ask-patch-rule-diverges-from-operator-correction.md
  - docs/history/prompts/plan/2026-11-30-schedule-ask-contract-activation-and-consistency.md
answer: ""
---

# Question: Should the scheduling-rules cleanup wait until the in-flight fleet plan lands, should it proceed now, or should it drop?

## Options

1. Wait for the in-flight fleet plan to land, then run the authoring walk again on this entry, because that plan is editing two of the same files right now; cost: the conflicting patch rule stays on the books for a few more days.
2. Proceed now with the smallest wording refactor the entry plans; cost: the landing may need a rebase retry against the fleet plan's landing, but the rules reconcile sooner.
3. Drop the cleanup and keep the current wording; cost: a timed schedule ask can start its payload inline again, and the patch rule keeps contradicting your correction.

## What happened

Two 2026-11-30 backlog rows recorded related failures. A timed schedule ask started executing its payload before the schedule-only rule was applied (`docs/history/backlog/2026-11-30-schedule-prefix-executes-maintenance-payload.md`). The written patch-versus-add rule still says a covering carrier is patched, which contradicts your correction that a re-issued mandate creates a new carrier (`docs/history/backlog/2026-11-30-schedule-ask-patch-rule-diverges-from-operator-correction.md`). The entry (`docs/history/prompts/plan/2026-11-30-schedule-ask-contract-activation-and-consistency.md`) plans one focused cleanup: reconcile that rule with your correction, make the schedule-only reading govern before any payload is parsed, and prefer one canonical wording with pointers. It adds no gate, validator, or state field.

## Why it matters

The same misrun can repeat: a scheduled ask runs work inline at the wrong time, and an agent following the written rule patches a carrier where you asked for a second one.

## What I tried

The entry's cause pass found the cause: the scheduling semantics live in several files, the patch copy drifted from your correction, and the detailed rule text loads late, so the outer schedule intent was not resolved before the payload was read. The planned cleanup is lean: no new machinery, and any added words are paid for with equal deletions. The authoring walk recomputed the recurrence count with the repository tool (`scripts/cause_check.py` with its `seen` command): 42 rows and plans named the instruction files in the last 60 days. Because the surface was touched more than three times in 60 days, the walk's recurrence rule sends this decision to you instead of authoring another fix. The unmerged fleet branch (`exec/dispatch-threshold-work-to-wall-t1`) is editing two of the same files right now, which shapes the wait option above.

## Examples

Option 1: the fleet plan lands, then the walk re-runs this entry on a settled base and authors the cleanup then. Option 2: the cleanup lands first and rebases onto the fleet plan's landing. Option 3: the next timed schedule ask can start its payload inline instead of only scheduling, and a re-issued mandate gets patched instead of added.

## Words used

- schedule-only: the rule that a timed schedule ask only arms a carrier and never runs the payload in the same turn.
- patch-versus-add: the written rule about whether a re-issued mandate patches an existing carrier or creates a new one.
- `docs/history/backlog/2026-11-30-schedule-prefix-executes-maintenance-payload.md`: the backlog row that recorded the inline payload run.
- `docs/history/backlog/2026-11-30-schedule-ask-patch-rule-diverges-from-operator-correction.md`: the backlog row that recorded the rule contradiction.
- `docs/history/prompts/plan/2026-11-30-schedule-ask-contract-activation-and-consistency.md`: the plan-lane entry this question decides.
- `exec/dispatch-threshold-work-to-wall-t1`: the unmerged execution branch of the in-flight fleet plan.
- `scripts/cause_check.py`: the repository's recurrence-counting tool.
- `seen`: the tool command that counts rows and plans naming a path in the last 60 days.
