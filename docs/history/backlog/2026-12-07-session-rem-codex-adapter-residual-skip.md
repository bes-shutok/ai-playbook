---
worth: yes
reason: the restored Codex adapter (landing b3b020686, 2026-12-05) ended the all-sessions-skipped state, yet one Codex session is skipped again on unrecognized shape in each of the two windows after the fix, and the coverage line carries a bare count with no session identifier or deviating field, so the residual record kind cannot be identified inside the reader's own gates
where: agents/skills/session-rem/scripts/session_digest.py (Codex adapter recognition set and the coverage line it emits)
added: 2026-12-07
seen: 2
level: cause
---
# One Codex session still skips on unrecognized shape after the adapter fix

## Observed versus expected

Observed: the 2026-12-05 row recorded every readable Codex session skipped as an unrecognized shape; the adapter fix landed 2026-12-05 (b3b020686, adapter plus tests, the row deleted on landing) and the early 2026-12-06 window listed Codex sessions with no shape skip. The two windows after the fix each combine listed sessions with exactly one skipped session on the same ground: the 2026-12-06T221058Z day folder lists 4 Codex sessions, the 2026-12-07T020102Z day folder lists 2, and both coverage lines carry one unrecognized-shape skip naming neither the session identifier nor the changed field. The reader's fixture suite passes (226 tests on 2026-12-07, run under the memory guard), so the residual kind exists only in the real store, which fixtures cannot see.

Inferred (this pass): one Codex record kind remains outside the adapter's recognized set, either a kind the fix did not cover or a shape that drifted after 2026-12-05; which one cannot be established here, because naming it requires a raw-store read the skill's hard gates forbid.

Expected: the coverage line names what it skips (the session identifier and the first mismatching field or record kind), so the next diagnosis runs inside the reader's gates; the adapter then recognizes the kind, or the shape owner confirms the drift. A count-only line turns a one-field diagnosis into a lead that cannot be followed.
