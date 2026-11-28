---
worth: yes
reason: live Claude Code transcripts carry a third user-record shape (message.content a list of text-only items, no tool_result entries) that the session digest reader neither renders as an ask nor counts as an unrecognized shape, so a real store drifting to that shape silently loses those sessions' asks from the digest while every coverage line stays green
where: agents/skills/session-rem/scripts/session_digest.py
added: 2026-11-28
seen: 1
plan: docs/history/plans/2026-11-25-session-rem-skill.md
level: cause
---
# Backlog: the Claude Code adapter silently drops text-only-list user records' asks (neither ask nor skipped count)

- **Skill/step:** the session digest reader `agents/skills/session-rem/scripts/session_digest.py`, the Claude Code adapter's user-record ask extraction; found by the Task 9 intermediate review's live-store sampling (10 records across 5 of 25 sampled real files)

## Observed versus expected

Observed (2026-11-28, live read-only sample): real Claude Code transcripts carry `user` records whose `message.content` is a list of plain text items (no `tool_result` entries). The adapter reads a string content as the ask and a `tool_result`-item list as no-ask, but the text-only-list shape falls through both arms: no ask is rendered, no turn counted, and the `sessions skipped on unrecognized shape` coverage line never fires.

Expected: either the text items join into an ask (the ZCode adapter's same-message join idiom) or the session is counted on the shape-skip line - silently losing real asks contradicts the plan's coverage-honesty contract ("a missing, silent, or changed store always appears as a coverage line").

## Suspected root area

The plan's Task 6 criterion enumerates two `user`-record shapes (string; `tool_result` list); the live store has a third. The adapter implements exactly the enumerated shapes; nothing forces the unenumerated shape into either arm.
