---
worth: yes
reason: repeated presentation failure; an investigation prompt already exists
where: agents/skills/answer/SKILL.md (When this skill runs)
added: 2026-12-14
seen: 8
level: symptom
---
# A question is put to the operator without the answer skill's presentation

## Observed versus expected

**Observed:** an interactive session created a question file. It then asked the question in the host app's short question box, without the dictionary, full file text or recommendation. The operator asked for an answer-skill explanation.

**Expected:** the answer skill, Stage 1, runs when the session is about to present a question file.

## Why it happens (not yet analysed)

The trigger is prose in the answer skill. A host app's question box presents a question without loading that skill.

## Context

Claude Code desktop app, 2026-12-14.

## Second witness (2026-12-14, later exec turn)

The session asked the operator to choose between three options before creating a question file. The answer skill's Stage 1 needs the full file in chat, so it could not run yet. The file was written only after the answer. The choice therefore lacked the file, dictionary and recommendation. This shows a second route to the same symptom: asking before creating the file.

## Recurrence (2026-12-15)

In another turn, the operator said the question was not visible. They required future questions to use the answer skill. This confirms the presentation failure recurred. No plan implementation changed here.
