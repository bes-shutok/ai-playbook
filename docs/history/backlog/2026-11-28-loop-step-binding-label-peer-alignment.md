---
worth: yes
reason: the plans skill renamed its two mirrored copies of the binding label to Loop-step binding (gate 4 bans duty); the execute-plan mirror keeps the old name
plan: none yet (batch 6 of the plain-English rewrite owns agents/skills/execute-plan/)
where: agents/skills/execute-plan/launch-rules-and-gates.md
added: 2026-11-28
seen: 2
level: mechanism
---
# Backlog: align the Loop-duty binding label with the plans-side Loop-step binding rename

## Problem

The plain-English pilot renamed both plans-side copies of the mirrored binding label to `Loop-step binding` (`agents/skills/plans/handoff-and-done.md` and `agents/skills/plans/integration-points.md`). The execution-side mirror still titles the same binding `**Loop-duty binding (maintenance-lane execution runs):**` at `agents/skills/execute-plan/launch-rules-and-gates.md:22`. The pointer still resolves through the unchanged section headings, so nothing breaks mechanically. The two skills carry different names for one shared binding until batch 6 rewrites the mirror.

## Suggested fix

When the batch 6 plan rewrites `agents/skills/execute-plan/`, rename the label to `Loop-step binding`. Do it beside the plan's re-check of the four frozen plans-side names, and align the prose.
