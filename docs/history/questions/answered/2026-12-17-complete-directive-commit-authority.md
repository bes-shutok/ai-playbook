---
asked: 2026-12-17
for:
  - docs/history/backlog/2026-12-17-self-heal-closeout-stops-on-operator-owned-gate.md
answer: "1"
---

# Question: Does a "complete the plan" instruction also authorize the local closeout commit?

## Words used

- **Closeout commit:** the local commit that saves a finished plan and archives it. It stays on this machine and is never pushed.
- **Standing rule:** the global instruction in the user's instruction file: commit or push only when the user asks.
- **Self-heal:** the skill that recovers a blocked workflow. Its Recovery steps are numbered 1 to 5.
- **Seen:** the number of earlier backlog rows and plans that name the same surface.
- **T1:** the recurrence trigger. It fires when Seen is 3 or more.
- **Recovery step 4:** the self-heal step that forbids editing or bypassing a gate.

## Options

Recommended: Option 1, a "complete" instruction authorizes the local closeout commit on the run's own branch, with no push.

Why: the run stopped three times on 2026-12-17 to ask for a commit the user had already requested.

1. **Yes: a "complete the plan" instruction authorizes the local closeout commit, with no push.** Cost: a run may commit when you wanted only to review the work first. The commit stays local, so a reset before landing undoes it.
2. **No: the closeout commit needs the word "commit" in the instruction.** Cost: every completion asks again, as on 2026-12-17.

## What happened

On 2026-12-17 a self-heal run on the plan docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md asked three times for the closeout commit. You had said "complete the plan", and later "just follow the skill, stop asking". The commit then landed as 9f87b133c on main. Nothing was pushed. The backlog row is docs/history/backlog/2026-12-17-self-heal-closeout-stops-on-operator-owned-gate.md.

The standing rule says to commit only when asked. The self-heal skill's Recovery steps do not say whether a completion instruction counts as that ask.

## Why it matters

If the run cannot tell whether "complete" covers the commit, it stops at a step you thought was settled. That delays every plan closeout. If the run commits without a clear ask, a commit lands on main that you did not expect.

## What I tried

Cause pass (root-cause skill):
- Seen is 13 for the self-heal skill file (cause_check seen, with the backlog row excluded). T1 fires.
- The cause is not a missing duty. Recovery step 4 already forbids bypassing a gate, and step 5 already covers stops that need the operator.
- The backlog row proposed three text rules for steps 1, 2 and 4. Each would repeat a duty the skill already has, so each was rejected.
- One gap remains: whether a completion instruction also authorizes the commit. That turns on what you meant, so only you can settle it. No lean text can decide it.

## Examples

Option 1, before: the run stops and asks "commit now?" after the plan is complete.
Option 1, after: the run commits locally on its own branch, reports the commit id, and does not push.

Option 2, before: the run stops and asks "commit now?" after the plan is complete.
Option 2, after: the run asks once for the word "commit", then commits locally and does not push.
