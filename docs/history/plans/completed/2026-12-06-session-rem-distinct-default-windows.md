# Plan: Session-rem distinct default window folders

Backlog origin: docs/history/backlog/2026-12-05-session-rem-distinct-default-windows.md
Source entry: docs/history/prompts/plan/2026-12-06-session-rem-distinct-default-windows.md
Driving force: code-quality
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/SKILL.md, agents/skills/session-rem/tests/
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-05-session-rem-distinct-default-windows.md
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-session-rem-distinct-default-windows-r*.md
Execution budget: 2h total, largest task 1h
Executed: yes (4b9929dd8ddd400e8b96ab18813b6903345730b9)

## Terms

- **Day folder**: the three-file output folder the digest pass writes under `<output root>/session-rem/` (digest.md, records.jsonl, coverage.json).
- **Window stem**: the day folder's name: the window end's UTC instant in `YYYY-MM-DDTHHMMSSZ` form.
- **Legacy day folder**: a saved day folder named `YYYY-MM-DD`, written before this change.
- **Latest-for-date selection**: the monthly pass grouping day folders by calendar date and reading only the newest folder of each date.
- **Replace-write**: the reader's temp-file-plus-replace write contract; a failed run leaves no partial folder, and a failed rerun restores the previous files byte-identical.

## Why

The digest pass keys the day folder by the window end's date only, so two default runs on one date with different end times write the same three paths. The replace-write contract then makes the later run replace the earlier run's evidence while that earlier run is still reviewing it. The origin row witnesses one pass regenerating its pinned window in a separate ignored folder. The manual-window fix span-keyed manual roots and left this default key unchanged. The operator answer picks separate evidence per window and the latest folder for monthly reads.

## Gist & Examples

TLDR: Name each default day folder by its window end timestamp, and make the monthly pass read only the latest folder per calendar date.

**Before:** `run_digest` writes `<output root>/session-rem/<end-date>/`; a second default run on the same date replaces the first run's three files; the monthly pass reads every date-parsed folder.

**After:** `run_digest` writes `<output root>/session-rem/<end-date>T<HHMMSS>Z>/`; a rerun of the same window replaces its own folder; the monthly pass groups folders by date and reads the newest folder of each date, so per-window folders can never double-count; legacy date-only folders keep feeding monthly reads.

**Edge cases:** a same-window rerun keeps replacing its own folder (stable path per window); existing legacy folders stay in place with no migration; a date holding both a legacy folder and a timestamped folder reads the timestamped one; a date whose latest folder is unreadable is skipped and named, with no fallback to older same-date folders; two concurrent runs of one same window still share and race on one folder, a residual this plan names but does not fix; folders superseded by the latest-for-date rule are named on the covered line distinctly from unreadable folders.

## Outcome

Distinct default windows keep their evidence at stable paths, and monthly analysis still counts one selection per calendar date.

**Outcome trace:**
- The collision fix is produced in `agents/skills/session-rem/scripts/session_digest.py` (`run_digest` derives the folder stem from the window end instant; the ignore-probe names the real digest.md path; `_DAY_FOLDER_RE` and `_parse_day_folder_date` admit both folder forms).
- The monthly selection is produced by `run_distill` grouping parsed folders by calendar date and reading the latest per date; `days_covered` counts distinct dates.
- The skill-text contract is produced in `agents/skills/session-rem/SKILL.md` (the day-folder term and the friction-reader path mention name the window stem).
- The strict result is produced by the session-rem test suites; their passing run is the validation pin.

Follow-up disposition: the run executing this plan owns the evidence spot-check. Two same-date digest runs with distinct end times must leave two folders after execution; if the executor cannot reproduce the collision pre-fix on the current code, stop and report before changing the key.

Gate delta: no gate, validator, or writer class is added or removed; the change re-keys an output path and a monthly grouping inside the existing reader, witnessed by the origin row incident and the operator answer; review and sunset date is 2027-03-06 if no further same-date collision or monthly double-count is witnessed.

## Assumptions

- The digest.md header keeps the readable window-end date; only the folder name carries the time.
- Existing saved day folders stay on disk; no migration or rename runs.
- The store adapters' window-membership logic (which sessions fall in the window) is unchanged; only the output key and the monthly grouping change.
- Manual roots and pinned folders keep their existing span-keyed shapes.

## Standing constraints

- Add no new script, gate, validator, schema field, or writer class; the change stays inside the session-rem reader and its skill text.
- Keep the replace-write rollback contract per folder.
- Pay any skill-text growth in SKILL.md with same-file tightening (the anti-growth budget gate is the enforcing instrument).
- Suite scope follows the focused-never-full policy: run the session-rem test suites, never the full inventory.
- The friction-audit lane's own state and digests are out of scope.

## Evaluation Criteria

- **Correctness**: two same-date default runs with distinct end times leave two day folders and neither replaces the other; a same-window rerun replaces exactly its own folder's three files.
- **Monthly semantics**: a distill over several folders on one date reads only the latest folder per date; `days_covered` counts distinct calendar dates; legacy date-only folders still count alone or lose to a same-date timestamped folder.
- **Compat**: the ignore-probe judges the real path the run writes; a legacy corpus distill behaves as before this change.
- **Hygiene**: em-dash clean on touched files; public-hygiene scan pass; skill-text budget gate pass with growth paid in file.

**Done when:** the folder key carries the window end time, the monthly pass reads latest-per-date, SKILL.md names the window stem, the session-rem suites pass, and the incident shape is covered by a regression test. 

**Ship when:** none. This is local tooling with no deployment dependency.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Tasks 1-2)

**Documentation:**
- `agents/skills/session-rem/SKILL.md` (Task 3)

**Tests:**
- `agents/skills/session-rem/tests/test_session_digest.py` (Task 1)
- `agents/skills/session-rem/tests/test_distill.py` (Task 2)
- `agents/skills/session-rem/tests/test_codex_adapter.py` (Task 1)
- `agents/skills/session-rem/tests/test_zcode_adapter.py` (Task 1)
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The store adapters' window-membership code and their tests.
- The manual root naming and pinned-folder conventions.
- Any consumer outside the session-rem skill folder.

## Validation Commands

When the Tasks are complete, run this block from the task worktree.

```bash
REPO="$(git rev-parse --show-toplevel)" || { echo "cannot resolve task worktree" >&2; exit 1; }
scripts/py_guard.sh python3 -m unittest discover -s agents/skills/session-rem/tests || { echo "session-rem suites failed" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file \
  "$REPO/agents/skills/session-rem/scripts/session_digest.py" \
  "$REPO/agents/skills/session-rem/SKILL.md" \
  "$REPO/agents/skills/session-rem/tests/test_session_digest.py" \
  "$REPO/agents/skills/session-rem/tests/test_distill.py" \
  "$REPO/agents/skills/session-rem/tests/test_codex_adapter.py" \
  "$REPO/agents/skills/session-rem/tests/test_zcode_adapter.py" \
  "$REPO/agents/skills/session-rem/tests/test_claude_code_adapter.py" || { echo "em-dash scan failed" >&2; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files \
  agents/skills/session-rem/scripts/session_digest.py \
  agents/skills/session-rem/SKILL.md \
  agents/skills/session-rem/tests/test_session_digest.py \
  agents/skills/session-rem/tests/test_distill.py \
  agents/skills/session-rem/tests/test_codex_adapter.py \
  agents/skills/session-rem/tests/test_zcode_adapter.py \
  agents/skills/session-rem/tests/test_claude_code_adapter.py || { echo "hygiene scan failed" >&2; exit 1; }
scripts/py_guard.sh python3 "$REPO/scripts/skill_text_budget.py" --check || { echo "skill text budget check failed" >&2; exit 1; }
```

### Task 1: Key the default day folder by the window end instant

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_session_digest.py`
- `agents/skills/session-rem/tests/test_codex_adapter.py`
- `agents/skills/session-rem/tests/test_zcode_adapter.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`

Primary class anchors: `run_digest`, `ensure_output_root_allowed`, `_DAY_FOLDER_RE`, `_parse_day_folder_date` in `agents/skills/session-rem/scripts/session_digest.py`.

- [x] Add a failing regression test first: two `run_digest` calls on the same UTC date with distinct end times must leave two day folders, and the second must not touch the first's digest.md bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Derive the day-folder stem in `run_digest` from the window end's UTC instant (`YYYY-MM-DDTHHMMSSZ`) and keep passing the readable date to the digest header render. [class: IMPLEMENTATION_REQUIRED]
- [x] Make the `ensure_output_root_allowed` digest probe name the timestamped digest.md path the run actually writes. [class: IMPLEMENTATION_REQUIRED]
- [x] Widen `_DAY_FOLDER_RE` to admit the timestamped stem and make `_parse_day_folder_date` expose a sort key for legacy and timestamped forms while keeping the calendar-date return compatible with the distill window filter's direct date comparison at its existing call site, so a Task 1 commit never leaves the distill pass blind to newly written folders or breaks that call site. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the three adapter test suites' shared helpers and direct day-folder paths to the timestamped stem, keeping every suite green. [class: IMPLEMENTATION_REQUIRED]
- [x] Cover the same-window rerun replace contract by test: rerunning one window replaces exactly its own folder's three files. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: key session-rem day folders by window end time` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Monthly latest-for-date selection

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_distill.py`

Primary class anchors: `run_distill` in `agents/skills/session-rem/scripts/session_digest.py`.

- [x] Add a failing distill test first: with two day folders on one calendar date, `run_distill` reads only the timestamped-latest folder's records and counts the date once in `days_covered`. [class: IMPLEMENTATION_REQUIRED]
- [x] Group parsed day folders by calendar date in `run_distill` and read only the latest folder per date; a legacy date-only folder loses to a same-date timestamped folder and stands alone otherwise. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep unreadable-folder naming on the days-covered line, and name folders skipped by the latest-for-date rule with their own wording, never the unreadable label. When a date's latest folder is unreadable, the date is skipped and named; there is no fallback to an older same-date folder. [class: IMPLEMENTATION_REQUIRED]
- [x] Cover by test: a legacy-only corpus distills exactly as before this change. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: monthly distill reads latest session-rem folder per date` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Skill text names the window stem

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/session-rem/SKILL.md`

- [x] Update the day-folder term, the friction-reader path mention, the Gather sentence that promises today's paths stand untouched, and the monthly-pass description at the last-30-days sentence, each naming what it touches of the window stem and the latest-for-date selection; delete at least as many operative bytes elsewhere in SKILL.md as the additions introduce. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands block and expect every gate green. [class: REPOSITORY_TEST]
- [x] Commit: `docs: session-rem day folder window stem term` [class: IMPLEMENTATION_REQUIRED]

## Residual findings

None yet; the review series starts at r1.

## Execution record

Executed 2026-12-06 on branch `exec/session-rem-distinct-default-windows-t1`: three task commits, one review-fix commit, and rider commits. The pre-fix collision was reproduced by the new regression tests before the key change. Review: round 1 full five-lens panel (one blocking finding, the missing ignore-probe test, fixed with a mutation-checked test), round 2 fresh focused correctness pass with zero blocking findings. Review records: `.ai-playbook/reviews/2026-12-06-code-review-session-rem-distinct-default-windows-r1.md` and `-r2.md`. Session-rem suites: 226 tests passing under `scripts/py_guard.sh`; em-dash, public-hygiene, and skill-text-budget gates passed. SKILL.md changed with a net byte decrease.

Deferred non-blocking notes (not defects): the superseded-folder list on the monthly covered line is unbounded and no folder retention exists (named residual); two windows ending in the same second share a stem (plan-named residual); a plain string sort could replace the sort-key helper.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-05-session-rem-distinct-default-windows.md`: promoted to this plan and deleted in the landing.

## Disposition of question file

- Resolution: operator.
- Operator answer: "Separate evidence, latest for monthly (Recommended)" (`docs/history/questions/answered/2026-12-05-session-rem-distinct-default-windows.md`).
- Deciding commit: the question file's consume commit `7fb580f77`; the file stays in `answered/` with its `for:` list emptied at this landing.
