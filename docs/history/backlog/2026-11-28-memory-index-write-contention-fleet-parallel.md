---
worth: yes
reason: the fleet's parallel closeouts race on one shared append-only memory index; every race self-heals but the surface now fails about a dozen writes per day and the index file outgrew single-shot loading
where: docs/maintenance/development_lessons.md #431; the runtime's shared per-project auto-memory index (MEMORY.md) and its topic files
added: 2026-11-28
seen: 17
level: mechanism
---

# Backlog: parallel fleet sessions race on the shared auto-memory index

## Observed versus expected

- **Skill/step:** the closeout memory write of every maintenance child and learn run (learn closeout, done closeout, scheduling sessions patching carrier notes) appending to the same shared auto-memory index and its topic files

**Observed:** the 2026-11-27 24h fleet window holds about 12 failed Edits/Writes on the memory index and its topic files, three shapes: (1) "modified since read" when a sibling session appended between this session's read and write; (2) "string to replace not found" when the anchor line was itself rewritten or cleared by a sibling (a carrier-note patch lost its target line); (3) "not been read yet" post-compaction on memory topic files. A parent's plan-file edits lost to its own concurrent review workers' writes on the same file the same way. The index file has also outgrown its loading shape: 952 lines / 242KB, truncated at load (862/952 lines), so anchors near the tail are read by earlier sessions only partially. Counts across windows: 4 races on 2026-11-09/10, 1 on 2026-11-24, about 12 on 2026-11-27.

**Expected:** concurrent appenders either serialize (an append path that takes a lock and appends one line without a read-before-write round trip) or stop sharing one mutable file (per-lane or per-automation index shards with a merge read), or the design accepts the race and states it: append-first entries, fresh read immediately before every index edit, retry expected. What is not expected is silent loss: a retry that re-derives a stale context and drops or duplicates an index note.

**Witnessed cost:** each race costs a failed tool call, a re-read, and a retry inside an unattended closeout; the anchor-not-found shape risks a silently dropped index note, which is the memory channel's own failure mode (a parked run's next session reads a stale index).

## Root area

One shared append-only index file written without a writer-side lock by a fill-to-cap fleet whose sessions run concurrently by design; the read-before-write tool contract turns every concurrent append into a refusal. The corpus lesson (#431) owns the per-instance response (fresh read plus retry); no surface owns the aggregate contention shape.

## Suggested fix direction (possibility space; this row lands no machinery)

Enumerate before building: keep-and-narrow (document the retry and the fresh-read-immediately-before-edit duty at the memory-write call sites), keep-and-widen (an append-through-lock helper the closeouts call), or split the store (per-lane shards or a compaction/prune pass that keeps the index within its loading window). Any machinery arm carries the admission protocol's witness fields; the witnessed incidents so far are this repository's own fleet sessions.

## Why not fixed now

The audit run's lane owns capture only; the fix decides between a harness change, a helper script, and an accepted-race posture, which is an open design choice for the plan lane.
