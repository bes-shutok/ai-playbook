# Operator questions

enabled: 2026-11-23

This folder holds questions that an agent could not settle by itself and that only the operator can answer. The rule that fills it is in the `root-cause` skill (`agents/skills/root-cause/SKILL.md`). The `enabled:` date above turns the readiness rule on: a plan first committed on or after that date is checked, and an older plan is checked only when it carries a `Triggers:` line.

## Format

Each file follows the Question standard in `agents/skills/root-cause/question-standard.md`. The name is `<date>-<slug>.md`. There is one open file per surface. Later work on the same surface is added to the file's `for:` list while its answer stands empty.

## Lifecycle

1. An agent writes the file when an ask condition holds, and runs `python3 scripts/cause_check.py lint-question <file>` on it. In an interactive session it asks in chat first, then records the answer in the file.
2. While `answer:` is empty, every plan and backlog row in the `for:` list is held. The maintenance survey does not pick held work, and it does not count a held run as a failure. A plan whose readiness run prints `needs-operator:` is held the same way, with or without a question file.
3. Record the operator's answer in `answer:`, in double quotes, per `agents/skills/answer/SKILL.md` Stage 2.
4. A plan that the file decides names it in its `Operator decision:` header line, and the file lists the plan in its `for:` list. Once the file is answered, the readiness check passes.
5. When such a plan is archived, the plan is removed from the `for:` list, dead entries are pruned, and the file is disposed when the list is empty: moved to `docs/history/questions/answered/` (standing approvals) or deleted (work-specific questions, answer already verbatim in the archived plan). The archived plan records the answer and the deciding commit.
6. When an answer is recorded and dead entries are pruned, an empty list disposes the file the same way.

When a question file exists, the presentation, the recording, the adjudication routing, and the disposal are owned by `agents/skills/answer/SKILL.md`.

`python3 scripts/cause_check.py digest --repo .` shows every open question and any answered residue in one view.

## Worked example

```markdown
---
asked: 2026-11-23
for:
  - docs/history/plans/2026-11-23-example.md
answer: ""
---
# Question: Should agents ask you before they add a new check to the review step?

## Options

Recommended: Option 1, ask first.
Why: The check has no incident behind it yet.

1. **Yes, ask first.** Agents write you a question before they add the check. Cost: the work waits for your answer.
2. **No, let agents add it.** Agents add the check and record why. Risk: the review step grows without a witnessed need.

## What happened

- On 2026-11-20 a plan proposed a new check in the review step.
- No incident from another project and no earlier question approved it. Its only support was a failure inside this repository.

## Why it matters

Every new check makes every later review slower, and each check needs care for as long as it exists.

## What I tried

I looked for a way to remove an old check instead. The review step has none that covers the same failure, so a lean option does not exist.

## Examples

- Option 1: the agent stops and writes this file. After your answer it continues with the plan.
- Option 2: the agent adds the check and lists the reason in its commit message.

## Words used

- **Check**: a written step that can block a piece of work.
- **Witnessed need**: an incident that really happened, in a project other than this one.
- **Review step**: the part of the workflow where another agent reads a change before it lands.
```
