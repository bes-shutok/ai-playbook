---
worth: yes
reason: three lessons-corpus cross-reference defects found by the weekly-skill-review run 2 semantic pass; the See-also graph misroutes readers, and five See-also citations point at lesson numbers that do not exist
where: docs/maintenance/development_lessons.md
added: 2026-11-24
---
# Backlog: development_lessons.md cross-reference debt (missing family See-alsos and five broken See-also numbers)

## Observed versus expected

- **Skill/step:** `docs/maintenance/development_lessons.md` lessons #286/#342, #225/#260/#340/#401, and five See-also citations

**Observed:** (a) lesson #286 (harness inactivity is not worker-stop evidence; verify termination from disk) and lesson #342 (an errored hand-back verifies nothing about process state; treat the worker as liveness-unknown) state the same liveness-verification rule family, and #342's trigger list (usage limit, timeout, stream failure) subsumes #286's, but neither cites the other (#342 names #339/#340 only). (b) lessons #225, #260, #340, and #401 each restate the persist-review-records duty at different boundaries with no mutual cross-references (#260 See-alsos #259/#65 only; #340 cites #100's receipt family; #401 cites the staging contract, not #225 which already pins on-arrival persistence). (c) five See-also citations point at lesson numbers beyond the corpus's 520-entry numbering: "#2581 area" (line 4967), "#5007-family principle above" (5631), "#2685" (6023), "#2925" (6939), "#4913" (7352); the intended siblings are identifiable from the parentheticals (approximately lessons #394, #327/#365, #55, #478, #304).

**Expected:** related lessons cite each other (or one home states the rule and the rest See-also it), and every See-also number resolves to an existing lesson heading; a reader following the See-also graph lands on the intended sibling.

**Witnessed cost:** a reader verifying worker-liveness guidance from #342 never reaches #286's disk-verification recipe; the four persist-review-records restatements drift independently; the five broken pointers dead-end (grep for "#2581" finds no heading), so the reader loses the intended context.

## Root area

Corpus maintenance: the See-also graph is hand-maintained and entries are numbered by insertion, so renumbering or mis-typing leaves permanent dangling pointers; family wiring happens only when a new lesson cites its predecessor at write time. Related surface, not folded here: lessons #54/#50/#99/#264/#378 See-also gaps ride the open row `docs/history/backlog/2026-11-23-landing-mechanics-corpus-drift.md` (the same lesson rows are already slated for amendment there).
