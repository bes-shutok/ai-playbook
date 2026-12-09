---
worth: yes
reason: two same-day exec runs asserted the children keep-cap before appending and skipped the post-write count, leaving 21 entries recorded with the verifier failing keep-caps, so lesson 216's assert-after rule keeps re-biting at the natural assert placement and the recurrence route asks for a writer-side post-append count guard candidate on the state-write helper surface
where: scripts/scheduler_state_lock.py consumers (in-session children[] claim and outcome writes)
added: 2026-12-09
seen: 2
level: cause
---
# Two same-day keep-cap pre-append asserts ask for a post-write count guard

## Observed versus expected

Observed: two exec runs in one session each wrote an in-session children[] claim whose guard asserted the cap before the append (length at most 20 pre-append), then appended, leaving 21 recorded entries; scheduler_state_verify failed keep-caps after each write, and the remedy each time was the locked trim of the oldest entry after asserting it terminal. Expected: lesson 216's rule (re-read and assert the count after the atomic replace) runs at every append, and the assert placement is part of the write's success condition, not an optional extra.

## Why it keeps happening

The pre-write assert reads like a cap check and sits next to the duplicate-claim guard, so the writer pattern feels complete; the cap violation only exists after the append, which the pre-write assert never observes. A mechanical candidate: the state-write helper (or its docstring contract) could require a post-write count assert for capped fields, or the verifier failure could name the offending write site. Machinery admission bars a new gate on this repo's incidents alone, so the row records the recurrence (four cumulative witnesses across 2026-10-24 and 2026-12-09 counting the original two) as fix pressure pending an external witness or an operator answer.
