---
plan: docs/history/plans/2026-12-06-maintenance-directed-target-before-queue.md
worth: yes
reason: an interactive authoring child began with a different queue item before the chat-selected target was resolved
where: agents/skills/maintenance/decisions.md:4
added: 2026-12-05
seen: 62
level: cause
---

# Resolve the chat-selected maintenance target before queue selection

An interactive maintenance request referred to the plan from the preceding
investigation. The turn selected a different eligible prompt and launched
a child. The child matched the request to the preceding investigation.
The parent retargeted it before the wrong branch was claimed. No unrelated
prompt file changed.

Expected: Resolve a direct reference or a clear reference to the preceding
chat before applying queue urgency. If that target is unavailable, report
its status and keep the request scoped to it. An open request for the next
item still uses the normal urgency order.

## Why it keeps happening

The trigger-verb section binds the type of work. The queue rules then rank
eligible items. The interactive entry does not say when a clear target from
the chat limits that candidate set, so a lane choice can replace the
requested subject.

The urgency rule in commit `5a5e9bac3` fixed untargeted queue selection.
The execution continuation policy governs what happens after a plan lands.
Neither supplies the missing target choice before the first launch.

Evidence: live interactive authoring correction in this chat. The intended
prompt was consumed in commit `f49077bae`. Capture hygiene: public scan
passed. This issue is outside the completed session reader work.
