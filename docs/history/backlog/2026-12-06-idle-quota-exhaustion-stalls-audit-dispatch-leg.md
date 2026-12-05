---
worth: yes
reason: the audit lanes' preferred idle/off-peak dispatch leg refused all day (OffPeakCreate 29 errors of 41 calls in the week aggregate, plus three same-day refusals 10:21Z, 10:52Z, 12:24Z), leaving the weekly friction-audit overdue since 2026-12-03 until an in-session leg finally served it on 2026-12-06; the refusal ground (session-carry capacity under an operator context ceiling) is ad hoc and session-dependent
where: agents/skills/maintenance/decisions.md (Audit-lane same-turn contention, D-5 durable form); agents/skills/maintenance/survey-arms.md (Recurring-task registry consult, ordered fallback legs); docs/maintenance/recurring-tasks/friction-audit.md (Caps: idle/off-peak preferred)
added: 2026-12-06
seen: 4
level: cause
---
# Persistent idle-quota exhaustion leaves the audit lane with no reliable dispatch leg

## Observed versus expected

The friction-audit registry task came due 2026-12-03T07:31Z. Every dispatch attempt through 2026-12-06 hit the same wall: OffPeakCreate refused with "The idle-time task quota is used up for now" (three refusals on 12-06 alone; the week aggregate shows 29 of 41 OffPeakCreate calls failing), and the in-session fallback leg was declined session-by-session because each deciding session was already carrying an operator mandate at a context ceiling. The audit idled three extra days on a leg preference, not on missing evidence or a guard.

Expected: when the preferred idle leg is persistently refused across sessions and the task is overdue by more than one cadence step, the consult should treat the in-session leg as the default carrier for a bounded, small task body instead of relying on each session to re-derive a session-carry decline; the leg order should name that overdue fallback explicitly so the lane does not wait on leg preference while quota is exhausted.
