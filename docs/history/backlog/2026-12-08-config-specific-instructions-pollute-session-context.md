---
worth: yes
reason: The operator asked to separate instructions for unselected configuration choices from generic session context, using worktree policy as the example and extending the audit to all configuration choices.
where: agents/skills/execute-plan/worktree-first.md
added: 2026-12-08
seen: 28
level: cause
---
# Configuration-specific instructions pollute generic session context

## Observed versus expected

The operator saw worktree instructions for `worktree_policy = "worktrees"` loaded beside instructions for `worktree_policy = "primary"`.
The request extends this concern to instructions for every configuration choice.
Expected: generic guidance contains shared rules and a small resolver.
Sessions load only details for the selected choice.
The choice follows project facts and consumer defaults.

The shared policy is in `agents/skills/execute-plan/worktree-first.md`. Its policy paragraph describes both worktrees and primary resolution. The `execute-plan` router loads run setup at session start, and that setup points to the shared policy. The plans authoring module also loads the same policy for either value. The generic `AGENTS.md` placement instruction is loaded in every session and names both outcomes. The repository already uses load-on-dispatch modules in `agents/skills/execute-plan/SKILL.md` and `agents/skills/plans/SKILL.md`, but the module boundary follows workflow phases, not configuration values.

The operator asked for a broader audit and extraction, not implementation. The policy-specific text should be split so generic instructions do not carry details for an unselected option. Keep shared safety rules and placement resolution common. Preserve the current behavior for projects whose facts or directory structure differ from this repository.

## Why it keeps happening

Symptom: a session reads instructions for configuration choices that do not apply. Mechanism: shared modules combine the choice branches, and workflow routers load those modules without selecting a configuration branch. Cause: the instruction layout has no general disclosure boundary keyed to the resolved project configuration.

## Cause check

Seen is 28 for `agents/skills/execute-plan/worktree-first.md` in the previous 60 days.
Level is cause because instruction placement controls the repeated context cost.
Self-made: yes; this shared system defines its modules and loading rules.
A remedy may extend conditional loading guidance.
Delete option: removing the project-policy resolver leaves placement ambiguous.
It also weakens current worktree protections.
Preserve the resolver while splitting choice-specific details.

Source: operator request in this session; scope approval: `docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md`. Capture hygiene: scan not applicable (private owning repository). Not fixed now: the operator requested backlog capture and investigation; implementation needs a plan.
