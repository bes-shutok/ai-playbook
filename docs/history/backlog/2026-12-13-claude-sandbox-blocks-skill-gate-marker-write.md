---
worth: yes
reason: in a sandboxed Claude Code session the skill-gate marker write is refused, and the recipe forbids widening the sandbox, so every plan authoring run stops to ask the operator
where: agents/hooks/skill-gate/README.md (Marker WRITE RECIPE), agents/skills/maintenance/claude.md (Worktree notes)
added: 2026-12-13
seen: 1
level: mechanism
---
# Claude sandbox refuses the skill-gate marker write

## Observed versus expected

**Observed:** on 2026-12-13 a maintenance authoring run ran `skill_gate.py --write-marker` in the sandbox and got `PermissionError` on the marker file under `~/.ai-playbook/runtime/skill-invoked/`. The run asked the operator, who approved running that command outside the sandbox.

**Expected:** an authoring run writes its marker without an operator question.

## Why it keeps happening

The marker store is outside the default sandbox write list. The recipe says only the operator can change sandbox access. The Claude runtime notes cover the worktrees root but not the marker store.
