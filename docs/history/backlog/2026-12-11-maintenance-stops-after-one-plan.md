---
seen: 50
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

## Recurrence (2026-12-14)

The 2026-12-13 interactive author-mode session stopped after an automation lookup failed. Its quota probe read 1% primary usage with 204 minutes remaining. The five-hour pause was not binding. The session first checked the wrong state-file path. It then found `.ai-playbook/scheduler-state.json` but did not finish the required survey or lane decision. Automation `peek` returned “not found or not accessible” for the recorded parent id. No listing result was available, so the parent was not proven absent. The session ended without checking whether either lane could proceed.

The adjacent scheduler trace records a 2026-12-13 turn. Primary usage was 28%, with 239 minutes remaining. Both lanes were held by `class-guard-survey-only`. Queued work remained. This supports a guard-held no-op, not a five-hour stop. The current local facts file says `project_type = "pet"`. It is gitignored and absent from that turn's recorded HEAD. The trace cannot establish which class input that turn read.

These records do not show a missing indefinite-operation rule. D-17 and D-18 already require work to continue while eligible tasks remain. They also require a reset successor at the five-hour wall. The interactive turn failed to finish its survey after a tool lookup error. The adjacent turn recorded a project-class guard. Exact authoring eligibility and the adjacent class input remain unverified. Do not infer a quota stop from either trace.

## Recurrence (2026-12-14, exec session)

An interactive `$maintenance exec` turn finished one plan, closed it out, and then ended with a closing report while eligible open plans remained. The operator asked why the session had stopped and told it to take the next plan. The stop was not forced by quota, a guard, or an empty queue. It is the same decision-path failure as the 2026-12-11 witness, with the session's own closing report as the stop.

## Recurrence (2026-12-14, recurring scheduler and neighbor session)

The saved scheduler payload asks the agent to “survey the work surface.” The maintenance mode rule treats survey wording as an explicit survey-only instruction, which resolves both execution and authoring to D3. The 14:18 UTC turn therefore did not pick work, despite five certified plans, eight eligible prompt entries, and a fresh quota reading of 28% used with 159 minutes remaining. Its state record reports `class-guard-survey-only`, but the decisive input was the payload wording: the mode rule gives survey wording precedence over the confirmed `pet` project class. The same saved payload governs each recurring turn, so cadence alone repeatedly surveys and never processes this queue.

The adjacent interactive author-mode session had a separate stop. Its quota probe read 1% used with 204 minutes remaining, then an automation lookup failed. It stopped before completing the required survey and lane decision. No evidence makes quota a cause in either session. Existing rules require lane work to continue until the eligible queue is empty, with the five-hour reset path used at the quota wall. The missing piece for the recurring carrier is a payload that requests that work without binding itself to survey-only mode. The neighbor failure is incomplete error recovery after a failed lookup, already described in the earlier recurrence above.

Fix landed (2026-12-17, commit 1c4e3acf5; found by a manual `/maintenance exec in order of urgency` run): the Interactive continuation bullet in `agents/skills/maintenance/decisions.md` now names the queue wording and the unit wording, ties both to the `mode:exec` token, and says unit wording wins when an ask holds both. Applied to the plan's examples, "exec in order of urgency", "exec all plans", and "exec, keep going until the queue is empty" bind the directive; "exec 1 plan", a plan path, a bare "exec", and "exec the next plan in order of urgency" keep the one-plan default. The recurring-payload survey wording and the failed-lookup recovery stop are separate causes that this change did not touch.
