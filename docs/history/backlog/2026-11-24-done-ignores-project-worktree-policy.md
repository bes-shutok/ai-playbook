---
worth: yes
reason: The closeout skill requires a run worktree even when project facts choose primary placement, overriding the configured project workflow.
where: agents/skills/done/SKILL.md
added: 2026-11-24
seen: 53
level: cause
plan: docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md
---

## Problem

The done skill and shared worktree standard require tracked-file writers to use their own task worktree. The project worktree policy is a persisted choice between `worktrees` and `primary`, and the shared profile contract names `done` as a consumer. The blanket rules can therefore force a worktree when the project has chosen primary placement.

## Evidence

- `agents/skills/done/SKILL.md:48` says every run uses its own branch and worktree.
- `agents/skills/bootstrap-ai-playbook/SKILL.md:245` says `done` and the other named consumers consult the persisted policy through the shared standard. The standard currently has no policy paragraph and instead mandates a worktree for every tracked-file writer (`agents/skills/execute-plan/worktree-first.md:3`).
- `agents/skills/bootstrap-ai-playbook/SKILL.md:128` defines `worktree_policy` as a persisted project choice, with absence using consumer defaults.
- The completed plan `docs/history/plans/completed/2026-10-01-done-run-placement-policy.md` states the primary checkout as the done dispatch default, establishing that dispatch placement and project worktree placement are separate decisions that need reconciliation.

## Suggested direction

Make the shared placement contract resolve the target repository's worktree policy, then align done and the other named consumers with it. Preserve the project's declared `primary` or `worktrees` value and keep landing and commit duties consistent with that placement. Define the missing-key behavior in the shared contract rather than adding a done-specific default.

## Why it keeps happening

The project-profile producer names a shared policy contract and its consumers, but that contract has no policy-resolution paragraph and retains an unconditional worktree rule; consumers therefore have no operative instruction to apply the persisted choice.

## Source

Observed in the interactive closeout on 2026-11-24; the user corrected the forced worktree after the project checkout's instructions required using its main checkout. The project and user identifiers are intentionally omitted.

## Recurrence (2026-11-25)

The same closeout rule stopped at landing again: the target project's facts selected primary placement and its repository instructions prohibited worktrees, but the skill required a task worktree. The operator clarified that `primary` selects the primary checkout, not the base branch: keep the existing task branch checked out and commit there; do not switch to or merge into the base branch as part of closeout. The linked plan's current primary-landing clause needs correction before execution.

capture hygiene: scan not applicable (private owning repository)
