---
worth: yes
reason: four numbered-rule referents exist in no live file; the numbered-rule cluster has no owning row
plan: none yet (a plans-skill maintenance plan)
where: agents/skills/plans/integration-points.md
added: 2026-11-28
seen: 5
level: cause
---
# Backlog: repair the four dangling numbered-rule referents in integration-points.md

## Problem

The With-review-plan section of `agents/skills/plans/integration-points.md` cites numbered rules that exist in no live file. The cited referents: review-plan Step 5 rule 12; plans Plan Quality Gate rules 12 and 14 (fold-receipts audit); and the Pre-review text-policy sweep's pins member. `agents/skills/review-plan/SKILL.md` has no numbered rule 12 or 14. `agents/skills/plans/plan-quality-gate.md` holds a 9-rule list and 5 self-checks, with no rules 12 or 14 and no fold-receipts audit. The sweep's commands are the no-em-dash check and the hygiene scan; neither names a pins member. Only "Validation rules 22 and 29" resolves. A reader who follows the four referents finds nothing.

## Why it keeps happening

Byte-carried pre-split numbering: the With-review-plan prose predates the module split, and the target modules renumbered while no row owned the cluster.

## Suggested fix

In a plans-skill maintenance plan: re-point the four referents at their live homes or drop the numbering. The fold-receipts audit and the pins member need live text or a removed claim.

Source: review record `.ai-playbook/reviews/2026-11-28-clear-technical-english-reach-code-review-r1.md`, finding F-11 (2026-11-28).
