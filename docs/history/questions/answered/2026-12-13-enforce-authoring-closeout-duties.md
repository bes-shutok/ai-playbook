---
asked: 2026-12-13
for: []
answer: "Option 1, wait"
---
# Question: Should a script check the closeout duties of a maintenance authoring turn?

## Words used

- Authoring turn: a maintenance run that writes and lands a plan.
- Closeout duties: the done skill, the learn step, the gist report and the closing report lines.
- Gist report: a short summary of the plan given before its first review.
- `agents/skills/maintenance/claude.md`: the Claude Code notes of the maintenance skill.
- `mode:`: the closing report line that names the run's mode.
- `loop-liveness:`: the closing report line that says what will run the loop next.
- Landing helper: `scripts/land_squash.sh`, which puts a branch on the main branch.

## Options

Recommended: 1.
Why: one witnessed case does not yet justify a new check.

1. Wait for a second case and record it on the backlog row. Risk: a later turn can skip the same duties.
2. Add a check that the landing helper runs for plan branches. Cost: new machinery that must detect a learn run, and it can block good landings.
3. Remove some duties, such as the gist report. Cost: you get less information from each run.

## What happened

On 2026-12-13 an authoring turn landed a plan. It skipped the done skill, the gist report and the `mode:` and `loop-liveness:` lines. Nothing reported the gap.

## Why it matters

Lessons are lost and you cannot tell that a duty was skipped.

## What I tried

The duty already exists in prose: `agents/skills/maintenance/claude.md`, section Exit and residuals. More prose would repeat it. No lean option fixes the cause, so this is your decision.

## Examples

1. A second skip adds a dated note to the row.
2. Landing a plan branch with no learn run prints a refusal.
3. The turn lands with no gist report, and that is allowed.
