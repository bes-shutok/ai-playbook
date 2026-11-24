# Plan: Worktree transfer-in drops the wholesale reviews copy

Backlog origin: docs/history/backlog/2026-11-22-done-setup-transfer-reviews-classification-tax.md
Driving force: simplicity + efficiency
Plan review record: the review series .ai-playbook/reviews/2026-11-22-plan-review-done-setup-transfer-reviews-classification-tax-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (branch tip via land_squash)

## Terms

- **Worktree-first standard**: `agents/skills/execute-plan/worktree-first.md`, the canonical worktree lifecycle; consumers reference it and never restate its steps.
- **Transfer-in**: lifecycle step 2 of the standard; the recipe that copies the run's gitignored inputs into a fresh worktree.
- **Reviews corpus**: the accumulated review records and sidecars under the primary checkout's `.ai-playbook/reviews/`.
- **Review series**: the files a plan's `Plan review record:` header line names through its `...-plan-review-<slug>-r*.md` glob; the records for one plan, typically a handful of files.
- **Readiness gate**: `scripts/plan_readiness.py`; resolves the plan's slug, globs the review series under `reviews_dir`, and reads the latest round's verdict line.
- **Continuity probe**: `scripts/check_run_continuity.py`; its reviews check asserts the reviews directory exists in the worktree.
- **No-shared-files simplification**: the 2026-11-22 landing (commit e7abdec40) that replaced shared coordination files with per-item files and deleted the done setup machinery, including the script that consumed transferred-in corpus state (`scripts/done_run.sh`).

## Why

The standard's transfer-in recipe copies the entire primary reviews corpus into every run worktree. The only gate that consumed that copy, the done setup's unclaimed-baseline classification over transferred state, was deleted by the no-shared-files simplification, so the copy is now pure per-run cost: this plan's authoring run measured 24,631 files, 228 MB, and 13.5 seconds for one worktree transfer. Removing the wholesale copy and keeping only what live consumers read restores the standard's own simplicity posture without breaking any of them.

## Gist & Examples

TLDR: transfer-in stops copying the primary reviews corpus into run worktrees, because the gate that consumed the copy retired with the no-shared-files simplification and the copy is now pure per-run cost (simplicity + efficiency).

**Before (today):** a run creates its worktree and transfer-in copies the primary reviews corpus wholesale into the worktree's reviews home. The same trigger on 2026-11-22 moved 24,631 files (228 MB) in 13.5 seconds, every worktree creation pays that tax while the corpus keeps growing, and no current consumer reads the transferred corpus content: the readiness gate reads only the plan's own review series, and the continuity probe checks only that the directory exists.

**After (this plan):** the same trigger copies the facts file, resolves `reviews_dir` and `tmp_dir` from the facts TOML fence, creates both directories empty, and for a run with a named plan copies exactly that plan's review series; the worktree reviews home holds a handful of series files instead of the corpus, readiness and the continuity probe still pass, and the run's own staging records land in the home as produced.

Edge cases: a primary checkout with no reviews directory yet (the `mkdir -p` leg creates the local home; no corpus copy is attempted, so no failure surfaces); an authoring run whose plan has no review series yet (the series step copies nothing and the home stays empty until the run's own rounds write records); a provisioned-worktree adoption whose reviews home holds run-created records (the byte-identical check narrows to the gitignored inputs the recipe actually transfers, the facts file).

## Outcome

A fresh run worktree boots with only the gitignored state its consumers read, and no run pays the corpus copy tax.

- Worktree creation transfers the facts file, creates empty reviews and tmp homes, and copies exactly a named plan's review series when one exists; the 24k-file wholesale copy is gone.
- The readiness gate and the continuity probe still pass from a worktree prepared by the updated recipe, pinned by the restored positive bootstrap test.
- The standard keeps its single-home reference contract: every consumer keeps pointing at the canonical Transfer-in implementation and no consumer restates the recipe.

Gate delta: net removal, no addition. Removed: the wholesale corpus copy leg in the transfer-in fence, and the sentence tying the recipe to a primary-side copy skip. Changed scope, no new class: the provisioned-worktree adoption's byte-identical check narrows from the transferred reviews tree to the facts file. Added: none; the series-targeted step is a narrowing of the same copy step expressed in the recipe prose, and no new gate, refusal class, fence, protocol layer, or schema field appears. Price: the removed leg's live witness is this repository's own run record (24,631 files, 228 MB, 13.5 s on 2026-11-22) plus the retired consumer (the done setup's unclaimed-baseline gate, deleted by the no-shared-files simplification). Blocking review-layer duties: none.

## Assumptions

- assume no live consumer needs reviews-corpus content inside a run worktree; basis: `scripts/plan_readiness.py` reads only the plan file and the latest verdict line, `scripts/check_run_continuity.py` checks directory existence only, and a 2026-11-22 grep over `scripts/` found no corpus-content reader; the one consumer that needed the full transferred series (the readiness stale-digest gate over the review sidecar series) was deleted by the no-shared-files simplification.
- assume the origin row's manifest arm (transfer-in emits a copied-paths manifest; the done setup consumes it) has no live consumer under the current source of truth; basis: the consuming gate (`scripts/done_run.sh` unclaimed-baseline attribution) was deleted by the same simplification, and the origin row's own rejection logic says a manifest no one reads is paperkeeping. This plan records the scope rewrite the plans skill's origin-acceptance rule orders: acceptance encoding a superseded process is rewritten to the current-SOT form and the rewrite is recorded here rather than inherited into tasks.
- assume the series-targeted step is required, not optional; basis: `scripts/plan_readiness.py` fails with "no plan review round for slug" when the series is absent from the resolved reviews home, and execution runs re-run the gate from the worktree after transfer (execute-plan run setup, the Step 0.5 gate re-run after transfer).
- assume run-created staging records land in the worktree reviews home during the run and move to the primary checkout's homes at closeout; basis: the authoring blueprint's reviews-relocation duty and the standard's transfer-out step, both unchanged by this plan.
- Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the updated recipe satisfies the readiness gate and the continuity probe from a bare linked worktree; the bootstrap suite pins the new contract (facts present, exactly the named plan's series in the reviews home, empty tmp, readiness exit 0) and its negative control still fails an un-prepared worktree.
- performance: the recipe's fence contains no copy over the reviews corpus; a prepared worktree's reviews home holds only the named plan's series files.
- maintainability: the recipe stays single-home in `agents/skills/execute-plan/worktree-first.md`; the by-reference consumers (plans phase 0, execute-plan run setup, the maintenance templates) need no edits because they reference the section and carry no recipe bytes.

**Done when:**
- `python3 scripts/test_execute_plan_worktree_bootstrap.py` passes with the flipped pins: the negative control unchanged, the restored positive leg asserting facts transfer, exactly-the-series reviews home, empty tmp, and readiness pass.
- `bash scripts/check-no-em-dash.sh touched` exits 0 over the changed files.
- `bash scripts/scan-public-hygiene.sh` exits 0.

**Ship when:** none (local repository change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/worktree-first.md` (Task 1)

**Tests:**
- `scripts/test_execute_plan_worktree_bootstrap.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `.ai-playbook/reviews/` contents; reason: the primary-home corpus accumulation is a separate surface owned by the sibling entry `docs/history/prompts/plan/2026-11-22-reviews-staging-home-unbounded-accumulation.md`, whose arms explicitly leave transfer-in unchanged and compose with this plan.
- `agents/skills/maintenance/template-authoring.md` and other by-reference consumers; reason: they reference the canonical section and carry no recipe bytes (grepped 2026-11-22), so the single-home contract means no consumer sync is needed.

## Validation Commands

Pinned-command outcomes recorded at authoring time (rule 29 record, 2026-11-22, plan bytes at the first wip checkpoint): `check-no-em-dash.sh touched` exit 0 clean over the untracked plan bytes; `scan-public-hygiene.sh` exit 0 `OUTCOME: pass`; `plan_readiness.py --pre-round` exit 0 `OUTCOME: pass`; `test_execute_plan_worktree_bootstrap.py` exit 0 OK against today's pre-change recipe (the suite is GREEN at baseline and RED only against the new exactly-the-series pin, per Task 1's RED line).

```bash
REPO="$(git rev-parse --show-toplevel)"
( cd "$REPO" && python3 scripts/test_execute_plan_worktree_bootstrap.py )
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched )
( cd "$REPO" && bash scripts/scan-public-hygiene.sh )
```

### Task 1: Drop the wholesale copy leg and pin the series-targeted contract

Context surface: the plan's Terms, this task.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `scripts/test_execute_plan_worktree_bootstrap.py`

Primary class anchors:
- `WorktreeBootstrapTest` in `scripts/test_execute_plan_worktree_bootstrap.py`

- [x] Extend the fixture so the contract is discriminable: the fixture primary's reviews home carries the fixture plan's series record (`2026-01-01-plan-review-fixture-plan-r1.md`) and one foreign-slug record (a second, differently-slugged plain-markdown review record); the fixture plan itself gains the header line `Plan review record: .ai-playbook/reviews/2026-01-01-plan-review-fixture-plan-r*.md` and a minimal `### Task 1:` section, because the readiness gate requires a Task heading before any other check (verified failing today: `plan_readiness.py --pre-round` prints "plan has no '### Task N' heading" over the current fixture bytes) and the series step keys on the header line [class: REPOSITORY_TEST]
- [x] Restore the positive bootstrap leg in `WorktreeBootstrapTest`: extract the first fenced bash block after the `Transfer-in implementation` lead-in, perform the documented resolve step in the executing environment first (parse `reviews_dir` and `tmp_dir` from the fixture facts file's TOML fence, export them as `REVIEWS_DIR_CFG` and `TMP_DIR_CFG`, failing when either is empty; the fence itself resolves them only in a comment, the session-performed step the current source of truth keeps), then execute the extracted block verbatim in a linked fixture worktree, then perform the documented series step for the fixture plan (copy exactly the files the fixture plan's header series glob names from the primary reviews home into the worktree reviews home); expects the facts file present and not clobbered, the worktree reviews home containing exactly the series record and not the foreign-slug record, the run tmp directory created and empty, and `scripts/plan_readiness.py` exiting 0 from the worktree on the fixture plan [class: REPOSITORY_TEST]
- [x] Run → expect RED: today's wholesale fence copies the foreign-slug record into the worktree reviews home, so the exactly-the-series assertion fails while the readiness assertion passes [class: REPOSITORY_TEST]
- [x] Edit the Transfer-in implementation section of `agents/skills/execute-plan/worktree-first.md`: replace the paragraph that begins "A fresh worktree starts with empty gitignored directories." and ends "missing or empty." with the version below; inside the fence delete exactly the line `[ -d "$PRIMARY/$REVIEWS_DIR_CFG" ] && cp -R "$PRIMARY/$REVIEWS_DIR_CFG/." "$REVIEWS_DIR_CFG/"` leaving the other fence lines unchanged; delete the sentence "A run that writes its review records directly to the primary reviews home skips the copy leg and keeps the resolve and `mkdir -p` legs."; and in the Provisioned-worktree adoption section replace the bullet "- Its gitignored state (facts file, reviews directory) is absent or byte-identical to the primary checkout's sources." with "- Its gitignored inputs (the facts file) are absent or byte-identical to the primary checkout's source." [class: IMPLEMENTATION_REQUIRED]
- [x] The replacement paragraph reads exactly: "A fresh worktree starts with empty gitignored directories. From the worktree root, copy the facts file (no clobber) from the primary checkout, and create the run's reviews and tmp directories empty. Resolve `reviews_dir` and `tmp_dir` from the facts file's TOML fence and refuse the run when one is missing or empty. When the run has a named plan whose header carries the `Plan review record:` series line, copy exactly the files that line's series glob names from the primary checkout's reviews home into the worktree's reviews home; nothing else is copied. A run with no named plan leaves the reviews home empty: the run's own staging records land there as produced and move to the primary checkout's homes at closeout per the standard's transfer-out step." [class: IMPLEMENTATION_REQUIRED]
- [x] Remove the test file's dead scaffolding that no live test reaches: the gutted continuity-baseline class body and its probe-paragraph and probe-runner helpers, the closeout-fence marker constants, and the done-lock script env constant they only served, keeping the negative control, the new positive leg, and the helpers both use; correct the module docstring's quoted lead-in literal from `Transfer-in implementation (how step 2 runs)` to `Transfer-in implementation`, matching the section heading and the extraction constant [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the bootstrap suite passes both tests [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block; expect exit 0 on all three commands [class: REPOSITORY_TEST]
- [x] Commit: `fix: worktree transfer-in stops copying the reviews corpus`

## Disposition

Executed via land_squash (branch tip not recorded in the header); the
flip-only commit 398d07080 landed 2026-11-23 with no archive move; no residual
work remains.
