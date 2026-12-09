---
asked: 2026-12-11
for:
  - docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md
answer: ""
---
# Question: Should I plan a writer-side check that refuses an append of child records when the resulting count would exceed 20?

## Words used

- `children` array: the scheduler state file's list of child records.
- Writer-side check: enforcement in the code that updates the state file.
- Keep-cap failure: the checker finds more than 20 child records.
- Machinery admission protocol: the repository rule for evidence and approval before adding a guard.
- `agents/skills/maintenance/state-file.md`: the maintenance instructions for scheduler state writes.
- `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`: the record of the two failed writes.
- `scripts/scheduler_state_verify.py`: the read-only checker for scheduler state.

## Options

Recommended: Option 1
Why: Two writes repeated the same error despite an instruction to check the count after writing.

1. Author a plan for a writer-side check of the resulting child-record count. This adds enforcement machinery and carries maintenance cost across append writers.
2. Keep the written instruction as the only control. This avoids code changes, but leaves the repeated ordering error possible.
3. Defer the guard until an external incident or another approval is available. This avoids new machinery now, but leaves the repeated failure unresolved.

## What happened

On 2026-12-09, two writes during one session checked that the `children` array held at most 20 entries. Both checks ran before appending. Each append left 21 entries. `scripts/scheduler_state_verify.py` then reported a keep-cap failure. The recurrence is recorded in `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`.

The operative rule is already in `agents/skills/maintenance/state-file.md`. It says: “every appending writer … re-reads the file after the write to assert the count stays within the cap.”

## Why it matters

The written rule did not prevent the two failures. A code check could stop a write whose resulting state exceeds the cap, while adding a maintained enforcement path.

## What I tried

The cause pass found that the pre-write count check sits beside the duplicate-claim check. It looks complete, but the cap violation appears after the append. The source already states the required post-write check. Repeating that rule adds text without removing the cause. The code check is a new guard. No external incident supports it, so the Machinery admission protocol requires operator approval. Deferring the guard leaves the repeat unresolved.

## Examples

1. Before: the writer sees 20 entries and its pre-write check passes. After: the writer checks the resulting state and refuses to save 21 entries.
2. Before: the writer follows the existing rule and still leaves 21 entries. After: it continues to rely on that rule, with no new code enforcement.
3. Before: the writer can repeat the same ordering error. After: the row remains open until an external witness or later approval supports a guard.
