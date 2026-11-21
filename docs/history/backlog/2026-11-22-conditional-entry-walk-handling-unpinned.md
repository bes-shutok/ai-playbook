# Backlog: conditional prompt-log entries resolve four different ways across night walks because the walk contract does not pin their handling

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class
- **Origin class:** witnessed divergence (five walks, one conditional entry, four resolutions)
- **Skill/step:** the maintenance walk's rolling-log selection step (`agents/skills/maintenance/SKILL.md`; the Rolling prompt log duties' EXEC/PLAN pick text)

## Observed versus expected

Observed: across the window's night walks (2026-11-22 00:35/01:00/01:30 slots), the same conditional entry - the sequential-trace harness entry whose no-driver arm says not to author ahead of a consumer - resolved four different ways: one walk parked it dormant recording nothing; one walk discharged the conditional check with a fresh no-driver re-confirm (landing aa8d3c463 plus a witness row, after the first discharging session died mid-discharge and its lost work was redone by the successor); two walks stopped with zero picks citing it; one walk continued past it and authored the next entry. A later walk correctly refused a byte-identical second re-confirm because the landed HEAD already carried it. Twin carriers on the same slot accordingly produced divergent outcomes (one stopped at zero, one authored). Expected: one canonical clause in the walk contract so every walk resolves a conditional entry the same way.

## Mechanism

The walk contract says take the first available entry but is silent on what "available" means for an entry whose own prompt's condition evaluates to absent, so each walk re-derives a resolution under time pressure, and twin walks diverge - costing one lost discharge (redone 3.5 hours later) and divergent twin outcomes in a single night.

## Expected

A conditional entry whose recorded trigger is absent at HEAD counts as resolved for the walk: it never blocks selection of later entries and never authors. A walk discharges the recorded trigger check only when HEAD's evidence does not already carry it (a byte-identical re-confirm is refused), recording the discharge under the existing receipt vocabulary. The value judgment is real - the 00:42 discharge carried fresh evidence - so the clause pins when discharge is legitimate instead of banning it.

## Suggested correction

One clause in the walk's selection step naming the resolved-skip rule and the byte-identical discharge refusal, placed beside the existing first-available-entry text.

## Evidence

- The five-walk divergence and the lost-then-redone discharge, from the window's night-walk mining (2026-11-22 00:35-01:38Z), including the landing pair aa8d3c463/748c5b8a6 and the later walk's byte-identical skip citing landed HEAD.
- The entry's own conditional text (`docs/history/backlog/PLAN-PROMPTS.md`, sequential-trace harness entry: "stays queued as conditional and re-activates only when such a driver exists").

## Rejected alternatives

- Leave resolution to per-walk judgment: rejected - five walks produced four resolutions and one lost discharge in one night; the divergence is the defect (evidence basis: this row's Observed section).
- Forbid discharges entirely (conditional entries are never actioned): rejected - the witnessed discharge carried fresh re-confirmation evidence into the durable record and the byte-identical skip shows the discrimination works when pinned; a ban would freeze the trigger record (evidence basis: aa8d3c463 plus the later walk's refusal).
- Add an entry-state field marking conditional entries: rejected - no schema change is needed; the entry text already carries the condition, and a field adds drift surface (evidence basis: the freeze rule's existing vocabulary usage in the log preamble).
