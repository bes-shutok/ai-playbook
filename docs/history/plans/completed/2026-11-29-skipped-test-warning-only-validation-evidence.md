# Plan: Report skipped-test increases as non-blocking validation warnings

Backlog origin: docs/history/backlog/2026-11-06-execute-plan-skipped-tests-pass-as-validation-evidence.md
Driving force: code-quality
Surface: agents/skills/unit-test-runner/SKILL.md, agents/skills/unit-test-runner/maven.md, agents/skills/execute-plan/invocation-and-orchestration.md, agents/skills/execute-plan/agent-logs.md, agents/skills/execute-plan/runtime-contract.md, agents/skills/execute-plan/subagent-prompts.md, agents/skills/execute-plan/implementation-loop.md, agents/skills/execute-plan-stack/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/2026-11-28-skipped-test-warning-only-stage.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-skipped-test-warning-only-validation-evidence-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 1.5h
Executed: yes (df454de4f pre-squash branch tip)

## Terms

- **Skipped total:** the number of tests the runner reports as skipped in one validation run.
- **Baseline:** the skipped total expected for a comparable validation scope.
- **Policy-selected validation:** a repository-standard, plan-specific, or focused regression run selected by the target project's suite policy.
- **Comparable scope:** the same policy-selected test selection and module set at two boundaries; a module-level comparison also requires the same module identity. Compare module totals and the aggregate total independently.
- **focused-never-full:** the target policy that uses plan-specific validation, focused regression suites, and named gates without running the whole repository suite.
- **Phase 2:** execute-plan's final completion-validation phase after all plan tasks are complete.
- **Warning-only:** a reported concern that does not change a passing command or boundary into a failure.
- **False-green:** a successful validation result that hides tests the expected suite did not execute.

## Why

A policy-selected validation can exit successfully while skipping tests, leaving its report looking green even though less coverage ran. The shared reporting and execution evidence do not require skipped totals or compare them with an expected baseline, so consumers must notice the change by hand.

## Gist & Examples

TLDR: report skipped-test totals and warn on increases, protecting code quality while preserving passing boundaries.

**Before:** a validation reports success and a test count, but the workflow can miss a rise in skipped tests.

**After:** the report records run, failure, error, and skipped totals for policy-selected validations, compares matching test selections and module scopes, and warns if any module or aggregate skipped total increases without changing a passing result.

**Edge cases:** Maven multi-module reports include each module and the aggregate; the first boundary for each test-selection/module-scope pair uses the project's documented baseline or zero; Maven compares each module and the aggregate separately; missing counts disclose that no comparison is available without blocking.

## Outcome

Validation reports expose test counts and skipped-test increases while existing pass and failure decisions stay intact.

- Maven reports include per-module and aggregate `Tests run`, `Failures`, `Errors`, and `Skipped` totals; module and aggregate skipped totals are compared independently.
- Execute-plan records the counts and comparison result in its worker and boundary evidence, and the stack consumes the same warning.
- A higher skipped total produces a warning only; it does not block task completion, Phase 2, or stack advancement.

Gate delta: add one warning-only skipped-total comparison for every policy-selected validation, including focused and plan-specific runs, to the existing report and evidence flow, with independent per-module and aggregate comparisons, priced by the external consumer incident in `docs/history/backlog/2026-11-06-execute-plan-skipped-tests-pass-as-validation-evidence.md`; no refusal class, hard gate, fence, protocol layer, schema field, dispatch pause, or validator is added, and no existing refusal or check is removed. Expected catch frequency is unknown; one real consumer incident is recorded, and a warning is emitted only when a comparable run exceeds its baseline. False-positive cost is a non-blocking review of an intentional skip increase. Review date: 2027-02-28. Promotion criteria: a later witnessed warning is confirmed to represent unintended skipped coverage, then a separate plan and operator decision may propose a blocking rule with its own machinery-admission record.

Follow-up disposition: do not create a hard-block task from this plan. If a later live warning is confirmed as an unintended skip, record that catch and its evidence in a new backlog row or plan before proposing a block; if the warning reflects an expected skip, retain warning-only reporting and record the explanation with that run's evidence.

## Assumptions

- assume the completed project-test-policy plan remains the owner of suite selection and final-boundary obligations; basis: `docs/history/plans/completed/2026-11-06-execute-plan-project-test-policy-scope.md` and `.ai-playbook/facts.md` (`focused-never-full`).
- assume comparisons include focused, plan-specific, and complete-suite validations when the test selection and module scope match; basis: different selections do not measure the same executed coverage.
- assume each test-selection/module-scope pair has a separate first-boundary baseline; for Maven, each module and the aggregate are separate comparison scopes; basis: the warning must not compare different modules or hide a module increase in an aggregate decrease.
- assume an increased skipped total is non-blocking throughout this change; basis: the operator's answer in `docs/history/questions/2026-11-28-skipped-test-warning-only-stage.md`.

Decision points requiring a grill: warning versus block resolved by the operator's answer in `docs/history/questions/2026-11-28-skipped-test-warning-only-stage.md` (2026-11-29; affected sections: Outcome, Task 1, Evaluation Criteria); baseline and comparability resolved by the evidence-backed maintenance-selected choice recorded in `docs/tmp/plan-requirements-skipped-test-warning-only-validation-evidence.md`.

## Standing constraints

- Keep suite selection, final-boundary requirements, and existing failure handling unchanged; each task implements reporting and warning behavior only.
- Keep the incident narrative in the origin record. Changed skill text may cite it in at most one line and must not repeat the story.
- Keep operative skill text within the existing byte-budget gate; if a changed skill file exceeds its cap, delete equivalent bytes of unpinned text in that same file.

## Evaluation Criteria

**Quality dimensions:**
- Accuracy: runner output supplies every count; multi-module Maven reports include per-module values and one aggregate without estimation or double-counting.
- Comparability: the warning applies to focused, plan-specific, and complete-suite validations when test selection and module scope match; it compares each Maven module and the aggregate independently and names the scope and baseline.
- Safety: an increased skipped total remains a warning; existing failures and unavailable-command behavior retain their current disposition.
- Consistency: the unit-test runner, worker evidence, boundary instructions, and stack consumer describe the same rule.

**Done when:**
- A realistic Maven multi-module report yields per-module and aggregate `Tests run`, `Failures`, `Errors`, and `Skipped` values in the validation report.
- Given a comparable run above baseline, the evidence reports the current and baseline skipped totals and emits a warning; the otherwise-passing task boundary, Phase 2, and stack may advance.
- Given equal or lower skipped totals, no increase warning is emitted.
- Given the first boundary for each test-selection/module-scope pair, the documented baseline is used, or zero when none is documented.
- Given a multi-module report where one module's skipped count increases while another's decreases, the increased module still produces a warning even when the aggregate does not rise.
- Given missing reliable totals, the report says the comparison is unavailable and does not block; each new test-selection/module-scope pair uses its own first-boundary baseline.
- The plan does not add a validator, a schema field, a suite-selection rule, or a hard-block condition.

**Ship when:**
- None. This is a repository-internal skill-text change with no deployment or external owner.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope when valid.

**Production code:** none; the plan changes workflow instructions only.

**Tests:** none are authored by this plan; focused checks are selected at execution from repository evidence.

**Documentation:**
- `agents/skills/unit-test-runner/SKILL.md` (Task 1)
- `agents/skills/unit-test-runner/maven.md` (Task 1)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 1)
- `agents/skills/execute-plan/agent-logs.md` (Task 1)
- `agents/skills/execute-plan/runtime-contract.md` (Task 1)
- `agents/skills/execute-plan/subagent-prompts.md` (Task 1)
- `agents/skills/execute-plan/implementation-loop.md` (Task 1)
- `agents/skills/execute-plan-stack/SKILL.md` (Task 1)

**Plan-related extension:** execution and review may include another current owner of the same skipped-total evidence contract when the causal link is verified in the source. Keep suite-selection changes and unrelated execution-policy edits out of scope.

**Out of scope; reject unless plan-related:**
- `docs/history/plans/completed/2026-11-06-execute-plan-project-test-policy-scope.md`; reason: it owns which suites run and where the final-suite obligation applies; this plan only reports counts for the policy-selected validation.
- `scripts/`; reason: the user approved warning-only reporting and the origin explicitly rejects a new validator.
- `README.md`; reason: no skill name, path, or usage changes.

## Validation Commands

Run from the repository root. Execute-plan selects relevant focused regression tests from the changed skill scope under the repository's declared `focused-never-full` policy. The named pins, hygiene, budget, and text checks are:

```bash
bash scripts/check_maintenance_pins.sh || { echo "FAIL: maintenance pins"; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "FAIL: public hygiene"; exit 1; }
python3 scripts/skill_text_budget.py --check || { echo "FAIL: skill text budget"; exit 1; }
bash scripts/check-no-em-dash.sh touched || { echo "FAIL: em-dash check"; exit 1; }
```

### Task 1: Add non-blocking skipped-test reporting to the existing evidence flow

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/unit-test-runner/SKILL.md`
- `agents/skills/unit-test-runner/maven.md`
- `agents/skills/execute-plan/invocation-and-orchestration.md`
- `agents/skills/execute-plan/agent-logs.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan/subagent-prompts.md`
- `agents/skills/execute-plan/implementation-loop.md`
- `agents/skills/execute-plan-stack/SKILL.md`

- [x] Update the unit-test runner's report instructions to record `Tests run`, `Failures`, `Errors`, and `Skipped` from available runner output; update the Maven guidance to report each module and the aggregate for multi-module builds, without estimating unavailable counts. Keep the exact command, tested scope, and excluded suites in the report. [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the execute-plan worker-success contract and evidence envelope to carry the test totals, comparison baseline, and warning result with the command's existing identity and captured output. Record the same evidence at the task boundary and Phase 2; keep unavailable totals explicit. [class: IMPLEMENTATION_REQUIRED]
- [x] State one comparison rule across the evidence owners: compare any policy-selected validation, including focused and plan-specific runs, only with the same test selection and module scope at the most recent comparable boundary; at the first boundary for each test-selection/module-scope pair use a documented baseline or zero if none exists, with separate baselines for each Maven module and the aggregate; if current totals are unavailable, mark the comparison unavailable. An increase emits a warning with scope and both counts, but does not alter a passing validation or boundary. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the stack step to consume the execute-plan comparison and warning. State that this warning does not make evidence incomplete and does not block advancement; preserve existing blocks for missing, failing, unavailable, or stale evidence. [class: IMPLEMENTATION_REQUIRED]
- [x] Exercise realistic cases, including repeated focused or plan-specific validation and multiple Maven modules: an increased module or aggregate count warns and remains passing; an increase in one module warns even if another module's count falls; equal or lower counts do not warn; each test-selection/module-scope pair gets its documented first-boundary baseline or zero; unavailable counts are disclosed and remain non-blocking. [class: REPOSITORY_TEST]
- [x] Run the plan's Validation Commands and confirm operative text stays within each file's existing byte cap, paying for any cap-exceeding growth with equivalent same-file deletion from unpinned text. Do not add a validator, schema field, or growth-debt note. [class: REPOSITORY_TEST]
- [x] Commit: `docs: report skipped-test increases without blocking` [class: IMPLEMENTATION_REQUIRED]
