---
worth: yes
reason: the operator's keep-an-eye-on-5h dispatch rule for the digest-reader budget requires a full 300-minute post-reset window, but the recurring parent fires about 4 minutes into each 300-minute window, so every cadence scan reads under 300 and a window-sized plan defers forever
plan: docs/history/plans/2026-11-30-dispatch-threshold-work-to-wall.md (covered-pending-execution)
where: agents/skills/maintenance/zcode-quota-effort.md
added: 2026-11-30
seen: 2
level: cause
---
# Backlog: the >=300-minute post-reset dispatch rule is unsatisfiable at the 2-hour cadence

## Problem

The operator's live direction of 2026-11-29T22:24Z ("resume now but keep an eye on 5h", recorded verbatim in the scheduler state notes) produced a dispatch rule for the digest-reader plan: its declared execution budget is 300 minutes, so a compliant dispatch needs a post-reset probe reading at least 300 minutes of window. The recurring parent automation-8714ad41 fires on a 2-hour cadence and lands about 4 minutes into each 300-minute quota window, so the largest window any cadence scan can read is about 296 minutes.

Measured: the 02:15Z survey deferred the plan on the rule (window 234 minutes at that fire), and the 06:15Z survey measured 295 < 300 (one scan short), exactly as the operator-directive session's note predicted (state note 2026-11-30T06:18:12Z). No 2-hour-cadence scan can ever satisfy the rule as written.

## Consequence

Any future plan whose declared budget sits at or near the full 300-minute window is undeliverable by the standing cadence: the admission rule defers it at every scan while the rest of the queue drains. The digest-reader instance is moot (its directive session is executing it in flight on `exec/session-rem-digest-reader-honesty-and-boundedness-t1`), but the rule residue persists for the next long-budget plan.

## Suggested fix

Operator choice among the three resolutions the 06:15Z survey recorded:

1. Relax the rule to read the dispatch-moment remaining window instead of the full post-reset span.
2. Arm a reset-anchored one-shot carrier firing in the reset minute, so the first scan reads the full 300 minutes.
3. Keep the rule and have the operator-directive session dispatch at its own mid-window boundary.

Each preserves the rule's intent: do not start a window-sized plan without a window of allowance. The change is skill text or an arming-shape adjustment; no new machinery.

## Resolution (2026-11-30, in chat)

The operator chose option 1 and extended it. Answer recorded verbatim:

> "Option 1 is fine but in fact you need tos start work if at least 10% of 5h is left and work until 4-5% then schedule to resume at 5h start. Never stop work just becuase you don't think the won't be enough timne to do it all"

The standing resolution: a dispatch-moment read with a start threshold of at least 10 percent of the window remaining (30 minutes of 300), work continued until about 4-5 percent remains (12-15 minutes), then the existing stop-before-exhaustion park and a resume scheduled at the window start. A pick is never deferred solely because its declared budget exceeds the remaining window. Options 2 and 3 are declined. The plan `docs/history/plans/2026-11-30-dispatch-threshold-work-to-wall.md` covers this row pending execution; its plan-lane entry was pruned at the authoring landing.
