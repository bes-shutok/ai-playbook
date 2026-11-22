---
worth: no
reason: declined 2026-11-23 (stale): Row's own evidence: retirement pass executed 2026-11-16, 486 records retired; request resolved
where: docs/maintenance/recurring-tasks/memory-index-audit.md
added: 2026-11-13
---
# Backlog: the landed retirement pass has never fired while the memory index reads eleven times over its trigger (operator-decision request via the audit lane)

- **Surface:** the memory-index-audit lane file (`docs/maintenance/recurring-tasks/memory-index-audit.md`, the Retirement pass member) and the memory-write convention home (`agents/skills/maintenance/zcode.md`)
- **Investigate disposition:** entry emission skipped; the verdict rests on a recorded instrument, the audit lane's Filing rule (an operator-gated lane run with a dry-run gate, never a dispatch entry)

## Observed versus expected

**Observed:** (measured 2026-11-13 ~02:05 WET): the memory index reads 883 lines and about 227 KB; the retirement pass member's trigger is a measured byte count above the 20,000-byte proxy target, and the whole-load witness truncates at load (the warning fires in every session; older tail records fall out of loaded context). The pass member has not run since its landing run, and the index grows by roughly 25 to 30 records per day, so the trigger has been standing red for days with no lane cadence firing it. A pass that exists but never runs does not bound the growth the consolidation chartered.

**Expected:** per the lane's Filing rule this row requests the operator approve a retirement pass run inside a lane-quiet window (the pass retires terminal records only under its standing rule; the dry-run gate requires per-row operator approval before any store mutation; live markers, pending re-arms, and in-doubt entries stay untouched). The row also states the open question for the authoring lane: whether the lane cadence needs a wiring change so a standing-red trigger actually fires, since the arm's design already landed.

## Reproduction evidence (trimmed)

- Executed 2026-11-16 ~11:55 WET by the dispatched audit-lane run: the standing Retirement pass member fired on its trigger (255,134 B) and retired 486 terminal records (364 with git-verified landing homes, 122 time-superseded one-shot scheduling records; no live marker, feedback line, or in-doubt entry touched); index now 122,454 B / 503 lines, still over the 20,000 B target, so the second-window request below stays live. Discrepancy for the operator: this row reads a dry-run gate onto the pass, while the pass member's own text carries none (the dry-run gate lives in the operator-approved consolidation run's prune arm); the full pre-image is digest-verified at the store's dated backup sibling and one command restores it if the operator rules the pass unauthorized.
- Measured 883 lines / 227,024 bytes at 2026-11-13 ~02:05 WET; the truncation warning present in every session's injected context across the witnessed window; the 20,000-byte trigger and the pass member verified in the lane file before filing.
- Re-measured 2026-11-14 ~02:05 WET (second harvest pass): 917 lines / ~227 KB; the window's fired one-shot armed lines (the previous afternoon's author carriers scheduled 20:43 and 22:00) still read `scheduled not executed` with no fire-outcome corrections appended; the pass remains unfired.
- Re-measured 2026-11-22 ~22:30 WET (24-hour session-pattern harvest, dated evidence line per the Filing rule): 745 lines / 191,114 bytes, still 9.5x over the 20,000 B target; the injected-context truncation warning cut a fresh session's load at line 91 of 745, so roughly six of every seven index lines stay invisible to the sessions the coordination records target. Growth since the 2026-11-16 pass (503 lines) runs about 40 lines per day, above the charter's roughly 46-lines-per-day retirement assumption's residual tolerance; the second-window request and the cadence-wiring question both stay live.

- Re-measured 2026-11-23 ~02:45 WET (24-hour session-pattern harvest, dated evidence line per the Filing rule): 749 lines / 192,257 bytes, still over the 20,000-byte target; the injected-context truncation warning again cut a fresh session's load at line 91 of 749. New write-side evidence from the same window: read-modify-write editor refusals hit the index 16 times across 10 automation sessions in 24 hours (first-touch "not read yet" and concurrent-writer "modified since read" staleness), the race lesson (#195) mechanism recurring at fleet cadence; the append-first convention stays advisory with no mechanical append primitive on the index surface.

## Environment context

The lane file and convention are in this repository; the index itself lives in the runtime memory store outside this repository (referenced here by role, never by machine-specific path).

## Why not fixed now

Store mutation is operator-gated by the pass's own dry-run gate, and the cadence-wiring question is an authoring-lane design choice; both exceed this harvest run's authority.
