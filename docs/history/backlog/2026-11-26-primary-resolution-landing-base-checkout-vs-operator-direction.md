---
worth: later
reason: the landed primary-resolution landing clause contradicts the 2026-11-25 operator direction; the unknown that would settle it is the operator's adjudication of direction-versus-helper, and the fix requires changing scripts/land_squash.sh, which the executed plan leaves out of scope
where: agents/skills/execute-plan/worktree-first.md
added: 2026-11-26
seen: 22
level: cause
---

## Problem

The `## Project worktree policy` landing clause (agents/skills/execute-plan/worktree-first.md:22) and the 2026-11-25 operator direction recorded in the deleted origin row's Recurrence section state opposite closeout behavior for a `worktree_policy = "primary"` project, and the row demanding correction before execution was deleted unadjudicated.

## Evidence

- Operator direction (2026-11-25, recorded in the Recurrence section of the deleted row `docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md`, landed in commit 9b2349d8c "backlog: clarify primary checkout branch semantics"): under `primary`, keep the existing task branch checked out and commit there; do not switch to or merge into the base branch as part of closeout. That row stated "The linked plan's current primary-landing clause needs correction before execution."
- Landed landing clause (agents/skills/execute-plan/worktree-first.md:22, this run's Task 1): under the primary resolution the run checks out the base branch in the placement root once the tree is clean, invokes the helper from there, and stays on base after landing.
- The helper mechanically requires that shape: `merge_locked()` in scripts/land_squash.sh (the function at :89, its primary-on-base invariant at :96-97) fatally stops when the primary checkout is not on the base branch inside the merge lock. The r2 fix round propagated the same landing-clause shape to the two maintenance payload landing tails (agents/skills/maintenance/template-authoring.md and agents/skills/maintenance/template-execution.md) and the unblock work order's landing step (agents/skills/maintenance/template-unblock.md), so the parked operator adjudication covers the whole clause family.
- The demanding row was deleted by this run's rider commit 602ecc41f with no adjudication of the direction anywhere in the tracked corpus; the run's plan predates the direction's landing and certifies the clause as landed text.

## Consequence

On a primary-placement project, every closeout lands by switching the operator's primary checkout to the base branch and leaving it there - exactly the behavior the operator directed against on 2026-11-25. Until adjudicated, a primary-resolution project's operator sees the checkout flip at closeout with no corpus record of the standing objection.

## Options

- Change the helper: teach `merge_locked()` (or the landing flow around it) to merge with the primary checkout on the run's task branch under the primary resolution, then reword the landing clause to match the direction. This is the direction-faithful path but requires scripts/land_squash.sh changes, which the executed plan declares out of scope ("its primary-on-base merge-lock invariant is the contract the primary arm's landing step satisfies, not a defect").
- Reaffirm the landed clause: the operator withdraws the 2026-11-25 direction and the base-checkout-at-landing behavior stands as certified. Record the adjudication so the corpus carries it.
- Middle path: a primary-resolution closeout that lands from the task branch without a base switch only when the helper gains a sanctioned mode for it, otherwise the current clause applies.

## Source reference

Code review record .ai-playbook/reviews/2026-11-26-run-placement-must-honor-project-policy-code-review-r1.md, round r1, finding F1 (record-only parent direction; the landing clause, the plan file, and scripts/land_squash.sh are all non-editable for the address round). Witnesses: 9b2349d8c (direction landing), 602ecc41f (deleting rider), worktree-first.md:22 (landed clause), scripts/land_squash.sh merge_locked() :96-97. capture hygiene: scan not applicable (private owning repository).

## Why it keeps happening

Why chain: the conflict is between layers that never read each other - the operator's project-placement directives live in backlog-row prose, while the landing clause was authored from the helper's mechanical invariant because that invariant is the only enforceable contract the authoring lane can verify. Mechanism: a direction recorded only in a row's Recurrence section is invisible to skill-text authors (who read operative skill bytes and the helper contract), so each authoring pass re-derives the landing step from the helper and reproduces the contradiction; and the plan's rider deleted the only row carrying the direction, removing the record instead of adjudicating it. `none: mechanical change` does not apply - the recurrence needs the operator decision, not a code fix.
