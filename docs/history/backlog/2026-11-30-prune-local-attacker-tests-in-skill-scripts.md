---
worth: yes
reason: high urgency; largest cluster of local malicious-attack and TOCTOU symlink-swap tests contradicting the pet-project threat model (section 64)
where: scripts/test_docs_branch_sync.py
added: 2026-11-30
seen: 2
level: cause
---
# Backlog: prune local malicious-attack tests across skill scripts

## Urgency

High (priority 1 of the pin-pruning queue in this repository): removes the largest concentration of local-attacker and TOCTOU symlink-swap tests that violate the personal and pet single-user threat model (`projects/.ai-playbook/agent_workflow_guidelines.md` section 64) while preserving honest-session concurrency, crash safety, and accidental-damage guardrails.

## Observed versus expected

Observed: several skill-script test suites and helpers defend against a malicious same-user local attacker performing mid-run symlink swaps, chained path escapes, local path-disclosure probes, and forged CLI arguments:

- `scripts/test_docs_branch_sync.py` (lines 752-1450, 11 tests): Windows absolute and backslash escape targets on macOS, chained local/branch symlink escapes, intermediate symlink plus parent traversal, mid-sync/mid-restore TOCTOU symlink-swap races (`test_sync_refuses_candidate_swapped_to_escaping_symlink_without_ref_change`, `test_sync_refuses_allowed_root_swapped_to_symlink_before_snapshot`, `test_restore_refuses_parent_swapped_to_symlink_without_writing_outside`).
- `scripts/test_scheduler_state_lock.py` (lines 37-52): `test_symlink_lock_path_is_refused_without_changing_target` (local `O_NOFOLLOW` symlink-attack test; honest multi-process `flock` contention at lines 54-79 stays).
- `scripts/test_codex_model_guard_probe.py` (lines 253-295): `test_symlink_loop_paths_fail_closed_without_disclosure` (local path non-disclosure framing that reduces single-user debuggability).
- `scripts/test_quota_window_probe.py` (lines 1563-1588): `test_write_flag_plan_value_cannot_inject_flag_keys` (adversarial forged `--plan` framing; 1-line newline strip is enough as fool-proof sanitation).
- `scripts/test_deploy_runtime_helpers.py` (lines 667-685): `test_symlink_aimed_outside_canonical_is_not_canonical_and_decoy_never_runs` (adversarial decoy-execution framing).
- `scripts/test_release_skill_selftest.py` (lines 1994-2005): `test_draft_symlink_survives_cleanup` (local-attacker planted temp symlink).

Expected: keep only rule enforcements and fool-proof checks (honest-session `flock` and CAS safety, simple accidental outside-root containment check, tilde expansion, memory-guard OOM pins, tracked-tree refusal) and remove TOCTOU symlink-swap and local-malicious-attacker test/code overhead.

## Why it keeps happening

why chain: `agents/skills/review-agents/security.md` previously lacked a single-user and pet-project boundary, so review rounds staged multi-tenant local-attacker findings against personal CLI scripts and tests pinned every adversarial scenario; updating `security.md` and section 64 closes the source, and this row removes the accumulated legacy suites.

## Evidence

- Source: 2026-11-30 cross-repo pins audit; surface seen count via `cause_check.py seen --repo .` = 2 (`scripts/test_docs_branch_sync.py`, `scripts/test_scheduler_state_lock.py`, `scripts/test_deploy_runtime_helpers.py`).
- Capture hygiene: scan not applicable (private owning repository).
