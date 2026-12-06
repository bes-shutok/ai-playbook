# Plan: Conserve maintenance session time across walls, loads, and races

Design input: `docs/history/prompts/plan/2026-12-06-maintenance-window-conservation-session-costs.md`
Backlog origins (scope of record):
- `docs/history/backlog/2026-12-06-context-wall-exit-forfeits-remaining-window.md`
- `docs/history/backlog/2026-12-06-maintenance-turn-fixed-load-caps-one-unit-per-session.md`
- `docs/history/backlog/2026-12-06-twin-race-surveys-waste-fresh-session-budget.md`
Driving force: efficiency
Surface: docs/maintenance/operator-directives.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/survey-arms.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-06-context-wall-exit-forfeits-remaining-window.md, docs/history/backlog/2026-12-06-maintenance-turn-fixed-load-caps-one-unit-per-session.md, docs/history/backlog/2026-12-06-twin-race-surveys-waste-fresh-session-budget.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: `.ai-playbook/reviews/2026-12-06-plan-review-maintenance-window-conservation-session-costs-r*.md` (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 1h
Executed: yes (7e5d3e81aadcb95dc45e8c70427b6da0e2950bb4)

## Terms

- **Context wall**: a completed-pick boundary where the session context meter prevents another pick while quota, locks, guards, and eligible work still allow one.
- **Twin-slot record**: the existing session-side survey snapshot in `docs/tmp/exec-lane-state.json`.
- **Authoring segment**: the eligible plan prompts and their claim dispositions used by D2.
- **Dispatch-only turn**: a turn that creates or starts a child and does not serve the selected work in-session.

## Why

Maintenance loses usable window time in three related ways: context-wall exits can leave residual work waiting for the cadence, fixed module loading consumes a large share of the session budget before selection, and racing sessions repeat deep surveys to discover peer claims. The existing successor, module router, and twin-slot snapshot can address these causes without another mechanism.

## Gist & Examples

TLDR: Bind context-wall exits to the existing residual-work successor walk, stage module reads after survey results, and share authoring survey claims through the twin-slot record, improving efficiency.

**Before:** a session may close on its context wall with work still waiting for the next cadence; each turn reads the full module set; a racing session repeats the survey even when a fresh same-HEAD snapshot exists.

**After:** a context-wall close re-surveys and arms the first available fresh-context successor before stopping; the router loads only modules needed by the survey and selected lane; a racing session adopts the fresh authoring segment and rechecks its target before acting.

**Example:** if a completed execution unit reaches the context wall with an unclaimed authoring prompt and quota headroom, the session records the residual census, follows the existing successor order, and leaves the next turn a fresh target and claim check.

## Outcome

A maintenance session uses its remaining quota and context budget for eligible work and avoids repeating a fresh peer survey.

- Context-wall exits carry residual work forward through the existing ordered successor routes.
- Empty or claim-held surveys do not load quota, scheduling, or in-session serving modules that have no remaining work to perform.
- Fresh same-HEAD twin-slot records cover both execution and authoring candidate segments, while take-time checks remain authoritative.

Follow-up disposition: if execution finds a viable issue outside these three origins, add a backlog row with a ready prompt; record a disproved lead with its evidence as rejected.

Gate delta: none; add no gate, validator, lock, counter, state field, carrier primitive, refusal class, or required ceremony, and remove none.

## Assumptions

- assume `decisions.md` owns loop boundary behavior and D-18 owns the exit-exemption classification; basis: the context-wall rule invokes D-18 and D-18 lists standing-carrier exemptions.
- assume `SKILL.md` owns maintenance module loading; basis: its module dispatch contract.
- assume `survey-arms.md` owns the shared survey snapshot; basis: the existing twin-slot record.
- assume the context-wall successor ladder and its route order are already defined; basis: `agents/skills/maintenance/zcode-dispatch-ladder.md` and D-18.
- assume the maintenance-selected prompt is the decision record for this plan's exact scope; basis: the D2-selected entry and its three named origins.

Decision points requiring a grill: none remain.

## Standing constraints

- Preserve the existing quota, survey freshness, target claim, merge-lock, fleet-cap, and successor ownership rules.
- Keep each changed skill file net non-positive in bytes under the skill text budget; pay for any added wording in that same file.
- Preserve the twin-slot record's ten-minute freshness bound, HEAD match, complete-parse requirement, session identity, and take-time rechecks.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each path selects only after the existing guards and rechecks its target before dispatch.
- Efficiency: empty and claim-held surveys avoid unnecessary module reads, and same-HEAD race losers do not repeat deep discovery.
- Maintainability: the existing snapshot and successor routes remain the single sources of truth.

**Done when:**
- A context-wall residual-work scenario takes the existing successor walk before closing, and uses the standing carrier only after the earlier arm routes are unavailable.
- A survey with no dispatchable candidate does not load scheduling, quota, or serving text; a dispatch-only turn skips in-session serving text.
- A second session can adopt a fresh authoring segment and still recheck target, claims, quota, and guards before dispatch.
- Every changed skill file passes its byte-budget check.

**Ship when:**
- No external release condition; all criteria are repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:** none; this plan changes maintenance instruction text.

**Operative instructions:**
- `docs/maintenance/operator-directives.md` (D-18 exit-exemption classification)
- `agents/skills/maintenance/decisions.md` (context-wall boundary and successor invocation)
- `agents/skills/maintenance/SKILL.md` (conditional module loading)
- `agents/skills/maintenance/survey-arms.md` (shared authoring segment)

**Tests:** none planned; the changes are instruction routing and record-scope text. Review the stated scenarios and run the skill text budget gate.

**Plan-related extension:** include a directly related instruction file only when required to make one of these three behaviors work; record the reason in review feedback.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; the successor route is an existing reference contract. Extend scope only if tracing shows the route order itself permits the observed skip; D-18’s exemption classification is the current suspected cause.
- New scheduler fields, locks, validators, gates, carrier primitives, or broader changes to execution selection.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh touched
```

### Task 1: Bind the context-wall close to the successor walk

Context surface: Terms, this task, and Standing constraints.

Files:
- `docs/maintenance/operator-directives.md`
- `agents/skills/maintenance/decisions.md`

Instruction anchors:
- The continue-loop condition and Context-wall boundary in `agents/skills/maintenance/decisions.md`

- [x] Given a completed-pick context wall with residual eligible work and all other continuation legs clear, expect a fresh residual census and the existing successor walk before exit; a standing-carrier coverage exemption cannot short-circuit that walk. [class: IMPLEMENTATION_REQUIRED]
- [x] Given no residual work, expect the existing dry exit; given one unavailable arming route, expect the next route in the existing order. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the standing-carrier coverage exemption available to its other recorded populations, and use it for this wall only after earlier routes are unavailable or refused. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep ordinary empty-queue, quota-wall, explicit-stop, guard, and intermediate-checkpoint behavior on their current paths. [class: IMPLEMENTATION_REQUIRED]
- [x] Trace residual work with a verified standing carrier, no residual work, unavailable arming, and a non-context-wall deferral; verify the wall walks earlier routes and the other exemption population retains its current behavior. [class: REPOSITORY_TEST]
- [x] Run applicable focused checks selected from repository evidence and the required text budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `docs: bind context-wall exit to successor walk`. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Stage module reads behind the survey result

Context surface: Terms, this task, and Standing constraints.

Files:
- `agents/skills/maintenance/SKILL.md`

Instruction anchors:
- Module dispatch contract in `agents/skills/maintenance/SKILL.md`

- [x] Given an empty or claim-held survey, expect no quota, scheduling, or serving module read; given a dispatch-only turn, expect no in-session serving module read. [class: IMPLEMENTATION_REQUIRED]
- [x] If D3 is still selected after an empty or claim-held survey, preserve the Step 1 quota snapshot in `quota_at_decision` (`status`, percent used, and minutes to reset) without loading quota-policy text solely for that record. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a lane that needs in-session work, expect its serving module to load after survey classification and before the work starts. [class: IMPLEMENTATION_REQUIRED]
- [x] Preserve the fixed guard order and existing lane, quota, and state-write requirements whenever their modules are needed. [class: IMPLEMENTATION_REQUIRED]
- [x] Trace empty and claim-held D3 decisions to verify `status`, `percent_used`, and `minutes_to_reset` match the Step 1 quota snapshot without loading quota-policy text solely for recording; also trace dispatch-only and in-session authoring cases to verify each read set. [class: REPOSITORY_TEST]
- [x] Run applicable focused checks selected from repository evidence and the required text budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `docs: stage maintenance module loading`. [class: IMPLEMENTATION_REQUIRED]

### Task 3: Share the authoring segment in the twin-slot record

Context surface: Terms, this task, and Standing constraints.

Files:
- `agents/skills/maintenance/survey-arms.md`

Instruction anchors:
- Survey-result lane-state sharing (twin-slot) in `agents/skills/maintenance/survey-arms.md`

- [x] Given a complete, fresh, same-HEAD record from another session, expect the authoring prompt candidates and claim dispositions to be adopted before deep discovery. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a stale, malformed, or different-HEAD record, expect a fresh survey; given a claim that changes after adoption, expect take-time selection to refuse that target. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep selection order out of the record and re-derive priority, queue intent, quota, affinity, and target claims at take time. [class: IMPLEMENTATION_REQUIRED]
- [x] Preserve the ten-minute freshness bound, atomic write, last-writer-wins behavior, malformed-record handling, and execution segment. [class: IMPLEMENTATION_REQUIRED]
- [x] Trace same-HEAD adoption, stale or mismatched records, malformed records, and a claim that changes after adoption. [class: REPOSITORY_TEST]
- [x] Run applicable focused checks selected from repository evidence and the required text budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `docs: share authoring survey segment`. [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Resolution: lean.
- Deciding commit: the archive commit for this plan, dated 2026-12-07.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-06-context-wall-exit-forfeits-remaining-window.md`: completed by this plan's execution; origin row deleted in the archive commit.
- `docs/history/backlog/2026-12-06-maintenance-turn-fixed-load-caps-one-unit-per-session.md`: completed by this plan's execution; origin row deleted in the archive commit.
- `docs/history/backlog/2026-12-06-twin-race-surveys-waste-fresh-session-budget.md`: completed by this plan's execution; origin row deleted in the archive commit.
