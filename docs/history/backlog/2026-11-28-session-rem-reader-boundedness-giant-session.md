---
worth: yes
reason: per-session unbounded chain accumulation - the zcode adapter's per-session fetchall plus uncut message chain before the cap means one outlier giant session can hit the guard's 1 GiB ceiling and kill a whole digest run (the guard-kill class this plan exists to remove)
where: agents/skills/session-rem/scripts/session_digest.py
added: 2026-11-28
seen: 1
plan: docs/history/plans/2026-11-25-session-rem-skill.md
level: cause
---
# Backlog: the zcode adapter's per-session reads and chain are unbounded against one outlier giant session

- **Skill/step:** the session digest reader `agents/skills/session-rem/scripts/session_digest.py`, the zcode adapter's per-session transcript reads; deferred at Phase 3 r1 as risk F2 with the recorded rationale: per-session rows are not a whole-table read (the plan's boundedness clause holds), and the deque refactor touches all three adapters late in the run

## Observed versus expected

Observed (2026-11-28, code review r1/r2 boundedness pass): the zcode adapter reads each in-window session's transcript with per-session `fetchall()` on the message and part SELECTs and holds the whole uncut message chain in a list before `cap_messages` trims it, so peak memory scales with the largest single session in the window rather than with the digest output.

Expected: a per-session bound (streaming rows, or capping the chain as it accumulates) so one outlier giant session cannot push the reader's process group into the memory guard's 1 GiB ceiling and kill a whole digest run.

## Suspected root area

`read_zcode` in `agents/skills/session-rem/scripts/session_digest.py`: the per-session `fetchall()` calls and the uncut `chain` list built in `_zcode_record` before the cap; the same accumulation class applies to the codex and claude file adapters' per-session chains.
