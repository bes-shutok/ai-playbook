---
worth: yes
reason: the children[] required-key contract landed 13:40:27Z (1a7a5bfad) and a live session wrote a child entry missing requested_at, quota_status, and resume_count at 16:40:58Z the same day; the strict verifier flagged it report-only under the closed tracking row's class token and the foreign-claim fence bars any repair, so the ledger keeps a malformed record with no sanctioned disposition and the class has now recurred after two landed remedies
where: agents/skills/maintenance/state-file.md (Required child-entry keys), scripts/scheduler_state_verify.py (strict verifier)
added: 2026-12-07
seen: 21
level: mechanism
---
# children[] writer shape drift recurred the same day its tracking row closed

## Observed versus expected

`state-file.md:65` requires fifteen keys per child entry. The class history: row `2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md` and its plan, then plan `2026-12-06-child-writers-still-omit-required-keys-post-schema-pointers.md` (executed `39a3c0b04`) enumerating the keys at every append site in skill text, then the contract consolidation in `1a7a5bfad` (13:40:27Z today). At 16:40:58Z today a live session (children[19], the claim-stall claim) appended an entry omitting `requested_at`, `quota_status`, and `resume_count`; the strict verifier flagged exactly those three at 16:53:03Z, classified under the closed row's token, action report-only-no-repair per the foreign-claim fence. No consumer hard-indexes the three fields (`rg` probe over scripts/ and the maintenance skill files found none), so the defect is tolerated but undisposable: the fence bars foreign repair, no constructor enforces the field list, and no documented residual exists.

Expected: either the write path enforces the field list mechanically, or the contract documents the residual and gives the writer a sanctioned disposition. Today neither holds, and every scheduler-state verify leg after such a write reports a fail the loop cannot act on.

## Why it keeps happening

Each writer composes the entry by hand from skill text, so compliance is manual at every write site; a session holding a pre-landing module copy or composing from memory drifts. Two documentation remedies (append-site key enumeration, contract consolidation) have not held. All sanctioned writers already funnel through the `scheduler_state_write_lock` context manager (`rearm_on_touch.py`, `maintenance_fire_outcomes.py`, and the scheduler-turn Step 6 writes), which is a single existing choke point the remedies never used.

## Operator decision

On 2026-12-08, the operator selected Option 1 in `docs/history/questions/answered/2026-12-08-children-writer-shape-drift-disposition.md`: refuse incomplete writes at the shared ledger write boundary and park the dispatch with a recorded reason. This approves the added machinery under the admission protocol. It supersedes the earlier candidate directions below, including normalizing missing fields inside the lock; do not implement those alternatives.

## Earlier candidate directions (superseded)

(a) Normalize child entries inside the lock: when a write carries a child entry, the lock context fills absent required keys with the schema defaults before the atomic replace. One choke point every writer already uses, including mid-flight stale-copy sessions. It adds a check step to existing machinery, so it needs an operator answer under the admission protocol (in-repo incidents alone never qualify).
(b) A fourth documentation attempt: rejected by the class history, two landed doc-shaped remedies did not hold.
(c) A standalone helper script writers must call: rejected as worse-shaped than (a), same admission bar, new surface.
(d) Fail-closed verify blocking the turn on shape drift: rejected, a new blocker over a defect no consumer trips on.
