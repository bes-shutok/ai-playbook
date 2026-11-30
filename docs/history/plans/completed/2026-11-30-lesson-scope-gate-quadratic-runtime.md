# Plan: Lesson-scope gate quadratic-runtime repair

Backlog origin: `docs/history/backlog/2026-11-24-lesson-scope-gate-quadratic-runtime.md`
Driving force: efficiency
Surface: `scripts/check_lesson_scope.py`, `agents/skills/learn/step-6-instruction-updates.md`, `agents/skills/done/SKILL.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-11-29-lesson-scope-gate-runtime-repair.md`
Plan review record: `.ai-playbook/reviews/2026-11-30-plan-review-lesson-scope-gate-quadratic-runtime-r*.md`
Execution budget: 1.5h total, largest task 1.5h
Executed: yes (1e7387f49 pre-squash branch tip)

## Terms

- **Project corpus:** the project-level lessons file supplied as the checker’s first input.
- **Company master:** the shared company guidelines file supplied as the checker’s second input.
- **Lesson block:** an h1 or h2 heading plus its text through the next h1 or h2 heading.
- **Post-edit block line:** the current 1-based line of a block’s h1 or h2 heading after a change.
- **Focused mode:** compare selected post-edit blocks from one input against every block in the opposite input.
- **Full mode:** the current two-path invocation that compares every project-corpus block with every company-master block.
- **Quick ratio:** `SequenceMatcher.quick_ratio()`, an upper bound on the exact similarity ratio.
- **Duplicate threshold:** the existing `DUPLICATE_RATIO` value of 0.90.
- **Checker warning:** a `WARNING` line from `check_lesson_scope.py` stderr; it can accompany exit 0 when an input is missing or parses to zero blocks.
- **Path-resolution failure:** a checker warning that means the Done consumer did not complete a reliable comparison and must stop before commit.
- **Skill-text budget:** the existing blocking single-read ceiling of 100,000 bytes (`SINGLE_READ_CEILING`); per-file ratchet caps remain advisory and do not change the `--check` exit status.
- **Per-file cap:** the configured ratchet threshold for one skill file; when a change leaves a touched skill above its cap, equivalent bytes are deleted from that same file.

## Why

The existing duplicate check still runs an expensive similarity comparison for many pairs after its word-count and length bounds. A full-corpus run was measured at over 30 CPU-minutes without finishing, while a run over the changed lesson block completed in seconds. The check needs a supported focused invocation and a safe comparison bound so lesson edits remain covered by the existing audit.

## Gist & Examples

TLDR: Compare changed lesson blocks against the full opposite corpus and skip impossible pairs earlier, so the duplicate check remains usable for lesson edits through an efficiency improvement.

**Before (today):** Done sees a changed lesson block in the project corpus and runs the two-path full scan. The scan can spend over 30 CPU-minutes in exact similarity checks and fail to finish, so a session may fall back to a manually scoped run whose command is not part of the gate’s instructions.

**After (this plan):** For the same changed block, the caller passes its post-edit heading line with `--focus corpus:<line>`. The checker compares that block with every company-master block, reports a duplicate with the original paths and lines, and returns the existing duplicate exit code. The two-path invocation without a selector still scans both complete inputs.

**Edge cases:** A changed body uses its current enclosing heading line. If a removed heading merges text into a neighboring block, select the resulting block. Multiple changed blocks on one side use repeated selectors; one invocation cannot mix sides. An invalid side or line fails with exit 2 instead of silently running the full scan.

## Outcome

Lesson edits can use the existing cross-corpus duplicate check without comparing every unchanged block.

- `main` in `scripts/check_lesson_scope.py` reads repeated focus selectors before dispatching to `find_duplicates`; valid selectors choose post-edit blocks, while the no-selector path keeps the full scan. A duplicate report still emits the original input paths, heading lines, and heading text before the caller handles the exit status. Task 1 pins both paths.
- `find_duplicates` compares each selected block with every block on the opposite side and applies `quick_ratio()` before exact `ratio()`. Given a changed block, the focused result equals the full result restricted to that changed side; a pair meeting the existing threshold remains reportable. Task 1 pins parity and the bound.
- The existing blocking audit in `agents/skills/done/SKILL.md` Step 2 item 3 checks all changed post-edit blocks before commit, treats any `WARNING` as a path-resolution failure even when the checker exits 0, and treats exit 2 as a tool error. The preview documented in `agents/skills/learn/step-6-instruction-updates.md` Step 6.6 reports duplicate output without blocking Learn. Task 1 pins both caller behaviors.

Follow-up disposition: any viable pair-loop optimization discovered outside the selectors and upper-bound filter is related work and must be folded into this task or explicitly dropped as not important now; no viable lead is left without a disposition.

Gate delta: the existing Done audit remains the only blocking duplicate check and narrows each invocation to changed post-edit blocks against the full opposite input; it still stops on any checker warning or exit 2; the Learn preview remains advisory; full mode remains available; no product gate, refusal class, fence, protocol layer, schema field, or pause condition is added or removed; the existing plan-review layer is unchanged; the existing skill-text byte-budget gate is applied to both touched skills. The answered approval at `docs/history/questions/2026-11-29-lesson-scope-gate-runtime-repair.md` is the witness for this change to the existing blocking audit; expected catch frequency is every changed lesson block, false-positive cost remains bounded by the existing 0.90 threshold, and review is due 2027-02-28.

## Assumptions

- The approved option is the incremental focused mode plus a cheaper pair prefilter; the threshold and existing exit/output contract stay unchanged. Basis: the recorded `Q3 ok` answer in `docs/history/questions/2026-11-29-lesson-scope-gate-runtime-repair.md` approves option 1.
- Focus selectors name the current 1-based h1/h2 start line after editing. `Block.line` already records that line in the parser.
- Every surviving post-edit block affected by an insertion, modification, deletion, or heading-boundary change is selected. A removed heading can merge text into a block that becomes a match; the parser probe confirmed the current `parse_blocks` behavior.
- Selectors in one invocation identify blocks on one side. If both inputs changed, callers run one focused invocation per side; the full mode remains available for whole-corpus audits.
- The 60-second target is measured by a focused run on one changed block from the current project corpus against the current company master; record elapsed time as Task 1 evidence.
- The question’s approved skill-text additions keep the existing byte-budget policy. If a touched skill ends above its configured per-file cap, the same change deletes equivalent bytes from that file; ratchet rows remain advisory and no separate growth-debt note is added.
- The backlog origin labels the Done reference as “Step 2.3”; the current source places the lesson-scope audit example in Step 2 item 3, so the plan updates that current location. Basis: the current `agents/skills/done/SKILL.md` text.
- The docs impact scan found the existing learn Step 6.6 and Done Step 2 item 3 as the two workflow documentation homes; the checker itself is the production owner.
- Sources inspected: the backlog row, the answered question and its recording commit, `scripts/check_lesson_scope.py`, the current Learn and Done sections, and the repository documentation layout.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: the focused output is exactly the full-mode output restricted to selected blocks; invalid selectors exit 2; duplicate reports retain the original paths and lines; Done stops on any checker warning or exit 2.
- Efficiency: `quick_ratio()` skips only pairs whose upper bound is below 0.90, and the existing exact comparison is called only after the current word and length bounds and the quick-ratio bound pass.
- Runtime: checking one changed block against the current opposite corpus completes within 60 seconds.
- Maintainability: Learn explains the advisory preview, Done explains the blocking changed-block audit, and the default full scan remains documented and callable.
- Skill-text budget: the two modified skill files stay below the blocking 100,000-byte single-read ceiling; if either ends above its per-file cap, equivalent bytes are removed from that same file while the ratchet row remains advisory.

**Done when:**

- Focused and full modes satisfy the parity, invalid-input, boundary-change, and duplicate-threshold witnesses in Task 1.
- A focused check of one current changed project block against the current company master completes within 60 seconds, with its elapsed time recorded.
- The two documentation surfaces state the changed-block selection rule and preserve Learn’s advisory behavior plus Done’s blocker on duplicates, warnings, and tool errors.
- The scoped em-dash and public-hygiene checks pass.
- `scripts/skill_text_budget.py --check` passes its blocking single-read ceiling; any touched skill that ends above its configured per-file cap pays for equivalent bytes in that same file, and the per-file ratchet row remains advisory.

**Ship when:** none; this is a repository-only change with no external release owner.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/check_lesson_scope.py` (Task 1)

**Documentation:**
- `agents/skills/learn/step-6-instruction-updates.md` (Task 1)
- `agents/skills/done/SKILL.md` (Task 1)

**Tests:**
- Execution selects checker tests and fixtures from repository evidence; the plan does not preselect test paths.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/development_lessons.md` and `projects/.ai-playbook/development_lessons.md`; this plan changes the checker and its workflow descriptions, not either lesson corpus.
- Persistent similarity indexes, caches, new thresholds, or changes to block parsing; these are not needed for focused comparison and the safe upper bound.

## Validation Commands

```bash
# Behavior and parity checks are selected at execution from the checker source and repository evidence.
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file scripts/check_lesson_scope.py agents/skills/learn/step-6-instruction-updates.md agents/skills/done/SKILL.md || { echo 'em-dash check failed' >&2; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$PWD" bash scripts/scan-public-hygiene.sh --files scripts/check_lesson_scope.py agents/skills/learn/step-6-instruction-updates.md agents/skills/done/SKILL.md || { echo 'public-hygiene check failed' >&2; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'skill-text budget check failed' >&2; exit 1; }
```

### Task 1: Focus the lesson duplicate check on changed blocks

Context surface: the plan’s Terms, this task, and the Gate delta in Outcome.

Files:
- `scripts/check_lesson_scope.py`
- `agents/skills/learn/step-6-instruction-updates.md`
- `agents/skills/done/SKILL.md`

Primary class anchors:
- `main` in `scripts/check_lesson_scope.py`
- `find_duplicates` in `scripts/check_lesson_scope.py`

- [x] Given the existing two-path invocation, expects the same full-corpus duplicate reports and exit status as today; this is a regression witness that is green before implementation. [class: REPOSITORY_TEST]
- [x] Given a valid `corpus:<line>` focus selector, expects results equal to the full-mode reports for that selected project block and every company-master block, with original paths and heading lines in each report. [class: REPOSITORY_TEST]
- [x] Given a valid `master:<line>` selector and repeated selectors on the same side, expects the symmetric selected-block results with no duplicate report line. [class: REPOSITORY_TEST]
- [x] Given a changed body or removed h1/h2 boundary, expects the caller to select the affected post-edit block; when a deleted boundary merges text, expects the merged block to be checked against the full opposite input. [class: REPOSITORY_TEST]
- [x] Given an unknown selector side, a line that is not an h1/h2 start, or selectors that mix sides, expects an error exit of 2 and no silent full-mode fallback. [class: REPOSITORY_TEST]
- [x] Given a pair whose quick ratio is below 0.90, expects the exact ratio call to be skipped; given a pair whose exact ratio meets 0.90, expects it not to be skipped and to retain the existing duplicate report. [class: REPOSITORY_TEST]
- [x] Given one changed project block from the current corpus and the current company master, expects a focused run to complete within 60 seconds and records elapsed time as implementation evidence. [class: REPOSITORY_TEST]
- [x] Given a Done audit whose checker exits 0 with any `WARNING`, expects Done to stop as a path-resolution failure; given exit 2, expects it to stop as a tool error; only clean exit 0 without warnings proceeds. [class: REPOSITORY_TEST]
- [x] Run the selected focused checks and expect RED for the new selector and quick-ratio behavior against the current checker. [class: REPOSITORY_TEST]
- [x] Add repeatable `--focus corpus:<line>` and `--focus master:<line>` selectors before the two positional paths; select by current post-edit heading line, reject invalid or mixed-side selectors with exit 2, and preserve the no-selector full scan. [class: IMPLEMENTATION_REQUIRED]
- [x] Add `quick_ratio()` as an upper-bound check after the existing word-count and length bounds and before exact `ratio()`; preserve the existing threshold, report order, output text, and exit codes. [class: IMPLEMENTATION_REQUIRED]
- [x] Update Learn Step 6.6 to describe the focused cross-corpus preview as advisory, including post-edit block lines and boundary merges. [class: IMPLEMENTATION_REQUIRED]
- [x] Update Done Step 2 item 3 to select every changed post-edit project block before commit, keep duplicate exit 1 blocking, treat any `WARNING` as a path-resolution failure even when exit is 0, treat exit 2 as a tool error, and preserve the full-mode option for complete scans. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the selected focused checks and expect GREEN for the behavior witnesses above. [class: REPOSITORY_TEST]
- [x] Commit: `feat: focus lesson scope checks on changed blocks` [class: IMPLEMENTATION_REQUIRED]
