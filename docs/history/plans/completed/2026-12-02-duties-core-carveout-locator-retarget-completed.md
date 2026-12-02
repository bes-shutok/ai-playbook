# Plan: Retarget the duties-core carve-out locator to zcode-dispatch-ladder.md

Backlog origin: docs/history/backlog/2026-12-02-duties-core-carveout-locator-stale.md
Driving force: code-quality
Surface: agents/skills/maintenance/duties-core.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/duties-core.md:5
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-duties-core-carveout-locator-retarget-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (eba79f837)

## Terms

- carve-out locator: the inline path reference on line 5 of `agents/skills/maintenance/duties-core.md` pointing a child session to the `"Dispatch discipline and loop stand-down"` bullet.
- child prompt core: `agents/skills/maintenance/duties-core.md`, the shared `FIRST ACTION` re-arm duties referenced by maintenance child templates.
- dispatch ladder module: `agents/skills/maintenance/zcode-dispatch-ladder.md`, the module that owns the `"Dispatch discipline and loop stand-down"` bullet at line 38.
- lean check: `scripts/cause_check.py lean-check`, which verifies that net non-test harness lines added by a lean resolution stay at or below zero.
- maintenance overlay router: `agents/skills/maintenance/zcode.md`, the ZCode runtime router that dispatches to extracted modules without carrying the `"Dispatch discipline and loop stand-down"` bullet body.
- one-recorded-mutation carve-out: the recovery clause inside `"Dispatch discipline and loop stand-down"` permitting one mutating call for an already state-recorded decision before loop stand-down.
- prompt entry: `docs/history/prompts/plan/2026-12-02-duties-core-carveout-locator-retarget.md`, the design input produced by `investigate` Stage 4.

## Why

Line 5 of `agents/skills/maintenance/duties-core.md` points child sessions to `agents/skills/maintenance/zcode.md` for `"Dispatch discipline and loop stand-down"`. That bullet moved to `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 38) during the maintenance skill split, so the inline locator lands on a router instead of the rule body. Retargeting this one inline path restores direct lookup with zero line growth and no new machinery.

## Gist & Examples

TLDR: retarget the one-recorded-mutation carve-out locator on line 5 of `agents/skills/maintenance/duties-core.md` from `zcode.md` to `zcode-dispatch-ladder.md`, fixing a broken post-split inline pointer (code-quality).

Before: line 5 of `agents/skills/maintenance/duties-core.md` reads `the overlay's one-recorded-mutation carve-out (agents/skills/maintenance/zcode.md, "Dispatch discipline and loop stand-down")`. A child session following that pointer opens `zcode.md`, which no longer contains the bullet.

After: line 5 reads `the overlay's one-recorded-mutation carve-out (agents/skills/maintenance/zcode-dispatch-ladder.md, "Dispatch discipline and loop stand-down")`. A child session opens `zcode-dispatch-ladder.md` directly and finds the bullet at line 38.

Edge cases: line 5 contains four other `agents/skills/maintenance/zcode.md` references (three citing `"Recurring automation recipe"` and one citing the standing pending re-arm clause). Those four references stay unchanged, surrounding rule prose stays byte-verbatim, and the file's total line count stays unchanged.

## Outcome

Child sessions reading `FIRST ACTION` in `agents/skills/maintenance/duties-core.md` follow the carve-out locator directly to `agents/skills/maintenance/zcode-dispatch-ladder.md`, where `"Dispatch discipline and loop stand-down"` lives.

- The exact span `(agents/skills/maintenance/zcode.md, "Dispatch discipline and loop stand-down")` on line 5 becomes `(agents/skills/maintenance/zcode-dispatch-ladder.md, "Dispatch discipline and loop stand-down")`.
- All four other `zcode.md` references on line 5, all surrounding rule prose, and the file's line count stay unchanged.
- Net non-test harness line delta stays `0` (`<= 0`), with no new script, validator, gate, or state field.

Gate delta: none added; updates one inline path string in `agents/skills/maintenance/duties-core.md:5`. No new gate, validator, receipt, seal, pin, ledger, or duty sentence is introduced.

## Assumptions

- Design input: `docs/history/prompts/plan/2026-12-02-duties-core-carveout-locator-retarget.md` (pruned when this plan lands).
- Live target verification: `agents/skills/maintenance/zcode-dispatch-ladder.md:38` holds `- Dispatch discipline and loop stand-down`, and `agents/skills/maintenance/zcode.md` does not carry that bullet; basis: verified on disk via `rg` at `HEAD` (`c214ec093`).
- Occurrence verification: `agents/skills/maintenance/duties-core.md` contains five `zcode.md` matches on line 5; only hit 4 pairs `zcode.md` with `"Dispatch discipline and loop stand-down"`; basis: verified on disk at `HEAD` (`c214ec093`).
- Pin check: repo-wide `rg` over `scripts/test_*.py` found zero test pins referencing `duties-core.md`; basis: verified on disk at `HEAD` (`c214ec093`).
- Byte budget: retargeting `zcode.md` to `zcode-dispatch-ladder.md` adds 16 bytes (`12,812` to `12,828` bytes), leaving `3,771` bytes under the `16,599`-byte cap. Net line delta stays `0` (`<= 0`). Basis: measured on disk at `HEAD` (`c214ec093`).
- Shared-seam check: zero open plans exist under `docs/history/plans/` and no peer branch or worktree edits `agents/skills/maintenance/duties-core.md`; basis: verified on disk at `HEAD` (`c214ec093`).

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only the one-recorded-mutation carve-out locator on line 5 of `agents/skills/maintenance/duties-core.md`. Never reword surrounding rule prose or change the four other `zcode.md` references on line 5.
- Net non-test harness line delta (`scripts/cause_check.py lean-check` against `$(git merge-base main HEAD)`) must be `<= 0`. `scripts/skill_text_budget.py --check` must exit 0.
- Zero em-dashes in added lines (`bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)" -- agents/skills/maintenance/duties-core.md`) and `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh` must exit 0.
- Wrap every agent-initiated Python command in `scripts/py_guard.sh`.

## Documentation Impact Assessment

- Only `agents/skills/maintenance/duties-core.md:5` changes.
- No skill name, path, catalog entry, or CLI flag changes, so `README.md` and `projects/.ai-playbook/agent-runtime-layout.md` need no update.
- `agents/skills/maintenance/zcode-dispatch-ladder.md` already holds the target bullet at line 38 and needs no edit.

## Evaluation Criteria

**Quality dimensions:**
- Pointer accuracy: the carve-out locator on line 5 of `agents/skills/maintenance/duties-core.md` names `agents/skills/maintenance/zcode-dispatch-ladder.md`, matching line 38 of that file.
- Minimal blast radius: surrounding rule prose, the other four `zcode.md` references on line 5, and total file line count stay unchanged.
- Budget and hygiene: `skill_text_budget.py --check`, `check-no-em-dash.sh`, `scan-public-hygiene.sh`, and `cause_check.py lean-check` all exit 0.

**Done when:**
- `agents/skills/maintenance/duties-core.md:5` contains `(agents/skills/maintenance/zcode-dispatch-ladder.md, "Dispatch discipline and loop stand-down")` exactly once and `(agents/skills/maintenance/zcode.md, "Dispatch discipline and loop stand-down")` zero times.
- Total `agents/skills/maintenance/zcode.md` occurrences in `agents/skills/maintenance/duties-core.md` drop from 5 to 4, total line count is unchanged, and only line 5 differs from base.
- Every command in `## Validation Commands` passes with exit 0.

**Ship when:**
- Class: `none` (routine repository-only merge completion); owner: executing agent. Closure: squash-landed on `main` via `scripts/land_squash.sh` with archived plan (`Executed: yes`) and deleted origin backlog row. Evidence: Task 1 validation output and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/duties-core.md` (Task 1)

**Tests:**
- none (no test file pins `agents/skills/maintenance/duties-core.md`)

**Plan-related extension:** implementation and review may change files not listed above. A finding is in scope when it is causally related to this plan. That includes completing a task, fixing a regression from plan work, closing implied wiring or docs, or resolving a contract contradiction. Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/zcode.md`; runtime router file unchanged by this plan
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; already carries `"Dispatch discipline and loop stand-down"` at line 38
- `agents/skills/maintenance/zcode-recurring-recipe.md`; separate module for `"Recurring automation recipe"` references (the prompt explicitly forbids touching unrelated references or files)

## Validation Commands

Pre-commit checks (working tree):

```bash
BASE="$(git merge-base main HEAD)"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/maintenance/duties-core.md
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 -c '
import pathlib, subprocess
rel = "agents/skills/maintenance/duties-core.md"
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
old_text = subprocess.check_output(["git", "show", f"{base}:{rel}"], text=True)
new_text = pathlib.Path(rel).read_text(encoding="utf-8")
old_span = "(agents/skills/maintenance/zcode.md, \"Dispatch discipline and loop stand-down\")"
new_span = "(agents/skills/maintenance/zcode-dispatch-ladder.md, \"Dispatch discipline and loop stand-down\")"
assert old_text.count(old_span) == 1, "base missing expected stale locator"
assert new_text.count(old_span) == 0, "stale carve-out locator still present"
assert new_text.count(new_span) == 1, "retargeted carve-out locator missing"
assert new_text == old_text.replace(old_span, new_span, 1), "unexpected prose change outside locator"
assert len(new_text.splitlines()) == len(old_text.splitlines()), "line count changed"
ladder = pathlib.Path("agents/skills/maintenance/zcode-dispatch-ladder.md").read_text(encoding="utf-8")
assert "- Dispatch discipline and loop stand-down" in ladder, "target bullet missing in ladder module"
print("VERIFIED: exact single-locator retarget, 0 line delta")
'
```

Post-commit check (run after committing Task 1 so `lean-check` inspects the committed diff):

```bash
BASE="$(git merge-base main HEAD)"
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$BASE" --head HEAD --plan docs/history/plans/2026-12-02-duties-core-carveout-locator-retarget.md
```

## Tasks

### Task 1: Retarget the one-recorded-mutation carve-out locator in duties-core.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/duties-core.md`

- [x] RED: verify on disk that line 5 of `agents/skills/maintenance/duties-core.md` still contains `(agents/skills/maintenance/zcode.md, "Dispatch discipline and loop stand-down")` once and `agents/skills/maintenance/zcode-dispatch-ladder.md` contains `- Dispatch discipline and loop stand-down` [class: REPOSITORY_TEST]
- [x] GREEN: edit line 5 of `agents/skills/maintenance/duties-core.md` in place to replace `(agents/skills/maintenance/zcode.md, "Dispatch discipline and loop stand-down")` with `(agents/skills/maintenance/zcode-dispatch-ladder.md, "Dispatch discipline and loop stand-down")`. Keep all surrounding text, the other four `zcode.md` references, and total line count byte-identical [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pre-commit commands in `## Validation Commands` (`check-no-em-dash.sh`, `scan-public-hygiene.sh`, `skill_text_budget.py --check`, and the inline Python verifier) and verify exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: retarget duties-core carve-out locator to zcode-dispatch-ladder.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Run the post-commit `cause_check.py lean-check` command in `## Validation Commands` against `$(git merge-base main HEAD)` and verify exit 0 with net non-test line delta `<= 0` [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- Former origin: `docs/history/backlog/2026-12-02-duties-core-carveout-locator-stale.md` (deleted on 2026-12-02 upon completion and archive of this plan; `agents/skills/maintenance/duties-core.md:5` carve-out locator retargeted to `agents/skills/maintenance/zcode-dispatch-ladder.md`).
