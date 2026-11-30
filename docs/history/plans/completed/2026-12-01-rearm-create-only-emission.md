# Plan: Follow the Decided Action When Carrier Recovery Repeats a Listing

Backlog origin: docs/history/backlog/2026-11-25-rearm-discharge-create-emission-loop.md
Driving force: efficiency
Surface: agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/zcode-recurring-recipe.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: 7fe2be1f4, cf39e8c4a
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-01-plan-review-rearm-create-only-emission-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (55b4392e0 pre-squash tip)

## Terms

- Carrier: the scheduled automation that runs maintenance.
- Re-arm: restore a missing carrier.
- Park: retain a decided action and its payload for a later eligible session.

## Why

A ZCode turn with create available and delete absent listed automations repeatedly after deciding to re-arm. The dispatch ladder's recovery discriminator tells a session that catches itself re-listing to emit a delete, even when its recorded action is a create. The recurring recipe separately orders stand-down after two reads without consulting the ladder's exception.

## Gist & Examples

TLDR: Align repeated-listing recovery with the recorded action so carrier recovery uses its available call or preserves the existing park.

Before: a create-only recovery also sees a delete instruction when it detects repeated listings.
After: the existing owned-decision rule governs which call can come next. When it cannot be emitted, the existing park keeps the recovery available.
Edge cases: an enabled parent, foreign spawner, missing create capability, or unverified intent takes its existing route.

## Outcome

Make the ZCode dispatch ladder consistent with the recurring recipe for an already decided re-arm.

- The recovery example with a known dark parent and an owned create-only decision reaches create without another optional listing.
- A session with no admissible mutation follows the existing park path and reports the absent or unverified carrier accurately.

Gate delta: remove the unconditional delete discriminator and duplicate suppression prose, and replace the recipe's separate stop with a reference to the ladder. Use the existing ownership check, one-decision bound, verification and park. Add no mutation, guard, record or retry.

## Assumptions

- The exact incident is in `docs/history/backlog/2026-11-25-rearm-discharge-create-emission-loop.md`. The chosen repair addresses conflicting recovery instructions. Available evidence does not establish that the wording caused every skipped emission.
- `cf39e8c4a` shipped the separate deferred-target retention repair. Its queue and state writers are outside this plan.
- The recurring recipe's turn-start duty already owns whether create alone, delete plus create, or a park is appropriate. Ownership and the recognized enabled-parent short circuit stay there.
- The existing verified resume carrier and failed-emission park behavior stay in the dispatch ladder. This plan does not require an actual scheduling mutation during verification.

Decision points requiring a grill: make the existing owned-decision recovery rule the only two-listing precedence and keep the recipe as the action selector, maintenance-selected standing authorization 2026-12-01, Task 1.

## Standing constraints

- Keep the tested path for own-spawner delete plus create, without permitting a foreign delete.
- A missing or unreadable record gives no mutation authority. A successful call is verified by its owning recipe before clearing the park.
- Reuse the existing report and state. No new duty or host configuration.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: the recovery text selects the same call as the originating recipe in every replay.
- Simplicity: one discriminator uses the existing bound and retains the stand-down behavior without repeating it.

**Done when:**

- The witnessed create-only scenario, enabled-parent scenario and failure-to-emit scenario all have an unambiguous next action.
- Each changed file shrinks and the existing continuation scenarios and text checks pass.

**Ship when:**

- The changed instructions reach the ZCode authoring and execution runtime through the existing deployment procedure.

## Review Scope

**Explicit must-fix:** the following paths own the correction.

**Production code:**

- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 1)

**Tests:** none declared. Run the existing continuation suite for regression coverage and replay the recorded scenarios for the new call order.

**Plan-related extension:** include contract drift directly introduced by the change.

**Out of scope; reject unless plan-related:** changing adapters, queue or park schema, adding a launch mechanism, altering quota policy, or mutating a live automation to validate the plan.

## Validation Commands

Capture `TASK_BASE` before editing the task-owned files.

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$TASK_BASE" -- agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/zcode-recurring-recipe.md
bash scripts/scan-public-hygiene.sh
git diff --check "$TASK_BASE" -- agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/zcode-recurring-recipe.md
```

### Task 1: Use the existing owned-decision rule for recovery

Context surface: Terms, Standing constraints, Dispatch discipline and loop stand-down, and Turn-start carrier re-arm duty in `agents/skills/maintenance/zcode-recurring-recipe.md`.

Files:

- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/zcode-recurring-recipe.md`

- [x] Given the documented create-only turn with a dark parent and an owned decision already recorded before the first listing, expects exactly the recipe's create after a repeated optional listing. The same decision recorded only after the first listing does not qualify for the carve-out. A required verification still precedes mutation when its input is unresolved.
- [x] Given a verified enabled parent, expects no mutation. Given a cap-bound create with an eligible own spawner, expects the recurring recipe's existing path. Given a foreign spawner, expects no delete. Given an ordinary cap refusal with delete absent, expects the existing reactivation check where supported. Given refusal of the bounded emission after two optional listings, expects the existing note and park with no additional primitive call.
- [x] Given missing primitive access at precheck, expects the existing reduced-toolset disposition and no listing-loop reason. Given repeated optional reads and an admissible recorded action that remains unsent, expects the existing stand-down, listing-loop reason and identity-bound paired payload. Given a sent but unverified call, expects its existing verification or refusal disposition, with no optional relisting or claim of an armed parent. Given a later capable owner taking the parked decision, expects it to read the same payload and emit the existing action after the normal verification and admission checks. An ambiguous intent gives no mutation authority and takes the existing note or stand-down without inventing a payload.
- [x] Replay the cases from the turn-start input through the recovery decision before and after the edit, recording the exact next action and intent disposition. In Dispatch discipline and loop stand-down, merge the opening two-listing rule, the delete-only Discriminator and the repeated Emission-suppression witness and rule into one ordered branch using the current carve-out. After any required decision input, an owned, admissible pre-listing decision emits its recipe once. Otherwise stand down. Keep the existing verification and park dispositions after emission and preserve the existing lanes and resume fallback. Replace 'leave the parent armed' with the actual distinction between a verified standing parent and a dark or unverified one.
- [x] In Re-arm hygiene in the recurring recipe, replace the independent 'Loop guard' stop with a pointer to the ladder rule. Preserve the existing failure-note token and paired payload write when a re-arm is left unexecuted, and preserve the success clear after verification. Replay from the turn-start duty so the pointer is exercised before the ladder can be bypassed.
- [x] At execution closeout, apply the question-file disposition rules in Plan Lifecycle to the answered indefinite-operation question linked to the origin if it still names that origin.
- [x] Run the validation commands and compare each touched file's byte count with its pre-change baseline.
- [x] Commit: `maintenance: follow the decided carrier action after a repeated listing`

## Disposition of question file

Resolution: lean. The linked question docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md was answered before this run (its answer field records the operator indefinite-operation direction and the state-write lock approval); its for: entry named this plan's origin backlog row, which this run's archive change deletes, so the list then holds no live entries and the file takes the keep arm: moved to docs/history/questions/answered/ in the same change. Deciding commit: 55b4392e0 (exec/rearm-create-only-emission-t1 pre-squash tip; this plan lands as its run's squash commit on main).
