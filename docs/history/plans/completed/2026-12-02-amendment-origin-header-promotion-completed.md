# Plan: Promote amendment-absorbed backlog origins into Backlog origins (scope of record)

Backlog origin: docs/history/backlog/2026-12-02-amendment-cited-backlog-origins-missed-at-plan-archive.md
Driving force: code-quality
Surface: agents/skills/plans/plan-lifecycle.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/plan-lifecycle.md:3, agents/skills/plans/SKILL.md:51, d3b59403a
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-amendment-origin-header-promotion-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (fff665095)

## Terms

- amendment fold: updating an open plan to absorb an extra `{backlog_dir}` item instead of creating a duplicate plan under first-landed-wins rules.
- `Amendment:` line: a free-form plan header note recording what a plan amendment changed; archive closeout does not parse it for backlog deletion.
- archive closeout: moving a completed plan into `{plans_completed_dir}` and deleting its promoted `{backlog_dir}` item files in the same commit.
- `Backlog origin:`: the singular plan header line naming one promoted `{backlog_dir}` item when a plan covers only one origin.
- `Backlog origins (scope of record):`: the plural plan header block defined by `agents/skills/plans/SKILL.md:51` that lists every promoted `{backlog_dir}` item for coverage extraction and archive closeout.
- `{backlog_dir}`: the repository backlog directory resolved from `.ai-playbook/facts.md` (`docs/history/backlog/`).
- coverage extraction: parsing plan header origin lines (`Backlog origin:`, `Backlog origins (scope of record):`, and `Cluster:`) into the set of backlog items a plan covers.
- `done-lock`: `scripts/done-lock.sh`, the lock script guarding the landing critical section shared with `agents/skills/execute-plan/run-setup.md`.
- `Executed:`: the plan header field recording whether execution landed (`no` while open, `yes (<recorded tip>)` after execution landing).
- first-landed wins: the rule in `agents/skills/plans/plan-lifecycle.md:3` that the first landed plan owns a claimed origin. Later plans fold in or become superseded.
- landing closeout bullet: line 3 of `agents/skills/plans/plan-lifecycle.md`, which governs plan landing, origin front matter, amendment folds, prompt pruning, and conflict resolution.
- `land_squash.sh`: `scripts/land_squash.sh`, the script that squashes, rebases, tests, and fast-forwards a branch onto `main` under merge lock.
- lean check: `scripts/cause_check.py lean-check`, which verifies that net non-test harness lines added by a lean resolution stay at or below zero.
- `plan:` front matter: the `plan: <plan-path>` field in a `{backlog_dir}` item's YAML front matter linking that item to its covering plan.
- prompt entry: `docs/history/prompts/plan/2026-12-02-amendment-origin-header-promotion.md`, the design input produced by `investigate` Stage 4.

## Why

Line 3 of `agents/skills/plans/plan-lifecycle.md` tells runs to fold an extra origin into a landed plan "as an amendment" without requiring header-block promotion. Amending sessions then cite the absorbed row only on a free-form `Amendment:` line, which archive closeout ignores, stranding the row open on disk. Wiring amendment folds to `Backlog origins (scope of record):` closes this gap with zero new machinery and `<= 0` net bytes.

## Gist & Examples

TLDR: require amendment folds in `agents/skills/plans/plan-lifecycle.md:3` to promote absorbed `{backlog_dir}` items into `Backlog origins (scope of record):` and set `plan:` front matter on each item. Tighten line 3 so net lines stay `0` and net bytes stay `<= 0` (code-quality).

Before: `agents/skills/plans/plan-lifecycle.md:3` says `The fold arrives as an amendment, or the later plan is rejected as superseded.` In `docs/history/plans/completed/2026-11-25-session-rem-skill.md`, an amendment cited an absorbed item only on line 14 (`Amendment:`). Commit `d3b59403a` then deleted only line 5's `Backlog origin:` row, stranding the second row until commit `5840c70a6`.

After: line 3 requires any amendment absorbing an extra `{backlog_dir}` item to promote it into `Backlog origins (scope of record):` (upgrading singular `Backlog origin:`). It forbids citing it only on `Amendment:`, and sets `plan:` front matter on that item. Coverage extraction and archive closeout then see and delete every absorbed origin together.

Edge cases: a plan with one origin still uses singular `Backlog origin:` until an amendment absorbs a second item. Deliberately-open sibling rows still follow `agents/skills/plans/SKILL.md:51` (`Cluster:` line, never the scope-of-record block). All other line-3 rules stay intact (`land_squash.sh`, `worktrees` and `primary` placement, prompt-entry deletion, `Executed:`, and lesson 93 conflict discipline).

## Outcome

Any plan amendment that absorbs an extra `{backlog_dir}` item updates the plan header's scope-of-record block and sets `plan:` front matter on that item. Archive closeout then deletes every absorbed row in the completion commit.

- Line 3 of `agents/skills/plans/plan-lifecycle.md` requires promoting absorbed `{backlog_dir}` items into `Backlog origins (scope of record):`, upgrading singular `Backlog origin:`. It forbids citing them only on `Amendment:` and requires setting `plan:` front matter on each absorbed item.
- All existing rules in line 3 stay intact. Line count stays `14` (`0` net lines), file bytes stay `<= 7,942` (`<= 0` net bytes), and `plan-lifecycle.md` keeps `0` sentences over 20 words.
- Net non-test harness line delta stays `<= 0` with no new validator, parser, gate, receipt, or state field.

Gate delta: none added; updates one existing bullet in `agents/skills/plans/plan-lifecycle.md:3` with `<= 0` net lines and `<= 0` net bytes. No new gate, validator, receipt, seal, pin, ledger, or duty sentence is introduced.

## Assumptions

- Design input: `docs/history/prompts/plan/2026-12-02-amendment-origin-header-promotion.md` (pruned when this plan lands).
- Witness verification: `docs/history/plans/completed/2026-11-25-session-rem-skill.md` carries singular `Backlog origin:` on line 5 and an absorbed item only on line 14 (`Amendment:`). Commit `d3b59403a` deleted only line 5's row, and commit `5840c70a6` deleted the stranded row manually. Basis: verified on disk at base (`f3919fdf1`).
- Sibling contradiction check: `agents/skills/plans/SKILL.md:51` (`Origins block shape`) already defines `Backlog origins (scope of record):` and extracts all three header citation shapes into one coverage set. `agents/skills/execute-plan/archive-and-cleanup.md:13` delegates promoted-backlog disposition directly to `plans-lifecycle`. Neither contradicts amendment-added origins, so neither needs an edit. Basis: verified on disk at base (`f3919fdf1`).
- Size and readability baseline: `agents/skills/plans/plan-lifecycle.md` has 14 lines, 7,942 bytes (cap 16,134 in `scripts/skill_text_budget_caps.json:117`), and `0` sentences over 20 words. Line 3 measures 1,513 bytes. Target: `<= 0` net bytes (`<= 7,942` bytes total) and `0` net lines. Basis: measured on disk at base (`f3919fdf1`).
- Test-suite check: repo-wide `rg` over `scripts/` found zero test assertions referencing `plan-lifecycle.md` (only `scripts/skill_text_budget_caps.json:117`). Basis: verified on disk at base (`f3919fdf1`).
- Overlap check: no open plan or peer worktree edits `agents/skills/plans/plan-lifecycle.md`. Basis: verified on disk at base (`f3919fdf1`).

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only line 3 (`Landing closeout`) of `agents/skills/plans/plan-lifecycle.md`. Leave all other lines in `plan-lifecycle.md`, `agents/skills/plans/SKILL.md`, and `agents/skills/execute-plan/archive-and-cleanup.md` unchanged.
- Preserve every existing normative rule in line 3: `land_squash.sh`, `worktrees` and `primary` placement (`agents/skills/execute-plan/worktree-first.md`), new-plan `plan:` front matter, and first-landed wins. Preserve prompt-entry deletion in the same rider commit with no receipt (and maintenance monitor routing for other removals). Preserve `Executed:` header updates and `docs/maintenance/development_lessons.md` lesson 93 union-of-intents inside the `done-lock` and `run-setup` critical section.
- Keep net lines `0`, net bytes `<= 0` (`<= 7,942` bytes total), and `0` sentences over 20 words (`scripts/check_sentence_length.py`).
- Net non-test harness line delta (`scripts/cause_check.py lean-check` against `$(git merge-base main HEAD)`) must be `<= 0`, and `scripts/skill_text_budget.py --check` must exit 0.
- Zero em-dashes in added lines (`bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)" -- agents/skills/plans/plan-lifecycle.md`) and `bash scripts/scan-public-hygiene.sh` must exit 0.
- Wrap every agent-initiated Python command in `scripts/py_guard.sh`.

## Documentation Impact Assessment

- Only `agents/skills/plans/plan-lifecycle.md:3` changes.
- `agents/skills/plans/SKILL.md:51` and `agents/skills/execute-plan/archive-and-cleanup.md:13` already align with plural `Backlog origins (scope of record):` promotion and need no edit.
- No skill name, path, catalog entry, or CLI flag changes, so `README.md` and `projects/.ai-playbook/agent-runtime-layout.md` need no update.

## Evaluation Criteria

**Quality dimensions:**
- Rule clarity: `agents/skills/plans/plan-lifecycle.md:3` requires amendment folds absorbing extra `{backlog_dir}` items to promote them into `Backlog origins (scope of record):` and upgrade singular `Backlog origin:`. It forbids citing them only on `Amendment:` and requires setting `plan:` front matter.
- Non-regression: all seven existing normative rules in line 3 remain present, and lines 1-2 and 4-14 stay byte-identical.
- Lean and plain English: net lines stay `0`, net bytes stay `<= 0`, and `check_sentence_length.py` reports `0 over 20 words, 0 over 25 words`. All repo hygiene and budget gates pass.

**Done when:**
- Line 3 of `agents/skills/plans/plan-lifecycle.md` carries the amendment-origin promotion clause (`Backlog origins (scope of record):`, `Backlog origin:`, `Amendment:`, `plan:`) and preserves all pre-existing line-3 rules.
- Only line 3 differs from base; total lines remain 14; total bytes are `<= 7,942`.
- Every command in `## Validation Commands` (pre-commit and post-commit) passes with exit 0.

**Ship when:**
- Class: `none` (routine repository-only merge completion); owner: executing agent. Closure: squash-landed on `main` via `scripts/land_squash.sh` with archived plan (`Executed: yes`) and deleted origin backlog row. Evidence: Task 1 validation output and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/plan-lifecycle.md` (Task 1)

**Tests:**
- none (no test file asserts substrings of `agents/skills/plans/plan-lifecycle.md`)

**Plan-related extension:** implementation and review may change files not listed above. A finding is in scope when it is causally related to this plan. That includes completing a task, fixing a regression from plan work, closing implied wiring or docs, or resolving a contract contradiction. Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/SKILL.md`; line 51 already defines `Backlog origins (scope of record):` and has no contradiction
- `agents/skills/execute-plan/archive-and-cleanup.md`; line 13 already delegates promoted-backlog disposition to `plans-lifecycle`
- `scripts/cause_check.py` and other `scripts/`; prompt explicitly forbids adding any validator, parser, gate, or receipt

## Validation Commands

Pre-commit checks (working tree):

```bash
set -euo pipefail
BASE="$(git merge-base main HEAD)"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/plans/plan-lifecycle.md
bash scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
csl_out="$(scripts/py_guard.sh python3 scripts/check_sentence_length.py agents/skills/plans/plan-lifecycle.md)"
printf '%s\n' "$csl_out"
printf '%s\n' "$csl_out" | grep -qF "0 over 20 words, 0 over 25 words" || { echo "FAIL: sentence over 20 words"; exit 1; }
scripts/py_guard.sh python3 -c '
import pathlib, re, subprocess
rel = "agents/skills/plans/plan-lifecycle.md"
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
old_text = subprocess.check_output(["git", "show", f"{base}:{rel}"], text=True)
new_text = pathlib.Path(rel).read_text(encoding="utf-8")
old_lines = old_text.splitlines()
new_lines = new_text.splitlines()
assert len(new_lines) == len(old_lines), f"line count changed: {len(old_lines)} -> {len(new_lines)}"
delta = len(new_text.encode("utf-8")) - len(old_text.encode("utf-8"))
assert delta <= 0, f"file grew in bytes: +{delta}"
for idx, (a, b) in enumerate(zip(old_lines, new_lines), 1):
    if idx != 3:
        assert a == b, f"unexpected change on line {idx}"
l3 = new_lines[2]
for needle in [
    "Backlog origins (scope of record):",
    "Backlog origin:",
    "Amendment:",
    "{backlog_dir}",
    "plan:",
    "land_squash.sh",
    "worktrees",
    "primary",
    "agents/skills/execute-plan/worktree-first.md",
    "First-landed wins",
    "rider commit",
    "no receipt",
    "maintenance monitor",
    "Executed:",
    "lesson 93",
    "union-of-intents",
    "done-lock",
]:
    assert needle in l3, f"missing required clause token in line 3: {needle}"
assert re.search(r"(?:never|instead of|not)[^.]{0,60}Amendment:", l3, re.IGNORECASE), "missing negative polarity forbidding Amendment:-only citation"
print(f"VERIFIED: line 3 updated, 0 line delta, byte delta {delta}")
'
```

Post-commit check (run after committing Task 1 so `lean-check` inspects the committed diff):

```bash
set -euo pipefail
BASE="$(git merge-base main HEAD)"
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$BASE" --head HEAD --plan docs/history/plans/2026-12-02-amendment-origin-header-promotion.md
```

## Tasks

### Task 1: Wire amendment-absorbed backlog origins to Backlog origins (scope of record) in plan-lifecycle.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/plan-lifecycle.md`

- [x] RED: confirm on disk that `agents/skills/plans/plan-lifecycle.md:3` does not mention `Backlog origins (scope of record):` or `Amendment:` and that the inline Python verifier fails pre-edit with `AssertionError` [class: REPOSITORY_TEST]
- [x] GREEN: update line 3 (`Landing closeout`) of `agents/skills/plans/plan-lifecycle.md` so amendment folds promote extra `{backlog_dir}` items into `Backlog origins (scope of record):` and upgrade singular `Backlog origin:`. Forbid citing them only on `Amendment:` and require setting `plan:` front matter on each item. Tighten line 3 so net lines stay `0`, net bytes stay `<= 0`, existing rules remain intact, and `0` sentences exceed 20 words [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pre-commit commands in `## Validation Commands` (`check-no-em-dash.sh`, `scan-public-hygiene.sh`, `skill_text_budget.py --check`, `check_sentence_length.py` asserting `0 over 20 words, 0 over 25 words`, and the inline Python verifier) and confirm exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `plans: promote amendment-absorbed backlog origins into header block` [class: IMPLEMENTATION_REQUIRED]
- [x] Run the post-commit `cause_check.py lean-check` command in `## Validation Commands` against `$(git merge-base main HEAD)` and verify exit 0 with net non-test line delta `<= 0` [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-amendment-cited-backlog-origins-missed-at-plan-archive.md`: deleted in the 2026-12-02 archive commit after `agents/skills/plans/plan-lifecycle.md:3` wired amendment folds to `Backlog origins (scope of record):` and `plan:` front matter (0 net lines, -332 net bytes, `0 over 20 words`).

