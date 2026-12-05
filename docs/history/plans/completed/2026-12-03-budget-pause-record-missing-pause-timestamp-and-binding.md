# Plan: Complete the budget_pause record with paused_at and binding

Backlog origin: docs/history/backlog/2026-12-03-budget-pause-record-missing-pause-timestamp-and-binding.md
Driving force: efficiency
Surface: agents/skills/plans/budget-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-05-budget-pause-lean-check-net-growth.md
Cause evidence: docs/history/backlog/2026-12-03-budget-pause-record-missing-pause-timestamp-and-binding.md
Lean claim: no machinery added; budget-gate.md net operative-text delta paid by tightening in the same file; the reader change is sink-scoped (the shared stamp helper and its other two call sites unchanged)
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-budget-pause-record-missing-pause-timestamp-and-binding-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.0h total, largest task 0.5h
Executed: yes (73ec76e7ca13c9bcb89bbfb2fff8fd3de02f4693)

## Terms

- budget_pause record: the record a Budget-gate pause boundary appends to `{tmp_dir}/plan-requirements-<slug>.md` per the pinned protocol step 3.
- Pause-recorded instant: the UTC ISO timestamp of the moment the record was written, as opposed to the future reset time the record also carries.
- Binding window: the quota window the pause answered, `primary` or `secondary`.
- Wall-or-pause attribution: the census predicate (`scripts/execute_plan_runtime.py` `_strand_claim_wall_attribution`) whose sink leg reads the budget_pause record to date a claim's stall.
- Stall epoch: the epoch seconds the attribution derives for a claim's stall instant.

## Why

The record schema pins only the runtime, the reset epoch and ISO time, the thresholds, the next step, and `resume_scheduled: no`; the pause-recorded instant and the binding window are absent. The attribution reader takes the first ISO stamp in the sink text (`_strand_stamp_from_text`), which for a budget_pause record is the future reset time. A stall epoch in the future breaks both downstream readings in the claim census rows: activity-before-stall can never read as fresh activity after the stall, and the grace-window comparison keeps the claim "live" until the reset passes, then flips it to "stranded" regardless of when the pause actually ended. The sink is append-only and shared by both windows (the weekly-secondary path appends the same record shape), so a later reader cannot even tell which window produced the record. The origin row witnessed the consequence class during the fleet-cap plan's Phase 3 review (2026-12-03); the row's original fleet-cap-release consequence cites anchor text that has since been rewritten (guards.md fleet-cap admission now reads liveness from pending entries and manifest freshness), so this plan re-anchors the consequence on the census attribution consumer, verified against current source.

## Gist & Examples

TLDR: the budget_pause record gains `paused_at` and `binding` and the attribution sink leg parses `paused_at`, so a paused claim's stall is dated by the instant the pause was recorded rather than the future reset time (driving force: efficiency).

Before: the record holds the reset ISO only; the census sink leg returns the future reset epoch as the stall instant; the claim reads live-inside-grace until the reset passes and stranded after, whatever actually happened.

After: the record carries `paused_at: <UTC ISO>` and `binding: primary|secondary`; the sink leg prefers `paused_at` and a legacy record without it falls back to the first-ISO reading unchanged.

Edge cases: a legacy record already in a sink keeps today's behavior through the fallback; a sink holding several records from repeated pauses keeps reading the first stamp under the fallback, and the preferred parse reads the first `paused_at` line the same one-record-at-a-time way; a record missing both reads unattributed as today.

## Outcome

A budget_pause record dates a paused claim's stall at the pause-recorded instant, and records which window it answers.

- The pinned protocol step 3 names both fields with their shapes, and the write path sets them from the values already in scope at the pause boundary.
- The attribution sink leg parses `paused_at` preferentially; legacy records fall back to the first-ISO reading.
- The binding field is recorded at write time for the sink's consumers; this plan pins no new binding-reading consumer, and a future consumer cites this field's home.

Gate delta: none unchanged; the two fields complete the existing budget_pause record schema; the change adds no gate, validator, or refusal class, and the record stays the Budget-gate protocol's existing sink line.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The attribution sink leg reads the whole sink text and derives the stall epoch through `_strand_stamp_from_text` (basis: `scripts/execute_plan_runtime.py:948-954` docstring "The first ISO stamp in free text"; sink leg at :1057-1062, read 2026-12-05).
- The census claim rows consume the stall epoch for the fresh-activity comparison and the grace-window bound (basis: `scripts/execute_plan_runtime.py:1401-1415`, read 2026-12-05).
- The weekly-secondary pause path appends the same record to the same sink (basis: `agents/skills/plans/budget-gate.md` protocol step 2 and 3, read 2026-12-05).
- The strand-liveness suite is the test home for the consult and its census rows (basis: `scripts/test_strand_liveness.py` docstring; the suite covers the consult hermetically with injected inputs).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the sink leg returns the pause-recorded instant when the field is present and today's reading when it is not; the shared helper's other two call sites (recorded-state leg, manifest leg) keep byte-identical behavior.
- simplicity: the reader change is sink-scoped; no new state field, store, gate, or consumer is added.

**Done when:**
- The protocol step 3 in `agents/skills/plans/budget-gate.md` names `paused_at: <UTC ISO timestamp>` and `binding: primary|secondary` as record fields with their shapes. [class: IMPLEMENTATION_REQUIRED]
- The attribution sink leg in `scripts/execute_plan_runtime.py` parses `paused_at` preferentially and falls back to the first-ISO reading for a record without it; `_strand_stamp_from_text` and its recorded-state and manifest call sites are unchanged. [class: IMPLEMENTATION_REQUIRED]
- Focused tests in `scripts/test_strand_liveness.py` cover: a record with `paused_at` yields that instant as the stall epoch; a legacy record without `paused_at` keeps the first-ISO reading; a record with neither reads unattributed as today. [class: REPOSITORY_TEST]
- The suite runs green under the pinned command. [class: REPOSITORY_TEST]
- The byte-budget gate reports no blocking breach for the touched skill file, and the file's net operative-text delta stays at or below zero. [class: REPOSITORY_TEST]

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/budget-gate.md` (Task 1)
- `scripts/execute_plan_runtime.py` (Task 2)
- `scripts/test_strand_liveness.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `_strand_stamp_from_text`'s recorded-state leg (:1042) and manifest leg (:1078); those surfaces carry their recorded instants as their first stamps already, and their behavior is pinned unchanged by this plan.
- `agents/skills/maintenance/guards.md` and `agents/skills/maintenance/survey-arms.md`; the fleet-cap admission text rewritten 2026-12-04 is not a consumer of this record.
- The Budget-gate pause arithmetic (thresholds, margins, the probe); the pause decision path is unchanged.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-budget-pause-record-missing-pause-timestamp-and-binding.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_strand_liveness.py -q
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Pin the two record fields in the Budget-gate protocol

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/budget-gate.md`

Primary class anchors:
- The `budget_pause` record step (protocol step 3) in `agents/skills/plans/budget-gate.md`

- [x] Baseline demonstration: a scratch sink whose record carries the reset ISO as its only stamp yields the future reset epoch from `_strand_stamp_from_text`, before any edit. [class: REPOSITORY_TEST]
- [x] The record description gains the two fields: `paused_at: <UTC ISO timestamp>` (the pause-recorded instant, never the reset time) and `binding: primary|secondary` (the window the pause answered), each with its shape in one line. [class: IMPLEMENTATION_REQUIRED]
- [x] Payment lands in the same file: the step 3 wording is tightened so the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `feat: pin paused_at and binding in the budget_pause record schema`

### Task 2: Parse paused_at in the attribution sink leg with a legacy fallback

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/execute_plan_runtime.py`
- `scripts/test_strand_liveness.py`

Primary class anchors:
- The sink leg of `_strand_claim_wall_attribution` in `scripts/execute_plan_runtime.py`

- [x] The sink leg prefers `paused_at`: when the sink text carries a `paused_at:` line, the leg derives the stall epoch from it; without one, the leg keeps the `_strand_stamp_from_text` reading unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] The shared helper `_strand_stamp_from_text` and its recorded-state (:1042) and manifest (:1078) call sites are byte-unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Focused tests land in `scripts/test_strand_liveness.py` covering the three Done-when cases (paused_at present, legacy fallback, neither). [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the strand-liveness suite. [class: REPOSITORY_TEST]
- [x] Commit: `feat: date budget_pause stalls by paused_at with legacy fallback`

## Disposition of question file

Question file: docs/history/questions/answered/2026-12-05-budget-pause-lean-check-net-growth.md (recorded and disposed to answered/ by the deciding commit).
Resolution: operator.
Operator answer: "1" (option 1: approve the net growth and land the branch as reviewed).
Deciding commit: b4c6d98b5 (answer recording landed on main 2026-12-06; the landing lean check had refused `net non-test harness lines +10` against the lean claim; the operator sanctioned the carry).
