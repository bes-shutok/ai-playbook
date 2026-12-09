---
worth: yes
reason: a correctness-only reviewer satisfied a panel requirement, and a later review found issues in the same range
where: agents/skills/execute-plan-stack/SKILL.md:25
added: 2026-12-10
seen: 10
level: cause
plan: docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md
---

# Stack-final fresh review names an executor skill but checks no artifact that the executor ran

## Observed versus expected

Observed: step 8 of `execute-plan-stack` used one reviewer with a correctness-only brief. The reviewer reported no blocking findings and the stack closed. A later review of the same range found gaps in test coverage and repository-rule checks.

Expected: a stack-final review that a single correctness-only agent cannot satisfy, and that leaves a record the parent can check.

## Why it keeps happening

Symptom: a weak review passed as the gate.

Mechanism: step 8 says "run one fresh review round (the doing-code-review or review-loop skill)" and then lists what the review must resolve. It does not name a result artifact. The parent is the only party that can say whether the skill ran, so a substitute that looks like a review satisfies the text. No later step reads a review record, a worker list, a base and head SHA pair, or a verdict line.

Why this class recurs: gates that name a skill but read no artifact depend on the parent honoring them, and a parent under context pressure (this run compacted mid-run) cannot tell a real panel round from a lookalike. `execute-plan` Phase 3 already binds a review to a record path under `{reviews_dir}` with Metadata and a verdict line; the stack gate has no equivalent.

## Candidate fix

Investigate requiring, before the run closeout, a review record for the range `stack base..stack tip` (the `review-staging` shape: Metadata with both SHAs, the worker set from `review-agents/review-panel-selection.md`, and a verdict line). The parent verifies that the record's range equals the stack range and that the worker set matches the selected panel. Reuse the Phase 3 record contract by reference. State also that a single-agent or lens-limited brief ("correctness only") is not this review.

Related, not duplicates: `2026-12-09-no-focused-panel-before-reporting-direct-implementation.md` (the same review duty missing on a plain implementation); the completed plan `docs/history/plans/completed/2026-11-10-published-stack-review-coverage-gap.md` (added the stack-final review; its review date is 2027-01-09, and this item is witnessed evidence for that review).

Source: generalized account of a plan execution; analysis in this session. Not fixed now: needs a design choice about the record contract.
