# Codex runtime adapter

Load for Codex. This adapter owns source acquisition and evidence; `quota-policy.md` and the governor own shared decisions.

## Quota source

- ID: `codex`; source: `codex-app-server/account/rateLimits/read`, read-only through local `codex app-server` JSON-RPC. The wire omits `jsonrpc`; initialize, notify `initialized`, then request the method and accept only its matching `id`/`result` response ([official docs](https://learn.chatgpt.com/docs/app-server)).
- Require `rateLimits.primary`; include `secondary` when valid. Map `usedPercent`, `windowDurationMins`, and `resetsAt` (Unix seconds), preserving reported windows and durations. Missing or malformed primary data, unsupported authentication, unavailable app-server, or failed request yields unknown; malformed secondary data may be omitted. Never infer duration from a label or use another runtime's evidence.
- Run the probe and governor refresh/consult with `--runtime codex`. Reports preserve source identity and response-arrival `observed_at_epoch`; the governor's `computed_at_epoch` remains separate.

## Continuation and context

This extends **Quota source**: host context controls sit outside quota evidence.

- Under D-17, continue through normal lane decisions and guards after each completed pick; a non-canceling maintenance side request resumes the decision; an explicit stop ends the run.
- At authoring checkpoints, use the active host's context meter when exposed; otherwise record `action: no-primitive` in telemetry. If explicit compaction is absent or fails but the thread remains usable, continue from checkpoints under host-managed compaction, resuming the exact target and phase from scheduler state, execute-plan manifest, and task checkpoints, the threshold ladder applying at execute-plan boundaries.
- Use explicit compaction only when the host documents it. [Codex Remote documents `/status`, `/compact`, and queued follow-ups](https://developers.openai.com/blog/mastering-codex-remote-for-engineering); verify each active host's capabilities.
- A completed-pick boundary whose context meter alone blocks another pick while the other continue-loop legs hold takes D-18's shared exit, not the same-thread queue: it records `loop-exit:context-wall` (docs/maintenance/operator-directives.md). At an intermediate checkpoint or another guarded safe boundary below a completed pick whose context alone blocks continuation, queue the same thread only through verified queued delivery on explicit enqueue success; if unavailable, refused, or ambiguous, keep target, phase, worktree, manifest, branch, and incomplete pick as a durable hold until an eligible turn rechecks identity and guards. Never clear gates or use unverified queue/steer operations. No follow-up for empty queues, safety or lane holds, landing sections, explicit stops, or the three-cap stop; three consecutive capped checkpoints above 85% end the run without gate clearing.


## Primary quota pause

This extends **Continuation and context** (context-only continuation); this section covers primary quota pauses.

When a fresh report has `status` `ok`, `pause_decision` `pause`, and `binding` `primary`, the run parks at the next safe boundary, the selected work kept in the existing `pending_dispatch`; nothing wakes the run, the next scheduled maintenance turn re-reading the quota and resuming. Secondary-only quota is report-only.

Standing verdict (2026-11-29, the reset-wake one-time fallback landing): the Codex toolset holds no verified scheduler (a verified scheduler is a timed-create surface whose create read-back shows an enabled record covering the first post-reset slot; the installed queue exposes no timed arm), so a verified wall or near-reset fit deferral takes the retain-and-report leg: the `pending_dispatch` preservation above, the uncovered reset classification beside it, and the unsupported operation (a timed arm) named in the output. Source of record for both legs: the Step 5 post-reset coverage duty (agents/skills/maintenance/scheduling.md), referenced, never restated; queued immediate delivery is never claimed as a timed wake.
