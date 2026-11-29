---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-29-question-for-list-backfill-operative-duty.md
  - docs/history/plans/2026-11-29-question-for-list-backfill-operative-duty.md
answer: "1"
---

# Question: Should the plan-writing instructions carry one added line that says to update the backing question file before the first review round?

## Options

1. Add the line. One sentence in the plan-writing skill tells an authoring session to list the new plan in the question file before the first review round. Cost: a small permanent growth in always-read skill text, approved by this answer. Recommended, because four repeat hits show the lessons file alone does not reach the sessions that need the step.
2. Keep the lessons-file note only. Nothing changes in the skill; a future authoring session hits the same refusal and fixes it late each time. Cost: the same avoidable stop repeats.
3. Put the reminder in the scheduled authoring payload instead of the skill. Cost: it covers dispatched runs only, not interactive asks, and the payload grows more than the one skill line.

## What happened

Four plan-authoring sessions wrote plans whose decision pointed at an answered question file. The readiness check refuses a plan until the plan's own path is listed in that file's `for:` list. Each session learned this at its first pre-review readiness run, not before:

- 2026-11-24, twice: the fix was applied after the stop.
- 2026-11-25: the refusal fired again; lesson 528 was written in `docs/maintenance/development_lessons.md`.
- 2026-11-29: the refusal fired again in the same shape; the fix was applied on the branch before the re-run.

The refusal line: `needs-operator: <question file> does not list <plan> in its for: list`.

## Why it matters

Each hit costs a wasted readiness run and a mid-run restructure of the plan tasks. The remedy is known, takes one small edit, and is still missed, because no always-read instruction carries it.

## What I tried

The cause pass (the repository root-cause method) ran with trigger T1 (Seen is 4 for the surface). The check itself works as built; it was introduced to bind plans to their question files (commit a637b4ac1). The cause is that the duty lives only in the lessons file, which the authoring flow does not read, so every session re-learns the step at the refusal. The fix level is cause: the missing pointer is the deepest link a repository change can reach. No option passes the lean test: any added instruction line grows the harness text, and the lean test needs zero or less net growth; removing the check instead would undo a working gate. So this is the ask-before-add case (A1).

## Examples

Option 1, after: the session reads the added line before the first review round, lists the plan path in the question file on the branch, and the readiness check passes on the first run.

Option 2, after: today's shape continues; the refusal fires, the session edits late, and the lessons file records one more repeat hit.

Option 3, after: a dispatched authoring run gets the reminder in its payload, but an interactive authoring ask, which carries no payload, still hits the refusal.

## Words used

- `for:` list: the list in a question file's front matter that names the plans and rows the file decides.
- `readiness check`: the gate (`scripts/plan_readiness.py` with `scripts/cause_check.py`) that must pass before a plan review round.
- `review round`: one review-plan round of a plan-authoring run.
- `plan-writing skill`: `agents/skills/plans/`, the instructions a plan-authoring session follows.
- `question file`: a file under `docs/history/questions/` that records an operator decision.
- `the lessons file`: the numbered project lessons corpus.
- `docs/maintenance/development_lessons.md`: the path of the lessons file.
- `lesson 528`: the numbered lesson in that corpus that owns the backfill mechanic.
- `lean test`: the repository rule that a cause fix adds no machinery and no net harness lines.
- `T1`: the repeat-count trigger of the root-cause method; it fires at three or more.
- `A1`: the ask condition that fires when no fix without added machinery resolves the cause.
- `needs-operator`: the refusal marker the readiness check prints when a decision needs the operator.
