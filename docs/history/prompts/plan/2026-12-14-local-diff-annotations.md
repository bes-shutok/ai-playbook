## local-diff-annotations

Added: 2026-12-14

Terms: Seen counts recent records that name the same file. It does not count failures of this kind.

Work-type verdict: plan-worthy. The recurrence trigger T1 excludes this item from the maintenance Ad-hoc backlog arm.

Origins:
- `docs/history/backlog/2026-12-14-local-diff-annotations.md`

Cause check:
1. Seen: 18. Review reception distinguishes existing feedback from a fresh review. Its authority boundary survives changes in how a reviewer supplies comments. Evidence: 9e4ae106a.
2. Why chain: Missing feedback triage is ruled out by the passive review section. Ambiguity arises earlier when a comment is separated from the version reviewed. The cost is unmeasured.
3. Level: cause. The comparison isolates how the reviewer identifies the change.
4. Self-made: the playbook owns this workflow. Reuse its existing feedback boundary without adding machinery.
5. Delete option: Dropping the passive review boundary could turn a comment into permission to edit unrelated code.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Cause evidence: agents/skills/receiving-review/SKILL.md:10 and 9e4ae106a.

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: Author a plan for the following scoped change. Plan a documentation example using a synthetic local change and two comments. Compare version plus surrounding text against line numbers alone. Keep feedback as data. Show when the reviewer must resolve an ambiguous match. Stop at an example if existing reception suffices.

Verification: Compare a static annotated sample with ordinary review comments. Include a stale change, duplicate text, a renamed file, an empty reply and a request outside scope. Keep the source untouched. Consider an explicit skill only if the comparison shows a distinct need. Keep the existing contract. If a new obligation or net growth proves necessary, return to the cause check.

Rejected alternatives:
- Dropping the passive review boundary could turn a comment into permission to edit unrelated code. Evidence: agents/skills/receiving-review/SKILL.md
- An editor launcher or automatic patch importer introduces execution and portability risks. No witnessed incident supports either integration. Evidence: agents/skills/receiving-review/SKILL.md
- Apply annotations by line number alone. An edit above the target can change the line. Evidence: docs/history/backlog/2026-12-14-local-diff-annotations.md
