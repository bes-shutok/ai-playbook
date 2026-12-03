# Plan: Keep Maintenance Active Through the 5-Hour Quota Window
Backlog origin: docs/history/backlog/2026-12-03-quota-pause-token-percent-vs-window-time-start-floor.md
Driving force: automation
Surface: scripts/quota_window_probe.py, scripts/test_quota_window_probe.py, agents/skills/maintenance/quota-policy.md, agents/skills/maintenance/zcode-quota-effort.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/template-execution.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-03-quota-pause-start-floor-lean-check.md
Cause evidence: scripts/quota_window_probe.py:411, agents/skills/maintenance/quota-policy.md:16, agents/skills/maintenance/decisions.md:35
Lean claim: no new machinery; a time-floor check reuses the existing quota report and reset path.
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-quota-pause-start-floor-vs-token-percent-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (a1b1b08baba03b9bff72069ccbc273b341a6654b)

## Terms

- **Quota window:** The provider's primary five-hour allowance window.
- **Start floor:** The existing 10 percent of the window, or 30 minutes remaining, that admits a new pick.
- **Usage-only pause:** A pause caused by the probe's used-percent or projected-cost reading while at least the start floor remains.
- **Work-to-wall:** Continue eligible work until a provider wall or the last safe start boundary, then resume after reset.

## Why

The probe, the 95% stop arms in the quota policy and scheduled execution blueprint, and D1/D2 lane selection each let used-percent stop work while time remains. Scheduling assembles execution children from that blueprint, so its independent park is live. That contradicts the operator's 2026-12-03 direction to keep working through the five-hour window.

## Gist & Examples

TLDR: Let the existing time floor govern usage-only pauses, so maintenance keeps taking eligible work until the five-hour boundary, in service of automation.

**Before (today):** With 96 percent used and 101 minutes remaining, the probe returns `pause` because used-percent is at least 90. The maintenance turn stands down while the clock still admits work.

**After (this plan):** With 96 percent used and 101 minutes remaining, the probe returns `continue`, D2 selects in-session authoring, and the 95% parks in both the quota policy and scheduled execution blueprint do not fire; if clocked and idle dispatch are unavailable or refuse, D1 selects in-session execution when the session can carry the work. At 29 minutes remaining, D2 starts no new pick and the existing reset route applies. A provider wall during a pick keeps the existing reset-continuation path.

**Edge cases:** At exactly 30 minutes, the start floor admits a pick. Below 30 minutes, it withholds new starts. Unknown probe data and an actual provider wall keep their existing handling. Codex has no verified timed-create primitive, so its existing recurring-turn fallback remains the documented limit; this plan does not claim an exact wake it cannot arm.

## Outcome

The probe, quota policy, D1 and D2 lane selection, runtime overlay, and scheduled execution blueprint use the 30-minute time floor to admit work through usage-only thresholds until the five-hour window ends.

- A high used-percent or projected-cost reading does not pause eligible work while at least 30 minutes remain; D2 chooses the in-session authoring path when its other conditions hold; D1 chooses in-session execution when the higher dispatch legs are unavailable or refuse and its other conditions hold.
- The 95% stop arm applies only when fewer than 30 minutes remain; below the start floor, no new pick begins and remaining work uses the existing reset path.
- A scheduled execution child with 96 percent used and 101 minutes remaining continues its mandate; at 29 minutes remaining, it parks the remainder and uses the existing reset route.
- Provider walls, probe errors, and exhausted governor decisions retain their existing handling.
- No new scheduler primitive, state field, validator, or gate is added.

Gate delta: Removes the usage-only pause, the 95%-while-time-remains stop, and D1/D2 above-max-percent exclusions from in-session execution and authoring when the clock admits a pick; keeps the below-floor start hold, provider-wall resume, governor-exhausted defer, and unknown-data fallback. Adds no gate, fence, protocol layer, schema field, or pausing task condition. The implementation reuses the existing probe and reset path. Blocking review-layer step: the existing review-plan round remains required under `agents/skills/plans/plan-quality-gate.md`; no review round is added.

## Assumptions

- The 30-minute start floor set by `docs/history/plans/completed/2026-11-30-dispatch-threshold-work-to-wall.md` remains the admission boundary; basis: the completed plan and the backlog's explicit 5-hour direction.
- The probe is the cause-bearing surface: `evaluate_pause` returned `pause` for 96 percent used and 101 minutes remaining, with reason `used_percent 96.0 at or above 90`; basis: direct call to `scripts/quota_window_probe.py` on 2026-12-03.
- The probe's existing estimate of remaining token cost is advisory while time remains above the floor; a real provider wall remains authoritative and takes the existing reset route; basis: the operator's direction to continue until the five-hour limit and the existing mid-run wall arm in `agents/skills/maintenance/quota-policy.md`.
- The investigation prompt names policy files but omits the probe that emits the blocking result. Include the probe and its existing test suite because policy-only edits cannot change that result; basis: the direct reproduction and `scripts/quota_window_probe.py:evaluate_pause`.
- Codex cannot verify a timed-create primitive in this runtime. Keep its existing recurring-turn fallback and report this limit; basis: `agents/skills/maintenance/codex.md`.

Decision points requiring a grill: none remain. Maintenance-selected authoring records the simplest in-scope choice, supported by the operator's 2026-12-03 direction and the reproduced probe result.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the probe admits usage-only pause cases at or above the 30-minute floor and preserves the below-floor route.
- Continuity: provider walls and exhausted governor decisions still defer work through their existing paths.
- Coherence: the probe, quota policy, and runtime overlay describe the same boundary.

**Done when:**
- Given 96 percent used and 101 minutes remaining, the probe returns `continue` and does not arm a pause flag.
- Given 96 percent used and exactly 30 minutes remaining, the new pick is admitted; with 29 minutes remaining, no new pick starts and the existing reset route applies.
- Given a provider-wall report, the existing reset-continuation behavior is preserved.
- Given 96 percent used and 101 minutes remaining, D2 selects in-session authoring and the quota policy does not park the lane.
- Given a usable `continue` result at 96 percent used with 101 minutes remaining, clocked and idle execution dispatch unavailable or refused, and an in-session-capable session, D1 selects in-session execution. Given 29 minutes remaining with the same dispatch conditions, it does not start a new in-session execution and follows the existing park-with-carrier route.
- The focused quota probe suite, byte-budget gate, no-em-dash check, and public-hygiene scan pass.

**Ship when:** None for this routine repository change. Evidence owner: the implementation task log. Closure: focused suite and named gates pass on landed bytes.

## Review Scope

**Explicit must-fix:** findings on the paths below are in scope when they affect the stated behavior.

**Production code:**
- `scripts/quota_window_probe.py`

**Tests:**
- `scripts/test_quota_window_probe.py`; the executor selects exact cases from the test file and source.

**Documentation and operative instructions:**
- `agents/skills/maintenance/quota-policy.md`
- `agents/skills/maintenance/zcode-quota-effort.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/template-execution.md`

**Out of scope:**
- New scheduler APIs, automation classes, state fields, or fallback machinery.
- Changes to secondary-window reporting, pricing, or the governor's exhausted class.
- Claiming exact Codex wake timing when no timed-create primitive is verified.

## Validation Commands

- `scripts/py_guard.sh python3 -m pytest scripts/test_quota_window_probe.py -q`
- `python3 scripts/skill_text_budget.py --check`
- `bash scripts/check-no-em-dash.sh touched`
- `bash scripts/scan-public-hygiene.sh`
- Search the quota signal names and pause reasons across all scoped files; verify every reference still resolves to its owner.

## Tasks

### Task 1: Resolve usage-only pauses by the time floor

- [x] Add failing cases to the existing quota-probe suite for usage at or above the 90 percent threshold with 101, 30, and 29 minutes remaining. The 101-minute and exact-floor cases expect `continue`; the below-floor case expects the existing reset disposition. Include an above-remaining-cost case at 101 minutes and prove it follows the operator-selected work-to-wall behavior.
- [x] Change `scripts/quota_window_probe.py:evaluate_pause` so a usage-only or projected-cost pause does not stop work when the binding primary window has at least 30 minutes remaining. Keep the below-floor pause/reset branch, malformed or unknown input handling, and actual provider-wall behavior intact. Do not edit a state field or add a new flag.
- [x] Update the 95% stop-before-exhaustion arm in `agents/skills/maintenance/quota-policy.md` so it parks only when the time floor is no longer met. Preserve the actual provider-wall, reset-continuation, governor-exhausted, and unknown-data branches.
- [x] Update `agents/skills/maintenance/decisions.md` so D2 treats a usable `continue` result with at least 30 minutes remaining as eligible for in-session authoring even when used-percent is at or above the current max threshold. Preserve other D2 guards and the quota signal record.
- [x] Update D1’s in-session execution fallback in the Execution-lane carrier-selection ordering to use the same usable `continue` result and 30-minute start-floor condition; with clocked and idle legs unavailable or refusing and the session able to carry the work, a 96-percent-used, 101-minute-remaining probe selects in-session execution. Preserve leg ordering, fleet-cap and target-collision guards, and park-with-carrier behavior when the floor or other eligibility conditions fail.
- [x] Update `agents/skills/maintenance/zcode-quota-effort.md` to match the probe, Step 4, and D2 behavior. Keep Codex's documented recurring-turn fallback without claiming an exact timed wake.
- [x] Update the stop-before-exhaustion arm in `agents/skills/maintenance/template-execution.md` to use the same 30-minute boundary, so a scheduled execution child at 96 percent used and 101 minutes remaining continues its mandate and parks only below the floor. Preserve provider-wall, reset-continuation, and unknown-data handling.
- [x] Search all scoped files for percent-based stop language and reconcile each live reference. Keep each skill file within its byte cap, paying for operative-text growth with equivalent deletion in the same change.
- [x] Verify the probe boundary and provider-wall cases with `scripts/py_guard.sh python3 -m pytest scripts/test_quota_window_probe.py -q`; verify the D2 in-session case from the lane decision record with 96 percent used and 101 minutes remaining. Then run `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`, `bash scripts/check-no-em-dash.sh touched`, and `bash scripts/scan-public-hygiene.sh`. [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-03-quota-pause-token-percent-vs-window-time-start-floor.md`: deleted in this completion archive landing on 2026-12-03 (implemented by Task 1).
- Out-of-scope follow-up captured: `docs/history/backlog/2026-12-03-quota-governor-exhausted-percent-ignores-start-floor.md` (`scripts/quota_governor.py:29,170-173`, fenced out of scope by Outcome and Review Scope).

## Disposition of question file

- Resolution: `Resolution: operator` (A5 landing `lean-check` approval on 2026-12-03).
- Operator answer (verbatim): `"1"`
- Question file disposed to `docs/history/questions/answered/2026-12-03-quota-pause-start-floor-lean-check.md` (pruned `for: []`, kept as standing approval record in the same archive landing).
