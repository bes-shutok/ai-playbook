---
worth: yes
reason: the fleet cap counted four workers keyed on worktree binding alone while one of them was minutes from its quota wall; a dispatch slot was denied at 66 percent quota with 157 window minutes left
where: agents/skills/maintenance/guards.md (fleet cap corroborated-live count)
added: 2026-12-03
seen: 1
level: cause
plan: docs/history/plans/2026-12-03-fleet-cap-progress-evidence-live-count.md
---
# Backlog: fleet cap counts non-progressing workers as live capacity

## Observed versus expected

Expected: the cap counts workers that are actually consuming capacity, so a free slot admits dispatchable work while allowance remains. Observed (2026-12-03 00:30): the exec carrier tripped the fleet cap at 4 >= 3 counting four sessions keyed on worktree binding (two exec children, two plan authors); quota read 66 percent used with 157 window minutes left; two of the counted workers landed within the next 30 minutes while one quota-paused at 01:26 and stopped consuming. The carrier stood both lanes down and fell through no segment; the next productive dispatch did not start until later carriers fired.

## Why it keeps happening

Corroborated-live keys on worktree binding alone. A worker at or near its quota wall, or one that has gone quiet without tearing down, still occupies a cap slot, so the cap denies dispatchable capacity exactly when the fleet is about to shrink on its own.

## Candidate directions

Refine corroborated-live to require fresh progress evidence (a boundary commit, manifest write, or telemetry record inside a bounded recency window), with binding-only as the fallback when no evidence source exists for a worker; alternatively count a worker with a recorded quota wall as a released slot. The skill-text refinement is the small arm; a counters-and-ledger redesign is the rejected heavy arm (machinery on machinery, no consumer-project witness). Keep-binding-only is the rejected baseline; it prices one denied dispatch slot per wall-adjacent fleet snapshot.
