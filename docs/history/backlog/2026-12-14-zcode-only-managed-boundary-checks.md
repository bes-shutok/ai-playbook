---
worth: yes
reason: the managed-boundary rules for ZCode maintenance turns run only inside a live turn, so repository tests cannot execute them; the operator does not expect to use ZCode again, so the checks stay parked as a ZCode-only item
where: agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/failure-cap.md, agents/skills/maintenance/scheduling.md, agents/skills/maintenance/zcode-context-audit.md, docs/maintenance/recurring-tasks/weekly-measurement-rider.md, agents/skills/session-rem/SKILL.md
added: 2026-12-14
seen: 0
level: cause
---

# ZCode-only managed-boundary checks need a turn harness

## Observed versus expected

**Observed:** the plan `docs/history/plans/2026-12-13-runtime-specific-locators-in-shared-maintenance.md` (Task 1 item 3) names checks that the skill text defines but no repository test runs. These are: deferring a due friction audit when its adapter supplies no input; keeping the park on a parked audit and discharging it on a later ZCode turn; launching no worker, child row, completion, or failure for a deferred audit; handling a source lost after launch with no foreign fallback; and publishing the weekly, registry, and session-rem counts from the chosen sources.

**Expected:** each rule has a repository test that drives a ZCode maintenance turn against fixtures.

**Covered already:** the script layer. The friction CLI reads no store without an explicit path (`scripts/test_friction_audit_source_inputs.py`), the non-ZCode resolver reads no store (`scripts/test_tool_runtime_stats.py`), and the explicit, configured, and default stores give distinct counts.

## Why not fixed now

No turn harness exists. Building one means driving the maintenance agent with a fake ZCode home and a stubbed automation listing. The operator said ZCode may not be used again, so this work is parked as ZCode-only.

## Proposed next step

If ZCode returns to use, build the turn harness and run the five rule groups above. If it does not, close this item with no work.
