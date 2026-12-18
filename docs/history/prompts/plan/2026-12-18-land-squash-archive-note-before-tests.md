## land-squash-archive-note-before-tests

Added: 2026-12-18

Terms:

- Execution note: the file `*-plan-review-<slug>-exec-r<N>.md` that an archived plan needs in the reviews home before it can land.
- Archive check: the function `archive_checks` in `scripts/land_squash.sh`. It looks for the execution note and reads only file names.
- Slug: the archived plan's file name without its date prefix, in lowercase. For an archived plan it ends in `-completed`.

Work-type verdict: plan-worthy. The item changes `scripts/land_squash.sh`, which holds the merge landing lock and runs the tests, so the eligibility test excludes it (the guard-bearing path clause of the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md`).

Origins:

- `docs/history/backlog/2026-12-18-land-squash-checks-archive-note-after-the-test-run.md`

Roster note: single-origin group. The sibling rows on the same script have other mechanisms and keep their own items: `docs/history/backlog/2026-12-18-land-squash-retry-loses-race-with-main-during-tests.md`, `docs/history/backlog/2026-12-18-land-squash-message-from-newest-subject.md` and `docs/history/backlog/2026-12-18-land-squash-tee-blocks-on-orphan-holding-test-stdout.md`.

Cause check:

1. Seen: 29 on `scripts/land_squash.sh` (the `cause_check.py seen` count with the origin row excluded; the output opens with `seen: 29`). Most matches cite the script and do not repeat this defect. T1 is treated as yes under the rule the sibling entries apply.
2. Why chain: the symptom is a refusal that comes after a full test run. The attempt loop calls `run_tests`, then `lean_check`, then `archive_checks`. Commit `3f915cc0c` (2026-12-18) added the archive check, and it was put after the two existing steps. The check reads only file names, so it does not need the test result.
3. Level: mechanism. The order of three independent steps in one loop is wrong for the cheapest refusal.
4. Self-made: yes. The same script chose the order a day earlier.
5. Delete option: drop the execution-note check. Rejected below, because the archive convention needs the note.

Triggers: T1 yes (the count in point 1). T2 no: the fix adds no gate and no state field, because the check already exists. T3 no: one script and its test change. T4 no.

Resolution: lean

Cause evidence: `scripts/land_squash.sh` (the attempt loop: `run_tests`, `lean_check`, `archive_checks`) and the commit `3f915cc0c`.

Lean claim: no added gate or state. The existing archive check moves ahead of `run_tests`. The claim is not yet measured. The plan's first task measures the net non-test line change before certification. See `docs/history/prompts/plan/2026-12-14-lean-claim-unmeasured-before-certification.md`.

Prompt: author a plan with one task. The task moves the `archive_checks` call, and its refusal block, ahead of `run_tests` in the attempt loop of `scripts/land_squash.sh`. It keeps the call after `prepare`, because the check reads the squashed tree. Decide in the task whether `lean_check` moves with it. Probe before the plan states a fact: read the loop with `git show` at the base tip, and run `archive_checks` alone against a branch that archives a plan with no note. Add one test case to the existing landing test module. A branch that archives a plan with no execution note must stop before the test command runs. The test command stub must record that it ran zero times. Also decide whether `agents/skills/execute-plan/archive-and-cleanup.md` should state that `<slug>` keeps the `-completed` suffix. Change that file only if the decision is yes.

Rules for the wording:

- Change only the call order and the one test case, plus the one sentence in the Phase 4 text if the decision is yes.
- Do not change the retry, the lock, or the test command.
- Add no new gate and no new exit code.
- Keep the refusal text byte-identical.

Rejected alternatives:
- Keep the order and only name the `-completed` suffix in the Phase 4 text. Rejected: it fixes the misnamed note, not the missing note, and every refusal still costs a full test run. Evidence: scripts/land_squash.sh
- Drop the execution-note check from the landing script and rely on the archive step. Rejected: the check exists because an archive landed without a note. Evidence: commit 3f915cc0c
- Run the archive check in parallel with the tests. Rejected: it adds concurrency to a script that already holds a lock and a retry loop, and the check takes under a second. Evidence: scripts/land_squash.sh
- Skip the check when the test command is slow. Rejected: it adds a state-dependent branch and no witness shows a slow suite hides the note. Evidence: docs/history/backlog/2026-12-18-land-squash-checks-archive-note-after-the-test-run.md
