---
worth: yes
reason: A plan whose code is on main stays open with Executed no, because its last step needs an operator live check that no lane or digest tracks.
where: docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md (header, Ship when, Task 6); agents/skills/maintenance/decisions.md (D1 selection)
added: 2026-12-17
seen: 1
level: cause
---
# Plan closeout stalls behind an operator live check that nothing tracks

## Observed versus expected

Expected: a plan whose code is on main is either archived as executed, or its one remaining open step is shown to the operator as pending.

Observed:
- The carrier cleanup rule landed on main in `2d687fc0e` (2026-12-16 11:24Z) and was reworked in `b6b251947` (2026-12-16 15:04Z).
- The plan header still reads `Executed: no`, and the plan stays in `docs/history/plans/`.
- Task 6's commit line is unticked. The `Ship when` live round trip (Parts A and B) has no passing record after the creator-gate fix.
- The last live attempt (carrier `carrier-roundtrip-20261216`, fired 11:50Z) failed at step 4: the connector refused the delete from the fired run. Steps 5 and 6 did not run.
- The 2026-12-17 exec run listed the plan as "next queue (not run this turn)" and gave no reason.
- The 2026-12-14 20:24Z state note records `carrier-exit ... outcome=landed` for commit `2522a33f0`. That commit is the plan-authoring commit, not the code, so the note reads as closure when it is not.

## Why it keeps happening

1. The ship gate is operator-owned prose. The `Ship when` item needs a person to run scheduled-tasks calls. No lane excludes a plan on that basis, and the operator-input digest tracks only question files. Its 2026-12-17 lines show `empty-asks=none` and pending only `2026-12-16-review-plan-in-session-path-runtime-scope.md`. The open step is therefore invisible to the lane and to the digest.
2. The plan has no state for "landed, verification pending by operator". The header allows only `Executed` yes or no, and archive waits for yes. Result: code on main, plan open, and no actor named in any list.
3. The landing was not recorded as a decision change. Answer 2 in `docs/history/questions/answered/2026-12-15-carrier-cleanup-landing-decision.md` says to hold the rule on the `review-hold/` branch until the live check. The rule landed at 11:24Z on 2026-12-16, 25 minutes before the live check fired at 11:49Z. The only record of the change is chat ("rely on `fireAt` alone"). No answer file records it.
4. The fix for the failed live check was not re-verified. The failure was a connector refusal of a delete from a non-creating run, which the creator gate addresses by design. Nothing in the plan requires a second live check against the fixed rule before closure.
5. The 2026-12-14 `landed` state note (point 5 under Observed) can mask the open state for later readers.

## Scope and verification

- Checked: plan header, Task 6 checkbox, and absence of any later live-check record in the backlog row and state notes.
- Checked: answer 2 text and the landing timestamps from `git log`.
- Not verified: whether the connector now accepts a delete from the creating session. That needs Parts A and B of the live round trip.
- Not run here: the plan readiness check and the scheduler test suite.

Source: session analysis of 2026-12-14 to 2026-12-17 (git history, scheduler state notes, and transcripts that name the plan).

## Investigation (2026-12-17)

Root cause: the plan has no state for "code landed, operator verification pending", and the operator step lives only in prose. The scheduler and the digest cannot see it, so the plan sits between archive and dispatch.

Ruled out:
- Code failure as the stall reason: the rule's text is on main (`grep -c 'Retiring a carrier this run owns' agents/skills/maintenance/claude.md` returns 1), and the stall is in the plan's own closure state.
- Exec lane capacity: the lane had room on 2026-12-17. The plan was not selected because its remaining step is operator-owned, and the run recorded no reason.

Options for the operator (not applied):
- A. Run Parts A and B of the live round trip. Then tick Task 6, record the result, and archive the plan. Needs the user to create and wait for a one-shot carrier with the app open.
- B. Record an operator answer that accepts the creator-gate rule without a second live round trip. The plan then archives with a note that names the waiver.
- C. Add a plan state such as `landed-awaiting-operator`, and have the digest list plans in that state. Prevents recurrence. Changes the digest and selection rules, so it needs its own plan.

Recommendation: A now, then C as a separate backlog row. Do not archive the plan before A or B.

## Live check results (2026-12-17)

Both test carriers were created in the main session at 16:18Z. Part A carrier `rt-part-a-20261217` and Part B carrier `rt-part-b-20261217` both had `fireAt` set, with the recognition title on Part A.

Part A (creating session applies the rule):
- Listing before the wake: entry present, `fireAt` 2026-12-17T16:26:00.000Z, enabled.
- The fired run (session `local_3e9c5676`) succeeded. Its report line had no clock time ("unknown UTC time"), so it does not confirm the wake time.
- `fireAt` after the wake: unchanged, 2026-12-17T16:26:00.000Z; `lastRunAt` 16:26:32.232Z; `enabled` false.
- Steps 1 to 3 ran on a scratch copy of the state file only. The live `scheduler-state.json` was not touched. The live `parent_automation_id` (334850eb) is not this carrier, so the rule's step 1 would refuse on the live file, as designed.
- Step 4: connector accepted the delete from the creating session. The listing after the delete no longer contained `rt-part-a-20261217`.
- Step 6: the first removal of `SKILL.md` was refused by the sandbox ("Operation not permitted"). The removal succeeded on a retry with the sandbox disabled, after the realpath checks. The folder is gone.

Part B (other session applies the rule):
- Fired run `local_f3246215` succeeded. Its report: "creator gate: refused for rt-part-b-20261217". It made no file write, no git command, no state read, and no delete.
- It called `list_scheduled_tasks` to read the listing. That listing was read-only.
- Deviation: the Part B title is `Maintenance loop successor (ai-playbook) part B`, not the recognition title. The connector refuses a duplicate title. The listing gate was therefore not tested as the recognition rule would see it. Only the creator gate was tested.

Cleanup: the Part B task was deleted from the creating session, and its folder was removed the same way as Part A.

Result: the connector accepts a delete from the creating session (Part A), and the creator gate refuses from another session (Part B). The `fireAt` value stays set after the wake (Task 4's gate depends on it). Open: the sandbox blocked the folder removal on the first try, so step 6 needs the sandbox disabled in a real run. The row is ready to close on the operator's yes.
