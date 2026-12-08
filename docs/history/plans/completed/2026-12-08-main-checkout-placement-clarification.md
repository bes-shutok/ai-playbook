# Plan: Informed Overrides for Conflicting Instructions

Backlog origin: docs/history/backlog/2026-12-08-main-checkout-request-conflicts-with-placement.md
Driving force: code-quality
Surface: AGENTS.md, agents/skills/execute-plan/worktree-first.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-08-main-checkout-placement-clarification.md
Plan review record: .ai-playbook/reviews/2026-12-08-plan-review-main-checkout-placement-clarification-r*.md
Execution budget: 1h total, largest task 0.5h
Executed: yes (37bf4baa4a6d2ca96aa5a3e0a1f8685b800b0241)

## Terms

- `instruction hierarchy`: the authority order that decides which instruction applies when instructions conflict.
- `waivable instruction`: an instruction whose source or governing rule gives the operator authority to override it for a defined scope.
- `informed override`: an explicit operator choice made after the agent identifies the conflicting instruction, the default, and material consequences.

## Why

The agent treated an ambiguous request as an override without resolving its conflict with the configured placement rule. The same gap can affect any instruction the operator is authorized to waive when the agent acts without explaining the rule and consequences first.

## Gist & Examples

TLDR: explain rule conflicts before an override, then follow the operator's informed choice within its scope, for code quality.

**Before (today):** The operator says “put it in the main checkout” while `worktree_policy` selects worktrees. The agent guesses what “main checkout” means and writes in the primary checkout, leaving it on a task branch.

**After (this plan):** The agent names the configured worktree placement, explains that a worktree can still land on the base branch, and asks whether the operator means the primary checkout. If the operator explicitly chooses the primary checkout after hearing the consequences, the agent follows that choice for the run. The same rule applies to any instruction the operator is authorized to waive. A direct request alone does not prove informed consent. Consent applies only to the identified instruction, deviation, consequences, and scope. A materially different choice needs a fresh explanation and consent.

## Outcome

An agent resolves conflicts with instructions the operator is authorized to waive by explaining the rule and consequences, then following the operator's informed choice for its stated scope.

- An ambiguous “main checkout” request is clarified before any tracked write.
- An explicit informed override controls only the identified action and scope; materially different conflicts require fresh consent.
- Higher-priority instructions and rules that prohibit an override or prescribe an exception path continue to govern.

Gate delta: add one cross-cutting consent step that may pause a requested deviation; admission witness: docs/history/questions/answered/2026-12-08-main-checkout-placement-clarification.md; expected catch: each requested override of an instruction the operator is authorized to waive; false-positive cost: one concise explanation and clarification; review by 2027-03-08; no new validator or landing refusal. Blocking review layer: existing plan review, supported by the same answered question record.

## Assumptions

- `AGENTS.md` is the canonical home because no current section resolves user requests to deviate from instructions the operator may waive. `Agent-Specific Runtime Safety` covers host changes, and `Bounded repair` covers only blocked-gate recovery.
- Consent can waive only an instruction whose source permits operator override; consent cannot replace an explicit exception path or override a higher-priority instruction.
- This is a prose-only workflow change; validate with required text, budget, and hygiene checks without adding or running a test suite.

Decision points requiring a grill: explicit informed consent resolves any instruction conflict the operator is authorized to waive for its stated scope; source: operator response to the follow-up clarification; date 2026-12-08; affects: Outcome, Assumptions, Task 1.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the rule identifies when the operator may override an instruction and preserves higher-priority requirements and mandatory exception paths.
- Clarity: it states the conflict, default, consequences, consent evidence, scope limit, and no-repeat boundary in plain language.
- Consistency: `Bounded repair` and the Project worktree policy point to the general rule without duplicating it or contradicting it.

**Done when:**
- The general override rule is recorded in `AGENTS.md` and covers every instruction the operator is authorized to waive.
- The blocked-gate rule and the worktree placement policy reference it accurately.
- The question record and plan prompt preserve the operator's broadened direction.
- The backlog origin remains while the plan is open and is deleted in the same archive change that completes it; the completed plan and question record retain the incident history.
- A direct request without acknowledgment of the specific rule and consequences does not count as informed consent; a prior consent does not cover a materially different deviation.
- Consent does not bypass a prohibition or required exception path.
- Focused review has no unresolved blocking finding, and text, byte-budget, and hygiene checks pass.

**Ship when:** none; repository instruction update only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Instructions and policy:**
- `AGENTS.md` (Task 1)
- `agents/skills/execute-plan/worktree-first.md` (Task 1)

**Decision and routing records:**
- `docs/history/questions/answered/2026-12-08-main-checkout-placement-clarification.md` (Task 1)
- `docs/history/prompts/plan/2026-12-08-main-checkout-placement-clarification.md` (Task 1)
- `docs/history/backlog/2026-12-08-main-checkout-request-conflicts-with-placement.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above when the causal link to a plan task is clear. If the link is weak or speculative, reject the finding as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/agents-best-practices/references/system-prompts-instructions.md`; reason: it is a general reference example and does not own this repository's operator authority rule.
- Validators, hooks, and landing scripts; reason: the selected remedy is an instruction clarification.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched || { echo 'em-dash check failed' >&2; exit 1; }
python3 scripts/skill_text_budget.py --check || { echo 'skill-text budget check failed' >&2; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo 'public-hygiene check failed' >&2; exit 1; }
git diff --check || { echo 'git diff check failed' >&2; exit 1; }
```

### Task 1: Define informed overrides for waivable instructions

Context surface: Terms, this task, and the instruction hierarchy in `agents/skills/agents-best-practices/references/system-prompts-instructions.md` as evidence for preserving higher-priority instructions; do not copy that reference's general content into this repository rule.

Files:
- `AGENTS.md`
- `agents/skills/execute-plan/worktree-first.md`
- `docs/history/questions/answered/2026-12-08-main-checkout-placement-clarification.md`
- `docs/history/prompts/plan/2026-12-08-main-checkout-placement-clarification.md`
- `docs/history/backlog/2026-12-08-main-checkout-request-conflicts-with-placement.md`

- [x] Add a concise general rule to `AGENTS.md` for any instruction the operator is authorized to waive. Resolve the instruction hierarchy and waiver authority first. Identify the instruction, state the default, and explain material consequences. A direct request alone is not informed consent unless the operator has already acknowledged the same instruction, deviation, consequences, and scope. Ask for explicit informed consent when any is missing. Honor the choice only within that scope without asking again. Require fresh consent when the instruction, deviation, consequences, or scope materially changes. Consent alone does not override higher-priority instructions, defeat a prohibition, or replace a required exception path. Name the absence of an existing home: `Agent-Specific Runtime Safety` covers host changes, and `Bounded repair` covers blocked-gate recovery, so neither covers general operator-waivable instruction conflicts. Cite the answered question as the admission witness, with expected catch frequency, false-positive cost, and review date.
- [x] Adjust `Bounded repair` to clarify that its existing lane-scoped direction is not a blanket override. A request to exceed that scope uses the informed-override rule only where the governing instruction permits operator override; it does not bypass planning, admission, or review requirements.
- [x] Add a short pointer in the Project worktree policy to apply the general rule before writing when a user's location wording conflicts with `worktree_policy`; state that a worktree can land on the base branch and follow the operator's informed placement choice.
- [x] Record the operator's follow-up direction verbatim in the question file. Replace its narrow “workspace and workflow rules” summary with the approved scope: any instruction the operator is authorized to waive. Update the investigation prompt and backlog candidate direction to match, keeping the checkout incident as the motivating example.
- [x] Keep the backlog origin while the plan is open. Delete it in the same archive change that completes the plan, per `agents/skills/plans/plan-lifecycle.md`; retain the incident history in the completed plan and question record.
- [x] Verify these observable cases: given an ambiguous “main checkout” request under `worktree_policy = "worktrees"`, expect an explanation that a worktree can land on the base branch and a question before writing; given a direct primary-checkout request without acknowledgment of the policy and consequences, expect no write until the agent explains and receives informed consent; given explicit informed consent for that same choice, expect the agent to honor it for that run without repeating the question; given a materially different instruction or scope, expect fresh disclosure and consent; given a rule that forbids override or requires an exception path, expect the agent to follow that path or stop.
- [x] Verify the resulting prose adds no permission to violate higher-priority instructions or bypass a mandatory exception path; run all Validation Commands. The final plan review covers the full change.

## Disposition of migrated backlog items

`docs/history/backlog/2026-12-08-main-checkout-request-conflicts-with-placement.md` was completed by this plan and deleted in the archive commit.

## Disposition of question file

- Resolution: operator.
- Operator answer: “1”; the operator approved informed consent for any instruction they are authorized to waive, with the scope and limits recorded in `docs/history/questions/answered/2026-12-08-main-checkout-placement-clarification.md`.
- Deciding commit: `26dd4cb1261d12b0d7051b504279220426c32f80` (`docs: prevent uninformed instruction overrides`), which recorded the operator's broadened direction and the informed-override rule.
