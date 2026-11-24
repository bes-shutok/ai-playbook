---
asked: 2026-11-24
for:
  - docs/history/backlog/2026-11-25-session-rem-skill-harvest-digest.md
  - docs/history/plans/2026-11-25-session-rem-skill.md
answer: "Script approved, packaging redirected (2026-11-25, interactive): the durable digest-script direction of Option 1 is approved, but delivered as a dedicated session-REM skill carrying its own bundled scripts and recipe text instead of a bare recipe paragraph beside the maintenance guide; before the work order is authored the operator asked for a patterns analysis of the cc-thingz repository (github.com/umputun/cc-thingz) to inform that skill's design. The declined 2026-11-24 entry returns from git history as design input. Answered interactively 2026-11-25."
---
# Question: Should the daily session analysis get a permanent digest script and recipe note, at the cost of growing the repository's tooling files?

## Options

1. **Approve the script and the recipe note (recommended).** One read-only digest script is added
   to the repository's tooling folder and a short recipe paragraph joins the maintenance guide, so
   each daily run reads one bounded summary instead of re-deriving the extraction. Why
   recommended: it is the smallest durable fix that removes the per-run discovery cost. Cost: the
   tooling files grow, and the script needs upkeep when the session store's format changes.
2. **Recipe note only, no script.** The maintenance guide documents the store path, the table
   shapes, and the ordering rule, but no script is added. Cost: each run still writes its own
   throwaway script, so roughly half of the discovery cost survives.
3. **No change.** Every daily run keeps re-deriving the extraction from zero. Cost: the
   multimillion-token discovery cost recurs daily, and the unbounded-read risk that already
   produced one operator kill repeats with it.

## What happened

The same operator ask ("analyze all sessions for the last 24 hours") ran three times in 36 hours
(2026-11-23 02:30, 2026-11-23 22:02, and the 2026-11-24 02:00 run). Each run re-discovered the
same extraction pipeline from zero: the session store location (about 7.9 GB), the part-table
ordering pitfall (part sequence is per-message, so chronological reads order by part time), the
role join for user inputs, and the friction-vocabulary census. Each run spent roughly 9 million
total tokens and about 70 turns before analysis started, and each wrote its digest script to a
fresh temp path that the next run never found. The prompt entry
docs/history/prompts/plan/2026-11-24-harvest-session-digest-recipe.md proposed this fix as a plan
carrying a no-new-machinery claim, but the script and the recipe paragraph grow the harness
surfaces, which the repository's lean test counts as growth, so that claim cannot hold without
this approval; the entry was declined on 2026-11-24 and this file replaces it.

## Why it matters

The daily analysis keeps paying the same discovery cost on every run, and improvised reads of a
multi-gigabyte store repeat the unbounded-read risk behind the 2026-11-21 memory-guard incident.
But the durable fix costs permanent tooling upkeep, and tooling growth is the operator's call,
not the agent's.

## What I tried

The recurrence trigger fired (T1: the maintenance overlay surface was seen 32 times in 60 days),
so the cause pass ran: the extraction knowledge lives only in per-run session logs, and no
durable artifact carries the store path, the ordering rule, or the census vocabulary. The lean
test requires a fix whose net non-test line change on harness surfaces is zero or less; every
durable home for the extraction knowledge (a script in the tooling folder, a recipe paragraph in
the maintenance guide) grows those surfaces, so no lean option fixes the cause and ask condition
A1 holds. A lesson-text-only variant was rejected: lesson text cannot carry the executable
extraction, so the next run would still re-write the script.

## Examples

- Option 1: the next daily run invokes the digest script, reads one bounded summary file, and
  starts its analysis in minutes instead of hours.
- Option 2: the next daily run reads the recipe note for the store path and the ordering rule,
  then still writes its own smaller throwaway script before analysis.
- Option 3: the next daily run re-derives everything from zero, exactly as the last three runs
  did.

## Words used

- **digest script**: a small read-only program that reads the session store and prints a bounded
  summary (session list, tool-error census, friction vocabulary) for the daily analysis to
  consume.
- **session store**: the host database holding every session transcript (about 7.9 GB).
- **recipe note**: a short paragraph in the maintenance guide recording the store path, the table
  shapes, the ordering rule, and the script invocation.
- **maintenance guide**: the runtime-specific maintenance instructions beside the maintenance
  skill, agents/skills/maintenance/zcode.md for this runtime.
- **harness surfaces**: the paths the repository's lean test counts as tooling: any file under
  agents/ or scripts/ (test files excluded) and AGENTS.md.
- **lean test**: the repository rule that a self-authored fix adds no machinery and no net
  tooling lines; a fix that cannot pass it goes to the operator as ask condition A1.
- **T1**: the root-cause recurrence trigger; a surface seen 3 or more times in 60 days starts
  the cause pass.
- **A1**: the root-cause ask condition that sends a decision to the operator when no lean option
  fixes the cause.
- **cause pass**: the structured root-cause procedure (history, why table, self-made check,
  options, backward check) that runs when a trigger fires.
- **memory-guard incident**: the 2026-11-21 operator kill of a runaway Python read
  (docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md).
- Pruned for-list members on 2026-11-24 (plan task 3): docs/history/backlog/2026-11-24-harvest-digest-rederivation-cost.md.
