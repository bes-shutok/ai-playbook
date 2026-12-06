---
worth: yes
reason: two live exec claims held both open plans from 16:36Z and 22:21Z on 2026-12-06 while each holder session went silent mid-run; every scheduler turn and a fired exec one-shot through 2026-12-07 morning recorded 0 eligible of 2 open and idled at 19-54 percent quota; the only release path is the 7-day stale threshold
where: agents/skills/maintenance/decisions.md
added: 2026-12-07
seen: 74
level: cause
---
# A claim held by a session that stopped never releases before the 7-day stale threshold

## Observed versus expected

Two claims walled the whole dispatchable queue on 2026-12-07. Claim `exec/dual-wait-window-authoring-interleave-t1` was recorded parked at 2026-12-06T16:36Z; its last own commit is 16:23Z and its holder session ended without landing or releasing (the session archived a different plan and stopped). Claim `exec/maintenance-window-conservation-session-costs-t1` has a child record pending since 2026-12-06T22:21Z; its last own commit is 22:15Z and its holder's last recorded activity is 23:16Z, after which the session went dark. From 01:10Z through 07:30Z on 2026-12-07, every scheduler fire on the 20-minute cadence and the 05:32Z one-shot exec carrier read the same census: 0 eligible of 2 open, both plans claim-held, no unclaimed target, primary quota 19-54 percent used. The branch-claim skip class (D1 and the plans-skill claim contract) skips a plan whose claim branch or worktree exists for an undone task; the only exit from that skip is the stale-claim rule, which needs 7 days without activity. A holder that dies mid-run therefore walls a dispatchable plan for up to seven days while the loop idles, and the survey has no claim-stall detection, no release arm, and no takeover path.

Expected: a claim whose holder shows no liveness for a bounded horizon enters a release path at the survey, so the plan re-enters selection without waiting out the stale threshold. The machinery already has the liveness shape to mirror: the six-hour stalled-child model exists for armed child records in the empty-queue pause conjunct, and the same-target coverage rule (lesson 250) already defines how a fresh session verifies and completes only the uncovered remainder of a raced target, so a takeover arm has a defined evidence base. Shapes: (a) survey stall detection (claim branch with no own-commit activity and no live holder record for N hours: report first, then release), (b) takeover-by-re-derivation on a fresh claim for the uncovered remainder, (c) a claim heartbeat written by holders at boundaries. All shapes are machinery on the guards or survey surface, so the operator picks.

## Why it keeps happening

The branch-is-the-claim contract records existence, not holder liveness: a claim branch carries no heartbeat and no owner record, so the skip class cannot distinguish an active run from a dead one except by commit age, and no duty owns release.
