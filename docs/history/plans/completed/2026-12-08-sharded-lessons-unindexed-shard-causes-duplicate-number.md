# Plan: Derive Sharded Lesson Numbers From Index and Shards

Backlog origin: docs/history/backlog/2026-12-08-sharded-lessons-unindexed-shard-causes-duplicate-number.md
Driving force: code-quality
Surface: scripts/lessons_corpus.py, scripts/lessons.py, agents/skills/learn/, docs/maintenance/
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: lean
Cause evidence: scripts/lessons_corpus.py:738-743, agents/skills/learn/SKILL.md:23, agents/skills/learn/step-2-placement.md:15, 31196eedf, d643416cb
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-08-plan-review-sharded-lessons-unindexed-shard-causes-duplicate-number-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (59ab71d7e5cbb8f146f6d22c12dcabacf81abae0)

## Terms

- `sharded corpus`: a lessons store with one `development_lessons.md` index file and per-family Markdown files under `lessons/`.
- `index file`: `development_lessons.md`, which holds one `#N: <title> (<shard>)` line per lesson in sharded mode.
- `family shard`: a Markdown file under `lessons/` (such as `family-b.md`) storing full `## N. <Title>` lesson blocks.
- `un-indexed shard body`: a `## N. <Title>` block inside a family shard that lacks a `#N:` line in `development_lessons.md`.
- `shard skew`: any mismatch between lesson numbers in the index file and lesson headings in `lessons/*.md`.
- `legacy layout`: a single-file `development_lessons.md` corpus with no sibling `lessons/` directory.
- `aliased runtime twin`: an installed runtime copy whose real path resolves inside the primary repository checkout.
- `harness non-test line`: any line in `agents/`, non-test `scripts/`, or `AGENTS.md`, counted by `cause_check.py lean-check`.

## Why

`next_lesson_number`, `append_lesson`, and the `learn` skill derive the next sharded lesson number without checking both the index and all family shards. When a prior write leaves an un-indexed shard body, the next write reuses that number and creates a duplicate heading. That collision breaks `lessons.py read` and `lessons.py index`, as seen live on `#641`.

## Gist & Examples

TLDR: derive next sharded lesson numbers from both the index and shard headings, align all `learn` numbering instructions, and repair `#641` for code quality.

**Before (today):** When a partial write leaves an un-indexed `## 641.` block in `lessons/family-b.md` while `development_lessons.md` ends at `#640`, index-only derivation picks `#641`. Writing `## 641.` into `lessons/family-unclassified.md` creates duplicate headings. Today on disk, that `#641` collision sits live while `development_lessons.md` reaches `#643`, breaking `lessons.py read` and `lessons.py index`. Explicit `append_lesson(..., number=641)` also passes the index-only check and causes the same collision. Meanwhile, `agents/skills/learn/SKILL.md:23` still derives `#N` from the destination file's `## N.` headings alone.

**After (this plan):** Under the same skewed state (`#640` in the index, un-indexed `## 641.` in `lessons/family-b.md`), `_used_numbers` reads both `read_index` and `iter_lessons(load_shard_stream(...))` in sharded mode. `next_lesson_number` returns `642` (`max(index, shards) + 1`), avoiding any heading collision. Explicit `append_lesson(..., number=641)` sees `641` in `_used_numbers` and raises the existing `LessonsIndexError`. `agents/skills/learn/SKILL.md`, `step-2-placement.md`, `step-1-extract.md`, and `scripts/lessons.py` all state the same index-plus-shards rule. In the live corpus, `family-unclassified.md` keeps `#641` while `family-b.md` is renumbered and indexed.

**Edge cases:** An empty sharded corpus (no index entries and no shard headings) returns `1`. A dangling index entry higher than all shards still sets the maximum from the index. Pre-existing duplicate shard headings do not crash `next_lesson_number` because `load_shard_stream` tolerates duplicates. A file path (`development_lessons.md`) and a directory path (`docs/maintenance`) resolve identically through `resolve_root`, including under shard skew. Legacy single-file layouts skip shard scanning and keep existing behavior. Mixed-layout corpora (`## N.` in the index beside `lessons/`) still raise `LessonsIndexError` via `read_index`.

## Outcome

Sharded lesson numbering never collides with un-indexed shard bodies, all `learn` instructions match the code, and the live `#641` collision is fixed.

- `next_lesson_number` and `append_lesson` return `max(index, shards) + 1` in sharded mode and refuse explicit duplicates already present in shards.
- `agents/skills/learn/SKILL.md`, `step-2-placement.md`, and `step-1-extract.md` document the index-plus-shards numbering rule with zero or negative net lines and bytes. `scripts/lessons.py` updates its `--number` help with zero net lines.
- `lessons.py index docs/maintenance` and `lessons.py read docs/maintenance` pass cleanly after renumbering and indexing the un-indexed `family-b.md` `#641` block.

Gate delta: no new gate, validator, refusal class, or schema field. Existing duplicate-number refusal in `append_lesson` checks shard headings beside index entries via `_used_numbers`, witnessed by duplicate `#641` (`docs/history/backlog/2026-12-08-sharded-lessons-unindexed-shard-causes-duplicate-number.md`).

## Assumptions

- assume `iter_lessons(load_shard_stream(root_dir))` is the single canonical duplicate-tolerant shard reader; basis: `scripts/lessons_corpus.py:692-735` already implements it with mixed-layout checks (single source of truth).
- assume `max(index, shards) + 1` beats failing loud on shard skew. Basis: `_load_sharded` adds blocking machinery, while `lessons.py read` (`--number`, `--family`, `--all`) already fails loud on un-indexed skew and `lessons.py index` catches duplicate headings.
- assume `docs/maintenance/lessons/family-unclassified.md` keeps `#641` and `docs/maintenance/lessons/family-b.md` is renumbered; basis: `development_lessons.md:681` indexes `family-unclassified.md`, `#642` cites it at `family-unclassified.md:1780`, and `family-b.md:799` has zero repo citations.
- assume `docs/maintenance/lessons/family-b.md` stays well under the 262,144-byte single-read ceiling after renumbering; basis: measured 106,476 bytes on disk.
- assume all five runtime twins are aliased symlinks into the primary checkout; basis: verified via `realpath` at authoring (`~/.ai-playbook/scripts/lessons_corpus.py`, `~/.ai-playbook/scripts/lessons.py`, `~/.agents/skills/learn/SKILL.md`, `~/.agents/skills/learn/step-1-extract.md`, `~/.agents/skills/learn/step-2-placement.md`).
- assume `scripts/test_learn_router_dispatch.py` pins only router contract sections and module headings; basis: inspected `EXPECTED_MODULE_HEADINGS` and `ROUTER_CONTRACT_SECTIONS`.
- assume `#641` is the sole collision or un-indexed body in the live corpus. Basis: full parity scan at `e73e48c37` found 637 indexed lessons and zero other skew.

Decision points requiring a grill: skew policy (`max(index, shards) + 1`, maintenance-selected, 2026-12-08, `Task 1-2`); live `#641` winner (keep `family-unclassified.md`, maintenance-selected, 2026-12-08, `Task 3`).

## Standing constraints

- Wrap every agent-initiated Python command in `scripts/py_guard.sh` and run repo-local scripts with plain `python3`.
- Follow Python testing and runtime rules in `projects/.ai-playbook/python_guidelines.md`.
- Keep net non-test harness line change across `scripts/lessons_corpus.py`, `scripts/lessons.py`, and `agents/skills/learn/` at zero or below (`cause_check.py lean-check`).
- Never edit aliased runtime twins before landing; verify them with `cmp` after landing.
- Keep `scripts/lessons_corpus.py` and `scripts/lessons.py` stdlib-only and preserve legacy single-file behavior.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: `next_lesson_number` and `append_lesson` derive `max(index, shards) + 1` in sharded mode and refuse explicit duplicates present in shards.
- Regression safety: `scripts/lessons.py selftest --all` (6/6 modules) and `scripts/test_learn_router_dispatch.py` pass without regressions.
- Harness leanness: `scripts/cause_check.py lean-check` passes with net non-test harness lines `<= 0` and zero edits outside declared surfaces.
- Corpus integrity: `scripts/lessons.py index docs/maintenance` exits 0 and `scripts/lessons.py read docs/maintenance` loads `#624`, `#641`, and the renumbered `family-b.md` lesson.

**Done when:**
- Focused tests (`scripts/test_lessons_corpus.py` and `scripts/test_learn_router_dispatch.py`) pass.
- `scripts/lessons.py selftest --all` passes 6/6 modules.
- `scripts/lessons.py index docs/maintenance`, `lessons.py read docs/maintenance --number 624`, and `--number 641` exit 0.
- The renumbered `family-b.md` lesson appears once in `development_lessons.md` and loads cleanly via `lessons.py read --family B`.
- Zero stale index-only or single-file numbering phrases remain across the five edited harness files.
- `scripts/cause_check.py lean-check`, `scripts/skill_text_budget.py --check`, `CHECK_NO_EM_DASH_ALL=1 scripts/check-no-em-dash.sh`, and `scripts/scan-public-hygiene.sh` pass.

**Ship when:**
- Post-landing `cmp` confirms all five aliased runtime twins match the landed repository copies (`[class: OPERATIONS_FOLLOW_UP]`; owner: landing closeout; closure: five zero-exit `cmp` checks).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/lessons_corpus.py` (Task 1): `next_lesson_number`, `append_lesson`, and private `_used_numbers` only. All other functions in this file are frozen; reject any review finding that touches them.
- `scripts/lessons.py` (Task 1): `_run_append` `--number` help string only. All other functions in this file are frozen; reject any review finding that touches them.

**Documentation and corpus:**
- `agents/skills/learn/SKILL.md` (Task 2): `When to Use` paragraph line 23 numbering, re-grep, and parallel-run retry clauses only. All other sections in this file are frozen; reject any review finding that touches them.
- `agents/skills/learn/step-2-placement.md` (Task 2): Step 2 item 4 only. All other sections in this file are frozen; reject any review finding that touches them.
- `agents/skills/learn/step-1-extract.md` (Task 2): Step 1.2 item 4 only. All other sections in this file are frozen; reject any review finding that touches them.
- `docs/maintenance/lessons/family-b.md` (Task 3): the un-indexed `## 641.` heading line only. All other lessons in this file are frozen; reject any review finding that touches them.
- `docs/maintenance/development_lessons.md` (Task 3): append the one index line for the renumbered `family-b.md` lesson only. All other lines in this file are frozen; reject any review finding that touches them.

**Tests:**
- `scripts/test_lessons_corpus.py` (Task 1) *(new)*
- `scripts/test_learn_router_dispatch.py` (review-only)

**Plan-related extension:** implementation and review may change unlisted files when causally related to this plan. A finding is in scope when it completes a task, fixes a regression, or aligns a changed contract. Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/lessons/family-unclassified.md`; keeps `#641` and `#642` unchanged.
- `scripts/lessons_index.py`; validator already catches duplicate headings and stays unchanged.
- `scripts/lessons_recall.py`, `scripts/lessons_adopt.py`, `scripts/lessons_migrate.py`; unaffected by numbering derivation.

## Validation Commands

Validation preamble (authoring-time baselines at HEAD `e73e48c37`, 2026-12-08):
- `scripts/lessons.py selftest --all`: PASS (6/6 modules).
- `scripts/lessons.py index docs/maintenance`: FAIL (`UL#641: duplicate`; expected RED until Task 3).
- `scripts/lessons.py read docs/maintenance --number 624`: FAIL (`lesson #641 appears in both family-b.md and family-unclassified.md`; expected RED until Task 3).
- `scripts/test_learn_router_dispatch.py`: PASS (8 passed).
- `scripts/skill_text_budget.py --check`: PASS (`0 ceiling breach(es)`, `SKILL.md` 12,275/19,368, `step-2-placement.md` 20,431/27,378, `step-1-extract.md` 42,870/52,900 bytes).
- `CHECK_NO_EM_DASH_ALL=1 scripts/check-no-em-dash.sh file` on all seven existing target files: PASS (0 hits).
- `scripts/check_sentence_length.py` baseline on `SKILL.md` (21 over 25), `step-2-placement.md` (25 over 25), and `step-1-extract.md` (92 over 25): FAIL. Per Rule 48, no whole-file exit-0 gate is pinned; Task 2 adds zero sentences over 25 words.
- All stale-phrase sweeps (`index [m]aximum`, `re-derives the same [n]umber from the index`, `maximum existing`, `corpus.s`) and all positive pins verified RED today on `e73e48c37`.

```bash
REPO="$(git rev-parse --show-toplevel)"
(
  cd "$REPO"

  # 1. Focused unit and router tests
  PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" \
    scripts/py_guard.sh python3 -m pytest \
    scripts/test_lessons_corpus.py scripts/test_learn_router_dispatch.py -q \
    || { echo "focused pytest failed" >&2; exit 1; }

  # 2. Lessons aggregate selftest (all 6 modules)
  scripts/py_guard.sh python3 scripts/lessons.py selftest --all \
    || { echo "lessons selftest failed" >&2; exit 1; }

  # 3. Live corpus integrity after #641 repair
  scripts/py_guard.sh python3 scripts/lessons.py index docs/maintenance \
    || { echo "lessons index failed" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/lessons.py read docs/maintenance --number 624 >/dev/null \
    || { echo "lessons read #624 failed" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/lessons.py read docs/maintenance --number 641 \
    | grep -qF "Exclude the Actor's Own State Record" \
    || { echo "lessons read #641 mismatch" >&2; exit 1; }
  IDX_COUNT="$(scripts/py_guard.sh python3 scripts/lessons.py read docs/maintenance --index \
    | grep -cF "A Guard Enforced by Statement Order Needs a Test That Pins the Order (family-b.md)")" \
    || { echo "lessons read --index failed" >&2; exit 1; }
  [ "$IDX_COUNT" -eq 1 ] \
    || { echo "expected 1 index line for renumbered family-b lesson, got $IDX_COUNT" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/lessons.py read docs/maintenance --family B \
    | grep -qF "A Guard Enforced by Statement Order Needs a Test That Pins the Order" \
    || { echo "renumbered family-b lesson missing from family B read" >&2; exit 1; }

  # 4. Stale wording sweep (bracket escape avoids self-match; set -e safe 3-way rc split)
  expect_no_phrase() {
    local pat="$1"
    shift
    local f rc
    for f in "$@"; do
      test -f "$f" || { echo "missing file: $f" >&2; exit 2; }
      rc=0
      grep -qiE "$pat" "$f" || rc=$?
      if [ "$rc" -eq 0 ]; then
        echo "forbidden phrase ($pat) still present in $f" >&2
        exit 1
      elif [ "$rc" -ne 1 ]; then
        echo "grep error ($rc) on $f" >&2
        exit 2
      fi
    done
  }
  expect_no_phrase "index [m]aximum" \
    scripts/lessons_corpus.py \
    scripts/lessons.py \
    agents/skills/learn/step-2-placement.md \
    agents/skills/learn/step-1-extract.md
  expect_no_phrase "re-derives the same [n]umber from the index" \
    agents/skills/learn/step-2-placement.md
  expect_no_phrase 'maximum existing `## [N]\.`' \
    agents/skills/learn/SKILL.md
  expect_no_phrase 'corpus.s `## [N]\.` headings' \
    agents/skills/learn/SKILL.md

  # 5. Dedicated positive-presence pins per edited instruction/CLI surface
  grep -qF "max across index and shards" scripts/lessons.py \
    || { echo "missing updated --number help in scripts/lessons.py" >&2; exit 1; }
  grep -qF "both the index and" agents/skills/learn/SKILL.md \
    || { echo "missing index-plus-shards rule in SKILL.md" >&2; exit 1; }
  grep -qF "both the index and" agents/skills/learn/step-2-placement.md \
    || { echo "missing index-plus-shards rule in step-2-placement.md" >&2; exit 1; }
  grep -qF "leaves the un-indexed body behind" agents/skills/learn/step-2-placement.md \
    || { echo "missing updated mid-write recovery note in step-2-placement.md" >&2; exit 1; }
  grep -qF "both the index and" agents/skills/learn/step-1-extract.md \
    || { echo "missing index-plus-shards rule in step-1-extract.md" >&2; exit 1; }

  # 6. Lean, text-budget, em-dash, and hygiene gates (merge-base matches land_squash.sh)
  BASE_SHA="$(git merge-base main HEAD)" \
    || { echo "merge-base main HEAD failed" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/cause_check.py lean-check \
    --repo . --base "$BASE_SHA" --head HEAD \
    --plan docs/history/plans/2026-12-08-sharded-lessons-unindexed-shard-causes-duplicate-number.md \
    || { echo "lean-check failed" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/skill_text_budget.py --check \
    || { echo "skill_text_budget failed" >&2; exit 1; }
  CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file \
    scripts/lessons_corpus.py \
    scripts/lessons.py \
    scripts/test_lessons_corpus.py \
    agents/skills/learn/SKILL.md \
    agents/skills/learn/step-2-placement.md \
    agents/skills/learn/step-1-extract.md \
    docs/maintenance/lessons/family-b.md \
    docs/maintenance/development_lessons.md \
    || { echo "em-dash check failed" >&2; exit 1; }
  bash scripts/scan-public-hygiene.sh \
    || { echo "public hygiene scan failed" >&2; exit 1; }
)
```

### Task 1: Derive sharded lesson numbers from both index and shards

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/lessons_corpus.py`
- `scripts/lessons.py`
- `scripts/test_lessons_corpus.py` *(new)*

Primary class anchors:
- `next_lesson_number` in `scripts/lessons_corpus.py`
- `append_lesson` in `scripts/lessons_corpus.py`
- `_run_append` in `scripts/lessons.py`

- [x] Add focused unit tests in `scripts/test_lessons_corpus.py` covering `next_lesson_number` and `append_lesson`. `[class: REPOSITORY_TEST]`
- [x] Witness un-indexed shard body: given index `#1..#5` and un-indexed shard `## 10.`, expects `next_lesson_number` returns `11`. `[class: REPOSITORY_TEST]`
- [x] Witness auto-numbered append under skew: given un-indexed `## 10.`, expects `append_lesson` assigns `#11`, keeps `## 10.`, and writes `#11:` to the index. `[class: REPOSITORY_TEST]`
- [x] Witness explicit duplicate refusal on shard bodies: given index `#1, #10` and un-indexed shard `## 5.`, expects `append_lesson(..., number=5)` raises `LessonsIndexError` matching `already exists` with zero disk writes. `[class: REPOSITORY_TEST]`
- [x] Witness empty and skew edges. Given empty sharded corpus expects `1`; dangling index `#9` over shard `#5` expects `10`; duplicate shard `## 6.` expects `7`. `[class: REPOSITORY_TEST]`
- [x] Witness path and layout edges. Given file path on skewed corpus (`#1..#5` plus shard `## 10.`) expects `11`; legacy expects single-file max plus one; mixed raises `LessonsIndexError`. `[class: REPOSITORY_TEST]`
- [x] Run → expect RED: un-indexed shard body, skewed file-path, and explicit shard-duplicate tests fail against index-only code, while legacy and empty tests pass. `[class: REPOSITORY_TEST]`
- [x] Add private `_used_numbers(root_dir)` in `scripts/lessons_corpus.py` returning `set(read_index(root_dir))` unioned with `iter_lessons(load_shard_stream(root_dir))` numbers when `_is_sharded(root_dir)` is true. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Update `next_lesson_number` to call `_used_numbers(resolve_root(root))`, and update `append_lesson` to compute `used = _used_numbers(root_dir)` once for both auto-numbering and explicit `number in used` checks. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Compress `next_lesson_number` docstring to 1 line and `append_lesson` docstring to 10 lines or fewer while keeping all contract facts. Ensure `scripts/lessons_corpus.py` ends with zero or negative net lines. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Update the `--number` help literal in `_run_append` (`scripts/lessons.py:168`) in place to `(default: max across index and shards + 1)` with zero net lines. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run → expect GREEN: `scripts/test_lessons_corpus.py` and `scripts/lessons.py selftest --all` pass; `scripts/lessons_corpus.py` plus `scripts/lessons.py` net lines `<= 0`. `[class: REPOSITORY_TEST]`
- [x] Commit: `fix: include shard headings in sharded lesson numbering` `[class: IMPLEMENTATION_REQUIRED]`

### Task 2: Align learn skill numbering instructions in place

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/learn/SKILL.md`
- `agents/skills/learn/step-2-placement.md`
- `agents/skills/learn/step-1-extract.md`

Primary class anchors:
- `## When to Use` in `agents/skills/learn/SKILL.md`
- `## Step 2: Placement Rules` in `agents/skills/learn/step-2-placement.md`
- `## Step 1: Extract Lessons` in `agents/skills/learn/step-1-extract.md`

- [x] Update `agents/skills/learn/SKILL.md` line 23 in place. Derive `#N` from both the index and `docs/maintenance/lessons/*.md`, re-grepping `#N:` index lines and `## N.` shard headings in sharded mode. Keep single-file `## N.` derivation for legacy mode. When a parallel run wins the index write after this shard body landed, renumber or remove that block instead of appending a second copy. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Update `agents/skills/learn/step-2-placement.md` Step 2 item 4 in place. Derive `#N` from the max across both the index and `docs/maintenance/lessons/*.md` in sharded mode. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Update the mid-write recovery note on that same line. State that a blind CLI retry allocates the next number and leaves the un-indexed body behind. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Update `agents/skills/learn/step-1-extract.md` Step 1.2 item 4 (line 56) in place to derive `#N` from the max across both the index and `docs/maintenance/lessons/*.md`. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Keep all three edits in place with zero or negative net lines and net bytes per file by trimming redundant words. Add zero sentences over 25 words and zero em-dashes. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run → expect GREEN: `scripts/test_learn_router_dispatch.py`, `scripts/skill_text_budget.py --check`, stale-phrase sweeps, positive-presence pins, and `CHECK_NO_EM_DASH_ALL=1 scripts/check-no-em-dash.sh` pass. `[class: REPOSITORY_TEST]`
- [x] Commit: `docs: align learn sharded lesson numbering with index and shards` `[class: IMPLEMENTATION_REQUIRED]`

### Task 3: Repair live #641 collision in the project corpus

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/maintenance/lessons/family-b.md`
- `docs/maintenance/development_lessons.md`

Primary class anchors:
- `## 641. A Guard Enforced by Statement Order Needs a Test That Pins the Order` in `docs/maintenance/lessons/family-b.md`
- `#641: Exclude the Actor's Own State Record from a Re-derivation Predicate That Authorizes the Actor's Terminal Action (family-unclassified.md)` in `docs/maintenance/development_lessons.md`

- [x] Derive the next free lesson number fresh from disk using `next_lesson_number("docs/maintenance")` (`644` at authoring time, or higher if peers landed lessons meanwhile). `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run `grep -rnF "A Guard Enforced by Statement Order" docs/maintenance/ agents/ scripts/` and confirm only `docs/maintenance/lessons/family-b.md` matches. Leave `docs/maintenance/lessons/family-unclassified.md` `#641` and its citation at line 1780 untouched. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Refresh the `learn` skill-gate marker per `agents/hooks/skill-gate/README.md`, then renumber `## 641. A Guard Enforced by Statement Order Needs a Test That Pins the Order` in `docs/maintenance/lessons/family-b.md` to `## <N>. A Guard Enforced by Statement Order Needs a Test That Pins the Order`. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Append `#<N>: A Guard Enforced by Statement Order Needs a Test That Pins the Order (family-b.md)` to `docs/maintenance/development_lessons.md`. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run → expect GREEN: execute the full `## Validation Commands` block and confirm exit 0 on every gate. `[class: REPOSITORY_TEST]`
- [x] Commit: `docs: renumber and index colliding family-b lesson #641` `[class: IMPLEMENTATION_REQUIRED]`

## Disposition of question file

- Resolution: lean; the plan declared no question file and carries no open ask.
- Question refs: none.
- Deciding commit: this archive commit.
