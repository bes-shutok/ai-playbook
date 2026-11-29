# Plan: Repair docs-branch intermediate-symlink fixture

Backlog origin: docs/history/backlog/2026-11-07-docs-branch-intermediate-symlink-fixture.md
Driving force: code-quality
Surface: scripts/test_docs_branch_sync.py
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-docs-branch-intermediate-symlink-fixture-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (9a808b656 pre-squash branch tip)

## Terms

- Archive root: the `.ai-playbook/reviews` directory whose files the sync runner checks in this test.
- Candidate walk: traversal of files under configured archive roots before the runner snapshots or updates the docs ref.
- Docs ref: the `refs/heads/docs` Git reference updated by the sync runner.
- Docs-branch sync: the repository script that archives configured files to the docs ref.
- Intermediate symlink: a symbolic link encountered as a path component before the remaining candidate target components are processed.

## Why

The intermediate-symlink test can skip because it creates a link under `docs/` without creating that parent directory. Its candidate target also leaves the `.ai-playbook/reviews` archive root before reaching the link, so it does not test the named intermediate-symlink case.

## Gist & Examples

TLDR: Repair the fixture and target order, restoring code-quality coverage for intermediate-link traversal.

**Before (today):** Given the test creates `.ai-playbook/reviews/` and then tries to create `docs/escape` without creating `docs/`, the first link can raise `ENOENT` and the test skips. Even if `docs/` existed, the `traversal.md` target starts with `../../`, so the containment check rejects the parent traversal before the target reaches an intermediate symlink.

**After (this plan):** Given `escape` is a symlink inside `.ai-playbook/reviews` pointing to `.`, and `traversal.md` targets `escape/../history/reviews/branch.md`, the checker encounters `escape` first. Resolving it returns to the archive root; the following `..` leaves that root, so the runner rejects `traversal.md` before snapshot, prune, or ref update. A lexical cancellation of `escape/..` would remain inside the root, so the refusal must identify the candidate symlink to demonstrate that the fixture exercised link resolution.

## Outcome

The intermediate-symlink test exercises the intended containment path and proves refusal leaves the docs ref unchanged.

- The fixture creates both links under the existing archive root, without relying on a missing parent.
- The runner refusal identifies `.ai-playbook/reviews/traversal.md` and its target.
- The test retains its assertions for the seeded docs ref and the absence of snapshot, prune, and ref-update trace events.

Gate delta: none; this plan changes one existing test fixture and adds no gate, validator, pause condition, or runtime machinery.

## Assumptions

- assume the existing containment contract is correct and this backlog item repairs only its test fixture; basis: the backlog narrows the suggested fix to link placement and target order, and `symlink_target_is_under` checks whether the resolved target stays under the supplied archive root.

Decision points requiring a grill: none remain.

## Evaluation Criteria

- Correctness: the focused test reaches the candidate walk and the refusal names `.ai-playbook/reviews/traversal.md -> escape/../history/reviews/branch.md`.
- Security coverage: the refusal leaves the seeded docs ref unchanged and emits no snapshot, prune, or ref-update trace event.
- Maintainability: one existing fixture changes; no production code or helper is added.

**Done when:** The focused test passes on a symlink-capable runner with one test passed and no setup-related skip. Its named refusal, unchanged-ref, and no-mutation assertions all pass.

**Ship when:** None; all required evidence is local and repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Tests:**
- `scripts/test_docs_branch_sync.py` (Task 1)

Only `DocsBranchSyncTests.test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change` is open; all other methods in this file are frozen. Reject findings that touch those methods unless they are causally related to this plan.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it implements or completes this plan's task, fixes a regression introduced by plan work, closes wiring implied by an explicit must-fix change, or contradicts the containment behavior this test exercises. If the link to this plan is weak or speculative, drop it as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/docs_branch_sync.sh`; no production change is planned. A containment defect exposed by the corrected fixture is plan-related and must be assessed.
- Documentation and all other tests; this test-fixture repair does not change their contracts.

## Validation Commands

Run from the repository root:

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
(
  cd "$REPO"
  PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_docs_branch_sync.py -q -k test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change
)
(
  cd "$REPO"
  CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file scripts/test_docs_branch_sync.py
)
(
  cd "$REPO"
  PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files scripts/test_docs_branch_sync.py
)
```

### Task 1: Repair the intermediate-link fixture

Context surface: the plan's Terms and this task.

Files:
- `scripts/test_docs_branch_sync.py`

Evidence:
- The existing fixture creates `docs/escape` without creating `docs/`, then skips on any `OSError` from link creation.
- The current candidate target begins with `../../`, leaving `.ai-playbook/reviews` before it reaches the symlink.
- `symlink_target_is_under` expands a named link component before processing the remaining target components and rejects a parent step that leaves the archive root.

- [x] Replace the external `docs/escape` link with `.ai-playbook/reviews/escape -> .`, and set `.ai-playbook/reviews/traversal.md -> escape/../history/reviews/branch.md`; the intermediate link is under the existing archive root and is named before the parent step. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Given the repaired fixture, expect the runner to refuse with an error naming `.ai-playbook/reviews/traversal.md -> escape/../history/reviews/branch.md`; this shows that it resolves the intermediate link before handling `..`. `[class: REPOSITORY_TEST]`
- [x] Given the refusal, expect the docs ref to remain at its seeded tip and the trace to include `candidate-walk` but exclude `snapshot`, `prune`, `ref-update-cas`, and `ref-update-no-cas`. `[class: REPOSITORY_TEST]`
- [x] Run the focused test and expect one pass with no skip caused by fixture setup on a symlink-capable runner. `[class: REPOSITORY_TEST]`
- [x] Commit: `test: exercise intermediate symlink traversal`. `[class: IMPLEMENTATION_REQUIRED]`
