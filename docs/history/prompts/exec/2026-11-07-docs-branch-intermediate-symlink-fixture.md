## docs-branch-intermediate-symlink-fixture

Added: 2026-11-07, learn Step 1.9 investigate over test-suite runtime reduction Task 1 baseline row

The baseline skipped `DocsBranchSyncTests.test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change` because its fixture tried to create `docs/escape` before creating `docs/`. The fixture's second link starts with `../../escape/../history/reviews/branch.md`, which leaves the `.ai-playbook/reviews` archive root at its first `..` step before the link could encounter an intermediate symlink. It also does not name the created `docs/escape` link. The production path check's refusal is correct for that target; the test fixture does not prove the intermediate-symlink path in its name.

Rejected alternatives:
- Delete the test or accept the skip as platform availability: rejected, because the baseline shows the local cause is a missing fixture parent and the intended containment regression remains unexercised; evidence basis: docs/history/feature-notes/2026-11-06-test-suite-runtime-reduction-baseline.md and scripts/test_docs_branch_sync.py
- Change `symlink_target_is_under`: rejected, because its current walk refuses as soon as a parent step leaves the supplied archive root; the candidate target does that before any intermediate link can be inspected, so the observed failure is in test setup, not production behavior; evidence basis: scripts/docs_branch_sync.sh
- Add a suite-wide gate against skipped tests: rejected on the machinery-admission axis; no witnessed incident shows such a gate would catch this local fixture mistake, and a blocker would charge every skip (`scripts/test_docs_branch_sync.py`; repository guidelines, Machinery admission protocol).

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the row names a body-level fix to one test file with no open design choice, dependency, guard, or state-schema change.

Origins:
- docs/history/backlog/2026-11-07-docs-branch-intermediate-symlink-fixture.md

Stage 1 roster: docs/history/backlog/2026-11-07-docs-branch-intermediate-symlink-fixture.md (single origin; the open backlog search found no other row about this fixture or test path)

Urgency: low - one baseline security-coverage test is skipped, while the focused correction is bounded to its fixture; no production failure or blocked lane was observed.

Scope arms: place the intermediate link beneath the actual allowed archive root and construct the traversal link so it encounters that link before applying a parent step; preserve the refusal, unchanged docs ref, and no-snapshot/no-prune/no-ref-update assertions; run the single focused test and confirm it no longer skips. Keep production bytes out of scope unless the corrected end-to-end fixture demonstrates a separate behavior defect.

Orientation: `scripts/test_docs_branch_sync.py`, `DocsBranchSyncTests.test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change`; `scripts/docs_branch_sync.sh`, `symlink_target_is_under` and `collect_local_files`; the baseline inventory in `docs/history/feature-notes/2026-11-06-test-suite-runtime-reduction-baseline.md`.

Prompt: in one ad-hoc run, repair only the named test fixture so a symlink inside the `.ai-playbook/reviews` allowed root is reached before parent traversal; retain the test's refusal, unchanged ref, and forbidden-trace assertions. Run `python3 -m pytest scripts/test_docs_branch_sync.py::DocsBranchSyncTests::test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change -q` and establish that it executes rather than skips. Delete this entry with an `EXEC-PROMPTS-PRUNE` receipt in the same landing.

Machinery admission: no machinery is recommended; the suite-wide skip gate is rejected above because there is no witnessed incident to justify a new blocker.

Disk re-derivation at entry write: source test, production checker, baseline report, and origin row each exist in both the working tree and `HEAD`; the exact entry slug was absent from both working-tree and `HEAD` EXEC-PROMPTS searches before insertion.
