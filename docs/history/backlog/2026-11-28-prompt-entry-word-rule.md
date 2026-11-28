---
worth: yes
reason: part 2 of the findings record marks prompt entries as a place with no word rule today
plan: none yet (batch 2 of the plain-English rewrite owns agents/skills/investigate/)
where: agents/skills/investigate/SKILL.md
added: 2026-11-28
seen: 17
level: cause
---
# Backlog: bind prompt entry words to a word rule

## Problem

Part 2 of `docs/maintenance/clear-technical-english-analysis-2026-11-28.md` records the gap (row 6). `scripts/check_investigate_entries.py` checks fields and citations, not words. No word rule exists for a prompt entry. An entry is a stored file, so the sentence report can read it as a report.

## Suggested fix

Extend the entry-writing stage of `agents/skills/investigate/SKILL.md` with the done-check for a new entry. The checker keeps its field checks. The word rule rides beside them: plain words first, a dictionary before any special word. Keep it lean. The batch 2 plan owns the file and can carry the edit.
