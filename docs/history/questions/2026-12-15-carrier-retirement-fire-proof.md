---
asked: 2026-12-15
for:
  - docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md
  - docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md
answer: "1"
---

# Question: Which proof should the cleanup rule use to know that a carrier has already fired?

## Words used

- **Carrier**: a scheduled task that wakes the maintenance loop again at a set time.
- **Wake**: the moment a carrier starts a maintenance run.
- **Wake time**: the set time on a carrier, when it should wake.
- **Late wake**: a wake that runs after its wake time, for example while the Claude app was closed.
- **Armed carrier**: a carrier set to wake the loop later that has not woken yet.
- **Spent carrier**: a carrier that has already woken and run, so it will not wake again.
- **Retiring run**: a maintenance run that deletes its own carrier.
- **Last-run field**: the connector's record of when a carrier last ran. Its list call returns it. No live check of it has run yet.
- **Leftover folder**: a task folder that stays on disk after its carrier is gone.
- **Sweep**: a check at the start of a later maintenance run. It removes a leftover folder when a complete listing shows no carrier with that id.
- **Fire record**: a note in the scheduler state file that names a carrier as having woken a run.
- **Fire-start record**: a fire record written at the start of the woken run, before that run does any work.
- **Fire-outcome helper**: the code that writes the one-shot-fire-outcome record after a woken run finishes.
- **Cleanup rule**: the six-step rule in the Carrier section of `agents/skills/maintenance/claude.md` that deletes a retired carrier and its folder.
- **Task 4**: the fourth task of the cleanup plan, which requires the fire proof.
- `agents/skills/maintenance/state-file.md`: the module that owns the scheduler state file rules.
- `06e915ad2`: the commit that adds Task 4 to the plan.
- `review-hold/maintenance-carrier-payload-left-on-delete`: the unlanded branch that holds the cleanup rule.

## Options

Recommended: Option 1, retire only spent carriers, and sweep leftover folders on later runs.
Why: It needs no new writer and no operator step. It never deletes a carrier still waiting to wake. Its one unchecked assumption, that the last-run field is reliable, is checked in the live round trip. The rule refuses when the field is missing.

1. **Retire only spent carriers, and sweep leftovers.** The rule deletes a carrier only when its last-run time is at or after its wake time. A later run removes a leftover folder once a complete listing no longer shows its id. Cost: the proof depends on the last-run field. Risk: if that field is wrong, a late carrier could look spent. The live round trip checks it. Operator work: none.
2. **Add a fire-start record.** The woken run writes a marker at its start, and the rule checks for it before any delete. Cost: a new writer in the state file. The plan's simplicity criterion excludes it, so it needs your approval. Risk: a wrong marker could still allow a wrong delete. Operator work: none.
3. **Accept the risk and land the rule.** Land the rule as it stands, and record the late-wake case as a residual. Cost: a manual run during a late wake can delete the only armed carrier. The loop then stops until someone sets it again. Operator work: recovery after each loss.

## What happened

- The branch `review-hold/maintenance-carrier-payload-left-on-delete` holds the cleanup rule at commit `06e915ad2`. The rule is not landed.
- Review round 2 found that a wake time in the past does not prove this run was the woken run. A late wake can pass the check for a carrier this run did not fire from.
- On the Claude side, the only fire record keyed by carrier id is the one-shot-fire-outcome record. The fire-outcome helper writes it after the woken run finishes (`agents/skills/maintenance/state-file.md`, line 112). So no fire-start record exists yet.
- On 2026-12-15 the operator rejected the option that leaves folders for manual removal. The operator asked for an option that needs no operator step.
- The plan's Assumptions list the last-run field as a documented field of the connector's list call. No live check has run.

## Why it matters

The cleanup rule deletes the wake that keeps the maintenance loop running. A wrong delete stops the loop with no warning. A leftover folder that nothing removes blocks a new carrier with the same id.

## What I tried

- Cause pass: I searched the Claude overlay, the state-file module, and the duties module. None writes a record at the start of a woken run.
- New candidate: the connector's list call returns a last-run field. It records the proof on the connector's side, so no new writer is needed. It is unverified live.
- Option 1 keeps folder removal automatic. Its safety depends on the last-run field being correct. If the field is missing, the rule refuses, so the folder waits and nothing is deleted.

## Examples

- **Option 1, before:** a manual run in a late wake sees no run yet. **After:** the rule refuses, and the carrier wakes.
- **Option 1, before:** a woken run retires its spent carrier. **After:** the carrier and its folder are removed.
- **Option 1, before:** a leftover folder remains from an earlier run. **After:** the next run's sweep removes it.
- **Option 2, before:** a manual run during a late wake deletes the armed carrier. **After:** the manual run finds no start marker and refuses.
- **Option 3, before:** a late-wake manual run deletes the armed carrier. **After:** the loop stops until someone sets it again.
