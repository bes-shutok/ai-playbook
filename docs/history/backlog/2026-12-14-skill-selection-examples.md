---
worth: yes
reason: two recent cases distinguish the user intent from a nearby skill trigger
where: agents/skills/agents-best-practices/references/skills-and-connectors.md
added: 2026-12-14
seen: 0
level: cause
---
# Exercise skill selection with paired prompts

## Observed versus expected

The evaluation reference lists categories. The question presentation case in `docs/history/backlog/2026-12-14-question-asked-in-app-box-without-answer-presentation.md` shows why a correct action matters after selection. A short refusal in an active task supplies a second example.

## Why it keeps happening

A prompt alone omits the prior decision and the active task. A skill name in a response cannot prove that the correct action followed.

## Scope and verification

Compare the same wording with different context. Include an explicit invocation, a near miss, a typo, a multi-step task, a scoped refusal and a stop. Note the expected action, forbidden side effect and result. Keep the exercise manual.

Source: interactive workflow comparison, 2026-12-14. Local skill sources at 8d18a70b0. Design reference: cc-thingz skill-eval, revision f83cf96019de147da752c42f09cfdd4dde4ea5dc. No upstream code required.

Capture hygiene: scan-public-hygiene --files pass.
