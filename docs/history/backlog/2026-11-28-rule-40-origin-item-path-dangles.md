---
worth: yes
reason: the origin-item example path cited by validation-authoring-rules rule 40 exists nowhere in the live tree; the defect predates the rewrite
plan: none yet (a plans-skill maintenance plan)
where: agents/skills/plans/validation-authoring-rules.md
added: 2026-11-28
seen: 5
level: cause
---
# Backlog: repair the dangling origin-item path in validation-authoring-rules rule 40

## Problem

Rule 40 cites `docs/history/backlog/2026-09-18-plans-replacement-span-boundary-must-name-its-tail.md` as its origin-item example. That file exists in neither `docs/history/backlog/` nor its `completed/` subtree. The only trace is `docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md`, which likely absorbed the item. The rule's operative content stands on its own; the example citation dangles. The defect predates this rewrite (byte-carried).

## Suggested fix

Re-point rule 40's example at the absorbing completed plan (or a live example item), or drop the example sentence. Do this in a plans-skill plan. Verify the absorbing plan's record first so the citation names a real home.
