# Plan: replace coordination machinery with a no-shared-files model
Surface: scripts/machinery_registry.json, scripts/machinery_inventory.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40
Lean claim: no machinery; harness non-test lines <= 0

Design note: docs/history/feature-notes/2026-11-22-simple-concurrency-model.md
Driving force: simplicity
Executed: yes (52bf20fc5)
Format: lightweight (operator decision 2026-11-22): Overview, Context, Tasks with Files and checkboxes, Post-Completion. No authoring claim, receipts, or certification rounds.
Plan review: .ai-playbook/reviews/2026-11-22-plan-review-simple-concurrency-model-r1.md (r1 ready=no, 13 findings folded; r2 ready=yes; r3 ready=yes with launched workers, 12 non-blocking notes folded)

## Terms

- **Shared file**: a tracked file that more than one concurrent run edits on `main` (rolling logs, committed registries and ledgers, backlog `Status:` lines).
- **Per-item file**: one file per record in a directory; a run adds or deletes whole files and never edits another run's file.
- **Derived file**: a file a script can regenerate from other tracked files (for example `scripts/machinery_registry.json`, `docs/maintenance/document-registry.md`).
- **Append-only ledger**: a tracked file whose rows are history and cannot be regenerated (`scripts/gate_liveness_ledger.json`, `docs/history/certification-seal-landing-diagnostics.md`). It is deleted with its producer, not regenerated.
- **Reader**: any file that names a shared file or script. Find all with `rg -l '<name>' --glob '!docs/history/**' .` (whole repo except history, including tests, docs, registries, hooks, and templates). A Verify "the Reader search is empty" allows historical mentions that do not act on the name: the lessons corpus, `README.md` change notes, and dated analyses under `docs/maintenance/`; the task commit body lists each one kept. Files that a later task deletes (listed under that task's "Do not edit") are also allowed until that task lands.
- **Task branch**: `exec/simple-concurrency-model-t<N>`, one per task, in its own worktree.
- **Primary checkout**: the repository root checkout of `main`. Agents do not commit there; landing updates it only through `git merge --ff-only`.

## Overview

Remove the reason for most coordination scripts instead of adding guards. Move every shared file to per-item files or stop tracking it, make the branch the claim, and land with rebase, test, and a fast-forward merge under the existing merge lock. Then delete the guards, recovery scripts, prose pins, and proof validators that only existed for the shared files.

Success measures (check at Post-Completion):
- No tracked file is edited by more than one run type, except these accepted shared files: the lessons corpus (follow-up plan), `scripts/skill_text_budget_caps.json` (edited by hand, rarely), and each plan's own checkboxes (edited only on that plan's branch).
- Scripts plus tests shrink from about 290k lines (`cat scripts/*.py scripts/*.sh | wc -l` = 290617 on 2026-11-22) toward 50k lines.
- Two maintenance runs that touch different features land without a conflict and without any guard script.

## Context

- Readers counted 2026-11-22 with `rg -l` (non-test, agents and scripts only): PLAN-PROMPTS/EXEC-PROMPTS 22, development_lessons.md 34, execution_claim 15, check_maintenance_pins 14, gate_liveness_ledger 13, document-registry.md 12, dispatch_admission 10, machinery_registry.json 8. The Reader search in Terms is wider and is the one tasks use.
- Landing today: `scripts/land_squash.sh` (1659 lines) builds the squash in a temporary index and updates `main` with one compare-and-swap under the merge lock (`scripts/done-lock.sh`; the merge lock goes stale after 600 seconds, `scripts/done-lock.sh:22`).
- Backlog admission rule (commits `6e40d42a3`, `e5fde74f6`) already limits backlog inflow to unrelated findings.
- Freeze rule for the whole plan: no new gate, ledger, receipt, registry, or pin. Every task removes more than it adds.

## Execution rules

- Run tasks in order, one at a time; each task is its own task branch and lands alone. Tasks 1 to 3 change formats, so each one updates every reader in the same task.
- Until Task 2 removes them, every task that deletes a script also removes that script's rows from `scripts/machinery_registry.json` and `docs/maintenance/machinery-script-census.md`.
- `scripts/done_sweep_gates_lib.py` is touched by Tasks 0 to 6: each task removes only the gates for its own files.
- Maintenance automation stays off from Task 0 until Task 4 lands. During Tasks 1 to 3, also announce a freeze to interactive sessions: no writes to the prompt logs, registries, ledgers, or backlog rows outside this plan's branch.
- A migration script (Tasks 1 and 3) runs on the task branch after its final rebase onto `main`, just before landing, so it sees the newest rows. If the landing rebase brings new rows, run the migration again and repeat its count check before the merge.
- Each task commit body lists the tests it deleted with each test's subject, and the Reader search confirms each subject is gone, so "the suite passes" is never true only because tests were removed.
- Review: one focused review per task, cap 2 rounds, stop early when a round has no blocking finding. Related findings are fixed or dropped (backlog admission rule).

## Tasks

### Task 0: Turn off the automation and remove the prose pins first

The prose pins assert the exact skill wording that Tasks 1 to 5 rewrite, so they must go before any format change. The unattended maintenance runs read the old formats and claim files, so they must not fire while Tasks 1 to 4 are half done.

**Files:**
- Delete: `scripts/check_maintenance_pins.sh` and its tests
- Modify callers: `scripts/run_plan_gates.sh`, `scripts/rearm_on_touch.py`, `scripts/done_sweep_gates_lib.py`, `scripts/machinery_inventory.py`, `agents/skills/learn/step-1-extract.md`, `scripts/OUTCOME_CONTRACT.md`, the script's rows in `scripts/machinery_registry.json` and `docs/maintenance/machinery-script-census.md`, and every other Reader

- [x] operator removes or disables every recurring maintenance schedule (Claude scheduled tasks or cron, Codex, Zcode, launchd) and confirms no maintenance run or exec worktree is live
- [x] record the evidence in the task commit body: the schedule listings showing no active maintenance entry
- [x] delete the pin script and remove each call site and registry row
- [x] Verify: the Reader search for `check_maintenance_pins` is empty; the landing sweep runs without the pin gate

### Task 1: Split the prompt logs into per-item files

**Files:**
- Modify: `docs/history/backlog/PLAN-PROMPTS.md`, `docs/history/backlog/EXEC-PROMPTS.md` (move entries out, then delete)
- Delete: `docs/history/backlog/PLAN-PROMPTS-receipts.md`, `docs/history/backlog/EXEC-PROMPTS-receipts.md`
- Create: `docs/history/prompts/plan/`, `docs/history/prompts/exec/` (one `<date>-<slug>.md` per entry)
- Modify readers: `agents/skills/investigate/SKILL.md`, `agents/skills/maintenance/survey-arms.md`, the maintenance prompt templates under `agents/skills/maintenance/`, `scripts/check_prompt_log_origins.py`, `scripts/check_investigate_entries.py`, `scripts/done_run.sh` (rolling-log transaction), `scripts/land_squash.sh` (prune audit), `scripts/maintenance_fire_outcomes.py`, `scripts/rearm_on_touch.py`, `scripts/skill_text_budget.py`, `scripts/run_required_test_suite.py`, `scripts/check_backlog_root_closure.py` (reduce its prompt-log read here), and every other Reader of `PLAN-PROMPTS` or `EXEC-PROMPTS`
- Do not edit: `scripts/worktree_closeout_migrate.py` and `scripts/execute_plan_resume_watcher.py`; Task 5 deletes them, so only disable their prompt-log calls from the callers

- [x] write a one-off split script in the task worktree; run it after the final rebase; keep each entry's text unchanged
- [x] change investigate to add one file per entry; pruning is deleting that file in the commit that consumes it
- [x] change maintenance survey and templates to list `docs/history/prompts/*/` instead of parsing the logs
- [x] remove the rolling-log transaction, prune audit, and receipt code paths and their tests
- [x] delete the two logs and two receipt ledgers
- [x] Verify: the Reader search for `PLAN-PROMPTS|EXEC-PROMPTS|PROMPTS-receipts` is empty; the entry count before the split equals the file count after it; the remaining test suite passes

### Task 2: Stop tracking derived files and append-only ledgers

**Files:**
- Derived, untrack and regenerate on demand or delete with their producer: `scripts/machinery_registry.json` (with `docs/maintenance/machinery-script-census.md`), `docs/maintenance/document-registry.md`
- Append-only ledgers, delete with their producers: `scripts/gate_liveness_ledger.json` (producer `scripts/gate_liveness_ledger.py`, `scripts/done_run.sh --guard-firing`), `docs/history/certification-seal-landing-diagnostics.md` (producers `scripts/validate_review_staging.py`, `scripts/corrections_record.py`)
- Modify readers: `scripts/machinery_inventory.py`, `scripts/doc_registry_validator.py`, `scripts/done_sweep_gates_lib.py`, `scripts/check_plan_origins_closed.py`, `scripts/skill_text_budget.py`, `agents/skills/plans/plan-lifecycle.md`, `agents/skills/maintenance/SKILL.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/guards.md`, `agents/skills/maintenance/survey-arms.md`, `agents/skills/review-staging/SKILL.md`, `agents/skills/doc-hierarchy-upkeep/SKILL.md`, `agents/skills/execute-plan/archive-and-cleanup.md`, and every other Reader of each file name
- Keep: `scripts/skill_text_budget_caps.json` (an input written by hand)

- [x] before untracking, run the test suite with each file absent to find tests that depend on it
- [x] remove landing-sweep gates that only validate these files
- [x] Verify: none of the four files is tracked; the Reader search for each name is empty or names only an on-demand generator; the remaining test suite passes

### Task 3: Backlog as per-item files closed by deletion

**Files:**
- Modify: `agents/skills/receiving-review/SKILL.md` (Backlog capture item shape), `agents/skills/learn/SKILL.md` (Step 1.8 capture), `agents/skills/investigate/SKILL.md`, `agents/skills/maintenance/survey-arms.md`, `agents/skills/plans/plan-lifecycle.md` (backlog origin fold), `agents/skills/doc-hierarchy/SKILL.md` (backlog description)
- Delete or reduce: `scripts/check_plan_origins_closed.py`, `scripts/check_backlog_claimed.py`, `scripts/check_backlog_root_closure.py`, and every other Reader of the backlog `Status:` line
- Migrate: top-level rows in `docs/history/backlog/*.md`; freeze `docs/history/backlog/completed/`, `rejected/`, `deferred/` as read-only history

- [x] new item shape, front matter only: `worth: yes|later|no` with a one-line reason (`later` names the unknown that would settle it), `where: path:line`, `added: <date>`, optional `plan: <path>`; body: problem and evidence; a migrated item takes `where` from the first repository path in its body, or `unknown` (listed as stale)
- [x] close an item by deleting its file in the commit that fixes it or decides against it; no `Status:` line, no moves
- [x] listing re-checks each `where` anchor and reports stale items as stale, not as work
- [x] parse each Status by its leading keyword (values carry trailing prose such as `open (repair landed ...)` or `resolved - ...`); resolve a covering plan path in both `docs/history/plans/` and `docs/history/plans/completed/`
- [x] migration mapping for every Status keyword: `open` with Priority `high` or `superurgent` to `worth: yes`; other `open` (including Priority `normal`) to `worth: later` ("migrated, not re-triaged"); `covered` or `covered-pending-execution` by an open plan to `worth: yes` plus `plan:`; a `covered` path that resolves nowhere to `worth: later` with that reason; `covered` or `covered-pending-execution` by a completed plan, `closed`, `resolved`, `done`, `completed`, `rejected` to deleted; a missing Status to `worth: later`; any other value stops the script and is reported
- [x] Verify: the Reader search for `check_plan_origins_closed|check_backlog_claimed|check_backlog_root_closure` is empty, and `rg -l 'Status:' agents scripts` names no backlog parser; the script reports zero unmapped rows; the top-level row count before migration equals migrated items plus deleted rows; a sample listing shows `worth`, `where`, and stale flags

### Task 4: The branch is the claim

**Files:**
- Delete: `scripts/execution_claim.sh`, `scripts/dispatch_admission.py`, and their tests
- Modify readers: `scripts/done_sweep_gates_lib.py`, `scripts/runtime-scripts.list`, `scripts/OUTCOME_CONTRACT.md`, `scripts/produce_exec_review_record.py`, `scripts/execute_plan_runtime.py`, `scripts/quota_window_probe.py`, `agents/skills/maintenance/decisions.md`, the maintenance prompt templates, `agents/skills/execute-plan/worktree-first.md`, the scripts' registry rows, and every other Reader of `execution_claim` or `dispatch_admission`

- [x] claim a task by creating its exact branch name with `git branch exec/<plan-slug>-t<N> main`; git refuses when the branch exists, so two runs cannot both create it; after creating it, re-read the plan checkbox on `main` and delete the branch if the task is already done
- [x] a task is done when its plan checkbox is ticked on `main`; a branch for a done task is not a claim; the landing run deletes its own task branch after the merge
- [x] a stale claim is a branch with no activity for 7 days: the newer of its last own commit (`git log -1 main..<branch>`) and its creation (`git reflog show <branch>`, last entry); a missing reflog is reported as unknown; maintenance reports stale or unknown claims to the operator and does not take them over
- [x] the same exact-name rule claims plan authoring (`plan/<slug>`) and ad-hoc backlog work (`fix/<item-slug>`)
- [x] Verify: two parallel maintenance runs pick different work using only `git branch` and `git worktree list`; `git branch X main && ! git branch X main` succeeds
- [ ] operator turns the maintenance automation back on (turned off in Task 0)

### Task 5: Land with rebase, test, fast-forward

Land this task with a temporary copy of the old `scripts/land_squash.sh` (bash reads a script lazily, so never run the file being rewritten), holding the merge lock for that whole landing; the new landing is used from Task 6 on.

**Files:**
- Rewrite: `scripts/land_squash.sh` as the landing steps below, keeping the merge lock
- Modify callers of the deleted scripts: `scripts/done_run.sh`, `scripts/done_sweep_gates_lib.py`, `scripts/plan_readiness.py`, `scripts/runtime-scripts.list`, `scripts/OUTCOME_CONTRACT.md`, `agents/skills/done/SKILL.md`, `agents/skills/execute-plan/*.md`, `agents/skills/plans/handoff-and-done.md`, `agents/skills/plans/phase-0-placement.md`, the direct-to-main writers (`agents/skills/investigate/SKILL.md`, `agents/skills/learn/SKILL.md`, `agents/skills/receiving-review/SKILL.md` Backlog capture, the plans checkpoint-commit text), the budget-guard hooks, the scripts' registry rows, and every other Reader of each deleted script
- Delete: `scripts/reverse_squash_guard.py`, `scripts/prestage_freshness_gate.py`, `scripts/staged_scope_guard.py`, `scripts/landing_parentage_gate.py`, `scripts/base_reflog_audit.py`, `scripts/reconcile_post_landing.py`, `scripts/dirt_regression_gate.py`, `scripts/worktree_closeout_migrate.py`, `scripts/reconcile_execute_plan_handoff.py`, `scripts/execute_plan_resume_watcher.py`, and their tests

- [x] for each script to delete, run the Reader search and update every reader first
- [x] landing, outside the lock: squash the task branch to one commit, rebase it onto `main`, run the required tests
- [x] landing, inside the merge lock (held for seconds, well under the 600-second stale limit): in the primary checkout first check that `git symbolic-ref HEAD` is `refs/heads/main` (stop otherwise), then run `git merge --ff-only <task branch>`; this updates the ref, index, and tree together and refuses when local changes in the primary checkout would be overwritten
- [x] if `main` moved, the primary checkout is dirty on landed paths, or the merge refuses: release the lock, rebase and test again, retry once; then stop and report the branch to the operator
- [x] agents never commit in the primary checkout; a failed run deletes its worktree and keeps its branch. This covers every direct writer to `main` today (investigate entries, backlog capture, learn, plan checkpoint commits): each works on its own branch and lands the same way
- [x] accepted cost: under heavy contention retry-once stops often; each stop is reported to the operator, never forced
- [x] `done` becomes: learn, commit on the task branch, land
- [x] Verify, one case each: disjoint branches land in either order; a rebase conflict retries once then stops; a failing test stops before the lock; `main` moving between test and merge causes one retry; a second lander waits for the lock and then lands

### Task 6: Delete proof validators

**Files:**
- Reduce: `scripts/validate_review_staging.py`, `scripts/done_sweep_gates_lib.py`, `scripts/corrections_record.py` (seals), `scripts/check_review_landing_receipt.py`, `scripts/plan_readiness.py` to what a remaining reader needs, or delete
- Modify: `agents/skills/review-plan/SKILL.md`, `agents/skills/review-loop/SKILL.md` (fixed cap with early exit and one final pass; no certification seal)

- [x] keep behavior tests for scripts that stay; delete tests whose only subject is deleted
- [x] Verify: the remaining test suite passes; scripts plus tests line count is recorded in the design note against the 50k target

## Post-Completion

- Measure the success criteria in Overview and record the numbers in the design note.
- Follow-up candidate (not in this plan): lessons corpus as per-item files. It has numbered references (`#N`, `UL#N`) across many files and needs its own design.
- Operator: decide whether `main` can now be pushed with the new landing model.

## Disposition of migrated backlog items

- This plan carried no `Backlog origin:` lines; the landing's Task 3 backlog migration (its status-keyword mapping over 290 rows: 205 kept, 85 deleted) closed the rows it classified covered, and the per-item close is their record.
- Closeout executed 2026-11-23: the header flip above (the work landed 2026-11-22 but the field had stayed `no`; the pre-squash task tip was recovered from the unreachable task chain at closeout time and recorded in the field) and this archive move. Task 4's final checkbox (`operator turns the maintenance automation back on`) is an operator-side action outside the landed work; its completion is not attested by any record in this repository. The superseded sibling docs/history/plans/completed/2026-11-21-known-red-baseline-stales-under-landing-traffic-completed.md carries a disposition naming this plan as the superseding record; sibling docs/history/plans/2026-11-21-machinery-registry-canonical-form-regrowth.md is superseded in substance (its Surface was deleted by the same landing) but its own superseded-arm closeout is still pending (noted 2026-11-23).
