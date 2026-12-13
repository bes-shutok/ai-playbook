## early-design-comparison

Added: 2026-12-14

Terms: Seen counts recent records that name the same file. It does not count failures of this kind.

Work-type verdict: plan-worthy. The recurrence trigger T1 excludes this item from the maintenance Ad-hoc backlog arm.

Origins:
- `docs/history/backlog/2026-12-14-early-design-comparison.md`

Cause check:
1. Seen: 3. Requirements discovery separates factual lookup from real choices. It already calls for comparing a simpler design. Evidence: b5f409892.
2. Why chain: A missing comparison rule is ruled out by the simpler-design check. The rollout example names alternatives without demonstrating when to reverse a choice.
3. Level: cause. The example links evidence to the choice.
4. Self-made: the playbook owns this workflow. Reuse its existing question without adding machinery.
5. Delete option: Removing explicit confirmation would hide an unresolved scope choice. The existing interview tracks each open answer.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Cause evidence: agents/skills/plans/phase-1-requirements.md:60 and b5f409892.

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: Author a plan for the following scoped change. Replace one rollout question with a short comparison. Use rollback cost as the common criterion. Show how independent rollback changes the recommendation. Keep the example only if it resolves a choice more clearly without another interview round.

Verification: Compare one current example with a recommendation, alternative, shared criterion and reversal condition. Keep fact lookup first, unresolved choices open and settled questions closed. Preserve interview cadence. Reject the change if it only adds words. Keep the existing contract. If a new obligation or net growth proves necessary, return to the cause check.

Rejected alternatives:
- Removing explicit confirmation would hide an unresolved scope choice. The existing interview tracks each open answer. Evidence: agents/skills/grilling/SKILL.md
- A separate brainstorming workflow duplicates requirements discovery. No witnessed incident supports a new interview or mandatory template. Evidence: agents/skills/plans/phase-1-requirements.md
- Require a fixed number of options. A settled fact needs no interview. Evidence: docs/history/backlog/2026-12-14-early-design-comparison.md
