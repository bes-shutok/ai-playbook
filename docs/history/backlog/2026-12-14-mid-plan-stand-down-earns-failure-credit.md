---
worth: later
reason: one witnessed case, caught by plan review before execution
where: agents/skills/plans/task-design.md (task shape for stop conditions)
added: 2026-12-14
seen: 1
level: symptom
---
# A plan writes a stand-down that the failure-cap carve-out does not cover

## Observed versus expected

**Observed:** a plan draft (`docs/history/plans/2026-12-14-retire-boundary-learn.md`, round 1 fold) told Tasks 2 to 4 to stand down with `.ai-playbook/last-stand-down.json` when a shadow report was not clear. Plan review round 2 (F11) found that the stand-down carve-out in `agents/skills/maintenance/failure-cap.md` qualifies only when the plan's first task stands down and the plan's External gate reads unsatisfied. Those stops came after the gate date, in later tasks, so each one would count as a maintenance failure, and three in a row raise the loop-wide alert.

**Expected:** a plan that needs a stop on an operator decision after its gate is satisfied ends that stop with a new, open question file that names the plan (the needs-operator carve-out, question-file arm). The stand-down shape is kept for a first-task stop on an unsatisfied gate.

## Why it happens (not yet analysed)

The plans skill names no rule for choosing between the two carve-outs, and "stand down" reads like the general word for any safe stop.

## Context

Claude Code desktop app, plan authoring session, 2026-12-14. The plan was fixed before landing.
