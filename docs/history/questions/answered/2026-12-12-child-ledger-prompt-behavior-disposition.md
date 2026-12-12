---
asked: 2026-12-12
for: []
answer: "1"
---

# Question: Which evidence path should close the prompt-behavior review blocker?

## Words used

- **Task 1 and Task 4:** the plan's test-definition task and its later policy update.
- **Same-agent dry run:** the current agent applies instructions to a concrete scenario and records the result.
- **Source-contract assertion:** a repository test that checks required instructions in a Markdown skill.
- **Prompt-execution harness:** a test system that sends instructions to an agent runtime and checks its decision.
- **Machinery witness:** an approved incident or answered question that supports a new test gate or harness.
- **Step 1.2b:** the execute-plan skill's intermediate review and its two-round cap.
- **GATE-REFUSAL DEFERRAL:** the current template-unblock section for recording a refused gate.
- **`refused_tip`:** the saved branch-tip value used to detect whether a refused dependency changed.
- **`seen`:** the history count from the root-cause check.
- **`agents/skills/maintenance/template-unblock.md`:** the maintenance instructions for resolving a parked dependency.
- **`agents/skills/maintenance/survey-arms.md`:** the maintenance instructions for finding and routing parked dependencies.
- **`docs/history/plans/2026-12-12-child-ledger-lifecycle-cleanup.md`:** the active plan under review.

## Options

Recommended: 1

Why: the same-agent trace identifies the source failure. The plan already requires realistic checks after its policy update.

1. Accept the same-agent dry run and source-contract tests now. Run realistic scenarios after the policy update. Cost: runtime behavior stays unverified until then.
2. Add a prompt-execution harness now. Cost: new machinery needs a witness and plan review; implementation will take longer.
3. Keep the plan blocked until a harness exists. Cost: no lifecycle work proceeds in this run.

## What happened

On 2026-12-12, the intermediate review of `docs/history/plans/2026-12-12-child-ledger-lifecycle-cleanup.md` reached its two-round cap.

The testing reviewer still blocks the refusal and outage checks because they inspect Markdown instead of running an agent. The correctness reviewer found no blocker. Its section-boundary regex finding is fixed.

The current same-agent dry run found that the maintenance prompt fails the intended contract.

In `agents/skills/maintenance/template-unblock.md`, gate refusal writes an outcome and stands down without self-heal. In `agents/skills/maintenance/survey-arms.md`, `refused_tip` resets the retry count after a branch change, but does not suppress same-tip dispatch. The scheduling source has no refusal-outage retry or resume rule. Task 4 requires checks after these policy changes.

## Why it matters

The review gate cannot pass while a blocker remains. A prompt-execution harness would add machinery and needs an approved witness.

The dry run and later policy checks avoid that machinery. They leave manual evidence until Task 4.

## What I tried

- **Cause check:** `seen` reported 9 for the selected surfaces.
- **Cause:** the behavior lives in Markdown. The repository test runner does not execute agent instructions.
- **Self-made:** the prompt already exists; this change adds no runtime or harness.
- **Option 1 lean check:** it adds no machinery and stays in scope, but it does not satisfy the reviewer's request for runtime execution now.
- **Option 2 lean check:** it adds new machinery without an incident or answered-question witness.
- **Option 3:** removes no mechanism and leaves the reviewed plan's implementation unfinished.

## Examples

- **Option 1 before:** the plan stops at the review cap. **After:** record the choice, continue to the policy update, then run realistic scenarios.
- **Option 2 before:** no runtime harness exists. **After:** build and review it before implementation resumes.
- **Option 3 before:** Task 1 edits remain in the worktree. **After:** preserve them and leave the plan blocked.
