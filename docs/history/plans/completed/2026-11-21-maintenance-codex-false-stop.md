# Plan: Keep maintenance moving through eligible work

Authoring claim: maintenance-codex-false-stop (session 01a1fd29-335e-7671-aacd-ae20a0864c8e)
Driving force: automation
Plan review record: .ai-playbook/reviews/2026-11-21-plan-review-maintenance-codex-false-stop-p7ac99a84-r*.md
Backlog origins (scope of record):
- docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md
- docs/history/backlog/2026-11-21-maintenance-unverified-thread-occupancy.md
Executed: yes (800759b88e14951949580318f75d4761ae3b5a6e)

## Terms

- D2: maintenance's authoring-lane decision.
- D-17: the maintenance continuation directive and its existing regression scenarios.
- G1a/G1e: maintenance occupancy guards for authoring and execution lanes.
- Same-target claim: existing maintenance evidence that another live session owns the same target.

## Why

A prior maintenance turn found eligible work with substantial quota remaining but stopped before choosing the in-session authoring lane. It applied a child-only automation prerequisite too early and inferred occupancy from an unrelated thread, interrupting the requested continuous maintenance loop.

## Gist & Examples

TLDR: order maintenance decisions before path-specific prerequisites, and test the false stops, to keep eligible work moving under the automation force.

Before: with eligible D2 work, usable quota, no automation-listing primitive, and an unrelated active thread, maintenance can stop before D2 or infer a same-target hold.

After: with those inputs, D2 continues in-session; the thread alone does not prove same-target ownership, while prescribed runtime-scoped occupancy and global exclusivity evidence still govern holds.

## Outcome

Maintenance proceeds in-session through eligible tasks until it reaches an empty queue or a genuine primary five-hour quota pause.

- An absent child-dispatch automation primitive does not block an in-session authoring decision.
- An unrelated thread alone does not establish a same-target or exclusive-lane hold; existing guard evidence may still count its session as an ordinary occupant.
- A real same-target claim, a genuine quota wall, and the existing reset-anchored continuation retain their current behavior.

Gate delta: no new refusal class, hard gate, fence, protocol layer, schema field, or review-layer duty; the existing D-17 scenario suite gains two cases; no existing refusal or check is removed.

## Assumptions

- The correction belongs in the existing maintenance decision and occupancy rules; basis: the observed false stops occurred before a lane decision, and D-17 is already the continuation regression suite.
- Keep the Codex reset wake unchanged; basis: the source incident had substantial quota headroom and the existing adapter already handles a genuine five-hour reset.
- The existing scenario suite can express both false-stop conditions while preserving true holds; basis: it already covers quota, admission, and continuation outcomes.
- Simpler-design comparison: correcting ordering and extending the existing suite adds less machinery than a new validator or carrier and directly tests the existing contract.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: absent child automation primitives do not block D2 in-session authoring; thread presence alone does not establish same-target or exclusivity holds; ordinary occupancy still follows G1a/G1e evidence.
- Safety: true same-target holds, child re-arm safety, empty-queue termination, and genuine primary quota pauses remain covered.
- Maintainability: the fix extends existing decision text and the existing D-17 scenario suite without adding machinery.

**Done when:** the two regression cases pass alongside the existing continuation scenarios, and the five-hour reset wake and protected same-target case remain asserted.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md`: executed by this plan; D2 now chooses the in-session lane before child-only automation prerequisites, and the D-17 cases verify the eligible in-session result.
- `docs/history/backlog/2026-11-21-maintenance-unverified-thread-occupancy.md`: executed by this plan; thread presence alone no longer establishes occupancy, while runtime-scoped occupant and same-target evidence remain in force.

**Ship when:** none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 2)
- `agents/skills/maintenance/guards.md` (Task 2)
- `agents/skills/maintenance/SKILL.md` (Task 2)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (Task 1)
- `scripts/test_maintenance_codex_quota_wake.py` (Task 2)
- `scripts/test_maintenance_runtime_scope.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it directly implements a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link is weak or speculative, drop it with a one-line reason.

**Out of scope; reject unless plan-related:**
- Codex reset-wake scheduling and automation implementation; no evidence implicates it.
- New gate, validator, hook, lock, ledger, or required ceremony; no machinery admission witness.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_codex_quota_wake.py scripts/test_maintenance_runtime_scope.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: Pin both false stops before changing the rules

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/test_maintenance_d17_continuation_scenarios.py`

Primary class anchors:
- `MaintenanceD17ScenarioAgreementTest` in `scripts/test_maintenance_d17_continuation_scenarios.py`
- `MaintenanceD17GuardCompositionTest` in `scripts/test_maintenance_d17_continuation_scenarios.py`

- [x] Given in-session authoring with usable quota and no automation-listing or creation primitive, expect D2 to proceed; a child-dispatch selection still requires re-arm. [class: REPOSITORY_TEST]
- [x] Given an unrelated active thread without ordinary-occupancy or same-target evidence, expect lane eligibility; given evidence of an ordinary occupant or same-target claim, expect the existing capacity or collision behavior. [class: REPOSITORY_TEST]
- [x] Run the new scenarios against current rules and confirm both fail for the observed false-stop reasons. [class: REPOSITORY_TEST]
- [x] Commit: `test: pin maintenance false stops` [class: REPOSITORY_TEST]

### Task 2: Apply lane decision before child-only prerequisites

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/guards.md`
- `scripts/test_maintenance_d17_continuation_scenarios.py`
- `scripts/test_maintenance_codex_quota_wake.py`
- `scripts/test_maintenance_runtime_scope.py`

- [x] Order the existing lane decision before child-only prerequisite checks; in-session D2 must need no automation listing or creation, while child dispatch retains re-arm-first safety. [class: IMPLEMENTATION_REQUIRED]
- [x] Treat active-thread presence alone as insufficient; preserve runtime-scoped ordinary-occupant counting and all state-file, armed, fired, widened, and discovery evidence arms. Preserve fleet-cap rules, global collision, same-target holds, and audit/re-triage exclusivity. [class: IMPLEMENTATION_REQUIRED]
- [x] Given usable quota, an empty eligible queue still ends the loop; given a genuine primary quota wall, the existing reset-anchored wake resumes after reset. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the D-17 suite for both false-stop cases and its existing quota and empty-queue scenarios. [class: REPOSITORY_TEST]
- [x] Run `scripts/test_maintenance_codex_quota_wake.py` and verify the reset-anchored wake. [class: REPOSITORY_TEST]
- [x] Run `scripts/test_maintenance_runtime_scope.py` and verify ordinary occupancy, fleet-cap, and same-target behavior. [class: REPOSITORY_TEST]
- [x] If operative skill text grows, delete equivalent bytes in the same change; do not add a growth-debt note. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: order decisions and preserve occupancy evidence` [class: IMPLEMENTATION_REQUIRED]
