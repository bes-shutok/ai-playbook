---
asked: 2026-12-13
for: []
answer: "Option 1, reword"
---
# Question: What should the compaction rule require when a runtime compacts on its own?

## Words used

- Compaction: the runtime replaces earlier conversation with a summary.
- learn: the skill that saves lessons from a session.
- Compaction rule: the line in `docs/AGENTS.md` that says to run learn before compaction.
- Hook: a script the runtime runs at a fixed event.

## Options

Recommended: 1.
Why: it fixes the rule with no new script.

1. Reword the rule: run learn after each finished unit, and before a compaction you start. Cost: lessons from an unfinished unit can be lost. All projects that load this file see the change.
2. Add a hook before compaction that reminds the agent. Cost: new machinery, and it works only where the runtime has that hook.
3. Keep the rule and do nothing. Risk: it stays impossible to follow on automatic compaction.

## What happened

On 2026-12-13 a Claude Code session was compacted with no learn run first. The plan `docs/history/plans/2026-12-13-context-wall-ignores-runtime-compaction.md` tells runs to continue through automatic compaction and does not mention learn.

## Why it matters

Lessons can be lost, and an always-on rule is broken in normal use.

## What I tried

The rule dates from the first commit of this repository (6f228dec0). The script `~/.agents/scripts/learn-counter.sh` already suggests learn after 45 tool calls, but a suggestion does not stop compaction. Option 1 is lean and at cause level. It needs your answer because it changes behavior in other projects.

## Examples

1. Before: "run learn before allowing compaction". After: "run learn at each finished unit".
2. Before: compaction is silent. After: a reminder appears first.
3. No change.
