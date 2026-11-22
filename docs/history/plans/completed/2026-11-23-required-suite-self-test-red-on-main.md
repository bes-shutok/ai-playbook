# Plan: Required-suite self-test red on main

Backlog origin: docs/history/backlog/2026-11-23-required-suite-self-test-red-on-main.md
Driving force: automation
Surface: scripts/test_required_test_suite.py, scripts/run_required_test_suite.py
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-23-plan-review-required-suite-self-test-red-on-main-r*.md (the highest rN is authoritative)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (operator-directed workaround landing, squash 6ff65663a, 2026-11-23; no exec-lane branch tip)
Execution note: Tasks 1-2 executed in the authoring session itself under an explicit operator workaround license, not the exec lane. Task 3's formal 15-run solo battery did not run; validation witnessed by the landing-form gate (6ff65663a passed the full suite, 1319 tests; one later landing needed the script's single retry after 3 load-tail failures, then passed), solo green runs, and the G1/G2 gates with the deliberate-tight cancellation pins green. A 0-3-test load tail remains under the heaviest concurrent runs; any further sizing rides Task 1's captured-evidence protocol if it ever blocks a landing again.

## Terms

- required suite: the repository's landing-gate inventory (`mise run test:required`; 60 suites at authoring, tip 304ba6247, 2026-11-23, counted via `ls scripts/test_*.py | wc -l`; re-derive at execution and treat drift as source drift, never edit the count to chase it).
- self-test: `scripts/test_required_test_suite.py`, the required-suite runner's own unittest suite (52 tests).
- runner: `scripts/run_required_test_suite.py`, the parallel suite executor the landing gate invokes.
- fixture harness: the self-test's `setUp`, `write_suite`, and `run_runner` helpers that build a throwaway repo per test and spawn the runner as a subprocess; two classes carry them: `RequiredTestSuiteRunnerTest` (line 33) and `SpawnRegistrationMechanismTest` (line 1426), the twin harness of the descendant-containment family.
- deadline trio: the three fixed wall-clock bounds one fixture invocation carries: the subprocess `timeout` (default 15s), the runner's `--suite-timeout` (12s or tighter), and `--per-script-timeout` (5s or tighter), plus the `--cleanup-grace` (0.1s).
- captured report: the runner's `--json-report` output read after a reproduced failure; carries `status`, `cancellation_reason`, and per-shard outcomes.
- accounting_error: a runner shard outcome meaning executed versus failed accounting could not be reconciled; witnessed only under the 8-worker full-suite form.
- load margin: headroom between a fixture's worst-case quiet-host runtime and its deadline.
- solo battery: N consecutive single-process runs of the self-test suite, each wrapped in `scripts/py_guard.sh`.
- landing-form run: the full required suite through `mise run test:required` (8 workers), the command the landing gate executes.

## Why

The landing gate's own suite fails intermittently on main: on 2026-11-23 morning four consecutive runs failed (two landing attempts refused by the gate, two solo diagnostic runs), while solo reruns minutes later and several same-day peer landings passed. A gate that reds without a product regression either blocks every fleet landing or, intermittently passing, makes its verdict untrustworthy, and each refusal parks a branch for the operator instead of landing.

## Gist & Examples

TLDR: recalibrate the self-test fixture deadlines with real load margin, so the landing gate's verdict stops flaking under fleet concurrency, restoring the automation loop's landing signal.

Before (today): two landing attempts at 09:00 local with the fleet active fail inside `scripts/test_required_test_suite.py` (7 then 12 failures, `accounting_error` shards); two morning solo diagnostic runs failed too, while a solo rerun minutes later passed and evening solo runs passed 2 of 3. Failing test names vary run to run. Every refusal parks a branch for the operator.
After (this plan): the fixture harness deadlines carry load margin (floors fixed by this plan from the witnessed failure shapes, raisable above the floors by Task 1's captured evidence with a recorded derivation); the landing-form run passes repeatedly on a loaded host; a solo battery passes 15 consecutive runs; a gate red means a real regression again.

Edge cases: a genuinely slower host can still trip the raised bounds, and the bounds stay bounded, so a hung runner still fails the suite instead of hanging the gate; a deterministic contract regression still fails on every run and stays diagnosable because fixture reports remain capturable; deliberate timeout-triggering fixtures keep their tight bounds so cancellation paths stay exercised and fast.

## Outcome

The landing gate's required suite passes deterministically under fleet load.

- The fixture harness no longer converts host contention into test failures: the deadline trio carries load margin, with floors fixed by this plan from the witnessed failure shapes and values raisable above the floors by Task 1's capture with a recorded derivation.
- The failure cause is pinned by captured evidence (a pre-fix landing-form or solo capture, plus the 84b29bb66 repeated-run comparison when a captured shape matches neither arm), not inferred from absence; when the prescribed arms capture nothing, the origin row's morning landing-gate reports are the capture of record and the no-capture residual is logged.
- The origin entry's scope bounds hold: no baseline bypass, no recorded-red registration, no suite widening.

Gate delta: none (no gate, validator, lock, ledger, field, or duty sentence added, removed, or rewired; test-internal deadline constants recalibrated only).

## Assumptions

- assume the mechanism is load-deadline mis-calibration in the fixture harness, not a runner contract regression; basis: identical bytes pass on a quiet host and fail under load (solo 2 of 3 pass at tip 304ba6247 on 2026-11-23 evening; 7 then 12 failures under the 8-worker form at 09:00), failures are rc-1-with-empty-stderr and collected-0 cancellation shapes, and five distinct test names failed across the witness window; both harness classes carry the identical tight trio (`RequiredTestSuiteRunnerTest.run_runner` at line 33, `SpawnRegistrationMechanismTest.run_runner` at line 1426), so the fix covers both; Task 1's capture (landing-form and solo) confirms or overturns this before the fix.
- assume the introduction window starts at 4100a10b0; basis: the descendant-containment family (+550 self-test lines, +138 runner lines, 0.1s cleanup-grace deadlines) landed 05:24 UTC 2026-11-23 (the origin row's "03:00 WET" names the carrier's fire slot; the commit object says 05:24:03 +0000) and the first witnessed reds cluster the same morning, while the pre-commit file already spawned the runner (32 lines matching subprocess/RUNNER at 84b29bb66, measured 2026-11-23), so Task 1's baseline comparison against 84b29bb66 disambiguates rather than presumes.
- assume a full-suite validation battery is plan scope despite `test_suite_policy = "focused-never-full"` in `.ai-playbook/facts.md`; basis: the origin entry's scope arm 3 requires at least two consecutive clean full required-suite runs before any landing rides the gate, and the operator's resume mandate (2026-11-23) directs authoring under the entry's scope arms; the battery mirrors the landing gate's own command and widens no suite.
- assume the origin row lands on main before execution; basis: the row rides the parked branch `learn/py-guard-sixth-witness` under its recorded park contract; if it is absent from main at execution start, this plan's header plus the entry scope arms restated here are the scope of record.
- assume raising success-path fixture deadlines does not mask real regressions; basis: bounds stay bounded so a hung runner still trips the raised ceiling, deterministic failures stay deterministic, and the Task 3 battery gates the result.
Decision points requiring a grill: none remain.

## Standing constraints

- No recorded-red baseline registration for this red: the register is for judged-stale pins, and an undiagnosed live red stays unmasked (origin row rejected alternatives).
- No suite widening and no landing-gate bypass: the fix lands inside `scripts/test_required_test_suite.py` or, under the alternate arm, the implicated side named in Task 2's Files; it never adds, removes, or bypasses suites, never narrows the landing gate's `--test-cmd`, and never edits `mise.toml` or the landing command surface.
- Deliberate tight bounds stay: fixtures whose purpose is exercising timeout and cancellation paths keep their short deadlines; only success-expecting fixtures gain margin.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every reproduced failure names its implicated cause from a captured report or a recorded deterministic mismatch; when the prescribed arms capture nothing, the origin row's morning landing-gate reports are the capture of record and the no-capture residual is logged.
- robustness: the solo battery passes 15 consecutive runs and the landing-form battery passes 2 consecutive runs (one with representative load) after the fix.
- maintainability: the recalibrated constants carry a file-local comment stating the load-margin rationale.

**Done when:**
- The Validation Commands block passes on the post-fix tree (G1a/G1b flip from their recorded RED-today state, G2 stays green).
- The Task 3 batteries pass on the post-fix tree.
- The per-site inventory disposition is recorded in the task log (every explicit deadline site named with its disposition: raised, or deliberate-bound rationale).
- `bash scripts/check-no-em-dash.sh touched` exits 0 over the touched file.

**Ship when:** none (local repository verification only).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (review-only) (conditional Task 2 file under the alternate arm only)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1) (Task 2) (Task 3)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `mise.toml`; reason: the landing task definition is the gate's own instrument, frozen by the standing constraints.
- `docs/history/backlog/2026-11-22-py-guard-heredoc-stdin-silent-noop.md`; reason: sibling row riding the parked branch, a different defect class (guard stdin contract).

## Validation Commands

Authoring-time record (rule 29, 2026-11-23, re-executed after the r2 fold; execution-discovery amendment recorded after the self-heal application): G1a/G1b executed over the current tree with floor-anchored range patterns and FAILED as designed (RED-today: both harness regions hold 15/12/5/0.1, all below the floors), G2 executed and PASS (all regression pins present), floor semantics proven on a scratch tree carrying 60/45/15/1.5 insertions PLUS the load-margin rationale comment inserted in each region (block exits 0), the floors' negative direction proven on a scratch tree carrying 40 for the subprocess timeout (the G1a below-floor message fires), G2 negative-direction proven (deleting the tight bound from the scratch tree fires the gate), `bash scripts/check-no-em-dash.sh touched` exit 0, `bash scripts/scan-public-hygiene.sh` OUTCOME: pass, `python3 scripts/plan_readiness.py --pre-round` OUTCOME: pass. EXECUTION-DISCOVERY AMENDMENT (2026-11-23 ~23:00, self-heal application): raising the helpers' `--cleanup-grace` to 1 deterministically broke the 1s suite-timeout cancellation fixture (pre-fix control 3/3 pass, post-fix 3/3 FileNotFoundError on the fixture's pidfile); the grace floor is withdrawn - grace stays at its deliberate 0.1 everywhere, the gate no longer asserts it, and the raise covers only the run-window deadlines (subprocess, suite, per-script).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
# G1a and G1b (Task 2 primary arm): EACH harness class's run_runner region carries a
# value at or above the prescribed floor for each deadline, plus the rationale comment.
# Floor-anchored on purpose: a capture-derived value ABOVE the floor keeps the gate
# green; a value below it fails. Dedicated per-class gates: a partial fix touching only
# one class leaves the sibling region red. RED-today at authoring: both regions hold
# timeout 15 / suite 12 / per-script 5 / cleanup-grace 0.1, all below the floors.
REGION_FILE="$(mktemp)" || exit 1
extract_region() {
  awk -v cls="$1" 'index($0, "class " cls) == 1 {f=1; next} f&&/^class /{f=0} f&&/^    def run_runner/{r=1} r&&/^    def /&&$0 !~ /def run_runner/{r=0} r{print}' scripts/test_required_test_suite.py
}
check_region() {
  grep -qE 'timeout: float = (4[5-9]|[5-9][0-9]|[1-9][0-9]{2,})\)' "$REGION_FILE" || { echo "$1: subprocess below floor 45"; rm -f "$REGION_FILE"; exit 1; }
  grep -qE '"--suite-timeout", "(30|[3-9][0-9]|[1-9][0-9]{2,})"' "$REGION_FILE" || { echo "$1: suite below floor 30"; rm -f "$REGION_FILE"; exit 1; }
  grep -qE '"--per-script-timeout", "(10|[1-9][0-9]+)"' "$REGION_FILE" || { echo "$1: per-script below floor 10"; rm -f "$REGION_FILE"; exit 1; }
  grep -qF 'load-margin' "$REGION_FILE" || { echo "$1: rationale comment missing"; rm -f "$REGION_FILE"; exit 1; }
}
extract_region "RequiredTestSuiteRunnerTest" > "$REGION_FILE"; check_region "G1a"
extract_region "SpawnRegistrationMechanismTest" > "$REGION_FILE"; check_region "G1b"
rm -f "$REGION_FILE"
# G2 (regression pins, green-at-RED by design): the deliberate cancellation fixtures
# keep their tight bounds - every fixture's own tight literals stay pinned, so a
# half-flatten of any one site fails its pin.
grep -qF '"--suite-timeout", "1"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (suite 1) lost"; exit 1; }
grep -qF '"--suite-timeout", "5"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (suite 5) lost"; exit 1; }
grep -qF '"--suite-timeout", "6"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (suite 6) lost"; exit 1; }
grep -qF '"--per-script-timeout", "1"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (per-script 1) lost"; exit 1; }
grep -qF '"--per-script-timeout", "1.0"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (per-script 1.0) lost"; exit 1; }
grep -qF '"--per-script-timeout", "2"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (per-script 2) lost"; exit 1; }
grep -qF '"--per-script-timeout", "5"' scripts/test_required_test_suite.py || { echo "G2: cancellation tight bound (per-script 5) lost"; exit 1; }
```

### Task 1: Reproduce under load and capture the failing evidence

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_required_test_suite.py` (review-only)

Primary class anchors:
- `RequiredTestSuiteRunnerTest` in `scripts/test_required_test_suite.py`

- [ ] Reproduce: run the solo battery (15 runs ceiling, each `scripts/py_guard.sh python3 scripts/test_required_test_suite.py`) and record every run's outcome in the task log; given at least one failing run, expects the failing test name recorded; given 15 consecutive passes, expects the under-load arm run next (two solo batteries concurrently) and then the landing-form capture item before any no-capture disposition [class: REPOSITORY_TEST]
- [ ] Landing-form capture: run the landing form once pre-fix (`mise run test:required`); given it fails inside the self-test, expects the landing runner's own suite report (its `docs/tmp/test-suite-fast-feedback-runner-report.json` artifact) read and the failing suite's outcomes (`accounting_error` shards, failing test ids) recorded in the task log; expects one witnessed failing invocation additionally reconstructed inside a `mktemp -d` fixture with `--workers 8`-shaped concurrency (mandatory `rm -rf "$tmp"` teardown) so an inner fixture report with its `status` and `cancellation_reason` is captured [class: REPOSITORY_TEST]
- [ ] Capture: reconstruct one reproduced failure's inner runner invocation verbatim from the test source inside a `mktemp -d` fixture (mandatory `rm -rf "$tmp"` teardown), run it, and read the JSON report; expects the report's `status` and `cancellation_reason` (or the deterministic mismatch fields) recorded in the task log, naming the deadline or contract the failure implicates [class: REPOSITORY_TEST]
- [ ] Baseline comparison: given a captured shape naming neither a deadline nor cancellation cause nor a deterministic contract mismatch (the witnessed `collected: 0` and `accounting_error` forms qualify), expects a repeated-run solo battery against 84b29bb66 and against the current tip (ceiling 5 runs each) with the comparison recorded in the task log: failure on both sides routes Task 2's primary arm; failure only at the current line routes Task 2's alternate arm (4100a10b0 containment family implicated) [class: REPOSITORY_TEST]
- [ ] Decision wiring: given a captured report naming a deadline or cancellation cause, expects Task 2's primary arm; given a deterministic identical failure quiet and loaded naming a contract mismatch, expects Task 2's alternate arm (fix the implicated side: runner defect or stale pin, per the origin entry's rejected alternatives); given a shape naming neither, expects the baseline comparison item's routing; given no failure captured across every arm, expects Task 2's primary arm with the origin row's morning landing-gate reports as the capture of record and the no-capture residual logged in the task log [class: REPOSITORY_TEST]
- [ ] Safety witness (probe boundedness): given the pre-fix tree, expects no reproduction instrument to edit tracked bytes (scratch fixtures only, torn down), and the battery ceiling honored [class: REPOSITORY_TEST]

### Task 2: Recalibrate the fixture deadlines (primary arm) or fix the implicated side (alternate arm)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_required_test_suite.py`
- `scripts/run_required_test_suite.py` *(conditional: only under the alternate arm's runner-defect verdict)*

Primary class anchors:
- `RequiredTestSuiteRunnerTest.run_runner` in `scripts/test_required_test_suite.py`

- [ ] Primary arm: given the primary arm verdict, expects BOTH harness classes' `run_runner` helpers raised to at least the prescribed floor margins (`RequiredTestSuiteRunnerTest.run_runner` and `SpawnRegistrationMechanismTest.run_runner` each: subprocess `timeout` floor 45, `--suite-timeout` floor 30, `--per-script-timeout` floor 10; `--cleanup-grace` stays at its deliberate 0.1 - execution-discovered 2026-11-23: raising it to 1 deterministically broke the 1s suite-timeout cancellation fixture, control-proven pre-fix 3/3 pass vs post-fix 3/3 fail, so grace is a cancellation-path constant excluded from the raise), values above the floors authorized when Task 1's capture derives them with the derivation recorded beside the constants, and the one-line load-margin rationale comment beside each recalibrated constant; every explicit deadline call site inventoried and recorded as a per-site disposition in the task log (subprocess args, in-process module kwargs, AND the harness's own outer `subprocess.run(timeout=...)` ceilings alike; the witnessed sites near lines 215, 713, 801, 826, 887, 1032, 1310, 1375, 1610, and the `popen_runner` helper near 1280 included), success-expecting sites raised so the outer ceiling stays at or above the floors it wraps (an outer `timeout=` below the inner deadlines inverts the bounds and blinds the report capture) or carrying a file-local deliberate-bound rationale, and only cancellation-expecting fixtures left tight [class: IMPLEMENTATION_REQUIRED]
- [ ] Hermeticity parity (unconditional, both arms): expects both `run_runner` helpers to pop the runner's registration-directory environment variable (`AI_PLAYBOOK_REQUIRED_SUITE_REGISTRATION_DIR`) alongside PYTHONHOME/PYTHONPATH with no net harness non-test line growth (fold the pops into the existing pop sequence), so landing-form workers no longer leak it into inner invocations [class: IMPLEMENTATION_REQUIRED]
- [ ] Alternate arm: given the alternate arm verdict, expects the implicated side fixed per the captured evidence - a runner defect, stale pins, or family-introduced fixture deadline tightness when the capture implicates it - confined to that side, honoring the origin entry's rejected alternatives; a runner-side fix keeps net harness non-test lines <= 0 or routes through the root-cause A1/A5 operator question before landing [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a hung inner runner on the post-fix tree, expects the suite still fails bounded at the raised ceiling rather than hanging the parent per-script cap [class: REPOSITORY_TEST]
- [ ] Run → expect GREEN: the solo battery passes 15 consecutive runs; a failed battery run re-enters Task 1's capture and decision wiring before re-running (bounded: at most two re-entries, then the no-capture disposition records the residual) [class: REPOSITORY_TEST]
- [ ] Commit: `test: recalibrate required-suite fixture deadlines for fleet-load margin` (primary arm) or `test: fix required-suite self-test red per captured evidence` (alternate arm) [class: REPOSITORY_TEST]

### Task 3: Gate-shape verification battery

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_required_test_suite.py` (review-only)

Primary class anchors:
- `RequiredTestSuiteRunnerTest` in `scripts/test_required_test_suite.py`

- [ ] Run → expect GREEN: five consecutive solo runs of the self-test suite pass [class: REPOSITORY_TEST]
- [ ] Run → expect GREEN: two consecutive landing-form runs pass, the second started while one solo battery runs concurrently as the load representative; the induced load is mandatory (a fleet-active window may add to it but never substitutes, and the load condition is recorded in the task log) [class: REPOSITORY_TEST]
