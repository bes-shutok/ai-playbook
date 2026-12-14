---
asked: 2026-12-15
for:
  - docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md
answer: "1"
---

# Question: Should the cleanup rule get one more fix pass, be dropped, or land with three known risks?

## Words used

- **Carrier**: a scheduled task that wakes the maintenance loop again at a set time.
- **Sweep**: a check at the start of a maintenance turn that deletes spent carriers and their leftover folders.
- **Spent carrier**: a carrier that has already run, so it will not wake again.
- **Leftover folder**: a task folder on disk that stays after its carrier is gone.
- **Task id**: the name a carrier is created under. The name blocks reuse until its folder is removed.
- **Scheduler state file**: the file that names the current parent carrier and the kept successor.
- **Parent carrier**: the carrier the state file names as the live wake.
- **Kept successor**: the new carrier a run arms in place of the one it retires.
- **Clone**: a separate copy of this repository on the same machine.
- **Title**: the name shown for a carrier in the connector's listing.
- **Final pass**: the last review round the cap allows. No round can follow it.
- **Cleanup rule**: the rule in the Carrier section of `agents/skills/maintenance/claude.md` that retires a carrier and sweeps leftovers.
- `review-hold/maintenance-carrier-payload-left-on-delete`: the unlanded branch that holds the cleanup rule.
- `b507dd002`: the head commit the final pass reviewed.

## Options

Recommended: Option A, allow one more fix pass for the three findings, then a fresh review.
Why: The three findings are real defects that can delete the wrong carrier or leave an id blocked. A fix pass closes them. It costs one more review round, and the sweep's safety would then be checked by fresh reviewers.

1. **Allow one more fix pass.** Fix the three findings. Then run a fresh review. Cost: one more review round beyond the cap. Risk: a fix may still miss a case, because the run's own spent carrier is hard to tell apart from a carrier it must keep.
2. **Drop the cleanup rule.** Remove the rule. Payload folders stay on disk. Cost: each retired carrier leaves a folder that blocks reuse of its task id. No operator step clears it, so the id stays blocked. Risk: none to the loop.
3. **Land the rule as it is.** Land with the three findings recorded as known risks. Cost: a sweep can delete the wrong carrier. The state-file case can delete the carrier of the run doing the sweep. A clone can delete another clone's carrier. Risk: each can stop a loop with no warning.

## What happened

- The rule is on branch `review-hold/maintenance-carrier-payload-left-on-delete`, head `b507dd002`. It is not landed.
- The operator chose option 1 for the earlier question about proving a carrier has run. The rule was reworked to match. That rework is `b507dd002`.
- Round 3, the final pass, left three blocking findings. The cap allows no later round.
- Finding 1: the sweep removes folders only for carriers that the connector still lists. A leftover folder whose carrier is gone is never removed, and its task id stays blocked.
- Finding 2: the sweep excludes the parent carrier and the kept successor from deletion. If the state file is stale or unreadable, the exclusion set is empty. The run doing the sweep can then delete its own spent carrier.
- Finding 3: the sweep matches on title only. When a folder is missing, the root check is skipped. A clone with the same directory name can then lose its carrier.

## Why it matters

The sweep deletes the wakes that keep the maintenance loop running. A wrong delete stops the loop with no warning. Dropping the rule keeps the loop safe, but every retired carrier then blocks its task id for good.

## What I tried

- Cause pass: each finding traces to the sweep's listing gate and its exclusion set. Those are the two places where the rule decides what to delete.
- Option 2 removes the risk and keeps the blocked ids. Option 1 fixes the sweep, but the same gate decides deletes, so the fix must be checked again.
- The cap rule says a blocking finding after the final pass goes to the operator. It does not say the fix pass is forbidden. The operator decides whether to extend the cap.

## Examples

- **Option 1, before:** a retired carrier's folder stays, and its task id stays blocked. **After:** a later sweep removes the folder.
- **Option 2, before:** a retired carrier leaves a folder, and its task id is blocked. **After:** the id stays blocked, and nothing clears it.
- **Option 3, before:** the state file is stale, and the sweep deletes the running carrier. **After:** the loop stops with no warning.
