---
asked: 2026-12-17
for:
  - docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md
  - docs/history/plans/2026-12-17-inline-run-archives-without-gate.md
answer: "Warning-only (Recommended): option 1, a warning-only landing check, answered in chat on 2026-12-17."
---

# Question: Should the landing script check for a review note before a finished plan is archived, though only this repository's incidents support it?

## Words used

- **Landing script:** `scripts/land_squash.sh`. It merges a finished task branch onto main after the tests pass.
- **Archive:** moving a finished plan into the `docs/history/plans/completed/` folder.
- **Archive check:** the command `cause_check.py archive-check --arm completed <plan>`. It reads unticked boxes, the disposition section, open code fences and listed question files. It does not read review records.
- **Execution note:** the short file `<date>-plan-review-<slug>-exec-r<N>.md` in the reviews folder. Execute-plan writes it when its review loop ends. It lists the final commit and the review records. It proves a review ran. It does not prove the review found nothing blocking.
- **Inline run:** a plan that the main session runs by itself, with no helper agents.
- **Phase 3 and Phase 4:** the review loop and the archive step of execute-plan. Phase 4 says to confirm the execution note and run the archive check before the move.
- **Machinery:** a gate, check, validator or similar duty that blocks or warns. The admission rule in `AGENTS.md` asks for a witness from another project, or an answered question file, before new machinery is added.
- **Warning-only:** the check prints a line and blocks nothing.
- **T2:** the cause-check trigger that fires when a fix adds machinery.
- **A1:** the ask condition that applies when no lean option exists. A lean option adds no machinery.
- **Seen:** the number of earlier backlog rows and plans that name the same surface.
- **T1:** the cause-check trigger that fires when Seen is 3 or more.
- **`agents/skills/execute-plan/archive-and-cleanup.md`:** the execute-plan file that holds Phase 4.
- **`docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md`:** the saved finding that this question decides.
- **`2026-12-15-maintenance-stops-after-one-plan`:** a plan that a maintenance run landed inline.
- **`2026-12-15-resolve-ticket-id-before-it-names-artifacts`:** a plan that a manual run archived inline.
- **`land_squash: warning: no execution note for <plan>`:** the line that Option 1 would print.

## Options

Recommended: Option 1, add the check to the landing script as a warning-only line.

Why: the admission rule says new machinery starts warning-only, and both incidents come from this repository alone.

1. **Warning-only.** When a landing moves a plan into the completed folder, the landing script runs the archive check and looks for the execution note. It prints a warning line for each failure and lands anyway. Cost: a run like the two witnessed ones still lands, and the warning is read only afterward. It becomes a blocker only after a true catch. Review date: 2027-03-17.
2. **Blocking.** The same two checks stop the landing. Cost: one new blocker without a witness from another project, so it needs your approval of the net growth. A plan with unticked boxes and no waiver stops the landing, and so does an inline run with no note. The note sits in a gitignored folder, so the script must look in the right checkout.
3. **No new check.** Keep the skill text as it is. Cost: the two witnessed bypasses can happen again. The text was available and ignored both times.

## What happened

On 2026-12-17 two runs archived or landed plans without the execute-plan gates:

- A manual maintenance exec run landed plan `2026-12-15-maintenance-stops-after-one-plan` (commits 1c4e3acf5 and 1b0388acc). It ran the tasks inline, ran no review loop, and reported the review as "not verified".
- A manual exec run of plan `2026-12-15-resolve-ticket-id-before-it-names-artifacts` ran one task inline and archived the plan as executed. No review loop ran first.

`agents/skills/execute-plan/archive-and-cleanup.md` already says to confirm the execution note and run the archive check before the move. The landing script runs neither. The backlog row is `docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md`.

## Why it matters

A plan archived as executed claims a review that never ran. A later reader trusts the archive. The skill text did not stop either run, so the next inline run can skip the gate in the same way.

## What I tried

Cause pass (root-cause skill):

- Seen is one other row on the execute-plan surfaces, below the T1 trigger of three. The landing script itself has Seen 22, but those rows are about other landing defects.
- The cause is a procedure that exists and was not followed. Both runs judged the plan too small for the full procedure.
- Skill text only: rejected. The text exists and was ignored twice.
- Move the archive step after the Phase 3 exit: rejected. Phase 4 already states that order.
- Exec-lane survey change (remedy 3 of the row): rejected. It addresses the stop after one plan, not the archive bypass.
- Removal: rejected. The archive gate guards a witnessed failure, so there is nothing to delete.
- Option 1 and 2 are a landing check that reuses the archive check and the existing note name. They add no script and no record format. They do add a gate at a new place, so T2 fires and A1 applies. The only witnesses are the two incidents above, and both are inside this repository. The admission rule says that never qualifies, so no plan can be written until you answer.
- No existing blocker is retired by either option.

## Examples

Option 1, before: a run moves a plan to the completed folder with no execution note. The landing finishes with no message.
Option 1, after: the same landing finishes and prints `land_squash: warning: no execution note for <plan>`.

Option 2, before: the same run lands.
Option 2, after: the landing stops with the same line as an error. The run writes the note or ticks the boxes, then lands again.

Option 3, before and after: the run lands with no message. A reader of the archive cannot tell that no review ran.
