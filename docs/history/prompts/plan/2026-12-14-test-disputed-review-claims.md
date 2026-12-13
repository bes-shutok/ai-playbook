## test-disputed-review-claims

Added: 2026-12-14

Terms: Seen counts recent records that name the same file. It does not count failures of this kind.

Work-type verdict: plan-worthy. The recurrence trigger T1 excludes this item from the maintenance Ad-hoc backlog arm.

Origins:
- `docs/history/backlog/2026-12-14-test-disputed-review-claims.md`

Cause check:
1. Seen: 3. Reconciliation was introduced for recurring review disputes. Its witness column already asks for proof of closure. Evidence: 4a680b79e.
2. Why chain: A missing evidence rule is ruled out by the existing recheck. A shared assumption can still survive if both reviewers test only the expected path. This is a risk, not a measured failure.
3. Level: cause. The change targets the choice of evidence within a dispute.
4. Self-made: the playbook owns this workflow. Reuse its existing witness without adding machinery.
5. Delete option: Removing evidence checks would let a repeated assurance settle a dispute. The original contract requires direct proof.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Cause evidence: agents/skills/review-reconciliation/SKILL.md:53 and 4a680b79e.

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: Author a plan for the following scoped change. Replace one existing witness example with a comparison of two predictions. Check the reviewed revision and the timing of the change. State which observation settles the claim and which leaves it open. Reuse the existing witness column.

Verification: Try one worked example inside reconciliation. Compare evidence quality and effort with the existing method. Preserve ordinary review cost. Defer independent workers and a standalone claim skill until a separate use case exists. Keep the existing contract. If a new obligation or net growth proves necessary, return to the cause check.

Rejected alternatives:
- Removing evidence checks would let a repeated assurance settle a dispute. The original contract requires direct proof. Evidence: agents/skills/review-reconciliation/SKILL.md
- A new skill or mandatory pair of workers adds cost to ordinary reviews. No witnessed incident establishes that a second workflow is needed. Evidence: agents/skills/review-reconciliation/SKILL.md
- Take a majority vote. Agreement cannot identify which observation proves the claim. Evidence: docs/history/backlog/2026-12-14-test-disputed-review-claims.md
