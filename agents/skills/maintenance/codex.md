# Codex runtime adapter

Load for Codex. This adapter owns source acquisition and evidence; `quota-policy.md` and the governor own shared decisions.

## Quota source

- ID: `codex`; source: `codex-app-server/account/rateLimits/read`, read-only through local `codex app-server` JSON-RPC. The wire omits `jsonrpc`; initialize, notify `initialized`, then request the method and accept only its matching `id`/`result` response ([official docs](https://learn.chatgpt.com/docs/app-server)).
- Require `rateLimits.primary`; include `secondary` when valid. Map `usedPercent`, `windowDurationMins`, and `resetsAt` (Unix seconds), preserving reported windows and durations. Missing or malformed primary data, unsupported authentication, unavailable app-server, or failed request yields unknown; malformed secondary data may be omitted. Never infer duration from a label or use another runtime's evidence.
- Run the probe and governor refresh/consult with `--runtime codex`. Reports preserve source identity and response-arrival `observed_at_epoch`; the governor's `computed_at_epoch` remains separate.

## Continuation and context

This extends **Quota source**: host context controls sit outside quota evidence.

- Under D-17, continue this session through normal lane decisions and guards after each completed pick. After a non-canceling maintenance side request, resume the decision; an explicit stop ends the run.
- At authoring checkpoints, use the active host's context meter when exposed; otherwise record `action: no-primitive` in existing telemetry. If explicit compaction is absent or fails but the thread remains usable, continue from checkpoints under host-managed compaction. Resume the exact target and phase from scheduler state, execute-plan manifest, and task checkpoints. At execute-plan boundaries, apply its threshold ladder through this adapter.
- Use explicit compaction only when the host exposes and documents it. [Codex Remote documents `/status`, `/compact`, and queued follow-ups](https://developers.openai.com/blog/mastering-codex-remote-for-engineering); verify each active host's capabilities rather than assuming these operations exist.
- If context alone blocks continuation at a guarded safe boundary, queue the same thread only through verified queued delivery and only on explicit enqueue success. If unavailable, refused, or ambiguous, keep target, phase, worktree, manifest, branch, and incomplete pick as a durable hold until an eligible turn rechecks identity and guards. Never clear gates or use unverified queue/steer operations. No follow-up for empty queues, safety or lane holds, landing sections, explicit stops, or the three-cap stop. Three consecutive capped checkpoints above 85% end that run without gate clearing.


## Primary quota pause

This extends **Continuation and context**: that section covers context-only continuation, while this section covers primary quota pauses.

When a fresh report has `status` `ok`, `pause_decision` `pause`, and `binding` `primary`, the run parks at the next safe boundary. Keep the selected work in the existing `pending_dispatch`. Nothing wakes the run: the next scheduled maintenance turn re-reads the quota and resumes. Secondary-only quota is report-only.
