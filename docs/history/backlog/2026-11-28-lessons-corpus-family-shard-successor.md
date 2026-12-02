---
worth: yes
reason: the distill-first pass executed and the corpus still measures 3.75x the read ceiling, so the plan's successor condition fired with measured numbers and the family-shard decision re-opens on the record
where: docs/maintenance/development_lessons.md
added: 2026-11-29
seen: 1
level: mechanism
plan: docs/history/plans/2026-12-03-lessons-corpus-family-shard.md
---
# Backlog: family-shard the lessons corpus (read-ceiling successor decision re-opened)

## Observed versus expected

- **Skill/step:** any whole-file consumer of the lessons corpus (fresh reads before corpus writes, learn capture, recall)

**Observed:** the distill-first pass (plan docs/history/plans/completed/2026-11-28-lessons-corpus-single-file-read-ceiling-completed.md) tombstone-folded the 2 superseded lessons and moved 18 pure-history narrative blocks to docs/history/lessons-narratives.md; the corpus measures 982,997 bytes across 556 numbered lessons at the run's landing (down from 1,012,684), still 3.75x the read tool's 262,144-byte single-read ceiling. The plan's successor condition named exactly this outcome and its carrier: this row, carrying the measured numbers, so the re-opened decision cannot lapse.

**Expected:** the decision the scoping plan deferred is taken with these numbers: family-shard the corpus (one file per principle family plus an index) or record the measured case for an alternative (a scheduled distill cadence, a size budget with compaction), and preserve the `#N` citation surface the tree depends on (AGENTS.md, guidelines, skill text, See-also lines) during any re-layout.

## Mechanism

Distill-first removes bytes but cannot approach the ceiling: the corpus's Why blocks totaled roughly 349KB before the move, so even a complete narrative evacuation leaves the corpus far above 256KB. Growth continues by capture (roughly 400-600KB per month across the November windows). Whole-file reads stay impossible; grep-only access already failed measurably once (the UL 581 prefix-sort derivation).

## Suggested fix

Author the family-shard plan from this row: define the family taxonomy from the existing `**Principle:** Family X` tags, keep `docs/maintenance/development_lessons.md` as the index or tombstone the number space so every existing `#N` citation resolves, and record the measured before/after numbers in the plan's evidence.
