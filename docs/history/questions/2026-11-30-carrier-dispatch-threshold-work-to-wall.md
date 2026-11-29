---
asked: 2026-11-30
for:
  - docs/history/plans/2026-11-30-dispatch-threshold-work-to-wall.md
  - docs/history/backlog/2026-11-30-post-reset-budget-rule-unsatisfiable-at-cadence.md
answer: "Option 1 is fine but in fact you need tos start work if at least 10% of 5h is left and work until 4-5% then schedule to resume at 5h start. Never stop work just becuase you don't think the won't be enough timne to do it all"
---
# Question: Which resolution should stand for the unsatisfiable >=300-minute post-reset dispatch rule?

## Options

1. **Recommended:** Dispatch-moment read: measure the remaining window when the dispatch decision runs, start a pick with at least 10 percent left, work to the stop threshold, and resume at the window start.
2. Reset-anchored carrier: keep the rule as written and arm a one-shot carrier firing in the reset minute so the first scan reads the full 300 minutes.
3. Keep the rule and have the operator-directive session dispatch at its own mid-window boundary.

## What happened

The operator's 2026-11-29 live direction ("keep an eye on 5h", recorded in the scheduler state notes) became a dispatch rule for the digest-reader plan: its 300-minute budget needs a full 300-minute post-reset window. The recurring parent fires about 4 minutes into every 300-minute window, so the largest reading any 2-hour scan can take is about 296 minutes. The 06:15Z scan measured 295 and deferred, one minute short. The 02:15Z turn also deferred a 270-minute plan against 234 remaining minutes on budget-fit grounds.

## Why it matters

Any plan whose declared budget sits at or near the full window is undeliverable by the standing cadence: the admission rule defers it at every scan while fresh allowance idles and the rest of the queue drains.

## What I tried

The row `docs/history/backlog/2026-11-30-post-reset-budget-rule-unsatisfiable-at-cadence.md` records both measurements, the state note that surfaced the structural unsatisfiability, and the three resolutions. The operator answered in chat on 2026-11-30 choosing option 1 with the extension recorded verbatim in the answer field.

## Examples

- Under the answered direction, a dispatch decision with 30 minutes of window left starts the pick; the session works until the stop threshold parks it, and the reset-anchored successor resumes it at the window start.
- Without it, every scan defers the long plan forever and budget-fit arithmetic keeps idling the lane near window boundaries.

## Words used

- `docs/history/backlog/2026-11-30-post-reset-budget-rule-unsatisfiable-at-cadence.md`: the backlog row recording the two measured deferrals and the three candidate resolutions.
- `dispatch-moment read`: the remaining window measured when the dispatch decision runs.
- `work-to-wall`: start at or above the start threshold, work until the stop threshold, park, and resume at the window start.
