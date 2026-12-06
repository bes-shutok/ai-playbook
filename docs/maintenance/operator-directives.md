# Operator directives (lane lifecycle home)

This file is the directive-lifecycle home of record for the scheduler loop and every lane it dispatches: an operator directive's issue, lift, supersession, or expiry is valid only when recorded here. Where a carrier prompt, loop directive, or state-file note carries directive text, the payload reads this home at turn start and the home's record wins on conflict; a directive lift or supersession is a one-file commit to this file. Automation payloads lift directive text from this home at dispatch instead of baking aging clauses: the 2026-10-02 carrier clause that outlived two in-chat lifts across 87 armed runs is the anti-shape (witness: the stray-close incident dossier, archived beside its plan at completion).

Record format (one `## D-<n>: <title>` section per directive):

- `issued`: the date the operator issued the directive.
- `status`: active, superseded, lifted, or expired.
- `expiry`: a date or none.
- the directive text, verbatim when operator-issued.
- `scope`: the lanes the directive binds.
- `superseded_by`: the superseding record's id, when not active; second shape admitted 2026-10-10: when the superseder is durable text and not a directive record, the text's homes with the landing plan as witness.
- `witness`: the commit or document that proves issuance.

## D-1: execution-lane state

- issued: 2026-10-03
- status: active
- expiry: none
- scope: all lanes of the maintenance loop
- directive: the execution lane is reopened; plans at the plans root dispatch for execution.
- superseded_by: none (this record supersedes the 2026-10-02 execution-lane closure, which was recorded only in a carrier prompt and the state file's survey notes and outlived two in-chat lifts)
- witness: the day's execution landings on main (27717b6a, cdeed760, 11460cf5, b18a5aba, 6cda8ee2, c0d26b88 and successors) and the dossier's directive history.

## D-2: archiving policy

- issued: 2026-10-03
- status: active
- expiry: none
- scope: every lane and turn that can archive a plan
- directive: archiving plans without any real changes is not allowed unless the operator specifically asks each time. Every ad-hoc fix made during the incident response must be validated or replaced through a proper plan with review, so the situation cannot happen again.
- superseded_by: none
- witness: the dossier's Operator policy section (verbatim) and the maintenance survey's landed-plan disposition fence.

## D-3: loop carrier cadence

- issued: 2026-10-04
- status: active
- expiry: none
- scope: the maintenance loop carrier (the parent automation and every re-arm of it)
- directive: the scheduler carrier runs on a fixed daily cadence at 11:00 local time. Operator wording, 2026-10-04: "also schedule to run with this prompt every day at 11 am". This operator-fixed cadence supersedes the recurring automation recipe's quota-aligned window-chaining form for carrier arming in this repository; the quota leg still governs lane decisions and child fire-time placement inside a turn, and a turn finding the carrier dark re-arms at the daily 11:00 slot.
- superseded_by: none
- witness: automation-7721fe58-fdd0-4bf9-9478-084a17d99932 (recurring, cron 0 11 * * *, enabled, next fire 2026-10-05 11:00 WEST), created in the operator's live session after the loop was found dark. Corrections: 2026-10-10 01:53 WEST, the then-live carrier automation-391f302b (armed 2026-10-04, verified ENABLED 11:02 listing 2026-10-09) found ABSENT from the automation listing (dark since the 2026-10-09 ~18:10 operator owner-deletion window at the latest); the D-11 fire session recorded the re-arm decision state-first, attempted the create once, stood down on emission suppression with no CronDelete primitive (cap-lift delete-plus-create not executable), and parked the recovery: state file `pending_rearm` + payload copy `docs/tmp/future-plan-prompts-2026-10-10.md`; memory note loop-parent-missing-20261010. Re-arm at this 11:00 slot is owed by the next primitive-capable session. Discharged 2026-10-10 07:25 WEST: the operator `$maintenance exec` session deleted its own spawner (D-11 automation-04e82355, lifting the automation-born cap) and created the new carrier; this witness supersedes the armed-automation witness above.

## D-4: 5-49 am authoring cadence

- issued: 2026-10-05
- status: active
- expiry: none
- scope: the authoring lane (the 05:49 automation and every fire of it)
- directive: operator wording, verbatim: "schedule at 5-49 am [$maintenance] Start authoring most urgent issues one by one without stops". The authoring lane runs on a fixed daily cadence at 05:49 local time; within a run it authors, reviews, and lands plans for the most urgent uncovered issues one after another without stopping between them. This is a second fixed cadence parallel to D-3's 11:00 carrier; it supersedes nothing.
- superseded_by: none
- witness: automation-a000835a-090e-48d8-972e-eeff7be9f4a4 (recurring, cron 49 5 * * *; DARK as of 2026-10-10 07:23 WEST listing - the 05:49 fire that morning did not run; restore owed by a fresh/interactive operator chat, one CronCreate, recurring cron 49 5 * * *, authoring-mode payload per the template recipe; earlier armed witness, re-armed 2026-10-09 ~11:22 WEST by the interactive `$maintenance exec` continuation session after the 11:02 CronList survey and state `rearm_note` found the workspace holding only the D-3 carrier, the third one-day disappearance; prior witness automation-15f03d78-5ee8-4e52-9d4f-d9c194f94c87, re-armed 2026-10-08 ~21:45 WEST and gone by 2026-10-09 11:02; earlier witnesses automation-cf16052d-b2c6-4205-b13d-eef5f10fb9a9 (second disappearance, restored 2026-10-08 ~20:30 WEST, gone by ~21:38) and automation-1faf3aae-23ee-4a79-8c53-4d608312f860, dark since 2026-10-07). Corrections: DARK again at the 2026-10-10 ~11:20 WEST listing (fourth disappearance). Re-armed 2026-10-10 ~11:30 WEST by the interactive operator chat per the operator's "restart subagents right now" as automation-9ff284dc-9c10-4777-90a7-fe603f0d6852 (recurring, cron 49 5 * * *, next fire 2026-10-11 05:49 WEST). The restored payload wording deliberately drops the scheduler template's opening line and carries the authoring-child marker ("author a plan"), so the armed record can neither span-match the duplicate-parent tripwire - the standing hypothesis for the repeated disappearances, since a scheduler-shaped prompt beside the armed D-3 parent is exactly the extra ENABLED span match that tripwire and its human-clear delete - nor classify as a both-lane occupant when a fired record sits inside the listing's six-hour window. If this fifth witness also disappears, the next investigation owns the deletion-cause question with the tripwire hypothesis as its first lead. Corrections: fifth disappearance CONFIRMED at the 2026-10-11 02:19 WEST listing (automation-9ff284dc absent; the listing held the D-3 parent automation-3619efc7 ENABLED recurring 11:00, the two lingered-completed 02:18 one-shots, and the 02:25 cycle-11 authoring resume automation-b9ce8ede ENABLED), recorded by the 02:18 auth-mode scheduler turn; the deletion-cause investigation with the tripwire hypothesis as first lead is now owed; the restore stays owed by a fresh/interactive operator chat per the record above. Corrections: RESTORED 2026-10-14 ~13:42 local by the interactive auth-plans maintenance chat per that clause: automation-c5a96df7-56c8-4892-a09b-5d34cd9ee24b (recurring, cron 49 5 * * *, enabled, next fire 2026-10-15 05:49 local, title 'Authoring lane cadence (D-4)', authoring-mode payload without the scheduler template's opening line per the correction above, create echo verified enabled/active).

## D-5: a due-but-undispatchable audit entry never holds the work lanes

- issued: 2026-10-08
- status: active
- expiry: none
- scope: the maintenance loop's lane decisions (audit-lane and retriage-lane same-turn contention), the registry consult's dispatch discipline, and the Step 1 pending-dispatch reader, in this repository and every lane it dispatches
- pointer: the durable form of this rule is the landed skill text in agents/skills/maintenance/SKILL.md: the Audit-lane same-turn contention and Retriage-lane same-turn contention bullets, the Step 1 pending-dispatch reader's audit-kind validation arm, and the Recurring-task registry consult bullet's ordered fallback legs (added by the audit-lane-slot-take-unblock plan, landed with this record's execution); this record stays the operator will of record and its status stays active.
- directive: operator wording, 2026-10-08 ~20:40 WEST, on the witnessed stall (a due retriage entry consumed the turn's authoring slot while its only carrier, the idle-time queue, refused the dispatch on exhausted quota): "that is a mistake, we shouldn't wait because of that and lose time. create backlog on the main project and find a workaround to continue." Standing rule until superseded: a due audit-kind or retriage-kind registry task takes an authoring or execution lane's slot for a turn ONLY when the audit child actually dispatches that turn (a children[] entry exists). When every dispatch leg is unavailable (idle-time quota exhausted or refused, the host's one-pending-idle-task-per-session limit, or any other carrier refusal), the target retains in `pending_dispatch` with the refusal recorded as its quota signal, and the lane decision proceeds under the normal rules, the authoring lane keeps its selected target and the execution lane keeps its dispatch. A due read alone never spends a work-lane slot. The durable skill-text fix is tracked in `docs/history/backlog/2026-10-08-audit-lane-slot-take-stalls-authoring.md`.
- superseded_by: none
- witness: scheduler state notes 2026-10-08 20:35 (the stall) and backlog row 2026-10-08-audit-lane-slot-take-stalls-authoring.md (commit b3698fb1).

## D-6: executing and authoring lanes continue unless the 5h limit is low

- issued: 2026-10-09
- status: superseded
- expiry: none
- scope: every scheduler turn and payload session in this repository, the execution and authoring lanes, in-session and dispatched forms
- directive: operator wording, 2026-10-09 ~12:15 WEST, on the witnessed stop (the 11:00 D-3 carrier turn landed its execution child and then ended at the payload's designed stop-after-report boundary while the authoring lane held a fully specified dispatchable target and the primary window had hours of headroom): "You are not supposed to stop the maintenance work executing or authoring unless 5h limit is low. create backlog on the main project in ai-playbook and find a workaround to continue." Standing rule until superseded: a turn does not end at a designed stop boundary while an execution or authoring lane still holds dispatchable work and the 5h limit is not low; the turn continues the lane in-session (the sanctioned workaround legs: the authoring lane's in-session authoring primitive, the execution lane's in-session leg) instead of deferring dispatchable work to the next fixed-cadence fire. The stop condition is the 5h limit being low: the primary-window probe reading at its pause thresholds (the quota leg's decision), at which point the turn records the resume point in the state file and stops. The weekly-secondary binding window's pause stays report-only for same-day resume scheduling (the probe's own reason line) and never by itself stops in-session lane work under this directive. This directive overrides the default quota-defer branches for in-session lane work only; child dispatch scheduling still follows the quota leg.
- superseded_by: D-17 for the in-session-only continuation wording; the primary 5h pause and weekly-secondary report-only clauses remain active under D-17
- witness: backlog row 2026-10-09-scheduler-turn-boundary-stops-live-lanes.md (the durable skill-text fix this record orders, committed with this record) and the same-turn in-session authoring dispatch on the PLAN-PROMPTS entry primary-class-anchors-grammar-drift recorded as this directive's first application.

## D-7: ledger-evidenced closeout-gate demotions are sanctioned ad-hoc work

- issued: 2026-10-09
- status: active
- expiry: none (review for lift when the carrier row's demotion program records completion)
- scope: the ad-hoc arm and every lane executing the "Demotion program (routed 2026-10-09)" section of docs/history/backlog/2026-10-08-done-closeout-ceremony-friction.md
- directive: operator direction, 2026-10-09 session, acting on docs/maintenance/machinery-blocker-audit-2026-10-09.md: "let's act on your suggestions one by one" and "make it implementable for maintenance e.g. in EXEC-PROMPTS.md". Standing rule until superseded or lifted: the demotion program's warning-only posture conversions, its repeatable `--ack` change, and its two named delete candidates (base-branch-amend-guard, per-task-done-subagent) are sanctioned ad-hoc-arm work notwithstanding the Ad-hoc backlog arm eligibility test's guard-bearing-path and machinery-removal denylist, when every changed gate cites a scripts/gate_liveness_ledger.json entry whose incident rows exceed its catch rows (delete candidates: zero live catches with the ledger's cost witness). Every other eligibility clause, the doing-code-review panel, the `Ad-hoc-panel-pass:` receipt with its three-way digest equality, scope containment, the suite gates, and the hygiene scan apply unchanged. No guard or machinery path outside that program section is sanctioned by this record; a ledger-evidenced demotion outside the program needs its own directive.
- superseded_by: none
- witness: docs/maintenance/machinery-blocker-audit-2026-10-09.md (commit 38fd7f176), the program routing commit 9b19d8f77, and the operator's same-session instructions quoted above.

## D-8: review-loop budget policy - delta rounds and blocking-only certification

- issued: 2026-10-09
- status: active
- expiry: none (the durable skill-text fix routes through the review-loop-round-budget plan prompt; this record remains the operator will of record until that text lands, and stands after it as policy of record)
- scope: every plan-review loop in this repository - `review-loop`, `review-plan`, `review-staging`, and execute-plan Phase 3, dispatched and in-session forms
- directive: operator-confirmed execution of docs/maintenance/machinery-blocker-audit-2026-10-09.md suggestion 2 ("the review-loop budget - your #1 rated blocker (25/25)"), confirmed next in the operator session of 2026-10-09. Standing policy until superseded: (1) after the initial full-panel review round, a fold's re-review covers the fold diff in the focused-panel mode; only a semantic plan change reopens a whole-plan panel, decided by the existing delta-classifier arm. (2) The certification round considers blocking findings; non-blocking findings fold into the terminal record's watchlist and never force a re-round. (3) The full-panel round budget is proportional to declared plan complexity: 2 for a plan whose declared execution budget is 2 hours or less, plus 1 full-panel round per additional started 2 hours of declared execution budget (a 3-4 hour plan gets 3, a 5-6 hour plan gets 4; normally executed plans are under 2 hours and the biggest plans execute within 6 hours - a declaration beyond 6 hours is the plan-sizing doctrine's split business, never a bigger review budget, and durations above that in the record were quota-wall and rate-limit stalls, not plan sizes); the declared execution budget is the complexity proxy, never the executed file count (plans declare only their main classes); delta rounds do not consume the budget; the landed round-cap operator gate's ask continues to govern breach (extend, continue, or park). (4) Per-round record validation runs at lint level except at the certification round, which keeps full validation. This policy binds lanes now; the durable skill-text fix is authored from the review-loop-round-budget prompt.
- superseded_by: none
- witness: docs/maintenance/machinery-blocker-audit-2026-10-09.md (commit 38fd7f176), the operator's program confirmations of the 2026-10-09 session, and the landed ask machinery this policy amends (docs/history/plans/completed/2026-10-07-review-round-cap-operator-gate.md).

## D-9: no lane blocks indefinitely on a coordination hold

- issued: 2026-10-09
- status: active
- expiry: none (the durable mechanism - TTL values, liveness probes, report routing - routes through the coordination single-writer plan prompt; this record binds the policy meanwhile)
- scope: every lane and critical section that can refuse on a foreign hold - landings (merge lock, staged-state pre-refusal), execution claims, done locks, manifest recovery - in this repository and every lane it dispatches
- directive: operator-confirmed execution of docs/maintenance/machinery-blocker-audit-2026-10-09.md suggestion 3 (single-writer + TTL coordination), confirmed next in the operator session of 2026-10-09. Standing policy until superseded: a lane never sits blocked without a recorded holder and a next action. Every refusal on a foreign hold waits boundedly first; on expiry it reports the holder's identity and routes onward (re-dispatch, park-for-operator, or skip-with-report). Self-service reclaim of a foreign hold requires a liveness proof that the holder is verifiably dead; a live holder is never reclaimed, only waited on boundedly or reported. No new lock family may be introduced to implement this policy; consolidate into the existing merge-lock and claim contracts.
- superseded_by: none
- witness: docs/maintenance/machinery-blocker-audit-2026-10-09.md (commit 38fd7f176), the lockless staged orphan row (docs/history/backlog/2026-10-09-lockless-staged-landing-orphan-blocks-landers.md), and the operator's program confirmations of the 2026-10-09 session.

## D-10: work-in-progress is checkpointed, and no worktree dies holding owned work

- issued: 2026-10-09
- status: active
- expiry: none (the durable mechanism - checkpoint cadence, commit-marker convention, landing and resume reconciliation - routes through the wip-auto-checkpoint plan prompt; this record binds the policy meanwhile)
- scope: every execution and authoring lane in this repository and every lane it dispatches
- directive: operator-confirmed execution of docs/maintenance/machinery-blocker-audit-2026-10-09.md suggestion 4 (auto-checkpoint work-in-progress), confirmed next in the operator session of 2026-10-09. Standing policy until superseded: a lane commits its uncommitted owned work at every task boundary and at every pause signal (quota pause, budget pause, stand-down, carrier expiry) on its own worktree branch, so a crash or quota wall never strands uncommitted work. No worktree is removed while it holds uncommitted owned files: removal requires an owned-files-clean check whose report records a transfer or commit first. Checkpoint commits are mechanical safety commits and never require operator approval.
- superseded_by: none
- witness: docs/maintenance/machinery-blocker-audit-2026-10-09.md (commit 38fd7f176), the witnessed authoring-plan artifact loss (docs/history/backlog/2026-10-09-authoring-plan-artifact-not-transferred-before-removal.md), and the 2026-10-07/08 quota-wall stall that held uncommitted work-in-progress for roughly eight hours.

## D-11: 1-53 am authoring cadence

- issued: 2026-10-09
- status: active
- expiry: none
- scope: the authoring lane (the 01:53 automation and every fire of it)
- directive: operator wording, verbatim: "schedule at 1-53 am [$maintenance] auth". The authoring lane runs on a fixed daily cadence at 01:53 local time, each fire executing the maintenance skill scheduler turn bound to author mode. This is a third fixed cadence parallel to D-3's 11:00 carrier and D-4's 05:49 authoring carrier; it supersedes nothing.
- superseded_by: none
- witness: automation-04e82355-4a71-4d53-9eb4-26de26028a10 (recurring, cron 53 1 * * *, armed 2026-10-09 ~21:21 WEST by the interactive scheduling ask in a fresh operator chat session). Corrections: fired 2026-10-10 01:53 WEST (first fire); the fire session stood down the automation-primitive surface on emission suppression while re-arming the dark D-3 parent (see D-3 corrections). DELETED 2026-10-10 07:25 WEST by the operator `$maintenance exec` session as the cap-lift step of the D-3 re-arm (the record deleted was this cadence's own carrier; the deletion is witnessed in D-3's corrections). DARK since; the 01:53 cadence's restore is owed by a fresh/interactive operator chat (fresh chats are never capped) - one CronCreate, recurring cron 53 1 * * *, authoring-mode payload per the template recipe in agents/skills/maintenance/zcode.md. Corrections: still DARK at the 2026-10-10 ~11:20 WEST listing; the interactive operator chat executing the operator's "restart subagents right now" could not take this restore - its one armed create was spent on the D-4 re-arm (the automation-born cap holds one armed created automation per session lineage) - so the restore stays owed by the next fresh chat, with the D-4 correction's non-span-matching payload wording as the recommended shape. Corrections: listing-verified still DARK at the 2026-12-06T22:52Z automation listing (the armed fleet held the recurring 20-minute parent carrier and one-shot authors 01:31/02:31/03:00 WET and one-shot execs 02:00/03:00/05:32 WET 2026-12-07; no ENABLED recurring 01:53 carrier present, and no restoration witness has landed since 2026-10-10). The restore-is-owed clause reads SUSPENDED PENDING OPERATOR DECISION as of this correction: eight weeks of carrier fires served the authoring lane without this slot, so restoration (one CronCreate, recurring cron 53 1 * * *, authoring-mode payload per the template recipe) is an explicit operator decision to be recorded in this home, not a standing duty of unattended sessions.

## D-12: the anti-growth rule set for skill text (witness budget, admission, append-tax, review lens)

- issued: 2026-10-10
- status: superseded
- expiry: none (the durable forms, the guidelines rules and the review lens, route through the anti-growth-rule-set plan prompt; this record binds the policy meanwhile; the append-tax arm binds in full once the repo-wide byte-budget gate lands and operates as review-time discipline until then)
- scope: every session editing skill text, guidelines, or plans in this repository, and every review panel over such edits
- directive: operator direction of 2026-10-10 ("limit ad hoc growth and trigger refactoring for all the skills, not just this one"), generalizing docs/maintenance/maintenance-skill-refactor-analysis-2026-10-09.md Part 5 to the whole tree. Four standing rules: (a) Witness budget: a fix lands the rule; the incident dossier (witness narrative, rejected alternatives, dates) lives in the backlog row, the analysis doc, or a changelog file; operative skill text cites it in at most one line. (b) Admission: a new top-level arm, section, or field must name the existing section it extends and why that section's predicate cannot absorb the case; when no such section exists, that absence, named, is the design input. (c) Append-tax: once the repo-wide byte-budget gate (the skill_text_budget.py wiring in the routed maintenance-skill-size-refactor plan) lands, a change growing a skill file past its cap deletes equivalent bytes in the same change, the gate's own breach report being the record (no separate growth-debt note surface is added); until that landing, the same discipline applies at review time only. (d) Review lens: plan-review panels treat operative text that grew without a deletion as a finding class, recorded as one line in the existing finding-class documentation, never a new panel duty.
- admission subordination (2026-10-10, reconciled against the audit's own Part 5): every mechanism this rule set spawns lands under the machinery audit's admission protocol (docs/maintenance/machinery-blocker-audit-2026-10-09.md Part 5 item 2) - warning-only or read-only at landing, promotion to blocking only after its first true catch, a stated sunset and review date, and a pre-registered machinery-registry removals row; no incident, no blocking gate. The removal-shaped arms of the child plans (changelog extraction, module split, contract single-sourcing) reduce surfaces and need no admission test. Corrections (2026-10-10, the machinery admission protocol plan): the protocol's durable home is the repository guidelines' Machinery admission protocol section (landed by docs/history/plans/completed/2026-10-10-machinery-admission-protocol.md), which this clause defers to on conflict.
- superseded_by: the repository guidelines' Skill text anti-growth rules section and the Growth balance sentence in agents/skills/review-plan/SKILL.md (landed by docs/history/plans/2026-10-10-anti-growth-rule-set.md; superseded 2026-10-10)
- witness: docs/maintenance/maintenance-skill-refactor-analysis-2026-10-09.md (commit f5df91509; the 35-commit one-shrink ratchet and the 24 percent changelog share), docs/history/backlog/2026-10-04-maintenance-doc-hygiene-review.md (the detect-only enforcement anti-shape this rule set answers).

## D-13: usage-wall restarts follow the quota-wall dispatch doctrine

- issued: 2026-10-10
- status: active
- expiry: none (the doctrine's durable home block is landed; this record stays the operator will of record and stands after it)
- scope: the execution and maintenance lanes in this repository and every payload session they dispatch, in-session and dispatched forms
- directive: restarts remain authorized; the usage-wall class (a provider refusal whose error text names a reset time hours away) follows the quota-wall dispatch doctrine (one hardened probe with the `pre_restart:`/`pre_restart_paths:` pair recorded first, then the timed resume at the recorded reset, or a parked clocked-order when the session cannot arm); every dispatch wave lands a launch ledger line (`launch-wave:`) in the session manifest.
- superseded_by: none (this record supersedes the conversational restart direction named in its witness, which lived only in the operator chat and memory notes, never in this home)
- witness: the superseded conversational restart direction - the 2026-10-07 usage-wall episode's relaunch direction for this repository's lanes, recorded only in the operator chat and the memory notes; the doctrine's home block, agents/skills/execute-plan/SKILL.md Sub-Agent Launch Rules quota-wall dispatch doctrine paragraph; and the landing plan docs/history/plans/2026-10-08-quota-wall-dispatch-doctrine.md.

## D-14: scheduler turns run author mode

- issued: 2026-10-13
- status: superseded
- expiry: 2026-10-15
- scope: the maintenance scheduler turns in this repository - the D-3 11:00 carrier's fires and every scheduler-turn payload session
- directive: operator wording, 2026-10-13 ~21:1x WEST, on the 20:40 scheduler turn planned as dual mode: "change mode to auth plans". Standing rule until superseded: a scheduler turn runs author mode - the authoring lane decides per its rules (in-session or dispatched per the quota leg), and the execution lane resolves to its D3 form with the mode recorded in decision_reason.
- superseded_by: D-15
- witness: the scheduler state file's last_turn.correction of 2026-10-13T21:12 recording the operator order, and the live D-3 carrier automation-71fb6b50-b42b-4310-8db2-ee0f338db710 whose armed prompt carries the same order.

## D-15: scheduler turns run exec mode

- issued: 2026-10-15
- status: superseded
- expiry: 2026-10-15
- scope: the maintenance scheduler turns in this repository - the D-3 11:00 carrier's fires and every scheduler-turn payload session
- directive: operator wording, 2026-10-15: "set it to execute mode and start executing". This was first recorded as a standing exec-mode rule; the operator later clarified that mode is selected per run and the default remains dual.
- superseded_by: D-16
- witness: the operator's 2026-10-15 instruction in the maintenance execution session and the later clarification that default mode is dual and per-run mode may be selected explicitly.

## D-16: maintenance mode defaults to dual with per-run selection

- issued: 2026-10-15
- status: active
- expiry: none
- scope: mode selection for maintenance runs in this repository
- directive: a maintenance run defaults to dual mode. An explicit mode keyword in the current run selects that run's mode: `auth`, `author`, or `authoring` selects author mode; `exec`, `execute`, or `execution` selects exec mode; `both`, `dual`, or alternation wording selects dual mode. A direct manual ruling for the current run also selects its mode. The selection is session-local and does not change the default or later runs. Survey or stand-down wording keeps the maintenance skill's survey-only precedence.
- superseded_by: none
- witness: the operator's 2026-10-15 clarification in the maintenance execution session: "default mode is dueal, and the mode of current run can be set with the key words like auth or exec (as short versions) or their full counterparts as well as manual rulling"; normalized spelling in this record follows the maintenance skill's `dual` term and its existing mode-binding vocabulary.
## D-17: maintenance autopilot continues across picks without user turns

- issued: 2026-10-31
- status: active
- expiry: none
- scope: every maintenance run and its authoring or execution picks in this repository, including continuation-summary resumes
- directive: the operator's 2026-10-31 direction to run maintenance in autopilot without requiring user input. Continue after each completed pick while another eligible pick remains, using the normal lane selection and guards. A context-management stop that was used to let the operator manage context is not a user-paced cycle gate; when such a stop armed `authoring_cycle_gate`, clear it with the existing dated clear trace, record the D-17 disposition, and continue without a prompt. An explicit directive that requires user action before the next cycle still arms the gate and stops. Preserve the primary five-hour quota pause, empty-queue stop, and an explicit current stop or pause request. Runtime continuation strategy: ZCode uses a fresh session per pick; Codex continues in the same session and compacts at safe boundaries. These strategies do not add runtime session-spawn or compaction machinery to this shared policy.
- superseded_by: none
- witness: operator direction in the 2026-10-31 maintenance autopilot planning conversation.

## D-18: indefinite loop operation - every exit arms its successor or records its exemption

- issued: 2026-11-10
- status: active
- expiry: none (standing direction)
- scope: every exit point of every maintenance session in this repository - the authoring and execution lanes' scheduler turns, payload sessions, and dispatched children, in-session and dispatched forms
- directive: the operator's 2026-11-10 direction to indefinite loop operation: the loop runs until the eligible queue is empty or the primary 5h wall, and every session exit arms the successor its exit class orders or records its exemption. This record extends D-17 without superseding it: D-17's pick-to-pick continuation and every preserved stop named below stand unchanged, D-6's quota clauses included.
    - **Exit tokens** (recorded in the turn's `decision_reason` or the closing report):
        - continuing in-session per D-17 or the parent's cadence is no exit and records no token;
        - the eligible queue emptying stops the loop and records `loop-exit:queue-empty`; dry authoring queue-empty requires no eligible uncovered group after investigate Stage 0/1, one group per permitted pass, no monitor-investigation repeat;
        - the primary 5h quota pause records `loop-exit:quota-wall` and arms the reset-anchored successor at the probe's `reset_at_epoch` plus the standing arming margin before stopping (the arming shape: agents/skills/maintenance/zcode-scheduling-primitives.md, Reset-anchored successor bullet);
        - a blocked stop records `loop-exit:blocked-retry` and arms one bounded retry successor through the chaining duty's arm shape and consult (agents/skills/maintenance/decisions.md, Occupied-lane chaining bullet), its payload re-deriving the block from disk before any dispatch;
        - after two consecutive blocked retries over the same block the session parks for the operator, recording `loop-exit:operator-park` (the automation-cap ladder-terminal park included);
        - an explicit current stop or pause order still stops without arming (D-17 preserved), recording `loop-exit:operator-stop` with the stop reason.
        - A completed-pick boundary whose context meter alone blocks another pick while the quota, lock, guard, and dispatchable-target legs still hold records `loop-exit:context-wall`: the exit re-surveys eligible work and uses that census as its closing residual-work note; when empty it takes the ordinary dry exit, otherwise it walks the fresh-context dispatch ladder and reset-anchored successor before checking the verified standing carrier last; the general standing-carrier coverage exemption never short-circuits this wall's route order; a non-user-only route failure takes the Blocker recovery consultation before exhaustion is judged; when it leaves every route unavailable or refused, the liveness line records the existing `loop-exit:operator-park` exemption naming the failed routes and current residual set, the work left open in its existing source; user-only decisions keep the immediate treatment, valid quota, ownership, safety, and authorization guards stay blocking, an absent or unusable meter is no wall; the walk: agents/skills/maintenance/zcode-dispatch-ladder.md (Child dispatch ladder).
        - a directive-cap exit records `loop-exit:directive-cap` with the exemption naming the directive, and a unit-capped run's quota wall still arms the reset-anchored successor for the capped work's remainder.
    - **Composition with per-run directives:** A per-run directive (run-scoping payload or ask, a unit cap included) composes with the standing exit arms unless it orders a full stop without arming; a directive forbidding arming without a full-stop order routes its capped-create quota-wall exit to the ladder-terminal `operator-park` token.
    - **One-unit handoff direction** (docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md): a unit-capped carrier session's completion leaves the durable handoff the next slot consumes, composed from the existing state-file queue and park records (`queued_execution`, `execution_queue`, `pending_dispatch`, `pending_rearm`, `parked_dependencies`) plus the successor request its exit arms or names, so the next carrier reads them with fresh context and continues the mandate; any in-session continuation beyond the unit observes the existing context-budget checkpoint ladder, adding no meter, state field, automation primitive, or dispatch gate.
    - **Recorded population:** the seven token classes record loop-carrier exits; a unit completion continuing under D-17 or the parent's cadence, a capped completion exempt by its directive, and a non-context-wall deferral whose coverage consult found a standing carrier is a recorded exemption; context-wall exits use the ordered route walk above before standing-carrier coverage can satisfy the exit.
    - **Loop-liveness binding:** the closing `loop-liveness:` line names the exit token, or the standing carrier for a recorded exemption, with the armed carrier's id and fire time.
    - **Loop-scoped pin:** `loop-exit:queue-empty` requires every lane input empty through switched-lane reach per the Starvation switch, never lane-local exhaustion; an author-bound recorder over residual execution work names the standing carrier when armed, otherwise records queue-empty through it and notes the residual.
    - **Scheduler-darkness conjunct:** before `loop-exit:queue-empty` is recorded, the exit reads the scheduler parent's fire liveness first (the `parent_automation_id` against one carrier listing, never a second call), and a dark-scheduler classification (the missed-fire shape: `lastRunAt` older than the carrier's scheduled interval while `nextRunAt` advanced past the missed slot; an absent parent; an unreadable listing) records `loop-exit:blocked-retry` with the repair successor named instead of queue-empty, its payload re-deriving the repair from disk (the recurring recipe's re-arm (agents/skills/maintenance/zcode.md) or the dispatch ladder's park path); a scheduler listing within one cadence keeps every existing disposition unchanged.
    - This record adds no automation primitive, schema field, or gate; every arming shape is bound by reference only.
- superseded_by: none
- witness: the 2026-11-10 authoring-lane stand-down (the 12:47Z dispatch stood down at the dead-session staged entry whose remedy needed per-incident operator direction, armed no successor, and the state file's recorded next fire sat over twenty hours out; the operator's direction resolved the block and the verbatim commit landed the bytes, 55d7a3c9c); origin rows docs/history/backlog/2026-11-10-loop-no-dark-exit-successor-contract.md and docs/history/backlog/2026-11-10-authoring-lane-stale-residue-self-heal.md.

## D-19: decayed foreign staged log residue - the Write boundary rule's operator direction pre-given

- issued: 2026-11-10
- status: active
- expiry: none (standing direction)
- scope: the Write boundary rule's operator-direction clause in both rolling prompt logs, and every session in this repository whose refusal under that clause stops - scheduler turns, payload sessions, and dispatched children, in-session and dispatched forms
- directive: the operator's 2026-11-10 standing direction pre-giving the Write boundary rule's per-path operator direction for the decayed-residue class: a staged delta on a rolling prompt log path, staged by a session other than the acting session, may be resolved through the rule's remedy without a fresh operator direction when all six conditions hold, each checked from disk before any application. The conditions, all six required and checked fail-closed: (1) the primary done lock reads free and stays held by this session through the remedy; (2) the staged delta against HEAD adds lines only; (3) the path's worktree bytes equal its staged blob; (4) the worktree file mtime is at least one cadence period (2 hours) old; (5) no live claim or session attributes the delta: each claims-directory file with a fresh `updated:` has its `item:` field (authoring claims) or `plan:` field (execution claims) compared against the slugs and basenames the delta's added lines reference, a match or an unparseable claim file keeping the operator gate, and every `Frozen:` line inside the delta resolves to no live session; (6) the delta's added lines form exactly one complete entry section of the destination log per its Standing rules - one `## <slug>` heading and its body, no Standing rules line added, removed, or amended, no receipt line touched outside the entry - read from the staged diff against a fresh read of the log. When all six hold, the session runs the remedy exactly as the rule writes it at execution time, records the staged pre-image blob sha and the landed blob sha in the report and the turn record, and names this record as the direction's source; any failing condition keeps the ordinary operator gate, and the 2026-11-02 blob-preservation guarantees carried by the rule's remedy text apply to every application. This record adds no automation primitive, schema field, validator, or gate. This record extends D-9 without superseding it: D-9's bounded-wait and verifiable-death liveness policy stands unchanged, and this record pre-gives the operator direction the rule otherwise requires per path for exactly the decayed class.
- superseded_by: none
- witness: the 2026-11-10 authoring-lane stand-down at the dead-session staged entry (the same arc D-18's witness carries); origin row docs/history/backlog/2026-11-10-authoring-lane-stale-residue-self-heal.md; D-9.

## D-20: decayed checkout record state

- issued: 2026-11-20
- status: active
- expiry: none (standing direction)
- scope: the checkout-state sweep gates (plans-archive-twin and doc-registry) and every session in this repository whose Phase 0 entry freeze or landing-sweep refusal over primary-checkout record state stops - scheduler turns, payload sessions, and dispatched children, in-session and dispatched forms
- directive: the operator's 2026-11-20 standing direction pre-giving the repair of decayed checkout record state refused by the checkout-state sweep gates: the session may apply the repair for exactly the refused record state, without a fresh operator direction, when all five decay conditions hold, each checked fail-closed from disk before any repair. The conditions, all five required: (1) the refused path set contains only checkout record state - no rolling prompt log path appears in the refused set, and the staged-deletion sub-class stays outside this record condition set (a refused staged deletion keeps its operator gate); (2) no live claim or session attributes the refused state: each claims-directory file with a fresh `updated:` is compared against the refused record state and any match, and any unparseable claim file, keeps the operator gate, with any recorded holder verifiably dead, and every `Frozen:` line whose entry references the refused record state's slugs or basenames resolves to no live session; (3) the refused record state's age is at least one cadence period (2 hours), measured over the refused record state's on-disk mtime, and for a multi-path refused state such as a plans-archive-twin pair the age floor reads over the youngest refused path's mtime so a fresh copy never passes; (4) the canonical bytes are documented in a filed row or lesson and the repair applies that documented form, never an improvised shape; (5) the application is blob-preserving: the pre-image blob shas are recorded before mutation, no byte is destroyed, the repair lands through the done-lock and ref-bound transaction discipline, and the refused transaction is re-run green after. When all five hold, the session applies the repair, records the pre-image and landed blob shas in the report and the turn record, and names this record as the direction's source; any failing condition keeps the ordinary operator gate and routes the session through the Phase 0 freeze's landing-sweep refusal arm's release-then-cleanup stand-down. This record adds no automation primitive, schema field, validator, or gate. This record extends D-19 without superseding it: D-19's decayed foreign staged log residue class and its adds-lines-only conditions stand byte-unchanged, and no rolling prompt log path enters this record's repairable set.
- superseded_by: none
- witness: the 2026-11-19 authoring carrier stand-downs and the 2026-11-10 arc; origin row docs/history/backlog/2026-11-19-authoring-freeze-checkout-state-refusal-no-decay-arm.md.

## D-21: fleet cap counts corroborated-live workers only; stuck residue never holds a slot

- issued: 2026-12-04
- status: active
- expiry: none (standing direction; next look at the weekly-workflow-loop-review covering 2026-12-11)
- scope: agents/skills/maintenance/guards.md Fleet cap bullet (the admission's single home), agents/skills/maintenance/SKILL.md Invariants fleet-cap line, and every consumer of the cap's count
- directive: verbatim operator direction 2026-12-04: "we might need to remove the fleet cap as I see no use of it so far it only blocks. The idea was not to run more than 3-4 paralel execution o aythoring on The same agent login (e.g. codex, zcode, etc) but in fact now it only counts the worktrees including stuc ones and stop any improvemnt" [sic]. Ruling: the cap's number and per-runtime scope stand (at most 4 concurrent children per agent login/runtime; the 2026-10-31 runtime-scoped-capacity plan's same-runtime scope survives), but the count flips to affirmative-only: a capacity slot is occupied only by a worker whose liveness is corroborated, meaning a child the deciding turn dispatched in the same turn or fresh activity binding to an active session of the same runtime; stuck residue, namely queued or parked dispatch entries without corroborated activity, silent foreign entries, retained claims, and worktrees reading unknown or undecidable, occupies no capacity slot and never takes an evidence-backed capacity hold; unresolved reads are counting context recorded in the lane `decision_reason`, never blocking. The branch-claim target holds (the `G1e`/`G1a` arms and the Armed-arm spacing binds) are unchanged and remain the duplicate-work protection. The net machinery change removes the evidence-backed capacity hold clause, and this direction is the operator approval of that removal.
Refinement (operator, same day 2026-12-04, "should be 4 actually"): the cap number is 4, the band's top end, replacing this record's initial retention of 3; the number sites updated in guards.md, SKILL.md, survey-arms.md, template-authoring.md, README.md, and zcode-scheduling-primitives.md.
- superseded_by: none
- witness: the verbatim direction above (operator answer 2026-12-04 in the scheduler author session); the cap held three due audits (weekly-workflow-loop-review, weekly-skill-review, friction-audit) undispatched for days at abundant quota on stuck and undecidable surfaces (the fleet-cap counting family, report .ai-playbook/metrics/workflow-loop-review-2026-12-04T120500Z.md).
