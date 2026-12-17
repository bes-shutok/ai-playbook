# Exec turn ran a plan inline and skipped the execute-plan gates

Surface: maintenance exec lane (agents/skills/maintenance/template-execution.md, agents/skills/execute-plan/SKILL.md)
Driving force: reliability
Added: 2026-12-17
Status 2026-12-17: the archive part of the first two witnesses (a plan archived with no execution note or a failing archive check) is covered by the warning-only landing step in `docs/history/plans/completed/2026-12-17-inline-run-archives-without-gate.md` (that step became blocking for a missing execution note on 2026-12-18; see the next status line). Remedies 1 and 3, a landing with no archive move, and the later `test-disputed-review-claims` witness stay open. This row is kept because that witness arrived on main before the plan's archive commit landed.

Status 2026-12-18: a third witness (below) shows the warning line printed and the run went on to archive. The operator answered "Make it blocking" (`docs/history/questions/answered/2026-12-18-execute-plan-archive-after-landing-warning.md`). `scripts/land_squash.sh` now stops the landing before the merge when an archived plan has no execution note. Archive-check findings stay warning-only.

## Witness

Manual `/maintenance exec in order of urgency` on 2026-12-17 landed plan `2026-12-15-maintenance-stops-after-one-plan` (commits 1c4e3acf5 and 1b0388acc on main). The run:

- ran the plan's tasks inline in the primary session instead of through the execute-plan child blueprint;
- skipped the Step 0.5 readiness gate (`scripts/plan_readiness.py`) and wrote no plan review record;
- skipped the Phase 3 review loop and ran no review panel before landing;
- stopped after one plan although the ask named the queue, and the rule it had just landed says such an ask binds the continuation directive.

The skipped review was reported as "not verified" in the turn record, not caught by any gate.

## Cause check

- The run did not load the execute-plan skill or template-execution before starting work. The skill was treated as optional ceremony for a "one-bullet" change, so the bounded-session judgment replaced the procedure.
- Nothing in the landing path refuses a landed plan that has no Phase 3 review record. `land_squash.sh` checks tests and the lean check only.
- The exec lane has no structural check that the chosen plan's continuation rule was applied (the one-plan stop was recorded as a choice, not checked against the directive).

## Candidate remedies (not decided)

1. Make the exec turn load execute-plan and template-execution as a first step, and record `execute-plan-loaded` in the turn record.
2. Require a `-code-review-r<N>.md` record in the landing gate for plans whose Executed field is set by an exec run.
3. Add a survey check that an exec ask with queue wording records `selection-order` and continues, so a stop after one plan needs a named reason.

Investigate before choosing: compare the landing gate's current checks with the execute-plan Phase 3 exit criteria, and decide whether remedy 2 belongs in the lean check or in done.

## Second witness (2026-12-17, plan `2026-12-15-resolve-ticket-id-before-it-names-artifacts`)

A user-typed `exec <plan slug>` ran a one-task plan inline in the primary session's worktree with the same gaps:

- no sub-agent launch and no check that native delegation was unavailable, although `agents/skills/execute-plan/invocation-and-orchestration.md` (anti-patterns table, "Parent implements Task 1, N inline in one turn") limits inline work to prelaunch unavailability or verified worker termination;
- the execute-plan module files were not loaded before Phase 0 work, though the router says to load `invocation-and-orchestration.md` before any plan-path gate or Phase 0 step;
- no Phase 3 review loop and no review panel ran before the plan was archived as executed in the same run, so the archive claimed a completion the review gate never checked.

Cause check: the run judged a one-task plan too small for orchestration and let the plan's execution budget stand in for the skill's gates. The same cause as the first witness: the skill text was available but was not read as the procedure. Recurrence confirmed, so this row carries both witnesses and no new row was written.

Investigate scope for this row: whether the archive step should wait for the Phase 3 exit (`archive-and-cleanup.md`), and whether a plan header or landing check should refuse an archive without a review record.

## Second witness (2026-12-17, plan test-disputed-review-claims, Task 1)

Parent-run Phase 0 and Phase 1 of plan `2026-12-15-test-disputed-review-claims` (worktree branch `exec/test-disputed-review-claims-t1`):

- launched the implement worker without recording the scope digest in the manifest first (the launch digest was never written);
- ticked the replay checkbox before the fresh-context replay had run. The earlier replay was same-context. The tick was reopened after the gap was found, and a fresh replay agent then ran;
- wrote a boundary row that claimed the learn leg had run. The learn leg had not run. The row was removed and the leg was run afterwards.

These are the same family as the witness above: a gate or record that the parent wrote as satisfied before the check ran.

## Third witness (2026-12-18, plan `2026-12-13-session-rem-daily-pass-filing-threshold`)

The main session ran the one-task plan inline and skipped the intermediate review, the Phase 3 review loop, and the execution note. It then archived the plan with `git mv` before Phase 3 exited. The landing printed `land_squash: warning: no execution note for <plan>` and landed anyway (main `69e732c7c`). The warning did not stop the run. The plan was moved back to the active folder for the review.

Cause check (same family as the first two witnesses): the run read the execute-plan dispatch and placement modules but not the Phase 3 module until after the archive. It judged a one-task plan too small for the full procedure. A chained `&& echo` also hid an archive-check exit code, so the plan moved before the check passed.

## Fourth witness (2026-12-18, interactive `/maintenance exec in order of urgency`)

The session landed `2026-12-17-ad-hoc-landing-panel-gate-unreachable-in-session` on main (commit 9a011e300) with the plan's tasks run inline in the primary session. Observed:

- `scripts/plan_readiness.py` ran and passed before the claim. That gate was not skipped.
- The execute-plan Phase 3 module was not loaded, and no review panel ran. The request did not ask for sub-agents, so the session self-reviewed and reported the review as self-review.
- No `children[]` record and no Step 6 state write were made for the in-session run.
- The landing ran `land_squash.sh` with the required suite; the suite ran twice (worktree and landing).

Cause check: the exec turn had no gate that required the Phase 3 record or the state record before landing. The interactive case, with no spawn request, resolves the panel conflict silently, so the turn ends as if the review had run. Investigate: whether an interactive exec without a spawn request should record a named must-review disposition in the turn record before landing.
