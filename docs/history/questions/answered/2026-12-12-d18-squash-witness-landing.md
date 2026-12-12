---
asked: 2026-12-12
for: []
answer: "1"
---
# Question: Do you authorize a plan revision for a reviewed two-commit landing that preserves the D-18 witness?

## Words used

- **D-18**: the maintenance directive record changed by the plan.
- **Landing**: merging the completed plan branch into the base branch.
- **Squash commit**: the single commit produced by the required landing helper.
- **Witness pin**: the test constant that names the exact commit changing D-18.
- **Two-commit landing**: the first commit changes D-18. The second adds its exact SHA to the witness pin before tests and merge.
- **F1**: the final review's blocking finding about the self-referential squash SHA.
- **`land_squash.sh`**: the repository's required branch landing helper.
- **`docs/history/plans/2026-12-10-runtime-scoped-reset-successors.md`**: the plan blocked by the landing issue.
- **`.ai-playbook/reviews/2026-12-10-runtime-scoped-reset-successors-code-review-r4.md`**: the final review record containing F1.

## Options

Recommended: Option 1, authorize the plan revision.

Why: It preserves the D-18 witness and required test while providing a route to complete the requested work.

1. Authorize revising the plan and landing machinery for a reviewed two-commit landing. This adds machinery and requires a new focused review and validation. Risk: the landing procedure becomes more complex.
2. Keep the plan blocked and leave its worktree and branch intact. Cost: the implementation remains unlanded.

## What happened

The plan `docs/history/plans/2026-12-10-runtime-scoped-reset-successors.md` changes D-18 and requires the witness pin to name the commit that changed it. The required `land_squash.sh` helper creates a new squash commit before running the doctrine test. The test then requires that new commit's SHA in a constant inside the same commit. Adding the SHA changes the commit, so the required check cannot pass.

The final review records this as F1 in `.ai-playbook/reviews/2026-12-10-runtime-scoped-reset-successors-code-review-r4.md`.

## Why it matters

The implementation and its focused tests are complete, but the branch cannot land under the current procedure. A witness-preserving two-commit path requires changes to the plan and landing machinery beyond its current scope.

## What I tried

The final review rechecked the landing helper, the doctrine test, and the witness rules. It found no existing candidate-SHA input or alternate authorized landing route. Skipping the doctrine test or changing its expected SHA at runtime would bypass the witness. Keeping the current plan unchanged leaves the branch blocked. No machinery change has been made.

## Examples

- Option 1: Before, the squash SHA cannot be pinned inside its own commit. After, the first commit changes D-18 and the second pins that exact SHA, with the required test run before merge.
- Option 2: Before, the branch contains the completed implementation and an unresolved blocker. After, it stays intact and unlanded until a later authorized route is available.
