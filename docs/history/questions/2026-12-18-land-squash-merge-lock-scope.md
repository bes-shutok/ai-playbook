---
asked: 2026-12-18
for:
  - docs/history/backlog/2026-12-18-land-squash-retry-loses-race-with-main-during-tests.md
answer: ""
---
# Question: Should landing hold the merge lock while it rebases and runs the tests?

## Words used

- **Merge lock:** the shared lock that a landing takes before it merges into the base branch.
- **Rebase:** moving the task branch onto the newest commit of the base branch.
- **Base branch:** `main`.
- **Narrowed scope:** the four test files that read the questions folder, run instead of the full required suite.
- **Refusal:** the helper stops without merging because `main` moved during the test run.
- **`main`:** the base branch name, the same as Base branch above.
- **`scripts/land_squash.sh`:** the landing helper script.
- **`work/answer-dispose-served-residue`:** the task branch that was refused.
- **`LAND_SQUASH_LOCK_WAIT_SECS`:** the environment setting for how long a landing waits for the merge lock, default 300 seconds.
- **Sibling rows:** two backlog rows on related races and runner flakes, named in What I tried.

## Options

Recommended: Option 1, hold the merge lock across the rebase and the tests.

Why: it is the only option that removes the refusal. In this session `main` moved during every test run, so waiting for a quiet window or retrying does not converge.

1. **Hold the merge lock across the rebase and the tests.** Cost: each landing blocks others for about 2.5 to 3 minutes. A waiting landing gives up after 300 seconds (`LAND_SQUASH_LOCK_WAIT_SECS`). A queue of two or more landings may time out.
2. **Keep the current design. Retry by hand when `main` is quiet.** Cost: each refusal wastes one test run of about 2.5 to 3 minutes. The row records four refused landing runs.
3. **Wait for a quiet window before testing.** Cost: the gaps between landings on `main` were 2 to 4 minutes in busy periods. The test run takes about as long. The wait may still fail.

## What happened

The backlog row records the branch `work/answer-dispose-served-residue` as refused in four landing runs. In three runs the full required suite failed under host load before the merge lock. The narrowed scope then ran in two invocations, each with two attempts. The narrowed tests passed every time. `main` moved in every attempt, so each merge was refused. The helper runs the tests outside the merge lock by design (scripts/land_squash.sh, header lines 6 to 12).

## Why it matters

Each refused run costs about three minutes of test time and one operator retry. The design choice in the header is that the lock covers only the merge. Moving the tests inside the lock trades landing throughput for a landing that converges.

## What I tried

- Measured commits on `main` over three hours. Gaps between landings ranged from 2 to 54 minutes, with bursts of 2 to 4 minutes.
- Read the retry loop: two attempts, each re-running the rebase and the test command outside the lock. Raising the retry count was rejected: each retry repeats the full test run, so load rises and the race stays.
- Checked the sibling rows (see Words used). Two related rows cover a race and a runner flake. Neither covers this refusal.

## Examples

- Option 1, before: a landing is refused after its tests pass. After: the first landing that passes its tests merges, because no other landing can move `main` during its tests.
- Option 2, before: the operator retries by hand. After: the same.
