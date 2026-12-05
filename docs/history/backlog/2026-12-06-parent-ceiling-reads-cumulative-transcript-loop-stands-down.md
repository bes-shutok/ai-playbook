---
worth: yes
reason: the standing parent scheduler wrote a context-ceiling stand-down on roughly forty consecutive overnight turns while the primary quota sat at 1-12 percent used, so the loop's only recurring surface served nothing and every unit that night rode hand-armed fresh-session carriers
where: the parent carrier payload's context-ceiling clause (runtime record automation-8714ad41, not repo text); agents/skills/maintenance/zcode-context-audit.md (Context measurement primitive); docs/maintenance/operator-directives.md (D-18)
added: 2026-12-06
seen: 1
level: cause
plan: docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---
# A recurring carrier's context ceiling must be a session boundary, never a permanent turn-serve refusal

## Observed versus expected

The parent carrier fires into one persistent session, and its ceiling gate reads that session's cumulative transcript. The state file's notes[] trail records context-ceiling stand-down at the 18:01Z, 18:21Z, and 18:41Z fires on 2026-12-05 and again at the 0800z turn on 2026-12-06, each citing context>300k-cumulative with compaction-banner-present+multiple-prior-compactions as evidence, then advancing next_turn_at without serving the turn. The sanctioned meter (the char-count proxy over the pinned session store) sums all persisted transcript for the session and by its own definition never drops across a compaction, so once the cumulative sum passes the ceiling the gate can never reopen: the turn supply stops forever while quota stays abundant. That is what idled the night: three open plans held on unanswered sanction asks, seven recorded operator answers unconsumed, and the only recurring surface refusing to serve.

Expected: a ceiling stop on a recurring carrier is a session boundary, never a permanent refusal. Three shapes exist: (a) the meter reads the current post-compaction working set (needs a runtime meter the char-count proxy cannot provide), (b) the payload arms a fresh-session successor at the ceiling and stops re-firing into the same session, (c) the recurring carrier fires each turn into a fresh session so no cumulative accumulation builds. Shapes (b) and (c) need only a parent-payload edit, which is machinery: the interactive ad-hoc panel path applies, and the operator picks the shape.
