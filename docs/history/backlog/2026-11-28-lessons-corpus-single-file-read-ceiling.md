---
worth: yes
reason: the project lessons corpus crossed the read tool's single-shot ceiling (985KB, 547 lessons), so the fresh-read-before-write discipline now degrades to partial reads for every learn run
where: docs/maintenance/development_lessons.md
added: 2026-11-28
seen: 1
level: mechanism
---

# Backlog: development_lessons.md outgrew single-file readability

## Observed versus expected

- **Skill/step:** learn placement (fresh-read the destination region before every corpus write) and any lesson-recall consumer reading the corpus

**Observed:** the corpus is 985,186 bytes carrying 547 numbered lessons in one file. A 2026-11-27 learn run's read of the corpus tail was refused at the 256KB single-read ceiling; whole-file fresh reads are no longer possible, so the pre-write re-read discipline operates through targeted greps and offset reads, and number derivation plus anchor selection run blind to everything outside the grepped span. Lesson discoverability is grep-only; a lesson whose wording misses the searcher's keywords is unreachable (the corpus's own See-also network is the only recall path).

**Expected:** the corpus stays fully consumable per unit of work: a family-shard layout (one file per principle family with an index), a scheduled distill pass that folds superseded lessons (the in-flight session-rem skill's monthly distill is the adjacent mechanism), or an explicit size budget with a compaction duty that fires before the ceiling binds. Growth without a readability mechanism is the rejected default.

**Witnessed cost:** every learn run pays multi-command grep assembly where one read used to serve; the 2026-11-27 run spent extra derivation cycles on the tail read refusal, and number derivation already re-witnessed as a failure class (UL #581 exists because the prefix-sort derivation silently returned 99 against a 540-lesson corpus).

## Root area

Append-only single-file growth with no compaction or sharding mechanism; the file crossed the tool ceiling that the write-time discipline (and any whole-corpus consumer) depends on.

## Suggested fix direction (possibility space; this row lands no machinery)

The remove-or-keep axis first: a distill pass that shrinks the corpus may be the whole fix (superseded lessons folded, history moved to `docs/history/`); sharding by family keeps every lesson but changes the read contract of every consumer; a blocking size gate is the machinery arm and needs the admission protocol's fields. The in-flight session-rem skill (multi-store digest reader plus monthly distill) should be checked for overlap before any new mechanism is built.
