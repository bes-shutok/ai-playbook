---
asked: 2026-12-06
for:
  - docs/history/backlog/2026-12-06-parent-ceiling-reads-cumulative-transcript-loop-stands-down.md
  - docs/history/plans/2026-12-07-ceiling-walk-rebind-leg.md
answer: "Option 1, but it is only valid for ZCode. Other agents should not use this."
---
# Question: which shape should lift the parent carrier's permanent context-ceiling refusal?

## Words used

- **Arming session**: the session that created the carrier automation. This host delivers the carrier's fires back into that same session, so the fires inherit its whole transcript.
- **Cumulative ceiling read**: the meter sums all persisted transcript of the receiving session. Compaction shrinks the working set but not the sum, so once the sum passes the ceiling the session refuses every later fire.
- **Re-bind**: retire the carrier bound to the walled session and arm the equivalent carrier from a fresh session, so fires deliver into fresh context again.

## Situation

- On 2026-12-06 from 01:00Z to 10:00Z, ten consecutive hourly fires recorded context-ceiling-stand-down with turn_not_served. Primary quota read 1-12 percent used the whole time. The only recurring surface served nothing; every unit that night rode hand-armed fresh-session carriers. The 15:00Z fire served again only after the walled session ended.
- The landed ceiling clause says a fired session never refuses the turn. It must still serve the compact state-first duties. The witnessed shape refused whole turns, so the clause and the meter disagree.
- The origin row names three shapes. All need a parent-payload or runtime change, which is machinery. So the operator picks.

## Options

Recommended: Option 1.

1. **Re-bind at the ceiling (recommended)**: a session whose ceiling boundary blocks a new pick re-binds the carrier before stopping. It arms the equivalent carrier (same recipe title and payload) for a fresh session. It retires the carrier its own lineage armed, per the ownership allowlist, and records the handoff. Fires then deliver into fresh context; the meter never accumulates past one session's life.
2. **Fresh session per fire**: change the delivery mechanism so every fire spawns a fresh session. No cumulative accumulation ever builds. This needs a host-side delivery change, not just a payload edit, so it rides the fleet-listing primitive ask if the host cannot do it today.
3. **Working-set meter**: replace the char-count proxy with a post-compaction working-set meter so the gate reopens after compaction. This needs a runtime meter the store cannot provide today (the fleet-listing primitive ask names it).
