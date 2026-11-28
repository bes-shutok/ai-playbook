---
worth: yes
reason: the widened per-entry OSError catch reports environmental failures (a permission-locked transcript, a vanished entry, a stat failure, a directory named rollout-*.jsonl, a locked-store OperationalError) under the phrase "N sessions skipped on unrecognized shape", so the operator chases adapter drift / the data map when the real cause is file permissions or a locked store
where: agents/skills/session-rem/scripts/session_digest.py (the per-entry catches ~:679/:874 feeding StoreOutcome.line(), and the zcode per-session catch ~:471)
added: 2026-11-28
seen: 1
plan: docs/history/plans/2026-11-25-session-rem-skill.md
level: cause
---
# Backlog: environmental store failures render under the unrecognized-shape skip phrase

- **Skill/step:** the session digest reader `agents/skills/session-rem/scripts/session_digest.py`, the widened per-entry catches (the codex catch at about line 679 and the claude catch at about line 874 feeding `StoreOutcome.line()`, and the zcode per-session catch at about line 471); deferred from the r2 fold as risk R2-RISK-3

## Observed versus expected

Observed (2026-11-28, r2 risk lens): environmental failures inside one session's entry, a permission-locked transcript, a vanished entry, a stat failure, a directory named `rollout-*.jsonl`, or a locked-store `OperationalError`, all count into `skipped` and render under the phrase "N sessions skipped on unrecognized shape".

Expected (deferred cause-honesty refinement): a third phrase or counter, for example "N sessions not readable", so the operator reaches for file permissions or a locked store instead of chasing adapter drift in the data map.

## Suspected root area

Deliberate, pinned behavior deferred from r2 (the fail-open pins assert the shape phrase for a chmod-000 transcript and a stray directory); not worth reopening the r2 fold. The refinement touches `StoreOutcome.line()` and the three adapters' per-entry catch arms.
