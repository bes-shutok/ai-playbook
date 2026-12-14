---
worth: maybe
reason: scripts/py_guard.sh refused the friction-reader run in two consecutive daily passes with "could not confirm a fresh process group" and the identical retry passed each time; the cost is one retry per pass and the cause is not reproduced, so it stays below the bar for a plan until a cause shows
where: scripts/py_guard.sh wait loop (about 2 seconds for the child to show its own process group), agents/skills/session-rem/SKILL.md hard gate on guarded readers
added: 2026-12-13
seen: 2
level: symptom
---
# py_guard refused once to confirm a fresh process group, and the retry passed

## Observed versus expected

Observed: in a daily session-rem pass, the digest reader ran guarded and passed. The friction reader started right after and exited with "py_guard: could not confirm a fresh process group for the child; refusing to run unguarded". The same command repeated once, unchanged, ran guarded and finished. The run was inside the command sandbox, and the two readers ran back to back.

Expected: the guard either confirms the group reliably or its refusal text says whether a retry is the right response, since the hard gate forbids running the reader bare.

## Evidence

The wait loop polls `ps -o pgid=` for the child up to 100 times at 0.02 seconds and refuses when the child is alive and the group is not confirmed. Inferred (not verified): a slow start under load, or the sandbox limiting what `ps` reports about the child, can exhaust that window. No timing was measured.

## Why it keeps happening

Unknown. One occurrence, no reproduction. The fail-closed choice is correct; the open question is whether the window is too short and whether callers should retry once.

## Witness 2026-12-14 (second daily pass)

The next daily pass (day folder `2026-12-14T195614Z`) repeated it. The digest reader ran guarded and passed. The friction reader, started right after it in the same sandbox, refused with the same text, and the identical retry ran guarded and finished. Observed: two refusals in two passes, both on the second guarded reader, both cleared by one unchanged retry. Inferred (not verified): the failure follows the second back-to-back guarded start, not the reader. A direct probe in the same sandbox ran the guard 20 times back to back on a trivial Python command: 20 passed, 0 refused. So a slow wrapper start does not explain it by itself; the two refusals both came on the friction reader, started right after the digest reader. Next step if this recurs: time the child's first `ps` confirmation inside the friction-reader start, not on a trivial command.

## Candidate repair

Reproduce under the sandbox with the two readers run back to back, record the child start time, and then either lengthen the window or add a one-line retry note to the callers. Close the row as rejected if it does not reproduce.
