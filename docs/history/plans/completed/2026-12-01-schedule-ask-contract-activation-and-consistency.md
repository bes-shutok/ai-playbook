# Plan: Apply the scheduling contract before maintenance work starts

Backlog origin: docs/history/backlog/2026-11-30-schedule-prefix-executes-maintenance-payload.md, docs/history/backlog/2026-11-30-schedule-ask-patch-rule-diverges-from-operator-correction.md
Driving force: simplicity
Surface: AGENTS.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/zcode-dispatch-ladder.md, docs/maintenance/development_lessons.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/decisions.md:4, docs/history/plans/completed/2026-09-19-scheduler-ops-contract-fix.md:266, docs/history/plans/completed/2026-10-10-maintenance-skill-size-refactor.md:184, docs/history/questions/2026-11-30-schedule-ask-contract-recurrence.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-schedule-ask-contract-activation-and-consistency-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (093b56fe9558cf951a8bfea129f7e86265b8aeb8)

## Terms

- Carrier: a saved automation that starts a session at its scheduled time.
- Payload: the work the carrier asks the future session to perform.
- Reschedule: an explicit request to move an identified carrier, subject to ownership.
- Timed ask: a request that gives a future fire time for a payload.

## Why

One timed ask started maintenance work immediately. Another changed an existing carrier when the operator expected a second one. The trigger rule moved from entry to a later maintenance step, and the operative copies still disagree about overlap. This placement can explain the observed early start. The incident record does not establish which instructions the session had loaded.

## Gist & Examples

TLDR: Apply one scheduling contract at maintenance entry and retire the stale patch rule and duplicate trigger text for simplicity.

- Before: A timed request to execute a plan can be read as an immediate execution request. A request to add a run can move an existing carrier.
- After: A timed request arms its own carrier and reports the ID and next fire. An explicit reschedule can move the asking session's identified carrier. An immediate execution request starts the requested work.
- Edge cases: Ambiguous times still require confirmation. A request to resume at a future time follows the timed route. An unattended carrier follows its own payload, even when the payload names a time. If pending re-arm takes the sole available creation, the requested one-shot is reported unscheduled. Creation refusal follows the existing fallback and reports the request as unscheduled if that fallback fails.

## Outcome

The outer request determines whether maintenance schedules work or starts it now.

- The repository entry instructions own the create-versus-move decision. The maintenance frontmatter covers timed asks and explicit carrier updates and the body points to the contract before cycle and mode logic.
- Lessons 86 and 87 describe how listing exposes overlap and payload-side checks resolve it. The late module drops duplicate interactive scheduling and time-resolution text, and the router and ladder drop their duplicate coverage tests.

Gate delta: none. This moves the existing interpretation ahead of payload work and reconciles the recorded create-versus-move decision. It adds no guard, refusal class, required confirmation, validator, or state.

## Assumptions

- The recorded wait is satisfied. The fleet plan is archived with execution evidence in `docs/history/plans/completed/2026-11-30-dispatch-threshold-work-to-wall.md`, landed by `c7f511f81`.
- The add-versus-move behavior follows the 2026-11-29 correction recorded in the second backlog origin. The session-owned receipt remains authoritative under Task 2 of `docs/history/plans/completed/2026-10-17-schedule-ask-session-owned-automation.md`. A reschedule can satisfy the ask after the current session verifies its update of its own record. A foreign record still serves as overlap context and cannot satisfy the ask. This plan grants no additional patch authority.
- Putting the full contract in maintenance would leave two owners because AGENTS.md already governs timed asks across entry paths. Use an early pointer and remove the late duplicates. The time parsing, listing, deconfliction, and capacity procedures stay in the scheduling section.

Decision points requiring a grill: none remain.

## Standing constraints

- Scope ledger at authoring base `28e09c63d8539fe7634bf39851db90114aa8ff3c`. Task 1 owns only the scheduling contract paragraph, the maintenance discovery and entry text, the named duplicate clauses, and the scheduled-carrier lessons. No production class or test is prescribed. Preserve the existing pending re-arm, capacity fallback, payload deconfliction, and scheduler collision handling. The authoring checkout was clean before the first plan write.
- Review and execution keep the historical incident details in the lesson and backlog records. Operative changes retire precisely the duplicate clauses named in Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: the same opening verb inside a payload yields different actions when the outer request is timed or immediate.
- Maintainability: one operative create-versus-move rule, with an earlier pointer and a smaller combined text footprint.

**Done when:**

- Walk the request cases in Task 1 from the repository entry through maintenance routing and verify the stated action and report for each.
- The touched operative files are at or below their per-file caps and their combined non-test line count does not grow.

**Ship when:**

- The change lands on the repository base. No external rollout is required.

## Review Scope

**Explicit must-fix:**

- `AGENTS.md` (Task 1)
- `agents/skills/maintenance/SKILL.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `docs/maintenance/development_lessons.md` (Task 1)

**Plan-related extension:** include a consumer only when a live link to the trigger heading would break or that consumer contradicts the changed contract.

**Out of scope:** runtime carrier primitives, quota or launch spacing, queue policy, guards outside the direct timed route, and new checks.

## Validation Commands

```bash
git diff --check
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
```

Inspect the touched-file size rows separately from the byte-budget command's exit status, and use the base-to-patch diff to measure the combined non-test line delta. Use the existing test-runner rule for any trigger-routing tests identified at execution. If a test asserts wording removed by this task, keep its existing behavioral coverage and update its reference to the rule's current home.

### Task 1: Resolve timed asks at the maintenance entry

Context surface: Terms, Standing constraints, the scheduling section in `AGENTS.md`, the maintenance module's trigger heading, and the two backlog origins.

Files:
- `AGENTS.md`
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `docs/maintenance/development_lessons.md`

- [x] Given a live timed ask whose payload says author, execute, or resume, expects discovery and routing to scheduling before cycle, mode, or normal payload work and its state writes. A successful create reports the new carrier's ID and next fire.
- [x] Given an explicit move of the asking session’s identified carrier, expects a verified update and a receipt with its ID and new fire time. Given a request to move it back to its previous slot, expects scheduling to use the verified slot or clarify it before mutation. Given an unresolved target or only a foreign overlapping record, expects no mutation, no success by reference, and no payload work.
- [x] Given a fresh exact reissue beside an enabled, unfired one-shot for the same repository, expects its own carrier through the direct timed route. Given normal scheduler dispatch with that collision, expects the existing tripwire to defer. The new payload retains branch-claim, merge-lock, and peer-material checks.
- [x] Given a standing pending re-arm and one creation available, expects restoration first and the requested one-shot reported unscheduled without starting its payload.
- [x] Given ambiguous shorthand, expects confirmation before any carrier mutation. Given a capacity refusal, expects the existing fallback and unscheduled reporting route. Given plain run-now or an unattended scheduler payload, expects immediate or blueprint routing respectively.
- [x] Update the scheduling section in `AGENTS.md` as the single operative source. Extend the existing description trigger in `agents/skills/maintenance/SKILL.md` to cover timed maintenance asks and explicit reschedule or patch requests, including those without a literal future time. Keep both intents on the scheduling route. Put its routing pointer directly after the introduction, before cycle or mode logic. The later scheduler scope cannot govern initial selection.
- [x] Remove the late scheduling and ambiguous-time restatements from the trigger heading in `agents/skills/maintenance/decisions.md`. Keep the immediate and untimed loop verb routes there. Delete Step 0's coverage-confirmation clause in `agents/skills/maintenance/SKILL.md` under the new entry pointer.
- [x] Replace the ask-side coverage confirmation and similar-prompt distinction in `agents/skills/maintenance/zcode-dispatch-ladder.md` with the canonical pointer. Keep payload-side occupancy and the ordinary Step 2 guard in `agents/skills/maintenance/guards.md`. Read that guard as a route witness.
- [x] Replace lesson 86's stale patch directive with a pointer. Keep its older witnesses and add the November 29 correction from the second backlog origin. Align the explanation in lessons 86 and 87 so listing exposes overlap and payload-side checks resolve it. Check the combined non-test line delta and per-file byte caps before review.
- [x] Walk the cases against the base to show the two conflicting readings, then against the patch to verify the one operative reading and the preserved paths. Run the existing gates above.
- [x] Commit: `maintenance: bind timed asks before payload interpretation`.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-30-schedule-prefix-executes-maintenance-payload.md`: completed by this plan's execution (2026-12-01); origin row deleted in the archive commit.
- `docs/history/backlog/2026-11-30-schedule-ask-patch-rule-diverges-from-operator-correction.md`: completed by this plan's execution (2026-12-01); origin row deleted in the archive commit.

## Disposition of question file

- Resolution: `lean` (`Lean claim: no machinery; harness non-test lines <= 0`).
- Question file: `docs/history/questions/answered/2026-11-30-schedule-ask-contract-recurrence.md` (cited by `Cause evidence:`; moved from `docs/history/questions/` under the keep arm after clearing its emptied `for:` list in this archive commit).
- Operator's answer (2026-11-30): `"Wait for fleet plan (Recommended)"`.
- Deciding commit: `9b03e82e0` (2026-11-30, `question: record the operator's wait answer on the schedule-ask contract recurrence`).
