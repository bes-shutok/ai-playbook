---
asked: 2026-11-28
for:
  - docs/history/backlog/2026-11-28-maintenance-idle-capacity-misclassified.md
  - docs/history/prompts/plan/2026-11-28-maintenance-live-capacity-and-reservations.md
  - docs/history/plans/2026-11-29-maintenance-live-capacity-and-reservations.md
  - docs/history/plans/2026-12-03-fleet-cap-active-session-attribution.md
answer: "Approve separation rework (Recommended). also only workers for the current agent shall be considered. say I am using zcode, codex and claude. all 3 shold be considered independent so only head count by worktrees won't do. We need to consider only active sessions for the current agent"
---
# Question: Should the fleet-capacity rules be reworked so stale claims and future launches stop counting as busy workers, or left unchanged?

## Options

1. **Approve the separation rework (recommended).** The guard and decision clauses are reworded so only live workers fill the fleet, kept branch claims stay protected, and a scheduled future launch no longer blocks a present pick by itself; recommended because it adds no new machinery and no net instruction text while removing a misread that idled queued work twice today; the cost is another edit to two instruction files that together changed forty-six times in sixty days.
2. **Consolidate the capacity wording first.** The fleet, spacing, and reservation clauses merge into one referenced home before any semantic change; the cost is a larger editing pass across both files with the idle-capacity misread still live until that pass lands.
3. **Decline; keep the current rules.** Nothing changes; the cost is that a retained worktree or a scheduled future carrier can still idle a free slot, as recorded twice this evening.

## What happened

- 2026-11-28 at 20:03 and 20:15: the evening scheduler turns idled queued work. The 20:03 decision counted four registered worktrees as busy fleet members with no third live peer shown; the 20:15 turn found two live peers and a spare slot yet held the pick on a separate future-carrier hold and a quota-fit defer. The origin row `docs/history/backlog/2026-11-28-maintenance-idle-capacity-misclassified.md` records both decisions from the state file.
- The plan-lane entry `docs/history/prompts/plan/2026-11-28-maintenance-live-capacity-and-reservations.md` routed the fix: separate live fleet admission from a retained target claim and a future launch reservation in the existing clauses, replaying the two records so each lane's true blocker shows on its own.
- 2026-11-28: this authoring walk measured the touching records at 10 on `agents/skills/maintenance/guards.md` and 36 on `agents/skills/maintenance/decisions.md` within 60 days (`scripts/cause_check.py`), so the recurrence rule applied: the entry is deleted and this question replaces the fix. The entry and its origin row are removed in the same landing that adds this file; if you approve a fix, both come back from git history as design input.
- The landed work-conservation plan `docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md` states in its Gate delta that the fleet cap, the Armed-arm spacing guard, and the decisions-side holds stay unchanged, so no landed plan already covers this rework.

## Why it matters

Certified, unclaimed work sits in the queue while the turn report says the fleet is full, so night runs execute less than the approved allowance, and each misread either wastes a night of throughput or triggers another operator ask to confirm the slots really were busy.

## What I tried

The cause pass: symptom, queued work idles despite an open slot; mechanism, the same admission gate treats a retained worktree and a future untargeted carrier as current-worker evidence, although branch ownership, worker lifetime, and scheduled launch spacing have different lifetimes; cause, one admission input conflates claim, liveness, and reservation. Level: cause. The proposed rework adds no machinery (no new guard, state field, or cleanup action) and its net harness-line change is zero or less, so the lean test passes; the recurrence trigger fires first (10 and 36 touching records in 60 days), and the recurrence rule replaces the fix with this question. Rejected alternatives from the entry: removing the fleet cap (the cap is a deliberate concurrency bound paired with serialized landings); counting every registered worktree as busy (retained cargo survives without progress, so cleanup alone never fixes the scheduling read); treating every armed one-shot as harmless (same-slot collisions are witnessed, and overlap protection stays).

## Examples

- Before: one child finishes, a retained worktree from a landed run and a scheduled future carrier still count as busy, the turn reports no capacity, and a queued certified plan waits for a night that never picks it.
- Option 1 after: the same turn recounts admission from live workers only, keeps the retained claim protected, and dispatches the queued plan into the free slot before the future carrier's fire time.
- Option 2 after: one home states the capacity rule and the other clauses reference it, so future wording drift cannot re-split the inputs, with the misread still live until that pass lands.
- Option 3 after: unchanged; the next evening with a retained worktree repeats the same idle read.

## Words used

- fleet: the small set of concurrent maintenance children (execution, authoring, audit, re-triage) the operator approves, three at most.
- retained worktree: a finished run's worktree and branch kept while its cargo is still unlanded; it protects work but is not a running worker.
- future launch: an automation armed to start later; it occupies no child slot now.
- scheduler turn: one pass of the maintenance loop that surveys, guards, and decides the lanes.
- Armed-arm spacing guard: the guard clause that keeps clocked child launches spaced apart.
- seen: the touching-record count reported for a surface over the last 60 days.
- recurrence rule: the rule that asks a question instead of landing another fix when a surface has three or more touching records in 60 days.
- lean test: the four-part check that a cause-level fix adds no machinery, does not grow harness files net, and stays inside the plan's surfaces.
- quota-fit defer: a recorded decision that the remaining quota window looked too small for the next pick.
- `agents/skills/maintenance/guards.md`: the guard clauses, the fixed-order gate set each scheduler turn applies.
- `agents/skills/maintenance/decisions.md`: the decision clauses, the lane-decision machinery the turn applies after the guards.
- `scripts/cause_check.py`: the counter script; its seen command reports the touching-record count.
- `docs/history/backlog/2026-11-28-maintenance-idle-capacity-misclassified.md`: the origin row that recorded the two idle decisions.
- `docs/history/prompts/plan/2026-11-28-maintenance-live-capacity-and-reservations.md`: the plan-lane entry this question replaces.
- `docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md`: the landed work-conservation plan.
