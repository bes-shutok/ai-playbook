---
worth: yes
reason: Learn Step 6.6's copyable Python command bypasses the repository's required memory guard, as the current Codex session reproduced
where: agents/skills/learn/step-6-instruction-updates.md
added: 2026-12-07
seen: 4
level: cause
plan: docs/history/plans/2026-12-07-lessons-index-memory-guard.md
---
# Learn's corpus index gate bypasses the memory guard

**Skill and step:** `agents/skills/learn/step-6-instruction-updates.md`, Step 6.6.

## Observed versus expected

Step 6.6 directs the adopted user-corpus gate to run `"$script" index "$user_corpus"` directly. The repository instructions require every agent-run Python process to use `scripts/py_guard.sh`. In Codex session `01a2335a-16d3-7eb1-b07f-241642b999b7`, the gate followed the skill command and ran without the guard. Re-running it through the wrapper passed. The wrapper exists and was usable.

Expected: the Step 6.6 invocation runs the lessons hub through `scripts/py_guard.sh` while preserving `lessons.py index` as the hub entry point.

## Why it keeps happening

The direct command predates the repository's memory-guard instruction and remains the copyable invocation in the skill. The global rule does not repair that stale recipe at its source.

Cause check: Seen 4; why chain: Step 6.6 prescribes a bare Python invocation, so following the skill bypasses the required process guard; level cause. The other four recent references to this skill file concern different defects and do not witness this invocation failure. Self-made check: the skill owns the unguarded command shape. Removing the gate would avoid the invocation but also remove adopted-corpus validation.

## Suggested resolution

Update the Step 6.6 command to invoke `scripts/py_guard.sh python3 "$script" index "$user_corpus"`. This changes the existing command line, adds no machinery, and keeps the lessons hub as the only CLI entry point.

Source: this Codex session, `01a2335a-16d3-7eb1-b07f-241642b999b7`. The issue is recorded for investigation and a reviewed skill change.
