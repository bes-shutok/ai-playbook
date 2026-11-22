# Feature note: a simpler concurrency model (2026-11-22)

Plan: `docs/history/plans/2026-11-22-simple-concurrency-model.md`. Origin: the 2026-11-22 eagle-view analysis (most work maintains the harness itself; conflicts between parallel agents are increasing).

## What exists today

104 non-test scripts (about 150k lines) and 212 test files (about 140k lines). By purpose:

| Group | Files | Script lines | Test lines | Examples |
|---|---|---|---|---|
| Prevent or detect conflicts | 15 | 15.5k | 25.6k | done_run.sh, done-lock.sh, execution_claim.sh, dispatch_admission.py, land_squash.sh |
| Recover after conflicts or interrupted runs | 9 | 19.7k | 30.7k | worktree_closeout_migrate.py (7.4k), execute_plan_resume_watcher.py (7.3k) |
| Record-keeping proof (receipts, seals, ledgers, registries) | 31 | 82.5k | 60.3k | validate_review_staging.py (23k), done_sweep_gates_lib.py (12.5k) |
| Content checks and prose pins | 21 | 15.0k | 5.0k | check_maintenance_pins.sh: 672 grep pins on skill wording |
| Real product tooling | 28 | 18.0k | 14.7k | lessons_recall, run_required_test_suite, release |

About 88% of the script code exists to coordinate agents or to prove that the process ran. About 12% is tooling the harness needs to do its job.

## Why conflicts happen

Git merges parallel work cleanly when two runs change different files. The conflicts come from a small set of **shared files that every run writes** on `main`:

| Shared file | Why every run writes it |
|---|---|
| `PLAN-PROMPTS.md`, `EXEC-PROMPTS.md`, and their `-receipts.md` ledgers | Rolling logs: append an entry, prune an entry. PLAN-PROMPTS changed in 52 of the last 128 commits. |
| `scripts/machinery_registry.json`, `gate_liveness_ledger.json`, `skill_text_budget_caps.json` | Derived inventories and ledgers, committed |
| `docs/maintenance/document-registry.md`, `docs/history/certification-seal-landing-diagnostics.md` | Derived registries and diagnostics, committed |
| Plan checkboxes, backlog `Status:` lines | Progress state edited in place |
| Lessons corpus | One large file that every learn pass appends to |

Each shared file needed a lock, a compare-and-swap, a pre-stage guard, a prune audit, a receipt, and a recovery path. Each of those scripts then needed tests, pins, and reviews, which filed more backlog rows. **The guards treat the symptom. The cause is the shared files.**

## The simple model: no shared mutable files

1. **One task, one branch, one worktree.** The branch name is the claim: if `exec/<slug>` exists, the task is taken. `git worktree list` and `git branch` are the live state. No claim files, no admission check.
2. **Add files, do not edit shared ones.** Every record is a new file in a directory:
   - prompt entry: `docs/history/prompts/<date>-<slug>.md` (delete the file to prune it; no receipt)
   - lesson: `docs/maintenance/lessons/<date>-<slug>.md`
   - plan progress: the checkboxes in the plan file, which only the plan's own branch edits
   Two runs that each add a different file never conflict. An index, when needed, is generated when it is read (`ls`, `rg`) and is never committed.
3. **Never commit derived data.** Registries, inventories, census files, ledgers, budgets, and diagnostics are computed on demand, or not at all. Git history is the audit trail.
4. **Let git find conflicts at landing.** Landing does three things: squash and rebase onto `main`, run the tests (both outside the lock), then run `git merge --ff-only` in the primary checkout under the existing merge lock, which updates the ref, index, and tree together. If the rebase conflicts, retry once; if it still conflicts, stop and give the branch to the operator. No pre-checks for disjointness, freshness, parentage, or staged scope.

Recovery becomes simple: agents never write the primary checkout, and a failed worktree is deleted while its branch keeps the work.

## Ideas borrowed from cc-thingz

Source: [umputun/cc-thingz](https://github.com/umputun/cc-thingz) (MIT): the `workflow/backlog` skill and the `planning/make` and `planning/exec` commands.

| Idea | Where in cc-thingz | Use here |
|---|---|---|
| Backlog is one file per item, closed by deleting the file in the fix commit; no status field | `plugins/workflow/skills/backlog/SKILL.md`, Lifecycle | Replaces `Status:` edits, `completed/` and `rejected/` moves, receipts, and the origin checkers. Git history keeps closed items. |
| Every item carries `worth: yes`, `later`, or `no` with a reason; `later` names the unknown that would settle it | same file, Item format | Replaces Priority, Class, and Origin class. The triage decision is made when the item is written. |
| Each item has `where: path:line`; listing re-checks the anchor and reports stale items as stale, not as work | same file, Reading and working the list | Stops planning work against code that has already changed. |
| Plan progress is the checkboxes in the plan file, written by one writer; no other progress signal | `plugins/planning/skills/exec/SKILL.md`, Key rules | Replaces manifests, closeout receipts, and archive ceremonies. |
| Review loops have a fixed cap, stop early when a round has no blocking findings, then run one final pass | same file, Steps 7, 9, 10 | Replaces certification rounds and residual routing. Related findings follow the backlog admission rule (fix or drop). |

Not borrowed: cc-thingz keeps its execution progress log in a shared `/tmp` path, and its review fan-out is heavy. Neither fits the goal.

## Backlog admission (already in force)

Since commit `6e40d42a3`, only findings not related to the current feature become backlog items (`receiving-review` Backlog capture). With file-per-item and close-by-delete, the backlog holds only real, unrelated work, and it shrinks when that work lands.

## Risk

The maintenance automation (scheduler, Codex and Zcode lanes) reads several of these files. A format change must update its readers in the same change. Deletions of guards and validators add no new behavior.
