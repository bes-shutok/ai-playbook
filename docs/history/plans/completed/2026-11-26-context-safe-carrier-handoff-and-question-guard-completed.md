# Plan: Context-safe carrier handoff and unanswered-question guard

Backlog origins (scope of record):
- docs/history/backlog/2026-11-25-operator-payload-terminal-stop-idles-continuation.md
- docs/history/backlog/2026-11-25-decline-deletes-records-unanswered-question-decides.md
Driving force: efficiency
Surface: docs/maintenance/operator-directives.md, agents/skills/maintenance/zcode-recurring-recipe.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/root-cause/question-standard.md, docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md
Plan review record: .ai-playbook/reviews/2026-11-26-plan-review-context-safe-carrier-handoff-and-question-guard-r*.md
Execution budget: 2.5h total, largest task 1.5h
Executed: yes (fe86abc5b185ed3002a8a2e7cfde482f2cead780)

## Terms

- **One-unit carrier session:** an operator-armed maintenance session that completes at most one work unit before handing off.
- **Handoff:** the durable queue and park context plus a successor request that lets a later session continue with fresh context.
- **Question target:** a repo-relative path named in a question file's `for:` list.

## Why

The one-unit stop protects sessions from context exhaustion, but the following slot does not have a consistent handoff contract. Separately, a decline can remove records that an unanswered operator question still names because the question lifecycle owner does not protect its targets.

Root-cause family: Family D (single source of truth). The session payloads and successor rules lack one shared handoff contract, and the question owner and decline reader disagree about target lifecycle. The existing `Why` section carries this cause explanation.

Cause chain:

| Link | Evidence |
|---|---|
| Observed | The two origins record eight one-shot sessions that completed at most one unit and left most of the quota unused, plus a decline that deleted records still named by an unanswered question. |
| Mechanism | The one-unit payload protects context but does not say what durable handoff the next slot consumes. The question standard owns `for:` targets but has no retention rule, while the decline instruction deletes them. |
| Deepest why | The operator-ask payloads, successor machinery, question owner, and decline reader evolved as separate authorities and each assumed another surface owned the seam. |
| Fix level | Cause: define the handoff in the existing directive and current session readers, and define question target retention in the question owner with a decline reference. |

Options and backward check: keep the one-unit cap and add the handoff and lifecycle rules (cause, selected by the answered operator decision); remove the one-unit cap and continue indefinitely in-session (mechanism, rejected because the operator named context exhaustion as the root cause); add a blocking validator or new state (mechanism, rejected because existing text owners and the existing context and question readers suffice); or do nothing (symptom, rejected because neither witnessed failure changes). The selected option addresses both witnessed failures and leaves the one-unit cap intact.

Machinery admission: the answered operator decision explicitly approves the lifecycle guard and context-safe handoff. Expected catch frequency is each one-shot carrier completion and each decline that would consume a target of an unanswered question. False-positive cost is one bounded read of the existing queue and park state or question target list. Review by 2027-02-21.

## Gist & Examples

TLDR: make each one-unit carrier hand off durable work to the next slot and protect unanswered question targets, for efficiency.

Before: a carrier finishes its one unit without a consistent next-slot handoff; a decline can delete files still named by an unanswered question.

After: each one-unit session leaves the existing queue and park context plus a successor request, and the next session consumes that handoff with fresh context. Any in-session continuation follows the existing context-budget checkpoint ladder. An unanswered question keeps its targets until the answer settles them.

## Outcome

One-shot maintenance work can continue across sessions without exceeding the one-unit context guard, and unanswered operator decisions retain the records they still govern.

- A completed one-unit session leaves enough existing state for the next carrier to continue without rediscovering its handoff obligations.
- The authoring and execution blueprints use the same context-budget boundary for any in-session continuation.
- A decline leaves every target named by an unanswered question available until the answer decides its disposition.

Gate delta: add a text-only do-not-delete fence for targets of unanswered questions and a handoff duty to existing session-exit text; reuse the current context-budget checkpoint ladder, queue and park fields, and successor primitives; add no blocking validator, state field, automation primitive, or new blocking review duty.

## Assumptions

- D-18 is the owner for the standing one-unit handoff direction; basis: its current scope covers every maintenance-session exit and explicitly includes unit-capped runs.
- `zcode-recurring-recipe.md` is the current owner for parent re-arm and successor cadence; basis: the `zcode.md` router delegates there.
- The existing context-budget checkpoint ladder and existing queue/park fields are sufficient for the handoff; basis: the question's accepted option and the current execution and maintenance sources.
- The answered operator question applies to this plan once the plan path is added to its `for:` list; basis: the answer names both selected origin rows and the plan scope is those rows.
- No validator behavior changes are needed; the existing question linter checks question syntax and the existing answer predicate checks `for:` membership.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**

- Work conservation: a one-unit session leaves an actionable successor handoff for its remaining work.
- Context safety: no session is instructed to continue indefinitely; any in-session continuation observes the existing context-budget ladder.
- Decision integrity: records named by an unanswered question remain present until the answer settles their disposition.
- Minimality: extend D-18 and existing readers; add no parallel directive, field, primitive, validator, or blocking gate.

**Done when:**

- D-18, the recurring recipe, and both blueprints describe the one-unit handoff and the next-slot consumption path.
- The question standard and decline reader protect all `for:` targets while the answer is empty.
- The answered question file includes the plan and both origins, and the existing linter and readiness check resolve it.
- Every changed skill file remains within its blocking byte budget, with same-file deletion paying for any growth.

**Ship when:** none; the plan changes repository-owned policy and prompt text only.

## Documentation Impact Assessment

Update the existing D-18 record and the current maintenance and root-cause skill owners in this plan. No README or runtime mapping change is needed because no skill name or path changes. Check the relevant Layer 1 and Layer 2 maintenance documentation for a behavior or contract that needs an upkeep update and record the result in the implementation review.

## Review Scope

**Explicit must-fix:**

**Policy and prompt text:**
- `docs/maintenance/operator-directives.md` (D-18)
- `agents/skills/maintenance/zcode-recurring-recipe.md` (successor and re-arm owner)
- `agents/skills/maintenance/template-authoring.md` (authoring carrier handoff and decline reader)
- `agents/skills/maintenance/template-execution.md` (execution carrier handoff)
- `agents/skills/root-cause/question-standard.md` (question target lifecycle)
- `docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md` (answered decision coverage)

**Out of scope; reject unless plan-related:**
- Changes to one-unit session limits or removal of the context guard.
- New scheduler fields, automation primitives, validators, or blocking gates.
- The sibling emission, retention, loop-parent, and work-conservation plans' owned behavior.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/cause_check.py lint-question docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md
scripts/py_guard.sh python3 scripts/cause_check.py answered --repo . docs/history/plans/2026-11-26-context-safe-carrier-handoff-and-question-guard.md
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
```

Also verify the named handoff and lifecycle clauses in their source owners, confirm D-18 remains the only standing directive for this behavior, and compare each skill file's byte budget against its current cap.

### Task 1: Define the one-unit handoff across existing session owners

Context surface: the plan's Terms, Why, Gist & Examples, Outcome, and Assumptions.

Files:
- `docs/maintenance/operator-directives.md`
- `agents/skills/maintenance/zcode-recurring-recipe.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`

Primary class anchors:
- D-18 in `docs/maintenance/operator-directives.md`
- Recurring automation recipe in `agents/skills/maintenance/zcode-recurring-recipe.md`
- Authoring and execution carrier blueprints in their respective template files

- [x] Extend D-18's existing unit-cap and session-exit text with the accepted one-unit handoff direction; do not add a parallel directive row or broaden the one-unit cap. [class: IMPLEMENTATION_REQUIRED]
- [x] Define the handoff in the current recurring recipe using the existing queue census, park records, and successor request; state what the next slot reads and consumes. [class: IMPLEMENTATION_REQUIRED]
- [x] Align both authoring and execution blueprints on the same one-unit handoff, retaining all current successor, park, and closeout ownership. [class: IMPLEMENTATION_REQUIRED]
- [x] Bind any in-session continuation to the existing context-budget checkpoint ladder; add no meter, state field, automation primitive, or new dispatch gate. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the user-visible outcome: after one work unit, the session leaves enough existing state for a fresh-context successor to continue the remaining mandate. [class: MANUAL_REVIEW]
- [x] Keep each changed skill file within its blocking byte budget, paying any added text with deletion in that same file; add no em dashes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` and `bash scripts/scan-public-hygiene.sh`. [class: REPOSITORY_TEST]
- [x] Commit: `docs: define context-safe carrier handoff`

### Task 2: Keep unanswered question targets until disposition

Context surface: the plan's Terms, Why, Outcome, Assumptions, and Task 1's preservation constraints.

Files:
- `agents/skills/root-cause/question-standard.md`
- `agents/skills/maintenance/template-authoring.md`
- `docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md`

Primary class anchors:
- Question file `for:` lifecycle in `agents/skills/root-cause/question-standard.md`
- Decline rule in `agents/skills/maintenance/template-authoring.md`

- [x] State that a question file's targets are not deleted while its answer is empty, and that a decline or other target-consuming deletion records the pending question and leaves disposition to the answer. [class: IMPLEMENTATION_REQUIRED]
- [x] Add the decline rule beside the current dry-exit duty and reference the question-standard owner instead of duplicating its full rule. [class: IMPLEMENTATION_REQUIRED]
- [x] Add this plan path to the answered question's `for:` list while retaining both origin rows; run `scripts/py_guard.sh python3 scripts/cause_check.py answered --repo . docs/history/plans/2026-11-26-context-safe-carrier-handoff-and-question-guard.md` and `scripts/py_guard.sh python3 scripts/cause_check.py lint-question docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the change text-only at the existing owners; add no validator, blocker, schema field, or new question. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `fix: retain unanswered question targets`


## Disposition of question file

- Resolution: operator (docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md, answer present).
- Operator's answer: "Context exhaustion is the root cause: the reason for the one-unit-of-work prompt is that the session cannot compress its own context, and indefinite in-session processing would use all the context and overspend the 5h allowance - treat that as the root cause and design better solutions. Add the question-file lifecycle guard (the operator picked the recommended option)."
- Deciding commit: the squash landing of branch exec/context-safe-carrier-handoff-and-question-guard-t1 onto main (pre-squash head fe86abc5b185ed3002a8a2e7cfde482f2cead780).
- The plan path was removed from the question file's `for:` list in the archive commit; the question file stays, still naming both origin rows, its answer settled.
