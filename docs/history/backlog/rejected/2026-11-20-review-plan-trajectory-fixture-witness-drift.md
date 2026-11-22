---
worth: no
reason: declined 2026-11-23 (stale): Trajectory fixture passes on current main; plan_readiness tests green (57 passed)
where: scripts/test_plan_readiness.py
added: 2026-11-20
---
# Backlog: ReviewTrajectoryPolicyFixtureTest asserts a review-plan trajectory sentence absent on main

- **Skill/step:** `scripts/test_plan_readiness.py` `ReviewTrajectoryPolicyFixtureTest::test_self_heal_trajectories_are_bounded_to_one_attempt`; asserts the sentence "When no prior blocker count exists, continue one review round to establish the trajectory baseline" exists in `agents/skills/review-plan/SKILL.md`; the skill text no longer carries it
- **Dedup probe:** searched open rows for `trajectory`, `review-plan fixture`; no existing row owns this

## Observed versus expected

Observed 2026-11-20: the fixture fails because the pinned witness sentence is absent from `review-plan/SKILL.md` (a skill-text drift from some prior landing). Expected: fixture green - either the sentence returns to the skill or the fixture pins the current witness text.

## Suggested correction

Re-derive the current trajectory-policy wording in `review-plan/SKILL.md` and update the fixture's pinned witness sentence (or restore the sentence if its removal was unintended).
