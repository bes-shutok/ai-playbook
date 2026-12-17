---
asked: 2026-12-18
for: []
answer: "C: add only the done Step 3 remedy. Operator chat reply 2026-12-18: C, next. No new machine-readable needs-operator line is added to the landing stop."
---

# Question: Should the shared done skill get a remedy for an archive-gate stop, and should the landing stop print a machine-readable needs-operator line?

## Words used

- **Done skill:** the file "agents/skills/done/SKILL.md". It closes out a session and is shared by all agents.
- **Step 3:** the part of the done skill that handles landing stops and their remedies.
- **Landing stop:** the message the landing script prints and exits on when it refuses to land.
- **Needs-operator line:** a new machine-readable line the landing script would print so a tool can see that an operator must decide.
- **Remedy:** the steps the agent follows after a landing stop.
- **Archive gate:** the check that stops an archive when the plan has no execution note.
- **F10:** finding 10 of the review. It says the landing stop prints no needs-operator line.
- **F11:** finding 11 of the review. It says the done skill Step 3 gives no remedy for that stop.
- **c8ccb6a26:** the commit that the review checked.

## Options

Recommended: Option C, add only the done Step 3 remedy.

Why: the remedy tells the agent what to do without a new output format. A new machine-readable line would change the landing contract, which needs its own change.

1. **Add both the remedy and a needs-operator line, as one change.** Cost: the landing output contract changes. Every tool that reads it must follow. The done skill changes twice.
2. **Add neither.** Cost: an agent that meets the archive-gate stop has no written remedy and may write a fake execution note.
3. **Add only the remedy (chosen).** The done skill gains one bullet for the archive-gate stop. Cost: a tool cannot yet see the operator-decision case without reading the text.

## What happened

- The review of commit c8ccb6a26 recorded two findings. F10 said the landing stop prints no needs-operator line. F11 said the done skill Step 3 gives no remedy for that stop.
- Both touch the shared done skill, so the operator asked for a decision before any change.
- The operator chose option 3 in chat on 2026-12-18. The done skill Step 3 gained the bullet for "archive without an execution note". It landed on main as "231e08984".

## Why it matters

An agent that hits the archive-gate stop with no remedy may write an execution note for a review that never ran. That is the failure the gate exists to stop. A written remedy tells the agent to write the note only when the review really ran. For a deliberate no-note archive, it tells the agent to ask the operator first.

## What I tried

The cause pass was not run here. This is an operator choice about the shape of a change. Option 1 adds a new output contract. Option 2 leaves the stop with no written remedy. Option 3 adds the remedy only, which needs no new contract.

## Examples

Option 1, before: the landing stop prints one line for the archive gate. After: the landing stop also prints a needs-operator line, and the done skill reads it.

Option 2, before: the agent meets "archive without an execution note", and the done skill says nothing. After: the same as before.

Option 3, before: the agent meets "archive without an execution note", and the done skill says nothing. After: the done skill says to write the note only when the review really ran. For a deliberate no-note archive, it says to ask the operator before using the waiver.
