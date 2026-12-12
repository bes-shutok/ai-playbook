# Plan: Include Runtime Deployment Scope in Script Tasks

Backlog origin: docs/history/backlog/2026-12-07-runtime-manifest-plan-scope-gap.md
Driving force: efficiency
Surface: agents/skills/plans/task-design.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-07-runtime-manifest-sibling-question.md
Plan review record: .ai-playbook/reviews/2026-12-11-plan-review-runtime-manifest-plan-scope-gap-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (ac88ccb0ffbdd8a206e7fa0e8e5497c0e8f6e1c2)

## Terms

- **Runtime manifest:** a repository file that lists scripts deployed to a runtime home.
- **Runtime-imported sibling:** a local script module imported by a deployed entry script.
- **Import-closure verifier:** a repository check that confirms each deployed entry has all local modules it imports.
- **Deployment verifier:** the repository's check for deployed files and their import closure.
- **Task scope:** the plan task's `Files:` list and its required validation.

## Why

A plan that adds a local script module can omit the runtime manifest and deployment check. The module then stays out of the deployed home even when deployed entry scripts import it. A conditional task-design rule can keep that deployment work in scope.

## Gist & Examples

TLDR: Require affected script tasks to include deployment scope and verification, so deployment omissions are caught early through the force of efficiency.

Before: Task-design guidance covers tests, investigation, and domain extraction. It does not say to include the runtime manifest and deploy verification when a task adds a module that a deployed entry script imports.

After: A new section in `task-design.md` requires affected tasks to list the matching manifest entry and run the repository's deployer and import-closure verifier.

Edge cases: The rule applies only when a repository deploys scripts through an explicit runtime manifest and the changed script is imported by a deployed entry. It does not change deployment behavior.

## Outcome

Plan tasks that add or split a runtime-imported script include the deployment manifest and verification in their scope.

- A task that adds or splits a script imported by a deployed entry lists the matching manifest entry in `Files:`.
- The same task requires the repository's deployer and import-closure verifier in validation.
- Other plan tasks and deployment tools keep their current behavior.

Gate delta: Add one conditional, non-blocking duty sentence (machinery), backed by the answered operator question. Expected catch: each plan task that adds or splits a runtime-imported script in a manifest-based deployment. False-positive cost: one manifest entry and deploy verification on a matching task. Review date: 2027-03-08. No blocking gate, new script, field, record type, or machinery removal.

## Assumptions

- assume the duty needs a new `Runtime deployment scope` section; basis: `Investigation Quality Requirements` owns evidence tracing, `TDD Task Ordering` owns test sequence, and `DDD Extraction` owns domain-type extraction, so none can hold deployment-scope rules.
- assume the shared skill names the manifest, deployer, and verifier by role rather than by path; basis: AGENTS.md bars project-specific identifiers in public skills and the approved question selects a shared rule.
- assume no change to the deployer, verifier, or runtime manifest is needed; basis: the origin describes a planning-scope omission and the approved option adds guidance only.
- assume one prose-only task with focused text validation is sufficient; basis: the scope is one conditional duty sentence in `task-design.md`.
Decision points requiring a grill: Use one conditional shared task-design duty and leave deployer and verifier behavior unchanged (decision, source: operator answer `"1"` in `docs/history/questions/answered/2026-12-07-runtime-manifest-sibling-question.md`; date: 2026-12-08; sections: Outcome and Task 1).

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a task that adds or splits a runtime-imported script lists its manifest entry and deployment verification.
- Scope: tasks without that deployment condition are unaffected; shared skill prose contains no project-specific paths or commands.

**Done when:**
- `task-design.md` states the conditional manifest and deployment-verification duty.
- The focused skill-text budget gate, public-hygiene scan, and em-dash check pass.

**Ship when:** none stated.

## Review Scope

**Explicit must-fix:**

**Production code:**
- `agents/skills/plans/task-design.md` (Task 1)

**Tests:**
- No supporting test file is declared. Select focused validation from repository evidence during execution.

**Plan-related extension:** implementation and review may change files not listed above only when causally related to this plan.

**Out of scope; reject unless plan-related:**
- `scripts/deploy_runtime_helpers.sh` and `scripts/verify_runtime_deployment.py`; reason: the approved scope adds planning guidance and changes no deployment behavior.
- `scripts/runtime-scripts.list`; reason: no deployment entry is needed for this documentation change.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh touched
```

### Task 1: Require deployment scope for runtime-imported scripts

Context surface: the plan's Terms, this task, and the assumptions that keep the rule conditional and generic.

Files:
- `agents/skills/plans/task-design.md`

- [x] Add a `Runtime deployment scope` section with one duty sentence. Given a repository with an explicit runtime manifest and a task that adds or splits a script imported by a deployed entry, expects the task to include the matching manifest entry in `Files:` and require the repository's deployer and import-closure verifier in validation. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the sentence conditional and generic. Add no project-specific path, command, gate, script, or deployment behavior. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the focused skill-text budget gate, public-hygiene scan, and em-dash check. [class: REPOSITORY_TEST]
- [x] Commit: `docs: include runtime deployment in plan task scope`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-07-runtime-manifest-plan-scope-gap.md`: implemented by this plan's task-design guidance; deleted in the same archive commit.

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-07-runtime-manifest-sibling-question.md`.
- Resolution: operator (answered 2026-12-08); the operator's answer, verbatim: "1".
- Deciding commit: `1f63da846db556f85856056374a52b227d58602b` (the answer-recording commit).
- The answered question stays in place because it approves shared machinery; its `for:` list is now empty.
