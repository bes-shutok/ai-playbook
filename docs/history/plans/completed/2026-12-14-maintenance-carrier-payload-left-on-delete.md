# Plan: Remove the payload folder of a retired maintenance carrier

Backlog origin: docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md
Driving force: code-quality
Surface: agents/skills/maintenance/claude.md, agents/skills/maintenance/state-file.md, agents/skills/maintenance/SKILL.md, scripts/test_scheduler_state_verify.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-14-carrier-payload-cleanup-net-growth.md
Plan review record: the review series .ai-playbook/reviews/2026-12-14-plan-review-maintenance-carrier-payload-left-on-delete-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 4h total, largest task 0.5h
Executed: yes

## Terms

- Carrier: the scheduled task that wakes a maintenance run again. Under Claude it is a one-shot task made with the scheduled-tasks connector.
- Payload: the prompt file `SKILL.md` that the connector writes in the task folder `~/.claude/scheduled-tasks/<task-id>/`.
- Task id: the kebab-case `taskId` the create call takes. It is also the folder name and the `name:` line of the payload.
- Retirement: the run deletes its own carrier on purpose, for example when the operator asks for an in-session run.
- Retirement record: the state-file note that `agents/skills/maintenance/SKILL.md` (Carrier retirement record) already requires before a carrier is deleted. Before Task 2 the rule named no shape.
- Recognition rule: the title, the opening prompt line, and the repository root that identify a carrier of this loop (`agents/skills/maintenance/claude.md`, Carrier).
- Retired id: the task id of the carrier the run deletes. Kept id: the task id of the successor carrier, when the run makes one; with no successor there is no kept id and the kept-id checks pass. A successor always gets a fresh task id, so the kept id never equals the retired id.
- Listing gate: the part of the ownership check that reads the connector listing (title, a non-null `fireAt` at or before this run's start, retired id differs from the kept id, kept id listed; no `lastRunAt` or `nextRunAt` is read).
- Folder gate: the part of the ownership check that reads the local task folder (id and path checks, plus the payload's opening line and repository root). It needs no connector call.
- Creator gate: the check that this session made the create call for the retired id. The connector deletes only a task the user named or one created in the calling session, so only the creating session may delete a carrier.
- Ownership gate: the listing gate, the folder gate, and the creator gate together; all pass before any state or connector write.
- Leftover folder: the task folder that stays on disk after the task is deleted.
- Dry patch: a trial edit of the planned text, measured and then reverted, used to price the plan.
- Sweep: the turn-start pass that deletes spent carriers and removes leftover folders, under the same folder gate as the retiring rule and the creator gate, so it deletes only carriers this session created.
- Net growth: non-test lines added to harness surfaces (paths under `agents/` or `scripts/`, and `AGENTS.md`) minus lines removed.

## Why

A deleted carrier leaves its payload folder on disk, and nothing in the maintenance text says who removes it. Left alone, the folder blocks reuse of its task id, because the create call refuses a name already in use. A cleanup that runs without an ownership gate could instead delete a live carrier. The listing holds the title but not the prompt, so the gate must also read the payload.

## Gist & Examples

TLDR: add one ordered cleanup rule for a retired carrier's payload folder, with its record, for code-quality (no unowned leftovers, no wrong deletes).

The rule is one bullet lead-in, `Retiring a carrier this run owns`, in the Carrier section of `agents/skills/maintenance/claude.md`. It runs six steps in a fixed order. A failed step ends the rule: no later step runs, and the closing report names the folder path, the retired id, and the reason.

1. Re-read the state file fresh. The retired id is the carrier that fired this run, and it equals `parent_automation_id`. A successor, if any, gets a fresh id (the kept id).
2. Gates, before any write. Id gate: the retired id matches `^[a-z0-9][a-z0-9-]*$`, and it differs from the kept id. Listing gate: the retired id's entry shows the recognition title in one-shot form and a non-null `fireAt` at or before this run's start, so the carrier has fired; a missing `fireAt` refuses; and with a successor, the kept id is listed. The rule reads no `lastRunAt` or `nextRunAt`. Creator gate: this session made the create call for the retired id; a run woken by its carrier is another session and refuses here, before any write. Folder gate: the scheduled-tasks home and the task folder are real directories, not symlinks; the folder holds only `SKILL.md`, a regular file; its `name:` line equals the id; its body holds the recognition opening line as a whole line, byte for byte, with this repository's realpath root. An absent folder (`lstat` finds nothing; a symlink at the path is refused, never absent) skips the folder gate and step 6.
3. Write the retirement note and re-read the state file to confirm it. The locked write first confirms that `parent_automation_id` still equals the retired id. An absent or invalid state file, a failed write, or a saturated prune ends the rule.
4. Delete the task through the connector, which must report success, then list again. The retired id must be absent, and the kept id (if any) must be present. An error, a timeout, or a result the tool marks as cut short ends the rule.
5. Under the lock, re-read the state. Only when `parent_automation_id` still equals the retired id, clear `parent_automation_id`, `parent_automation_form`, and `next_turn_at` in one targeted edit (with a successor, set them to the kept id's values). Any other value is left alone and reported.
6. Repeat the step 2 folder checks, remove `SKILL.md`, then `rmdir`. A folder that is already absent needs nothing. A failed removal ends the rule.

The end state of a failed step is report-only: the closing report names the folder, and nothing re-runs the rule by itself. When the connector already reported the delete, the report also says that the state still names the retired id. The residual window between the step 6 re-check and the removal is accepted: the folder sits in the user's own home directory, and this is a pet project with the local-adversary deferral.

The record reuses the existing `carrier-exit|` class with a key that cannot collide with the closing or observer notes: `automation_id=<retired id>|scheduled_at=null|outcome=no-op|detail=retiring:<reason>`, where the reason is a short token with no `|`. The `scheduled_at=null` key never equals the observer's key for a scheduled carrier, so the note neither suppresses nor duplicates the closing note. A null-scheduled note orders by its write time, so a fresh note never falls in its own prune slice. A session that retires a carrier and then closes writes two notes by design. The note records intent only: it is written before the delete, it stays if the delete later fails, and it is never evidence of deletion. Only an absent listing entry is that evidence. The record adds no prefix, no cap, and no writer class.

Examples:

- Before: a run deletes its carrier at the operator's request. The folder stays, and a later create with the same task id is refused. After: the run passes both gates, writes the note, deletes the task, sees the id gone from the listing, clears the carrier fields, and removes the folder.
- Before: a cleanup that trusts a folder name could remove the folder of the armed successor. After: step 2 refuses a retired id equal to the kept id, and nothing is deleted.
- The listing call fails after the delete. The rule skips the removal and reports the folder path. The folder stays, and the report is the end state.
- The connector removes the folder itself in a later version. Step 2 skips the folder gate and step 6 does nothing.
- The listing shows the right title but the payload names a sibling checkout of the same directory name. Step 2 refuses on the whole-line root check, and nothing is written or deleted.
- A run woken by its own carrier did not create that task. The creator gate refuses at step 2 before any write: no `retiring:` note is written, the carrier stays listed, and the report names the folder path and the retired id. The creating session retires the carrier later, or a person removes it in the app.

## Outcome

Aim: a retired carrier leaves no payload folder, and no cleanup can touch a live carrier.

- The Carrier section owns every step after the delete call, so no run improvises a cleanup.
- The retirement record has one shape, one home, and one write sequence, and it cannot suppress or duplicate the closing note.
- A state file already at the 30-note cap keeps its cap when the record is appended, and the fresh record is never the note pruned.

Gate delta: adds one duty bullet and one sweep bullet (six ordered steps, mostly refusals of the form report-and-end) and one note use inside the existing `carrier-exit|` class; adds no schema field, no prefix, no cap, no writer class, and no blocking review-layer step; removes nothing. Priced by the operator answer in `docs/history/questions/2026-12-14-carrier-payload-cleanup-net-growth.md`, which approves the net growth. The operator question described option 1 as adding one note prefix; this plan adds none, so it supersedes that estimate downward. Measured by dry patch of the folded text on 2026-12-14 (reverted): about 1.5 KB in `claude.md`, as one long bullet (plus 1 non-test line; the operator's "about 8 lines" priced the same text as short lines). Re-measured at Task 1 on 2026-12-14: the committed rule adds 9 lines and 2,517 bytes to `claude.md` (8,395 to 10,912 bytes), above the dry-patch estimate; the operator approval counted lines (about 8), so the line count is the figure to weigh; about 700 bytes planned in `state-file.md` (net zero lines, text appended to an existing paragraph), no change elsewhere. Re-measured at Task 2 on 2026-12-14: `state-file.md` gains 1,065 bytes (74,613 to 75,678, one paragraph line, net zero lines) and `SKILL.md` gains 187 bytes; the state-file figure is above the 700-byte plan estimate. The state file was already over the advisory Part 4 target on main; the budget check reports no new blocking class. Task 1 and Task 2 re-measure the real edit. Sunset: review on 2027-03-14, or earlier when the connector's delete call removes the folder itself or changes its id or folder rule. Expected catch frequency: one leftover folder per retired carrier (operator-requested in-session runs). False-positive cost: a refused retirement leaves the folder and a report, so the cost is one manual cleanup.

## Assumptions

- assume the connector leaves `SKILL.md` on disk after a delete on purpose; basis: the delete tool's own description says "The task's SKILL.md file is left on disk so the prompt can be recovered". The backlog row's inference ("not from the tool's documentation") is therefore replaced by this observation.
- assume the task folder name equals the task id and the `name:` line; basis: the folder `~/.claude/scheduled-tasks/claude-overlay-probe-20261120/` holds `name: claude-overlay-probe-20261120`, and the create tool says `taskId` is "used as the directory name". No live delete has been run for this plan.
- assume the loss of the recovery copy is accepted; basis: the backlog row names the leftover payload itself as the defect, and the removal is its requested outcome. The removal applies only to a carrier whose run has already re-derived its state from disk and recorded the retirement, never to a pending carrier.
- assume the live state file is already at the 30-note `carrier-exit|` cap; basis: a probe on 2026-12-14 appended one note to a copy of the live state and `scripts/scheduler_state_verify.py` reported 31 notes against the cap of 30. The append therefore prunes in the same edit, as the existing paragraph requires. A null-scheduled note orders by its write time, so the saturation arm (a fresh note inside its own prune slice) cannot trigger for it.
- assume the connector listing carries no prompt text and no pagination; basis: the list tool's documented fields are taskId, title, description, schedule, cronExpression, fireAt, enabled, nextRunAt, lastRunAt, and path, and it takes no paging parameter. The opening prompt line and repository root therefore come from the payload body (the folder gate), whose front matter holds only `name:` and `description:`.
- assume the verifier counts a `retiring:` note with `scheduled_at=null` inside the `carrier-exit|` cap and needs no change; basis: the same probe showed the cap message only, with no grammar finding for the note. A pin test in Task 2 covers the null-scheduled case, which the existing cap tests do not.
- assume the connector refuses a delete of a task an earlier session created (its rule: delete only a task the user named or one created in this session); basis: the delete description, the 2026-11-20 round trip created and deleted in one session, and the 2026-12-16 live round trip, where the fired run's delete was refused. The creator gate (step 2) therefore allows the delete only in the creating session, and the Ship-when round trip checks both sides.
- assume a fired one-shot still lists with the recognition title in one-shot form, so the listing gate passes for a run woken by its own carrier; basis: the 2026-12-16 live round trip, where the fired run listed the carrier with a non-null `fireAt`. The creator gate then refuses that run's delete, so the commonest retirement waits for the creating session.
- assume the existing field paragraph's actor-clears and arming writes cover step 5 without a new writer class; basis: `state-file.md` already lets rearm-on-touch sessions edit `parent_automation_id` and `parent_automation_form` by targeted edit. Task 2 reads that paragraph and names the edit in the sentence it adds.
- assume prose steps are enough and no helper script is needed; basis: the held patch of 8 lines was reviewed over six rounds and the findings concerned order, ownership, and record shape, not a missing script. A helper script adds tens of lines against an approved small growth, and a witnessed misfire would reopen it. Without a script the rule's witnesses are review checks of the rule text and the one live round trip, not executable tests.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- safety: the rule deletes nothing that is not a carrier of this loop that has run or is retired, or a leftover folder of this loop that passes the folder gate; every unsafe input ends in report-only.
- order: every check that needs only the id and the local paths runs before the record write, and the record is written before the connector delete.
- simplicity: no new prefix, field, cap, or writer class; net growth stays at the measured 4,043 bytes and 10 lines (one long bullet and the sweep bullet, re-measured after the residual fix pass) in `claude.md`.
- consistency: `claude.md`, `state-file.md`, and `SKILL.md` name the same record shape.

**Done when:**
- `agents/skills/maintenance/claude.md` carries the six ordered steps in its Carrier section.
- `agents/skills/maintenance/state-file.md` names the retirement note in the `carrier-exit|` paragraph, and `agents/skills/maintenance/SKILL.md` points to it from the Carrier retirement record bullet.
- The verifier pin test passes, and the Validation Commands sweeps pass.

**Ship when:**
- The user runs one live round trip in two parts, with the scheduled-tasks tool. Part A: in one session, create a one-shot carrier, let it fire, then apply the rule from that creating session; report the task id, the listing before and after the delete, whether the connector accepted the delete, and whether step 6 removed the folder. Part B: a fired run in another session applies the rule to a carrier that session did not create; report that step 2's creator gate refuses with no `retiring:` note and no connector delete. The round trip also records the `fireAt` value before and after the wake, which Task 4's gate depends on. [class: OPERATIONS_FOLLOW_UP] Evidence owner: the user; closure: the backlog row `docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md` is closed after the report. A refused delete, a listing without the one-shot form, or a folder that remains reopens the row with the observed behavior. Until then the id-to-folder mapping is an assumption.

### Task 4: Gate on the wake time alone

Context surface: the plan's Terms (Listing gate) and the `Ship when` item; referenced, never restated.

Files:
- `agents/skills/maintenance/claude.md`
- `docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md`

Why: the operator chose on 2026-12-16 to rely on the connector's wake time (`fireAt`) alone, so the rule no longer waits on a live reading of `lastRunAt`. The retiring run is the carrier that fired it (step 1), so its own fire needs no further proof. The sweep treats a past `fireAt` as spent, so a carrier that never fired is swept too. This is accepted, and the live round trip must check it.

- [x] Step 2's listing gate in `claude.md` requires a non-null `fireAt` at or before this run's start, and a missing value refuses. The Gist step 2 and Terms carry the same wording. [class: IMPLEMENTATION_REQUIRED]
- [x] The spent-carrier sweep in `claude.md` deletes a listed carrier only when its `fireAt` is set and before this turn's start minus 10 minutes, and every other check holds. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness: given a retired id whose `fireAt` is missing or after this run's start, expects refusal with no write. Given a listed carrier whose `fireAt` is missing, expects the sweep to refuse it. Given a listed spent carrier whose id is `parent_automation_id`, expects refusal. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: gate carrier retirement and sweep on the wake time alone` [class: IMPLEMENTATION_REQUIRED]

### Task 5: Fix the three residual findings of the final pass

Context surface: the question file `docs/history/questions/2026-12-15-carrier-cleanup-residual-blocking.md` (answer 1), the sweep bullet in `claude.md`, and the three findings listed in the manifest; referenced, never restated.

Files:
- `agents/skills/maintenance/claude.md`
- `docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md`

Why: the final pass found that the sweep can delete the running carrier when the state file is stale, can delete another clone's carrier when its folder is absent, and never removes a folder whose carrier is already gone.

- [x] The sweep reads the state file first. An absent or unreadable state file means the run deletes nothing and reports. [class: IMPLEMENTATION_REQUIRED]
- [x] The keep set holds `parent_automation_id`, the kept id, and every carrier whose `fireAt` is at or after this turn's start minus 10 minutes. [class: IMPLEMENTATION_REQUIRED]
- [x] A listed carrier is deleted only when its folder exists and passes the full folder gate with the repository root check. A folder whose id a complete listing does not show is removed by the same gate and step 6. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness: an unreadable state file deletes nothing. A carrier with a `fireAt` at the turn's start is kept. A listed carrier with an absent folder is refused. A folder with another clone's root is refused. A folder with a matching root and no listed carrier is removed only after a complete listing. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: close the three residual sweep findings of the final pass` [class: IMPLEMENTATION_REQUIRED]

### Task 6: Gate the connector delete on the creating session

Context surface: the plan's Terms (Creator gate) and the `Ship when` item; referenced, never restated.

Files:
- `agents/skills/maintenance/claude.md`
- `docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md`

Why: the 2026-12-16 live round trip showed the connector refuses a delete from a run that did not create the task, so the fired run's step 4 refused. The operator chose on 2026-12-16 that only the creating session deletes. The creator gate moves that refusal to step 2, before any write, so no retirement note is written for a delete that cannot happen.

- [x] Step 2 of the retiring rule in `claude.md` carries the creator gate: this session made the create call for the retired id; otherwise the rule ends before any write. [class: IMPLEMENTATION_REQUIRED]
- [x] The sweep in `claude.md` deletes a listed carrier only when this session created it; a carrier an earlier session created is reported and kept. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness (read of the rule text): given a run woken by its own carrier, step 2 refuses with no note written and no connector call. Given the creating session after the wake, the gate passes. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: gate carrier delete on the creating session` [class: IMPLEMENTATION_REQUIRED]

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/claude.md` (Task 1)
- `agents/skills/maintenance/state-file.md` (Task 2)
- `agents/skills/maintenance/SKILL.md` (Task 2)
- `docs/history/questions/2026-12-14-carrier-payload-cleanup-net-growth.md` (the operator decision; read only)

**Tests:**
- `scripts/test_scheduler_state_verify.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Leftover folders of execution children (`maintenance-exec-surface-material-worker-decisions/` and its kind); they get their own backlog row.
- The ZCode overlay and the Codex overlay; neither uses the scheduled-tasks connector.
- The create recipe, the recognition rule, and the payload text; unchanged.

## Validation Commands

```bash
grep -c 'Retiring a carrier this run owns' agents/skills/maintenance/claude.md
grep -c 'retiring:<reason>' agents/skills/maintenance/state-file.md
grep -c 'retiring:' agents/skills/maintenance/SKILL.md
scripts/py_guard.sh python3 scripts/test_scheduler_state_verify.py
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/maintenance scripts/test_scheduler_state_verify.py
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/maintenance/claude.md
```

### Task 1: Add the ordered cleanup rule to the Carrier section

Context surface: the plan's Terms, this task, and the Gist & Examples six steps; referenced, never restated.

Files:
- `agents/skills/maintenance/claude.md`

The change is prose only, so its witnesses are review checks of the rule text. Each names the input and the step that must refuse it.

- [x] The Carrier section carries the bullet lead-in `Retiring a carrier this run owns` and the six steps of Gist & Examples in that order, each failed step ending the rule with a report of the folder path, the retired id, and the reason. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness: given a retired id equal to the kept id, expects step 2 to refuse. Given a payload that names a sibling checkout or a longer root that contains this root as a substring, expects step 2 to refuse on the whole-line check. Given a `parent_automation_id` that no longer equals the retired id, expects step 3 to refuse before any write. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness: given a symlinked scheduled-tasks home or task folder, a folder holding a file besides `SKILL.md`, a `SKILL.md` that is not a regular file, or a `name:` line that differs from the id, expects step 2 to refuse before any state or connector write. Given an absent folder, expects steps 2 and 6 to skip the folder work and the delete to proceed. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness: given a failed, timed-out, or cut-short listing after a successful delete, a retired id still listed, or a kept id missing, expects step 4 to end the rule with no removal and a report naming the folder path. Given a connector refusal, expects the rule to end with a report. [class: IMPLEMENTATION_REQUIRED]
- [x] Review witness: given an absent or invalid state file or a saturated prune, expects step 3 to end the rule before the delete. Given a successful delete with no successor and an unchanged `parent_automation_id`, expects step 5 to clear the carrier fields. Given a changed `parent_automation_id`, expects step 5 to leave the fields alone and report. Given a symlink at the task-folder path, expects a refusal, not an absent-folder skip. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: order the payload cleanup of a retired Claude carrier`; the message states the re-measured `git diff --numstat` for `claude.md`, and the Gate delta line is updated if it exceeds about 1.5 KB. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Give the retirement record one shape and pin it

Context surface: the plan's Terms, this task, and the Gist & Examples record paragraph; referenced, never restated.

Files:
- `agents/skills/maintenance/state-file.md`
- `agents/skills/maintenance/SKILL.md`
- `scripts/test_scheduler_state_verify.py`

- [x] The `carrier-exit|` paragraph names the retirement note: `automation_id=` the retired id, `scheduled_at=null`, `outcome=no-op`, `detail=retiring:<reason>` with a short reason token and no `|`, written before the connector delete by the retiring session through its own class's existing targeted-edit mode and the existing lock paragraph. The paragraph states that the note records intent only and is never evidence of deletion. [class: IMPLEMENTATION_REQUIRED]
- [x] The same paragraph amends the clause that says `null` rides only a session with no scheduled carrier, so it also names the retirement note; and it states the dedup rule: the note's key differs from the closing and observer notes, so it neither replaces nor suppresses them, and a session that retires a carrier and then closes writes two notes by design. Read the paragraph after the edit; expects no sentence that contradicts the amended clause. [class: IMPLEMENTATION_REQUIRED]
- [x] The sentence names the edit that clears or re-points `parent_automation_id`, `parent_automation_form`, and `next_turn_at` at step 5, after reading the field paragraph. It names no new writer class. [class: IMPLEMENTATION_REQUIRED]
- [x] The Carrier retirement record bullet in `agents/skills/maintenance/SKILL.md` points to that paragraph and names `carrier-exit|` and `retiring:`; the bullet text otherwise stays. [class: IMPLEMENTATION_REQUIRED]
- [x] Pin tests in `scripts/test_scheduler_state_verify.py`, named `test_carrier_exit_retiring_null_scheduled_at_cap_exit_0` and `test_carrier_exit_retiring_null_scheduled_over_cap_exit_1`, built like `test_carrier_exit_notes_over_cap_exit_1` with the `carrier_exit_note`, `note_stamps`, and `write_fixture` helpers: 30 notes expect exit 0 with `OUTCOME: pass`; 31 notes expect exit 1 with `carrier-exit`, `30`, and `OUTCOME: fail` in the output. In both, the newest note is the retiring note (`scheduled_at` null, `detail=retiring:test`) and the others are scheduled notes. The new arm is the retiring-shaped null-scheduled newest note. [class: REPOSITORY_TEST]
- [x] Run `scripts/py_guard.sh python3 scripts/test_scheduler_state_verify.py`; expects GREEN. [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: give the carrier retirement record one note shape`; the message states the re-measured byte change of `state-file.md`, and the Gate delta line is updated if it differs from about 700 bytes. Run `python3 scripts/skill_text_budget.py --check`; expects no new blocking class. [class: IMPLEMENTATION_REQUIRED]

### Task 3: Record the acceptance step and its owner

Context surface: the plan's Terms, this task, and the `Ship when` item; referenced, never restated.

Files:
- `docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md`

- [x] The backlog row keeps its open status and names the plan, the owner (the user), and the one live round trip as its closing step; given the row after the edit, expects no closed marker and the plan path in its text. [class: IMPLEMENTATION_REQUIRED]
- [x] The row records the connector's documented behavior (the payload is left on disk so the prompt can be recovered) beside its earlier inference, so the next reader sees the observation. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `backlog: tie the carrier payload row to its plan and live round trip` [class: IMPLEMENTATION_REQUIRED]
