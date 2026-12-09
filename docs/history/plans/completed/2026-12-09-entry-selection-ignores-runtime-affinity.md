# Plan: Required-agent-type-aware maintenance selection

Backlog origin: docs/history/backlog/2026-12-06-entry-selection-ignores-runtime-affinity.md
Driving force: code-quality
Surface: projects/.ai-playbook/agent-runtime-layout.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/investigate/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-09-runtime-affinity-contract-composition.md
Plan review record: .ai-playbook/reviews/2026-12-09-plan-review-entry-selection-ignores-runtime-affinity-r*.md
Execution budget: 4.0h total, largest task 0.5h
Executed: yes (828f3addba2e56589b2ba55cf112e1e0ea46967c)

## Terms

- **Required runtime**: the canonical runtime named by `Required agent type`, or inferred from explicit runtime-specific tool names when the field is absent.
- **Affinity-held**: a selection skip that names the required runtime and leaves work available to a compatible session.
- **Runtime surface**: the runtime-specific primitives named by an overlay or by a prompt entry's work description.

## Why

Maintenance selection orders work by urgency and claims but does not check whether the selecting runtime matches the work's `Required agent type`. A session can therefore author or execute runtime-bound work secondhand and pass the same mismatch to the next session. This plan follows the dispatch instructions in `docs/history/prompts/plan/2026-12-09-entry-selection-ignores-runtime-affinity.md` and the origin it names.

## Gist & Examples

TLDR: hold work for its required runtime, because code-quality improves when selection checks the existing runtime label.

Before: a Codex session can select an entry whose work names a Claude-only tool and proceed as if it were eligible. After: the entry's `Required agent type` is Claude, so the shared contract holds it for a Claude session. Runtime-neutral work remains eligible to every supported runtime.

## Outcome

Maintenance work is selected only by a session compatible with its resolved `Required agent type`.

- Runtime mismatches are recorded as affinity-held skips that name the required runtime.
- The existing `Required agent type` field is the only runtime label on origins, plans, and prompt entries; when it is absent, selection may infer a runtime from explicit tool names in the prompt text.
- The explicit field takes precedence over prose, and the shared contract owns this resolution rule for every consumer.
- Plans carry the same `Required agent type` metadata when their execution requires a runtime.

Gate delta: add one selection hold for runtime mismatch and extend the existing `Required agent type` field to prompt entries, priced by the answered admission witnesses `docs/history/questions/answered/2026-12-06-entry-selection-runtime-affinity-duty.md` and `docs/history/questions/2026-12-09-runtime-affinity-contract-composition.md`; expected catch is each cross-runtime selection of runtime-bound work, false-positive cost is one affinity-held skip report per misclassified candidate while that unit waits for a matching session, and review date is 2027-03-06; no second runtime label, state field, validator, or guard is added; the existing focused review, byte-budget, and hygiene checks remain blocking.

## Assumptions

- assume the existing `Required agent type` field is the only structured runtime requirement; no parallel `Affinity` field or tag is introduced. Basis: the operator's 2026-12-09 answer.
- assume an unrecognized explicit `Required agent type` value is invalid metadata and stays held; basis: `projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract.
- assume entries with no explicit runtime-specific requirement remain eligible in every supported runtime; basis: `projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract.
- assume runtime identity is supplied by the active session and normalized through the existing runtime inventory; basis: `projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract.
- assume prose tool names are a fallback only when `Required agent type` is absent, and the explicit field wins on conflict; basis: the approved affinity decision and the operator's 2026-12-09 answer.
Decision points requiring a grill: none remain.

## Standing constraints

- Extend the existing sections named by each task. Do not add a separate guard or scheduler state field.
- Keep each skill file within its byte cap; when wording grows past a cap, delete equivalent bytes in that same file and change.
- Run focused review, the skill-text byte-budget check, and the public-hygiene scan over the full change.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a runtime mismatch is held with the required runtime named, while work with no runtime-specific requirement remains eligible.
- Clarity: prompt entries use the existing field, and selection uses it before inferring a runtime from explicit tool names in prose.
- Maintainability: one shared contract resolves the existing field and fallback without a second label, guard, or state field.

**Done when:**
- All three approved arms are present in their owning sections and the full change passes focused review, the byte-budget check, and the hygiene scan.

**Ship when:** none; this is a repository-only change.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope:

**Production code and operative instructions:**
- `projects/.ai-playbook/agent-runtime-layout.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/maintenance/template-authoring.md` (Tasks 1 and 3)
- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/investigate/SKILL.md` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above when the change implements a task, fixes a regression introduced by the work, closes wiring implied by these instructions, or contradicts a contract they alter. Otherwise, reject the finding as out of scope with a reason.

## Validation Commands

```bash
python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh file projects/.ai-playbook/agent-runtime-layout.md agents/skills/maintenance/decisions.md agents/skills/maintenance/template-authoring.md agents/skills/maintenance/template-execution.md agents/skills/investigate/SKILL.md
```

Run a focused `doing-code-review` panel over the full implementation delta. Run the plans skill's readiness gate before delivery. No test suite is named because this plan changes only Markdown instructions.

## Execution note (2026-12-09)

Executed in worktree exec/entry-selection-ignores-runtime-affinity-t1 on branch exec/entry-selection-ignores-runtime-affinity, base `66a9ab025`. Tasks 1-3 implemented as this plan's three prescribed per-task commits `3ff4ca7e1`, `518aa3191`, and `828f3addba2e56589b2ba55cf112e1e0ea46967c` (tip), five files, +25/-15.

One declared execution-time composition: Task 1's authoring-mirror sentence and Task 3's plan-metadata-carry sentence landed as one insertion in the shared template-authoring.md paragraph, committed in the Task-3 commit. The focused review panel adjudicated the composition faithful on four evidence points: both duties present verbatim; this plan's Review Scope maps that file to Tasks 1 and 3 and pins only commit subjects (all three match exactly); the fidelity bar is met; the operator's 2026-12-09 composition answer favors composing into existing artifacts. The panel's residual Low traceability note (per-task commits or a commit-body note for future multi-duty edits to a one-line paragraph) triaged accepted with no fold owed.

Two rider repairs to this plan file: the `Plan review record:` line's placeholder date replaced with the real r-series path (an authoring-landing defect, out of the reviewed delta), and the 14 task checkboxes ticked on completion.

Panels: focused r1 doing-code-review over the full delta, verdict ready=yes, counts 0 critical, 0 high, 0 medium, 1 Low. Plan review of record: the r7 round (ready=yes, all five lenses clean). Validation: budget gate exit 0 with 0 ceiling breaches and no cap class flipping advisory to ceiling, em-dash clean on all five files, hygiene scan PASS, sentence-length advisory counts identical base-to-head on all five files. Total growth +2236 bytes across the five surfaces. Zero new lessons. Budget OUTCOME: pass.

This archive commit deletes the origin row `docs/history/backlog/2026-12-06-entry-selection-ignores-runtime-affinity.md` in the same commit.

### Task 1: Apply runtime affinity during maintenance selection

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `projects/.ai-playbook/agent-runtime-layout.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`

- [x] Extend the shared contract so `Required agent type` is the only structured runtime label on origins, plans, and prompt entries; given a runtime mismatch, expect every consumer to use the same compatibility rule. [class: IMPLEMENTATION_REQUIRED]
- [x] When the field is absent, infer a required runtime only from explicit runtime-specific tool names in prompt text; given a conflict between the field and prose, expect the field to control. [class: IMPLEMENTATION_REQUIRED]
- [x] Treat an unrecognized explicit `Required agent type` value as invalid metadata that remains held; given an unsupported value, expect selection to report it and never treat the work as runtime-neutral. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep work with no explicit runtime-specific requirement eligible; given such work, expect no affinity hold. [class: IMPLEMENTATION_REQUIRED]
- [x] Mirror the same decision at authoring and execution entry points so neither blueprint can bypass the selection rule. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the existing runtime identity contract and urgency ordering intact; add no guard, state field, or independent runtime detector. [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the shared contract's absent-field rule to cover the prose fallback, while keeping work with no runtime-specific requirement eligible everywhere. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: hold maintenance work for matching runtimes` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Reuse the runtime field on prompt entries

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/investigate/SKILL.md`

- [x] Extend the prompt-entry format with optional `Required agent type` metadata, using canonical runtime IDs; given runtime-bound work, expect the emitting workflow to write its required runtime. [class: IMPLEMENTATION_REQUIRED]
- [x] Preserve the existing prompt-entry shape when the field is absent; given no explicit runtime-specific tool requirement, expect the entry to remain eligible everywhere. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: reuse runtime requirement in prompt entries` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Carry the runtime field into plans

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/template-authoring.md`

- [x] Extend the existing authoring blueprint so a plan that requires a specific runtime carries it in `Required agent type` metadata; given such a plan, expect the same field to reach execution. [class: IMPLEMENTATION_REQUIRED]
- [x] Leave plans with no cross-runtime execution requirement unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: carry required runtime in plan metadata` [class: IMPLEMENTATION_REQUIRED]
