---
worth: yes
reason: a registry audit whose dispatch engages but soft-fails re-fires on the one-day failure advance and each strike re-captures the shared work-lane slot (audit-lane-due), so one deterministic failure can consume up to six authoring slots with zero product on either side
where: agents/skills/maintenance/decisions.md
added: 2026-11-25
seen: 32
level: cause
plan: docs/history/plans/completed/2026-11-25-audit-slot-capture-and-override-standard-completed.md
---

# Backlog: soft-failing audit re-fire captures the work-lane slot on every strike

**Skill/step:** the Audit-lane same-turn contention bullet (agents/skills/maintenance/decisions.md; D-5's durable form) reading the registry consult's failure advance (agents/skills/maintenance/survey-arms.md, the Recurring-task registry consult bullet's state write rules).

## Observed versus expected

**Observed (2026-11-25 19:0x-19:2xZ, this repository):** the retained friction-audit audit intent (due since 2026-11-09, oldest) finally dispatched: idle leg refused (idle-time task quota exhausted), in-session fallback engaged per the consult's ordered walk. The dispatch took the authoring lane's slot (`audit-lane-due`, a sanctioned must-dispatch exemption), so the authoring lane - the lane the operator's interactive `auth` ask named - resolved D3 with zero authoring product. The audit then soft-failed: the store pass completed and advanced its watermarks, the log-mining phase was killed by the memory guard (1351 MiB group RSS vs the 1024 MiB cap; deterministic over the 24-day log delta; operator ack owed), and the failure advance moved `next_due` +1 day (2026-11-26T19:14:45Z, strike 1 of 6). The re-fire re-enters the same wall: idle child and in-session fallback alike run Python under the same 1 GiB cap, so every strike until the operator acks a raised cap is a deterministic kill that captures the work-lane slot first. Up to six authoring slots - roughly two days of authoring cadence - can be consumed by one deterministic failure with zero audit progress and zero authoring product.

**Expected:** the operator's indefinite-operation mandate (answered question file docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md: "until no tasks or 5h limit, in latter case just schedule right after 5h"; re-issued verbatim 2026-11-25 evening) makes shared-slot waste a first-order cost. D-5's own principle ("a due read alone never takes the slot") should extend to the failure case: a dispatch whose failure is recorded deterministic (the cause sits in the task's `last_result`, its fix operator-owned or planned) does not re-capture the slot on re-fire - the failing task retains without slot capture until its cause clears, and the work lane keeps its own target.

## Why it matters

The audit/re-triage lane and the authoring lane share one slot per turn by design; the failure advance exists to bound retry churn, but no text connects the two - a six-strike deterministic failure burns one work-lane slot per strike, exactly the idling the indefinite-operation directive forbids. The memory-guard ack is operator-owned, so the loop cannot self-heal this instance; only the slot rule can stop the bleed while the cause stands.

## Cause frame

The contention rule keys on "the audit child actually dispatches this turn" and the failure advance keys on "cannot re-dispatch every turn"; each is locally correct and no text owns their conjunction (a dispatching-but-failing task). The audit's own caps (2 sub-agents, recorded token budget) bound its cost, not its slot capture. Fix level: cause - one clause at the contention bullet keyed on the already-recorded failing `last_result`, no new state field.
