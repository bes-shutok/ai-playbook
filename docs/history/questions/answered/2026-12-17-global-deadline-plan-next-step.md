---
asked: 2026-12-17
for:
  - docs/history/backlog/2026-12-17-required-suite-collect-snapshot-timeout.md
answer: "Option 2: stop the plan here. Keep the claim branch exec/required-suite-global-deadline-pid-race-t1 as the hold. File a runner-side backlog row for the collect-worker process-tree snapshot timeout."
---

# Question: How should the global-deadline plan proceed?

## Words used

- **Claim:** the branch and worktree that stop other runs from picking the plan.
- **Saturated run:** a test run while host load is above 60.
- **Collect worker:** the runner's child process that gathers the process-tree snapshot before a test starts.

## Options

Recommended: option 2
Why: the snapshot timeout is a different defect from the one this plan targets, so it needs its own backlog row and review.

1. Resume as written: run the five saturated passes, which will likely fail the same way.
2. Stop here and file a runner backlog row. Keep the claim as the hold.
3. Fix the runner now on this branch, then rerun the five passes.

## Operator answer

Option 2.

## What happened

Task 1 of the plan is committed as `b1f913648`. Under saturation the first half fails from the collect worker's process-tree snapshot timeout (0.075 seconds at grace 0.1), before the child test starts. The planned startup window does not change that.

## Why it matters

The five-pass bar cannot be met by the plan as written. A runner-side change needs its own plan.

## What I tried

The witness in `d3c0aff04` records the saturated runs and the instrumented grace 0.1 and grace 2 experiments. No runner change was made.

## Examples

- Before: the plan stays open with the claim, and no runner row exists.
- After: the claim stays as the hold, and a runner backlog row records the snapshot timeout.
