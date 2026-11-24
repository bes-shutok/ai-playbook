---
worth: yes
reason: a learn run that stops at a quota wall or an interrupt strands its authored corpus hunks without a blob record and its extraction-stage conclusions only inside the session transcript, and no post-stop surface detects or harvests either, so captured lessons stay unused until a later session rediscovers them by hand
where: agents/skills/learn/step-1-extract.md
added: 2026-11-26
seen: 9
level: cause
---

# Backlog: stranded learn tails have no post-stop detection or harvest surface

**Skill/step:** the learn capture steps' stop-path commit-or-record arm and its coverage boundary (agents/skills/learn/step-1-extract.md, Step 1.8 commit rule and stop-path arm).

## Observed versus expected

Observed, twice inside one day (2026-11-26): first, a 2026-11-25 interactive session appended a re-witness paragraph to the project lessons corpus and stopped at the quota wall without committing; the five-line hunk sat uncommitted in the primary checkout for roughly a day until an unrelated run's dirt attribution found it, with no blob id recorded and no tracked landing path anywhere. Whether the stop afforded the turn the stop-path arm needs is not reconstructable; either way neither the arm's outputs nor any other record marks the hunk. Second, a 2026-11-26 session that had just landed a fix was interrupted during its learn extraction after resolving its placement targets, next lesson numbers, and dedupe verdicts; none of that was written, and the conclusions survived only in the session transcript, where a later session re-derived them by bounded transcript mining. Expected: the stop-path arm covers authored hunks only, and only when the stop still affords a turn; extraction-stage conclusions have no record surface at all; and nothing after the fact distinguishes a stranded learn-authored hunk from ordinary primary-checkout dirt except manual attribution. Recovery today rides three durable surfaces incidentally (the stop-path arm when it fires, pause records, and transcript durability) rather than a named harvest step.

## Suggested disposition (skip recorded; hygiene executed)

Machinery-quarantine skip: a post-stop strand census or an extraction-conclusion record surface adds machinery whose witnesses are inside this repository, which the admission protocol does not accept. Hygiene executed by the filing run: the stranded hunk was attributed and landed, and the interrupted session's extraction conclusions were recovered from its transcript and placed in the corpus. If the class re-bites, this row is the incident record to cite.

## Why it keeps happening

The arm fires only when the stop affords a turn, while the corpus hunk's author and any later session are usually different lineages, so resume-time re-derivation by a resuming session never looks at another lineage's dirt; and extraction-stage conclusions are conversation state that only transcripts keep.
