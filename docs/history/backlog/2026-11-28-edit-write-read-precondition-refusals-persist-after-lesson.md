---
worth: yes
reason: Edit and Write refusals for "not read yet" or "modified since read" recur at about 30 per day across many ordinary sessions, long after a lesson named them, so the lesson's narrow trigger does not reach the real cases and the recorded lesson is not being applied.
where: docs/maintenance/development_lessons.md
added: 2026-11-28
seen: 39
level: cause
---

# Backlog: Edit and Write read-precondition refusals persist after their lesson

**Skill/step:** the project lesson on Edit or Write refused with "File has not been read yet" (docs/maintenance/development_lessons.md, the Trigger line near lesson 6467) and the lessons-recall hook that should surface it (agents/hooks/lessons-recall/README.md).

## Observed versus expected

Observed (session-rem digest, day folder `.ai-playbook/metrics/session-rem/2026-11-28/`, window 2026-11-21 to 2026-11-28, zcode store; friction reader `friction-audit/digest.md`): 186 Edit refusals (127 "has not been read yet", 59 "modified since read") and 23 Write refusals. Edit error rate is 0.068 of 2984 calls. The refusals fall in 76 distinct top-level sessions (none are subagent children), per day: 72 on 2026-11-21, 13, 14, 27, 27, 19, 13, 7 on the following days. Worst sessions by id: sess_db3189ad (10), sess_dbc2a2ee (8, in only 2 turns), sess_b42cfbcf (8), sess_edb71ac9 (7), sess_5bef92bd (7). Several are scheduled `$maintenance` sessions, so they are not post-compaction cases.

Expected: after the lesson, a refusal should be rare, and the recovery (re-read, then edit) should cost one extra call, not recur 199 times.

## Why it keeps happening (inferred, not yet tested)

- The lesson's trigger names only a compaction boundary, a resume, or a fresh subagent. The digest shows refusals in short single-pass sessions with none of those.
- Candidate cause: a worker reads a file with a shell command (`cat`, `sed`, `rg`) or from an earlier subagent report, then edits with the Edit tool. The tool's read-state only counts its own Read tool, so the edit is refused. This is unverified: the digest keeps tool names and failure classes, not the command order.
- Recall by a hook cannot help if the trigger text never matches the situation.

## Suggested disposition

Investigate first, no new machinery. Questions for the investigation: (1) for 10 sessions from the list above, was the failed Edit preceded by a Read of the same path or only by a shell read; (2) does the lesson's trigger match those cases; (3) is the cheaper fix a one-line rule in the always-on instructions ("read with the Read tool before Edit, even after a shell read") or a rewrite of the lesson trigger. Reject a PreToolUse gate unless (1) shows a majority share, because each refusal already carries its own recovery message.

## Evidence names

zcode sessions sess_db3189ad, sess_dbc2a2ee, sess_b42cfbcf, sess_edb71ac9, sess_5bef92bd; day folder 2026-11-28; friction reader output `session-rem/friction-audit`.

## Recurrence (2026-11-30)

Seen is now 39 for `docs/maintenance/development_lessons.md`. In the 24-hour event window ending 2026-11-30T15:26:56Z, the friction reader counted 7 Edit not-read refusals among 9 Edit errors and 1 stale-read Write error. These event counts are aggregate and have no session-level attribution. Separately, the selected ZCode session cards show 17 lifetime Edit not-read refusals across sessions `sess_2f903c57-aa37-435b-8548-c2ada94e84da`, `sess_300193af-cd7f-41e1-9726-3e7778a16134`, `sess_30100e12-98c6-47de-99f4-3a312133a17d`, `sess_52619038-0929-4c7b-a7c9-9aac43ce6b15`, `sess_55730ad7-ae66-4096-b3fa-22048fbb01e3`, `sess_6562a963-8b42-414a-ae56-59e7b292deb1`, `sess_9f8a8c4f-f224-4df8-b277-cd9943cd289b`, `sess_ac196e84-40a4-4b63-ae99-3672fd8bac15`, `sess_c328bb91-b218-41b8-9bd5-e97b85a318bf`, and `sess_c8fe4c01-b082-4736-9732-0cb2717d1dbf`. The digest's failure rows cover each selected session's lifetime, not only the event window. The reader does not preserve command order, so whether a shell read preceded any refusal remains unknown.
