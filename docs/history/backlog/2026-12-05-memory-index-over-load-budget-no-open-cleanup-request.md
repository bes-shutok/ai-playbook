---
worth: yes
reason: the memory index is about fourteen times its load budget, so entries appended at its end are never loaded, and the audit's standing cleanup has not fired since 2026-11-16
where: docs/maintenance/recurring-tasks/memory-index-audit.md (Retirement pass member and Filing rule)
added: 2026-12-05
seen: 3
level: cause
---
# The memory index is far over its load budget and its standing cleanup has not fired

## Observed versus expected

Expected: the memory index stays under the load budget, so every entry a session
appends is loaded by later sessions. Observed: at 10:33 on 2026-12-05 the index
held 350,619 bytes in 1,242 lines. The runtime context carried its first 74 lines
(about 24,900 bytes) and reported 1,168 lines cut off. The memory convention
writes new entries at the end, so every entry appended past that head is not
loaded. Two entries this session wrote landed at lines 1218 and 1235, inside the
cut region.

The audit's state record shows its last run on 2026-11-27. It measured 245,254
bytes and did not fire the standing cleanup, the charter's Retirement pass
member. It gave two reasons. An operator direction was pending on an
execution-request row dated 2026-11-13. The quiet-window precondition failed
because other sessions held live worktrees.

Neither reason holds on disk. That row has sat in `docs/history/backlog/rejected/`
since 2026-11-23 with the reason "request resolved". The charter names a quiet
window for the requested consolidation pass only. The Retirement pass member
carries no window check and covers other writers with its index-write drift
check. The record shows no run since, although its next due time passed on
2026-12-04. The index grew by about 105,000 bytes in the eight days after that
run.

Source: interactive session 2026-12-05, learn and investigate passes; sizes from
`wc` on the index and from the audit state record under
`.ai-playbook/maintenance/`.

## Why it keeps happening

Symptom: sessions write memory entries that no later session reads. Mechanism:
each session appends at the end, past the head the runtime loads. Cause: the
cleanup that retires finished-run records has not fired. The last audit run held
it on two reasons taken from its earlier record, and no later run has checked
them against disk.

## Cause check

1. **Seen:** 3 for `docs/maintenance/recurring-tasks/memory-index-audit.md`,
   computed with `scripts/cause_check.py seen`. Trigger T1 fires.
2. **Level:** cause. The cleanup needs a run that re-derives its two holds from
   disk, not a change to one file's size.
3. **Why chain:** entries are appended at the end (observed: the convention text
   in `agents/skills/maintenance/zcode-context-audit.md`). The runtime loads only
   the head (observed: the cut notice in the session context). The cleanup does
   not fire (observed: the audit state record names the two holds). Each hold
   fails a disk check (observed: the rejected row's front matter and the
   charter's text).
4. **Self-made:** yes. The harness's own audit record holds back a cleanup that
   its own charter sanctions.
5. **Delete option:** none removes a mechanism. The stale holds are reasons in a
   state record, and a fresh run re-derives them.

## Candidate directions

Suggested direction: the next audit run fires the standing cleanup under the
charter's own trigger. The audit's record says an operator direction is pending,
so this row carries the request per the charter's Filing rule. The open question
file dated 2026-12-05 puts that direction to the operator.

Rejected direction: treat the quiet window as a precondition of the standing
cleanup. The charter states that window for the consolidation pass only.

Update 2026-12-05: the operator answered the question file (standing cleanup, run in-session); the audit's retirement pass fired the same day with backup, drift check, and atomic writes, retiring 258 index rows (352,760 bytes and 1,247 lines down to 278,449 bytes and 990 lines). The residual stays over the 20,000-byte target, 21 marker rows without reachable homes refused and stay, and the consolidation request here stays open under the Filing rule.

Not fixed now: no session may rewrite the index outside the Retirement pass
member or an operator-approved consolidation run, and this row is the filing the
charter asks for.
