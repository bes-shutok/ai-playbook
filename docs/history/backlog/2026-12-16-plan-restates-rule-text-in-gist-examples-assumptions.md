---
worth: yes
reason: one rule change to the carrier retirement plan needed edits in Terms, Gist, Examples, two Assumptions, Ship when, and a new task, because the rule text was restated rather than referenced
where: agents/skills/plans/plan-format.md (Gist & Examples; the Context surface rule for tasks)
added: 2026-12-16
seen: 1
level: symptom
---
# A plan restates its rule text in several sections

## Observed versus expected

Observed: the carrier-payload plan repeated the retirement rule's wording in its Terms, Gist & Examples, Examples, Assumptions, and Ship when. A later change to one step had to be applied in each place by hand. The plan's tasks already said "Context surface: referenced, never restated", but that rule covers task headers only.

Expected: the rule text appears once, in Gist & Examples. Other sections name the step number and point there.

## Why it keeps happening

The plan format does not forbid restating rule text in Examples, Assumptions, or Ship when, so a careful author repeats the text to make each section self-contained.

## Scope and related rows

Related: `2026-12-16-plan-probes-tool-behavior-only-at-ship-when` (same plan).
