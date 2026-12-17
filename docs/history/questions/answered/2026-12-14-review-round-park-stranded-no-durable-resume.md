---
asked: 2026-12-14
for:
  - docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md
  - docs/history/plans/2026-12-18-review-round-pause-record-survey-report.md
answer: "Option 1"
---

# Question: Should maintenance keep pause records in the main checkout and report reviews with no scheduled restart?

## Words used

- `docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md`: the incident report.

- A checkout is a folder with a copy of the project. The main checkout stays when a temporary copy is removed.
- Maintenance checks unfinished work. A review checks a plan for errors.
- A pause record says when work stopped and whether a restart was scheduled.
- A claim reserves work for one run.
- `docs/tmp`: this project's folder for temporary files.
- `agents/skills/plans/budget-gate.md` gives the pause instructions.
- `scripts/execute_plan_runtime.py` checks claims for signs that work stopped.

## Options

Recommended: 1.
Why: A later run can find the pause even after the temporary copy is gone.

1. Keep the pause record in the main checkout and add a check that only reports unfinished reviews with no scheduled restart. Old records can cause false reports.
2. Keep manual recovery. This adds no check, but an unfinished review can go unnoticed.

## What happened

On December 1 a review stopped before its second round. A manual search found it on December 4. The instructions have since changed to save the record before scheduling.

See `docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md`.

## Why it matters

Removing a temporary copy can still erase the record. A run without a claim can also escape the existing check.

## What I tried

The same pause record went undetected in `docs/tmp` and was detected at the top of the project. Changing the search path alone still requires a claim and can trigger automatic recovery. Removing the record would also remove information needed for manual recovery.

## Examples

1. A restart fails to schedule. The next check reports the unfinished review even after the temporary copy is removed. It starts no work.
2. With manual recovery, someone must find the unfinished review and restart it.
