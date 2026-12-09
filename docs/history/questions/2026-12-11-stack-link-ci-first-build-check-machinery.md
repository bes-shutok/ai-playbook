---
asked: 2026-12-11
for:
  - docs/history/backlog/2026-12-11-stack-host-merge-commit-breaks-ci-merge-with-target.md
  - docs/history/plans/2026-12-11-stack-link-ci-first-build-check.md
answer: "1"
---

# Question: May the stacked pull request workflow add a non-blocking first-build step that records repository-specific build guidance?

## Words used

- **Stacked pull request workflow:** a process that creates a series of linked draft pull requests.
- **First build:** the first build triggered for the first draft pull request in a stack.
- **Non-blocking step:** a step that can record information but does not stop the run.
- **Merge-with-target step:** a build step that combines the pull request branch with its target branch before running checks.
- **Host stack link:** the hosting service's link between stacked pull requests. It can change the reference used by a build.
- **Continuous integration:** automated builds and checks that run when a pull request changes.
- **Duty sentence:** a sentence that directs an agent to perform a workflow action.
- `T1`: the root-cause recurrence trigger, which fires when the surface has three or more prior mentions.
- `A1`: the root-cause ask condition for a proposed cause fix that adds machinery or grows the harness.
- `agents/skills/execute-plan-stack/SKILL.md`: the shared skill that owns stack task order, draft pull requests, and stack closeout.
- `github-pr-workflow`: the shared workflow for creating and managing pull requests.
- `docs/history/backlog/2026-12-11-stack-host-merge-commit-breaks-ci-merge-with-target.md`: the incident record for the consumer project's failing builds.
- `scripts/cause_check.py`: the script that counts earlier work on a path and checks root-cause question files.

## Options

Recommended: Option 1, approve the non-blocking step.

Why: the stack workflow owns this diagnosis. A short note can preserve evidence without a new field or gate.

1. **Approve the step.** Update one existing sentence in the stacked workflow. Read the first build result once. If its merge-with-target step fails without a code cause, suspect a host stack link. Unlink the stack or retarget the first pull request to the base branch. Reopen affected pull requests. Record a prose note in the project's facts file. Cost: one extra read. The workflow does not stop on this check.
2. **Decline the step.** Keep the current workflow. Each affected project investigates the first failed build by hand. Cost: teams may repeat the diagnosis and waste review cycles.

## What happened

On 2026-12-11, a consumer project reported red builds for every stacked pull request. The failure occurred at the merge-with-target step. The record says the host stack link changed the ref that continuous integration (CI) received. The failure had no code cause. It appeared after several review and fix cycles. The record is `docs/history/backlog/2026-12-11-stack-host-merge-commit-breaks-ci-merge-with-target.md`.

The current `agents/skills/execute-plan-stack/SKILL.md` ends at a verified draft pull request stack. A search found no build-result check in that skill or in `github-pr-workflow`.

## Why it matters

Without this check and note, a future stack run may spend review cycles on the same host-link behavior. The step records a warning and recovery path. It does not block the stack.

## What I tried

- `T1` fired. `scripts/cause_check.py seen` reported 12 prior mentions of the stack skill, excluding this incident.
- Earlier stack fixes tightened review records and validation evidence. They did not read or record this project's CI result.
- The stack skill is the narrowest owner. This issue concerns linked stack runs. A sentence in both skills would duplicate one stack-only warning.
- The facts-key option adds machinery and makes the operator maintain a setting. A green-build gate adds a blocker for a diagnosis-time problem. A ban on host stack links would reject a feature that works elsewhere.
- The proposed edit is one non-blocking duty sentence. Such a sentence is machinery under the root-cause rules. The lean resolution cannot accept it, even at net zero bytes. This is ask condition `A1`. No plan was written.
- The incident is from a consumer project. It supplies the external witness required by the machinery admission protocol. The prompt prices the catch at each matching stack run. The false-positive cost is one extra first-build read. Review date: 2027-03-11.

## Examples

### Option 1: approve the step

Before: the first draft pull request has a failed merge-with-target build. The stack run has no instruction to record the result or suspect a host link.

After: the run reads the first build. It suspects a host link only when that step fails without a code cause. It follows the recovery path and records the finding for the next run.

### Option 2: decline the step

Before: the first draft pull request has a failed merge-with-target build. The stack run has no instruction to record the result or suspect a host link.

After: the stack skill stays unchanged. Each affected project diagnoses its build failure by hand.
