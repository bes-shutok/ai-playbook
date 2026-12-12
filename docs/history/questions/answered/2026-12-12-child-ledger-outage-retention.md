---
asked: 2026-12-12
for: []
answer: "3"
---
# Question: How should cleanup retain terminal child rows during a task-index outage?

## Words used

- **Child ledger:** the scheduler state's `children[]` array, used for active child runs, creation permits, and recent evidence.
- **Terminal row:** a child-ledger row whose outcome is known to have ended.
- **Task index:** the local database that stores automation run records and their timestamps.
- **Automation ID:** the identifier that links a child row to its task-index run.
- **Task-index outage:** a period when cleanup cannot read that database or cannot interpret a matching run timestamp.
- **Retry evidence window:** the 24-hour period after `fire_at` when the retry reader can use the row's schedule evidence.
- **Terminal-event evidence window:** the 24-hour period after a failed task-index run's terminal timestamp. The reader uses `updated_at`, or `created_at` as fallback.
- **Strand-liveness reader:** the maintenance check that joins a child row to a failed task-index run by automation ID and target.
- **`outcome_checked_at`:** an existing child-row timestamp field, currently initialized to null; the current scripts do not write it.
- **`fire_at`:** the scheduled start time recorded for a child automation.
- **`updated_at`:** the task-index timestamp when a run record last changed.
- **`created_at`:** the task-index timestamp when a run record was created.
- **`failure-cap.md`:** the maintenance instructions that own the Step 1 outcome-check writer.
- **`Seen: 69`:** the cause-check count of occurrences in the exact scoped file set.

## Options

Recommended: Option 3.
Why: It preserves evidence through an outage with a timestamp already in the child-row schema. It adds no numeric cap or periodic job.

1. Keep rows when the task index is unreadable. Clean them on a later mutation after recovery. Cost: terminal rows can grow without a bound if creation continues during a long outage.
2. Release rows when the task index is unreadable and the retry window ends. This limits growth. Cost: after recovery, the reader may miss a failed run still inside its 24-hour window during the outage.
3. Stamp each terminal observation in `outcome_checked_at`. Retain that row for 24 hours from the stamp, including during an outage. Cost: every terminal writer must stamp it, and tests must prove the stamp follows the terminal event.

## What happened

On 2026-12-12, plan review round 3 found that cleanup retains terminal rows when the task index cannot be read.
The plan removes the old row-count cap. Appends and permits can continue without reading the task index.
The reviewer found that continued creation during a persistent outage can leave every terminal row in the ledger.

The current plan requires retention when task-index evidence cannot be read or interpreted. `outcome_checked_at` already exists in the child-row schema. Creation initializes it to null; the `failure-cap.md` outcome-check instruction writes it when recording outcomes, including progress.

## Why it matters

Cleanup needs a safe release time for each terminal row. Early deletion can remove evidence a reader still needs.
Keeping every row during an outage can make the ledger grow without limit if child creation continues.

## What I tried

- The cause pass found no support for the original 20-row cap. It also found that appenders could leave 21 rows.
  The cause check counted `Seen: 69` across the exact scoped files. The chosen lifecycle option removes the cap.
- Source inspection confirmed a 24-hour task-index window. The reader uses `updated_at`, or `created_at` as fallback.
  Cleanup cannot read either timestamp while the task index is unavailable.
- Releasing rows during an outage can lose evidence after recovery. Keeping them can cause unbounded growth during a persistent outage.
  Neither option is a safe default without an operator decision.
- The existing `outcome_checked_at` field already records outcome checks, including progress observations.
  The plan must make terminal rows use that check time as a local window, at or after the terminal event.

## Examples

1. **Keep rows during the outage.** Before: the task index is unreadable and ten terminal rows remain. New children continue to be created.
   After: all ten rows remain. A later mutation removes released rows after the index recovers.
   If the outage continues, the row count can keep growing.
2. **Release rows during the outage.** Before: a failed run is inside its 24-hour task-index window, but the database cannot be read.
   After: cleanup deletes the row when its retry window ends. Once the database recovers, strand-liveness may miss the failed run.
3. **Stamp terminal observation locally.** Before: the task index becomes unreadable after a failed run is observed.
   After: the terminal writer stamps `outcome_checked_at`. Cleanup keeps the row for 24 hours from that time.
   A later mutation releases it even if the task index remains unavailable.
