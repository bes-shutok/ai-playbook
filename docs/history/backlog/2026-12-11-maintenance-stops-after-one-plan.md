---
seen: 48
level: cause
---
# Maintenance exec session stops after one completed plan

worth: yes
priority: high
class: real
where: agents/skills/maintenance/SKILL.md, agents/skills/maintenance/codex.md

## Problem

The operator reported that an interactive `$maintenance exec` session stopped after one completed pick. The ending cites unavailable automation creation and a peer-held execution plan. A later turn says the session should have checked the queue. A prior snapshot shows candidate authoring work. No live claim, guard, or quota snapshot survives for the stop boundary. Exact dispatch eligibility remains unknown.

## Why it keeps happening

The cause check reports `seen: 48` for the maintenance surface. History includes the 2026-11-21 false-stop and continuous-queue plans, the 2026-12-06 indefinite-operation repair, and the 2026-12-08 vacuous-stop repair. Those changes require guarded lane continuation, authoring when execution has no eligible candidate, and continuation at zero completed units. The 2026-12-11 session treated missing automation creation and a claim-held execution target as a stop. Its later correction says the queue should have been checked. This supports a decision-path failure. The five-hour quota was not reported as the stop reason.

## Reconstructed queue survey

The contemporaneous trace lacks its Step 1 survey. The closest recoverable snapshot is commit `5ff36f45a24ddd6fd9e56b9c97b3c5aa9bda9df0` (2026-12-11 09:34:39 UTC). The prior plan completed then. This snapshot had one open execution plan: `docs/history/plans/2026-12-10-runtime-scoped-reset-successors.md`. The later trace identifies it as peer-held. The snapshot also had seven plan prompts. One was `operative-duty-mirrors-for-corpus-only-rules`. Its prompt recorded `Resolution: lean`, three open backlog origins, and standing pre-authorization. No matching open plan appeared in that snapshot.

The snapshot shows useful work for a cross-lane survey. It does not prove the example remained unclaimed at the later stop. No prompt branch, live claim census, guard results, exact stop time, or quota reading was recovered. The exact eligible set remains unknown. So does whether another guard would defer the candidate. The five-hour wall is unsupported as the stop reason.

| Branch | Evidence and check | Disproof | Result |
| --- | --- | --- | --- |
| No eligible work remained across both lanes. | The report names a claim-held execution plan. The prior snapshot has seven prompts and one authoring candidate. | The snapshot predates the stop. It does not prove live eligibility. No cross-lane census survives. | Eligibility is unresolved. An empty-queue conclusion lacks evidence. |
| The session treated missing automation creation as a terminal stop. | The report cites the missing create tool and held target. A later turn says the queue should have been checked. The maintenance skill requires continuation. | A valid empty-queue, quota-wall, explicit-stop, or authorized exit would disprove this branch. The trace records none. | Supported as the proximate error. Exact candidates remain unknown. |

The rules already cover indefinite operation: continue until the eligible queue is empty or the primary five-hour wall. At the wall, use the runtime's verified reset-successor path. This Codex toolset has no verified timed-create operation, so this session cannot claim a post-reset wake. The open plan for runtime-specific reset work is linked from `docs/history/backlog/2026-12-09-reset-successor-ten-minute-margin-conflicts-with-request.md`. The reconstructed survey supports no new continuation rule or validator.

Self-made check: the maintenance session owns the lane choice. Missing automation creation prevents re-arming, not an in-session survey. Removing D-17 or the starvation switch would weaken behavior and revive false stops. The earlier fixes should have prevented this stop if followed. The trace shows no missing rule to patch. A new validator is not recommended. The record lacks a census, and a validator could misclassify valid user-only holds without proving which lane was eligible.

## Scope

Keep the trace and cause limits with this report. The absence of automation creation does not stop in-session lane decisions. Do not add a gate or claim a queue state without a contemporaneous census. The neighbor session's reset-successor work remains held at an explicit landing decision. Its open plan covers that work.
