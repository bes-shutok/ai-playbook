---
asked: 2026-12-09
for:
  - docs/history/backlog/2026-12-06-entry-selection-ignores-runtime-affinity.md
  - docs/history/plans/2026-12-09-entry-selection-ignores-runtime-affinity.md
answer: "1 is good, but \"primitive affinity\" is kinda vague and if we already have other tags like \"Required agent type\" etc, why would we split responsibility and multiply SOT?"
---
# Question: Should runtime-specific tool needs restrict untagged work, or should untagged work remain neutral?

## Words used

- **Agent-type rule:** the existing contract that uses the optional `Required agent type` line to limit work to a runtime.
- **Required agent type:** the optional label that names which runtime may handle a work item.
- **Primitive affinity:** the runtime needed to use a tool or other runtime-specific primitive.
- **Affinity field:** the proposed optional `Affinity` line on a maintenance prompt entry; the approved values are `claude`, `zcode`, `codex`, or `any`.
- **Prose fallback:** using explicit tool names in prompt text to infer a required runtime when the Affinity field is absent.
- **Runtime-neutral:** eligible in every supported runtime, with no runtime comparison.
- **Shared contract:** `projects/.ai-playbook/agent-runtime-layout.md`, section `Agent-type affinity contract`.
- **Maintenance selection:** the `D1/D2` selection rules in `agents/skills/maintenance/decisions.md`.
- **T1:** the cause-pass recurrence finding.
- **T2:** the cause-pass machinery-on-machinery finding.
- **Question answer:** the approved record `docs/history/questions/answered/2026-12-06-entry-selection-runtime-affinity-duty.md`.
- **Review r4:** the final plan-review record `2026-12-09-plan-review-entry-selection-ignores-runtime-affinity-r4.md`.
- **`docs/history/plans/2026-12-09-entry-selection-ignores-runtime-affinity.md`:** the plan under review.
- **Ready=no:** the review verdict that blocks the plan from proceeding.

## Options

Recommended: Option 1, define primitive affinity as a separate check in the shared contract.
Why: it keeps approved behavior and gives consumers one consistent rule.

1. **Add the separate check.** Keep the existing agent-type rule, then check primitive affinity separately. Read an explicit runtime label first. If absent, use explicit tool names in prompt text. Work proceeds only when every applicable check allows it. Cost: untagged work naming a runtime-specific tool no longer stays neutral. The shared contract and review scope also grow.
2. **Keep the current neutral rule.** Work without the agent-type label stays eligible in every runtime, even when its prompt names a runtime-specific tool. Remove prose fallback and stop the current plan. Cost: this drops approved fallback behavior and leaves the original mismatch unresolved.

## What happened

On 2026-12-09, maintenance authored the plan under review. The final plan review found a conflict with the shared contract.

Without `Required agent type`, the shared contract says work is neutral. It also says every surface skips runtime comparison. Maintenance selection is a named consumer. The plan follows approved guidance: read the Affinity field first, then tool names in prose. This fallback can hold a prose-only plan for one runtime, even without `Required agent type`.

The final review record is Review r4. It has one blocking Medium finding and verdict `ready=no`. The Question answer record approved the three-arm affinity package. It did not discuss this conflict or its consequence for untagged work.

## Why it matters

The shared contract could allow a plan in every runtime while maintenance holds it for one runtime. Selection needs one stated result. Option 1 keeps approved behavior and clarifies both checks. Option 2 keeps current contract wording and removes fallback behavior.

## What I tried

- The cause pass counted 62 records across selection surfaces, excluding the origin row. T1 recurrence and T2 machinery-on-machinery were recorded in the selected prompt. Selection ranked urgency and claims but never checked whether the runtime had the required primitives.
- The Question answer record approves an optional Affinity field, prose fallback, and an authoring corollary. It does not settle how these compose with the shared contract.
- Review r4 verified that the two rules can produce different eligibility results for a plan without `Required agent type`.
- Option 1 adds a shared-contract rule and changes the default for prose-bound work without the agent-type label. The existing approval does not price this contract change.
- Option 2 leaves runtime-bound work eligible to a session that may not own its required primitive. It does not address the original cause.
- No lean option resolves the conflict while keeping the previously approved fallback behavior. The remaining choice is an operator decision about the shared contract's scope and default.

## Examples

- **Option 1, before:** a plan without an agent-type label names a Claude-only tool. The contract treats it as neutral, but maintenance holds it. **After:** the checks are explicit. The missing label adds no restriction; primitive affinity holds the plan for Claude.
- **Option 2, before:** the same plan has two possible selection outcomes. **After:** it is eligible everywhere because its agent-type label is absent. Maintenance does not infer a prose hold, and the original mismatch remains unresolved.
