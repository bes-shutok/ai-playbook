---
seen: 2026-11-27
level: low
worth: yes
reason: execute-plan Step 1.2b contract-docs capture; residual labels lost scope wording after the dangling-pointer removal
where: agents/skills/systematic-debugging/SKILL.md
added: 2026-11-27
---
# Backlog: systematic-debugging residual section labels lost their scope wording

## Problem

After the dangling-pointer fixes (plan 2026-11-27-skill-review-systematic-debugging-broken-references, Task 1), two unchanged section labels retain pre-removal scope wording: the `**Quick version:**` label (~line 118) implied a contrasted complete version that no longer exists anywhere in the skill; the `## Supporting Techniques` heading (~line 281) now covers only the "Related skills" cross-reference list and no longer names any technique. Consequence: mild reader hesitation only; no misrouting and no behavior impact.

## Exact location

agents/skills/systematic-debugging/SKILL.md:118 and :281

## Suggested fix

Reword or rename the two labels to match their surviving content (fold the quick-version checklist wording into its phase step; rename "Supporting Techniques" toward what the section now holds, e.g. "Related skills"). Text-only edit inside this one file.

## Why not fixed now

Off-plan finding: both labels sit on unchanged context lines outside the task's diff, so the in-diff carve-out does not apply and fixing them in-task would widen the boundary commit (execute-plan Step 1.2b routing). Low severity, non-blocking.

## Origins

- execute-plan Step 1.2b intermediate review (contract-docs lens), run sess_137af891-10b0-4435-b0c4-7c94b8460e0f, worktree exec/skill-review-systematic-debugging-broken-references-t1; per-worker log task-1-inter-review-contract-docs.log.md (gitignored run tmp; witness in the run manifest)
