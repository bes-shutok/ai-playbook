# Plan: Prune local attacker tests in skill scripts

Backlog origin: docs/history/backlog/2026-11-30-prune-local-attacker-tests-in-skill-scripts.md
Driving force: simplicity + code-quality
Surface: scripts/test_docs_branch_sync.py, scripts/test_quota_window_probe.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: f3894756d, f482c5add
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-30-plan-review-prune-local-attacker-tests-in-skill-scripts-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (6121e2edb)

## Terms

- TOCTOU: time-of-check to time-of-use; an actor changes a path between a safety check and the action the check guards.
- Honest-session check: a guard against accidental damage by a normal run: flock contention, CAS mismatch, mid-run state-change refusals, outside-root writes, tilde expansion.
- Race-window guard: a refusal that fires on any state flip between check and use, whatever the actor; the refined threat model keeps these as fool-proof checks because honest agents run in parallel on shared state.
- Crafted-input pin: a test whose scenario only exists for a deliberately crafted malicious input, with no honest actor producing it.
- flock: the advisory file lock the scheduler state lock uses between concurrent runs.
- CAS: compare-and-swap; a write that lands only when the target still holds the expected bytes.
- Fail-closed: on an error or unreadable path the code refuses and reports instead of guessing.
- py_guard.sh: the memory-guard wrapper every agent-run Python command in this repository uses.
- Paste artifact: extra lines reaching a value through a pasted or multi-line input; the kept newline strip collapses such a value to its first line.

## Why

The review loops once hardened personal single-user scripts against a malicious same-user attacker, and test suites pinned every adversarial scenario. The threat model now rejects that attacker twice over: the pet-project boundary (agents/skills/review-agents/security.md; projects/.ai-playbook/agent_workflow_guidelines.md section 64) landed 2026-11-30, and the operator refined it 2026-12-01: many honest agents run in parallel sharing deployed state, so race-window (TOCTOU-shape) guards and symlink-shape fail-closed pins are kept fool-proof checks. What remains prunable is the narrow crafted-input residue: four Windows-escape and chained-escape pins beyond the kept static containment refusals, and one forged-flag injection test whose only live duty, pinning the newline-strip sanitation, survives in a compact replacement.

## Gist & Examples

TLDR: prunes the four crafted-input escape pins and replaces the forged-flag injection test with a compact newline-strip check, keeping every race-window and fool-proof pin, per the refined pet-project threat model (force: simplicity).

Before: scripts/test_docs_branch_sync.py carries four escape-permutation pins (Windows absolute and backslash escape targets on macOS, chained local and branch symlink escapes, intermediate symlink plus parent traversal) that sit beyond the static single-level containment refusals the kept tests already cover; scripts/test_quota_window_probe.py carries a forged-flag injection test as the only pin of the newline-strip sanitation.

After: the same two suites keep every race-window state-change refusal, lock-path integrity, containment, CAS, and fool-proof pin, drop the four crafted-input pins, and pin the newline strip with a compact check: a plan value carrying an extra line asserts the stripped single-line value on the written flag.

## Outcome

The two edited suites defend exactly what the refined threat model keeps, so crafted-input residue no longer costs maintenance on unrelated edits.

- scripts/test_docs_branch_sync.py loses only the four named crafted-input pins; every race-window and containment test stays.
- scripts/test_quota_window_probe.py replaces the injection-framed test with a compact newline-strip check; the strip stays pinned.
- No machinery is added; no production file changes; net non-test harness lines are zero.
- Gate delta: removes four named test checks and replaces one test with its compact equivalent. Removes no runtime refusal class, hard gate, fence, protocol layer, schema field, or dispatch condition. Added machinery: none. Net machinery: negative (deletion only).
- Follow-up disposition rule: this plan creates no candidate leads. The sibling brittle-prose pruning work stays with its own entry (docs/history/backlog/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md) and its own future plan; it is not this plan's follow-up.

## Assumptions

- assume the refined pet-project threat model is the accepted boundary: the operator runs many honest agents in parallel sharing deployed state, so race-window (TOCTOU-shape) guards and symlink-shape fail-closed pins are fool-proof checks, and only crafted-input residue is prunable; basis: operator refinement 2026-12-01 landed as e85cec473 (reviewed r1 to r3), amending the origin row, the origin entry, section 64, docs/AGENTS.md, and agents/skills/review-agents/security.md.
- assume test line numbers drift; removal targets are the named identities, re-derived by name at execution; basis: identities verified on disk 2026-12-01 at the cited lines.
- assume the replacement test name `test_write_flag_plan_value_extra_line_is_stripped` is this plan's contract for the compact check; basis: the refined origin row requires a compact paste-artifact newline-strip check and none exists today.
- sibling seam adjudicated: the brittle prose-pin entry names six test files disjoint from this plan's two files; no shared seam; basis: file-set comparison 2026-12-01.
- assume T1 is declared yes under the readiness gate's computation; basis: scripts/cause_check.py seen over the Surface paths (2026-12-01, branch base eb087cd3c) reports Seen 3 on scripts/test_docs_branch_sync.py: the fixture plan 2026-11-29 (since completed; completed items still count), its 2026-11-07 origin row, and this item's own re-scoped origin row (the gate excludes this plan file itself; the cause_check --exclude contract would also exclude the item's origin row, giving 2). The earlier docs-branch fixes accreted machinery, and this plan answers the recurrence with the delete option rather than a new pin.
- Decision points requiring a grill: none remain. Receipts: removal set re-scoped to the refined row (operator refinement e85cec473, 2026-12-01, affected sections: Tasks, Validation Commands); replace-not-remove for the injection test (refined origin row 2026-12-01, affected sections: Task 2); prose-pin bundling rejected, separate plan (origin entry rejected alternatives 2026-11-30, affected sections: Outcome).

## Standing constraints

- Every agent-run Python command runs under scripts/py_guard.sh (repository runtime safety rule).
- Suite scope is focused-never-full (.ai-playbook/facts.md test_suite_policy): run only the touched suites; never the full inventory.
- No production file changes: this plan edits only the two test files named in Review Scope.
- All tests not named by Task 1 or Task 2 are frozen: a review finding that asks to remove or rewrite any other test is out of scope for this plan. The four verification-only suites (scripts/test_scheduler_state_lock.py, scripts/test_codex_model_guard_probe.py, scripts/test_deploy_runtime_helpers.py, scripts/test_release_skill_selftest.py) must stay byte-unchanged relative to the recorded base.
- Before the first task commit, record the run's base sha (`git rev-parse HEAD`); every scope check in Evaluation Criteria and Validation Commands reads that recorded base (`RECORDED_BASE`), never a pin written in this plan.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the two edited suites pass their focused pytest runs after the changes; every kept check stays green.
- scope: only the named identities change; the committed scripts/ diff file set equals this plan's two Files paths (the landing riders are the sanctioned extras: the plan file itself, the authoring entry deletion, and the origin row edit, the edit being the `plan:` front matter at this landing while the row's own deletion comes at execution completion per the plan lifecycle); the four verification-only suites stay byte-unchanged.
- maintainability: net non-test harness lines are zero; no machinery added anywhere in the change.

**Done when:**
- Task 1 and Task 2 checkboxes are all checked.
- The removal sweeps in Validation Commands return zero matches with fail-closed polarity.
- The retention pins and byte-unchanged checks in Validation Commands all pass.
- The committed scripts/ diff file set, read as `git diff --name-only "$RECORDED_BASE" -- scripts/` against the recorded base, equals this plan's two Files paths.

**Ship when:**
- none; all work is local to this repository and no external or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Tests:**
- scripts/test_docs_branch_sync.py (Task 1)
- scripts/test_quota_window_probe.py (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it completes a task's removal or replacement, fixes a regression the changes introduced, or contradicts a contract this plan changed. If the link to this plan is weak or speculative, drop it as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- scripts/docs_branch_sync.sh and every other production file; reason: the refined scope removes no production branch (the mid-run tests their defense branches serve stay).
- scripts/test_scheduler_state_lock.py, scripts/test_codex_model_guard_probe.py, scripts/test_deploy_runtime_helpers.py, scripts/test_release_skill_selftest.py edits; reason: verification-only suites, byte-unchanged by constraint.
- agents/skills/** prose and placement pins; reason: a distinct mechanism with its own entry and future plan.
- docs/history/** records; reason: history legitimately cites changed names.

## Validation Commands

Authoring-time record (2026-12-01, base eb087cd3c): the five removal sweeps each FAILED as expected (the named tests still exist on the branch point), flipping GREEN when the matching task lands; the replacement-name pin FAILED as expected (the compact check does not exist yet), flipping GREEN when Task 2 lands; all twelve keep-pins passed; the four byte-unchanged checks passed; bash -n on this block passed; the two-suite focused run passed (179 passed, 74 subtests passed in 66.71s; an earlier six-suite baseline over the same branch base also passed with 309 plus 74 subtests in 239.38s); the pre-commit scope checker fails closed on a foreign dirty path (negative probe) and passes once the tree is committed with the plan file and the landing-rider entry deletion allow-listed. Pre-round readiness check passed.

```bash
# Removal sweeps: RED at authoring, GREEN once the matching task lands.
# Scope note: sweeps run on live surfaces only (scripts/, agents/, projects/).
# docs/history/ records legitimately cite the changed names and stay out of scope.
expect_absent() {
    needle="$1"
    rc=0
    grep -rF -q --include='*.py' --include='*.sh' --include='*.md' -- "$needle" scripts agents projects || rc=$?
    if [ "$rc" -eq 0 ]; then
        echo "FAIL: still present: $needle"
        exit 1
    elif [ "$rc" -ge 2 ]; then
        echo "ERROR: grep failed rc=$rc for: $needle"
        exit 1
    fi
}

expect_present() {
    needle="$1"; path="$2"
    if ! grep -qF -- "$needle" "$path"; then
        echo "FAIL: missing kept check: $needle in $path"
        exit 1
    fi
}

expect_unchanged() {
    path="$1"
    if ! git diff --quiet "$RECORDED_BASE" -- "$path"; then
        echo "FAIL: verification-only suite changed: $path"
        exit 1
    fi
}

expect_absent test_symlink_containment_rejects_windows_absolute_and_backslash_escape_targets
expect_absent test_chained_local_symlink_escape_refuses_before_snapshot
expect_absent test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change
expect_absent test_chained_branch_symlink_escape_refuses_before_ref_update
expect_absent test_write_flag_plan_value_cannot_inject_flag_keys

# Replacement pin: RED at authoring, GREEN when Task 2 lands.
expect_present test_write_flag_plan_value_extra_line_is_stripped scripts/test_quota_window_probe.py

# Keep-pins: GREEN at authoring, must stay GREEN. The splitlines pin is a
# regression guard on the production --plan newline strip the compact check keeps.
expect_present test_sync_refuses_candidate_swapped_to_escaping_symlink_without_ref_change scripts/test_docs_branch_sync.py
expect_present test_sync_refuses_allowed_root_swapped_to_symlink_before_snapshot scripts/test_docs_branch_sync.py
expect_present test_restore_refuses_parent_swapped_to_symlink_without_writing_outside scripts/test_docs_branch_sync.py
expect_present test_no_follow_read_rejects_file_replaced_after_validation scripts/test_docs_branch_sync.py
expect_present test_escaping_symlink_inside_allowed_root_refuses_without_copy scripts/test_docs_branch_sync.py
expect_present test_restore_refuses_a_symlinked_parent_without_writing_outside scripts/test_docs_branch_sync.py
expect_present test_symlink_lock_path_is_refused_without_changing_target scripts/test_scheduler_state_lock.py
expect_present test_symlink_loop_paths_fail_closed_without_disclosure scripts/test_codex_model_guard_probe.py
expect_present test_symlink_aimed_outside_canonical_is_not_canonical_and_decoy_never_runs scripts/test_deploy_runtime_helpers.py
expect_present test_draft_symlink_survives_cleanup scripts/test_release_skill_selftest.py
expect_present test_swap_cas_mismatch_aborts scripts/test_release_skill_selftest.py
expect_present splitlines scripts/quota_window_probe.py

# Recorded base: honor a caller-preset value (the Standing constraint's recorded
# base sha), else derive mechanically from the fork point, so no base sha is
# pinned in these bytes. Assigned once, before every consumer below.
RECORDED_BASE="${RECORDED_BASE:-$(git merge-base main HEAD)}"

# Byte-unchanged arms: the four verification-only suites must not move.
expect_unchanged scripts/test_scheduler_state_lock.py
expect_unchanged scripts/test_codex_model_guard_probe.py
expect_unchanged scripts/test_deploy_runtime_helpers.py
expect_unchanged scripts/test_release_skill_selftest.py

# Pre-commit scope check (run before staging each task's commit). The plan file
# is allow-listed because every task flips its own checkboxes, and the authoring
# entry path is allow-listed because the landing rider deletes it (the landing
# deletes its own dispatch prompt entry).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/check_cleanup_scope_baseline.py --repo-root . --base "$RECORDED_BASE" \
  --allow scripts/test_docs_branch_sync.py \
  --allow scripts/test_quota_window_probe.py \
  --allow docs/history/plans/2026-11-30-prune-local-attacker-tests-in-skill-scripts.md \
  --allow docs/history/prompts/plan/2026-11-30-prune-local-attacker-tests-in-skill-scripts.md

# Focused suites (focused-never-full; memory guard on every run)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_docs_branch_sync.py scripts/test_quota_window_probe.py -q
```

### Task 1: Prune the four crafted-input escape pins in docs branch sync tests

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- scripts/test_docs_branch_sync.py

- [x] Remove exactly these four tests by name: `test_symlink_containment_rejects_windows_absolute_and_backslash_escape_targets`, `test_chained_local_symlink_escape_refuses_before_snapshot`, `test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change`, `test_chained_branch_symlink_escape_refuses_before_ref_update` [class: IMPLEMENTATION_REQUIRED]
- [x] Keep untouched: the mid-run state-change tests (`test_sync_refuses_candidate_swapped_to_escaping_symlink_without_ref_change`, `test_sync_refuses_allowed_root_swapped_to_symlink_before_snapshot`, `test_restore_refuses_parent_swapped_to_symlink_without_writing_outside`, `test_no_follow_read_rejects_file_replaced_after_validation`), the static single-level containment tests (`test_escaping_symlink_inside_allowed_root_refuses_without_copy`, `test_restore_refuses_a_symlinked_parent_without_writing_outside`), and every other test in the file [class: REPOSITORY_TEST]
- [x] Safety witness: given the kept containment fixture (an escaping symlink inside the allowed root), expects the sync refuses without copying; given a mid-run state flip by a parallel session, expects the refusal stays fail-closed with the docs ref unchanged (kept tests stay green) [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the suite passes before the removals and passes after them; the change only deletes the four named tests [class: REPOSITORY_TEST]
- [x] Commit: `tests: prune crafted-input escape pins from docs-branch-sync suite`

### Task 2: Replace the forged-flag injection test with a compact newline-strip check

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- scripts/test_quota_window_probe.py

- [x] Replace `test_write_flag_plan_value_cannot_inject_flag_keys` with a compact paste-artifact check named `test_write_flag_plan_value_extra_line_is_stripped`: given a `plan` value carrying an extra line, expects the stripped single-line value on the written flag; the forged-injection framing goes, the newline-strip pin stays [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the production newline-strip sanitation in scripts/quota_window_probe.py untouched (the `splitlines` first-line strip in the flag-writing path) [class: REPOSITORY_TEST]
- [x] Safety witness: given a pasted plan value with a trailing line, expects the written flag carries only the first line (the replacement test stays green) [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the suite passes before and after; the change only swaps the one test as prescribed [class: REPOSITORY_TEST]
- [x] Commit: `tests: compact the quota plan-value newline-strip check`
