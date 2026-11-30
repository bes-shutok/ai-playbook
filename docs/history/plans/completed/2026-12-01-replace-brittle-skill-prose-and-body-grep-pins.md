# Plan: Retire brittle skill-prose layout pins and redundant source-body grep tests

Backlog origin: docs/history/backlog/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md
Driving force: simplicity
Surface: agents/skills/maintenance/tests/test_friction_audit_quant.py, scripts/test_maintenance_d17_continuation_scenarios.py, scripts/test_maintenance_fire_outcomes.py, scripts/test_review_contract_impact_closure.py, scripts/test_review_agent_doors.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-30-brittle-prose-pin-recurrence.md
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-replace-brittle-skill-prose-and-body-grep-pins-r*.md
Execution budget: 1h total, largest task 0.5h
Executed: yes (4822dcccfb698e46e2f91510b43552ead2517b90)

## Terms

- Source-body grep test: a test that reads raw Python source text (either a production script or the test file itself) with regex or substring checks instead of executing runtime behavior.
- Layout pin: a test assertion that binds skill Markdown to exact paragraph order, blank-line adjacency, fence-tail placement, or a hardcoded heading string.
- Prose-echo pin: a test assertion that compares natural-language skill sentences byte for byte when no runtime script parses those sentences.
- Behavioral streaming check: a test that runs the real log or store scanner under Python `tracemalloc` to bound peak traced memory.
- Pattern registry: the review-agent `Pattern:` identifier checks in `scripts/test_review_agent_doors.py`.
- Maintenance scenario suite: `scripts/test_maintenance_d17_continuation_scenarios.py`, which pairs executable `quota_window_probe`, `rearm_on_touch`, and `scan-public-hygiene.sh` checks with prose-echo tests.

## Why

Routine skill prose edits kept failing unrelated test assertions that checked document layout, byte-for-byte wording, import-time Markdown prefix extractors, or raw Python source text instead of runtime behavior. Those document-shape checks caused repeated repair churn across the skill test suites (`e84730423`, `c7f511f81`, and the 2026-11-26 import-time suite failure) without catching functional bugs.

## Gist & Examples

TLDR: Delete redundant source-body grep tests, import-time Markdown extractors, and prose-echo or layout pins across five test suites to stop skill-edit churn without losing behavioral or pattern-registry checks, improving simplicity.

- Before: Rewording a maintenance sentence or moving a bullet crashes `scripts/test_maintenance_d17_continuation_scenarios.py` at import time or fails byte-for-byte prose-echo and layout assertions; refactoring `_scan_logs` or renaming a census test trips source-body grep tests even when `tracemalloc` streaming and CLI tests pass; a separate review fixture pins exact Markdown headings and prose lines.
- After: Routine wording edits to maintenance and review-agent Markdown pass without prose-echo or layout failures; the friction-audit suite relies on its `tracemalloc` behavioral streaming checks; the maintenance scenario suite keeps only its four executable script checks (`quota_window_probe`, `rearm_on_touch`, `scan-public-hygiene.sh`); the fire-outcomes suite drops its prose-echo and self-source naming checks; and the two contract-impact pattern IDs live in the canonical pattern registry while the one-off fixture file is deleted.
- Edge cases: `scripts/test_check_adhoc_panel_receipts.py` (`test_carries_covered_shape_pin`) stays untouched because it unit-tests `carries_covered_shape()` against commit-message strings rather than reading skill Markdown. Non-target tests in the four surviving modified files stay frozen.

## Outcome

Skill prose clarifications no longer trigger false test failures from import-time Markdown extractors, layout pins, prose-echo pins, or redundant source-body grep tests.

- The friction-audit test suite enforces streaming memory bounds through its behavioral streaming checks alone, without regex-scraping `_scan_logs` source text.
- The maintenance scenario suite drops its entire module-level Markdown extractor and prose-echo layer (12 prose-echo tests plus prose assertions in the guard tests) while keeping all four executable script checks active.
- The fire-outcomes suite drops two brittle tests (one prose-echo pin and one source-body grep test over test function names) while keeping all 107 behavioral CLI, SQLite, state-file, memory-index, concurrency, and census tests passing.
- The review-agent pattern registry drops one hardcoded heading pin, absorbs the two contract-impact pattern-ID checks, and retires the separate five-test prose-echo fixture file completely.

Gate delta: simplifies existing test suites by deleting one five-test prose fixture file, 16 brittle test functions (net 15 fewer across the four edited suites after adding the consolidated pattern-ID check), module-level Markdown extractors, and prose-echo assertions; adds no gate, refusal, caller duty, or state field.

## Assumptions

- `scripts/test_check_adhoc_panel_receipts.py` stays untouched; basis: direct inspection of lines 104-108 shows `test_carries_covered_shape_pin` tests `mod.carries_covered_shape()` against four commit-message strings (a real Python script-parsing contract, not a prose-echo pin).
- Consolidating `documentation#missing-contract-impact-replay` and `consistency#stale-schema-source-reference` into `scripts/test_review_agent_doors.py` uses direct `lens_text(...)` substring checks rather than `pattern_section()`; basis: `agents/skills/review-agents/documentation.md:107` and `agents/skills/review-agents/consistency.md:43` use inline `pattern` backtick syntax rather than a `Pattern:` line, and skill Markdown files remain untouched.
- No active test, script, or runner configuration imports or invokes any deleted test function or `scripts/test_review_contract_impact_closure.py`; basis: repository-wide `git grep` matched only their own definitions and completed historical plans.
- Per-file change inventory (base `db98dc6d5`): Task 1 edits only `agents/skills/maintenance/tests/test_friction_audit_quant.py` (delete `test_scan_logs_body_holds_no_whole_file_read`), `scripts/test_maintenance_d17_continuation_scenarios.py` (remove all Markdown loads, extractor helpers, `SITES`, `SCENARIOS`, `active_deny_patterns`, `MaintenanceD17ScenarioAgreementTest` prose methods, prose-substring checks in `MaintenanceD17GuardCompositionTest`, and unused `re` import, while keeping all four executable script checks self-contained), and `scripts/test_maintenance_fire_outcomes.py` (delete `test_read_side_suppression_clause_pinned_in_skill_text` with its lines 1323-1326 banner and lines 27-28 docstring clause, plus `test_census_cells_carry_the_pinned_selector_token`, keeping the lines 2870-2876 census-matrix banner); Task 2 edits `scripts/test_review_agent_doors.py` (delete `test_relocatable_inventory_heading_pinned` and add `test_contract_impact_patterns_declared` for the two moved pattern IDs) and deletes `scripts/test_review_contract_impact_closure.py`; all other tests, `scripts/test_check_adhoc_panel_receipts.py`, production scripts, and skill Markdown files are frozen.

Decision points requiring a grill: retirement breadth across the named suites: Option 1 approved ("ok, next"), source docs/history/questions/2026-11-30-brittle-prose-pin-recurrence.md, date 2026-11-30, affected sections Tasks 1-2 and Review Scope; scripts/test_check_adhoc_panel_receipts.py disposition: keep untouched as a real script-parsing unit test (simpler-design comparison: deleting it would drop unit coverage of carries_covered_shape), source direct file inspection under standing maintenance authorization, date 2026-12-01, affected sections Assumptions and Review Scope; scripts/test_review_contract_impact_closure.py consolidation: move its two pattern-ID checks into scripts/test_review_agent_doors.py and delete the one-off prose fixture (simpler-design comparison: keeping lines 32-73 leaves two hardcoded heading pins and two prose-echo methods in a parallel fixture), source r1 F5 review and git grep verification under standing maintenance authorization, date 2026-12-01, affected sections Task 2 and Review Scope.

## Evaluation Criteria

**Quality dimensions:**

- Maintainability: no retired prose-echo pin, layout pin, import-time Markdown extractor, or source-body grep test remains in the five scoped test suites, and `scripts/test_review_contract_impact_closure.py` is deleted.
- Behavioral retention: every behavioral streaming check, executable maintenance-script check, CLI/SQLite fire-outcome check, and review-agent pattern-registry check stays active and passing.
- Scope integrity: zero production scripts or skill Markdown files change; `scripts/test_check_adhoc_panel_receipts.py` remains unchanged.

**Done when:**

- Task 1 and Task 2 changes land cleanly and the focused test battery across the five surviving suites passes with zero failures (145 collected tests, down from 165).
- Direct execution of `scripts/test_review_agent_doors.py` exits 0 with 16 passing tests.
- The retirement verification check confirms all retired extractors, prose-echo pins, source-body grep tests, and the deleted fixture file are absent while all retained behavioral and pattern-registry checks stay present, and the scope-integrity check confirms only the five scoped test files changed.

**Ship when:**

- The patch lands on the local repository base. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Tests:**
- `agents/skills/maintenance/tests/test_friction_audit_quant.py` (Task 1): only `test_scan_logs_body_holds_no_whole_file_read`; all other methods in this file are frozen, reject any review finding that touches them.
- `scripts/test_maintenance_d17_continuation_scenarios.py` (Task 1): module-level Markdown loads, extractor helpers, `SITES`, `SCENARIOS`, `active_deny_patterns`, `MaintenanceD17ScenarioAgreementTest`, prose assertions in `MaintenanceD17GuardCompositionTest`, module docstring, and moving `test_hygiene_scan_reports_no_hit_for_this_file` into `MaintenanceD17GuardCompositionTest`; the behavioral logic of `test_quota_headroom_and_wall_verdicts_feed_the_d17_loop`, `test_quota_core_forbids_host_reads_writes_and_transports`, `test_hygiene_scan_reports_no_hit_for_this_file`, and `test_rearm_parent_ok_fixture_is_loop_liveness_input` is frozen, reject any review finding that alters it.
- `scripts/test_maintenance_fire_outcomes.py` (Task 1): only `test_read_side_suppression_clause_pinned_in_skill_text`, its separator comment at lines 1323-1326, its module-docstring clause at lines 27-28, and `test_census_cells_carry_the_pinned_selector_token`; all other functions and banners (including lines 2870-2876) in this file are frozen, reject any review finding that touches them.
- `scripts/test_review_contract_impact_closure.py` (Task 2) *(deleted)*
- `scripts/test_review_agent_doors.py` (Task 2): only deleting `test_relocatable_inventory_heading_pinned` and adding `test_contract_impact_patterns_declared`; all other methods in this file are frozen, reject any review finding that touches them.

**Plan-related extension:** include another test file only if validation shows an import or caller regression caused by deleting one of the retired tests or `scripts/test_review_contract_impact_closure.py`.

**Out of scope; reject unless plan-related:**
- `scripts/test_check_adhoc_panel_receipts.py`; audited and confirmed to test `carries_covered_shape()` behavior directly rather than skill prose.
- All production scripts under `scripts/` and `agents/skills/maintenance/scripts/`; this plan retires brittle tests only.
- All skill Markdown files under `agents/skills/`; no prose changes are part of this plan.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest \
  agents/skills/maintenance/tests/test_friction_audit_quant.py \
  scripts/test_maintenance_d17_continuation_scenarios.py \
  scripts/test_maintenance_fire_outcomes.py \
  scripts/test_review_agent_doors.py \
  scripts/test_check_adhoc_panel_receipts.py -q
scripts/py_guard.sh python3 scripts/test_review_agent_doors.py
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import subprocess, sys

base = sys.argv[1]
failures = []

if Path("scripts/test_review_contract_impact_closure.py").exists():
    failures.append("scripts/test_review_contract_impact_closure.py still exists")

checks = [
    ("agents/skills/maintenance/tests/test_friction_audit_quant.py",
     ["def test_scan_logs_body_holds_no_whole_file_read"],
     ["def test_scan_logs_releases_lines_while_streaming", "def test_store_scan_releases_rows_while_streaming"]),
    ("scripts/test_maintenance_d17_continuation_scenarios.py",
     ["class MaintenanceD17ScenarioAgreementTest", "SCENARIOS = {", "SITES = {", "quota_clause_by_verdict", "liveness_clause_by_verdict", "agents/skills/maintenance/", "docs/maintenance/operator-directives.md", "def heading_section(", "def paragraph(", "def paragraph_or_absent(", "def bullet(", "def bullet_or_absent(", "def active_deny_patterns("],
     ["class MaintenanceD17GuardCompositionTest", "def test_quota_headroom_and_wall_verdicts_feed_the_d17_loop", "def test_quota_core_forbids_host_reads_writes_and_transports", "def test_hygiene_scan_reports_no_hit_for_this_file", "def test_rearm_parent_ok_fixture_is_loop_liveness_input"]),
    ("scripts/test_maintenance_fire_outcomes.py",
     ["def test_read_side_suppression_clause_pinned_in_skill_text", "def test_census_cells_carry_the_pinned_selector_token", "skill-text read-side suppression clause witness", "Skill-text witness:"],
     ["def test_census_cli_dispatch_reports_members_and_unwired", "Census classification matrix"]),
    ("scripts/test_review_agent_doors.py",
     ["def test_relocatable_inventory_heading_pinned"],
     ["def test_contract_impact_patterns_declared", "documentation#missing-contract-impact-replay", "consistency#stale-schema-source-reference", "def test_prose_relocatable_identifier_inventory_declared", "def test_typed_catalog_enumeration_door_declared"]),
    ("scripts/test_check_adhoc_panel_receipts.py",
     [],
     ["def test_carries_covered_shape_pin"]),
]
for rel, forbidden, required in checks:
    text = Path(rel).read_text(encoding="utf-8")
    for token in forbidden:
        if token in text:
            failures.append(f"{rel}: retired token still present: {token}")
    for token in required:
        if token not in text:
            failures.append(f"{rel}: retained token missing: {token}")

allowed = {
    "agents/skills/maintenance/tests/test_friction_audit_quant.py",
    "scripts/test_maintenance_d17_continuation_scenarios.py",
    "scripts/test_maintenance_fire_outcomes.py",
    "scripts/test_review_contract_impact_closure.py",
    "scripts/test_review_agent_doors.py",
}
diff_out = subprocess.check_output(["git", "diff", "--name-only", base], text=True)
changed = [p for p in diff_out.splitlines() if p.strip() and not p.startswith("docs/history/")]
unexpected = sorted(set(changed) - allowed)
if unexpected:
    failures.append(f"out-of-scope paths changed: {unexpected}")

if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("pin-retirement check: PASS")
PY
git diff --quiet "$BASE" -- scripts/test_check_adhoc_panel_receipts.py
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- \
  agents/skills/maintenance/tests/test_friction_audit_quant.py \
  scripts/test_maintenance_d17_continuation_scenarios.py \
  scripts/test_maintenance_fire_outcomes.py \
  scripts/test_review_agent_doors.py
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Retire source-body grep tests, import-time Markdown extractors, and prose-echo pins in maintenance test suites

Context surface: Terms, `## Assumptions`, and the three maintenance test suites listed below.

Files:
- `agents/skills/maintenance/tests/test_friction_audit_quant.py`
- `scripts/test_maintenance_d17_continuation_scenarios.py`
- `scripts/test_maintenance_fire_outcomes.py`

Primary class anchors:
- `FrictionAuditQuantTest` in `agents/skills/maintenance/tests/test_friction_audit_quant.py`
- `MaintenanceD17GuardCompositionTest` in `scripts/test_maintenance_d17_continuation_scenarios.py`
- `test_read_side_suppression_clause_pinned_in_skill_text` in `scripts/test_maintenance_fire_outcomes.py`
- `test_census_cells_carry_the_pinned_selector_token` in `scripts/test_maintenance_fire_outcomes.py`

- [x] `FrictionAuditQuantTest` deletes `test_scan_logs_body_holds_no_whole_file_read`: given the removed source-body grep test, expects `test_scan_logs_releases_lines_while_streaming` and `test_store_scan_releases_rows_while_streaming` to remain present and pass under `tracemalloc` with zero unused imports left behind [class: IMPLEMENTATION_REQUIRED]
- [x] `scripts/test_maintenance_d17_continuation_scenarios.py` retires its entire verbatim prose-echo layer: deletes the 11 module-level Markdown `.read_text(...)` loads, the five Markdown extractor helpers (`heading_section`, `paragraph`, `paragraph_or_absent`, `bullet`, `bullet_or_absent`), the 33 module-level Markdown span extractors (lines 87-121), `SITES`, `SCENARIOS`, `active_deny_patterns`, the unused `re` import, `MaintenanceD17ScenarioAgreementTest` (its 12 prose-echo test methods), and the prose-substring assertions (`quota_clause_by_verdict`, `liveness_clause_by_verdict`, `CONTINUE_LOOP`) inside `MaintenanceD17GuardCompositionTest`; moves `test_hygiene_scan_reports_no_hit_for_this_file` into `MaintenanceD17GuardCompositionTest` with a self-contained `tempfile.TemporaryDirectory()` for its temporary patterns file and updates the module docstring; given any wording edit to maintenance skill Markdown, expects the suite to import and execute its four script tests (`test_quota_headroom_and_wall_verdicts_feed_the_d17_loop`, `test_quota_core_forbids_host_reads_writes_and_transports`, `test_hygiene_scan_reports_no_hit_for_this_file`, `test_rearm_parent_ok_fixture_is_loop_liveness_input`) cleanly without reading any Markdown file [class: IMPLEMENTATION_REQUIRED]
- [x] `scripts/test_maintenance_fire_outcomes.py` deletes `test_read_side_suppression_clause_pinned_in_skill_text` together with its separator comment at lines 1323-1326, removes `the skill-text read-side suppression clause witness,` from the module docstring at lines 27-28, and deletes `test_census_cells_carry_the_pinned_selector_token` while preserving the census-matrix banner at lines 2870-2876: given their removal, expects all 107 behavioral CLI, SQLite, state-file, memory-index, concurrency, and census tests to stay intact and pass [class: IMPLEMENTATION_REQUIRED]
- [x] Run focused `pytest` over the three maintenance suites under `scripts/py_guard.sh` and confirm zero failures with 121 collected tests (down from 136: 10 in `test_friction_audit_quant.py`, 4 in `test_maintenance_d17_continuation_scenarios.py`, 107 in `test_maintenance_fire_outcomes.py`) and all behavioral checks passing [class: REPOSITORY_TEST]
- [x] Commit: `tests: retire prose-echo, extractor, and source-grep pins in maintenance suites` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Consolidate review-agent pattern IDs and retire the heading-pin and one-off prose fixture

Context surface: Terms, `## Assumptions`, and the two review-agent test suites listed below.

Files:
- `scripts/test_review_contract_impact_closure.py` *(deleted)*
- `scripts/test_review_agent_doors.py`

Primary class anchors:
- `ReviewAgentDoorsTest` in `scripts/test_review_agent_doors.py`

- [x] `ReviewAgentDoorsTest` deletes `test_relocatable_inventory_heading_pinned` and adds `test_contract_impact_patterns_declared` asserting `documentation#missing-contract-impact-replay` is present in `lens_text("documentation.md")` and `consistency#stale-schema-source-reference` is present in `lens_text("consistency.md")` (direct substring checks, without `pattern_section()` and without modifying skill Markdown): given the consolidated registry, expects `test_prose_relocatable_identifier_inventory_declared`, `test_contract_impact_patterns_declared`, and all other door-pattern registry checks to pass when running `python3 scripts/test_review_agent_doors.py` (16 tests passing) [class: IMPLEMENTATION_REQUIRED]
- [x] Delete `scripts/test_review_contract_impact_closure.py` completely: given its deletion after moving its two pattern-ID checks above, expects zero hardcoded heading pins or prose-echo tests to remain for contract-impact closure and zero import or runner regressions [class: IMPLEMENTATION_REQUIRED]
- [x] Verify `scripts/test_check_adhoc_panel_receipts.py` has zero diff against `$BASE` (`test_carries_covered_shape_pin` kept untouched as a real script-parsing test) and run the full `## Validation Commands` block cleanly with exit 0 (145 collected tests across the five surviving suites) [class: REPOSITORY_TEST]
- [x] Commit: `tests: consolidate review-agent pattern registry and retire prose fixture` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- Former origin: `docs/history/backlog/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md` (completed and deleted in the archive commit on 2026-12-01).

## Disposition of question file

- Question file: `docs/history/questions/2026-11-30-brittle-prose-pin-recurrence.md` -> moved to `docs/history/questions/answered/2026-11-30-brittle-prose-pin-recurrence.md` (`for: []`, no remaining live entries).
- Resolution: `operator`
- Operator answer: `"ok, next"`
- Deciding commit: `1e6aaac3e` (`question: record the operator's answer on the brittle prose pin recurrence`)
