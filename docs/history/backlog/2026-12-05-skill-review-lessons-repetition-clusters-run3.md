---
worth: yes
reason: weekly-skill-review run 3 semantic pass found six repetition defects in the lessons corpus (five same-rule clusters stated two or three times with no cross-citation, plus one Why block duplicated verbatim), the same defect class as the run 2 cross-reference row landed 848a83f8e but on different entry pairs
where: docs/maintenance/lessons/family-unclassified.md, docs/maintenance/lessons/family-h1.md
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: lessons-corpus repetition clusters (run 3)

## Observed versus expected

- **Skill/step:** `docs/maintenance/lessons/family-unclassified.md` and `docs/maintenance/lessons/family-h1.md`, the six clusters below

**Observed:** (a) #124 (family-h1 618-627), #533 (1806-1817), #545 (1916-1927) state the same contract three times (derive every timestamp from a real clock read at write time, never from narrative or carried context; re-derive the compared side from disk) with no cross-citation: #124 has no See also and #533 cites only the unrelated #140. (b) #30 (family-unclassified 75-94), #335 (640-649), #346 (760-769) restate the same authoring rule (derive a validator-gated record's shape from the validator's checks or scaffold, never from memory, an exemplar copy, or iterate-on-error); #346 cites only 187 and #335 cites #333/#35, none cites #30. (c) #429 (1045-1055) and #432 (1077-1085) are the same lesson (a bare `git mv` after unstaged plan edits stages the HEAD blob, so the archive commit lands stale bytes; remedy: stage the edits before the move or rename first) with near-identical witnesses and no cross-reference. (d) #336 (650-671) and #581 (1372-1380) state the same contract (price a byte-balance target against the plan's own mandated additions at authoring time; when unreachable, set the floor or record the residual explicitly), witnessed by near-identical incidents, no cross-citation. (e) #38 (197-213) and #608 (1473-1480) state the same rule (a pipeline's exit status is its last element, so `gate | tail && commit` lands a red gate green; observe the gate's own rc) with #608 carrying no See also at all. (f) #288 (586-588) carries its 2026-10-28 Why paragraph verbatim twice in two consecutive Why blocks, the first orphaned without the second witness.

**Expected:** one entry owns each rule and the rest are witness lines or See-alsos pointing at the owner (best owners: #124, #30, #429's fuller ordering recipe, #336, #38); #288 keeps one Why block containing both witnesses. Same defect class as the run 2 row (executed in 848a83f8e) but on different pairs; the fixer may single-home both rows' edits in one pass.

**Witnessed cost:** each unstated duplication drifts independently; a reader landing on the later copy misses the earlier entry's fuller recipe, and the orphaned Why block reads as a truncated record.

## Root area

Corpus maintenance: new lessons restate an existing rule without the exists-check against the corpus the write-time dedupe duty directs; the family-shard split increased the cost of the manual sweep that would catch it.
