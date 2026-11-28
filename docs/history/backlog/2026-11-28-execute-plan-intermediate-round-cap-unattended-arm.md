---
worth: yes
reason: the Step 1.2b round cap has no arm for automation-born sessions holding standing decide-and-proceed authorization; an unattended run at the cap either strands mid-task or improvises an override
where: agents/skills/execute-plan/implementation-loop.md
seen: 1
level: Low
added: 2026-11-28
---
# Backlog: execute-plan Step 1.2b round cap lacks an unattended-run arm

## Problem

Step 1.2b's round rule ends with "cap 2 rounds then stop for user direction". An automation-born execution session (dispatched by the maintenance loop or a one-shot exec carrier) carries the payload's standing pre-authorization ("never block on questions, decide and proceed"), so at the cap the two texts conflict: the skill says stop for a user who cannot answer, and the run either strands a mid-task boundary or improvises an override outside any recorded rule.

Witnessed 2026-11-28 (playbook repo, one-shot exec carrier session): round 2 of the Task 2 intermediate review returned blocking on a fix-delta bug; the run resolved it by fixing the mechanical defect, verifying parent-side with a scratch probe over the named live shapes plus fresh validation, and recording the override disposition in the pass record and manifest, instead of stopping or launching a third worker round. The disposition worked but rests on the run's own improvisation, not on a landed rule; the next unattended run re-decides blind. Lessons #558 and #559 carry the verification and disposition discipline corpus-side; the skill-text arm itself is unowned.

## Suggested fix

Add one sentence to the Step 1.2b round rule (implementation-loop.md): when the session's dispatch payload or standing directive carries decide-and-proceed pre-authorization, the cap's stop resolves to a recorded mechanical-fix-and-parent-side-verification disposition (fix applied, scratch-verified over the named shapes, validation re-run, disposition recorded in the pass record and manifest), never a bare continuation; non-mechanical residue stays recorded for the next review surface. Interactive runs without the authorization keep the stop unchanged.

## Why not fixed now

Out of the current plan's scope (the plan's out-of-scope list excludes execute-plan consumer files); the change is skill-text machinery that needs its own admission witness and pricing.
