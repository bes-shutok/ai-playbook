---
worth: yes
reason: part 2 of the findings record marks chat replies as a place with no word rule today
plan: none yet (batch 3 of the plain-English rewrite owns docs/AGENTS.md)
where: docs/AGENTS.md
added: 2026-11-28
seen: 9
level: cause
---
# Backlog: bind chat replies outside the plans chat to a word rule

## Problem

Part 2 of `docs/maintenance/clear-technical-english-analysis-2026-11-28.md` records the gap (row 1). The hard rule names user responses, and every session loads it. Task 2 of the pilot plan added a word rule for the plans chat buffer and block only. No step or check binds the words of a chat reply outside the plans chat. Part 2 also states that the standing hard rule alone does not count as a rule for a place. A reply can drift into house words and long sentences, and nothing catches it.

## Suggested fix

Give chat replies a word rule in one lean line. One home is the authoring discipline in `docs/AGENTS.md`: replies follow the hard rule, with plain words first and a dictionary before any special word. Another home is the finish step of `agents/skills/how-to-write-skills/SKILL.md`, which already carries the done-check. The batch plans can carry the edit; the batch 3 plan owns the instruction files.
