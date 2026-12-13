---
worth: yes
reason: the code review of the runtime-specific locators branch deferred these findings to a follow-up; they change ledger identity, adapter structure, test coverage, and hardening, so each needs its own plan
where: scripts/maintenance_fire_outcomes.py, scripts/execute_plan_runtime.py, agents/skills/maintenance/scripts/friction_audit_quant.py, scripts/test_maintenance_fire_outcomes.py, scripts/test_runtime_source_mixed_host.py
added: 2026-12-14
seen: 0
level: fix
---

# Review findings deferred from the runtime-specific locators branch

Source: the code review staged for branch `exec/runtime-specific-locators-in-shared-maintenance-t1`. The record is the untracked file `.ai-playbook/reviews/2026-12-14-runtime-specific-locators-code-review-r1.md` in that branch's worktree. Re-run a review before picking any item up, because the record is not tracked.

## Items

- **F1 and F6, ledger identity and injected ledger:** the fire-ledger reader does not check which runtime wrote a ledger, and the ledger path can be injected without a compatibility check.
- **F7, adapter module:** the adapter selection logic is split across several scripts; consolidating it into one module was deferred.
- **F10 and F11, test gaps:** two coverage gaps in the mixed-host tests were recorded and not added.
- **F18 to F21, test coverage:** four more test coverage gaps in the ledger and strand paths.
- **F22 to F24, hardening:** three hardening items. F24 was present before this change.

## Why not fixed now

Each item changes behavior or structure beyond the source-selection change, so each needs a plan with its own review.
