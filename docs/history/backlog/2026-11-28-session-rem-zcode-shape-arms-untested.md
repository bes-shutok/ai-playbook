---
worth: yes
reason: the session digest reader's unrecognized-shape family has about seven concrete arms in the ZCode adapter, but the plan's fail-open criterion names only two, so a regression in the untested arms (an unrecognized part type from a store update, a malformed text or tool part payload, a session-table selection failure whose skip count includes out-of-window rows) could turn shape drift into a fatal error or a mislabeled count
where: agents/skills/session-rem/scripts/session_digest.py
added: 2026-11-28
seen: 1
plan: docs/history/plans/2026-11-25-session-rem-skill.md
level: cause
---
# Backlog: the ZCode adapter's unrecognized-shape arm family is only partially tested (2 of about 7 arms)

- **Skill/step:** the session digest reader `agents/skills/session-rem/scripts/session_digest.py`, the ZCode adapter's fail-open arms (Task 4 of plan `docs/history/plans/2026-11-25-session-rem-skill.md`); finding from the Task 4 intermediate review's testing lens

## Observed versus expected

Observed (2026-11-28, Task 4 intermediate review): the plan's fail-open criterion names two arms (a store missing an expected column; a record that is not JSON) and the tests pin exactly those. The adapter handles more shapes than the criterion names, and the untested ones carry the plan's own unrecognized-shape safety contract ("a store whose records no longer match what its adapter expects ... the window is never reported as empty because of it"): an unrecognized part `type` after a store update (the most likely live drift), malformed `text`/`tool` part payloads, and a session-table selection failure whose returned skip count includes out-of-window rows (an empty store then reports a nonzero skipped count instead of the Gist's `0 sessions in window`).

Expected: each arm the adapter actually implements is pinned by a test so shape drift degrades to the coverage line, never to a crash or a mislabeled count.

## Suspected root area

The plan criterion under-specifies the arm set; the adapter (correctly) implements fail-open more broadly than the criterion names, and nothing forces the extra arms under test.
