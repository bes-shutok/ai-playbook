# Plan: Bind chat replies and maintenance reports to the plain-English word rule

Backlog origin: `docs/history/backlog/2026-11-28-chat-reply-word-rule.md`, `docs/history/backlog/2026-11-28-maintenance-report-word-rule.md`
Surface: `docs/AGENTS.md`, `agents/skills/maintenance/SKILL.md`
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: `docs/AGENTS.md:68`, `agents/skills/maintenance/SKILL.md:20`, `docs/maintenance/clear-technical-english-analysis-2026-11-28.md:55`, `docs/maintenance/clear-technical-english-analysis-2026-11-28.md:63`
Lean claim: no machinery; harness non-test lines <= 0
Driving force: simplicity
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-chat-reply-and-maintenance-report-word-rules-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (99190541fc6e422d69d329ef89f0c6f8a28a34ba)

## Terms

- **ASD-STE100 Issue 9:** The Simplified Technical English standard cited by `docs/AGENTS.md` under `Clear technical English`.
- **Chat reply:** A prose response shown to the user in chat outside the plans chat buffer.
- **Clear technical English:** The hard rule on line 68 of `docs/AGENTS.md` that sets plain-English writing rules.
- **Dictionary before any special word:** A short list or inline definition of specialized terms shown before using them in prose.
- **Em-dash check:** The repository script `scripts/check-no-em-dash.sh` that rejects U+2014 em dashes.
- **Gate delta:** The required `## Outcome` summary line stating net changes to checks, gates, or fields.
- **Lean check:** `scripts/cause_check.py lean-check`, which proves zero new harness files and net non-test lines at or below zero.
- **Maintenance report:** A readiness, pre-review, final, or closeout summary emitted under `agents/skills/maintenance/SKILL.md`.
- **Memory guard:** The wrapper script `scripts/py_guard.sh` that caps Python process-group memory usage.
- **Public hygiene scan:** The repository script `scripts/scan-public-hygiene.sh` that rejects personal paths and sensitive strings.
- **Skill-text budget:** The byte-budget check `scripts/skill_text_budget.py` enforcing the `100,000`-byte ceiling and advisory per-file caps.
- **Word rule:** The plain-words-first rule plus a short dictionary before any special word from `docs/maintenance/clear-technical-english-analysis-2026-11-28.md`.

## Why

Part 2 of `docs/maintenance/clear-technical-english-analysis-2026-11-28.md` marked chat replies (row 1) and maintenance reports (row 9) as unbound places. `docs/AGENTS.md:68` names user responses under the standing hard rule but states no plain-words-first or dictionary rule for chat replies. `agents/skills/maintenance/SKILL.md:20` sets maintenance report content (title, gist, budget) without binding report words. Tightening both lines in place closes the last two open word-rule backlog rows while shrinking both files.

## Gist & Examples

TLDR: Bind chat replies in `docs/AGENTS.md:68` and maintenance reports in `agents/skills/maintenance/SKILL.md:20` to the word rule, advancing simplicity.

Before:
- `docs/AGENTS.md:68` (1,097 bytes) names user responses under ASD-STE100. It omits plain words first and a dictionary for chat replies.
- `agents/skills/maintenance/SKILL.md:20` (537 bytes) defines report content (title, five-line gist, execution budget). It states no word rule.

After:
- `docs/AGENTS.md:68` (974 bytes, -123 bytes) adds: `For chat replies, use plain words first and give a dictionary before any special word.` Every sentence stays at or below 20 words.
- `agents/skills/maintenance/SKILL.md:20` (514 bytes, -23 bytes) adds: `Use plain words first and a dictionary before any special word (docs/AGENTS.md, Clear technical English).` Every sentence stays at or below 20 words.

Edge cases:
- Code, commands, identifiers, schemas, API names, proper names, exact quotations, user text, and non-English text stay unchanged.
- Maintenance reports remain advisory only and never block a lane or stop the loop (`directive D-17`).
- No script checks chat replies because chat is not a stored file (`clear-technical-english-analysis-2026-11-28.md` row 1).

## Outcome

Chat replies and maintenance reports both carry an explicit word rule in their loaded instructions. Both files shrink with 0 net lines and 146 fewer total bytes.

- `docs/AGENTS.md:68` binds chat replies inside `Clear technical English`. Existing exemptions and technical-meaning rules stay intact.
- `agents/skills/maintenance/SKILL.md:20` binds maintenance reports inside `Authoring plan gist reports`. It points to `docs/AGENTS.md` (`Clear technical English`).
- Both origin backlog rows close when execution archives this plan.

Gate delta: none. Zero new gates, scripts, validators, locks, ledgers, receipts, or fields are added. Net delta is 0 lines and -146 bytes across `docs/AGENTS.md` and `agents/skills/maintenance/SKILL.md`.

## Assumptions

- **Source verification (`147d46281`, 2026-12-03):** `docs/AGENTS.md:68` (`21,022` bytes total; line 68 = `1,097` bytes) exists verbatim on disk. `agents/skills/maintenance/SKILL.md:20` (`35,456` bytes total; line 20 = `537` bytes; cap `44,178` bytes) also exists verbatim.
- **Pin sweep (`147d46281`):** `rg` across `scripts/` confirms no test pins removed wording on `docs/AGENTS.md:68` or `agents/skills/maintenance/SKILL.md:20`. `scripts/test_plain_english_rule_lines.py` checks only `phase-1-requirements.md`, `plan-format.md`, `documentation.md`, and `how-to-write-skills/SKILL.md`.
- **Single-home choice for row 1:** `docs/AGENTS.md:68` loads in every session. `agents/skills/how-to-write-skills/SKILL.md` loads only during skill authoring.
- **Open-plan and branch overlap (`147d46281`):** Zero open plans and zero peer branches edit `docs/AGENTS.md` or `agents/skills/maintenance/SKILL.md`.

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only `docs/AGENTS.md` line 68 and `agents/skills/maintenance/SKILL.md` line 20. Leave every other line and non-docs file untouched.
- Keep net harness non-test lines `<= 0` (`scripts/cause_check.py lean-check` exits 0). Shrink both files strictly below baseline (`< 21,022` B and `< 35,456` B).
- Keep every sentence on both edited lines at or below 20 words per `scripts/check_sentence_length.py`.
- Pass `check-no-em-dash.sh`, `skill_text_budget.py --check`, and `scan-public-hygiene.sh`. Pass `test_plain_english_rule_lines.py` and `test_maintenance_d17_continuation_scenarios.py` under `scripts/py_guard.sh`.

## Evaluation Criteria

**Quality dimensions:**
- **Correctness:** `docs/AGENTS.md:68` binds chat replies to the word rule while keeping ASD-STE100 Issue 9 and all exemptions. `agents/skills/maintenance/SKILL.md:20` binds maintenance reports to the word rule and points to `docs/AGENTS.md`. Title, five-line gist, budget, machinery note, and D-17 advisory text stay intact.
- **Readability and anti-growth:** Every sentence on both edited lines measures `<= 20` words via `check_sentence_length.sentence_lengths()`. Both files shrink below baseline (`-123` B and `-23` B), and `cause_check.py lean-check` exits 0.
- **Hygiene and non-regression:** Zero em dashes, passing public hygiene scan, passing skill-text budget check, and passing focused test suites.

**Done when:**
- All Task 1 checkboxes are `[x]`. `F0` through `F8` pass on the committed branch, and Phase 3 review returns `ready=yes` with zero blocking findings.

**Ship when:**
- Archive closeout deletes `docs/history/backlog/2026-11-28-chat-reply-word-rule.md` and `docs/history/backlog/2026-11-28-maintenance-report-word-rule.md`. It moves this plan to `docs/history/plans/completed/`.

## Review Scope

- **Explicit must-fix:**
  - `docs/AGENTS.md` (Task 1, line 68 only)
  - `agents/skills/maintenance/SKILL.md` (Task 1, line 20 only)
- **Plan-related extension:** Fix any finding directly caused by these two edits in the same run.
- **Out of scope:** All other lines in both files and all other files outside closeout metadata.

## Validation Commands

Authoring-time baselines (`147d46281`, 2026-12-03):
- `docs/AGENTS.md`: `21,022` bytes (line 68: `1,097` bytes; simulated post-edit: `20,899` bytes, `-123` bytes; sentence lengths `[18, 10, 15, 6, 3, 19, 15, 8, 11, 14, 4, 17]`).
- `agents/skills/maintenance/SKILL.md`: `35,456` bytes (line 20: `537` bytes; advisory cap `44,178` bytes; simulated post-edit: `35,433` bytes, `-23` bytes; sentence lengths `[18, 11, 6, 11, 15, 11]`).

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"
AG="docs/AGENTS.md"
MS="agents/skills/maintenance/SKILL.md"
BASE_REF="${PLAN_BASE_REF:-$(git merge-base main HEAD)}"

# F0: both target files exist
test -f "$AG" && test -f "$MS"

# F1: chat-reply word rule present on docs/AGENTS.md line 68 and exemptions preserved
sed -n '68p' "$AG" | grep -qF 'For chat replies, use plain words first and give a dictionary before any special word.'
sed -n '68p' "$AG" | grep -qF 'ASD-STE100 Issue 9'
sed -n '68p' "$AG" | grep -qF 'Preserve technical meaning.'
sed -n '68p' "$AG" | grep -qF 'Do not claim certification.'

# F2: maintenance-report word rule present on agents/skills/maintenance/SKILL.md line 20 and clauses preserved
sed -n '20p' "$MS" | grep -qF 'Use plain words first and a dictionary before any special word (`docs/AGENTS.md`, Clear technical English).'
sed -n '20p' "$MS" | grep -qF 'five-line gist (`Title`, `TLDR`, `Before`, `After`, `Edge cases`)'
sed -n '20p' "$MS" | grep -qF 'Advisory only; never blocks a lane or stops the loop (D-17).'

# F3: sentence lengths <= 20 words on both edited lines
"$REPO/scripts/py_guard.sh" python3 - <<'PY' || exit 1
import pathlib, sys
sys.path.insert(0, "scripts")
import check_sentence_length as csl
ag_line = pathlib.Path("docs/AGENTS.md").read_text(encoding="utf-8").splitlines()[67]
ms_line = pathlib.Path("agents/skills/maintenance/SKILL.md").read_text(encoding="utf-8").splitlines()[19]
ag_lens = csl.sentence_lengths(ag_line)
ms_lens = csl.sentence_lengths(ms_line)
assert ag_lens and max(ag_lens) <= 20, f"docs/AGENTS.md:68 over 20 words: {ag_lens}"
assert ms_lens and max(ms_lens) <= 20, f"maintenance/SKILL.md:20 over 20 words: {ms_lens}"
print(f"F3_PASS ag={ag_lens} ms={ms_lens}")
PY

# F4: strict byte shrink and exact line-level scope isolation
BASE_REF="$BASE_REF" "$REPO/scripts/py_guard.sh" python3 - <<'PY' || exit 1
import os, pathlib, subprocess
base = os.environ["BASE_REF"]
for rel, expected_idx in [("docs/AGENTS.md", 67), ("agents/skills/maintenance/SKILL.md", 19)]:
    old_bytes = subprocess.check_output(["git", "show", f"{base}:{rel}"])
    new_bytes = pathlib.Path(rel).read_bytes()
    assert len(new_bytes) < len(old_bytes), f"F4 {rel} did not shrink: {len(old_bytes)} -> {len(new_bytes)}"
    old_lines = old_bytes.decode("utf-8").splitlines()
    new_lines = new_bytes.decode("utf-8").splitlines()
    assert len(old_lines) == len(new_lines), f"F4 {rel} line count changed"
    diffs = [i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b]
    assert diffs == [expected_idx], f"F4 {rel} unexpected modified lines: {diffs}"
print("F4_PASS")
PY

# F5: em-dash, budget, and hygiene gates
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file "$AG" "$MS"
"$REPO/scripts/py_guard.sh" python3 scripts/skill_text_budget.py --check
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files "$AG" "$MS"
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh

# F6: focused test suites under memory guard
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" "$REPO/scripts/py_guard.sh" python3 -m pytest \
  scripts/test_plain_english_rule_lines.py \
  scripts/test_maintenance_d17_continuation_scenarios.py -q

# F7: post-commit lean-check (run after committing Task 1)
git diff --quiet -- agents/ scripts/ docs/AGENTS.md
git diff --cached --quiet -- agents/ scripts/ docs/AGENTS.md
test "$(git merge-base main HEAD)" != "$(git rev-parse HEAD)"
"$REPO/scripts/py_guard.sh" python3 scripts/cause_check.py lean-check \
  --repo . \
  --base "$(git merge-base main HEAD)" \
  --head HEAD \
  --plan docs/history/plans/2026-12-03-chat-reply-and-maintenance-report-word-rules.md

# F8: git diff --check clean
git diff --check "$(git merge-base main HEAD)..HEAD"
```

### Task 1: Add the plain-English word rule to `docs/AGENTS.md:68` and `agents/skills/maintenance/SKILL.md:20`

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/AGENTS.md`
- `agents/skills/maintenance/SKILL.md`

#### Exact replacements

1. In `docs/AGENTS.md` line 68, replace:
```markdown
- **Clear technical English:** Use [ASD-STE100 Simplified Technical English, Issue 9](https://www.asd-ste100.org/) for authored English prose in instructions, skills, plans, reviews, summaries, and user responses when it applies. The official standard is the authority. Preserve technical meaning. Keep code, commands, identifiers, schemas, API names, proper names, exact quotations, user-provided text, and text in other languages unchanged unless asked to edit them. Use approved words only when they preserve meaning; retain subject-specific technical nouns and verbs when Issue 9 permits them. Use project-defined terms from their canonical source and use them consistently. A term absent from the general dictionary is not an error by itself. Use facts, conditions, actions, and outcomes as a private method for thinking. Do not disclose private chain-of-thought; give a concise rationale when needed. Do not claim formal certification. A dedicated skill is out of scope unless the work identifies unique, repeatable workflow logic that the shared instructions and authoring skill cannot own.
```
with:
```markdown
- **Clear technical English:** Use [ASD-STE100 Issue 9](https://www.asd-ste100.org/) for authored English prose when it applies. This covers instructions, skills, plans, reviews, summaries, and user responses. For chat replies, use plain words first and give a dictionary before any special word. The official standard is the authority. Preserve technical meaning. Keep code, commands, identifiers, schemas, API names, proper names, exact quotations, user text, and non-English text unchanged unless asked. Use approved words when they preserve meaning; keep technical nouns and verbs Issue 9 permits. Use project terms from their canonical source consistently. A term absent from the general dictionary is not an error. Use facts, conditions, actions, and outcomes privately; give a concise rationale without private chain-of-thought. Do not claim certification. Add a dedicated skill only for unique workflow logic that shared instructions and authoring skills cannot own.
```

2. In `agents/skills/maintenance/SKILL.md` line 20, replace:
```markdown
Before the first `review-plan` round, report the plan title, five-line gist (`Title`, `TLDR`, `Before`, `After`, `Edge cases`), and execution budget using `agents/skills/plans/SKILL.md`'s source and budget rules. For machinery plans, make conditions that can pause dispatch or later work and the removals/simplifications visible in the gist. Copy or summarize without adding claims. Repeat the gist and budget in readiness, final, and in-session closeout reports. Advisory only: it never blocks a lane or stops the loop (directive D-17).
```
with:
```markdown
Before the first `review-plan` round, report title, five-line gist (`Title`, `TLDR`, `Before`, `After`, `Edge cases`), and budget per `agents/skills/plans/SKILL.md`. For machinery plans, show pause conditions and removals in the gist. Copy or summarize without adding claims. Repeat the gist and budget in readiness, final, and closeout reports. Use plain words first and a dictionary before any special word (`docs/AGENTS.md`, Clear technical English). Advisory only; never blocks a lane or stops the loop (D-17).
```

#### Checklist
- [x] Run -> expect RED: run F1 and F2 on the pre-edit tree and confirm both fail [class: REPOSITORY_TEST]
- [x] Apply both verbatim single-line replacements to `docs/AGENTS.md:68` and `agents/skills/maintenance/SKILL.md:20` without editing any other line [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: bind chat replies and maintenance reports to plain-English word rule` [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN: run `F0` through `F8` in `## Validation Commands` on the committed tree; confirm exit 0 [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-28-chat-reply-word-rule.md` (closed and deleted 2026-12-03 in this archive commit; bound on `docs/AGENTS.md:68`, `-123` B, 0 net lines).
- `docs/history/backlog/2026-11-28-maintenance-report-word-rule.md` (closed and deleted 2026-12-03 in this archive commit; bound on `agents/skills/maintenance/SKILL.md:20`, `-4` B, 0 net lines after the Step 1.2b carve-out fold restoring `or simplifications` for parity with `AGENTS.md:85`; net total `-127` B across both files, `F3` `[18, 13, 6, 11, 15, 11]`).

## Disposition of question file

- `Resolution: lean` (no question file under `docs/history/questions/` referenced this plan or its backlog origins; no operator answer required; deciding commit recorded in the landing commit message).
