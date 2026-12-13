# Plan: Put review rules under the heading that runs them

Backlog origin: docs/history/backlog/2026-12-12-catalog-rule-under-wrong-phase-heading-never-fires.md
Driving force: code-quality
Surface: agents/skills/how-to-write-skills/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/how-to-write-skills/SKILL.md:217, 813055094
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-13-plan-review-catalog-rule-placement-check-r*.md
Execution budget: 0.75h total, largest task 0.25h
Executed: yes

## Terms

- Lens: a list of checks used to review a change.
- Phase: a group of checks that runs under a stated condition.
- Pattern tag: the label a reviewer uses to cite a check.

## Why

A prose check first appeared in a phase that skipped comment-only changes. The review round had to move it to the phase that reads changed prose and give it a pattern tag. The guide for writing lens rules explains what belongs in a lens but omits how to match a rule to the condition that runs it.

## Gist & Examples

TLDR: Show rule authors how to match a check to its run condition and give it a label, so reviewers apply and cite it.

Before: A check for unclear comments can sit under a phase that skips comment-only changes.
After: The existing guide for writing lens rules shows how to place a comment check under the phase that reads changed prose and how to label it.
Edge cases: For a lens with one run condition, the example uses the existing condition for the whole lens. It adds no phase.

## Outcome

Make the existing guide show how to place and label a review rule.

- Authors can trace a rule from the change it targets to the condition that runs it.
- Reviewers have a tag to cite when they report a finding.

Gate delta: none. Replace one existing catalog guidance line with one line that includes an example. The example adds no mandatory declaration, review duty, automated check, or receipt.

## Assumptions

- Use the existing Shared Library Skill guidance in the skill-writing guide. It already describes the contents of a lens. Putting the guidance in the documentation lens would cover only one lens. Putting it in panel selection would reach reviewers after authors place the rules. Removing the phase split would make missing-documentation checks run on changes outside their scope.
- Keep the existing split between lens contents and review execution. The original comments and third-party claims are already in the prose phase in commit `813055094`. The existing phase and tag guidance inside the documentation lens makes a missing runtime phase an unlikely cause. The origin records an incorrect placement during authoring. The seven other records that name the guide concern different checks and conventions. The new example addresses the catalog-placement witness.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Correctness. For a check about unclear comments, the given run condition admits changed comments and the tag can identify a finding.
- Maintainability. A lens with one run condition can use it without adding a heading. The guidance has one home.

**Done when**

- One edited line still limits the lens to checks and excludes execution instructions and output formats. It shows the relation among a rule, its run condition, and its tag.
- The existing checks for review catalog structure, text size, punctuation, and public text pass.

## Review Scope

**Explicit must-fix**

- `agents/skills/how-to-write-skills/SKILL.md` (Task 1)

**Plan-related extension**

Treat a result as in scope when it repairs behavior changed by this task.

**Out of scope**

- Changes to lens run conditions, panel selection, and validators.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/check_review_agent_portability.py
scripts/py_guard.sh python3 scripts/test_review_agent_doors.py
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines -- agents/skills/how-to-write-skills/SKILL.md
bash scripts/scan-public-hygiene.sh
```

### Task 1: Show where a review rule runs

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/how-to-write-skills/SKILL.md`

- [x] Replace the existing catalog-content bullet under Shared Library Skill with a single bullet. Keep the guidance to put checks in lens files and keep execution instructions and output formats outside those files. Illustrate how a check fits the existing run condition for its phase or lens and how it carries a pattern tag. [class: IMPLEMENTATION_REQUIRED]
- [x] Replay the backlog example against the guidance. Given a comment-only change and a clarity check placed under the missing-documentation phase, expect the placement example to lead to the changed-prose phase and the tag `documentation#prose-class-doc-unclear` from the existing class-comment example. Reject a valid tag under the wrong phase and a missing tag under the right phase. For a single-condition lens, expect the example to accept its existing condition. Run the existing validation commands. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- Former backlog path: `docs/history/backlog/2026-12-12-catalog-rule-under-wrong-phase-heading-never-fires.md`. Promoted by this plan; the backlog file is deleted in the completion commit.
- Execution commit: `ed6d921f8` on `exec/catalog-rule-placement-check-t1`. Validation scripts passed in the worktree.
- No rejected follow-up rulings.

## Disposition of question file

- Resolution: lean (no operator answer needed).
- Question files: none list this plan; no question file to close.
- Deciding commit: `ed6d921f8`.
