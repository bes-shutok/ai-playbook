---
worth: yes
reason: a reproducible invalid lock-root configuration still returns indeterminate after reaching the wait path, and the docs sync defaults to a 300-second timeout
where: scripts/done-lock.sh (try_acquire, lock-root validation)
added: 2026-12-12
seen: 1
level: symptom
---
# Non-directory merge-lock root returns an ambiguous wait result

## Observed versus expected

Observed during the 2026-12-12 risk review: when `MERGE_LOCK_ROOT` points to an executable, writable regular file, `merge-wait-acquire --max-wait 0` returns exit 2 with `OUTCOME: indeterminate`. The existing merge-root guard checks `-w` and `-x`, which both pass for this file, although the path cannot contain a lock directory. The docs-branch runner uses a 300-second default wait.

Expected: reject a non-directory merge-lock root with a clear `tool_error` before entering the wait path.

## Evidence

The risk worker reproduced this with a temporary file as `MERGE_LOCK_ROOT` against commit `62a6eced0aa9aa1370444650ef89a7691fcf0b83`. This pre-existing path-type issue was not changed or relied on by the sandbox permission-check plan; it is recorded separately as follow-up.

## Candidate repair

Extend merge-mode lock-root validation to require a directory and add a focused regression fixture that verifies the exit status, outcome, and absence of wait diagnostics. Preserve existing behavior for valid directory roots, held locks, and done-lock acquisition.
