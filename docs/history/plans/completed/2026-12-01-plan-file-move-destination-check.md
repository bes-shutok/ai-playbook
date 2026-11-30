# Plan: Catch Unprepared File-Move Destinations Before Plan Review

Backlog origin: docs/history/backlog/2026-11-25-plans-quality-gate-missing-git-mv-parent-probe.md
Driving force: efficiency
Surface: agents/skills/plans/plan-quality-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/maintenance/development_lessons.md:7024
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-01-plan-review-plan-file-move-destination-check-r*.md
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (6af9712eb)

## Terms

- Destination parent: the directory that must exist before a file can be moved into it.

## Why

Two reviewed plans prescribed moving tracked files into directories that the tasks had not prepared. This repository already records the correction in lesson 495. The plan review checklist points to symbol moves but leaves the file-move case out.

## Gist & Examples

TLDR: Reach the existing move lesson from the current structure check so plans can be followed without an unplanned directory setup.

Before: a task can prescribe a bare move into a missing directory and pass authoring review.
After: the existing review of move steps catches the task and records how the destination directory exists before the move.
Edge cases: an existing directory needs no setup, and an earlier task can supply the directory when a committed file makes it present in the implementing checkout.

## Outcome

Make the existing prerequisite for file moves visible during this repository's plan authoring.

- The witness task names directory creation before its prescribed move.
- Existing verification for moves between code modules stays in the same checklist.

Gate delta: replace and compress the existing movement checklist text to point the existing pre-review pass to a rule already recorded for this repository. No new tool, check stage, validator, refusal class, or external-project requirement.

## Assumptions

- The target checkout owns the missing-parent rule in its development lessons. This repository records it under lesson 495 in `docs/maintenance/development_lessons.md`. Another repository without that rule acquires no requirement from this change.
- A scratch probe reproduced the return code 128 with a tracked source and an absent destination parent. Creating that one directory first let the same move succeed.
- The task can rely on a destination already present or on an earlier producer whose committed result places it in the implementing checkout. It needs a directory creation step only when no such producer exists.

Decision points requiring a grill: reuse the existing move checklist and the repository lesson without creating a separate gate, maintenance-selected standing authorization 2026-12-01, Task 1.

## Standing constraints

- Keep the existing symbol-move test-tree audit and same-commit retargeting. Compress its examples and explanation to pay for the reference.
- Prove command behavior in a scratch Git repository. Keep the worktree and index used for execution outside the replay.

## Evaluation Criteria

**Quality dimensions:**

- Executability: the source of each required destination directory is explicit before the move.
- Simplicity: the revised checklist uses the existing lesson and shrinks the edited file.

**Done when:**

- The original moves, an already existing destination, and a destination present through an earlier committed task have the expected plan-authoring outcomes.

**Ship when:**

- The revised review instructions reach the existing skill deployment path.

## Review Scope

**Explicit must-fix:** the affected checklist is in the following module.

**Production code:**

- `agents/skills/plans/plan-quality-gate.md` (Task 1)

**Tests:** none declared. Replay the authoring examples and run the existing text checks.

**Plan-related extension:** include regressions in the touched move checklist or linked lesson.

**Out of scope; reject unless plan-related:** changing readiness code, adding a new review duty, and editing archive procedures.

## Validation Commands

Capture `TASK_BASE` before editing the task-owned file.

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$TASK_BASE" -- agents/skills/plans/plan-quality-gate.md
bash scripts/scan-public-hygiene.sh
git diff --check "$TASK_BASE" -- agents/skills/plans/plan-quality-gate.md
```

### Task 1: Connect the move checklist to the existing lesson

Context surface: Terms, Standing constraints, Symbol-move patch audit, and lesson 495.

Files:

- `agents/skills/plans/plan-quality-gate.md`

- [x] Given a prescribed move to an absent parent with no earlier setup, expects the authoring pass to require that task to establish the directory before the move. Replay the normal authoring path up to first review using a file-only move with no symbol changes. In scratch, replay a tracked file moved to a missing parent, then repeat after explicitly creating the parent in the same task placement.
- [x] Given a destination already present in the implementing checkout, including one supplied by an earlier landed task with a committed file below it, expects the plan to use it without another creation step. Given an earlier task that created only an empty directory in its own worktree, expects explicit creation in the implementing task.
- [x] Given a symbol moving between modules, expects the existing audit still to find both patch idioms and require retargeting in the same commit.
- [x] Rewrite the Symbol-move patch audit bullet in the existing structural check. Keep the whole-test-tree search, every patch idiom including the two named examples, and same-commit retargeting. Replace the repeated consequence explanation with a repository-specific pointer to lesson 495. Give prescribed file moves their own predicate within that same bullet when the target checkout owns the missing-parent lesson, including when no symbols move. Connect it from the existing pre-review pass before the first review launch. Leave the existing review sequence for other repositories unchanged.
- [x] Run the validation commands and verify the edited file has a net byte reduction. (Verified; reduction target unreachable, deviation recorded: +89 B floor after maximal authorized compression, lines -3, budget gate 0 blocking; 1.2b adjudicated acceptable-with-record.)
- [x] Commit: `plans: surface the existing file-move prerequisite before review`
