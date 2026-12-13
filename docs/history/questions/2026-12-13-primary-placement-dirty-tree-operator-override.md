---
asked: 2026-12-13
for:
  - docs/history/plans/2026-12-13-primary-placement-dirty-tree-operator-override.md
  - docs/history/backlog/2026-12-11-execute-plan-primary-placement-operator-override.md
answer: "I think instead the task shall be kept by default, instead the user should be asked whether he wants the files to be included in the new commit or squash merge back to main\n\nno"
---

# Question: Should a run be allowed to keep the current task branch when unrelated files have uncommitted changes?

## Words used

- Branch: a separate line of work.
- Task branch: a branch for one change.
- Base branch: the branch that receives finished work.
- Claim: creating a new task branch to reserve the work.
- Commit: a saved set of changes.
- Primary placement: work in the main project folder on a task branch.
- Squash merge: combine the work into one commit on the base branch.
- `main`: the base branch in this example.

## Options

Recommended: Option 1.
Why: It protects the base branch and lets you keep unrelated changes in place.

1. Allow an exception only on a task branch after you see the affected files and approve in chat. You must check who owns the branch.
2. Keep the claim mandatory. You must put unrelated changes aside before starting.

## What happened

On 2026-12-11, a run stopped because two unrelated files had changes. You approved keeping the current branch and excluding both files from commits. The run recorded that choice by hand.

See docs/history/backlog/2026-12-11-execute-plan-primary-placement-operator-override.md

## Why it matters

The shared rule affects other projects. Neither option allows an unattended exception or taking over another active run.

## What I tried

I checked agents/skills/execute-plan/placement-primary.md. Changing only the first stop would still fail the later check for the "claimed task branch". The first option must also cover that check and closeout. The second leaves the original stop in place.

## Examples

1. Before, two unrelated edits stop the run. After approval, the run keeps the task branch and commits only named task files.
2. Before and after, the run waits until the unrelated edits are out of the way.

## Clarification

The second reply answers this question.

> Should squash-merging back to `main` also become an available option under primary placement?

Keep the current task branch by default. Show the user the pre-existing changes and ask which to include in the new commit. Preserve all excluded changes. Leave the task branch checked out. Do not combine its changes into the base branch. The protection for another active run still applies.
