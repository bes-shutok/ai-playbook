# Plan: Route quota-reset wakes through each runtime

Backlog origin: docs/history/backlog/2026-12-09-reset-successor-ten-minute-margin-conflicts-with-request.md
Driving force: efficiency
Surface: `agents/skills/maintenance/quota-policy.md`, `agents/skills/maintenance/SKILL.md`, `agents/skills/maintenance/scheduling.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/claude.md`, `agents/skills/maintenance/codex.md`, `agents/skills/maintenance/zcode.md`, `agents/skills/maintenance/zcode-scheduling-primitives.md`, `agents/skills/maintenance/zcode-dispatch-ladder.md`, `agents/skills/maintenance/zcode-quota-effort.md`, `agents/skills/maintenance/zcode-recurring-recipe.md`, `docs/maintenance/operator-directives.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-09-reset-successor-margin.md
Plan review record: the review series .ai-playbook/reviews/2026-12-10-plan-review-runtime-scoped-reset-successors-r*.md
Execution budget: 5h total, largest task 2h
Executed: yes (68e3eec168c7596f2d06d94558c3c6829f017236 pre-archive reviewed task boundary)

## Terms

- Runtime: the agent application running maintenance.
- Quota reset: when the provider starts a new five-hour allowance.
- Reset successor: a scheduled maintenance wake after the quota reset.
- Carrier: the scheduled task that can deliver the wake.
- Read-back: a fresh check that the carrier is armed for the intended time.

## Why

Maintenance can wait ten extra minutes after quota resets. The shared instructions also point to one runtime's carrier rules even when another runtime is running.

## Gist & Examples

TLDR: Ask for a wake one second after reset and use the current runtime's scheduling rules, so eligible work can resume sooner.

Before: Shared instructions add ten minutes and point to the ZCode recipe.

After: Shared policy gives the requested time. A runtime with a verified carrier arms a wake that can fire at or after that time.

Edge cases: If the carrier cannot be verified or the runtime has no timed operation, use its existing fallback. Recheck quota on wake before starting work.

## Outcome

Maintenance can request a near-immediate wake after a verified quota reset.

- Each runtime uses its own supported carrier and recognition rule.
- The report states the actual verified fire time or the existing fallback result.

Observable witness: the quota-wall doctrine suite verifies the D-18 rewrite's exact first-commit SHA through the second commit's witness pin. The landing-helper suite verifies the two commits land together only after tests pass.

Gate delta: none. Replace the shared ten-minute delay and cross-runtime links. Add no scheduling primitive, refusal class, or field.

## Assumptions

- The answered question authorizes a one-second margin and runtime-specific carrier routing.
- The runtime inventory defines names. Execute-plan deferrals in that inventory do not establish maintenance capabilities.
- A verified timed operation can have coarser precision than the shared requested instant.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:** Correct time calculation, supported carrier selection, and truthful read-back.

**Done when:**

- Every shared reset path uses the same lower bound of the verified reset time plus one second.
- A runtime with verified second precision requests that exact time. A coarser carrier can only use its earliest verified time at or above the bound.
- Without a verified operation or verifiable fire time, the existing fallback preserves the work and reports the limitation.
- A fired wake rechecks quota before work and leaves the existing pause rules in force.
- Existing recurring cadence, branch claims, and unsupported-runtime routing still work.
- A matching one-shot before the lower bound cannot satisfy reset coverage. A fresh, qualifying match is reused without creating a duplicate.

**Ship when:** none. Verify the policy against repository evidence. A runtime with insufficient evidence retains its existing fallback.

## Review Scope

**Explicit must-fix:**

- agents/skills/maintenance/quota-policy.md (Task 1)
- agents/skills/maintenance/SKILL.md (Task 1)
- agents/skills/maintenance/scheduling.md (Task 1)
- agents/skills/maintenance/decisions.md (Task 1)
- agents/skills/maintenance/template-authoring.md (Task 1)
- agents/skills/maintenance/claude.md (Task 1)
- agents/skills/maintenance/codex.md (Task 1)
- agents/skills/maintenance/zcode.md (Task 1)
- agents/skills/maintenance/zcode-scheduling-primitives.md (Task 1)
- agents/skills/maintenance/zcode-dispatch-ladder.md (Task 1)
- agents/skills/maintenance/zcode-quota-effort.md (Task 1)
- agents/skills/maintenance/zcode-recurring-recipe.md (Task 1)
- docs/maintenance/operator-directives.md (Task 1)
- scripts/test_quota_wall_doctrine.py (Task 1)
- scripts/land_squash.sh (Task 2)
- scripts/test_land_squash.py (Task 2)

## Tasks

### Task 1: Move the reset-time rule to shared policy and route carriers by runtime

Files:

- agents/skills/maintenance/quota-policy.md
- agents/skills/maintenance/SKILL.md
- agents/skills/maintenance/scheduling.md
- agents/skills/maintenance/decisions.md
- agents/skills/maintenance/template-authoring.md
- agents/skills/maintenance/claude.md
- agents/skills/maintenance/codex.md
- agents/skills/maintenance/zcode.md
- agents/skills/maintenance/zcode-scheduling-primitives.md
- agents/skills/maintenance/zcode-dispatch-ladder.md
- agents/skills/maintenance/zcode-quota-effort.md
- agents/skills/maintenance/zcode-recurring-recipe.md
- docs/maintenance/operator-directives.md
- scripts/test_quota_wall_doctrine.py

Evidence:

- The approved question and investigation entry name the changed timing and runtime boundaries.
- The shared policy, three runtime adapters, and D-18 supply the current routes.
- The runtime inventory lists canonical IDs and an additional deferred entry. It does not certify maintenance scheduling operations.
- The quota-wall doctrine suite pins the authoring reset arm and D-18 history.

Plan-owned decisions: The shared policy owns the lower bound. Only the matching adapter owns the operation, coverage and read-back. Keep all existing fallbacks for unsupported or unverified operations.

- [x] In shared quota policy, define the requested instant as the verified primary reset epoch plus one second. A wake must re-probe quota before serving work. Reject a clamped, stale, or unresolved reset timestamp. Keep the existing past-time refusal. Preserve the documented ZCode-only GMT+8 conversion of its own displayed wall timestamp in its quota overlay. Other runtimes need their own verified source or take the existing fallback. Route D-18 primary pauses to the loaded adapter before stopping. Keep the Step 5 wall and below-floor coverage rules separate. Keep secondary-only quota report-only. [class: IMPLEMENTATION_REQUIRED]
- [x] Route shared references to the common quota rule and matching adapter. Audit live references to the ZCode primitive module. Keep references whose callers are ZCode-specific. Update only the arming pointer in D-18 and carry the existing sanctioned SHA join through the same run's landing procedure. [class: IMPLEMENTATION_REQUIRED]
- [x] Preserve Claude recognition and read-back, ZCode carrier choices and fallbacks, and Codex retain-and-report behavior. Use the exact instant where seconds are verifiable. If only coarser precision is verified, use the earliest verified non-early time and report it. Check the lower bound against the fresh listed fire time for both new and reused records, including already-exists responses. Keep existing identity and upper-window checks. An early or stale match cannot satisfy reset coverage. Retain the existing fallback if no verified eligible fire remains. Keep deferred runtimes without verified maintenance behavior deferred. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace the stale ten-minute authoring pin with checks for the shared rule and its consumer references. Verify primary pause, explicit wall, below-floor coverage, and secondary-only cases. Compare exact and coarse timing. Compare an early same-mandate match to a qualifying match. Include a clamped probe, stale observation, and an unsupported timed create. Check that the GMT+8 conversion belongs only to the ZCode route. Preserve the existing D-18 history witness and avoid a new test gate. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify remaining timing and primitive references, focused quota-wall tests, whitespace and skill byte limits. Pay for growth in the edited passages by removing repeated timing literals and runtime descriptions. [class: IMPLEMENTATION_REQUIRED]

## Operator decision rider

The operator answered `docs/history/questions/2026-12-12-d18-squash-witness-landing.md` with `1` on 2026-12-12 and authorized a scoped plan revision for a reviewed two-commit witness-preserving landing. Task 2 implements that route. The answer file remains open through this plan's archive commit.

### Task 2: Preserve a reviewed witness commit through landing

Files:

- scripts/land_squash.sh
- scripts/test_land_squash.py
- scripts/test_quota_wall_doctrine.py

Admission witness: `docs/history/questions/2026-12-12-d18-squash-witness-landing.md`.
Expected catch: rare, when a directive landing needs an exact commit SHA pin.
False-positive cost: one extra commit in that landing. Review by 2027-03-12.
The operator answer approves the net machinery growth.

- [x] Add `--preserve-commits` for exactly two commits on the current base. Test them, then fast-forward both under the existing lock. If rebase would change the witness SHA, stop and keep the branch for pin refresh and review. Keep default squash behavior unchanged.
- [x] Test the two-commit path, witness ancestry, and post-test landing. Confirm default mode still creates one squash commit.
- [x] Rebuild the branch as two commits. Commit one changes D-18. Commit two pins its SHA and includes reviewed remaining changes. Confirm the doctrine test passes.
- [x] Run both focused suites, hygiene, skill budget, and diff checks. Run a focused code review on the full delta before landing.

## Disposition of migrated backlog items

- Completed by this plan: `docs/history/backlog/2026-12-09-reset-successor-ten-minute-margin-conflicts-with-request.md`.

## Disposition of question file

- Resolution: operator.
- Operator answer, verbatim: "1". The answer authorizes the scoped plan revision for a reviewed two-commit witness-preserving landing.
- Disposition: the question file moves to `docs/history/questions/answered/` in this archive commit because it approves machinery and remains the admission witness.
- Deciding commit: this execution landing, which carries the implementation, witness pin, and archive.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q` checks the current doctrine and pins.
- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_land_squash.py -q` checks the landing helper, including the two-commit witness path.
- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` checks changed skill limits.
- `git diff --check` checks whitespace.
