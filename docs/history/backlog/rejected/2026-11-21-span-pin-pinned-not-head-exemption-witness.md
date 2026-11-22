---
worth: no
reason: declined 2026-11-23 (stale): done_sweep_gates_lib.py deleted in e7abdec40
where: scripts/done_sweep_gates_lib.py
added: 2026-11-21
---
# Backlog: span pin's pinned-but-not-HEAD exemption arm lacks a mutation witness


## Problem

The archive-ceremony span pin's rebase-adjustment exemption (`pinned_head_equal` at `scripts/done_sweep_gates_lib.py`, gated `if manifest_pinned:`) covers two tested cells: unpinned ambient (the feature-only correction note fires) and pinned HEAD-equal (note suppressed). The third live combination - a pinned base that does NOT equal sweep-time HEAD, where the exemption must not fire and the original correction branch runs - is reachable through the pre-existing post-landing report entry, which pins a bound-manifest base that need not equal sweep-time HEAD, but no test witnesses that fall-through.

## Observed vs expected

Observed: the guard's False branch is behavior-identical to ambient by code reading only; a regression that skips the correction for ALL pinned bases would change post-landing report provenance on rebased worktrees with no failing test.
Expected: a third arm in `test_pinned_current_head_base_skips_feature_only_correction` pinning the pre-rewrite feature start and asserting the feature-only correction note still fires, documenting that the exemption is HEAD-equality-scoped.

## Scope arms (fix)

1. The witness needs a feature-branch report-entry fixture (the reason it exceeded the per-task carve-out cap at both the Step 1.2b and Phase 3 rounds).
2. No gate, validator, or refusal-wording change; the exemption's runtime semantics stay unchanged.
