---
worth: yes
reason: the idle-lane child model pin names a model the idle-time create refused three times in one window
plan: none yet
where: agents/skills/maintenance/zcode-quota-effort.md
added: 2026-11-30
seen: 3
level: cause
---
# Backlog: idle dispatches carrying the pinned model refuse on the allowed-model list

## Problem

The Child model and effort policy pins GLM-5.3-Flash as the child model in every mode. It also records that only the idle-time task primitive takes a model field. In the window 2026-11-29T02:00Z to 2026-11-30T02:00Z the idle-time create refused three dispatches. The stated cause: the requested model was not in the idle-time allowed model list. The refusal advises omitting the model field so the default allowed model applies.

Evidence: friction reader message classes for OffPeakCreate under `.ai-playbook/metrics/session-rem/friction-audit/`, run 2026-11-30T02:04Z. Three of its nine OffPeakCreate errors carry that class. The other six are quota-exhausted refusals. The day folder `.ai-playbook/metrics/session-rem/2026-11-30/` names the failure carriers: zcode sess_52619038 and sess_59602c3f. Each pinned dispatch that names a refused model burns one failed create before the retry.

## Suggested fix

Re-derive the current idle-time allowed-model list at the next dispatch touch. Then either re-pin the policy model to a listed model or add one policy sentence. Idle-time dispatches would omit the model field and use the default. Skill-text-only change; no machinery.
