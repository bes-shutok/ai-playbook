# Backlog: consolidate repeated Codex quota-wake test fixture setup

- **Filed:** 2026-11-21, execute-plan Phase 3 code review r3
- **Status:** open
- **Priority:** low
- **Origin class:** self-serving
- **Class:** fix-class
- **Driving force:** simplicity

## Problem

Several quota-wake scheduler tests reconstruct the same temporary repository, fake Codex command, Codex home, UTC scheduler, and default callbacks. The repeated setup makes it harder to maintain consistent defaults across the scenario suite, but no current behavior failure was found.

## Evidence

- `scripts/test_maintenance_codex_quota_wake.py`, scheduler scenarios around lines 220, 263, 327, 394, and 460.
- `.ai-playbook/reviews/2026-11-21-maintenance-continuous-through-queue-or-quota-code-review-r3.md`, F1 (`simplification#shrink`).

## Suggested fix

Extract a small shared fixture builder that owns the common temporary paths and scheduler defaults, while each scenario supplies only its clock and callback seams. Keep the existing assertion behavior unchanged.

## Why not fixed now

This is a formal-hardening simplification with no witnessed behavior failure. The current plan covers continuous scheduling behavior and its race handling, not fixture consolidation. The repository profile defers `formal-hardening` findings by default (`.ai-playbook/facts.md`); keep the follow-up open for later maintenance.

## Dedup probe

Searched open backlog filenames and Problem text for `fixture consolidation`, `repeated test setup`, `quota-wake test`, and `scheduler fixture`. The nearby Codex quota-wake origin row covers scheduling behavior, and the docs-branch symlink fixture row covers a different test path; neither covers repeated fixture wiring. No merge target found.

## Capture review

- Triage class: formal; the finding proposes maintainability cleanup without a witnessed failure or correctness defect.
- Source: `.ai-playbook/reviews/2026-11-21-maintenance-continuous-through-queue-or-quota-code-review-r3.md`, r3 F1.
- Capture hygiene: scan not applicable (private owning repository).
