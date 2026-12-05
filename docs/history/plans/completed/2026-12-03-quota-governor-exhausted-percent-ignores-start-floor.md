# Plan: Qualify the quota governor exhausted class with the start floor

Backlog origin: docs/history/backlog/2026-12-03-quota-governor-exhausted-percent-ignores-start-floor.md
Driving force: automation
Surface: scripts/quota_governor.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-quota-governor-exhausted-percent-ignores-start-floor.md
Lean claim: no machinery added; the change aligns the governor's existing exhausted class with the landed start-floor arm; no new class, field, store, or gate; no skill text touched
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-quota-governor-exhausted-percent-ignores-start-floor-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.0h total, largest task 0.5h
Executed: yes (9c6e76700)

## Terms

- Quota governor: `scripts/quota_governor.py`, the four-class evaluator (`tightening`, `constrained`, `exhausted`, `unknown`) over the probe report plus mined evidence.
- Exhausted class: the governor verdict that defers both lanes under its integrity-defer arm.
- Start floor: the landed primary-window rule that 30 or more remaining minutes admit continued work at elevated usage (`agents/skills/maintenance/quota-policy.md` stop arm).
- Provider wall: a primary window with no usable remaining minutes (`used_percent` at or above 100.0).
- Probe report: `scripts/quota_window_probe.py` output; its primary limit carries `used_percent` and `minutes_remaining`.

## Why

`evaluate_pressure` classifies any primary reading with `used_percent >= 95.0` as `exhausted` without consulting the remaining minutes, so a reading of 96.0 percent with 101 minutes left produces an exhausted class and integrity defers for both lanes while the probe itself says continue. The corpus already directs the opposite semantics: the stop arm pins "at or above 95 when fewer than 30 minutes remain" and lets 30-plus-minute readings continue work-to-wall, and the witnessed consequence (2026-12-03, the row) fed exactly that 96.0/101 report into the governor and recorded the wrong class. The 2026-12-03 scope fence died with its plan (verified in `docs/history/plans/completed/`), so the governor's exhausted class is authorable today.

## Gist & Examples

TLDR: the governor's exhausted class fires only at a provider wall or at 95-plus percent with fewer than 30 primary minutes remaining, so a high-usage reading with a live start floor reads constrained and the lanes keep working (driving force: automation).

Before: 96.0 percent used, 101 minutes remaining: the governor returns exhausted ("primary used_percent 96.0 at or above 95.0") and both lanes defer, against the probe's continue.

After: the same reading returns constrained with a reason naming the start floor; 96.0 percent with 15 minutes remaining still returns exhausted; 100.0 percent with any minutes returns exhausted.

Edge cases: a malformed or missing `minutes_remaining` on a 95-plus reading keeps the exhausted class (fail-closed; an unreadable floor never downgrades the verdict); exactly 30 minutes remaining holds the floor (the stop arm's "fewer than 30" wording); the mining-anchored exhaustion arm and the secondary-window reporting are untouched.

## Outcome

The governor's exhausted class agrees with the start floor, so integrity defers fire only at a real wall.

- The percent branch in `evaluate_pressure` returns `exhausted` only when `used_percent >= 100.0`, or when `used_percent >= 95.0` and the primary `minutes_remaining` reads below 30.
- A 95-plus reading whose floor holds returns `constrained` with a reason naming the start floor.
- The `CONSTRAINED_PERCENT` and `TIGHTENING_PERCENT` arms, the exhaustion-mining arm, and secondary-window reporting stay byte-unchanged in behavior.

Gate delta: none unchanged; the change re-orders an existing classifier's existing branch against the already-landed floor semantics; it adds no gate, validator, refusal class, or state surface, and the aligned branch stays the admission record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The percent branch reads `used` from the primary limit dict and returns `exhausted` at `used >= EXHAUSTED_PERCENT` before any minutes consultation (basis: `scripts/quota_governor.py:29` and the `evaluate_pressure` used-branch at :170-173, read 2026-12-05).
- The primary limit dict carries `minutes_remaining` (basis: the probe report shape and `scripts/quota_governor.py`'s own `primary_minutes_remaining` summary field, read 2026-12-05).
- The start-floor semantics are the landed stop arm's wording (basis: `agents/skills/maintenance/quota-policy.md` stop-before-exhaustion arm, read 2026-12-05).
- `scripts/test_quota_governor.py` is the focused suite (basis: 52 tests, suite present, read 2026-12-05).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the exhausted class matches the stop arm's floor semantics exactly (wall, or 95-plus with under 30 minutes); the fail-closed path keeps an unreadable floor at exhausted.
- simplicity: the change touches only the used-branch's classification order; no new class, helper module, or surface.

**Done when:**
- Baseline demonstration: feeding the witnessed report (used 96.0, minutes 101) into `evaluate_pressure` returns the exhausted class, before any edit. [class: REPOSITORY_TEST]
- The percent branch returns `exhausted` only at `used_percent >= 100.0`, or at `used_percent >= 95.0` with primary `minutes_remaining` below 30; a floor-held 95-plus reading returns `constrained` with a reason naming the start floor. [class: IMPLEMENTATION_REQUIRED]
- A malformed or missing `minutes_remaining` on a 95-plus reading keeps the exhausted class. [class: IMPLEMENTATION_REQUIRED]
- Focused tests in `scripts/test_quota_governor.py` cover: floor-held (96.0/101 constrained), floor-elapsed (96.0/15 exhausted), wall (100.0 exhausted), unreadable floor (96.0/no-minutes exhausted), boundary (96.0/30 constrained), and unchanged neighbors (85.0 constrained, 65.0 tightening). [class: REPOSITORY_TEST]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the focused suite. [class: REPOSITORY_TEST]
- Commit: `feat: qualify the quota governor exhausted class with the start floor`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/quota_governor.py` (Task 1)
- `scripts/test_quota_governor.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/quota_window_probe.py`; the probe already carries the floor's margin logic and is consumed as-is.
- `agents/skills/maintenance/quota-policy.md` and `agents/skills/plans/budget-gate.md`; the corpus side is the semantics' home, not a consumer to edit.
- The exhaustion-mining arm (:153-166) and the secondary-window reporting; behavior pinned unchanged.
- The governor's consumers' defer arithmetic; the verdict vocabulary is unchanged.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-quota-governor-exhausted-percent-ignores-start-floor.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_governor.py -q
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Qualify the exhausted class with the start floor

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/quota_governor.py`
- `scripts/test_quota_governor.py`

Primary class anchors:
- The used-branch of `evaluate_pressure` in `scripts/quota_governor.py`

- [x] Baseline demonstration: the witnessed 96.0/101 report returns the exhausted class from `evaluate_pressure`, before any edit. [class: REPOSITORY_TEST]
- [x] The used-branch qualifies `exhausted`: wall (100.0-plus) or 95-plus with `minutes_remaining` below 30; a floor-held 95-plus reading falls through to `constrained` with a reason naming the start floor; an unreadable floor keeps `exhausted`. [class: IMPLEMENTATION_REQUIRED]
- [x] Focused tests land in `scripts/test_quota_governor.py` covering the six Done-when cases. [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the focused suite. [class: REPOSITORY_TEST]
- [x] Commit: `feat: qualify the quota governor exhausted class with the start floor`
