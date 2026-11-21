# Backlog: pin the second candidate-expiry cutoff in Codex quota-wake tests

- **Filed:** 2026-11-21, execute-plan Phase 3 code review r3
- **Status:** open
- **Priority:** low
- **Origin class:** self-serving
- **Class:** fence-class
- **Driving force:** testability

## Problem

The Codex quota-wake suite covers recovery when the first launchd candidate expires, but does not directly exercise expiry of the one permitted replacement candidate. The current scheduler rejects after that second expiry; a later regression to the bound could recursively retry instead of refusing safely.

## Evidence

- `scripts/execute_plan_resume_watcher.py`, `CodexQuotaWakeScheduler.schedule` bounded candidate reselection guard.
- `scripts/test_maintenance_codex_quota_wake.py`, candidate-expiry and spent-pair scenarios around lines 327–460.
- `.ai-playbook/reviews/2026-11-21-maintenance-continuous-through-queue-or-quota-code-review-r3.md`, F2 (`testing#coverage-gap`).

## Suggested fix

Add a direct scheduler test whose injected clock advances beyond both the original and replacement candidates. Assert that the second expiry returns unscheduled, does not bootstrap an additional candidate, removes stale artifacts, and preserves any spent carrier pair and receipt.

## Why not fixed now

This is a formal-hardening test gap: current code has the bounded refusal, and no failure was observed. The plan's race fixes already have focused regressions; the profile defers additional hypothetical-input hardening by default (`.ai-playbook/facts.md`).

## Dedup probe

Searched open backlog filenames and Problem text for `second candidate`, `bounded reselection`, `candidate expiry`, and `quota-wake test`. The existing Codex quota-wake origin row covers reset timing and the current plan adds first-candidate recovery; neither records the missing second-expiry witness. No merge target found.

## Capture review

- Triage class: formal; the finding asks for an additional witness for a hypothetical future regression, with the current bound functioning.
- Source: `.ai-playbook/reviews/2026-11-21-maintenance-continuous-through-queue-or-quota-code-review-r3.md`, r3 F2.
- Capture hygiene: scan not applicable (private owning repository).
