---
worth: yes
reason: shared maintenance still requires a reset successor while the Codex-specific path explicitly waits for normal scheduler cadence
where: agents/skills/maintenance/codex.md
added: 2026-11-28
seen: 2
level: cause
---

# Backlog: Verify a maintenance successor at the primary quota reset

## Observed versus expected

At 18:41 UTC on 2026-11-28, the author session deferred with 13 minutes remaining before the 18:54:21 UTC Codex primary reset. The live probe said continue at 49% used, but recent comparable plans took about an hour. The session left both park fields empty and cited the recurring 20:15 UTC fire. The operator reissued resume, and authoring restarted in a fresh quota window. This was a near-reset fit deferral, not a witnessed hard quota wall. The recurring carrier later fired at its usual cadence.

D-18 in `docs/maintenance/operator-directives.md` requires reset-anchored continuation at the primary wall. The shared Step 5 in `agents/skills/maintenance/scheduling.md` still describes a Codex reset wake. Commit `e7abdec40` removed its implementation and changed the Codex adapter to park until the next scheduled turn. The task index shows a ZCode-created author one-shot at 22:03 UTC after that scheduler runtime reported a 22:02:44 UTC reset. This proves that a clocked handoff was available in that runtime, not that a Codex session can create the same carrier.

## Why it keeps happening

The decision and runtime adapter disagree about who wakes a stopped run. A normal recurring fire can be healthy and still occur much later than the quota reset. Near-reset fit deferrals also lack a clear way to preserve the lane and use the first post-reset opportunity, even when allowance remains and no complete pick fits.

## Acceptance criteria

- At a verified five-hour wall, preserve the lane, target when selected, and checkpoint using existing records. Verify one successor at the first supported post-reset slot, or retain the intent and report the exact unsupported or refused operation.
- When quota still permits work but no eligible safe unit fits, preserve and recheck the queue around reset. Near-reset fit is distinct from a primary pause, secondary quota, fleet holds, and genuine queue exhaustion.
- Reuse an armed carrier only after verifying the timing and payload. On fire, re-probe the runtime's own primary quota and recheck target, claims, user stops, and both authorized queues. Do not double-arm.
