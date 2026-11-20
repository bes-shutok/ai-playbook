# Machinery registry canonical form regrew after the round-trip normalization

- **Cluster:** docs/history/plans/completed/2026-10-31-machinery-registry-canonical-serializer-round-trip.md (same surface and defect class: the registry's canonical serializer form; that plan normalized the file, this row owns the regrowth)
- **Cluster:** docs/history/backlog/2026-10-31-machinery-check-removals-row-presence.md (shared surface: `scripts/machinery_registry.json` and its inventory gate; that row asks the gate to validate removals-row presence, this row owns the canonical-form key-order drift; one registry session can carry both)
- **Status:** open
- **Priority:** medium
- **Driving force:** reliability
- **Class:** fix-class (restore and hold the serializer canonical form; the design choice between re-normalize plus insert convention and a key-order gate is the plan's to make)

## Problem

`scripts/machinery_registry.json` no longer round-trips under its serializer (`scripts/machinery_inventory.py`'s `json.dumps(registry, indent=2, sort_keys=True) + "\n"`): rows from `duty:producer-exec-record-grammar-warning` onward carry unsorted keys at HEAD. Tree-level round-trip probes: the file was canonical at the 2026-10-31 fix state (b0e819cca / 843cc9709, probe OK), the drift returned at the 2026-11-20 executed-plan batch landing (ab972b389, first DIVERGES state after the fix), and it persists through 84b29bb66 (which modified the registry further without restoring round-trip) to HEAD. `machinery_inventory.py --check` does not read key order, so the gate stays green over the drift (lesson #322: shape validators do not see key order).

## Witness

2026-11-20 authoring run against the registry: a whole-file round-trip assert failed (first divergence at the row above); the run fell back to a targeted in-place note edit preserving the on-disk form and recorded the deviation as a plan assumption. Lesson #322 second witness.

## Direction

Re-normalize first (serializer output over current content, nothing else, its own change), then adopt an insert convention that appends rows in the serializer's key order, or extend a shape gate to catch key-order drift; per lesson #322 the normalize-only change must land separately from any semantic edit.
