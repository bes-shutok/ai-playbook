# Plan: Maintenance continues through queue exhaustion or Codex quota reset

Backlog origins (scope of record):
- docs/history/backlog/2026-11-21-maintenance-codex-step0-rearm-false-stop.md
- docs/history/backlog/2026-11-21-codex-quota-wake-after-reset-margin.md

Driving force: automation
Plan review record: .ai-playbook/reviews/YYYY-MM-DD-plan-review-maintenance-continuous-through-queue-or-quota-r*.md
Execution budget: 2.5h total, largest task 1.5h
Executed: yes (fdfaa1d694ff02e71b4657cbf057ee95ce3601a7)
Authoring claim: maintenance-continuous-through-queue-or-quota.md (session 01a1fd3c-761e-70a0-a856-28a001a013cc)

## Design Invariants (CR Guard)

- The completed Codex false-stop plan lets eligible in-session work proceed without child-only automation primitives at D2. This plan keeps that route and also makes the earlier Step 0 carrier prerequisite runtime-aware; no task may move a child-only prerequisite ahead of an independent in-session lane decision (`docs/history/plans/completed/2026-11-21-maintenance-codex-false-stop.md`).
- Codex quota wake remains same-thread and exact-token. The scheduler must retain target locking, fresh state and quota checks, wake reconciliation, and the replacement wake when the provider still reports a primary pause (`agents/skills/maintenance/codex.md`; `scripts/execute_plan_resume_watcher.py`).

## Terms

- **Primary quota wall:** the provider's verified primary Codex usage limit, with a reported reset epoch.
- **Reset wake minute:** the first supported unique launchd minute at or after the fresh provider reset epoch.
- **Already-due reset:** a fresh reset epoch at or before the current time while the provider still reports the primary quota pause.

## Why

The previous maintenance session stopped before survey because Codex could not list or mutate the recurring parent carrier. When a real five-hour quota wall does occur, the existing Codex wake adds ten minutes after reset, delaying the requested continuation.

## Gist & Examples

TLDR: let maintenance reach its existing lane decision when parent-carrier tools are absent and resume at the first supported reset minute, improving automation continuity.

Before: the Step 0 carrier re-arm path can stop an otherwise usable Codex session before it surveys work; after a primary reset, the Codex wake also waits an extra ten minutes.

After: Step 0 consults self-heal for the missing runtime primitive and continues through independent survey and lane guards; a verified quota wall schedules the existing same-thread wake at the reset wake minute. If the provider still reports a pause when that wake fires, its existing fresh check and replacement path runs.

Edge cases: an explicit user stop, a real ownership or safety hold, and an empty eligible queue keep their existing outcomes. Missing automation listing never proves that a carrier is live. Other launchd callers keep their own margins.

## Outcome

Codex maintenance processes eligible work until the queue is empty or its primary quota window closes, then resumes immediately after the reported reset.

- A missing parent automation-listing or mutation primitive does not prevent independent survey and lane decisions from running.
- A non-user-only Step 0 blocker gets the required single self-heal consultation before a stop is judged unrecoverable.
- The existing Codex same-thread quota wake fires at the reset wake minute and retains its state and quota checks.

Gate delta: no new refusal class, hard gate, fence, protocol layer, state field, scheduler, automation primitive, or required ceremony; the existing Step 0 blocker route is clarified and the existing Codex wake margin changes from 600 seconds to zero for initial and replacement wakes.

## Assumptions

- The user's “right after 5h” direction means the first supported unique launchd minute at or after the provider's fresh reset epoch; the existing fire-time quota check remains authoritative if the provider resets late. Basis: the two origin rows and the current wake implementation (`docs/history/backlog/2026-11-21-codex-quota-wake-after-reset-margin.md`; `scripts/execute_plan_resume_watcher.py`).
- The existing maintenance and Codex wake scenario suites are the owning regression surfaces. Basis: the source paths and current test assertions in `scripts/test_maintenance_d17_continuation_scenarios.py` and `scripts/test_maintenance_codex_quota_wake.py`.

Decision points requiring a grill: none remain.

## Standing constraints

- Keep the ZCode carrier re-arm recipe intact when its listing and mutation primitives are available; this plan only defines the Codex missing-parent-primitive path.
- A carrier is reported live only when current supported evidence verifies it. Do not infer or fabricate a parent automation identifier.
- Preserve D-18 empty-queue, blocked-stop, and quota-pause exit duties and all existing maintenance lane guards.
- Set zero reset margin only in the Codex quota-wake scheduler's initial and replacement scheduling calls. Keep the shared launchd helper default and other runtime behavior unchanged; the shared quota policy delegates adapter-owned wake timing generically, and `codex.md` owns the concrete Codex timing rule.
- Keep all operative skill changes within the repo-wide skill text byte budget: any growth beyond the cap is paid for with equivalent deletion in the same change.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a Codex session with usable quota and no parent automation listing still reaches survey and the existing lane decision; genuine user-only, ownership, safety, quota, and authorization guards remain effective.
- Timing: initial and replacement Codex quota wakes use the first supported unique launchd minute at or after the fresh reset, while the fresh fire-time checks still handle a provider that remains paused.
- Maintainability: the Codex-only margin is explicit at its call sites; shared defaults and other carriers retain their existing margins.

**Done when:**
- Both tasks' focused RED/GREEN witnesses pass; the full suite has no new failures beyond the baseline in Execution evidence; hygiene and skill-text budget gates pass.
- The plan completion pass records both origin dispositions in the completed plan and deletes both covered backlog rows according to the existing lifecycle.

**Ship when:**
- No external deployment or human-owned dependency; repository landing is sufficient.

## Review Scope

**Explicit must-fix:** findings causally related to the new Step 0 fallback, self-heal handoff, reset timing, fire-time recheck, or their preservation requirements.

**Production code and skill text:**
- `agents/skills/maintenance/SKILL.md` (Task 1)
- `agents/skills/maintenance/codex.md` (Task 2)
- `agents/skills/maintenance/quota-policy.md` (Task 2)
- `scripts/execute_plan_resume_watcher.py` (Task 2)
- `agents/skills/maintenance/CHANGELOG.md` (Task 2)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (Task 1)
- `scripts/test_maintenance_codex_quota_wake.py` (Task 2)
- `scripts/test_execute_plan_resume_watcher.py` (Task 2)

**Out of scope; reject unless plan-related:** unrelated maintenance routing, other runtime adapters, other launchd schedule margins, new scheduler or automation state, and unrelated quota behavior.

## Documentation Impact Assessment

Update `agents/skills/maintenance/SKILL.md` at the existing Step 0 runtime entry, `agents/skills/maintenance/codex.md` at the existing quota wake timing contract, and `agents/skills/maintenance/quota-policy.md` so the shared ten-minute margin is scoped to the generic carrier arm and adapter-owned same-thread wake timing is delegated to the active adapter; the Codex adapter names its reset-minute exception explicitly. Record the behavior change in the existing maintenance change log. No new documentation home is needed; these are the existing sources of truth for the affected behavior.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh -- python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh -- python3 -m unittest discover -s scripts -p 'test_maintenance_codex_quota_wake.py' -q
scripts/py_guard.sh -- python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
mise run test:required
```

## Execution evidence

- Task 1 implementation and commit: `0ac76685a` (`maintenance: continue independent work without parent carrier tools`).
- Task 1 RED and GREEN command: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh -- python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q`; GREEN at HEAD `0ac76685a` (13 passed, 14 subtests passed).
- Task 1 hygiene and byte-budget checks: `bash scripts/scan-public-hygiene.sh` and `scripts/py_guard.sh -- python3 scripts/skill_text_budget.py --check`; both returned `OUTCOME: pass` at HEAD `0ac76685a`.
- Pre-implementation full-suite baseline: two unchanged stale-string assertions failed: `scripts/test_authoring_raced_pick_continuation.py::RacedPickContinuationContractTest.test_payload_claim_duty_segment_pins_continuation_tokens` and `scripts/test_plan_readiness.py::ReviewTrajectoryPolicyFixtureTest.test_self_heal_trajectories_are_bounded_to_one_attempt`; each was reproduced individually before implementation.

### Task 1: Reach the lane decision when Codex cannot inspect its parent carrier

Context surface: the plan's Terms and Standing constraints.

Files:
- `agents/skills/maintenance/SKILL.md`
- `scripts/test_maintenance_d17_continuation_scenarios.py`

Primary class anchors:
- `Step 0` in `agents/skills/maintenance/SKILL.md`

- [x] Step 0 runtime-capability behavior: given the Codex parent carrier requires a listing operation unavailable in the active tool surface while primary quota remains usable, expects one self-heal consultation for that non-user-only blocker followed by the independent survey and existing lane decision when their guards pass. [class: IMPLEMENTATION_REQUIRED]
- [x] Carrier evidence safety: given no supported listing or mutation result, expects no claim that the parent carrier is live and no guessed re-arm; a user-only stop, real ownership/safety hold, or empty eligible queue retains its existing disposition. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the focused scenario check → expect RED for the absent-parent-primitives case and its self-heal/continue ordering. [class: REPOSITORY_TEST]
- [x] Add the smallest capability-based, tool-agnostic Step 0 wording that routes a missing parent-carrier capability through the existing blocker recovery contract while leaving the ZCode re-arm path intact; do not name Codex or another runtime in shared prose. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the focused scenario check → expect GREEN, including the existing D-18 empty-queue and blocked-stop outcomes. [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: continue independent work without parent carrier tools` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Wake Codex maintenance at the primary reset

Context surface: the plan's Terms and Standing constraints.

Files:
- `agents/skills/maintenance/codex.md`
- `agents/skills/maintenance/quota-policy.md`
- `scripts/execute_plan_resume_watcher.py`
- `scripts/test_maintenance_codex_quota_wake.py`
- `scripts/test_execute_plan_resume_watcher.py`
- `agents/skills/maintenance/CHANGELOG.md`

Primary class anchors:
- `CodexQuotaWakeScheduler` in `scripts/execute_plan_resume_watcher.py`
- `compute_unique_launchd_minute` in `scripts/execute_plan_resume_watcher.py`

- [x] Initial wake: pre-lock and under-lock calculations use the first unique launchd minute at/after the verified reset; the production result carries that epoch. [class: IMPLEMENTATION_REQUIRED]
- [x] Already-due initial pause: if reset ≤ now and a fresh quota guard still reports pause, use bounded `now + 60`; if quota is usable, arm nothing. [class: IMPLEMENTATION_REQUIRED]
- [x] Already-due initial test: pin paused → `now + 60` and usable → no wake. [class: REPOSITORY_TEST]
- [x] Replacement: if fresh quota still reports pause at fire, preserve target and same-thread safeguards and schedule from the fresh reset; if still paused, keep the bounded short retry. [class: IMPLEMENTATION_REQUIRED]
- [x] Already-due replacement: reset ≤ now uses bounded `now + 60`; future reset uses its first unique minute. [class: REPOSITORY_TEST]
- [x] Candidate race: revalidate the final launchd occurrence immediately before arm; if it elapsed during lock or job preparation, preserve pending dispatch and select one future minute through the bounded path. [class: IMPLEMENTATION_REQUIRED]
- [x] Candidate race test: advance the clock past the first candidate during job preparation, after lock acquisition and before final arm; assert that candidate is never bootstrapped, exactly one future wake is armed, the pending target is preserved, and maintenance does not terminate without a carrier. [class: REPOSITORY_TEST]
- [x] Existing scheduler regression: pin Codex at the first unique minute after reset with zero margin; preserve generic and other-runtime margin assertions. [class: REPOSITORY_TEST]
- [x] Spent-pair recovery: if the first candidate expires after clearing a spent sentinel/marker pair and the one reselection refuses, restore the pair. [class: IMPLEMENTATION_REQUIRED]
- [x] Spent-pair regression: force that expiry and refusal; assert sentinel, marker, receipt, and target are preserved. [class: REPOSITORY_TEST]
- [x] Shared quota policy: keep the ten-minute margin on the generic carrier; delegate adapter-owned wake timing to the active runtime adapter. [class: IMPLEMENTATION_REQUIRED]
- [x] Shared-policy regression: pin generic ten-minute margin, runtime-neutral delegation, and the Codex zero-margin reset wake. [class: REPOSITORY_TEST]
- [x] Margin containment: non-Codex launchd callers retain their existing margins and scheduling behavior. [class: IMPLEMENTATION_REQUIRED]
- [x] Focused RED: cover initial/replacement timing, already-due initial pause/usable cases, candidate crossing, and shared-policy handoff; the replacement `now + 60` floor stays GREEN. [class: REPOSITORY_TEST]
- [x] Use zero margin for future initial and replacement Codex wakes; use `now + 60` for an already-due initial pause; preserve shared defaults and other callers' margins. [class: IMPLEMENTATION_REQUIRED]
- [x] Bound recovery to one future-candidate selection; do not retry indefinitely if time advances again. [class: IMPLEMENTATION_REQUIRED]
- [x] Update Codex timing prose, generic quota-policy delegation, assertions, and maintenance changelog; keep other callers unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Focused GREEN proves reset-minute selection, fire-time recheck, and paused-provider replacement. [class: REPOSITORY_TEST]
- [x] Run the full required validation commands listed above and resolve any task-caused failure. [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: resume Codex work at quota reset` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-21-maintenance-codex-step0-rearm-false-stop.md`, implemented by this plan; origin closed and deleted in this archive pass.
- `docs/history/backlog/2026-11-21-codex-quota-wake-after-reset-margin.md`, implemented by this plan; origin closed and deleted in this archive pass.
