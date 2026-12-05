---
worth: maybe
reason: two Claude Code transcript files that copy shared history under different first-record session IDs still list twice and count their shared failure entries twice
where: agents/skills/session-rem/scripts/session_digest.py
added: 2026-12-06
seen: 1
level: cause
---
# Claude Code transcript files with shared history but different first-record session IDs are not merged

## Observed versus expected

The reader now merges transcript files by the first record's session ID. A read-only probe of the local store on 2026-12-06 found one file pair that shares 15 tool results (one shared failure entry) and carries different first-record session IDs. That pair still lists as two sessions, and its shared failure entry counts twice. Expected: shared history counts once.

Source: plan review record r2 of `docs/history/plans/completed/2026-12-06-session-rem-claude-duplicate-session-id.md` (finding F1). The plan named this limit in its follow-up disposition.

## Why it keeps happening

The merge key is the session ID of the first record, the key the reader already uses. A copy that starts under another ID has no shared key. A tool call id overlap is the only link. One witness exists, so the cost of a second key is not yet justified.
