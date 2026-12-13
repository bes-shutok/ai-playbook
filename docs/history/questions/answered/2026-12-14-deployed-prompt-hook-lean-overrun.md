---
asked: 2026-12-14
for:
answer: "Accept as operator resolution (Recommended)"
---
# Question: Accept a 45-line lean overrun for the deployed prompt hook probe?

## Words used

- Lean claim: the plan line that says the change adds no machinery and at most zero non-test harness lines.
- Lean check: the landing gate that measures the net non-test harness lines of a lean plan.
- Ack: an operator-owned entry that lets the lean check pass a small net growth. It is capped at 10 lines.
- Net non-test harness lines: lines added minus lines removed in the probe script, not counting tests.
- Reminder link: the symbolic link from the installed Claude prompt hook to the repository script.

## Options

Recommended: 1
Why: the check is the only way to make the probe compare the reminder link with the repository source. The lean rule has no other path that fits the ack cap.

1. Accept as operator resolution. Cost: the plan becomes an operator decision for this change. The landing skips the lean check for this change only.
2. Shrink the check to 10 lines or fewer, and add an ack entry. Cost: a 10-line check is not certain. The operator must write the ack entry.
3. Drop the fix. Cost: a registered hook can still run a copy with matching bytes and nothing reports it.

## What happened

The plan claims zero net growth for its lean record. The branch exec/deployed-prompt-hook-drift-probe-t1 adds 45 non-test lines to scripts/hooks_probe.py. The landing stopped with needs-operator: lean-check net +45.

## Why it matters

The probe is the only check that a registered Claude reminder hook points to the repository's current script. Without it, a link to an unrelated script passes.

## What I tried

I looked for code in the probe that could be removed to offset the addition, and found none that fits this surface. I checked the ack cap: its hard ceiling is 10 lines, and only the operator can write the ack file.

## Examples

1. Before: the landing stops at the lean check. After (option 1): the plan records an operator decision, and the landing proceeds.
2. Before: a copy with matching bytes passes. After (option 1): the same copy fails with a wrong-target reason.
3. No change: the copy keeps passing.
