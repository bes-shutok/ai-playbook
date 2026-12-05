---
asked: 2026-12-05
for: []
answer: "Option 2: add a short Child dispatch section to the Claude overlay. Operator, in chat: 'I don't think skipping the metrics is a good idea'."
---
# Question: Should the Claude overlay list which child duties apply to children started with the agent tool?

## Words used

- Child: a session that does one unit of work (write one plan, or run one plan) for a maintenance run.
- Blueprint: the written instruction block a child follows (`template-authoring.md`, `template-execution.md`).
- Overlay: the file that adapts the maintenance skill to one agent program (`claude.md` for Claude Code).
- Duty: one required step in a blueprint, such as a receipt, a telemetry record, a quota probe or a re-arm.
- Carrier: a scheduled task that wakes a later session.
- Cause pass: the root-cause skill's six-step check of why a problem happens.
- Machinery: a gate, check, receipt or duty sentence the harness adds.
- `/maintenance`: the command that starts a maintenance run.
- `304e592e3` and `254d3ab6a`: the git commits that landed the plan and its execution on the main branch.
- `agents/skills/maintenance/claude.md` and `claude.md`: the Claude overlay file.
- `template-execution.md`: the blueprint file an execution child follows.

## Options

Recommended: Option 1, keep the skips as recorded and add nothing.
Why: one witness shows both units landed with focused tests green, and an added section grows harness text for no witnessed harm.

1. Keep as is. Close the row as an accepted recorded skip once a second witness fails to show harm. Cost: each Claude-run unit keeps a thinner evidence trail.
2. Add a short "Child dispatch" section to the Claude overlay. It names, per duty, whether it applies, is skipped, or has a Claude equivalent. Cost: net new harness lines, so it needs an admission witness.
3. Change nothing in files, but make the interactive run always pass the overlay and the full duty set in the child brief. Cost: the rule lives only in conversation habit, with no text to enforce it.

## What happened

On 2026-12-05 an interactive `/maintenance` run started two children with the agent tool: one authoring (landed `304e592e3`) and one execution (landed `254d3ab6a`). Both reported skipping five things. These were the execute-plan receipts and manifest rows, context telemetry, the quota probe, the closing carrier re-check and the re-arm. The harness detector said none, so the probe was treated as a budget skip. Both units landed with focused tests green and clean teardown.

## Why it matters

Maintenance records for Claude-run units carry less evidence than for ZCode-run units. A later reader cannot tell a sanctioned skip from a forgotten duty.

## What I tried

Cause pass, run once. The computed Seen for the two blueprint files is 45 and 27, because they are busy files. It is 0 for `agents/skills/maintenance/claude.md`. The recurrence trigger fires on the surface, but this symptom has one witness.

Branches:
- The blueprints have no Claude equivalent for the duties. Observed: `claude.md` mentions dispatch only in its line on the carrier arm, and `template-execution.md` marks successor dispatch as ZCode-only. This holds in part.
- The parent's briefs left the duties out. Observed: the two briefs written in that session named the blueprint and one duty paragraph, not the overlay or the full duty set. The `claude.md` overlay says the harness-none budget skip does not apply on Claude, yet the child used it. This holds, and the parent's brief is self-made.
- The receipts are optional. Not established: no hit in the execute-plan skill text for the receipt script, so this stays inferred.

Level: symptom, with the likely cause at the dispatch brief and the overlay's silence on children. No option passes the lean test: options 2 and 3 either grow harness lines or fix nothing at cause level, and option 1 is symptom level. Option 1 is also the delete option.

## Examples

- Option 1 before: children skip duties and say so. After: same, row closed as an accepted skip.
- Option 2 before: the overlay is silent on children. After: a table of duties with apply, skip or equivalent.
- Option 3 before: the brief names a few duties. After: the brief always carries the overlay and the full duty set, by habit.
