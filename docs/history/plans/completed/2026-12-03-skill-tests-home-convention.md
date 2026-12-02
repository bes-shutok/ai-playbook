# Plan: Document the skill-tests home convention in how-to-write-skills

Backlog origin: docs/history/backlog/2026-11-25-skill-writing-guides-silent-on-skill-tests-home.md
Driving force: code-quality + simplicity
Surface: agents/skills/how-to-write-skills/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/how-to-write-skills/SKILL.md:162, agents/skills/how-to-write-skills/SKILL.md:497, agents/skills/how-to-write-skills/SKILL.md:549, docs/maintenance/development_lessons.md:7576
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-skill-tests-home-convention-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (4313ca564bd3d2b618013b3992e2c72f547550d3)

## Terms

- bundled script: an executable helper script stored inside a skill's own `scripts/` directory.
- gate delta: the `## Outcome` summary stating what checks, gates, or duties a plan adds, removes, or simplifies.
- grill: a structured interactive interview used during plan authoring to resolve open design choices before drafting tasks.
- lean check: `scripts/cause_check.py lean-check`, the post-commit check verifying that a `Resolution: lean` plan honors its lean claim against the committed diff.
- memory guard: `scripts/py_guard.sh`, the wrapper script capping process-group memory on agent-run Python commands.
- repository landing checks: the standard repository verification and merge tools (`scripts/check-no-em-dash.sh`, `scan-public-hygiene.sh`, and `scripts/land_squash.sh`).
- required test suite: the repository-wide test runner (`mise run test:required`) covering top-level `scripts/` tests.
- routine merge completion (class: none): standard repository-only squash landing on `main` that needs no external deployment or post-merge release gate.
- skill-budget caps: the per-file byte limits enforced by `scripts/skill_text_budget.py` on files under `agents/skills/`.
- skill-tests home: a skill's own `tests/` directory, where unit tests for that skill's bundled scripts live and run on the skill's own trigger.
- top-level scripts folder: the repository root `scripts/` directory holding shared harness scripts and their required tests.
- witness test: `scripts/test_plain_english_rule_lines.py`, the repository test asserting that `agents/skills/how-to-write-skills/SKILL.md` keeps its `scripts/check_sentence_length.py` done-check reference.

## Why

The skill-writing guide tells authors where to put bundled scripts, but not where to put unit tests. Without a documented skill-tests home, plans default to wiring skill tests into the required test suite. Documenting the skill-tests home beside the scripts rule removes that ambiguity while shrinking the file.

## Gist & Examples

TLDR: document the skill-tests home convention inside `agents/skills/how-to-write-skills/SKILL.md` while trimming redundant layout blocks so net lines and net bytes stay at or below zero (code-quality + simplicity).

Before: `### Skill with Utility Scripts` (`lines 162-179`) documents `scripts/` without mentioning `tests/`, `## Testing Your Skills` (`line 497`) covers only agent-level discovery/triggering/execution/navigation/review with no pointer to script unit tests, and `## Directory Organization` (`lines 527-565`) spends three verbose tree diagrams without listing `tests/`.

After: `### Skill with Utility Scripts` shows `tests/` beside `scripts/` and states the convention in plain short sentences: put unit tests for bundled scripts in the skill's own `tests/` folder, name the test command and trigger in `SKILL.md`, and do not add skill tests to the required test suite or bridge them into the top-level scripts folder. `## Testing Your Skills` adds a one-line pointer to `#skill-with-utility-scripts`, and `## Directory Organization` compacts the layout tree and replaces the two sprawling subdirectory trees with a concise three-bullet list (`scripts/`, `tests/`, `templates/`), yielding negative net lines and negative net bytes.

Edge cases: `agents/skills/how-to-write-skills/SKILL.md` is first-party (only `references/skill-design-*.md` is vendored upstream in `projects/.ai-playbook/skill-upstream-catalog.md`), so no local-fork notice is needed. The runtime's own unvendored skill-creation guide sits outside this repository and stays out of scope. All sections outside the three named spans (including line 79's `scripts/check_sentence_length.py` witness and `### 1. Test Discovery` through `### 5. Finish with Review`) remain byte-identical.

## Outcome

Authors adding unit tests for bundled scripts find one explicit skill-tests home convention in `agents/skills/how-to-write-skills/SKILL.md`, with fewer total lines and bytes than before.

- `### Skill with Utility Scripts` adds `tests/` to the directory example and states the skill-tests home rule: tests live in the skill's `tests/` folder, `SKILL.md` names the command and trigger, and skill tests are never added to the required test suite or bridged into the top-level scripts folder.
- `## Testing Your Skills` adds a one-line intro pointer to `#skill-with-utility-scripts` before `### 1. Test Discovery`.
- `## Directory Organization` (`### Standard Structure`, `### File Naming`, and `### When to Add Subdirectories`) compacts the layout trees and lists `scripts/`, `tests/`, and `templates/` so total lines and bytes in `agents/skills/how-to-write-skills/SKILL.md` decrease (`net_lines <= 0`, `net_bytes <= 0`).

Gate delta: none (adds zero scripts, validators, hard gates, schema fields, or blocking duties; documents an existing operator-directed authoring convention while reducing lines and bytes in `agents/skills/how-to-write-skills/SKILL.md`).

## Assumptions

- Ownership status (base `23acbcf38`): `agents/skills/how-to-write-skills/SKILL.md` is local/first-party and not listed as vendored in `projects/.ai-playbook/skill-upstream-catalog.md` (which tracks only `references/skill-design-*.md` from `mattpocock/skills`), so no local-fork notice is required.
- Convention authority (base `23acbcf38`): `docs/maintenance/development_lessons.md` #536 records the 2026-11-25 operator direction ("skill's tests should be run by this skill only") and names the exact convention captured in the origin backlog row.
- Existing test pins (base `23acbcf38`): repo-wide `rg` for `how-to-write-skills` across `scripts/` found only `scripts/test_plain_english_rule_lines.py` (which checks `"scripts/check_sentence_length.py"` at line 79, untouched), `scripts/skill_text_budget_caps.json` (cap `42,716` bytes vs current `37,437` bytes, `820` lines), and `scripts/scan-public-hygiene.sh`.
- Overlap check (base `23acbcf38`): no open plan or peer worktree edits `agents/skills/how-to-write-skills/SKILL.md`.

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only three spans inside `agents/skills/how-to-write-skills/SKILL.md`: `### Skill with Utility Scripts` (base lines 162-179), the intro line between `## Testing Your Skills` and `### 1. Test Discovery` (base lines 497-499), and `## Directory Organization` (base lines 527-565). Keep every other line of `agents/skills/how-to-write-skills/SKILL.md` byte-identical, and touch zero other files.
- Meet both lean and anti-growth budgets on `agents/skills/how-to-write-skills/SKILL.md`: `net_lines <= 0` (satisfies `lean check` claim `harness non-test lines <= 0`) and `net_bytes <= 0` (pays for growth in the same change), with `skill-budget caps` passing.
- Keep every newly written prose sentence plain English (`<= 20` words target, zero sentences over 25 words) and zero em dashes under the repository landing checks (`check-no-em-dash.sh`, `scan-public-hygiene.sh`).
- Keep `scripts/test_plain_english_rule_lines.py` (the witness test) green.
- Wrap every agent-initiated Python command in the memory guard (`scripts/py_guard.sh`).

## Evaluation Criteria

**Quality dimensions:**
- Convention completeness: `### Skill with Utility Scripts` documents the skill-tests home (`tests/` folder inside the skill), skill-owned command and trigger in `SKILL.md`, and the explicit ban on adding skill tests to the required test suite or bridging them into the top-level scripts folder.
- Discoverability: `## Testing Your Skills` points readers to `#skill-with-utility-scripts`, and `### When to Add Subdirectories` lists `tests/` beside `scripts/` and `templates/`.
- Lean anti-growth and non-regression: `agents/skills/how-to-write-skills/SKILL.md` shrinks in both lines (`net_lines <= 0`) and bytes (`net_bytes <= 0`), all untouched sections remain byte-identical, the witness test passes, and post-commit lean check exits 0.

**Done when:**
- All three declared spans in `agents/skills/how-to-write-skills/SKILL.md` are updated and every other line matches merge base byte-for-byte.
- Every pre-commit command in `## Validation Commands` exits 0 before commit, and the post-commit lean check exits 0 after commit.

**Ship when:**
- Routine merge completion (class: none); owner: executing agent; closure condition: squash-landed on `main` via `scripts/land_squash.sh` with archived plan (`Executed: yes`) and deleted origin backlog row `docs/history/backlog/2026-11-25-skill-writing-guides-silent-on-skill-tests-home.md`; evidence source: Task 1 validation outputs, post-commit lean check output, and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/how-to-write-skills/SKILL.md` (Task 1; `### Skill with Utility Scripts`, `## Testing Your Skills` intro before `### 1. Test Discovery`, and `## Directory Organization` only)

**Tests:**
- `scripts/test_plain_english_rule_lines.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- All other sections of `agents/skills/how-to-write-skills/SKILL.md` (including `## Quick Start`, line 79's sentence-length check, `### 1. Test Discovery` through `### 5. Finish with Review`, and `## Real Examples from Production Skills` onward)
- `agents/skills/how-to-write-skills/references/*` and external/unvendored runtime skill-creation guides
- `scripts/` and all other skills under `agents/skills/`

## Validation Commands

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"
BASE="$(git merge-base main HEAD)"
TARGET="agents/skills/how-to-write-skills/SKILL.md"

# Pre-commit working-tree checks (run at Task 1 Run -> expect GREEN):
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- "$TARGET"
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_plain_english_rule_lines.py -q
scripts/py_guard.sh python3 -c '
import pathlib, re, subprocess

rel = "agents/skills/how-to-write-skills/SKILL.md"
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
old_text = subprocess.check_output(["git", "show", f"{base}:{rel}"], text=True)
new_text = pathlib.Path(rel).read_text(encoding="utf-8")

# 1. Lean & anti-growth budgets: net lines <= 0 and net bytes <= 0, zero other files under agents/ or scripts/
net_lines = len(new_text.splitlines()) - len(old_text.splitlines())
net_bytes = len(new_text.encode("utf-8")) - len(old_text.encode("utf-8"))
assert net_lines <= 0, f"net_lines {net_lines} > 0 (breaches lean claim)"
assert net_bytes <= 0, f"net_bytes {net_bytes} > 0 (breaches anti-growth)"
other_changed = [
    p for p in subprocess.check_output(["git", "diff", "--name-only", base, "--", "agents/", "scripts/"], text=True).splitlines()
    if p and p != rel
]
assert not other_changed, f"unexpected edits under agents/ or scripts/: {other_changed}"

def slice_between(text: str, start: str, end: str | None = None) -> str:
    i = text.index(start)
    if end is None:
        return text[i:]
    j = text.index(end, i + len(start))
    return text[i:j]

# 2. Frozen sections byte-identical against BASE
assert slice_between(new_text, "---", "### Skill with Utility Scripts") == slice_between(old_text, "---", "### Skill with Utility Scripts"), "prefix before Utility Scripts modified"
assert slice_between(new_text, "### Organized Skill with Subdirectories", "## Testing Your Skills") == slice_between(old_text, "### Organized Skill with Subdirectories", "## Testing Your Skills"), "middle section modified"
assert slice_between(new_text, "### 1. Test Discovery", "## Directory Organization") == slice_between(old_text, "### 1. Test Discovery", "## Directory Organization"), "Testing Your Skills subsections modified"
assert slice_between(new_text, "## Real Examples from Production Skills") == slice_between(old_text, "## Real Examples from Production Skills"), "suffix after Directory Organization modified"

# 3. Section 1: ### Skill with Utility Scripts carries the skill-tests home convention with exact polarity
util = slice_between(new_text, "### Skill with Utility Scripts", "### Organized Skill with Subdirectories")
util_sents = re.split(r"(?<=[.!?])\s+", util)
assert "tests/" in util, "missing tests/ folder in Skill with Utility Scripts"
assert re.search(r"scripts/[^\n.]*executed without reading", util, re.I), "lost zero-context scripts/ rule"
assert any(("skill.md" in s.lower() or "instructions" in s.lower()) and "command" in s.lower() and "when to run" in s.lower() for s in util_sents), "missing SKILL.md trigger and command rule"
assert any(re.search(r"\b(?:do not|never)\b", s, re.I) and re.search(r"required (?:test )?suite", s, re.I) for s in util_sents), "missing ban on adding to required test suite"
assert any(re.search(r"\b(?:do not|never)\b", s, re.I) and re.search(r"top-level[^\n]*scripts/", s, re.I) for s in util_sents), "missing ban on bridging into top-level scripts/"

# 4. Section 2: ## Testing Your Skills intro points to #skill-with-utility-scripts
testing_intro = slice_between(new_text, "## Testing Your Skills", "### 1. Test Discovery")
assert "#skill-with-utility-scripts" in testing_intro, "missing pointer in Testing Your Skills intro"

# 5. Section 3: ## Directory Organization retains required files/naming and lists scripts/, tests/, and templates/
dir_org = slice_between(new_text, "## Directory Organization", "## Real Examples from Production Skills")
for required in ("SKILL.md", "LICENSE.txt", "references/", "assets/", "kebab-case.md"):
    assert required in dir_org, f"lost {required} in Directory Organization"
subdirs = slice_between(dir_org, "### When to Add Subdirectories")
for folder in ("**scripts/**:", "**tests/**:", "**templates/**:"):
    assert folder in subdirs, f"missing {folder} in When to Add Subdirectories"

print(f"VERIFIED: net_lines={net_lines}, net_bytes={net_bytes}")
'
```

```bash
# Post-commit check (run AFTER Task 1 commit; cause_check lean-check diffs committed refs):
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-03-skill-tests-home-convention.md
```

## Tasks

### Task 1: Document the skill-tests home convention in agents/skills/how-to-write-skills/SKILL.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/how-to-write-skills/SKILL.md`

- [x] Run -> expect RED: run the inline Python verifier from `## Validation Commands` on the unmodified base tree and confirm new-requirement assertions fail across all three target spans (`### Skill with Utility Scripts`, `## Testing Your Skills` intro, `## Directory Organization` / `### When to Add Subdirectories`) while frozen-section checks pass [class: REPOSITORY_TEST]
- [x] Update `### Skill with Utility Scripts` in `agents/skills/how-to-write-skills/SKILL.md` to add `tests/` to the layout tree, condense the scripts use-case bullets into plain prose, and document the skill-tests home convention (unit tests for bundled scripts live in the skill's `tests/` folder; `SKILL.md` names the test command and when to run it; do not add them to the required test suite or bridge them into the top-level `scripts/` folder) [class: IMPLEMENTATION_REQUIRED]
- [x] Add a one-line pointer to `#skill-with-utility-scripts` in the `## Testing Your Skills` intro before `### 1. Test Discovery`, and compact `## Directory Organization` (preserving `SKILL.md`, `LICENSE.txt`, `references/`, `assets/`, `kebab-case.md`, and listing `**scripts/**:`, `**tests/**:`, and `**templates/**:` under `### When to Add Subdirectories`) so `net_lines <= 0` and `net_bytes <= 0` while every other section stays byte-identical [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior and safety witness: given an author adding unit tests for a bundled script, `### Skill with Utility Scripts` prescribes the skill's `tests/` folder and `SKILL.md` command/trigger while forbidding both required-suite wiring and top-level `scripts/` bridges; all untouched sections (including `scripts/check_sentence_length.py`) stay byte-identical [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run all pre-commit commands in `## Validation Commands` and confirm exit 0 with `net_lines <= 0` and `net_bytes <= 0` [class: REPOSITORY_TEST]
- [x] Commit: `skills: document skill-tests home convention in how-to-write-skills` [class: IMPLEMENTATION_REQUIRED]
- [x] Post-commit lean check: run `scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-03-skill-tests-home-convention.md` and confirm `OUTCOME: pass` [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-25-skill-writing-guides-silent-on-skill-tests-home.md`: completed by Task 1 and deleted in this archive pass (2026-12-03).

## Disposition of question file

- Resolution: `lean` (no operator question file required; `cause_check.py lean-check` passed with `net_lines=-18`, `net_bytes=-192`).
- Deciding commit: `b2b5c597b` (Task 1 implementation; checkbox commit `4313ca564`, 2026-12-03).
