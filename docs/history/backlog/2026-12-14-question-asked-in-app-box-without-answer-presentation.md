---
worth: later
reason: one witnessed case; the operator then asked for the presentation by name and got it
where: agents/skills/answer/SKILL.md (When this skill runs)
added: 2026-12-14
seen: 7
level: symptom
---
# A question is put to the operator without the answer skill's presentation

## Observed versus expected

**Observed:** an interactive session filed a question file and then asked its question in the host app's short question box, with no dictionary, full file text or recommendation. The operator had to ask for an explanation through the answer skill.

**Expected:** the answer skill, Stage 1, runs when the session is about to present a question file.

## Why it happens (not yet analysed)

The trigger is prose in the answer skill. A host app's question box presents a question without loading that skill.

## Context

Claude Code desktop app, 2026-12-14.

## Second witness (2026-12-14, later exec turn)

The same session asked the operator to choose between three options through the host app's question box before any question file existed on disk. The answer skill's Stage 1 needs the full file shown in chat, and it cannot run when no file exists. The file was written only after the operator answered, so the presented choice had no file, dictionary, or recommendation behind it. The witness adds a second route to the same symptom: the question is asked before the file is written, not only in the box after a file exists.
