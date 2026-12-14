```toml
id = "session-rem"
cadence_days = 1
kind = "audit"
```

# Recurring task: session-rem lane

Run this task from the primary checkout. The registry consult owns due-read and dispatch; this file is the run procedure of record. Follow the [session-rem skill's Daily remember pass](../../../agents/skills/session-rem/SKILL.md#daily-remember-pass), which remains the single home for the analysis procedure. The task files sessions since the last run and catches up unfiled day folders before reading new windows.

## Terms

| Term | Meaning |
|------|---------|
| Registry consult | The scheduler's existing read of this task's due state and dispatch eligibility. |
| `next_due` | The completion time plus one day, when this task becomes due again. |
| Watermark | Session-reader progress, stored separately from the task's scheduler record. |

## Run

Open the session-rem skill and follow its Daily remember pass. The reader writes digest folders outside the tracked tree. The pass files patterns through the learn and investigate skills; findings about another project follow learn's placement rules. Any backlog rows or investigation entries use those skills' own placement and commit rules. Keep this primary checkout clean when the run finishes.

Skills: session-rem, learn, investigate.

## State record

On successful completion, use the task record's existing read-modify-write state and atomically replace `.ai-playbook/maintenance/session-rem.json` with `last_run_at`, `next_due` (completion plus one day), and the day folders filed. Record only folder paths and scheduler status here; the reader owns per-source progress.

## Failure arm and caps

If any source is held, record a held run even when other sources advance. Name the affected sources and full report paths. A failed or held run uses the same read-modify-write state and atomic replacement to record `last_result` naming the held window or unfiled folders and increment `consecutive_failures`; the registry consult advances its owned `next_due` by one day. A completed run resets `consecutive_failures`. Use at most 2 sub-agents; record a token budget by the first completed run; prefer idle or off-peak dispatch. If the idle leg refuses, the registry consult retains this task for a later turn; it never holds work lanes.
