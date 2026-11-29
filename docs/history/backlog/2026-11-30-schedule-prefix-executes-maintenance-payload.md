---
worth: yes
reason: A timed scheduling ask was treated as an instruction to execute its payload inline until the operator corrected it, despite the repository's schedule-only contract.
where: AGENTS.md
added: 2026-11-30
seen: 23
level: cause
---

# A scheduled maintenance payload can start before the verb contract is applied

**Skill and step.** Maintenance skill selection and the interactive scheduling verb contract in `AGENTS.md` and `agents/skills/maintenance/decisions.md`.

## Observed versus expected

Observed (ZCode session `sess_57e7f4b5-5162-4588-beb0-5b8144b112fa`, digest folder `.ai-playbook/metrics/session-rem/manual/2026-11-30T152656Z/session-rem/2026-11-30/`): a timed request to schedule a maintenance authoring payload was first handled as an in-session authoring run. The operator corrected the interpretation. The session then listed automations and armed a carrier; its record reports no writes before the correction.

Expected: resolve the scheduling verb before interpreting the payload. A future fire time means arm or patch one carrier, report its id and next fire time, and leave the payload for that carrier.

## Why it keeps happening

The schedule-only contract is explicit in `AGENTS.md` and `agents/skills/maintenance/decisions.md`, so a missing rule is not the cause. The maintenance module is loaded at Step 3, while the recorded session began payload work before applying the verb contract. The maintenance skill description names a narrower schedule trigger than a general timed scheduling ask. The earliest routing point may therefore fail to surface the existing rule. This ordering explanation is inferred from the session card and the skill layout; the digest cannot show which instructions were loaded when the misroute began.

## Suggested disposition

Investigate a no-growth refactor that makes the existing schedule-only contract govern before payload interpretation and reconciles it with the related patch-versus-add correction. Prefer one canonical rule and a clearer skill trigger over another gate, pin, or validator.

**Related work.** The separate patch-versus-add correction is tracked in `docs/history/backlog/2026-11-30-schedule-ask-patch-rule-diverges-from-operator-correction.md`. The earlier schedule-versus-execute contract was completed by `docs/history/plans/completed/2026-09-19-scheduler-ops-contract-fix.md`, Task 3. The two failure modes are grouped for investigation because they share the scheduling contract surface; this item records only the new trigger-order failure.

capture hygiene: scan not applicable (private owning repository)
