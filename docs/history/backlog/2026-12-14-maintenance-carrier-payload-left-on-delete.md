---
worth: yes
reason: deleting a one-shot maintenance carrier left its payload file on disk
where: agents/skills/maintenance/CLAUDE.md
added: 2026-12-14
seen: 0
level: symptom
---
# Carrier payload file survives carrier deletion

## Observed versus expected

A maintenance run created a one-shot scheduled task from a payload, then deleted the task when the operator asked for an in-session run. The delete call removed the task but left its payload file in the scheduled-tasks home (`~/.claude/scheduled-tasks/<task-slug>/SKILL.md`). The directory still exists after the delete. Expected: a retired carrier leaves no live payload that a later turn could read as work.

## Why it keeps happening

The Claude runtime overlay's Carrier section names the create call, the recognition rule, and the state-file fields. It names no payload path and no cleanup step for a retired carrier. The maintenance skill's carrier retirement record covers the state file only. This explanation is inferred from the directory listing after the delete, not from the tool's documentation.

## Scope and verification

Confirm the mapping from a deleted task id to its payload directory before any cleanup rule names it. Name the payload path the create recipe writes. Add a cleanup step that runs only after the delete succeeds and only for the payload this lineage wrote. Do not delete a directory whose name does not match a recorded carrier.

Source: maintenance session, 2026-12-14. Witness: listing of the scheduled-tasks home after the delete.

Capture hygiene: scan-public-hygiene --files pass.
