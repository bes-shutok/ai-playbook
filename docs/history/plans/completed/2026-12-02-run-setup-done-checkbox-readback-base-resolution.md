# Plan: Align run-setup done-checkbox read-back with resolved base branch

Design input: docs/history/prompts/plan/2026-12-02-run-setup-done-checkbox-readback-base-resolution.md
Backlog origin: docs/history/backlog/2026-12-01-run-setup-done-checkbox-readback-names-main.md
Driving force: code-quality
Surface: agents/skills/execute-plan/run-setup.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/execute-plan/run-setup.md:75
Lean claim: no machinery; harness non-test line delta <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-run-setup-done-checkbox-readback-base-resolution-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (540297e05)

## Terms

- **Base-branch resolution rule:** the rule in `agents/skills/execute-plan/worktree-first.md` that resolves the repository's base branch (`<resolved-base>`) from confirmed project facts (`base_branch`) instead of hardcoding `main`.
- **Done-checkbox read-back:** the post-claim check in `agents/skills/execute-plan/run-setup.md` line 75 that re-reads a task's plan checkbox on the base branch after creating the task branch and deletes the branch if the task is already ticked done.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking single-read ceiling (`100,000` bytes) and advisory per-file ratchet caps (`scripts/skill_text_budget_caps.json`).
- **Task branch claim:** the paragraph at `agents/skills/execute-plan/run-setup.md` line 75 governing `exec/<plan-slug>-t<N>` branch creation, done-checkbox read-back, landing deletion, and stale-claim reporting.
- **Validation Commands:** the plan section containing executable commands that prove the plan's own task obligations.

## Why

The Task branch claim paragraph at `agents/skills/execute-plan/run-setup.md` line 75 resolves `<resolved-base>` via the Base-branch resolution rule in its opening sentence, yet the two immediately following Done-checkbox read-back sentences still hardcode `main`. On any consumer repository whose confirmed `base_branch` is not `main`, the read-back inspects the wrong branch or fails after a valid task claim.

## Gist & Examples

TLDR: replace the two hardcoded `main` tokens in the `run-setup.md` line 75 Done-checkbox read-back sentences with `<resolved-base>`, restoring Base-branch resolution rule compliance for non-`main` consumer repositories and improving code quality with zero new machinery.

**Before (today):** In `agents/skills/execute-plan/run-setup.md` line 75, the opening sentence claims task N off `<resolved-base>` per the Base-branch resolution rule, then the next two sentences say `After creating it, re-read the plan checkbox on \`main\` and delete the branch if the task is already done. A task is done when its plan checkbox is ticked on \`main\`; a branch for a done task is not a claim.` On a consumer repository whose base branch is `master` or `trunk`, an executor following those sentences checks `main` instead of `<resolved-base>`.

**After (this plan):** Both Done-checkbox read-back sentences on `agents/skills/execute-plan/run-setup.md` line 75 read `on \`<resolved-base>\`` (matching the `<resolved-base>` already bound in the paragraph's opening sentence and aligning with `agents/skills/execute-plan/worktree-first.md:13`), while the opening claim sentence and the closing landing-deletion and stale-claim sentences stay byte-identical.

**Edge cases:** the paragraph's opening `<resolved-base>` binding, refusal semantics, landing branch deletion, and 7-day stale-claim rules remain byte-identical; other `execute-plan` files (`worktree-first.md:13` already says `on the base branch`) and repo-specific `agents/skills/maintenance/` files stay untouched; repositories whose `base_branch` is `main` behave identically when `<resolved-base>` resolves to `main`.

## Outcome

Every step inside the `execute-plan` Task branch claim paragraph uses the resolved base branch consistently, so consumer repositories with non-`main` base branches run Done-checkbox read-back against the right branch.

- After claiming `exec/<plan-slug>-t<N>` off `<resolved-base>`, the executor re-reads the plan checkbox on `<resolved-base>` rather than hardcoded `main`.
- Done-task status checks in the Task branch claim paragraph read ticked checkboxes on `<resolved-base>` consistently with `worktree-first.md`.
- The surrounding claim-create, landing-deletion, and stale-claim sentences on line 75 stay byte-identical with zero line growth and zero added machinery.

Gate delta: none; adds zero gates, validators, ledgers, receipts, refusal classes, or schema fields. Replaces two hardcoded ``on `main` `` tokens on `agents/skills/execute-plan/run-setup.md:75` with ``on `<resolved-base>` `` (+0 lines, +22 bytes; surrounding sentences stay byte-identical per the prompt entry).

## Assumptions

- Sibling audit verified on disk (HEAD `69ea05c71`): `agents/skills/execute-plan/worktree-first.md:13` already reads `on the base branch`, and no other `agents/skills/execute-plan/` file hardcodes `on \`main\`` for Done-checkbox read-back. Repo-local `agents/skills/maintenance/` files (`survey-arms.md`, `guards.md`, `template-execution.md`) remain out of scope per the prompt entry.
- Shared-seam overlap adjudication at authoring (HEAD `69ea05c71`): the single open plan (`docs/history/plans/2026-12-02-plan-review-boundary-evidence.md`) touches `review-plan/SKILL.md` and `plan-quality-gate.md`, with zero overlap against `agents/skills/execute-plan/run-setup.md`.
- Measured line and Skill-text budget baseline at authoring (HEAD `69ea05c71`; blocking single-read ceiling `SINGLE_READ_CEILING = 100,000` bytes in `scripts/skill_text_budget.py`, per-file value in `scripts/skill_text_budget_caps.json` is an advisory ratchet cap): `agents/skills/execute-plan/run-setup.md` is 160 lines / 32,857 bytes (advisory ratchet cap 40,936 bytes; simulated post-edit 160 lines / 32,879 bytes, net 0 lines / +22 bytes, 8,057 bytes below advisory cap).
- All surrounding sentences on line 75 (and all other lines of `agents/skills/execute-plan/run-setup.md`) are frozen per the prompt entry, so the +22 byte token length difference (`main` -> `<resolved-base>`, twice) is kept without altering surrounding prose.

Decision points requiring a grill: none remain.

## Standing constraints

- Zero new scripts, validators, ledgers, receipts, refusal classes, or schema fields.
- Net harness non-test line delta <= 0 (`agents/skills/execute-plan/run-setup.md` stays at 160 lines; only line 75 changes, all other lines frozen).
- Preserve the opening claim sentence (`TAIL_PINS` anchor from `2026-12-01-plans-authoring-claim-hardcodes-main-base.md`) and closing landing-deletion and stale-claim sentences on line 75 byte-identical.
- Preserve all checks in `scripts/test_harness_policy_contract.py` (no co-user threat-model wording or removed-control signatures on `run-setup.md`) and `scripts/test_quota_wall_doctrine.py` (quota-wall doctrine pins in `run-setup.md`), with zero em dashes and clean public hygiene.

## Evaluation Criteria

**Quality dimensions:**
- Base-branch consistency: `agents/skills/execute-plan/run-setup.md` line 75 contains both Done-checkbox read-back clauses referencing ``on `<resolved-base>` `` and zero ``on `main` `` occurrences inside the `Task branch claim` paragraph.
- Surrounding-prose preservation: the opening `<resolved-base>` claim sentence and the closing landing-deletion and stale-claim sentences on line 75 survive byte-identical, and no other line in `run-setup.md` changes.
- Lean text and contract parity: net line delta is 0 (+1/-1 on line 75), Skill-text budget is green, zero em dashes, public hygiene is green with pinned repo root, and both `test_harness_policy_contract.py` and `test_quota_wall_doctrine.py` pass.

**Done when:**
- The single verbatim replacement on `agents/skills/execute-plan/run-setup.md` line 75 is applied with no other lines changed.
- Every command in Validation Commands exits 0 on the post-edit tree.

**Ship when:**
- none (`class: none`); evidence owner: execution run validation log; closure condition: landed commit on `main` with all Done-when checks passing and origin backlog row plus plan prompt entry retired per plan-lifecycle.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/run-setup.md` (Task 1; line 75 Task branch claim paragraph only; all other lines are frozen)

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only)
- `scripts/test_quota_wall_doctrine.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/survey-arms.md`, `agents/skills/maintenance/guards.md`, and `agents/skills/maintenance/template-execution.md`; repo-specific maintenance loop prose outside this `execute-plan` row's scope.
- `agents/skills/execute-plan/worktree-first.md`; line 13 already reads `on the base branch`.
- `docs/history/backlog/2026-12-01-run-setup-done-checkbox-readback-names-main.md` and `docs/history/prompts/plan/2026-12-02-run-setup-done-checkbox-readback-base-resolution.md`; handled by plan lifecycle riders, not task edits.

## Validation Commands

Authoring-time mechanical record (rules 18, 19, 22, 29, 39, 44; HEAD `69ea05c71`, 2026-12-02):
- Baseline size (blocking ceiling `SINGLE_READ_CEILING = 100,000` bytes; advisory ratchet cap 40,936 bytes in `scripts/skill_text_budget_caps.json`): `agents/skills/execute-plan/run-setup.md` = 160 lines / 32,857 bytes.
- Pre-edit RED run on current tree: fails at F1 (exit 1; F1, F2, F5, F6 fail pre-edit; F3, F4, F7 through F10 pass pre-edit).
- Simulated post-edit GREEN run on scratch copy built mechanically from Task 1's prescribed replacement: F1 through F5 pass (`run-setup.md` 160 lines / 32,879 bytes, net 0 lines / +22 bytes) and F7 through F10 pass.
- Pre-round checks on this plan file: `bash scripts/check-no-em-dash.sh added-lines --base 69ea05c71`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-02-run-setup-done-checkbox-readback-base-resolution.md` all pass.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
FILE="agents/skills/execute-plan/run-setup.md"
CLAIM_LINE="$(awk '/^\*\*Task branch claim:\*\*/ { print; found=1 } END { if (!found) exit 1 }' "$FILE")" || { echo 'F0 Task branch claim line missing'; exit 1; }
# 1. Both new <resolved-base> read-back clauses present once each on the Task branch claim line.
test "$(printf '%s\n' "$CLAIM_LINE" | grep -cF 'After creating it, re-read the plan checkbox on `<resolved-base>` and delete the branch if the task is already done.')" -eq 1 || { echo 'F1 first read-back pin missing'; exit 1; }
test "$(printf '%s\n' "$CLAIM_LINE" | grep -cF 'A task is done when its plan checkbox is ticked on `<resolved-base>`; a branch for a done task is not a claim.')" -eq 1 || { echo 'F2 second read-back pin missing'; exit 1; }
# 2. Surrounding claim-create and closing sentences survive byte-identical on the same line.
test "$(printf '%s\n' "$CLAIM_LINE" | grep -cF 'claim task N with `git branch exec/<plan-slug>-t<N> <resolved-base>` (`<resolved-base>` per the **Base-branch resolution rule** in `agents/skills/execute-plan/worktree-first.md`); git refuses when the branch exists, so two runs cannot both create it.')" -eq 1 || { echo 'F3 claim-create opening span drifted'; exit 1; }
test "$(printf '%s\n' "$CLAIM_LINE" | grep -cF 'The landing run deletes its own task branch after the merge. A stale claim is a branch with no activity for 7 days; maintenance reports it and never takes it over.')" -eq 1 || { echo 'F4 closing sentences drifted'; exit 1; }
# 3. Fail-closed absence check for hardcoded on `main` inside Task branch claim (rc 1 required; rc 0 or >= 2 aborts).
rc=0
printf '%s\n' "$CLAIM_LINE" | grep -qF 'on `main`' || rc=$?
if [ "$rc" -eq 0 ]; then echo 'F5 hardcoded on `main` still present in Task branch claim'; exit 1; fi
if [ "$rc" -ge 2 ]; then echo "F5 grep tool error ($rc)"; exit 1; fi
# 4. Lean line-count and single-line scope check (+1/-1 on run-setup.md against base).
BASE="$(git merge-base main HEAD 2>/dev/null || git merge-base origin/main HEAD)"
read -r ADDED DELETED _ <<< "$(git diff --numstat "$BASE" -- "$FILE")"
test -n "$ADDED" || { echo "F6 no diff data for $FILE"; exit 1; }
test "$ADDED" -eq 1 -a "$DELETED" -eq 1 || { echo "F6 expected +1/-1 single-line swap in $FILE, got +$ADDED/-$DELETED"; exit 1; }
# 5. Focused contract suites and text policy gates (repo root pinned on hygiene).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py scripts/test_quota_wall_doctrine.py -q || { echo 'F7 contract tests failed'; exit 1; }
bash scripts/check-no-em-dash.sh file "$FILE" || { echo 'F8 em dash found'; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'F9 skill-text budget failed'; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files "$FILE" || { echo 'F10 public hygiene failed'; exit 1; }
```

### Task 1: Replace hardcoded `main` in the `run-setup.md` done-checkbox read-back sentences

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/run-setup.md`

Prescribed replacement (exact mid-paragraph swap on line 75; opening claim sentence and closing landing-deletion/stale-claim sentences stay byte-identical):

- In `agents/skills/execute-plan/run-setup.md` line 75 (`**Task branch claim:**`), replace:
  `After creating it, re-read the plan checkbox on \`main\` and delete the branch if the task is already done. A task is done when its plan checkbox is ticked on \`main\`; a branch for a done task is not a claim.`
  with:
  `After creating it, re-read the plan checkbox on \`<resolved-base>\` and delete the branch if the task is already done. A task is done when its plan checkbox is ticked on \`<resolved-base>\`; a branch for a done task is not a claim.`
  Keeping the immediately preceding sentence (`**Task branch claim:** before any plan work, claim task N with \`git branch exec/<plan-slug>-t<N> <resolved-base>\` (\`<resolved-base>\` per the **Base-branch resolution rule** in \`agents/skills/execute-plan/worktree-first.md\`); git refuses when the branch exists, so two runs cannot both create it.`) and immediately following sentences (`The landing run deletes its own task branch after the merge. A stale claim is a branch with no activity for 7 days; maintenance reports it and never takes it over.`) byte-identical.

- [x] Run -> expect RED: run the Validation Commands block on the pre-edit tree and confirm F1 fails (exit 1) [class: REPOSITORY_TEST]
- [x] Apply the verbatim replacement on `agents/skills/execute-plan/run-setup.md` line 75 without changing any other line [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (non-`main` base branch): given a consumer repository whose confirmed `base_branch` resolves `<resolved-base>` to `master` or `trunk`, expects the `Task branch claim` paragraph at `agents/skills/execute-plan/run-setup.md:75` to direct both Done-checkbox read-back checks against `<resolved-base>` with zero hardcoded ``on `main` `` clauses remaining [class: REPOSITORY_TEST]
- [x] Safety and non-regression witness (claim and stale-claim preservation): given the edited `agents/skills/execute-plan/run-setup.md`, expects the opening `<resolved-base>` claim-create sentence, refusal semantics, landing branch deletion, and 7-day stale-claim sentences on line 75 to stay byte-identical, with diff numstat `+1/-1` and `test_harness_policy_contract.py` plus `test_quota_wall_doctrine.py` green [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the full Validation Commands block on the post-edit tree and confirm F0 through F10 exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `execute-plan: use resolved base branch for done-checkbox read-back` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-01-run-setup-done-checkbox-readback-names-main.md`: deleted on 2026-12-02 upon completion of this plan.
