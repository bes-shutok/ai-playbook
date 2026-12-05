# Plan: Delete the dangling closeout-baseline duty

Backlog origin: docs/history/backlog/2026-12-05-maintenance-blueprints-cite-removed-closeout-baseline-capture.md
Driving force: simplicity
Surface: agents/skills/maintenance/template-execution.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/claude.md, agents/skills/maintenance/CHANGELOG.md, scripts/check_run_continuity.py, scripts/test_check_run_continuity.py, scripts/OUTCOME_CONTRACT.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40, agents/skills/maintenance/template-execution.md:34
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-maintenance-blueprints-cite-removed-closeout-baseline-capture-r*.md (the highest rN is authoritative, including any residual-findings list; `maintenance-blueprints-cite-removed-closeout-baseline-capture` is the plan file name without its date prefix, in lowercase).
Execution budget: 2.5h total, largest task 1h
Executed: yes

## Terms

- Closeout baseline: a file (`closeout-baseline.json`) that was meant to record which gitignored files existed before a run. Nothing writes it today.
- Skip file: `closeout-baseline-skip.json`, an empty file that children write so the continuity probe passes without a baseline.
- Child: a session that does one unit of maintenance work (write one plan, or run one plan) from a blueprint.
- Blueprint: the written instruction block a child follows (`agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/template-execution.md`).
- Overlay: the file that adapts the maintenance skill to one agent program; `agents/skills/maintenance/claude.md` is the Claude Code overlay.
- Continuity probe: `scripts/check_run_continuity.py`, the script that checks a run's worktree, branch and inputs at each task boundary.
- Dangling duty: a duty a blueprint orders that no skill or script defines.
- Harness lines: lines in tracked files under `agents/` and `scripts/` that are not test files; the lean check counts them.

## Why

Both child blueprints order a closeout-baseline capture that the execute-plan skill no longer defines, because commit `e7abdec40` removed it and left its readers. Children now write an empty skip file only to satisfy a probe check that nobody needs.

## Gist & Examples

TLDR: delete the closeout-baseline duty from both blueprints, the Claude overlay table and the continuity probe, because nothing writes or reads a baseline any more, so removing it is simplicity (driving force: simplicity).

Before (today):
- `template-execution.md` orders the capture twice (the setup paragraph and the chained-entry sentence at the end of the prompt). `template-authoring.md` orders it once.
- The probe `scripts/check_run_continuity.py` prints six check lines. The sixth, `baseline`, fails unless `closeout-baseline.json` or `closeout-baseline-skip.json` exists in the manifest directory.
- The Claude overlay's Child dispatch table tells every Claude child to write the skip file.
- Result: every child writes an empty file for a duty with no definition and no reader.

After (this plan):
- No blueprint, overlay row, script or test mentions the closeout baseline. The probe prints five check lines (`linked`, `registered`, `branch`, `facts`, `reviews`). The `--manifest-dir` option goes too, because the baseline check was its only reader.
- A child with a run that has no baseline file passes the probe. Today the same run fails the `baseline` line.
- The old ledger entry in `agents/skills/maintenance/templates-CHANGELOG.md` stays as history; one new line in `agents/skills/maintenance/CHANGELOG.md` records the removal.

Edge cases:
- An old run that still has a `closeout-baseline.json` in `docs/tmp`: the file is ignored, as any other stale file in a gitignored folder.
- A caller that still passes `--manifest-dir`: argparse refuses the unknown option with exit 3 (`tool_error`). A search of `agents`, `scripts` and `projects` found no caller except the tests (probe evidence below).
- A frozen copy of the old blueprint (a parked payload under `.ai-playbook/maintenance/` or a requirements buffer under `docs/tmp`) that still orders the capture: harmless. A child that replays it writes an empty skip file that nothing reads. Those gitignored copies are left alone.
- The done skill closeout: needs no baseline (probe evidence below).

Probe evidence (run 2026-12-05 in this authoring session against base f7286a6d8):
- `git grep -liE 'closeout.?baseline' -- . ':!docs/history' ':!docs/maintenance/lessons'` lists `agents/skills/maintenance/claude.md`, `template-authoring.md`, `template-execution.md`, `templates-CHANGELOG.md`, `docs/maintenance/development_lessons.md`, `scripts/check_run_continuity.py` and `scripts/test_check_run_continuity.py`. The lessons file and the two ledgers are history, not readers. The origin row named one cite in `template-execution.md`; the probe found a second one in its chained-entry sentence (`Every chained entry ... closeout-baseline capture as its first owned action`), so Task 1 removes both.
- No reader in `agents/skills/done`, `agents/skills/execute-plan`, `agents/skills/learn` or `docs/maintenance`: the word `baseline` appears there only for test totals, the launch baseline of execute-plan, and `scripts/check_cleanup_scope_baseline.py` (a cleanup-scope ledger checker that never reads `closeout-baseline.json`; a search for the file name finds only the continuity probe and its test). So the done closeout needs no baseline.
- `e7abdec40` ("simplify: replace coordination machinery with a no-shared-files model") removed the execute-plan capture. No later commit restored it.
- Callers of the probe: `agents/skills/execute-plan/run-setup.md`, `agents/skills/execute-plan/runtime-contract.md`, `agents/skills/execute-plan-stack/SKILL.md` and `scripts/OUTCOME_CONTRACT.md`. A search of the first three for `manifest-dir`, `baseline` and `six check` finds nothing about the baseline check; `scripts/OUTCOME_CONTRACT.md` row for the probe names `--manifest-dir`, "six per-check lines" and the baseline check, so Task 2 edits that row.
- The probe's behavior today was read in `scripts/test_check_run_continuity.py`: `test_missing_inputs_fail_individually` (arm `missing_baseline`) and `test_baseline_skip_sibling_passes` pin the check Task 2 removes.

## Outcome

The maintenance blueprints and the continuity probe stop ordering and checking a closeout baseline that nothing produces or reads.

- A child no longer writes a skip file to pass the probe.
- The Claude overlay's Child dispatch table lists only duties that exist.
- The probe has five checks and one option fewer, with every other check unchanged.

Gate delta: removes one probe check (`baseline`), one probe option (`--manifest-dir`), two filename constants, one default-path constant, three duty spans in the blueprints (two in `template-execution.md`, one in `template-authoring.md`), and one overlay table row; adds nothing. Net non-test harness lines are negative (about 30 removed, 1 ledger line added). No blocking review-layer step is added.

Machinery admission: none needed; no machinery is added. The deletion is the delete option the cause check names, and the burden of proof sits on the dangling duty: it has no definition and no reader (witness: the probe evidence above and the 2026-12-05 children that each wrote an empty skip file, recorded in the origin row).

Follow-up disposition: none anticipated. If the probe run at execution shows a caller of `--manifest-dir` that the search missed, the executor restores only that option and records the caller in the task log.

## Assumptions

- assume removing the claude.md table row does not conflict with the operator's answer in `docs/history/questions/answered/2026-12-05-claude-runtime-child-duty-coverage.md`; basis: the answer approves option 2, a short Child dispatch section that names each duty's verdict, and the operator's quote concerns skipping the metrics (context records and the quota probe). Those rows stay. The closeout-baseline row is not a metric: no reader consumes the file. After the blueprints drop the duty, a row for it would name a duty no blueprint carries, and the plan that added the table already says to delete any row for a duty a blueprint no longer carries (its Machinery admission sunset line in `docs/history/plans/completed/2026-12-05-claude-runtime-child-duty-coverage.md`). That plan's own assumption that the baseline duty stays `applies` rested on the blueprints ordering it, which this plan removes at the cause.
- assume the `--manifest-dir` option is removed with the check; basis: `scripts/check_run_continuity.py` reads `--manifest-dir` only inside the baseline line (`_manifest_dir` has one caller). Keeping it would leave a flag that does nothing. This is an orphan created by the plan's own deletion, not an extension.
- assume the history ledgers (`agents/skills/maintenance/templates-CHANGELOG.md`, the lessons files under `docs/maintenance/`) keep their old text; basis: ledgers record what happened and are not instructions to a child.
- assume the focused check is the continuity test file plus the skill-text budget gate; basis: the repository's `test_suite_policy` is `focused-never-full`, and the budget gate (`scripts/skill_text_budget.py --check`) covers the three skill files that shrink.
- assume one sibling plan shares one file and the spans are disjoint; basis: a header scan of the open plans in `docs/history/plans/` plus the live claim branches found one overlap. The plan on branch `plan/scheduler-state-children-writer-shape-drift-no-repair-path` lists `agents/skills/maintenance/template-execution.md` in its Surface; its line 55 says the file is touched only where it writes `children[]` entries (the schema-pointer check). This plan deletes the setup-paragraph clause and the chained-entry sentence, which are other spans. Seam adjudication: no header execution dependency; whichever plan lands second rebases through `scripts/land_squash.sh`, and a conflict there is a plain text conflict resolved by keeping both spans. Neither plan landed when this was checked.
- assume no standing sweep gate is needed against the same drift; basis: the repo-wide `git grep` pin in Validation Commands is the sweep for this one removed duty, and adding a standing gate would be machinery with no second witness (the lean claim).
- assume the plan stays branch-agnostic and adds no state field, gate or script; basis: the lean claim.

Decision points requiring a grill: restore the capture or delete the duty: delete, receipt in the origin row's rejected alternatives and the prompt entry's dispositions (no current reader needs the baseline; `e7abdec40` chose the no-shared-files model); keep the skip file as the standing answer: rejected, each child writes an empty file for nothing; add an overlay row per runtime: rejected, grows harness lines for a duty with no definition; leave the cite and close as accepted: rejected, a later reader cannot tell a dangling duty from a forgotten one.

## Evaluation Criteria

**Quality dimensions:**
- correctness: after the change no file under `agents/` or `scripts/` other than the two history ledgers and the new ledger line mentions the closeout baseline, and the five remaining probe checks behave as before.
- minimality: net non-test harness lines are zero or less; no new script, gate, state field or option.
- verifiability: the new absence pins and the changed tests fail on today's files and pass after the tasks.

**Done when:**
- `template-execution.md` (both sites), `template-authoring.md` and `claude.md` carry no closeout-baseline text.
- `scripts/check_run_continuity.py` has five checks, no `--manifest-dir`, no baseline constants, and an updated docstring; `scripts/OUTCOME_CONTRACT.md` row matches.
- `scripts/test_check_run_continuity.py` passes with the five-check contract, including a green run with no baseline file.
- `agents/skills/maintenance/CHANGELOG.md` has one new top ledger line naming this plan.
- The Validation Commands block exits 0.

**Ship when:**
- nothing; all criteria are repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/maintenance/template-authoring.md` (Task 1)
- `agents/skills/maintenance/claude.md` (Task 1)
- `scripts/check_run_continuity.py` (Task 2)
- `scripts/OUTCOME_CONTRACT.md` (Task 2)
- `agents/skills/maintenance/CHANGELOG.md` (Task 3)

**Tests:**
- `scripts/test_check_run_continuity.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/templates-CHANGELOG.md` and the lessons files under `docs/maintenance/`; reason: history records, not instructions.
- `agents/skills/execute-plan/` text and `scripts/check_cleanup_scope_baseline.py`; reason: they never defined or read this baseline.
- Restoring a capture in any form; reason: rejected in the origin row.

## Validation Commands

Pinned-command authoring outcomes, recorded 2026-12-05 against base f7286a6d8 on the unmodified tree: the absence pins fail (the cites and the check still exist) and the net-line gate reads 0.

```bash
REPO="$(git rev-parse --show-toplevel)"
fail() { echo "FAIL: $1" >&2; exit 1; }
BASE="$(git -C "$REPO" merge-base HEAD main)" || fail "tool error finding base"

# Absence pins. The overlay, the probe and its test have no legitimate use of the word baseline.
for f in agents/skills/maintenance/claude.md scripts/check_run_continuity.py scripts/test_check_run_continuity.py; do
  if grep -qi 'baseline' "$REPO/$f"; then fail "baseline text left in $f"; fi
done
for f in agents/skills/maintenance/template-execution.md agents/skills/maintenance/template-authoring.md; do
  if grep -qiE 'closeout.?baseline|missing baseline' "$REPO/$f"; then fail "closeout-baseline text left in $f"; fi
done
# The probe has no manifest option or constant left (the test file builds its unknown-option operand from parts, so it is not pinned here).
if grep -qiE 'manifest-dir|manifest_dir|manifest_relpath' "$REPO/scripts/check_run_continuity.py"; then fail "manifest option left in probe"; fi
# The probe's row in the outcome contract is clean (that file legitimately names the cleanup-scope checker elsewhere).
if grep '^| `check_run_continuity.py`' "$REPO/scripts/OUTCOME_CONTRACT.md" | grep -qiE 'baseline|manifest-dir|six per-check'; then fail "outcome contract row still names the baseline check"; fi
# Repo-wide: only the two ledgers may still name the closeout baseline under agents and scripts.
left="$(git -C "$REPO" grep -liE 'closeout.?baseline' -- agents scripts ':!agents/skills/maintenance/templates-CHANGELOG.md' ':!agents/skills/maintenance/CHANGELOG.md')" || true
[ -z "$left" ] || fail "closeout-baseline text left in: $left"
# Neighbour anchors: the deletions leave the surrounding sentences whole.
grep -F -q 'no transfer-in; under the worktrees resolution, if the worktree cannot be created' "$REPO/agents/skills/maintenance/template-execution.md" || fail "template-execution setup sentence broken"
grep -F -q 'stand down and write nothing. Before any plan work, top-level uncovered' "$REPO/agents/skills/maintenance/template-authoring.md" || fail "template-authoring sentence boundary broken"
# The overlay table keeps exactly two skip rows (the lead prose also holds the phrase, so count table rows only).
[ "$(grep -c '| sanctioned skip |' "$REPO/agents/skills/maintenance/claude.md")" = 2 ] || fail "sanctioned skip table rows are not exactly two"

# Probe behavior: the focused test file (five checks, green run without a baseline file).
( cd "$REPO" && python3 scripts/test_check_run_continuity.py ) || fail "continuity tests failed"

# Skill-text budget gate (the three skill files shrink).
( cd "$REPO" && python3 scripts/skill_text_budget.py --check ) || fail "skill text budget gate failed"

# Ledger pin.
grep -F -q "2026-12-05-maintenance-blueprints-cite-removed-closeout-baseline-capture" "$REPO/agents/skills/maintenance/CHANGELOG.md" || fail "ledger line missing"

# Lean check against the real diff (net non-test harness lines <= 0, every changed harness path in Surface).
( cd "$REPO" && python3 scripts/cause_check.py lean-check --repo . --base "$BASE" --head HEAD --plan docs/history/plans/2026-12-05-maintenance-blueprints-cite-removed-closeout-baseline-capture.md ) || fail "lean check failed"

# Text-policy gates (em dash on touched files, public hygiene on every scoped changed file).
( cd "$REPO" && bash scripts/check-no-em-dash.sh added-lines --base "$BASE" ) || fail "em dash in added lines"
( cd "$REPO" && bash scripts/scan-public-hygiene.sh ) || fail "public hygiene scan failed"
```

### Task 1: Remove the capture duty from the blueprints and the overlay table

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/claude.md`

Primary class anchors:
- the setup paragraph clause and the chained-entry sentence in `agents/skills/maintenance/template-execution.md`
- the chained-entry sentence in the "Before writing anything" paragraph of `agents/skills/maintenance/template-authoring.md`
- the `Closeout baseline` row of the `## Child dispatch` table in `agents/skills/maintenance/claude.md`

- [x] Run the absence pins for the three files; expect RED on today's files (the cites and the row exist). [class: REPOSITORY_TEST]
- [x] In `template-execution.md`, delete the setup-paragraph span from the comma before "and capture" through "missing baseline" (the span runs over four source lines: "no transfer-in, and" to "missing baseline;") and join the remainder of the last source line onto the first, so the text reads on one line "no transfer-in; under the worktrees resolution, if the worktree cannot be created, ..."; delete the chained-entry sentence near the end of the prompt ("Every chained entry ... deviation recording staying the backstop."). [class: IMPLEMENTATION_REQUIRED]
- [x] In `template-authoring.md`, delete the chained-entry sentence ("Every chained entry, a next pick ... deviation recording staying the backstop."), leaving the sentences before and after it intact. [class: IMPLEMENTATION_REQUIRED]
- [x] In `claude.md`, delete the `Closeout baseline (first owned action of every entry)` table row; leave every other row and the table lead line unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given the edited files, expects the absence pins, the two neighbour-anchor pins and the `| sanctioned skip |` table-row count of exactly 2 from Validation Commands to pass for these three files (the neighbour anchors fail on an over-delete or a leftover comma, the row count on a damaged table), and `git diff --numstat` against the base to show no changed line in the two blueprints beyond the three deleted spans. [class: REPOSITORY_TEST]
- [x] Run the em dash added-lines check with the base; expect exit 0. [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: delete the dangling closeout-baseline duty from blueprints and overlay`

### Task 2: Remove the baseline check from the continuity probe

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/check_run_continuity.py`
- `scripts/test_check_run_continuity.py`
- `scripts/OUTCOME_CONTRACT.md`

Primary class anchors:
- `_baseline_line`, `CHECK_NAMES`, `BASELINE_FILENAME`, `BASELINE_SKIP_FILENAME`, `_manifest_dir`, `DEFAULT_MANIFEST_RELPATH` and `cmd_check` in `scripts/check_run_continuity.py`
- the `check_run_continuity.py` row in `scripts/OUTCOME_CONTRACT.md`

- [x] Update the tests first to the five-check contract: `CHECK_NAMES` loses `baseline`; `_provision_inputs` stops writing `closeout-baseline.json` and takes no manifest directory; `_green_fixture` and every call drop `--manifest-dir`; delete the `missing_baseline` arm and `test_baseline_skip_sibling_passes`. The primary-placement test keeps its second half with a new trigger: remove the facts file (then, in a second run, the reviews directory) instead of the baseline file, and expect exit 1, a `facts: fail` (then `reviews: fail`) line and the three worktree lines still `skipped`; this keeps the proof that those checks stay enforced under `--skip-worktree-checks`. [class: REPOSITORY_TEST]
- [x] Rewrite every test line that names the removed check, including the `_provision_inputs` docstring and the comment "The input and baseline checks stay enforced", so the test file never contains the word the absence pin forbids. Add witnesses: (a) given a green fixture whose tree has no `docs/tmp` directory, expects exit 0, `OUTCOME: pass`, and the list of names of the lines that start with a check name, in output order, equal to `list(CHECK_NAMES)` (exactly five; an extra passing sixth check line fails this equality, and the final `OUTCOME:` line is not a check line); (b) unconditionally, given the old option spelled from parts (`"--manifest" + "-dir"`, so the probe-file pin stays meaningful) with a value, expects exit 3 and `OUTCOME: tool_error` (no silent acceptance, no argparse abbreviation match). [class: REPOSITORY_TEST]
- [x] Run `python3 scripts/test_check_run_continuity.py`; expect RED on today's probe (it still prints a sixth `baseline: fail` line and still accepts `--manifest-dir`). [class: REPOSITORY_TEST]
- [x] In `scripts/check_run_continuity.py`, delete `_baseline_line`, `BASELINE_FILENAME`, `BASELINE_SKIP_FILENAME`, `DEFAULT_MANIFEST_RELPATH`, `_manifest_dir`, the `--manifest-dir` option and its call in `cmd_check`; drop `baseline` from `CHECK_NAMES`, the `check` subcommand help text and the module docstring (every `baseline` word goes; heading "Six checks" becomes "Five checks", the `baseline` bullet is deleted, "all six check lines" becomes "all five", the repair-arm sentence stops naming a baseline and a baseline skip record, and the `--skip-worktree-checks` line names only the facts and reviews checks). Keep every other check unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] In `scripts/OUTCOME_CONTRACT.md`, edit the `check_run_continuity.py` row: remove the `--manifest-dir` default clause, "facts, reviews, and baseline checks" becomes "facts and reviews checks", and "six per-check lines" becomes "five per-check lines". [class: IMPLEMENTATION_REQUIRED]
- [x] Run `python3 scripts/test_check_run_continuity.py`; expect GREEN, including the unknown-option witness of this task (the existing usage-error test has no unknown-option arm, so the new witness is not optional). [class: REPOSITORY_TEST]
- [x] Commit: `scripts: drop the baseline check and --manifest-dir from the continuity probe`

### Task 3: Record the removal in the maintenance ledger

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/CHANGELOG.md`

Primary class anchors:
- the `## Revisions` list in `agents/skills/maintenance/CHANGELOG.md`

- [x] Add one ledger line at the top of the Revisions list in the file's existing line shape: date 2026-12-05, the plan path `docs/history/plans/2026-12-05-maintenance-blueprints-cite-removed-closeout-baseline-capture.md` Tasks 1-2, the origin row path, and one sentence saying the closeout-baseline duty left the blueprints, the Claude overlay table and the continuity probe. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given the edited ledger, expects the ledger pin from Validation Commands to pass and the ledger to gain exactly one line. [class: REPOSITORY_TEST]
- [x] Run the whole Validation Commands block; expect exit 0 (the lean check passes only when the three tasks' commits are on the branch). [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: ledger line for the closeout-baseline removal`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-05-maintenance-blueprints-cite-removed-closeout-baseline-capture.md`: promoted into this plan (Tasks 1 to 3) and deleted in the archive commit.
- Rejected rulings: restore the capture, keep the skip file as the standing answer, add an overlay row per runtime, leave the cite and close as accepted (each with its reason in the origin row and the prompt entry).
