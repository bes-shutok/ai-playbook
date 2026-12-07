---
asked: 2026-12-07
for:
  - docs/history/backlog/2026-12-07-stalled-session-claims-hold-plans-no-release-arm.md
  - docs/history/plans/2026-12-07-claim-stall-release-arm.md
answer: "Sure, option 4 then. Plus: change 'The 7-day stale threshold' to 1 day or 24h. I don't like option 1 because it discards all the work done so far, but we can do it if there were no progress. I dislike option 2 because it still leaves the stale branch and after completion it will probably leave it too, which is not ideal."
---
# Question: Should the survey release a plan claim when its holder session has stopped?

## Words used

- **Claim**: the branch, with its worktree, that a session creates before working a plan. The branch is the claim.
- **Stale claim**: a claim with no activity for 7 days. Today that threshold is the only release path.
- **Stall**: a claim whose holder shows no activity for a much shorter horizon, with no live session record matching it.
- **Takeover-by-re-derivation**: a fresh session claims the plan anew and completes only the uncovered remainder, checked from disk.
- **The survey**: the check each scheduler turn runs over the work queues and running work.

## Options

Recommended: Option 1.
Why: it reuses the six-hour liveness shape the machinery already has and the evidence the census already reads.

1. **Survey stall detection with report-then-release (recommended)**. The survey flags a claim with no own-commit activity for six hours and no live holder record. It records the stall. On a second consecutive observation it deletes the branch and worktree, after the report boundary. The plan re-enters selection. Cost: one check plus one release duty on the survey surface.
2. **Takeover-by-re-derivation**. A fresh session claims the plan on a new branch and completes only the uncovered remainder. The stalled claim stays standing under a bounded exception path. Cost: an exception beside the never-take-over rule and a double-claim window.
3. **Stay unchanged**. The 7-day stale threshold stays the only release. Cost: the witnessed walls stay; a dead holder walls a plan for up to seven days.
4. **Stall detection, then re-derivation, then delete the old claim (chosen)**. The survey flags a stall with no own-commit activity for six hours and no live holder record, and records it; it deletes nothing yet, so the work stays intact. A fresh session claims the plan on a new branch, first inspects the stalled claim's worktree, carries over or re-verifies any landed or reusable work, and completes only the uncovered remainder. When the fresh session's work lands, the stalled claim's branch and worktree are deleted in the same landing. If the old holder wakes, its next own commit clears the stall flag (self-healing double-claim window). Cost: a conditional release duty (delete on the takeover landing) instead of a second-observation release — one more rule than Option 1. Separate adjustment in the answer: the existing stale threshold drops from 7 days to 1 day / 24h.

## What happened

On 2026-12-06 two execution sessions claimed the only two open plans and then stopped mid-run. One recorded parked at 16:36Z. The other went dark after its last state write at 23:16Z, with its child record still pending. Through the night of 2026-12-07 every scheduler fire recorded 0 eligible of 2 open. The plans were claim-held. The queue offered nothing else. Primary quota sat at 19-54 percent used. A fired exec one-shot at 05:32Z recorded the same census and exited dry. Both stalled plans are themselves about conservation of idle windows. The machinery that would reduce this idling was itself idled by this gap.

## Why it matters

A holder that dies mid-run walls a dispatchable plan for up to seven days. The loop idles at half-used quota while the plan waits. The standing direction is to work until no tasks remain or the window ends. Claim stalls defeat that direction silently: every picker reports a legitimate skip, and no duty owns release.

## What I tried

The cause pass found the mechanism: the branch-is-the-claim contract records existence, not holder liveness. A claim branch carries no heartbeat and no owner record. The skip class cannot tell an active run from a dead one except by commit age. No duty owns release. No lean option exists, because release needs both detection and a mutating arm. So the fix adds machinery, which needs this approval. A claim heartbeat shape was priced and dropped. It adds a duty to every holder and a new write surface for the same detection the census evidence already supports. The admission witness rule requires an incident from another project or your answer. The incidents witnessed are all inside this repository, so the net growth needs this approval.

## Examples

Option 1, before: a holder dies at hour one; the plan waits seven days; nightly turns report 0 eligible. After: the survey flags the stall at hour six, reports it, and releases on the second observation. The plan re-enters selection the same night.
Option 2, before: the same wall. After: a fresh session re-claims at hour six and finishes the uncovered remainder. The old claim stays standing, fenced.
Option 3, before and after: no change; the plan waits out the seven days.
