---
worth: yes
reason: three kept-name references in pilot prose name nothing live (rg-verified at the Task 9 census); the words review kept them but no glossary home exists
plan: none yet (a plans-skill maintenance plan or the batch 2 rewrite of the naming file)
where: agents/skills/plans/plan-format.md
added: 2026-11-28
seen: 4
level: cause
---
# Backlog: repair the three homeless kept-name references in pilot prose

## Problem

The Task 9 kept-word census verified each name with rg. Three names have no live home outside `docs/history/`:

1. `park-guard classification`: only `agents/skills/plans/plan-format.md:14` prose; the maintenance hits are historical CHANGELOG rows for the park-guard plan.
2. `park-triage`: only `agents/skills/plans/plan-format.md:29`.
3. `the runtime-neutrality test`: only `agents/skills/plans/validation-authoring-rules.md:385`; the live gate filling that role is `scripts/check_review_agent_portability.py`, which does not carry the name.

The references survive from the old text (byte-carried). A reader who follows them finds nothing.

## Suggested fix

In a plans-skill plan: re-point each reference at its live target (park-triage -> re-triage vocabulary; runtime-neutrality -> the portability gate) or drop the reference. The plain-English batches did not rewrite these sentences away because the names were carried verbatim under the meaning-preservation constraint.
