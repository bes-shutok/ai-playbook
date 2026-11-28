---
worth: yes
reason: part 2 of the findings record marks backlog rows as a place with no word rule today
plan: none yet (batch 2 of the plain-English rewrite owns agents/skills/receiving-review/)
where: agents/skills/receiving-review/SKILL.md
added: 2026-11-28
seen: 8
level: cause
---
# Backlog: bind backlog row words to a word rule

## Problem

Part 2 of `docs/maintenance/clear-technical-english-analysis-2026-11-28.md` records the gap (row 4). The capture shape in `agents/skills/receiving-review/SKILL.md` binds the front matter fields and the body sections. No rule binds the words of a row. The hard rule does not name records. A row is a stored file, so the sentence report can read it as a report.

## Suggested fix

Extend the Backlog capture step with the done-check for the draft row. The capture hygiene scan already runs on the draft; add the sentence report of `scripts/check_sentence_length.py` and the word rule beside it. Keep it lean: a report, not a gate. The batch 2 plan owns the file and can carry the edit.
