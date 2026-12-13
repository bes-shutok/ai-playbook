# Plan: Explain a worker choice that affects users

Backlog origin: docs/history/backlog/2026-12-14-surface-material-worker-decisions.md
Driving force: code-quality
Surface: agents/skills/done/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/execute-plan/subagent-prompts.md:41, 867f8ed7e
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-14-plan-review-surface-material-worker-decisions-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (aa3ceb37e)

## Terms

A worker carries out one task. A deviation is a departure from the approved plan.

## Why

Rule 8 records choices. Rule 12 limits the worker reply. A parent can mistake a compliant choice for routine detail. Removing the cap would expand every reply. A project summary example can use an existing log without changing the report contract.

## Gist & Examples

TLDR: Explain a worker choice that affects users.

Before: The project summary example only shows repository state.
After: A sample report explains a compatibility choice alongside the commit outcome.
Edge cases: Keep routine detail private. Distinguish missing evidence from a confirmed deviation.

## Outcome

Gate delta: Replace text in one existing paragraph. Add no checks. Pause for a cause review if the example needs a new duty or changes shared behavior.

## Assumptions

The example illustrates an existing permission. Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Clarity. A sample report explains a compatibility choice alongside the commit outcome.
- Safety. Keep routine detail private. Distinguish missing evidence from a confirmed deviation.

**Done when**

- Both positive and negative examples give the expected results.
- The edit adds no instruction lines and keeps the file within budget.

## Review Scope

**Explicit must-fix**

- Task 1 covers `agents/skills/done/SKILL.md`.

**Plan-related extension**

Check the caller boundary in the examples.

**Out of scope**

Changes to runtime code, permissions, scheduling or other skills.

## Validation Commands

```bash
git diff --check HEAD -- agents/skills/done/SKILL.md
git diff --numstat HEAD -- agents/skills/done/SKILL.md
```

### Task 1: Explain a worker choice that affects users

Context surface: agents/skills/execute-plan/subagent-prompts.md rules 8 and 12 and agents/skills/execute-plan/agent-logs.md Key decisions.

Files:
- `agents/skills/done/SKILL.md`

- [x] Read how-to-write-skills. Compare the current example coverage with the cases below. In the Project repo bullet retain both placement outcomes. Use a short optional example after the outcome. For example, “We kept the old reader so existing exports still open during migration.” Assume the plan permits either reader and a listed log supplies that reason. Keep the existing limit on log access. Trim adjacent wording in the same paragraph if necessary to keep the byte budget. [class: IMPLEMENTATION_REQUIRED]
- [x] Trace agent-logs.md lines 118 and 164 through done/SKILL.md line 108. Use a final parent review log listed by the caller. Its Key decisions section documents why the worker kept compatibility and the final review confirmed it. Replay with formatting only, then with the choice only in an earlier unlisted implementation log. Keep that log unread. Repeat without supplied evidence. Expect one explanation only in the first report. For an unavailable reason show uncertainty if relevant. Never infer intent or open another log. Replay an unauthorized format change. Keep the deviation visible through rule 12 and the existing approval path. Redact private data in every case. Compare before and after in isolated sample contexts. Run the validation commands before committing. Expect no whitespace errors and no net line growth. Follow the skill authoring review and discovery checks. [class: IMPLEMENTATION_REQUIRED]
