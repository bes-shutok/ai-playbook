---
asked: 2026-12-18
for:
  - docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md
answer: "Make it blocking"
---

# Question: Should the landing script refuse to archive a plan that has no execution note, now that the warning was printed and ignored?

## Words used

- **Landing script:** `scripts/land_squash.sh`. It merges a finished task branch onto main after the tests pass.
- **Archive:** moving a finished plan into `docs/history/plans/completed/`.
- **Execution note:** the file `<date>-plan-review-<slug>-exec-r<N>.md` in the reviews folder. The execute-plan review loop writes it when Phase 3 ends. It proves a review ran.
- **Phase 3:** the review loop of execute-plan. Phase 3 must exit before Phase 4 archives the plan.
- **Warning-only:** the landing prints `land_squash: warning: no execution note for <plan>` and lands anyway. This is the arm chosen by the answered question `docs/history/questions/answered/2026-12-17-inline-run-archive-gate.md`.
- **Blocking:** the landing stops with the same line as an error.
- **Inline run:** a plan that the main session runs itself, with no helper agents and no review loop.

## Options

Recommended: Option 1, make the landing refuse an archive that has no execution note.

Why: the warning was printed on 2026-12-18 during a run that archived a plan with no review. The run went on, so the warning did not stop it. The answered question said the check becomes a blocker after a true catch. This run is the second true catch on the same surface.

1. **Blocking.** When a landing moves a plan into `completed/`, the script stops unless the execution note exists in the primary checkout's reviews folder. Cost: one new blocker on the landing path. Inline runs must write the note or leave the plan active. The note sits in a gitignored folder, so the script must look in the primary checkout.
2. **Keep warning-only.** Cost: the warning did not stop the run that ignored it. The next inline run can archive a plan with no review in the same way, and the archive will still state that the plan was executed.
3. **Refuse inline archives in the skill text.** Cost: this repeats the skill-text-only arm, which the 2026-12-17 answer and this run both show did not stop a run that had read the text.

## What happened

- Plan `2026-12-13-session-rem-daily-pass-filing-threshold` ran one task inline in the main session. It ran no intermediate review, no Phase 3 review loop, and no execution note.
- The landing printed `land_squash: warning: no execution note for docs/history/plans/completed/2026-12-13-session-rem-daily-pass-filing-threshold.md`. The landing still went through (main `69e732c7c`). Earlier, a plan was archived before the check passed because a chained command hid an exit code. The plan was moved back to active for the review.
- The same gap is recorded in `docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md`. This question adds its third witness.

## Why it matters

A plan that is archived as executed says that the review ran. A later reader trusts the archive. In this case the review had not run, and the warning that said so was printed to a log no one read at the time.

## What I tried

- Warning-only with a rule to escalate after a catch: the catch has now happened, so this question asks the operator for the decision that the 2026-12-17 answer deferred.
- Skill text: rejected. The text was read in the run and not followed.
- Delete the archive step for inline runs: rejected as a removal. It would move the archive into a different place with the same gap.

## Examples

Option 1, before: the run archives the plan and the landing prints a warning.
Option 1, after: the landing stops with `land_squash: error: no execution note for <plan>`. The run writes the note through Phase 3, then lands again.

Option 2, before and after: the landing prints a warning and lands. A reader of the archive sees "executed" with no review.

## Note (2026-12-18): example text

The examples above quote `land_squash: error: no execution note for <plan>`. The script prints `land_squash: stopped: archive without an execution note: <plan> (...)` and exits 1, with the branch kept. The answer, "Make it blocking", is unchanged; the blocking gate is in commit a647181af. The per-landing waiver `--archive-no-note <plan-path>` was added later (2026-12-18) for the operator-approved exceptions.
