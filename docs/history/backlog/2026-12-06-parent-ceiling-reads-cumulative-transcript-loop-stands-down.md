---
worth: yes
reason: the standing parent scheduler wrote a context-ceiling stand-down on roughly forty consecutive overnight turns while the primary quota sat at 1-12 percent used, so the loop's only recurring surface served nothing and every unit that night rode hand-armed fresh-session carriers
where: the parent carrier payload's context-ceiling clause (runtime record automation-8714ad41, not repo text); agents/skills/maintenance/zcode-context-audit.md (Context measurement primitive); docs/maintenance/operator-directives.md (D-18)
added: 2026-12-06
seen: 26
level: cause
plan: docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---
# A recurring carrier's context ceiling must be a session boundary, never a permanent turn-serve refusal

## Observed versus expected

The parent carrier fires into one persistent session, and its ceiling gate reads that session's cumulative transcript. The state file's notes[] trail records context-ceiling stand-down at the 18:01Z, 18:21Z, and 18:41Z fires on 2026-12-05 and again at the 0800z turn on 2026-12-06, each citing context>300k-cumulative with compaction-banner-present+multiple-prior-compactions as evidence, then advancing next_turn_at without serving the turn. The sanctioned meter (the char-count proxy over the pinned session store) sums all persisted transcript for the session and by its own definition never drops across a compaction, so once the cumulative sum passes the ceiling the gate can never reopen: the turn supply stops forever while quota stays abundant. That is what idled the night: three open plans held on unanswered sanction asks, seven recorded operator answers unconsumed, and the only recurring surface refusing to serve.

Second window (2026-12-06 01:00Z-10:00Z): ten consecutive hourly fires recorded context-ceiling-stand-down|turn_not_served against the same long-lived dual carrier session while primary quota read 1-12 percent used; the state notes[] trail carries each stand-down with next_fire advancing hourly. The 15:00Z fire finally served (fresh coverage after the walled session ended) and its drift-sync restored the canonical 20-minute cadence.

Expected: a ceiling stop on a recurring carrier is a session boundary, never a permanent refusal. Three shapes exist: (a) the meter reads the current post-compaction working set (needs a runtime meter the char-count proxy cannot provide), (b) the payload arms a fresh-session successor at the ceiling and stops re-firing into the same session, (c) the recurring carrier fires each turn into a fresh session so no cumulative accumulation builds. Shapes (b) and (c) need only a parent-payload edit, which is machinery: the interactive ad-hoc panel path applies, and the operator picks the shape.

## Recurrence (2026-12-07)

Third window, and the first under the landed session-boundary clause. From 01:10Z through 07:30Z the 20-minute backbone recorded about twenty consecutive compact-served-ceiling-boundary turns: compact state-first duties served (context load, re-arm bookkeeping, survey, guards, lane decisions, state write) and the new unit pick blocked, exactly as the clause prescribes, while primary quota sat at 19-54 percent used. The boundary walk ran at every turn and both of its fresh-context legs failed: the idle leg refused nine times, and the clocked child shape was withheld because a payload plus echo near 23k exceeds the ceiling. The two open plans stayed claim-held all window (0 eligible of 2 open), so no unclaimed target existed either. The answered re-bind question (docs/history/questions/2026-12-06-parent-ceiling-rebind-shape.md, answer approving the re-bind shape for this runtime only) sat at the questions top level the whole window, undisposed and unconsumed: the consumption arm's disposal rider is a corpus write, which is not part of the compact serve set, so an answer consumable only by a corpus-writing turn waits behind the same ceiling. The authoring-time pricing that rejected the fresh-session-successor shape (the saturated session's create primitive witnessed absent) is superseded for this leg by the operator's answer; the clause's walk has no leg implementing the approved shape. seen refreshed to 26 (operator-directives touch count, this row excluded); the runtime notes[] carrier-liveness trail remains the primary event witness.
