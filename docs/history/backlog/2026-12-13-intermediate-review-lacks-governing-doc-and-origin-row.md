---
worth: yes
reason: the per-task intermediate review reads only the task diff and section, so it recommended a change that contradicted the field-defining doc and the origin row; Phase 3 reversed it and a third round merged both, costing two extra fix rounds
where: agents/skills/execute-plan/implementation-loop.md Step 1.2b (Changed context only), agents/skills/execute-plan/subagent-prompts.md intermediate worker template
added: 2026-12-13
seen: 1
level: cause
plan: docs/history/plans/2026-12-13-execute-plan-review-loop-context-and-inline-fix.md
---
# Intermediate review cannot see the doc that defines the rule it is asked to judge

## Observed versus expected

Observed: Step 1.2b told the reviewer to exempt a date prefix in a plan header field. The format doc that defines that field tolerates the prefix and prefers the concrete date, and the origin row said so. Phase 3 round 1 found the contradiction and reverted the change; round 2 asked for the tolerance to be stated. The fix text changed three times for one sentence.

Expected: when a task edits a rule or a defined field, the intermediate review receives the defining doc and the origin row, so its first recommendation already agrees with them.

## Evidence

Step 1.2b limits the worker to the task's `Files:`, its diff, the task section and validation output. The Phase 3 panel gets cause inputs (origin row, investigate entry, `Cause evidence:`) for its design-simplicity worker, so the later gate saw what the earlier one could not.

## Why it keeps happening

The changed-context-only rule keeps intermediate reviews cheap and has no exception for a task whose diff edits a documented rule. One witness.

## Candidate repair

Extend the Step 1.2b context list: when the task closes a backlog row or edits text another doc defines, pass the origin row and the defining doc path to the owning worker, as Phase 3 already does for cause inputs.
