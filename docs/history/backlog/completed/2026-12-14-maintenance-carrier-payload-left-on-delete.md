---
worth: yes
reason: deleting a one-shot maintenance carrier left its payload file on disk
where: agents/skills/maintenance/claude.md
added: 2026-12-14
seen: 0
level: symptom
---
# Carrier payload file survives carrier deletion

## Observed versus expected

A maintenance run created a one-shot scheduled task from a payload, then deleted the task when the operator asked for an in-session run. The delete call removed the task but left its payload file in the scheduled-tasks home (`~/.claude/scheduled-tasks/<task-slug>/SKILL.md`). The directory still exists after the delete. Expected: a retired carrier leaves no live payload that a later turn could read as work.

## Why it keeps happening

The Claude runtime overlay's Carrier section names the create call, the recognition rule, and the state-file fields. It names no payload path and no cleanup step for a retired carrier. The maintenance skill's carrier retirement record covers the state file only. This explanation is inferred from the directory listing after the delete, not from the tool's documentation. Connector documentation (the delete tool's description, read 2026-12-14): the task's `SKILL.md` is left on disk so the prompt can be recovered. That observation replaces the inference for the file's survival.

## Scope and verification

Confirm the mapping from a deleted task id to its payload directory before any cleanup rule names it. Name the payload path the create recipe writes. Add a cleanup step that runs only after the delete succeeds and only for the payload this lineage wrote. Do not delete a directory whose name does not match a recorded carrier.

Source: maintenance session, 2026-12-14. Witness: listing of the scheduled-tasks home after the delete.

Capture hygiene: scan-public-hygiene --files pass.

## Route and panel findings (2026-12-14)

Route: plan. The ad-hoc arm excludes this item because the cleanup adds a state write and a connector delete. Entry: `docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md` (the prompt entry was consumed into this plan).

Panel findings on the held rule (not landed; six review rounds):
- The cleanup has no ownership gate. The id source is unstated, and a run could delete a live loop carrier. Fix in the plan: capture the id before the successor record, and require the recognition match before any delete.
- Recognition is not enforced. Any scheduled task that the connector wrote passes the name guards, including an exec child.
- The connector delete runs before the local checks. Fix in the plan: run every id-only check first.
- The retirement record has no shape, home, writer class, or lock sequence in `state-file.md`.
- The id-to-directory mapping has never been checked against a live task. Owner: the user. Close this item only after one live create-and-delete round trip, run in a session that has the scheduled-tasks tool.
- The listing and the removal can race. Partial removal can leave a half-removed directory.

Out of scope: the exec-child leftover `maintenance-exec-surface-material-worker-decisions/`. It needs its own row.

## Plan and acceptance (2026-12-14)

Plan: `docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md`. Owner of the closing step: the user. Closing step: one live create, fire, and delete round trip, run from inside a fired carrier in a session that has the scheduled-tasks tool, with the listing before and after the delete and the folder state. This row stays open until that report. A refused delete, a listing without the one-shot form, or a folder that remains reopens the row with the observed behavior.

## Live round trip (2026-12-16): reopened, delete refused

Test carrier `carrier-roundtrip-20261216` (title `Maintenance loop successor (ai-playbook)`, one-shot `fireAt` 2026-12-16T11:49:48Z) was created in the main session. It fired at 11:50 and its run ran in a separate session (`local_208da4ae-442d-45e0-a065-3e8bea659a95`) against a scratch copy of the repository with a test-only state file. The live scheduler state was not touched.

Observed:
- Step 2 gates passed: the listing showed the recognition title, one-shot form, and a non-null `fireAt` before the run's start; the folder held only `SKILL.md` with a matching `name:` line and opening line.
- Step 3 wrote the retirement note (`carrier-exit|automation_id=carrier-roundtrip-20261216|scheduled_at=null|outcome=no-op|detail=retiring:roundtrip-test`).
- Step 4: the connector refused the delete from the fired run with "needs a person's approval, and nobody has opened this scheduled run". Steps 5 and 6 did not run.
- The delete succeeded from the session that created the task. The connector reported that `SKILL.md` was left on disk, and the test folder was then removed by hand.

Decision (2026-12-16): the rule deletes a carrier only from the session that created it. Step 2 gates this before any write, and the spent-carrier sweep applies the same gate (`agents/skills/maintenance/claude.md`, plan Task 6). A run woken by its own carrier now refuses at step 2 and writes no note, so the carrier stays until its creating session retires it or a person removes it in the app. The plan's `Ship when` step is not complete: it needs the two-part live round trip (Part A from the creating session, Part B from a fired run in another session).
