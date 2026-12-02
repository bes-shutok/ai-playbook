# Plan: Resolve skill-layer stale pointers and restatement debt (weekly-skill-review run 2 cluster)

Backlog origin: docs/history/backlog/2026-11-24-skill-review-skill-stale-pointer-and-restatement-debt.md
Driving force: simplicity + efficiency
Surface: agents/skills/using-skills/SKILL.md, agents/skills/tdd-guide/SKILL.md, agents/skills/tdd-guide/java-kotlin.md, agents/skills/unit-test-runner/maven.md, agents/skills/update-stacked-branches/SKILL.md, docs/maintenance/demoted-sweep-arms.md, docs/maintenance/recurring-tasks/weekly-measurement-rider.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/using-skills/SKILL.md:51, agents/skills/tdd-guide/SKILL.md:88, agents/skills/tdd-guide/java-kotlin.md:6, agents/skills/unit-test-runner/maven.md:19, agents/skills/update-stacked-branches/SKILL.md:100, docs/maintenance/demoted-sweep-arms.md:6, docs/maintenance/recurring-tasks/weekly-measurement-rider.md:15
Lean claim: no machinery; harness non-test lines <= 0 (stale pointers, conflicting flags, and full-suite TDD over-runs recur because consumers restate rules owned elsewhere instead of pointing once to the authoritative owner; replacing each restatement with a concise pointer removes the drift cause with strictly negative net lines and bytes)
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-skill-review-skill-stale-pointer-and-restatement-debt-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (721cc7b91)

## Terms

- `agent_workflow_guidelines.md section 11`: the shared guideline rule (`projects/.ai-playbook/agent_workflow_guidelines.md`, subsections 11.1 through 11.4) establishing that every failing test on the current branch must be fixed before completion unless explicitly tracked as a known skip.
- `bootstrap-ai-playbook`: the skill (`agents/skills/bootstrap-ai-playbook/SKILL.md`) that owns on-disk discovery and the canonical list of required TOML path keys in `.ai-playbook/facts.md` (`plans_dir`, `reviews_dir`, `tmp_dir`, `backlog_dir`, `backlog_completed_dir`, `metrics_dir`, `facts_path`, `bootstrap_version`).
- `coding_guidelines.md section 44`: the shared guideline rule (`projects/.ai-playbook/coding_guidelines.md`) defining `test_suite_policy` (`focused-never-full` versus `full-before-final`) in `.ai-playbook/facts.md`.
- `demoted-sweep-arms.md`: the maintenance advisory note (`docs/maintenance/demoted-sweep-arms.md`) recording the two zero-catch closeout sweeps demoted from `done`.
- `focused-never-full`: the `test_suite_policy` value under which validation runs focused suites and named gates and never runs the full test inventory.
- `full-before-final`: the `test_suite_policy` value under which validation runs focused tests during implementation phases and runs the full test suite once at the final boundary.
- `how-to-write-skills`: the skill (`agents/skills/how-to-write-skills/SKILL.md`) that owns skill directory layout, frontmatter and description rules, and the mandatory `LICENSE.txt` requirement.
- `lean check`: `scripts/cause_check.py lean-check`, which verifies that a `Resolution: lean` plan adds zero new non-test harness files and keeps net non-test harness lines at or below zero.
- `Method C`: the bottom-up explicit `git rebase` procedure in `agents/skills/update-stacked-branches/SKILL.md`, governed by Hard rules 3 and 5.
- `Promoted-commit subcase`: the replay clause in `agents/skills/update-stacked-branches/SKILL.md` covering child commits already applied to or superseded by the updated parent; preserved untouched by this plan.
- `review-loop`: the standalone branch review-fix loop skill (`agents/skills/review-loop/SKILL.md`), whose `## Cap and exit` section owns standalone loop exit criteria.
- `Surefire` / `Failsafe`: the Maven plugins that execute unit tests (`-Dtest`, `-Dsurefire.failIfNoSpecifiedTests=false`) and integration tests (`verify`, `-Dit.test`), documented in `agents/skills/unit-test-runner/maven.md`.
- `test_suite_policy`: the `.ai-playbook/facts.md` TOML key declaring whether a repository uses `focused-never-full` or `full-before-final` test execution scope.
- `weekly-measurement-rider`: the recurring task file (`docs/maintenance/recurring-tasks/weekly-measurement-rider.md`) executed in-turn at maintenance Step 7 for weekly tool-runtime stats and throughput reporting.

## Why

The second weekly skill-review audit documented ten live defects across seven skill and maintenance files: stale pointers to removed exit rules, an incomplete TOML key list missing `metrics_dir`, a TDD rule contradicting `test_suite_policy` and causing unnecessary full-suite runs per phase, conflicting Maven test-selector flags between `tdd-guide/java-kotlin.md` and `unit-test-runner/maven.md`, a false loop-discretion claim in `demoted-sweep-arms.md`, and repeated rule restatements across `using-skills`, `tdd-guide`, `unit-test-runner/maven.md`, `update-stacked-branches`, and `weekly-measurement-rider.md`. Single-homing each rule at its authoritative owner fixes every contradiction while reducing operative text size and token overhead with zero new machinery.

## Gist & Examples

TLDR: replace ten stale pointers, conflicting test flags, and duplicated rule restatements across seven skill and maintenance files with concise owner pointers, advancing simplicity + efficiency.

Before: `using-skills/SKILL.md` points to deleted `review-loop` "graded exit" rules, omits `metrics_dir` from Step 0's key list, and repeats a 12-line skill-creation recipe without `LICENSE.txt`; `tdd-guide/SKILL.md` mandates running the full project test suite at every TDD phase and repeats four test-failure bullets; `tdd-guide/java-kotlin.md` prescribes `-DfailIfNoTests=false` while `unit-test-runner/maven.md` prescribes `-Dsurefire.failIfNoSpecifiedTests=false` and repeats `SKILL.md`-owned scope rules three times; `update-stacked-branches/SKILL.md` restates the Method C rebase and no-squash rule pair across eight spans; `demoted-sweep-arms.md` claims loop discretion with no loop-side counterpart; and `weekly-measurement-rider.md` repeats its no-automation sentence verbatim six lines apart.

After: every pointer resolves to its verified live owner (`how-to-write-skills`, `bootstrap-ai-playbook`, `review-loop` `## Cap and exit` + `execute-plan` Phase 3 Step 3.5, `agent_workflow_guidelines.md` section 11, `coding_guidelines.md` section 44, and `unit-test-runner/maven.md`), `tdd-guide` gates suite scope on `test_suite_policy` while keeping its user-escalation guard for genuinely unfixable failures, Maven flags live once in `unit-test-runner/maven.md`, `update-stacked-branches` keeps the Method C and no-squash contract once in Hard rules 3 and 5 plus the Choose method table, `demoted-sweep-arms.md` states operator discretion only and stays consistent across all lines, and `weekly-measurement-rider.md` states its no-automation rule once on line 9.

Edge cases: `tdd-guide/SKILL.md:25` (`Verify Green`) is aligned alongside line 88 and line 67's user-escalation guard is retained because `agent_workflow_guidelines.md` section 11 does not carry it; `unit-test-runner/maven.md` keeps zero-match gap reporting plus lines 37-58 (multi-module reactor totals, private image auth, and examples) untouched; `update-stacked-branches/SKILL.md` keeps Hard rules 3 and 5, line 14's unsafe-state ask rule, and the `Promoted-commit subcase` / `Promoted-commit continuation boundary` clauses intact (origin span 9 on line 169 carries no restatement); and `docs/maintenance/demoted-sweep-arms.md` tightens lines 4, 6-7, 9, and 13 to operator-only on-demand prose rather than adding a stub to oversized `survey-arms.md`.

### Concrete examples

1. **Session reading `using-skills/SKILL.md` Step 0 and Review loop:** Step 0 points directly to `bootstrap-ai-playbook` Core Concepts for required TOML keys (automatically including `metrics_dir` and any future key update), `## How to Add a New Skill` points in one line to `how-to-write-skills`, and item 10 points cleanly to `review-loop` `## Cap and exit` and `execute-plan` Phase 3 Step 3.5 with no stale "graded exit" wording or re-enumerated exit clauses.
2. **Developer running TDD in a `focused-never-full` Java/Maven repository:** `tdd-guide/SKILL.md` runs focused tests per phase per `coding_guidelines.md` section 44 (`test_suite_policy`), points failure handling to `agent_workflow_guidelines.md` section 11 while keeping the user-escalation guard for unfixable failures, and `tdd-guide/java-kotlin.md` delegates Maven JDK and execution flags to `unit-test-runner/maven.md` with no conflicting `-DfailIfNoTests=false` flag.
3. **Maintainer restacking branches or auditing demoted sweeps:** `update-stacked-branches/SKILL.md` states explicit-rebase -> Method C and no-squash-unless-requested once in Hard rules 3 and 5 plus the Choose method table while keeping all verification, backup, and promoted-commit protections intact; `demoted-sweep-arms.md` clarifies operator-only on-demand execution across lines 4-16 while shrinking below 980 bytes; and `weekly-measurement-rider.md` carries its no-automation sentence once on line 9.

## Outcome

All ten findings from `docs/history/backlog/2026-11-24-skill-review-skill-stale-pointer-and-restatement-debt.md` are resolved across the seven declared files with strictly negative net lines and bytes and zero new machinery.

- Every cross-file pointer names an existing, verified live section (correcting two stale pointers in the backlog text itself: `review-loop` `## Cap and exit` / `execute-plan` Phase 3 Step 3.5 instead of deleted "graded exit", and `coding_guidelines.md` section 44 instead of `agent_workflow_guidelines.md` #44).
- All seven modified files shrink strictly below their baseline byte counts, and the five `agents/skills/` files stay well below their `scripts/skill_text_budget_caps.json` caps, with net non-test harness lines strictly negative (`< 0`, passing `scripts/cause_check.py lean-check`).
- No test pin, skill catalog name, user-escalation guard (`tdd-guide/SKILL.md`), or preserved contract clause (`unit-test-runner/maven.md:37-58`, `update-stacked-branches/SKILL.md` Hard rules 3/5 and `Promoted-commit subcase`) is broken.

Gate delta: none added; deletes stale restatements and updates pointers across seven existing files. No new gate, validator, receipt, seal, pin, ledger, or duty sentence is introduced.

## Assumptions

- Design input: `docs/history/backlog/2026-11-24-skill-review-skill-stale-pointer-and-restatement-debt.md` (origin row stays in place with `plan:` front matter at plan landing and is deleted when execution archives this plan).
- Source-reality correction 1 (Finding 1, `using-skills/SKILL.md:51`): verified directly on disk at `c7822b9b5` that `agents/skills/review-loop/SKILL.md:44-56` (`## Cap and exit`) and `agents/skills/execute-plan/phase-3-review.md:149-160` (`### Step 3.5: Continue or exit loop`) both retired "graded exit", "soften watchlist", "design-simplicity covered the tip", and "comment-only corrections re-bind"; `review-loop/SKILL.md` owns standalone exit criteria and `execute-plan/phase-3-review.md` Step 3.5 owns plan-scoped loops.
- Source-reality correction 2 (Finding 4, `tdd-guide/SKILL.md:88`): verified directly on disk at `c7822b9b5` that `projects/.ai-playbook/agent_workflow_guidelines.md` section 44 is `Public Repository Push Hygiene`, while `projects/.ai-playbook/coding_guidelines.md` section 44 (`## 44. The ai-playbook skills repository Declares the focused-never-full Test Suite Policy`) owns `test_suite_policy` (`focused-never-full` / `full-before-final`). Verified `projects/.ai-playbook/agent_workflow_guidelines.md` section 11 (`11.1`-`11.4`) owns "Failing Tests Are Always the Current Branch's Responsibility" (Finding 8), while bullet 3's user-decision escalation rule for genuinely unfixable failures has no counterpart in section 11 and stays in `tdd-guide/SKILL.md`.
- Simpler-design resolution (Finding 9, `docs/maintenance/demoted-sweep-arms.md:2-16`): rewording `demoted-sweep-arms.md` to operator discretion (removing stale survey triggers across lines 4, 6-7, 9, and 13) is chosen over adding a pointer stub to `agents/skills/maintenance/survey-arms.md` because `survey-arms.md` already sits at 70,815 bytes (above its 46,080-byte advisory size target), lies outside this row's `where:` surface, and intentionally carries no automated hook for these zero-catch arms.
- Pin and consumer sweep: repo-wide `rg` over `scripts/` at `c7822b9b5` found zero test assertions pinning the modified lines in any of the seven files (`scripts/skill_text_duplication.py:12` and `scripts/stack_review_round.sh:15` contain only comments referencing `weekly-measurement-rider.md` and `update-stacked-branches/SKILL.md`).
- Shared-seam check: zero open plans and zero live `exec/*` or `plan/*` branches modify any of the seven target files at `c7822b9b5`.
- Baseline measurements at `c7822b9b5` (with 60-day `scripts/cause_check.py seen` counts):
  - `agents/skills/using-skills/SKILL.md`: 5,857 B (53 lines) / cap 13,880 B (`cause_check.py seen` count: 5)
  - `agents/skills/tdd-guide/SKILL.md`: 6,209 B (138 lines) / cap 14,373 B (`cause_check.py seen` count: 0)
  - `agents/skills/tdd-guide/java-kotlin.md`: 1,084 B (28 lines) / cap 9,276 B (`cause_check.py seen` count: 0)
  - `agents/skills/unit-test-runner/maven.md`: 5,535 B (58 lines) / cap 13,178 B (`cause_check.py seen` count: 2)
  - `agents/skills/update-stacked-branches/SKILL.md`: 15,995 B (266 lines) / cap 19,142 B (`cause_check.py seen` count: 3)
  - `docs/maintenance/demoted-sweep-arms.md`: 980 B (16 lines) (`cause_check.py seen` count: 1; not in `skill_text_budget_caps.json`)
  - `docs/maintenance/recurring-tasks/weekly-measurement-rider.md`: 4,786 B (29 lines) (`cause_check.py seen` count: 1; not in `skill_text_budget_caps.json`)

Decision points requiring a grill: none remain.

## Out of scope

- `agents/skills/execute-plan/SKILL.md` frontmatter (lines 10-11, still mentioning "graded Phase 3 exit" and "comment-only corrections re-bind") and router line (line 35, still mentioning "graded exit"): outside the backlog row's declared `where:` surface (omitted as an unrequested out-of-surface extension).
- Adding a loop-side dispatch hook or stub in `agents/skills/maintenance/survey-arms.md` for `demoted-sweep-arms.md`.
- Editing `agents/skills/unit-test-runner/maven.md` lines 37-58 (multi-module report totals, private image authentication, and command examples) or `agents/skills/update-stacked-branches/SKILL.md` lines 167-169 (`Promoted-commit subcase` / `Promoted-commit continuation boundary`).

## Standing constraints

- Modify only the seven files listed in `Surface:`. Do not add new files, scripts, gates, or state fields.
- Net non-test harness lines (`scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-02-skill-review-skill-stale-pointer-and-restatement-debt.md`) must stay `<= 0` (strictly negative after deletions), verified after committing the task edits with a clean harness working tree.
- All seven modified files must shrink strictly below their baseline byte counts, and the five `agents/skills/` files must pass `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`.
- Keep all skill files tool-agnostic per `AGENTS.md` Skill Design Guidelines (no tool names or personal paths).
- Zero em-dashes in all seven files (`CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file ...`), `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`, and `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh --files docs/maintenance/demoted-sweep-arms.md docs/maintenance/recurring-tasks/weekly-measurement-rider.md` must exit 0.
- Wrap every agent-initiated Python command in `scripts/py_guard.sh`.

## Documentation Impact Assessment

- Only the seven declared skill and maintenance documentation files change.
- No skill name, directory path, CLI flag, or runtime folder mapping changes, so `README.md` and `projects/.ai-playbook/agent-runtime-layout.md` need no update.
- All target documents pointed to (`agents/skills/how-to-write-skills/SKILL.md`, `agents/skills/bootstrap-ai-playbook/SKILL.md`, `agents/skills/review-loop/SKILL.md`, `agents/skills/execute-plan/phase-3-review.md`, `projects/.ai-playbook/agent_workflow_guidelines.md`, `projects/.ai-playbook/coding_guidelines.md`, `agents/skills/unit-test-runner/SKILL.md`, `agents/skills/unit-test-runner/maven.md`) already hold the referenced sections and need no edit.

## Evaluation Criteria

**Quality dimensions:**
- Pointer accuracy: every updated pointer resolves to a verified live heading/section on disk, with zero references to deleted "graded exit" rules or wrong guideline numbers.
- Contract single-homing and consistency: `tdd-guide` follows `coding_guidelines.md` section 44 (`test_suite_policy`) and `agent_workflow_guidelines.md` section 11 while preserving its user-escalation guard; `tdd-guide/java-kotlin.md` delegates Maven flags to `unit-test-runner/maven.md` (which keeps `-Dsurefire.failIfNoSpecifiedTests=false`); `unit-test-runner/maven.md` delegates scope classification and conflict handling to `SKILL.md` while keeping zero-match gap reporting and lines 37-58 intact; `update-stacked-branches` states explicit-rebase -> Method C and no-squash once in Hard rules 3 and 5 plus the Choose method table; `demoted-sweep-arms.md` states operator discretion consistently across all lines; and `weekly-measurement-rider.md` states its no-automation sentence once on line 9.
- Lean shrink and hygiene: all seven files shrink strictly below baseline, committed net non-test harness lines are strictly negative (`cause_check.py lean-check` exits 0), and `skill_text_budget.py --check`, `check-no-em-dash.sh`, `scan-public-hygiene.sh`, and `skill_text_duplication.py` all pass cleanly.

**Done when:**
- All three tasks are checked `[x]` and all commands in `## Validation Commands` (including the post-commit `lean-check` block) exit 0.
- Every modified file shrinks strictly below its baseline byte size and preserves all out-of-scope sections intact.

## Review Scope

- `agents/skills/using-skills/SKILL.md`
- `agents/skills/tdd-guide/SKILL.md`
- `agents/skills/tdd-guide/java-kotlin.md`
- `agents/skills/unit-test-runner/maven.md`
- `agents/skills/update-stacked-branches/SKILL.md`
- `docs/maintenance/demoted-sweep-arms.md`
- `docs/maintenance/recurring-tasks/weekly-measurement-rider.md`

## Implementation Tasks

### Task 1: Replace stale exit pointer, incomplete key list, and restated recipe in `using-skills/SKILL.md`

**Files:** `agents/skills/using-skills/SKILL.md`

**Specification:**
1. **`## How to Add a New Skill` (lines 16-27, backlog finding 3):** keep the `## How to Add a New Skill` heading and replace lines 18-27 (the 10-line inline recipe and YAML fence that omits `LICENSE.txt` and description rules) with a single pointer line: `Follow the \`how-to-write-skills\` skill (\`agents/skills/how-to-write-skills/SKILL.md\`), which owns skill directory structure, frontmatter and description rules, and the mandatory \`LICENSE.txt\`.`
2. **`## Step 0: Repo agent facts (every session)` item 1 (line 33, backlog finding 2):** replace the partial inline key list (`plans_dir`, `reviews_dir`, `tmp_dir`, `backlog_dir`, `backlog_completed_dir`, `facts_path`, `bootstrap_version`, which omits required `metrics_dir`) with a pointer to `bootstrap-ai-playbook`'s single canonical list: ``1. **Read** `.ai-playbook/facts.md` when it exists; parse only the **opening** fenced TOML block for the required TOML keys defined by `bootstrap-ai-playbook` (`agents/skills/bootstrap-ai-playbook/SKILL.md`, Core Concepts) and any optional keys.``
3. **`## Proactive Usage Principles` item 10 `**Review loop**` (line 51, backlog finding 1):** remove the deleted `soften watchlist`, `design-simplicity covered the tip`, `comment-only corrections re-bind`, and `graded exit` clauses and replace item 10 with a concise pure pointer (avoiding a second inline summary of `review-loop` exit rules): ``10. **Review loop** - When the user asks to repeat review until clean on the current branch, invoke `review-loop` (exit criteria: `agents/skills/review-loop/SKILL.md` `## Cap and exit`); plan-scoped loops use `execute-plan` Phase 3 (`agents/skills/execute-plan/phase-3-review.md` Step 3.5).``
4. Leave all other headings and items in `agents/skills/using-skills/SKILL.md` untouched (including Step 0 items 2-4 and Proactive Usage Principles items 1-9 and 11-12).

**Observable acceptance witness:**
- `agents/skills/using-skills/SKILL.md` contains direct pointers to `agents/skills/how-to-write-skills/SKILL.md`, `agents/skills/bootstrap-ai-playbook/SKILL.md`, `agents/skills/review-loop/SKILL.md`, and `agents/skills/execute-plan/phase-3-review.md`, contains zero matches for `graded exit`, `soften watchlist`, `design-simplicity covered the tip`, `comment-only corrections re-bind`, `user-invocable: true`, or the partial key sequence `backlog_completed_dir`..`bootstrap_version`, and shrinks strictly below its 5,857-byte / 53-line baseline.

**Checklist:**
- [x] Replace `## How to Add a New Skill` body in `agents/skills/using-skills/SKILL.md` with the one-line pointer to `agents/skills/how-to-write-skills/SKILL.md`
- [x] Replace Step 0 item 1's partial key enumeration with the pointer to `agents/skills/bootstrap-ai-playbook/SKILL.md` (Core Concepts)
- [x] Update Proactive Usage Principles item 10 (`Review loop`) to a pure pointer to `agents/skills/review-loop/SKILL.md` `## Cap and exit` and `agents/skills/execute-plan/phase-3-review.md` Step 3.5, removing all stale `graded exit` prose
- [x] Verify Task 1 pins in `## Validation Commands` pass and file size is strictly below 5,857 B

### Task 2: Align TDD suite policy, failure-handling pointer, Maven Surefire flag, and `maven.md` scope split

**Files:** `agents/skills/tdd-guide/SKILL.md`, `agents/skills/tdd-guide/java-kotlin.md`, `agents/skills/unit-test-runner/maven.md`

**Specification:**
1. **`agents/skills/tdd-guide/SKILL.md` (`## Test Failure Handling`, lines 61-67, backlog finding 8):** keep the `## Test Failure Handling` heading and replace lines 63-67 (the bold header plus three restated bullets) with a concise pointer to `agent_workflow_guidelines.md` section 11 while retaining the user-escalation guard that section 11 does not own: `Fix every failing test on the current branch; never dismiss failures as pre-existing or unrelated (see \`agent_workflow_guidelines.md\` section 11). If a failure genuinely cannot be fixed in scope, report it to the user for decision.`
2. **`agents/skills/tdd-guide/SKILL.md` (`## Core TDD Cycle` step 4 line 25 and `## Test Execution Rules` line 88, backlog finding 4):**
   - Update line 25 from `4. **Verify Green**: Run all tests, confirm everything passes` to `4. **Verify Green**: Run tests per Test Execution Rules, confirm all pass`.
   - Update line 88 from unconditional full-suite execution per phase to gate on `test_suite_policy` per `coding_guidelines.md` section 44: `- Scope runs to the repo's \`test_suite_policy\` in \`.ai-playbook/facts.md\` (\`coding_guidelines.md\` section 44): run focused tests per phase and the full suite only as permitted, using the runner in the language files here.`
   - Keep line 89 (rerun affected tests after test/fixture edits) and all other sections of `tdd-guide/SKILL.md` intact.
3. **`agents/skills/tdd-guide/java-kotlin.md` (`## Test Execution`, lines 5-8, backlog finding 7):** remove the conflicting `-DfailIfNoTests=false` bullet and delegate Maven execution flags via a pure pointer to `unit-test-runner/maven.md` (without re-listing Maven flags in the consumer) while keeping concise selector idioms:
   - `- Run Maven tests via \`unit-test-runner\` (\`agents/skills/unit-test-runner/maven.md\`, which owns Maven JDK and execution flags)`
   - `- Selectors: \`-Dtest=ClassNameTest\` (class) or \`-Dtest=ClassNameTest#methodName\` (method)`
4. **`agents/skills/unit-test-runner/maven.md` (lines 19, 25, 35, backlog finding 5):** keep the line 3 split (`SKILL.md` owns request-scope classification and reporting; `maven.md` owns Maven lifecycle, selector, JDK, and Maven failure handoffs) and trim the three restated scope sentences:
   - Line 19: keep the Failsafe `verify`/`-Dit.test`, combined `-Dtest`+`-Dit.test`, and POM-verified Surefire-skip rules, and replace the final restated sentence (`If Surefire cannot be skipped safely, stop and report the conflict before running; do not execute unrelated unit tests or silently expand the requested scope.`) with `If Surefire cannot be skipped safely, follow [SKILL.md](SKILL.md) step 3.`
   - Line 25: delete the repeated integration-only placeholder sentence and full-suite scope-classification sentence, retaining only the Maven-specific details plus adapter-side zero-match reporting: `When combining \`-Dtest\` and \`-Dit.test\` in one \`verify\` command, report selected classes by Surefire and Failsafe plugin; apply the required JDK from \`## Determine the JDK\` to full-suite Maven commands too; if no matching Maven tests exist, report the gap per [SKILL.md](SKILL.md) step 3.`
   - Line 35: delete the restated behavior-broad mapping and gap-reporting line (`For behavior-broad selection, state how changed behavior maps to the chosen classes. If relevant tests cannot be found, or none exist, report the gap instead of silently narrowing scope.`).
   - Leave lines 37-58 (`## Report totals per module and aggregate`, `## Private image and service authentication`, and `## Examples`) and `-Dsurefire.failIfNoSpecifiedTests=false` on lines 16, 30, 51, and 57 byte-untouched.

**Observable acceptance witness:**
- `tdd-guide/SKILL.md` gates test execution on `test_suite_policy` (`coding_guidelines.md` section 44), delegates failure handling to `agent_workflow_guidelines.md` section 11 while retaining the user-escalation sentence, and removes the unconditional per-phase full-suite rule; `tdd-guide/java-kotlin.md` contains zero `failIfNoTests` matches and points cleanly to `agents/skills/unit-test-runner/maven.md`; `unit-test-runner/maven.md` keeps `-Dsurefire.failIfNoSpecifiedTests=false`, delegates scope conflicts and zero-match gaps to `[SKILL.md](SKILL.md) step 3`, drops the restated scope sentences, and preserves lines 37-58 intact; and all three files shrink strictly below their baseline byte counts.

**Checklist:**
- [x] Replace `## Test Failure Handling` body in `agents/skills/tdd-guide/SKILL.md` with the concise pointer to `agent_workflow_guidelines.md` section 11 plus the retained user-escalation sentence
- [x] Update `tdd-guide/SKILL.md` line 25 (`Verify Green`) and line 88 (`## Test Execution Rules`) to gate suite scope on `test_suite_policy` (`coding_guidelines.md` section 44)
- [x] Replace `tdd-guide/java-kotlin.md` lines 5-8 to drop `-DfailIfNoTests=false` and point purely to `agents/skills/unit-test-runner/maven.md`
- [x] Trim `unit-test-runner/maven.md` lines 19, 25, and 35 to remove `SKILL.md`-owned scope restatements while keeping Maven JDK/plugin/zero-match rules and lines 37-58 verbatim
- [x] Verify Task 2 pins in `## Validation Commands` pass and all three files shrink strictly below their baseline byte sizes

### Task 3: Deduplicate `update-stacked-branches/SKILL.md`, reword `demoted-sweep-arms.md`, and remove duplicate sentence in `weekly-measurement-rider.md`

**Files:** `agents/skills/update-stacked-branches/SKILL.md`, `docs/maintenance/demoted-sweep-arms.md`, `docs/maintenance/recurring-tasks/weekly-measurement-rider.md`

**Specification:**
1. **`agents/skills/update-stacked-branches/SKILL.md` (backlog finding 6):** keep Hard rule 3 (line 30), Hard rule 5 (line 32), and the `### Choose method` table as the single canonical home for the `explicit rebase -> Method C, no squash unless separately requested` rule pair, and remove the redundant restatements at the six surrounding sites (reconciling all eight live spans; origin row's 9th listed span on line 169, `**Promoted-commit continuation boundary.**`, was verified to carry no Method C/no-squash restatement and is preserved untouched):
   - Frontmatter lines 7-8: replace `An explicit request to run \`git rebase\` uses this skill's separate bottom-up rebase procedure, never its merge-based procedure.` with `Supports bottom-up \`git rebase\` when explicitly requested.` (keeps model discovery trigger without restating the no-merge rule).
   - `## Routing Boundary` line 21: replace `**This skill**, Method C (bottom-up rebase; retains child commits by default unless squash is separately requested)` with `**This skill**, Method C (bottom-up rebase; see Hard rules 3 and 5)`.
   - `### Choose method` line 100 and table (lines 102-107): replace the three-sentence restated paragraph on line 100 with `Select the method per Hard rules 3 and 5:` and add Method C as the first row of the table: `| Explicit \`git rebase\` request (Hard rule 3) | **C: explicit rebase** (bottom-up; squash per Hard rule 5) |`.
   - `### Method C: Explicit rebase` line 151: delete the restated condition `Use only when the user requests \`git rebase\`. ` so the paragraph opens directly with `Rebase each child onto its updated parent, bottom-up, so each branch replays only its own commits.`
   - `### Method C: Explicit rebase` line 165: replace `Do not squash this result unless the user separately requested a squash. If requested, finish and verify the rebase first, then follow Method C's squash arm below before updating the next child.` with `If squash was separately requested (Hard rule 5), finish and verify the rebase first, then run Optional squash below before updating the next child.`
   - `### Optional squash` line 173: replace `For Method C, squash only when separately requested, after the rebase succeeds and before advancing to the next child; this preserves the rebased tree while replacing that branch's commit series with one commit.` with `For Method C, run per Hard rule 5 only after the rebase verifies and before advancing to the next child.`
   - Keep Hard rules 3 and 5, line 14's definitions and unsafe-state ask rule, and `Promoted-commit subcase` / `Promoted-commit continuation boundary` (lines 167-169) untouched.
2. **`docs/maintenance/demoted-sweep-arms.md` (lines 4, 6-7, 9, 12-13, backlog finding 9):** reword consistently to operator-only on-demand execution while shrinking below the 980-byte baseline (preserving the file's ~78-column wrapping):
   - Line 4: change `periodic survey arms` to `on-demand advisories`.
   - Lines 6-7: replace `Each arm runs on survey cadence at the operator's or the loop's discretion; neither ever gates a done run.` with `Each arm runs on demand at the operator's discretion, outside the automated survey; neither ever gates a done run.`
   - Lines 9 and 13: remove the leading `On survey, ` prefix on both bullets (`Scan the repository...` and `Audit that findings...`) and tighten line 12 from `weekly survey cycle` to `weekly cycle`.
3. **`docs/maintenance/recurring-tasks/weekly-measurement-rider.md` (lines 9 and 15, backlog finding 10):** keep `The rider never creates an automation, never registers a hook, and never adds a crontab entry.` at the end of line 9 and delete the verbatim duplicate sentence at the end of line 15.

**Observable acceptance witness:**
- `update-stacked-branches/SKILL.md` keeps Hard rules 3 and 5 plus the Method C row in `### Choose method` and the `Promoted-commit subcase` intact while dropping all six redundant restatement spans; `demoted-sweep-arms.md` removes the false loop-discretion and automated-survey claims across lines 4-13 and shrinks strictly below 980 bytes; `weekly-measurement-rider.md` retains the no-automation sentence on line 9 and drops line 15's duplicate; and all three files shrink strictly below their baseline byte counts with committed net harness lines strictly negative.

**Checklist:**
- [x] Trim the six redundant Method C / no-squash restatements in `agents/skills/update-stacked-branches/SKILL.md` and add the Method C row to `### Choose method`, preserving Hard rules 3/5 and `Promoted-commit subcase`
- [x] Reword `docs/maintenance/demoted-sweep-arms.md` lines 4, 6-7, 9, and 12-13 consistently to operator-only on-demand execution and verify file size is strictly below 980 B
- [x] Delete the duplicate no-automation sentence on line 15 of `docs/maintenance/recurring-tasks/weekly-measurement-rider.md`, retaining line 9's copy
- [x] Run the working-tree checks in `## Validation Commands`, commit the task edits, then run the post-commit `cause_check.py lean-check` guard block and confirm all checks exit 0

## Validation Commands

```bash
set -euo pipefail

REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"

expect_no_match() {
  local pattern="$1" file="$2" rc=0
  grep -nE "$pattern" "$file" || rc=$?
  case "$rc" in
    1) return 0 ;;
    0) echo "FAIL: forbidden pattern '$pattern' found in $file" >&2; return 1 ;;
    *) echo "FAIL: grep error (rc=$rc) on $file" >&2; return "$rc" ;;
  esac
}

# Task 1: using-skills/SKILL.md (findings 1, 2, 3)
expect_no_match 'user-invocable: [t]rue' agents/skills/using-skills/SKILL.md
grep -qF 'agents/skills/how-to-write-skills/SKILL.md' agents/skills/using-skills/SKILL.md
expect_no_match 'backlog_completed_dir.*facts_path.*bootstrap_[v]ersion' agents/skills/using-skills/SKILL.md
grep -qF 'agents/skills/bootstrap-ai-playbook/SKILL.md' agents/skills/using-skills/SKILL.md
expect_no_match 'graded [e]xit|soften [w]atchlist|design-simplicity covered the [t]ip|comment-only corrections [r]e-bind' agents/skills/using-skills/SKILL.md
grep -qF 'agents/skills/review-loop/SKILL.md' agents/skills/using-skills/SKILL.md
grep -qF 'agents/skills/execute-plan/phase-3-review.md' agents/skills/using-skills/SKILL.md
test "$(wc -c < agents/skills/using-skills/SKILL.md)" -lt 5857

# Task 2: tdd-guide/SKILL.md, tdd-guide/java-kotlin.md, unit-test-runner/maven.md (findings 4, 5, 7, 8)
expect_no_match 'Fix ALL failing [t]ests' agents/skills/tdd-guide/SKILL.md
tr -d '`' < agents/skills/tdd-guide/SKILL.md | grep -qF 'agent_workflow_guidelines.md section 11'
grep -qF 'report it to the user for decision' agents/skills/tdd-guide/SKILL.md
expect_no_match 'full project test suite at each TDD [p]hase' agents/skills/tdd-guide/SKILL.md
expect_no_match 'Verify Green\*\*: Run all [t]ests' agents/skills/tdd-guide/SKILL.md
grep -qF 'test_suite_policy' agents/skills/tdd-guide/SKILL.md
tr -d '`' < agents/skills/tdd-guide/SKILL.md | grep -qF 'coding_guidelines.md section 44'
test "$(wc -c < agents/skills/tdd-guide/SKILL.md)" -lt 6209

expect_no_match 'failIfNo[T]ests' agents/skills/tdd-guide/java-kotlin.md
grep -qF 'agents/skills/unit-test-runner/maven.md' agents/skills/tdd-guide/java-kotlin.md
test "$(wc -c < agents/skills/tdd-guide/java-kotlin.md)" -lt 1084

expect_no_match 'do not execute unrelated unit tests or silently expand the requested [s]cope' agents/skills/unit-test-runner/maven.md
expect_no_match 'replace the Surefire-skip [p]laceholder' agents/skills/unit-test-runner/maven.md
expect_no_match 'For full-suite requests, keep the documented command and selectors [u]nchanged' agents/skills/unit-test-runner/maven.md
expect_no_match 'For behavior-broad selection, state how changed behavior maps to the chosen [c]lasses' agents/skills/unit-test-runner/maven.md
grep -qF 'follow [SKILL.md](SKILL.md) step 3' agents/skills/unit-test-runner/maven.md
grep -qF 'report the gap per [SKILL.md](SKILL.md) step 3' agents/skills/unit-test-runner/maven.md
grep -qF '## Determine the JDK' agents/skills/unit-test-runner/maven.md
grep -qF -- '-Dsurefire.failIfNoSpecifiedTests=false' agents/skills/unit-test-runner/maven.md
grep -qF '## Report totals per module and aggregate' agents/skills/unit-test-runner/maven.md
grep -qF '## Private image and service authentication' agents/skills/unit-test-runner/maven.md
grep -qF '## Examples' agents/skills/unit-test-runner/maven.md
test "$(wc -c < agents/skills/unit-test-runner/maven.md)" -lt 5535

# Task 3: update-stacked-branches/SKILL.md, demoted-sweep-arms.md, weekly-measurement-rider.md (findings 6, 9, 10)
expect_no_match 'separate bottom-up rebase procedure, never its merge-based [p]rocedure' agents/skills/update-stacked-branches/SKILL.md
expect_no_match 'retains child commits by default unless squash is separately [r]equested' agents/skills/update-stacked-branches/SKILL.md
expect_no_match 'Do not use Methods A/B or squash as substitutes for the requested [r]ebase' agents/skills/update-stacked-branches/SKILL.md
expect_no_match 'Use only when the user requests `git [r]ebase`' agents/skills/update-stacked-branches/SKILL.md
expect_no_match 'Do not squash this result unless the user separately requested a [s]quash' agents/skills/update-stacked-branches/SKILL.md
expect_no_match 'squash only when separately requested, after the rebase [s]ucceeds' agents/skills/update-stacked-branches/SKILL.md
grep -qF '| Explicit `git rebase` request (Hard rule 3) |' agents/skills/update-stacked-branches/SKILL.md
grep -qF 'Explicit rebase requests use Method C.' agents/skills/update-stacked-branches/SKILL.md
grep -qF 'For an explicit rebase request, do not squash unless the user separately asks to squash.' agents/skills/update-stacked-branches/SKILL.md
grep -qF 'Promoted-commit subcase' agents/skills/update-stacked-branches/SKILL.md
test "$(wc -c < agents/skills/update-stacked-branches/SKILL.md)" -lt 15995

expect_no_match "at the operator's or the loop'[s]|periodic survey [a]rms|On [s]urvey," docs/maintenance/demoted-sweep-arms.md
tr '\n' ' ' < docs/maintenance/demoted-sweep-arms.md | tr -s ' ' | grep -qF 'outside the automated survey'
test "$(wc -c < docs/maintenance/demoted-sweep-arms.md)" -lt 980

test "$(grep -cF 'The rider never creates an automation, never registers a hook, and never adds a crontab entry.' docs/maintenance/recurring-tasks/weekly-measurement-rider.md)" -eq 1
sed -n '9p' docs/maintenance/recurring-tasks/weekly-measurement-rider.md | grep -qF 'The rider never creates an automation, never registers a hook, and never adds a crontab entry.'
! sed -n '15p' docs/maintenance/recurring-tasks/weekly-measurement-rider.md | grep -qF 'The rider never creates an automation, never registers a hook, and never adds a crontab entry.'
test "$(wc -c < docs/maintenance/recurring-tasks/weekly-measurement-rider.md)" -lt 4786

# Repo gates: em-dash hygiene, public hygiene (all 7 files fail-closed), skill text budget, duplication
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file \
  agents/skills/using-skills/SKILL.md \
  agents/skills/tdd-guide/SKILL.md \
  agents/skills/tdd-guide/java-kotlin.md \
  agents/skills/unit-test-runner/maven.md \
  agents/skills/update-stacked-branches/SKILL.md \
  docs/maintenance/demoted-sweep-arms.md \
  docs/maintenance/recurring-tasks/weekly-measurement-rider.md
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh --files \
  docs/maintenance/demoted-sweep-arms.md \
  docs/maintenance/recurring-tasks/weekly-measurement-rider.md
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 scripts/skill_text_duplication.py \
  agents/skills/using-skills/SKILL.md \
  agents/skills/tdd-guide/SKILL.md \
  agents/skills/tdd-guide/java-kotlin.md \
  agents/skills/unit-test-runner/maven.md \
  agents/skills/update-stacked-branches/SKILL.md \
  docs/maintenance/demoted-sweep-arms.md \
  docs/maintenance/recurring-tasks/weekly-measurement-rider.md

# Post-commit lean-check (run after committing the task edits so git diff main..HEAD covers all harness changes)
git diff --quiet -- agents/ scripts/ AGENTS.md
git diff --cached --quiet -- agents/ scripts/ AGENTS.md
test "$(git merge-base main HEAD)" != "$(git rev-parse HEAD)"
scripts/py_guard.sh python3 scripts/cause_check.py lean-check \
  --repo . \
  --base "$(git merge-base main HEAD)" \
  --head HEAD \
  --plan docs/history/plans/2026-12-02-skill-review-skill-stale-pointer-and-restatement-debt.md
```

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-24-skill-review-skill-stale-pointer-and-restatement-debt.md`: completed and deleted on 2026-12-03 when this plan executed and archived.
