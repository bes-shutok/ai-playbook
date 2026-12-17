# Plan: Warn at landing when a plan is archived with no execution note or with a failing archive check

Backlog origin: docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md
Driving force: reliability
Surface: scripts/land_squash.sh, scripts/cause_check.py, scripts/test_land_squash.py, scripts/test_cause_check.py, scripts/OUTCOME_CONTRACT.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 yes, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-17-inline-run-archive-gate.md
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-inline-run-archives-without-gate-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2.5h total, largest task 1.25h
Executed: yes (397ca7730)

## Terms

- Landing script: `scripts/land_squash.sh`. It merges a finished task branch onto main after the tests pass.
- Archive: moving a finished plan from `docs/history/plans/` into `docs/history/plans/completed/`.
- Archive check: `cause_check.py archive-check --repo <dir> --arm completed <plan>`. It reads unticked boxes, the disposition section, open code fences and question files that still list the plan. It does not read review records.
- Execution note: the file `<date>-plan-review-<slug>-exec-r<N>.md` in the reviews home. Execute-plan writes it at the end of its review loop (`agents/skills/execute-plan/phase-3-review.md:163`). The read-only lane writes the same file name as its receipt. `<slug>` is the plan file name without its date prefix, in lowercase. The note shows that the execute-plan review step, or the read-only lane receipt step, ran. The receipt states that no code review panel ran (`agents/skills/execute-plan/read-only-verification-lane.md:11`). Neither kind proves the review found nothing blocking.
- Reviews home: the folder `reviews_dir` names in the facts file. A task worktree has its own copy. The primary checkout keeps the durable copy, because the transfer-out step copies gitignored records there after a landing (`agents/skills/execute-plan/placement-worktrees.md`).
- Inline run: a plan that the main session runs itself, with no helper agents.
- Archive move: a landing diff entry that renames a plan from the top level of `docs/history/plans/` into `completed/`, or adds a single-file plan directly under `completed/`.
- Warning line: one line the landing prints that starts `land_squash: warning:`. It never changes the exit code or stops the landing.
- Rehearsal repository: the throwaway repository that the `Repo` fixture in `scripts/test_land_squash.py` builds. A landing run there never touches the real main.
- Gate delta, T1, T2, Seen: as defined in the `root-cause` skill and `agents/skills/plans/plan-format.md`.

## Why

Two runs on 2026-12-17 archived or landed plans as executed with no review loop and no execution note. The execute-plan text already says to confirm the note and run the archive check before the move, and both runs ignored it. The landing script checks the tests and the lean check only, so nothing at the landing noticed. The operator answered on 2026-12-17 (option 1): add the check as a warning-only landing line, with review on 2027-03-17.

## Gist & Examples

TLDR: make the landing script print a warning when a landing archives a plan with no execution note or with a failing archive check, and let the archive check read a plan at its `completed/` path; warning-only, never blocks; driving force: reliability.

**Before:** a run renames a plan into `docs/history/plans/completed/` with unticked boxes and no execution note. `land_squash.sh` runs the tests and the lean check, then prints `land_squash: landed <branch> on main`. Nothing says a review never ran.

**After:** the same landing prints, before the landed line:

- `land_squash: warning: no execution note for docs/history/plans/completed/<plan>.md`
- `land_squash: warning: docs/history/plans/completed/<plan>.md: archive-check: unchecked boxes: 2`

and still lands with exit 0. A landing that archives no plan prints nothing new. A landing whose plan has a note and a clean archive check prints nothing new.

What the warning does and does not say: it says a review note is missing or the archive check found a problem. It does not say a review was clean, because the note records that the review step ran, not its verdict (`agents/skills/execute-plan/phase-3-review.md:163`).

Design (prose; the executor writes the shell):

- Where: a new step in `scripts/land_squash.sh` after `lean_check` and before the merge lock. It reuses the diff listing style of `changed_plans` (`git diff --name-status -M` between the merge base and the head, limited to `docs/history/plans/`). `changed_plans` also fills a second variable with the archive moves, so the step reads one listing and adds no second parser. A move is selected when the status is a rename whose base-side path is a top-level plan and whose head-side path is a direct child `.md` of `completed/`, or when the status is an add of such a direct child (git reports a small plan that was moved and edited as a delete plus an add). Directory plans, deferred and rejected plans, a rename inside `completed/`, a nested path under `completed/`, and an edit of an already archived plan are not selected.
- What per plan: (1) look for `*-plan-review-<slug>-exec-r*.md` in every reviews home that resolves. The homes are the landing checkout and the primary checkout. A checkout with no facts file or no `reviews_dir` key contributes no home (a temporary worktree has no facts file, because the facts file is gitignored). A relative value is anchored at its own checkout root, the rule `plan_readiness._resolve_reviews_dir` uses. The shell reads the value through one inline `python3 -c` call that imports `facts_paths` from the script directory and prints one absolute path or nothing; a missing `facts_paths.py` counts as no home, never as a stop. No note in any resolved home prints the first warning line. `land_squash: warning: reviews home unresolved for <plan>` prints only when no home resolves, and then the note lookup is skipped. (2) run `cause_check.py archive-check --repo <worktree> --arm completed <plan at its completed path>`; every `archive-check: ` line on stdout prints as a warning line with the plan path in front. A tool error (exit 3, or no final `OUTCOME:` line) prints `land_squash: warning: archive-check could not run for <plan>`.
- Safety rules for the step: it contains no `stop` and no `usage_error`; it never changes an exit code; the note lookup iterates every match (a run with `exec-r1` and `exec-r2` notes counts as one found note); the slug is lowercased with `tr`, because the system bash is 3.2 (no `${x,,}`, and an empty array fails under `set -u`); `archive-check` runs with `</dev/null` and its stdout only; any exit other than 0 or 1, or a missing final `OUTCOME:` line, counts as could not run.
- When printed: buffered per attempt and printed once after the merge commits, like the lean check lines, so a stopped or retried landing prints no duplicate.
- Why the archive check changes: probe 1 shows `archive-check` refuses a plan at its `completed/` path with a tool error. At landing time the plan is already there. The plan widens one input check in `_plan_argument`: with `--arm completed`, a direct child of `docs/history/plans/completed/` is accepted as well as a direct child of `docs/history/plans/`. Every other arm and path keeps today's refusal. `_listing_files` builds its path forms from the path it is given. Given the `completed/` path it drops the live form, so a question file whose `for:` still lists the live path would not print `still listed in` (the review reproduced this). Task 1 makes it always include the live form beside the completed and rejected forms.

Probes of 2026-12-17 on the unedited tree:

- Probe 1, the path refusal: `python3 scripts/cause_check.py archive-check --repo . --arm completed docs/history/plans/completed/self-heal-closeout-workaround-must-preserve-landed-tree-completed.md` prints `cause_check: plan is not a direct child of docs/history/plans (archived or deferred path?): ...` and `OUTCOME: tool_error` (exit 3). `scripts/test_cause_check.py` pins the refusal for a `completed/` path at `test_bad_arguments_are_tool_errors` (`self.check(plan=ARCH_DONE)`, expects "direct child"); Task 1 changes that case.
- Probe 2, no check at landing: `scripts/land_squash.sh` has no `archive-check` and no note lookup (`git grep "archive-check" scripts/land_squash.sh` prints nothing). Its only plan check is the lean check.
- Probe 3, the note baseline: in the primary reviews home, 73 of the 154 plans archived under `docs/history/plans/completed/` with a 2026-12 date prefix have no `*-plan-review-<slug>-exec-r<N>.md`. Some of those have a `-code-review-` record and a plan review record but no note (for example `2026-12-09-cert-fallback-answered-dir-override-parity`). So the note check will warn on about half of today's archives. The cause of each miss was not traced; a missing transfer-out and a skipped Step 3.5 both look the same here. The review also measured 72 of 154 historical completed plans failing the archive check, mostly for a missing disposition section (to repeat and record in the Task 2 commit message). A plan archived as superseded lands in `completed/` too and warns on both lines. No suppression is added, because a suppression is a new rule. This is the false-positive cost, and it is why the promotion criteria below ask for a noise measure.
- Probe 4, the rehearsal cannot use the real main: the header of `scripts/land_squash.sh` says the landing ends with `git merge --ff-only`, so a landing of a scratch branch in the real repository changes main. The existing cases in `scripts/test_land_squash.py` (for example `case_lean_plan_moved_to_completed_is_still_checked`) build a throwaway repository; the new cases do the same.
- Probe 5, the Seen count: `python3 scripts/cause_check.py seen --repo . --exclude docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md scripts/land_squash.sh scripts/cause_check.py scripts/test_land_squash.py scripts/test_cause_check.py` prints `seen: 22` at authoring (the plan file now counts itself, so the same command prints 23), so T1 is yes. The count measures mentions of heavily edited landing files, not this defect. The defect has two witnesses, both from 2026-12-17.

Admission record (Machinery admission protocol, `AGENTS.md`):

- Witness: the operator's answer, `docs/history/questions/answered/2026-12-17-inline-run-archive-gate.md`. Both incidents are inside this repository, so the answered question file is the witness, not the incidents.
- Expected catch frequency: each landing that archives a plan. Today about half would warn (probe 3).
- False-positive cost: one printed line per finding on a landing that still lands. No run stops.
- Review date: 2027-03-17.
- Promotion criteria: promote to a blocker only after (a) a recorded true catch, a backlog row that names the warning line and the plan archived with no review (the landing script writes no file, so the backlog row is the record), (b) a measure showing the share of archives with no note is low enough that a refusal is not routine, and (c) the operator's answer on net growth, with an existing blocker retired or demoted in the same change unless that answer approves the growth.
- Sunset: at the 2027-03-17 review, with a sample of at least 20 landings that archived a plan and no recorded true catch, ask the operator whether to remove the step and the `archive-check` input widening in one change. With a smaller sample or no data, the review asks the operator and never removes by default.
- Removes or simplifies: none. The plan adds no blocker.

Rejected shapes, each with its evidence:

- Blocking landing check (option 2 of the question). Rejected by the operator's answer: one new blocker with no witness from another project. Evidence: `docs/history/questions/answered/2026-12-17-inline-run-archive-gate.md`.
- Skill text only (option 3 of the question). Rejected by the operator's answer and by the record: the text exists and both runs ignored it. Evidence: `agents/skills/execute-plan/archive-and-cleanup.md:11`.
- Moving the archive step after the Phase 3 exit, as a skill-text change. Rejected: Phase 4 already states that order. Evidence: `agents/skills/execute-plan/archive-and-cleanup.md`.
- A new script for the landing check. Rejected: both checks already exist; the lookup is a shell glob. Evidence: probe 2 and `scripts/cause_check.py`.
- A survey check in the exec lane (remedy 3 of the origin row). Rejected: it addresses the stop after one plan, not the archive bypass. Evidence: the origin row.
- Remedy 1 of the origin row (load execute-plan first and record `execute-plan-loaded` in the turn record). Not taken here: it is another duty on a run that ignored the skill text. The Step 0.5 readiness skip and the missing review record show at landing only for an archive move; a landing with no archive move shows nothing, and that gap stays open for a separate entry if it recurs. The origin row stays open for that gap (see its status line), and this line is the disposition of the rest. Evidence: the origin row.
- Running the archive check against the base-side path of the plan. Rejected: the executor edits the plan (boxes, disposition) before the move, so the base copy is not the archived content. Evidence: `agents/skills/execute-plan/archive-and-cleanup.md:11`.

## Outcome

Aim: a landing that archives a plan says so when the plan has no execution note or a failing archive check.

- A run that skips the review loop and archives the plan gets a visible warning at the landing.
- The archive check works on a plan at the path it has after the move.
- No landing is refused and no exit code changes.

Gate delta: adds one warning-only landing step (no refusal class, hard gate, fence, protocol layer, schema field, or pausing condition) and widens one input form of the existing archive check. Removes none. The addition is priced by the operator's answer of 2026-12-17, which approved a warning-only landing check, and it carries a sunset review on 2027-03-17 (admission record above). Blocking review-layer steps: none.

## Assumptions

- assume the fix is at mechanism level, not cause level; basis: the cause is a procedure that exists and was not followed (the origin row's cause check). A warning shows the skipped procedure after the fact. It does not make a run follow it. The operator's answer chose that scope. T3 is yes for that reason. Backward check: the warning would have shown on both 2026-12-17 landings (no note, boxes unticked), but it would not have made either run follow the procedure. T4 is yes: making runs load and follow the skill is work in the exec lane's turn start (origin remedies 1 and 3), outside this item. Resolution is operator, backed by the answered question.
- assume the plan adds machinery (T2 yes) and that the answered question file is the admission witness; basis: the admission rule accepts an answered question file that approves the machinery, and the operator chose option 1 on 2026-12-17.
- assume archive-check runs cleanly on a plan at its `completed/` path once `_plan_argument` accepts it and `_listing_files` always includes the live path form; basis: the other checks read only the file text and the tracked-file list of `--repo`. Task 1's unit cases pin both changes, including a question file that lists the live path.
- assume single-file plans are the only ones selected; basis: `_plan_argument` requires a direct child `.md`, so a directory plan (`<slug>/PLAN.md`) could not run the check. A directory plan archive prints nothing. This is a known gap, accepted for a warning-only step.
- assume both reviews homes are searched because the executor writes the note in whichever checkout it ran in; basis: `agents/skills/execute-plan/placement-worktrees.md` copies gitignored records to the primary only after the landing, so a landing from a worktree sees the note only in the worktree home.
- assume the 73-of-154 baseline (probe 3) undercounts nothing and overcounts nothing in a way that changes the decision; basis: the count uses only the primary reviews home and the documented slug rule, and the same rule matched 81 plans. Misses caused by notes left in a removed worktree count as misses, which is also what the landing would see.
- assume no test pins the new warning lines; basis: they are new. The pinned `ARCH_DONE` case in `scripts/test_cause_check.py` changes in Task 1 and is named there.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each warning appears for exactly the case it names, in a rehearsal repository, and a landing with a clean archive prints none.
- safety: no outcome of the new step changes the landing's exit code, stops it, or blocks the merge, including a tool error of the archive check or an unresolved reviews home.
- simplicity: no new script, record format, or checker subcommand; the only edit to the existing check is one accepted input form.
- noise: the plan states the baseline (probe 3) and the promotion criteria, so a later review can decide from a measure.

**Done when:**
- `scripts/land_squash.sh` prints the warning lines of Gist & Examples in the rehearsal cases and every such landing exits 0 and lands.
- `cause_check.py archive-check --arm completed` accepts a plan at its `completed/` path and still refuses a `deferred/` path and a `completed/` path under another arm.
- The required test suite passes.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/land_squash.sh` (Task 2)
- `scripts/cause_check.py` (Task 1: `_plan_argument`, `_listing_files`, and the `archive-check` usage block)

**Tests:**
- `scripts/test_land_squash.py` (Task 2)
- `scripts/test_cause_check.py` (Task 1)

**Docs:**
- `scripts/OUTCOME_CONTRACT.md` (Task 1 and Task 2: the `cause_check.py` and `land_squash.sh` rows)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Turning the warning into a refusal.
- Directory-shape plans and the superseded and rejected arms.
- Changes to the execute-plan skill text.
- The lean check, the merge lock and the rebase retry.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/test_cause_check.py
scripts/py_guard.sh python3 scripts/test_land_squash.py
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- scripts/land_squash.sh scripts/cause_check.py scripts/test_land_squash.py scripts/test_cause_check.py scripts/OUTCOME_CONTRACT.md
bash scripts/scan-public-hygiene.sh
git diff --stat "$(git merge-base HEAD main)" -- scripts/
```

Expected: the two test files pass; the em-dash scan exits 0; the hygiene scan exits 0; the stat lists only the five paths above.

### Task 1: Let archive-check read a plan at its completed path

Context surface: the plan's Terms, this task, and Gist & Examples (probe 1); referenced, never restated.

Files:
- `scripts/cause_check.py`
- `scripts/test_cause_check.py`
- `scripts/OUTCOME_CONTRACT.md`

- [x] RED: in `scripts/test_cause_check.py`, change the pinned case `self.check(plan=ARCH_DONE)` in `test_bad_arguments_are_tool_errors` to pass `arm="superseded"` and still expect "direct child"; keep the existing `deferred/` case unchanged. Add cases: (1) a plan at `docs/history/plans/completed/2026-12-01-arch.md` with no unticked boxes and a disposition section, arm `completed`, exits 0; (2) the same path with one unticked box and no waiver prints `archive-check: unchecked boxes: 1` and exits 1; (3) the same path with a question file whose `for:` lists the live path `docs/history/plans/2026-12-01-arch.md` prints `archive-check: still listed in <file>` and exits 1; (4) a `completed/` path under arm `rejected` and a nested `completed/sub/x.md` under arm `completed` are tool errors ("direct child"). Expects cases 1 to 3 to fail before the edit. [class: REPOSITORY_TEST]
- [x] GREEN: in `_plan_argument`, accept a direct child of `docs/history/plans/completed/` when the arm is `completed`, and keep every other refusal; pass the arm in from `cmd_archive_check`. In `_listing_files`, always include the live form `docs/history/plans/<basename>` beside the completed and rejected forms. Update the `archive-check` usage block of `scripts/cause_check.py` and the `cause_check.py` row of `scripts/OUTCOME_CONTRACT.md` to say the plan may be a direct child of `docs/history/plans/` or, for the completed arm, of `docs/history/plans/completed/`. Given the edit, expects the RED cases to pass and `scripts/py_guard.sh python3 scripts/test_cause_check.py` to pass. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `cause_check: let archive-check read a plan at its completed path` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Print the warning lines at landing

Context surface: the plan's Terms, this task, and Gist & Examples; referenced, never restated.

Files:
- `scripts/land_squash.sh`
- `scripts/test_land_squash.py`
- `scripts/OUTCOME_CONTRACT.md`

- [x] RED: add cases to `scripts/test_land_squash.py` in the style of `case_lean_plan_moved_to_completed_is_still_checked`, each in a rehearsal repository, with facts files written into both checkouts where a case needs a reviews home. The clean-plan fixture carries a `## Disposition of question file` section and no boxes. Positive cases (these fail before the edit): (a) a branch that archives a plan with no note in any home exits 0, lands, and prints `land_squash: warning: no execution note for <completed path>` before the landed line; (b) two archived plans with a note for only one: the warning names only the other; (c) a note for a different plan whose slug starts with this plan's slug still warns; (d) a `-code-review-` or plan review record for the plan does not count as the note; (e) one unticked box prints an `archive-check: unchecked boxes: 1` warning line with the plan path in front; (f) a small plan archived as a delete plus an add (rename similarity under 50 percent) is selected; (g) the archive-check tool-error case, built two ways: a committed plan with invalid UTF-8 bytes (the check exits 3), and a `_scripts_copy` variant whose stub delegates `lean-check` to the real script and fails only `archive-check`, once with a non-zero exit and once with exit 0 and no final `OUTCOME:` line; each expects exit 0, a landed branch, `land_squash: warning: archive-check could not run for <plan>` once, and no `archive-check: ` lines; (h) a retried landing (the base moves once) prints each warning once, after the `attempt 1:` line and before the landed line; state in the case whether the new lines pass the existing duplicate filter, and assert the count. Control cases (these pass before and after; each pairs with a positive in the same landing where possible): a note in the worktree home gives no note warning; a note in the primary home only gives none; an `exec-r1` plus an `exec-r2` note gives none; a plan under `deferred/`, a plan under `rejected/`, a directory plan, an edit of an already archived plan, and a rename inside `completed/` give none; a landing with no plan move prints none; a stopped landing (failing tests) prints none; the temporary-worktree arm resolves the primary home; a relative and an absolute `reviews_dir` both resolve; no resolvable home prints `reviews home unresolved` once and no note warning. [class: REPOSITORY_TEST]
- [x] GREEN: add the step to `scripts/land_squash.sh` as described in Gist & Examples, following the safety rules there. Update the header comment of the script with the step, its warning-only nature, the review date 2027-03-17 and the promotion criteria in one short paragraph, and update the `land_squash.sh` row of `scripts/OUTCOME_CONTRACT.md` to say the exit-0 output can also list warning lines. Given the edit, expects the RED positive cases to pass and every existing case to stay green. [class: IMPLEMENTATION_REQUIRED]
- [x] Repeat the archive-check failure measure of probe 3 on the primary tree and write the two counts (no note, failing archive check) in the commit message body. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands: given both tasks, expects the results stated there. A change to any exit code, or a failure of an existing case, stops the task and goes to the operator. [class: REPOSITORY_TEST]
- [x] Run the public hygiene scan and review the full diff of `scripts/` for anything beyond the two tasks: given the edits, expects the scan exits 0 and the diff holds only the planned changes. [class: REPOSITORY_TEST]
- [x] Commit: `land_squash: warn when a plan is archived with no execution note or a failing archive check` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-17-inline-run-archive-gate.md` (moved to `answered/` in the archive commit because it approves the warning-only landing check).
- Plan resolution: `Resolution: operator`.
- Operator answer: "Warning-only (Recommended): option 1, a warning-only landing check, answered in chat on 2026-12-17."
- Deciding commit: the landing commit that carries this archive (see the archive commit message).
- Origin backlog row `docs/history/backlog/2026-12-17-exec-lane-skipped-execute-plan-gates.md`: kept, with a status line added. A third witness (`test-disputed-review-claims`, parent-run gates ticked before their checks ran) landed on main during this run and this plan does not cover it. The rest is folded into this plan's Rejected-shapes lines.
