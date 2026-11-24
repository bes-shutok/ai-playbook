---
worth: yes
reason: a carrier session killed outright by the provider quota wall leaves no park, arm, or state marker behind, so its claim and worktree stand as liveness evidence and no machinery resumes the strand until an ad-hoc manual probe hours later
where: agents/skills/maintenance/zcode-dispatch-ladder.md
added: 2026-11-28
seen: 4
level: cause
---

# Backlog: silent wall-death of a carrier strand has no observer-side detector

**Skill/step:** the dispatch ladder's reduced-toolset rung and the scheduler survey's liveness probes (agents/skills/maintenance/zcode-dispatch-ladder.md; the survey step of agents/skills/maintenance/SKILL.md).

## Observed versus expected

**Observed (2026-11-28, this repository):** the session-rem execution carrier (automation-142e1f97, fired 23:04Z 2026-11-27) reached its Phase 3 second review round at the 04:04:17Z quota reset boundary; all four review workers failed on the wall and the strand sat dead from 04:04Z to 08:23Z. The landed continuation machinery never engaged: the self-resume arm's duties all execute on the pausing session's own pause path (the arming-actor clause, the pending_rearm park, the reset-anchored successor armed at the probe's reset time plus the standing margin — docs/history/plans/completed/2026-11-24-quota-pause-self-resume-arm-completed.md), and a wall that kills the session outright runs none of that code, so no park or arm record was written. The observer side did not catch it either: the 04:15Z and 06:15Z scheduler turns dispatched other in-session work around the dead strand (.ai-playbook/scheduler-state.json children[] rows 2026-11-28T04:19Z and 06:17Z) while the strand's claim and worktree stood as the only liveness evidence. Resume came at 08:23Z by an ad-hoc probe — about four hours and nineteen minutes late. This is the second witness of the silent-death class: the 2026-11-23 startup-turn death executed nothing and was found by absence (docs/history/backlog/2026-11-24-carrier-fire-failure-silent-gap.md).

**Expected:** strand death is machine-detectable from the observer side: the execution claim record names the owning session at take, and the scheduler survey's exec-lane liveness probe cross-checks that session's liveness against the session store before a standing worktree counts as alive; claim-with-dead-session-and-no-park-or-arm-record resolves as stranded, and the survey dispatches the strand-drain or resume arm — reset-anchored when the strand's record names a wall.

## Why it keeps happening

symptom: a walled strand resumes only when a human or an unrelated turn probes it. mechanism: every continuation duty of the landed self-resume arm executes on the dying session's own path, and the observer side reads liveness indirectly (worktree existence, live-peer presence), so a hard provider kill defeats both. why the mechanism produces this class: the arm was designed for a session that can still run its pause code; the wall that ends the session outright was treated as rare, and no observer-side duty was added for the case where nothing on the strand's side runs.

**Options (design choice):** (a) observer-side detection in the scheduler survey (session-store cross-check against the claim record's session id); (b) claim-side heartbeat written by the executing session per task so liveness is freshness-checkable; (c) worker-level wall reporting so a surviving parent can at least park. Not fixed now: same route as the mandate-cap row — operator-directed investigate pass; the fix extends the continuation machinery and needs the answered-question witness.

capture hygiene: scan not applicable (private owning repository).
