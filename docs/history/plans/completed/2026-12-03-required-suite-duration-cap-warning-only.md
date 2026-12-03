# Plan: Duration-aware evidence in the required-suite report (warning-only)

Backlog origin: docs/history/backlog/2026-11-30-required-suite-duration-aware-cap-design.md
Driving force: code-quality
Surface: scripts/run_required_test_suite.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-lean-check-net-growth-three-doc-plans.md (answered 2026-12-04, option 1)
Cause evidence: docs/history/backlog/2026-11-30-required-suite-duration-aware-cap-design.md scripts/run_required_test_suite.py:56 scripts/run_required_test_suite.py:2020 mise.toml:10
Lean claim: warning-only report evidence; no refusal path, no cap application, no cross-run state file, no outcome-classification change
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-required-suite-duration-cap-warning-only-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 1h
Executed: yes

## Terms

- Fixed cap: `DEFAULT_PER_SCRIPT_TIMEOUT` (scripts/run_required_test_suite.py:56, 60.0 seconds), the per-script ceiling the landing gate applies today.
- Observed duration: the per-shard `duration` field the shard record already carries (scripts/run_required_test_suite.py:1827, `ended_at - started_at`), including records for shards that timed out.
- Evidence block: the warning-only JSON report section this plan adds, one entry per executed script with its observed duration, the fixed cap, and the ratio between them.
- Ratio: observed duration divided by the fixed cap, reported to two decimals; a ratio above 1.0 marks a script that exceeded the cap under this run's load.
- Script evidence entry: one block entry per executed script; its duration is the script's suite record duration (the whole-script wall time, scripts/run_required_test_suite.py:2216), not a sum or maximum of shard durations.
- Shard: one test-class-sized slice of a script's suite, executed by a worker under the shipped `--workers` count; its shard record carries its own duration.
- Landing gate: the `land_squash.sh` invocation that runs the required suite and refuses the landing on a red outcome.
- Warning-only: the evidence block informs; nothing in the runner reads it to refuse, extend, or reclassify any outcome.
- Promotion: the later, separate decision to apply derived caps as refusals; out of scope here, named only to record its binding points.
- Report-embedded: the evidence lives inside the run's own JSON report and nowhere else; no cache file, tracked or untracked, is created.

## Why

The fixed 60-second per-script cap misprices host-load slowdown: on 2026-11-28 three landings were refused in one morning on docs-only deltas because `test_land_squash.py` timed out at the cap while passing standalone in 27-29 seconds (origin row, seen 3, re-witnessed 2026-11-29). The prior duration-aware design was condemned at review on seven blocking findings (the row records them as design constraints), the cache-based core being gate-input machinery a same-repository witness cannot admit. The admission protocol sanctions the warning-only first landing: record the evidence, apply nothing, promote only on a true catch. The runner already records per-shard duration and the cap in its report, so the evidence block is a small report-shape addition, not a new measurement pass.

## Gist & Examples

TLDR: the required-suite JSON report gains a warning-only per-script duration evidence block, so host-load slowdown against the fixed cap becomes visible per run without any refusal change, for code-quality.

Before: a shard times out at the fixed cap under host load and the landing gate refuses; the report shows the timeout outcome but no per-script duration evidence, so the load-versus-cap question is re-derived by hand from scattered shard records each time.

After: every run's report carries one evidence entry per executed script: observed duration, the fixed cap, and the ratio; a docs-only delta refusing at the cap under load shows its ratio in the same report that records the refusal, and nothing about the refusal itself changes.

## Outcome

Host-load slowdown against the fixed cap is visible per run in the suite report, without any refusal-path change.

- The evidence block lists every executed script with observed duration, the fixed cap, and the ratio.
- Shards that timed out carry the same evidence (the trigger case records itself).
- No outcome classification, retry policy, deadline, or refusal reads the block; the report stays the only place it exists.

Gate delta: none; the evidence block is warning-only machinery under the admission protocol's warning-only first landing, adding no gate, validator, refusal path, fence, or state field and removing none. Witness: the origin row (three refused landings 2026-11-28, re-witnessed 2026-11-29). Expected catch frequency: every host-load landing refusal of the witnessed class. False-positive cost: zero refusal impact (nothing consumes the block). Sunset/review: promotion decision re-derived at the first true catch or 2027-03-01, whichever comes first.

Follow-up disposition rule: promotion (applying derived caps as refusals) is out of scope and re-enters through the admission protocol with an answered question file or a qualifying external witness, binding inside the suite deadline's min() (scripts/run_required_test_suite.py:2020) and threading the campaign resource check (scripts/run_required_test_suite.py:2723-2728); no follow-up leads are anticipated beyond that re-entry.

## Assumptions

- assume the evidence home is report-embedded, not a cache file; basis: origin row constraint (the landing-worktree interaction: a tracked cache written mid-gate dirties the worktree against land_squash's porcelain check, and untracked or report-embedded recording is the cleaner home), and the report already carries duration and the cap to derive from.
- assume timeout records already carry duration; basis: the shard record computes duration from ended_at minus started_at (:1827) and the timeout path sets ended_at when the worker is killed; Task 1's timeout-evidence test pins this so a gap fails visibly rather than silently.
- assume the campaign resource check stays untouched; basis: the check (scripts/run_required_test_suite.py:2723-2728, the duration-versus-cap comparison at :2725) compares suite duration against the configured per-script cap by its own rule, the evidence block applies nothing, and Task 2 pins campaign mode unchanged.
- assume the self-hosted self-test stays green; basis: the evidence block adds report fields only, the mise task ships `--per-script-timeout 60` with a 295s task timeout (mise.toml:10-11), and Task 2 runs the focused suite under the memory guard to pin it.
- assume no promotion semantics land here; basis: origin row constraints (the plumbing point binds inside the suite deadline min() at :2020, and multiplier derivation needs evidence plus a re-arming path); both are promotion-time and this plan only records their home in the follow-up disposition rule.

Decision points requiring a grill: evidence-home: report-embedded block selected over an untracked cache file (receipt 2026-12-03, origin row constraint on the landing-worktree interaction, Terms Report-embedded and Assumptions bullet 1)

## Standing constraints

- Nothing in this plan may read the evidence block to change an outcome, deadline, retry, or refusal: warning-only is the admission boundary, and crossing it needs the promotion path's own authorization.
- No new file, tracked or untracked, is created for evidence: the run's JSON report is the only home.

## Evaluation Criteria

**Quality dimensions:**
- correctness: after Task 1, the report carries the evidence block for every executed script including timed-out ones, and outcome classification is byte-identical for a no-load run.
- simplicity: no state file, no new dependency, no cap application; the block derives from fields the record already carries.
- maintainability: the block is self-describing (cap and ratio beside each duration) and the promotion binding points are named in one place.

**Done when:**
- The JSON report carries the evidence block: one entry per executed script with observed duration, the fixed cap, and the ratio.
- A timed-out shard's record carries the same evidence (pinned by test).
- The focused runner suite passes under the memory guard, including the new tests, and campaign mode's resource check is unchanged (pinned by test).
- `git diff` over the runner shows no outcome-classification line changed.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (Task 1)

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1, Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `mise.toml`; the task flags and timeouts stay as shipped.
- the campaign module beyond pinning its resource check unchanged; the campaign mode is a consumer this plan must not disturb.
- any promotion semantics: deadline binding at the suite min(), campaign threading, multiplier policy, and re-arming paths belong to the promotion path's own authorization.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-required-suite-duration-cap-warning-only.md
python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-required-suite-duration-cap-warning-only.md
bash scripts/check-no-em-dash.sh file scripts/run_required_test_suite.py scripts/test_required_test_suite.py docs/history/plans/2026-12-03-required-suite-duration-cap-warning-only.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_required_test_suite.py -q
```

### Validation preamble

Outcomes recorded at authoring time, branch point 4e31e6de9 (merge-base with main), worktree plan/duration-cap-warning-only:

- `bash scripts/check-no-em-dash.sh file` over the three files: exit 0 at the sweep; expectation exit 0 post-edit.
- `bash scripts/scan-public-hygiene.sh`: exit 0 at the sweep; expectation exit 0 post-edit.
- `python3 scripts/skill_text_budget.py --check`: exit 0 at the sweep (0 blocking breaches, advisory ratchet lines pre-existing); expectation exit 0 post-edit.
- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_required_test_suite.py -q`: the focused runner suite baseline; 69 passed + 10 subtests in about 53s at the sweep, re-confirmed green at review; expectation all passing at the branch point and after Task 1 and Task 2.
- `python3 scripts/plan_readiness.py --pre-round <plan>`: OUTCOME: pass at the sweep (recorded at the pre-review sweep before round 1 launched).
- `python3 scripts/plan_readiness.py <plan>`: expected exit 1 at authoring time (the review series does not exist yet); its pass condition arrives with the first review record under .ai-playbook/reviews/, so the certification run happens after that record is written.

### Task 1: Add the warning-only duration evidence block to the suite report

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/run_required_test_suite.py`
- `scripts/test_required_test_suite.py`

Primary class anchors:
- `RequiredTestSuiteRunner` in `scripts/run_required_test_suite.py`

- [x] Add the evidence block to the JSON report: given a completed run, expects the report to carry one entry per executed script with the script's observed duration (its suite record duration per Terms), the fixed cap value in force, and the ratio (observed divided by cap, two decimals), and expects no outcome-classification, retry, deadline, or refusal code path to read the block [class: IMPLEMENTATION_REQUIRED]
- [x] Timeout evidence: given a shard that times out, expects its record to carry the same duration evidence as a passing shard, so the trigger case (a script exceeding the cap only under load) records itself [class: IMPLEMENTATION_REQUIRED]
- [x] Extend `scripts/test_required_test_suite.py`: given a fabricated run result, expects the report-shape test to assert the evidence block's presence and fields, and expects a timeout-record test to assert the timed-out shard's evidence entry [class: IMPLEMENTATION_REQUIRED]
- [x] Span probes after the edit: given the edited runner, expects the evidence block's key to appear exactly once in the report assembly, and expects `git diff` over the runner to show no line inside the outcome-classification regions (the `_shard_record` chain and `_run_suite`'s outcome/status assignments) changed [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `bash scripts/check-no-em-dash.sh file scripts/run_required_test_suite.py scripts/test_required_test_suite.py docs/history/plans/2026-12-03-required-suite-duration-cap-warning-only.md`, `bash scripts/scan-public-hygiene.sh`, and `python3 scripts/skill_text_budget.py --check` exit 0, and the focused runner suite under the memory guard passes [class: REPOSITORY_TEST]
- [x] Commit: `required-suite: report per-script duration evidence warning-only` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Pin the warning-only boundary and the self-hosted green

Context surface: the plan's Terms, `## Standing constraints`, and the origin row's constraint list.

Files:
- `scripts/test_required_test_suite.py`

- [x] Boundary pin: given the runner's outcome classification invoked on a fabricated result, expects byte-identical outcomes with and without the evidence block present, pinning that no classification path consumes it [class: IMPLEMENTATION_REQUIRED]
- [x] Campaign pin: given campaign mode's resource check, expects its comparison unchanged by the evidence block (the check still compares suite duration against the configured cap by its own rule) [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the focused runner suite under the memory guard passes with the new pins [class: REPOSITORY_TEST]
- [x] Commit: `required-suite: pin the warning-only evidence boundary` [class: IMPLEMENTATION_REQUIRED]
