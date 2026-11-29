---
worth: yes
reason: lesson 86 and the AGENTS.md scheduling bullet still teach patch-never-stack; the operator corrected the rule live on 2026-11-29
plan: none yet
where: docs/maintenance/development_lessons.md
added: 2026-11-30
seen: 1
level: cause
---
# Backlog: the schedule-ask patch rule diverges from the operator's add-another correction

## Problem

Lesson 86 says a live one-shot covering the ask's window and mandate is patched, never stacked. The AGENTS.md scheduling-asks section cites #86 and repeats that rule. On 2026-11-29 the operator corrected the patch arm live. An ask that re-issues or adds a mandate creates a new carrier. Patching is only for an explicit reschedule or move of one carrier.

Observed (zcode sess_ac196e84, day folder `.ai-playbook/metrics/session-rem/2026-11-30/`): the session patched carrier automation-bf84b32d from 02:00 to 01:10. It followed the old rule text. The operator replied that the ask was to add another carrier, not to patch. The session restored bf84b32d to 02:00 and created automation-7120a3a9 at 01:10. A parallel session (zcode sess_483448c3, same folder) had patched the same carrier the other way minutes earlier. Two sessions patched one carrier record in opposite directions within about half a minute. The correction's durable record so far is session memory only. Later scheduling sessions (zcode sess_66267756, same folder) apply it by recall, not from the corpus text.

## Suggested fix

Refine lesson 86's rule paragraph with the carve-out and append the third witness. Align the AGENTS.md scheduling-asks bullet that cites #86 in the same landing. Both edits are one sentence each; no machinery.
