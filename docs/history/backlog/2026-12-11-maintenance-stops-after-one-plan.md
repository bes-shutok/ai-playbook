---
seen: 48
level: symptom
---
# Maintenance exec session stops after one completed plan

worth: yes
priority: high
class: real
where: agents/skills/maintenance/SKILL.md, agents/skills/maintenance/codex.md

## Problem

The operator reported that an interactive `$maintenance exec` session stopped after one completed pick. The recovered ending cites unavailable automation creation and a peer-held execution plan. A later turn says the session should have checked the queue and continued through other duties. No fresh cross-lane census survives, so the eligible authoring set at that boundary remains unknown.

## Why it keeps happening

The cause check reports `seen: 48` for the maintenance surface. History includes the 2026-11-21 false-stop and continuous-queue plans, the 2026-12-06 indefinite-operation repair, and the 2026-12-08 vacuous-stop repair. Those changes require guarded lane continuation, authoring when execution has no eligible candidate, and continuation at zero completed units. The 2026-12-11 session treated missing automation creation and a claim-held execution target as a stop. Its later correction says the queue should have been checked. This supports a decision-path failure. The missing census prevents us from proving which next target was eligible or why the decision failed. The five-hour quota was not reported as the stop reason.

| Branch | Evidence and check | Disproof | Result |
| --- | --- | --- | --- |
| No eligible work remained across both lanes. | The final report names a claim-held execution plan. The trace has no across-lane census. | A Step 1 census showing an eligible authoring target would disprove this branch. No such census was found. | Unresolved. |
| The session treated missing automation creation as a terminal stop. | The final report cites the missing create tool and held execution target. A later turn says the queue should have been checked. `agents/skills/maintenance/SKILL.md` (Capability gap and Starvation switch) and `agents/skills/maintenance/codex.md` (Continuation and context) require continuation. | A valid empty-queue, quota-wall, explicit-stop, or other authorized exit would disprove this branch. The trace records none. | Supported as the proximate decision error; the exact candidate set remains unknown. |

The rules already cover indefinite operation: continue until the eligible queue is empty or the primary five-hour wall. At the wall, use the runtime's verified reset-successor path. This Codex toolset has no verified timed-create operation, so this session cannot claim a post-reset wake. The open plan for runtime-specific reset work is linked from `docs/history/backlog/2026-12-09-reset-successor-ten-minute-margin-conflicts-with-request.md`. The trace supports no new continuation rule.

Self-made check: the maintenance session owns the lane choice. Missing automation creation prevents re-arming, not an in-session survey. Removing D-17 or the starvation switch would weaken behavior and revive false stops. The earlier fixes should have prevented this stop if followed. The trace shows no missing rule to patch. A new validator is not recommended. The record lacks a census, and a validator could misclassify valid user-only holds without proving which lane was eligible.

## Scope

Keep the trace and cause limits with this report. The absence of automation creation does not stop in-session lane decisions. Do not add a gate or claim a queue state without a contemporaneous census. The neighbor session's reset-successor work remains held at an explicit landing decision. Its open plan covers that work.
