# land_squash refuses when main moves during the required tests

Surface: scripts/land_squash.sh (test-before-lock and single retry), used by the done skill's Step 3
Driving force: reliability
Added: 2026-12-18

## Cause evidence

On 2026-12-18 the task branch `work/answer-dispose-served-residue` (two question-file moves, no code) was landed four times. Each run did the same steps: squash, rebase onto `main`, run the test command outside the lock, then take the merge lock and run `git merge --ff-only`.

- The first three runs stopped before the lock because the full required suite failed under host load (load averages 17 to 37). Each failing suite passed when run alone.
- A narrowed test command (four suites that read `docs/history/questions`, 310 tests) passed on every attempt. It was run in two landing invocations, and each invocation had two attempts. In every attempt `main` had moved, so the merge was refused and the helper stopped after its one retry: `land_squash: attempt N: main moved or the merge refused`.
- The test run takes about 2.5 minutes. Other sessions land to `main` several times in that window, so the rebased branch is always behind by the time it reaches the lock.

## Open

- The single retry is too short when the test step outlasts the landing rate on `main`. Decide whether the helper should rebase and retry while holding the lock for a short window, or re-run tests only when the base moved in a way that touches the test inputs.
- Decide whether a narrowed test scope should be recorded automatically when the done skill allows it, so each narrowing is not handled by hand.
- Decide whether to add a wait-for-quiet option, or to accept that busy-repository landings need manual retries.

## Witness

Kept branch `work/answer-dispose-served-residue` at `e73704db3`, then `40bd8a283` after the last rebase. Main at `2aa263a33`, `be76bd51d`, and later. Retry budget per the self-heal skill was spent after the second retry.
