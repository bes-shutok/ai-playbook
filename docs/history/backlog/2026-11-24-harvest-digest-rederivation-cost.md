---
worth: yes
reason: every session-pattern harvest run re-derives the session-store extraction pipeline from scratch at multimillion-token cost per run
where: agents/skills/maintenance/zcode.md
added: 2026-11-24
seen: 29
level: cause
---
# Backlog: the 24-hour session-pattern harvest re-derives its extraction pipeline every run

- **Skill/step:** the REM harvest flow (the daily 02:00 automation running learn plus investigate over the last 24 hours of sessions; recipe home candidate `agents/skills/maintenance/zcode.md`)

## Observed versus expected

Observed: the same operator ask ("analyze all sessions for the last 24 hours") ran three times in
36 hours (sessions sess_774614b4 on 2026-11-23 02:30, sess_ed8d12bf on 2026-11-23 22:02, and the
2026-11-24 02:00 run), and each run re-discovered the same extraction pipeline from zero: the
transcript store location (`~/.zcode/cli/db/db.sqlite`, about 7.9 GB), the session and part table
shapes, the ordering pitfall (part `sequence` is per-message, so chronological reads must order by
part time), the role join for user inputs, and the friction-vocabulary census. Each run spent
roughly 9 million total tokens and about 70 turns before analysis started (the two completed runs
measured 8.97M and 9.20M tokens from their step-finish records), and each wrote its ad-hoc digest
script to a fresh `/tmp` path that the next run never found. The memory-guard incident row
(`docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md`) already records
how expensive unbounded session-store reads can get when the recipe is improvised.

Expected: the harvest reuses a standing, read-only, memory-guard-wrapped digest entry point and a
one-paragraph recipe (store path, table shapes, ordering rule, census vocabulary), so each run
spends its budget on analysis instead of re-derivation.

## Suggested direction

A plans session authors the small change: one read-only digest script (bounded output, per-session
caps, aggregate census, py_guard-compatible) plus a recipe line in the maintenance overlay naming
the store path, the ordering rule, and the script. Plan-lane entry:
`docs/history/prompts/plan/2026-11-24-harvest-session-digest-recipe.md`.

## Why it keeps happening

Why chain: the harvest ask recurs on a daily cadence by design (the operator's REM answer records
that the daily session is the lesson-collection path for sessions that skip closeout learn;
memory record "REM session-pattern harvest landed feac41b4e 2026-11-23"), the extraction knowledge
lives only in each run's session logs (mechanism), and no durable artifact carries the recipe or
the script, so every run pays the same discovery cost and re-risks the memory-guard class (cause).
