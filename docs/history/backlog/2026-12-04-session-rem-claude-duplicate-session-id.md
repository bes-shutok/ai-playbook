---
worth: yes
reason: three cards for one Claude Code session ID count overlapping tool failures more than once, while the cards contain different endings worth preserving
where: agents/skills/session-rem/scripts/session_digest.py
added: 2026-12-04
seen: 9
level: cause
---
# Count overlapping Claude Code transcripts without losing their endings

## Observed versus expected

The session-rem daily pass expects one session record per session. In
`.ai-playbook/metrics/session-rem/2026-12-04/`, for the window
`2026-12-03T21:26:28Z` to `2026-12-04T21:26:28Z`, Claude Code ID
`178daad9-c1c6-40d8-9a2b-0b7732a4a87e` appears three times. The three
records have identical opening messages, three different end times, and
63 distinct tool failure entries present in all three. Coverage reports
three listed Claude Code sessions. The friction tally adds the repeated
entries from each card.

Source: session-rem daily digest and records for the window above.
Capture hygiene: scan-public-hygiene --files pass.

## Why it keeps happening

The adapter lists a record for each matching transcript file. It does
not reconcile records with the same session ID. The coverage and
friction tally then count those records and failures as separate.

## Candidate directions

Keep the different endings visible and count the shared session and
failure evidence once. Selecting only the latest record would be simpler
but would omit earlier endings. The investigation records the choice in
[the operator question](../questions/2026-12-04-session-rem-claude-duplicate-session-id.md).
