---
worth: yes
reason: the plans format module renamed the Executed-flip annotation prose (gate 4 bans closeout); the execute-plan peer prose keeps the old noun
plan: none yet (batch 6 of the plain-English rewrite owns agents/skills/execute-plan/)
where: agents/skills/execute-plan/run-setup.md
added: 2026-11-28
seen: 7
level: cause
---
# Backlog: align the Executed-flip prose with the plans-side last-steps rename

## Problem

The rewritten `agents/skills/plans/plan-format.md` template annotation now says "the execution's last steps flip it to `yes (<recorded tip>)`". The peer prose at `agents/skills/execute-plan/run-setup.md:73` still says "the execution closeout's landing flips the executed plan's plan-header `Executed:` field". Both describe the same flip mechanism; no test pins either phrase. The noun for the mechanism drifts between the two skills until batch 6.

## Suggested fix

When the batch 6 plan rewrites `agents/skills/execute-plan/`, rename the flip prose to the last-steps form. Do it beside the plan's re-check of the frozen plans-side names, or record the shared mechanism name there.
