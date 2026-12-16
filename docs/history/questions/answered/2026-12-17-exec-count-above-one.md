---
asked: 2026-12-17
for:
  - docs/history/backlog/2026-12-17-maintenance-exec-count-above-one-and-bullet-readability.md
answer: "Option 2: land the number of plans the operator typed, then stop. For \"exec 3 plans\", land three plans, then stop."
---

# Question: For "exec 3 plans", should the run land three plans then stop, or land one?

## Words used

- **Exec ask:** a chat request to run maintenance plan execution.
- **Counted ask:** an exec ask with a number above one, such as "exec 3 plans".
- **Land:** merge a finished plan into `main`.

## Options

Recommended: option 2
Why: the operator typed the number, so landing one plan would silently drop the rest.

1. Land one plan, then stop. This is the old default. The number is ignored.
2. Land the typed number of plans, then stop. Needs the rule edit in `agents/skills/maintenance/decisions.md` line 26.
3. Keep going until the queue is empty. More work and more landings than the number typed.

## Operator answer

Option 2.

## What happened

The `decisions.md` continuation bullet defined "one count" as unit wording but did not say what a count above one does. Review of commit `1b0388acc` flagged the gap.

## Why it matters

A count the operator types is silently reduced to one plan.

## What I tried

Review workers flagged the ambiguity. No cause pass was needed; the choice is the operator's.

## Examples

- Before: "exec 3 plans" lands one plan, then stops.
- After: "exec 3 plans" lands three plans, then stops.
