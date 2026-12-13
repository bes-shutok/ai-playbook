# Plan: Continue authoring after declining a merge

Backlog origin: docs/history/backlog/2026-12-14-resume-after-scoped-answer.md
Driving force: code-quality
Surface: agents/skills/answer/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/answer/SKILL.md:41, 48b225a61
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-14-plan-review-resume-after-scoped-answer-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (1654b99c7055afbdf2be18648cf5e7ec4a47bd65)

## Terms

The caller is the workflow that asked the question. Disposition means handling the question file under its existing rules.

## Why

A refusal about merging interrupted the active task. Stage 4 handles the file. The interruption rule in maintenance/decisions.md line 33 already preserves the directive. The caller still owns continuation. A scoped example would have kept the original request in view. Removing recording would lose the decision. A fresh queue survey after landing would miss this earlier interruption.

## Gist & Examples

TLDR: Continue authoring after declining a merge.

Before: The file can be closed while the active task is unfinished.
After: The example declines a merge and returns the unfinished task to its caller.
Edge cases: An explicit stop ends work. A hold still prevents the next action.

## Outcome

Gate delta: Replace text in one existing paragraph. Add no checks. Pause for a cause review if the example needs a new duty or changes shared behavior.

## Assumptions

The example illustrates an existing permission. Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Clarity. The example declines a merge and returns the unfinished task to its caller.
- Safety. An explicit stop ends work. A hold still prevents the next action.

**Done when**

- Both positive and negative examples give the expected results.
- The edit adds no instruction lines and keeps the file within budget.

## Review Scope

**Explicit must-fix**

- Task 1 covers `agents/skills/answer/SKILL.md`.

**Plan-related extension**

Check the caller boundary in the examples.

**Out of scope**

Changes to runtime code, permissions, scheduling or other skills.

## Validation Commands

```bash
git diff --check HEAD -- agents/skills/answer/SKILL.md
git diff --numstat HEAD -- agents/skills/answer/SKILL.md
```

### Task 1: Continue authoring after declining a merge

Context surface: agents/skills/plans/plan-lifecycle.md Question-file closeout and agents/skills/maintenance/decisions.md continuation rules.

Files:
- `agents/skills/answer/SKILL.md`

- [x] Read how-to-write-skills. Compare the current example coverage with the cases below. Replace the redundant Stage 4 referral sentence immediately before the served definition with a maintenance example. Keep the later explicit link and both disposition duties. For example, “After handling the reply, ‘no’ to offering a squash merge leaves the caller’s authoring task active. ‘Stop authoring’ ends it.” Leave permission and scheduling with the caller. Trim adjacent wording in the same paragraph if necessary to keep the byte budget. [class: IMPLEMENTATION_REQUIRED]
- [x] Replay the clarification in docs/history/questions/2026-12-13-primary-placement-dirty-tree-operator-override.md with live linked work. Expect the answer recorded, the question kept open and authoring resumed under existing guards. Keep the task branch and exclude the proposed squash option. Repeat with all references served. Apply normal disposal and return to the caller. Replay “why?” without recording an answer, a correction to limit scope, and “stop authoring”. Expect explanation with the question open, revised scope and cancellation respectively. Repeat with a quota hold and a timed request. Expect pause and scheduling respectively. Compare before and after in isolated sample contexts. Run the validation commands before committing. Expect no whitespace errors and no net line growth. Follow the skill authoring review and discovery checks. [class: IMPLEMENTATION_REQUIRED]

## Disposition

Task 1 replaced the redundant referral sentence with a scoped answer example. The example keeps the caller's authoring task active after a merge-option refusal and makes an explicit stop distinct. Phase 2 validation passed. Phase 3 review r1 found no issues. The reviewers traced the written rules and isolated scenarios; live answer recording, question disposition, caller re-entry, quota pauses, and scheduling were not exercised. Review record: `.ai-playbook/reviews/2026-12-14-resume-after-scoped-answer-code-review-r1.md`.

## Disposition of question file

None; no question file lists this plan in its `for:` field. The question file used as task input concerns a different plan. Resolution: lean. Deciding commit: the archive commit of this plan.
