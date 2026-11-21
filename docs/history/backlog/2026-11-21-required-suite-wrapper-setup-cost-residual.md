# Backlog: land the two proven wrapper fixture-setup swaps the archived task's body-range invariant barred

- **Filed:** 2026-11-21, operator direction in the covered-backlogs review session over the required-test-suite residual notes ("create backlogs and investigate")
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class (two one-line fixture swaps in one test source)
- **Origin class:** investigation follow-up (the covering plan's Task 3 disposition residual)
- **Cluster:** docs/history/backlog/2026-11-09-required-test-suite-five-minute-residual.md (the covered origin residual; context, not an open sibling)

## Problem

The executed covering plan's Task 3 moved 40 of 51 baseline tests off the repeated full-runner setup subprocess and measured the focused path about 20% faster, but left `DoneRunDirtCorrectionSetTest`'s two helpers unreduced: `binding_mutation_fixture` (scripts/test_done_run_wrapper.py:7272) and `authorized_blob_fixture` (:7327). Both helpers sit between test methods, so the task's discriminating invariant - zero changed hunks inside any `def test_` body range, the range running from each `def test_` line through the last non-blank line before the next boundary - covers their lines, and the proven one-line swaps (full-runner setup subprocess replaced by the shared seed boundary, the same shape Task 3 landed elsewhere in the same file) would have failed that check. The invariant lives only in the archived plan's task text; there is no live home to amend. The residual saving is about 1.3 seconds across three tests, and the runtime thresholds remain retired, so this is efficiency-only work with no acceptance gate behind it.

## Suggested direction

Ad-hoc: swap both helpers' full-runner setup subprocess for the shared seed boundary with every test body byte-identical; state the discriminating check under a body range terminating at any method-level `def` (helper defs between test methods leave the range); verify per-class pass counts unchanged and the wrapper ID-set preservation pin (150 IDs) still green. No invariant text, gate, or other file changes.

## Dedup probe

Searched open rows and both rolling logs for setup cost, body range, and the two helper names: no open row or entry owns the swaps; the covering plan's Task 3 disposition records them as unreduced-with-reasons, not as a routed row.
