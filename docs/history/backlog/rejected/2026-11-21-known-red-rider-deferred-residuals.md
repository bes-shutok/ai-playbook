---
worth: no
reason: declined 2026-11-23 (stale): machinery_inventory.py, registry and land_squash rider deleted in e7abdec40
where: scripts/machinery_inventory.py
added: 2026-11-21
---
# Backlog: known-red rider deferred residuals (deletion-only landings miss the section intersection; the rider's render span extends the held landing lock)

- **Skill/step:** `scripts/machinery_inventory.py` (`--refresh-sections` mode, Task 1 of the covering plan); `scripts/land_squash.sh` (landing-tail advisory rider, Task 2); `scripts/machinery_registry.json` (baseline mechanism admission line)

## Observed versus expected

Observed (panel-verified, ledgered at the covering plan's r1): (F3) the rider's changed-path set is computed against the current tree, so a landing whose intersection is deletion-only (a controlling input path deleted) misses the section and leaves it stale, re-opening the hand re-derivation cost for that landing class; (F5) the rider's producer render runs inside the held swap critical section, so its runtime extends the span queued landings wait behind, and the registry admission line prices the render but not the queue-wait extension. Expected: the intersection covers every changed-path class including deletions, and the admission line states the lock-span extension explicitly so bounded-wait expiry risk is priced where it is consumed.

## Suggested direction

At execution of the covering plan: (1) derive the rider's diff path set from name-status output (include deleted paths) in Task 1's mapping so deletion-only intersections refresh the touched section; (2) add one admission-line sentence naming the render-span extension and its bound (one render per touching landing inside the critical section), and if queued-landing bounded-wait expiries are witnessed in the wild, narrow the rider to a post-OUTCOME tail where the outcome contract allows.

## Machinery admission

No new gate; both residuals are scope completions of the covering plan's already-admitted warning-only rider (review date 2027-02-20 on the registry row covers the class).
