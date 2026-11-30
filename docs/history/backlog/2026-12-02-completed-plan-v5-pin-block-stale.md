---
worth: yes
reason: a landed plan's own grep-based validation block rots silently when later refactors move its target content into sibling modules, so the record's check can no longer certify the text it names
where: docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md
added: 2026-12-02
seen: 0
level: cause
---
# Backlog: the completed intermediate-task-reviews plan's V5 check block is stale

Two execution runs (2026-12-01/02) re-ran the block fresh: 9 of 15 pins are absent against the current `agents/skills/execute-plan/implementation-loop.md` bytes and were already absent at the runs' bases, because the pinned content was refactored into sibling module files after the plan landed. Only the round-cap wording pin survives. The stale block still reads as a certification a future run could cite. Fix shape: update the block's pins to the sibling-module homes, or annotate the block as superseded by the owning modules' current gates.

## Why it keeps happening

Symptom: 9 of 15 pins fail when re-run against the current module bytes. Mechanism: the block pinned the pre-split monolith's text while later refactors moved sections into sibling modules. Cause: landed validation blocks were not re-anchored when refactors relocated their targets (lesson 560).
