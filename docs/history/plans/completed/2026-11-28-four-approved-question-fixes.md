# Plan: Apply four approved workflow fixes

Backlog origin: none
Driving force: code-quality + simplicity
Surface: agents/skills/done/SKILL.md, scripts/run_required_test_suite.py, agents/skills/execute-plan/worktree-first.md, agents/skills/execute-plan/implementation-loop.md, agents/skills/root-cause/SKILL.md, agents/skills/investigate/SKILL.md, agents/skills/receiving-review/SKILL.md, agents/skills/review-plan/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-27-required-suite-retry-clean-scratch-lean-growth.md
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-four-approved-question-fixes-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 0.75h
Executed: yes (8d22eb6e5)

## Terms

- Review artifacts: Gitignored review records produced in a run's worktree and copied to the primary checkout for retention.
- Failed-run closeout: the done skill's branch-retention path after a failed landing.
- Suite report: the JSON output selected through the required-suite runner's `--json-report` option.
- Matched campaign: a runner invocation using `--matched-workers` to compare runs.
- Linked skill folder: a runtime skill location that resolves through a symbolic link to tracked paths in the primary checkout.
- Sanctioned sync: a copy from the active run branch into the linked skill folder whose full bytes match the branch version.
- Seen: the root-cause skill's count of recent records about the same surface, used to detect recurrence.

## Why

Four workflow failures already have recorded operator decisions. Applying those decisions together preserves review records, keeps retry evidence current, protects approved skill syncs, and teaches the recurrence measurement in one place.

## Gist & Examples

TLDR: Apply four recorded decisions to improve correctness and reduce duplicated instructions.

- Before: a failed landing instruction can lead to deletion before transfer verification, a stopped suite can leave an old report at the retry path, a linked copy can be mistaken for foreign changes, and a copied measurement command can omit required arguments.
- After: failed-run removal follows a verified transfer, the suite runner clears its own previous file before a run starts, both execution checkpoints recognize a verified linked copy, and three callers follow the root-cause procedure.
- Edge cases: retain the worktree on unverified transfer, preserve stdout report mode, and keep unrelated or mismatched edits under the existing dirty-path handling.

## Outcome

Apply all four operator decisions with their existing owners and boundaries.

- Protect failed-run review records before worktree removal.
- Clear the runner's previous file once the next run is ready to start.
- Recognize the run's own linked copies and teach recurrence measurement in one place.

Gate delta: no new guard, refusal class, ledger, or persistent field. Task 2 makes the runner responsible for deleting its prior file report, using the recorded approval for the small script change. Task 4 removes repeated instructions in favor of one measurement procedure.

## Assumptions

- The four deleted reports are design evidence from the parent commits named in the tasks. The answered question files preserve the approved scope and are linked to this plan.
- The prior placement change already landed in `a35f96c50`. Apply the twin instructions to the current two files and their actual checkpoints.
- The runner decision applies to a valid top-level invocation with a file destination. Use a distinct report path for each overlapping invocation. The retry guarantee covers sequential runs at a shared path. Its internal worker path and standard-output reports have no previous file destination to clear.
- The two approved execution instructions classify linked copies during existing checks. A landing path without an authorized reconciliation operation preserves the copy and reports the existing dirty-checkout hold.
- On archive, remove this plan's live path from all four linked question lists and apply the existing question disposition rules in the archive commit.

Decision points requiring a grill: all four resolved by the linked answers dated 2026-11-27 and 2026-11-28. The task checklists carry the selected options.

## Standing constraints

- Keep the repository's existing skill byte caps. Offset any operative-text growth on the same file where required.
- Preserve the existing branch and worktree ownership rules, and preserve the distinction between authored artifacts and performed implementation.

## Evaluation Criteria

**Quality dimensions**

- Evidence retention: a failed run retains its worktree whenever review-artifact transfer cannot be verified.
- Evidence freshness: an interrupted retry has no previous report at its selected destination, and a completed run publishes its own result.
- Scoped adjudication: matched linked paths preserve sanctioned bytes while mismatched or unrelated paths follow the existing checks.
- Single source: all three consumers direct the reader to a complete runnable measurement and retain their own routing decisions.

**Done when**

- Each task's local witnesses pass. Required repository-wide checks apply at the normal closeout boundary.

**Ship when**

- No additional release condition.

## Review Scope

**Explicit must-fix**

**Production code**

- `agents/skills/done/SKILL.md` (Task 1, failed-run removal sentence)
- `scripts/run_required_test_suite.py` (Task 2, ordinary and matched startup preflight and output-path resolution only)
- `agents/skills/execute-plan/worktree-first.md` (Task 3, landing adjudication)
- `agents/skills/execute-plan/implementation-loop.md` (Task 3, task verification adjudication)
- `agents/skills/root-cause/SKILL.md`, `agents/skills/investigate/SKILL.md`, `agents/skills/receiving-review/SKILL.md`, and `agents/skills/review-plan/SKILL.md` (Task 4, recurrence instructions)

**Tests**

- Execution selects affected runner and command-contract checks from repository evidence.

**Plan-related extension:** include direct regression checks and updates required by a contract changed in these tasks.

**Out of scope; reject unless plan-related**

- General successful-run cleanup, broader landing policy, a suite retry policy, runtime link installation, and merging the investigator with the root-cause skill.

## Validation Commands

The tasks define the behavior checks. Execution selects focused commands from the existing runner and instruction-contract suites.

### Task 1: Condition failed-run worktree removal on verified transfer

Context surface: Terms, the standing constraints, and the recorded answer in `docs/history/questions/2026-11-28-done-skill-recurrence-adjudication.md`. Read the deleted row for its evidence at the parent of `e5385edf4`.

Files:
- `agents/skills/done/SKILL.md`

- [x] Reword the failed-run sentence so removal under the worktrees resolution follows verified transfer. The run still keeps its branch and reports the branch and reason. [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: given a failed landing with review artifacts and absent or failed transfer verification, expect the worktree and branch to remain. Given verified transfer, expect worktree removal eligibility and branch retention. Exercise both readings against the existing lifecycle instructions. [class: REPOSITORY_TEST]
- [x] Commit: `done: preserve review records before failed-run removal`. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Clear only the runner's previous report before work starts

Context surface: Terms, the standing constraints, and the recorded answer in `docs/history/questions/2026-11-27-required-suite-retry-clean-scratch-lean-growth.md`. Read the deleted row at the parent of `a8ea0175a`.

Files:
- `scripts/run_required_test_suite.py`

Primary class anchors:
- `RequiredTestSuiteRunner` in `scripts/run_required_test_suite.py`, the file-output owner called by `main`.

- [x] Reproduce stale-report retention by seeding the selected file and interrupting an invocation after startup but before report publication. Confirm that the old file remains on the pre-change version. [class: REPOSITORY_TEST]
- [x] For each top-level runner mode, resolve the selected file destination by the existing publication rule. Clear only that file after the applicable preflight accepts the request and before the first suite starts. Matched mode includes sample and profile-witness validation. A missing report is normal. Route real removal errors through existing startup error handling. Keep stdout and internal-worker behavior. [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: for ordinary and matched modes, a seeded report is absent by the time work begins and remains absent after interruption before publication. A completed run still publishes fresh JSON. Relative and absolute destinations target the same entry as publication. A neighboring file survives and unlinking a destination symlink preserves its referent. A non-removable destination fails before work. Rejected ordinary and matched requests preserve the seeded file and start no suite. Exercise stdout and internal-worker paths. Use an isolated repository, controlled environment, and a deterministic boundary before publication. A graceful interruption can publish a fresh cancellation report and is a separate case. [class: REPOSITORY_TEST]
- [x] Run the affected runner checks from repository evidence. [class: REPOSITORY_TEST]
- [x] Commit: `tests: clear stale suite evidence before work begins`. [class: IMPLEMENTATION_REQUIRED]

### Task 3: Recognize verified linked-folder syncs at both execution checkpoints

Context surface: Terms, the standing constraints, and the recorded answer in `docs/history/questions/2026-11-26-execute-plan-twin-alias-adjudication-recurrence.md`. Read the deleted row at the parent of `cf8d62f92` and lesson 530.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/implementation-loop.md`

- [x] Name the sanctioned case in the two approved execution instructions: the landing dirty-path check and the task boundary guidance for already-observed primary changes. Require the linked location to resolve to the dirty primary path and its full bytes to match the current run branch's path. Preserve an attributed copy during worker phases. Keep the task's own status check rooted in its worktree. At landing preserve the helper's existing dirty-path refusal. Any existing authorized in-lock reconciliation must reverify both conditions before restoring only the attributed path and verify it against the landed bytes afterward. If that operation is unavailable, report the hold and preserve the copy. The approved change is two instruction clauses. [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: given already-observed primary dirt on a linked location with matching branch bytes, expect attribution to the run and preservation through task verification. Where the landing helper has no authorized in-lock reconciliation, expect it to refuse the dirty landing and leave the copy intact. With bytes that differ, an unrelated path, or an unresolved link, expect the existing foreign-dirt handling. Exercise the attribution and merge behavior in an isolated checkout. [class: REPOSITORY_TEST]
- [x] Commit: `execute-plan: recognize sanctioned linked skill copies`. [class: IMPLEMENTATION_REQUIRED]

### Task 4: Centralize recurrence measurement and validate the four fixes

Context surface: Terms, the standing constraints, and the recorded answer in `docs/history/questions/2026-11-26-investigate-stage2-seen-span-recurrence.md`. Read the deleted row at the parent of `c3b073a08`. The answer selects clean separation and the three named consumers.

Files:
- `agents/skills/root-cause/SKILL.md`
- `agents/skills/investigate/SKILL.md`
- `agents/skills/receiving-review/SKILL.md`
- `agents/skills/review-plan/SKILL.md`

- [x] Keep the complete Seen command and counting semantics in root-cause. Show how to pass the repository, one or more direct surface arguments, and the date or repeatable origin exclusion when required. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace duplicate counting and trigger definitions at the three named consumers with a direct pointer. Preserve the consumer-specific inputs and the investigation, backlog capture, and review dispositions that depend on the returned result. [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: following each consumer's pointer for one representative input reaches a command that runs on a real tracked surface without a missing-argument refusal. For a triggered case, confirm each caller still routes its own outcome and the root-cause command returns the expected count on the same inputs. In investigate, a grouped count excludes each origin separately. [class: REPOSITORY_TEST]
- [x] Run the affected instruction and contract checks chosen from repository evidence. [class: REPOSITORY_TEST]
- [x] Commit: `skills: teach recurrence measurement in one place`. [class: IMPLEMENTATION_REQUIRED]
## Disposition of question file

Resolution: operator. The four linked question files carry the operator's recorded answers; all four approve machinery or recorded decisions, so all four take the keep arm and moved to `docs/history/questions/answered/` in the archive commit that carries this section:

- `docs/history/questions/2026-11-28-done-skill-recurrence-adjudication.md`: "Change one sentence (Recommended)" (Task 1).
- `docs/history/questions/2026-11-27-required-suite-retry-clean-scratch-lean-growth.md`: "Cleanup in the runner (Recommended)" (Task 2).
- `docs/history/questions/2026-11-26-execute-plan-twin-alias-adjudication-recurrence.md`: "Name the case in both files (Recommended)" (Task 3).
- `docs/history/questions/2026-11-26-investigate-stage2-seen-span-recurrence.md`: "Clean separation (Recommended); Complete: three consumers (Recommended)" (Task 4).

Deciding commit: this archive's landing (the squash of `exec/four-approved-question-fixes-t1`; the archive commit sha is named in the landing record).

## Residual findings (cap closure)

- security#task3-attribution-lacks-provenance-binding (Medium, non-blocking, r1 full panel): the linked-copy attribution condition is content-shaped (link resolution plus byte equality) with no provenance binding to the sanctioned twin location; a foreign branch-identical dirt behind an arbitrary symlink satisfies it. The clause text is exactly the operator-approved two-clause change, so tightening exceeds the approved scope; recorded as a hardening lead for a future operator-approved amendment (anchor the link to the facts-driven twin location or a pre-run-recorded link).
- risk#clear-can-delete-fresh-concurrent-report (Low, non-blocking, r1 full panel): the runner's startup report clear cannot distinguish a stale report from one a concurrent run at the same destination published moments earlier; the artifact is regenerable gitignored run evidence and every completing run republishes. Optional hardening: mtime/pid freshness check before the unlink.
