# Plan: Always show the recommended option and its reason in question files and answer output

Backlog origin: `docs/history/backlog/2026-12-02-question-recommendation-and-rationale-visibility.md`
Dispatch prompt: `docs/history/prompts/plan/2026-12-02-question-recommendation-and-rationale-visibility.md`
Surface: `agents/skills/root-cause/question-standard.md`, `agents/skills/answer/SKILL.md`, `scripts/cause_check.py`, `scripts/OUTCOME_CONTRACT.md`, `docs/history/questions/README.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md`
Driving force: efficiency
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-question-recommendation-and-rationale-visibility-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2.0h total, largest task 1.0h
Executed: yes (d88f90740)

## Terms

- **Answer presentation:** the Stage 1 chat reply produced by `agents/skills/answer/SKILL.md` when showing an open operator question.
- **Answer recording:** Stage 2 of `agents/skills/answer/SKILL.md`, which writes the operator reply into `answer:` (owned by a separate prompt entry and frozen in this plan).
- **Cause check helper:** the Python script `scripts/cause_check.py` that implements `seen`, `answered`, `held`, `lint-question`, `digest`, and `lean-check`.
- **Digest view:** the `scripts/cause_check.py digest` subcommand output that summarizes open questions, answered residue, and malformed question files.
- **Em-dash check:** the repository script `scripts/check-no-em-dash.sh` that rejects U+2014 em dashes in tracked files.
- **Gate delta:** the required `## Outcome` summary line stating net changes to checks, gates, or fields and their witness or approval.
- **Lint-question check:** the `scripts/cause_check.py lint-question` subcommand that validates a question file against the Question standard.
- **Machinery admission protocol:** the `AGENTS.md` rule requiring an external incident or answered operator question witness, warning-only first staging, promotion criteria, and a review date for new checks.
- **Memory guard:** the wrapper script `scripts/py_guard.sh` that caps agent-initiated Python process-group memory usage.
- **Outcome contract:** the script exit-code and stdout/stderr contract table in `scripts/OUTCOME_CONTRACT.md` (including `OUTCOME: pass` and `OUTCOME: fail` footer lines).
- **Plan lifecycle:** the closeout rules in `agents/skills/plans/plan-lifecycle.md` governing prompt retirement, backlog deletion, plan archiving, and Question-file closeout.
- **Public hygiene scan:** the repository script `scripts/scan-public-hygiene.sh` that rejects personal paths and sensitive strings.
- **Question standard:** the format specification in `agents/skills/root-cause/question-standard.md` governing operator question files.
- **Recommendation slot:** the two leading `Recommended:` and `Why:` lines placed at the top of `## Options`, immediately before the numbered option list.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking single-read ceiling (`100,000` bytes) and advisory per-file ratchet caps (`scripts/skill_text_budget_caps.json`).
- **Validation Commands:** the plan section containing executable commands that prove the plan's task obligations.

## Why

Operator question files and Answer presentation replies often omit or bury which option is recommended and why. When that happens, the operator must scan dense paragraphs or spend another turn asking for the recommendation. Making the Recommendation slot explicit across the Question standard, Answer presentation, and Lint-question check removes that friction.

## Gist & Examples

TLDR: Add a leading Recommendation slot to the Question standard, require a recommendation block in every Answer presentation, and add warning-only linting plus structured Digest view output in the Cause check helper, improving operator efficiency.

Before:
- An audit of 13 recent question files found 8 failures that all passed the Lint-question check with exit 0: 5 omitted any recommended label, 2 omitted the reason, and 1 buried `Recommended:` mid-paragraph (`docs/history/questions/2026-12-01-plans-router-enumeration-drift.md`).
- `agents/skills/root-cause/question-standard.md:49` asks only for prose ("The recommended option is first, with one sentence that says why").
- `agents/skills/answer/SKILL.md:20-24` echoes the question file with no required recommendation-and-why chat block.
- `scripts/cause_check.py` `lint-question` emits zero diagnostics when a file omits or buries the recommendation or reason, and `digest` prints the truncated first option line.

After:
- `agents/skills/root-cause/question-standard.md` requires two leading lines (`Recommended:` and `Why:`) at the top of `## Options` above the numbered options, and `docs/history/questions/README.md` demonstrates that format in its worked example.
- `agents/skills/answer/SKILL.md` Stage 1 requires an explicit `Recommended:` and `Why:` block in chat beside the dictionary and full question file, replacing the superseded recommendation tail on line 23 and applying even to older pre-format question files.
- `scripts/cause_check.py` adds one shared recommendation parser, emits warning-only `lint-question: warning:` diagnostics (exit 0) for missing, empty, misordered, or buried recommendation/reason lines while preserving archived files, and prints structured `recommended:` and `why:` lines in `digest` with fallback to the first option line for older files.

Edge cases:
- Older or archived question files without leading `Recommended:` and `Why:` lines stay valid (`lint-question` exits 0 with warnings only; `digest` falls back to the first option line, preserving `(none)` when no options exist, without printing an empty `why:`).
- A buried `Recommended:` inside an option paragraph (plain mid-line `... Recommended: ...` or bolded `1. **Recommended:** ...`) triggers a distinct buried-label warning when no valid leading `Recommended:` precedes the first option line.
- Identifiers inside leading `Recommended:` or `Why:` lines remain blocked (exit 1) by the existing `## Options` identifier check.
- Presenting an older pre-format question file in Answer presentation still requires the explicit `Recommended:` and `Why:` block in chat (stating plainly if the file omitted one).

## Outcome

Every new operator question file and every Answer presentation clearly states which option is recommended and why.

- Authors follow one unambiguous leading `Recommended:` and `Why:` slot at the top of `## Options`, shown in the worked example and checked automatically with warning-only diagnostics on authoring.
- Every Answer presentation shows a dedicated recommendation-and-why callout alongside the dictionary and full question file, even for older files written before the new format.
- The Digest view shows the structured recommendation and reason for new open questions while keeping backward-compatible first-option fallback for older files.

Gate delta: adds warning-only `lint-question: warning:` checks (exit 0, no new blocker) in `scripts/cause_check.py`, updates the `cause_check.py` row in `scripts/OUTCOME_CONTRACT.md:54`, and requires a recommendation block in Answer presentation (`agents/skills/answer/SKILL.md:20-24`, replacing the superseded recommendation clause on line 23 in place); net growth is operator-approved under the Machinery admission protocol by `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md` (promotion to exit 1 after one true catch on a newly authored file; review date `2027-03-02`).

## Assumptions

- **Shape choice (leading lines over a seventh section):** placing `Recommended:` and `Why:` directly under `## Options` before the numbered options is cleaner than adding a `## Recommendation` section after `## Options`. A seventh section would either break archived files in the required six-section check (`scripts/cause_check.py:59`) or split the standard from the enforced section list, separate the recommendation from option 1, and duplicate identifier checks. Leading lines keep the six-section schema intact, keep option-count checks (`2` to `3` options) intact because the option matcher reads only numbered or bulleted lines, inherit the `## Options` identifier-free check automatically, and give the Lint-question check and Digest view one shared parser.
- **Admission metadata (`AGENTS.md` Machinery admission protocol):** witness is `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md` (operator answer recorded 2026-12-02); expected catch frequency is every newly authored question file and every Answer presentation turn; false-positive cost is bounded by warning-only first staging (`lint-question: warning:`, exit 0) with narrow line-anchored syntax before option 1; promotion to exit 1 happens after one true catch on a newly authored file; review date is `2027-03-02`. Net growth is operator-approved via that answered question file.
- **Pointer and contract audit (HEAD `cfc5e92e9`):** `agents/skills/root-cause/SKILL.md` delegates format and linting to `agents/skills/root-cause/question-standard.md` without duplicating `## Options` layout, so it stays unchanged. `docs/history/questions/README.md` worked example (lines 35-38) updates to match the new slot, and `scripts/OUTCOME_CONTRACT.md:54` updates to document warning-only exit-0 lines from `lint-question`.
- **Overlap and Skill-text budget baseline (HEAD `cfc5e92e9`):** open plans at `cfc5e92e9` (`docs/history/plans/2026-12-02-duties-core-carveout-locator-retarget.md`, `docs/history/plans/2026-12-02-investigate-session-scope.md`, `docs/history/plans/2026-12-02-plan-review-boundary-evidence.md`, `docs/history/plans/2026-12-02-run-setup-done-checkbox-readback-base-resolution.md`) have zero overlap with these files. Answer recording (`agents/skills/answer/SKILL.md:26-32`) and `agents/skills/root-cause/question-standard.md:29-38` are owned by `docs/history/prompts/plan/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` and stay untouched here. Skill-text budget baselines (blocking single-read ceiling `100,000` bytes; advisory ratchet caps in `scripts/skill_text_budget_caps.json`): `agents/skills/root-cause/question-standard.md` is 67 lines / 4,091 bytes (advisory cap 11,027 bytes); `agents/skills/answer/SKILL.md` is 54 lines / 4,630 bytes (advisory cap 12,658 bytes).

Decision points requiring a grill: none remain.

## Standing constraints

- Warning-only first: the new Lint-question check recommendation and reason diagnostics must print `lint-question: warning: ...` to stdout and exit 0 (`OUTCOME: pass` per the Outcome contract) when no existing hard error fails, preserving archived question files without rewriting history.
- Single-parse linter preserving backward compatibility: parse each question file once in `scripts/cause_check.py` to collect both hard errors and warnings, while keeping the existing hard-error text-lint helper returning hard errors (`list[str]`) only so direct Python callers see no breaking change.
- Wrap every agent-initiated Python process and test suite run in the Memory guard (`scripts/py_guard.sh`), using the test virtual environment `PATH` for `pytest` per `AGENTS.md`.
- Freeze Answer recording (`agents/skills/answer/SKILL.md` lines 26-32), `agents/skills/root-cause/question-standard.md` lines 29-38, and archived files under `docs/history/questions/answered/`.
- Keep newly written prose sentences in `agents/skills/root-cause/question-standard.md`, `agents/skills/answer/SKILL.md`, and `docs/history/questions/README.md` at 20 words or fewer, with zero em dashes (verified with the Em-dash check across Markdown and Python files) and a clean Public hygiene scan.

## Evaluation Criteria

**Quality dimensions:**
- Question standard clarity: `agents/skills/root-cause/question-standard.md` defines the leading Recommendation slot (`Recommended:` and `Why:` before the numbered options), documents the warning-only Lint-question check, keeps the manual recommended-option-first reminder accurate, and `docs/history/questions/README.md` shows the same format in its worked example.
- Answer presentation visibility: `agents/skills/answer/SKILL.md` Stage 1 requires an explicit `Recommended:` and `Why:` block beside the dictionary and full question file, replacing the superseded recommendation clause on line 23 in place and covering older pre-format question files.
- Helper accuracy and backward compatibility: `scripts/cause_check.py` parses leading `Recommended:` and `Why:` lines and post-option buried labels via one shared helper, warns without failing on missing, empty, misordered, or buried labels, rejects identifiers inside the leading lines, displays `recommended:` plus `why:` in the Digest view with first-option fallback (preserving `(none)` when empty), and keeps `scripts/OUTCOME_CONTRACT.md:54` aligned.
- Test and policy hygiene: all existing and new tests in `scripts/test_cause_check.py` pass under the Memory guard, the Skill-text budget passes, the Em-dash check passes across all edited Markdown and Python files, and the Public hygiene scan passes with pinned repository root.

**Done when:**
- Tasks 1, 2, and 3 are implemented with every changed file inside Review Scope.
- Every command in Validation Commands exits 0 on the post-edit tree.

**Ship when:**
- No external release gate applies; evidence owner: execution run validation log; closure condition: landed commit on `main` with all Done-when checks passing and Plan lifecycle closeout complete (the dispatch prompt entry retires when the newly authored plan lands; execution archive deletes the origin backlog row, prunes `for:`, appends `## Disposition of question file`, and moves `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md` to `docs/history/questions/answered/` because it approves machinery).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/root-cause/question-standard.md` (Task 1)
- `docs/history/questions/README.md` (Task 1)
- `agents/skills/answer/SKILL.md` (Task 2; Stage 1 lines 16-25 only; Stage 2 is out of scope)
- `scripts/cause_check.py` (Task 3)
- `scripts/OUTCOME_CONTRACT.md` (Task 3; line 54 `cause_check.py` row only)

**Tests:**
- `scripts/test_cause_check.py` (Task 3)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/answer/SKILL.md` Stage 2 (lines 26-32) and `agents/skills/root-cause/question-standard.md` lines 29-38; owned by sibling prompt `docs/history/prompts/plan/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md`.
- `agents/skills/root-cause/SKILL.md`; verified on disk to delegate format and `lint-question` cleanly without contradiction.
- Historical files under `docs/history/questions/answered/`; preserved unchanged without rewriting history.
- `docs/history/backlog/2026-12-02-question-recommendation-and-rationale-visibility.md`, `docs/history/prompts/plan/2026-12-02-question-recommendation-and-rationale-visibility.md`, and `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md`; handled by Plan lifecycle riders and Question-file closeout, not task edits.

## Validation Commands

Authoring-time mechanical baseline (HEAD `cfc5e92e9`, 2026-12-02):
- Baseline `scripts/test_cause_check.py`: 74 passed, 11 subtests passed.
- Baseline RED check: F1a, F1b (leading `Recommended:`/`Why:` slot in `question-standard.md` `## Question standard`), F2a, F2b (`README.md` worked example), F3a, F3b, F3c (`answer/SKILL.md` Stage 1), F4a (`lint-question: warning:` in `cause_check.py`), and F4b (`warning` in `OUTCOME_CONTRACT.md` `cause_check.py` row) all fail pre-edit (exit 1).
- Baseline checks on this plan file: `bash scripts/check-no-em-dash.sh added-lines --base cfc5e92e9`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-02-question-recommendation-and-rationale-visibility.md` all pass.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
QS="agents/skills/root-cause/question-standard.md"
ANS="agents/skills/answer/SKILL.md"
QREADME="docs/history/questions/README.md"
OC="scripts/OUTCOME_CONTRACT.md"
CC="scripts/cause_check.py"
TC="scripts/test_cause_check.py"
BASE="$(git merge-base main HEAD 2>/dev/null || git merge-base origin/main HEAD)"

# 1. Task 1: Question standard defines leading Recommended:/Why: slot in ## Question standard, and README worked example matches.
QSTD="$(awk '/^## Question standard/ { in_s=1 } in_s { print }' "$QS")"
test "$(printf '%s\n' "$QSTD" | grep -oF 'Recommended:' | wc -l)" -ge 1 || { echo 'F1a question-standard missing Recommended: slot'; exit 1; }
test "$(printf '%s\n' "$QSTD" | grep -oF 'Why:' | wc -l)" -ge 1 || { echo 'F1b question-standard missing Why: slot'; exit 1; }
test "$(grep -oF 'Recommended:' "$QREADME" | wc -l)" -ge 1 || { echo 'F2a README worked example missing Recommended: line'; exit 1; }
test "$(grep -oF 'Why:' "$QREADME" | wc -l)" -ge 1 || { echo 'F2b README worked example missing Why: line'; exit 1; }

# 2. Task 2: answer Stage 1 requires a Recommended:/Why: block including for older pre-format question files.
STAGE1="$(awk '/^## Stage 1:/ { in_s=1 } /^## Stage 2:/ { in_s=0 } in_s { print }' "$ANS")"
test "$(printf '%s\n' "$STAGE1" | grep -oF 'Recommended:' | wc -l)" -ge 1 || { echo 'F3a answer Stage 1 missing Recommended: block requirement'; exit 1; }
test "$(printf '%s\n' "$STAGE1" | grep -oF 'Why:' | wc -l)" -ge 1 || { echo 'F3b answer Stage 1 missing Why: block requirement'; exit 1; }
test "$(printf '%s\n' "$STAGE1" | grep -oiF 'older' | wc -l)" -ge 1 || { echo 'F3c answer Stage 1 missing older-file requirement'; exit 1; }

# 3. Task 3: cause_check.py emits warning-only prefix, OUTCOME_CONTRACT.md row documents warning-only lines, and test suite passes.
test "$(grep -oF 'lint-question: warning:' "$CC" | wc -l)" -ge 1 || { echo 'F4a cause_check.py missing warning prefix'; exit 1; }
CC_ROW="$(grep -F '| `cause_check.py` |' "$OC")"
test "$(printf '%s\n' "$CC_ROW" | grep -oiF 'warning' | wc -l)" -ge 1 || { echo 'F4b OUTCOME_CONTRACT.md cause_check row missing warning note'; exit 1; }
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest "$TC" -q || { echo 'F5 test_cause_check.py failed'; exit 1; }

# 4a. Behavioral probe: README worked example passes lint-question with exit 0, empty stderr, and zero warnings.
bash scripts/py_guard.sh python3 - "$QREADME" "$CC" <<'PY' || { echo 'F6a README worked example lint warning check failed'; exit 1; }
import pathlib, subprocess, sys, tempfile
readme = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
fence = chr(96) * 3
fenced = readme.split(fence + "markdown\n", 1)[1].split("\n" + fence, 1)[0] + "\n"
with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as tf:
    tf.write(fenced)
    tmp = tf.name
try:
    proc = subprocess.run([sys.executable, sys.argv[2], "lint-question", tmp], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert proc.stderr == "", proc.stderr
    assert "warning:" not in proc.stdout, proc.stdout
    assert proc.stdout.strip().splitlines()[-1] == "OUTCOME: pass", proc.stdout
finally:
    pathlib.Path(tmp).unlink(missing_ok=True)
PY

# 4b. Isolation probe: Stage 2 of answer/SKILL.md, lines 29-38 block of question-standard.md, and docs/history/questions/answered/ are unchanged relative to BASE.
bash scripts/py_guard.sh python3 - "$BASE" "$ANS" "$QS" <<'PY' || { echo 'F6b frozen sibling regions drifted'; exit 1; }
import pathlib, subprocess, sys
base, ans_path, qs_path = sys.argv[1], sys.argv[2], sys.argv[3]
def git_show(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)
def slice_between(text, start_marker, end_marker):
    s = text.index(start_marker)
    e = text.index(end_marker, s)
    return text[s:e]
ans_cur = pathlib.Path(ans_path).read_text(encoding="utf-8")
ans_base = git_show(base, ans_path)
assert slice_between(ans_cur, "## Stage 2:", "## Stage 3:") == slice_between(ans_base, "## Stage 2:", "## Stage 3:"), "answer Stage 2 modified"
qs_cur = pathlib.Path(qs_path).read_text(encoding="utf-8")
qs_base = git_show(base, qs_path)
assert slice_between(qs_cur, "**Answered**", "## Question standard") == slice_between(qs_base, "**Answered**", "## Question standard"), "question-standard Answered block modified"
answered_diff = subprocess.check_output(["git", "diff", base, "--", "docs/history/questions/answered"], text=True)
assert answered_diff == "", "docs/history/questions/answered/ modified:\n" + answered_diff
PY

# 5. Text policy, budget, and hygiene gates (em-dash scans all files including Python; repo root pinned on hygiene).
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file "$QS" "$ANS" "$QREADME" "$OC" "$CC" "$TC" || { echo 'F7 em dash found'; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'F8 skill-text budget failed'; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files "$QS" "$ANS" "$QREADME" "$OC" "$CC" "$TC" || { echo 'F9 public hygiene failed'; exit 1; }
```

### Task 1: Define the leading Recommendation slot in the Question standard and worked example

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/root-cause/question-standard.md`
- `docs/history/questions/README.md`

Specifications:
- In `agents/skills/root-cause/question-standard.md`:
  - Update item 2 (`## Options`, lines 47-49) to require two leading lines directly under `## Options`, before the numbered options:
    - `Recommended: <option choice>` naming the recommended option.
    - `Why: <one plain sentence>` stating the reason for that recommendation.
    - Keep two or three numbered options below those lines, with the recommended option first and each option stating what happens plus its cost or risk.
  - Update the `lint-question` paragraph (lines 62-66): note concisely that `lint-question` also warns (warning-only, exit 0) when leading `Recommended:` or `Why:` lines are missing, empty, out of order, or buried inside an option, so older archived files stay valid. Keep admission metadata (promotion rule and review date `2027-03-02`) in the plan and commit per `AGENTS.md`, not inside operative skill text. Keep the manual check accurate: "Check the wording and confirm the recommended option is first yourself."
  - Leave lines 29-38 (`**Answered**` through `An unattended run never fills`) untouched.
  - Keep every edited or added sentence at 20 words or fewer, with zero em dashes.
- In `docs/history/questions/README.md`:
  - Update the `## Worked example` `## Options` block (lines 35-38) to open with leading `Recommended:` and `Why:` lines above numbered options 1 and 2 (keeping wording plain and identifier-free).

- [x] Run -> expect RED: verify F1a, F1b, F2a, and F2b in Validation Commands fail on the pre-edit tree [class: REPOSITORY_TEST]
- [x] Update `agents/skills/root-cause/question-standard.md` (`## Options` and `lint-question` paragraph) and `docs/history/questions/README.md` (`## Worked example`) per the specifications above [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (format and Task-1 worked example): given the updated `agents/skills/root-cause/question-standard.md` and `docs/history/questions/README.md`, expects `## Options` to specify leading `Recommended:` and `Why:` lines before the numbered options, keep the manual recommended-option-first check accurate, and pass current hard-error `lint-question` on the updated README worked example (zero-warning verification executes in Task 3 via F6a and `test_readme_worked_example_passes`) [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: verify F1a, F1b, F2a, F2b, and `F6b` (frozen `question-standard.md` block) pass on the Task 1 tree [class: REPOSITORY_TEST]
- [x] Commit: `root-cause: require leading Recommended and Why lines in question standard` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Require an explicit recommendation-and-why block in `answer` Stage 1

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/answer/SKILL.md`

Specifications:
- Update Stage 1 (`agents/skills/answer/SKILL.md:20-24`) so every chat presentation includes a visible `Recommended:` and `Why:` block beside the dictionary and full question file, before asking the operator for a choice.
- Replace the superseded recommendation clause on line 23 (`place the recommended option first, and state one reason for the recommendation`) in place so operative text stays lean (keeping the cost or risk rule on every option).
- Explicitly require that `Recommended:` and `Why:` chat block even when presenting an older question file written before the new format: read the recommendation and reason from the file when present, or state plainly that the file omitted them rather than letting the omission pass silently.
- Preserve Stage 1's existing dictionary-first, full-file presentation, ASD-STE100 rule, and one-question-at-a-time rules. Leave Stage 2 (`agents/skills/answer/SKILL.md:26-32`) untouched.
- Keep every edited or added sentence at 20 words or fewer, with zero em dashes.

- [x] Run -> expect RED: verify F3a, F3b, and F3c in Validation Commands fail on the pre-edit tree [class: REPOSITORY_TEST]
- [x] Update Stage 1 in `agents/skills/answer/SKILL.md` per the specifications above without modifying Stage 2 [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (new and legacy presentation): given `agents/skills/answer/SKILL.md` Stage 1, expects explicit instructions to show a `Recommended:` and `Why:` block beside the dictionary and full question file, replacing the superseded line-23 clause in place and covering older pre-format question files while leaving Stage 2 unchanged [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: verify F3a, F3b, F3c, and `F6b` (Stage 2 untouched) pass on the Task 2 tree [class: REPOSITORY_TEST]
- [x] Commit: `answer: require recommendation and reason block in Stage 1 presentation` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Add warning-only recommendation linting, structured digest output, and outcome contract note

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/cause_check.py`
- `scripts/OUTCOME_CONTRACT.md`
- `scripts/test_cause_check.py`

Specifications:
- In `scripts/cause_check.py`:
  - Add a shared pure helper `_recommendation(option_lines)` that splits `option_lines` at `first_opt` (index of the first line matching `^(\d+[.)]|[-*])\s+\S`, or `len(option_lines)` when no option line exists):
    - In `option_lines[:first_opt]`: detect line-anchored `Recommended:` (`^Recommended:(.*)$`) and `Why:` (`^Why:(.*)$`) lines, recording whether each line was seen, its line index, and its stripped non-empty value (empty or whitespace-only after `:` yields an empty value).
    - In `option_lines[first_opt:]`: scan for buried `Recommended:` labels with an inline/bold-aware pattern (such as `re.search(r"\bRecommended\*{0,2}:", ln)`) so both mid-paragraph `... Recommended: ...` and bolded `1. **Recommended:** ...` are detected.
  - Implement a single-parse helper `_lint_question(text: str) -> tuple[list[str], list[str]]` returning `(problems, warnings)` in one `_body`/`_sections` pass:
    - Keeps all existing hard-error checks in `problems` unchanged.
    - Keep `lint_question_text(text: str) -> list[str]` as a thin wrapper returning `_lint_question(text)[0]` so any direct Python caller receives only hard errors.
    - When `## Options` is present, runs `_recommendation(by_name["Options"])` to append warning strings to `warnings`:
      - Missing leading `Recommended:` line -> distinct warning noting `buried inside options` when the post-option scan matched a buried label, otherwise plain missing leading `Recommended:` warning.
      - Empty or whitespace-only `Recommended:` value -> warning that `Recommended:` is empty.
      - Missing leading `Why:` line -> warning that leading `Why:` line is missing.
      - Empty or whitespace-only `Why:` value -> warning that `Why:` is empty.
      - Leading `Why:` line appearing before leading `Recommended:` line -> warning that `Recommended:` must precede `Why:` before options.
    - When `## Options` is absent, appends no recommendation warnings (the existing missing-section hard error already reports it).
  - Update `cmd_lint_question(args)` to call `_lint_question(text)`, print `lint-question: %s` for each problem, print `lint-question: warning: %s` for each warning, and return `1 if problems else 0` (so warnings alone exit 0 with `OUTCOME: pass`, while any hard error combined with warnings prints both and exits 1 with `OUTCOME: fail`).
  - Update `cmd_digest(args)` (`scripts/cause_check.py:438-447`) to call `_recommendation(by_name.get("Options", []))`:
    - When a non-empty leading `Recommended:` value is present, print `  recommended: %s` (truncated at 200 chars), and when a non-empty leading `Why:` value is also present, print `  why: %s` (truncated at 200 chars).
    - When no non-empty leading `Recommended:` value is present (older files or an empty `Recommended:` line), fall back to the existing `  recommended: %s` line built from `options[0]` (preserving `if options else "(none)"`) without printing `why:`.
  - Update the top-of-file docstring for `lint-question` and `digest` to document warning-only recommendation diagnostics and structured digest output.
- In `scripts/OUTCOME_CONTRACT.md`:
  - Update line 54 (`cause_check.py` row) to note that `lint-question` prints `lint-question: warning:` lines on exit 0 for warning-only recommendation/reason checks while still exiting 1 on hard Question standard rule failures.
- In `scripts/test_cause_check.py`:
  - Add unit and CLI tests covering:
    1. Valid new-format file with leading `Recommended:` and `Why:` exits 0 (`OUTCOME: pass`), empty stderr, and zero `warning:` lines.
    2. Missing leading `Recommended:` line emits missing-label `lint-question: warning:` and exits 0 (`OUTCOME: pass`).
    3. Missing leading `Why:` line emits missing-reason `lint-question: warning:` and exits 0 (`OUTCOME: pass`).
    4. Buried `Recommended:` inside option text (tested on both mid-paragraph `... Recommended: ...` and bolded `1. **Recommended:** ...`) emits the distinct buried-label warning substring (different from Test 2's plain missing warning) and exits 0 (`OUTCOME: pass`).
    5. Empty `Recommended:`, whitespace-only `Why:`, and `Why:` before `Recommended:` each emit their distinct warning substring and exit 0 (`OUTCOME: pass`).
    6. Identifier inside leading `Recommended:` or `Why:` fails with exit 1 (`OUTCOME: fail`).
    7. Combined hard error + missing recommendation slot emits both `lint-question:` and `lint-question: warning:` lines and exits 1 (`OUTCOME: fail`); a file missing `## Options` emits no spurious `lint-question: warning:` lines.
    8. Direct Python call to `cause_check.lint_question_text(legacy_text)` returns `[]` while `cause_check._lint_question(legacy_text)` returns `([], warnings)` with non-empty warnings.
    9. `test_readme_worked_example_passes` asserts exit 0, empty stderr, and zero `warning:` lines.
    10. `DigestTests` verifies: (a) structured `recommended:` and `why:` output for new-format open questions; (b) `Recommended:` without `Why:` prints `recommended:` and omits `why:`; (c) `Why:` without `Recommended:` and empty `Recommended:` both fall back to `options[0]` (preserving `(none)` when empty) without printing `why:`; (d) values over 200 chars truncate to 200 chars; (e) legacy pre-format fallback stays green.

- [x] Run -> expect RED: add failing tests in `scripts/test_cause_check.py` and run `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q` to confirm they fail before editing `scripts/cause_check.py` [class: REPOSITORY_TEST]
- [x] Implement `_recommendation`, `_lint_question`, thin `lint_question_text`, `cmd_lint_question` warning output, `cmd_digest` structured parsing, and `scripts/OUTCOME_CONTRACT.md:54` update [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (linter warning-only, buried-label discrimination, and digest parsing): given valid new-format, missing-label, missing-reason, mid-line/bold buried-label, empty/whitespace/misordered, identifier-bearing, combined-error, missing-Options, and legacy question files, expects `lint-question` to exit 0 with zero warnings on valid new-format files, exit 0 with distinct `lint-question: warning:` messages on incomplete or buried files, exit 1 on identifiers or combined hard errors, and `digest` to display `recommended:` plus `why:` (truncated at 200 chars) for structured files while falling back to `options[0]`/`(none)` without `why:` when leading `Recommended:` is absent or empty [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the full Validation Commands block (F1a through F9) and confirm every check exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `cause-check: warn on missing recommendation slot and show reason in digest` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-question-recommendation-and-rationale-visibility.md`: deleted in the 2026-12-02 archive commit after `agents/skills/root-cause/question-standard.md`, `docs/history/questions/README.md`, `agents/skills/answer/SKILL.md` Stage 1, `scripts/cause_check.py`, `scripts/OUTCOME_CONTRACT.md:54`, and `scripts/test_cause_check.py` landed the leading Recommendation slot, Stage 1 recommendation block, warning-only `lint-question` diagnostics, and structured `digest` output.

## Disposition of question file

- Resolution: `Resolution: operator`
- Operator answer (verbatim): `"we should really always have in the question (and in the answer output) which option is recommended and why. Create corresponding backlog and investigate it"`
- Deciding commit: `85ffb417a`
- Disposal: pruned `for:` to `[]` and moved `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md` to `docs/history/questions/answered/2026-12-02-question-recommendation-and-rationale-visibility.md` in the 2026-12-02 archive commit (keep arm: approves warning-only linter check and Stage 1 recommendation block under the Machinery admission protocol; promotion to exit 1 after one true catch on a newly authored file; review date `2027-03-02`).

