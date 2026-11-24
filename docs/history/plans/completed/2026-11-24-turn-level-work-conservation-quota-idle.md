# Plan: turn-level work conservation (evidence-releasing lane holds)

Backlog origins (scope of record):
- docs/history/backlog/2026-11-24-idle-queue-position-blind-lane-hold.md
- docs/history/backlog/2026-11-24-terminal-run-row-zombie-holds-fleet-slot.md
- docs/history/backlog/2026-11-24-pending-dispatch-park-no-guaranteed-discharger.md
- docs/history/backlog/2026-11-24-no-in-session-work-when-hold-is-queued-idle.md
- docs/history/backlog/2026-11-24-execution-lane-partial-p57-retirement-serializes.md

Driving force: efficiency + simplicity
Surface: agents/skills/maintenance/guards.md, agents/skills/maintenance/failure-cap.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/scheduling.md, agents/skills/maintenance/zcode-scheduling-primitives.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/CHANGELOG.md, scripts/test_maintenance_d17_continuation_scenarios.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/CHANGELOG.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-turn-level-work-conservation-quota-idle-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3.5h total, largest task 1h
Executed: yes (06598141c)

Admission (per the repository guidelines' Machinery admission protocol): witness: the operator's recorded 2026-11-24 directions, verbatim in origin row docs/history/backlog/2026-11-24-execution-lane-partial-p57-retirement-serializes.md ("there should be no 'execution lane' limit. It should be normal to have several plan authoring and executions at the same time at least up to 3") and in the answered question file docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md ("Create backlogs on how to make maintenance working indefinetely (untill no tasks or 5h limit, in later case just schedule right after 5h)"); the operator's answer approves the net growth. Expected catch frequency: every scheduler turn resolving a lane to D3 while the probe reports abundant allowance and eligible work exists, witnessed 2026-11-24 at 15:40Z and 18:00Z and in the 2026-11-23 dark-stretch record. False-positive cost: an in-session run duplicating an idle child's work, bounded by the queue-position predicate (a task that cannot start inside the window is never racing the session) and the existing hold and release semantics; a concurrent dispatch racing a peer, bounded by the same-target collision holds and the merge landing lock. Sunset and review: 2027-02-21, aligned with the backbone plan's admission review.

## Terms

- lane hold: a guard resolution that keeps an execution or authoring lane at D3 because a recorded or listed child occupies it.
- operative window: the span a deciding turn can still use work in: the remaining probe minutes to the primary reset, or the six-hour horizon when no probe is usable.
- queue position: the ordinal the runtime's idle-task listing reports for a queued idle-time task (position 1 runs next; later positions wait behind earlier ones).
- terminal run row: a census run row (the fire-outcome ledger the `maintenance_fire_outcomes.py` adapter reads from the runtime task-index store) whose outcome is terminal (succeeded or failed).
- launch evidence: observable motion of a dispatched child: an `exec/*`, `plan/*`, or `fix/*` branch, a worktree, a session manifest, a checked plan checkbox, or a changed `dispatch_plan_sha` against the recorded value.
- park-discharging coverage: an armed carrier whose payload reads the parked intent it would discharge (the scheduler prompt opening, or the parked task's own dispatch payload), as opposed to any same-lane carrier.
- fill-to-cap: the per-turn dispatch shape where a turn dispatches execution and authoring children until the fleet cap or a standing hold binds, replacing the one-child-per-lane-per-turn limit.
- same-target hold: a lane hold keyed to the branch, worktree, or plan claim of the candidate, released for distinct targets.
- queued-idle hold: a lane hold whose only basis is a child entry shown queued (not running) in the idle-task listing.
- sibling plans: docs/history/plans/2026-11-24-loop-parent-indefinite-backbone.md, docs/history/plans/2026-11-24-quota-pause-self-resume-arm.md, docs/history/plans/2026-11-24-orphan-plan-claim-branch-bounded-recovery.md.

## Why

Five conservative hold proxies (a blind queue-position hold, a completion-evidence-only release, lane-marker coverage matching, guard precedence before carrier selection, and a retired one-in-flight hold surviving in lane-wide arms plus the one-child-per-turn throttle) convert abundant allowance into an idle lane while eligible work waits. The evidence each proxy needs already exists on disk (the idle listing's queue positions, the census ledger's terminal run rows, the park's payload records, the fleet-cap bullet's own count), but no hold, release, or consult rule consumes it. The fix level is cause: consume the existing evidence inside the existing hold, release, and consult rules, and complete the P57 retirement the CHANGELOG already records as executed.

## Gist & Examples

TLDR: the lane holds release on evidence the runtime already exposes, and turns dispatch to the fleet cap instead of one child per lane, so abundant allowance stops idling while work waits (driving force: efficiency, with simplicity completing the recorded P57 retirement).

Before: the 2026-11-24 18:00Z scheduler turn resolved both lanes D3 with 64 percent of the window free, 35 backlog items, 10 open plans, and two overdue registry tasks waiting. The dead execution child automation-eb997ea4 held its fleet slot and lane from its 15:17Z fire to the 21:17Z horizon while its census run row read terminal since 16:24:22Z. The parked `pending_dispatch` retriage entry waited with no armed carrier whose payload would ever read it. The 17:14Z turn needed an interactive user-directed override to dispatch a second, distinct-target execution past the pending entry.

After: an idle-time child whose queue position implies a start beyond the operative window releases its lane hold, and the scoped in-session fallback authors or executes in-session when a queued-idle hold is the only hold and the probe is abundant. A fired child whose run row reads terminal with zero launch evidence is failed at the decision: the fleet slot and lane release immediately, the failure credit accruing as child-behavior death. The occupied-lane chaining consult distinguishes park-discharging coverage from same-lane presence, so a park with no discharger arms its retry or records the park fallback with the reason. Distinct-target executions below the fleet cap dispatch without an override, and turns fill to cap.

Edge cases: an unavailable or unreadable listing never releases a hold (fail closed, the existing dead-probe posture); an ambiguous session linkage is not adjudicated without the zero-launch-evidence conjunct; the audit and re-triage exclusivity, same-target collision holds, merge landing lock, duplicate dispatch tripwires, rate pressure, runtime-fit, and the distribution-spacing floor stay byte-intact.

## Outcome

Scheduler turns stop converting free allowance into idle lanes: holds release on runtime evidence, parks get guaranteed dischargers or record their absence, and the normal operating point is several concurrent plan authorings and executions up to the fleet cap of three.

- An idle-time child that cannot start inside the operative window no longer holds a lane for up to six hours.
- A dead dispatched child releases its fleet slot and lane at the decision that observes its terminal row, not at the horizon.
- A parked dispatch always has an armed discharger or a recorded missing-discharger reason.
- Distinct-target executions below the fleet cap dispatch without an interactive override; the per-turn one-child limits are gone.

Gate delta: additions priced and paid: the release-rule amendments consume existing evidence inside existing arms (no new gates, checks, receipts, seals, pins, ledgers, schema fields, or dispatch primitives); the fill-to-cap dispatch shape is capacity growth paid by the same task's deletions (the lane-wide execution-lane hold spans and the per-turn one-child limits, including the retired directive-bound second execution leg, removed in the same change), with the operator's recorded direction as the admission witness above. Removed refusals named: the lane-wide G1e/G1a hold for distinct targets below the fleet cap, the per-turn one-child-per-lane dispatch limit, the directive-bound second execution leg's separate trigger. No schema fields, no new refusal classes, no new checked sets; blocking review-layer duties unchanged (none declared).

Follow-up disposition: residuals found by execution route through the run's learn tail into backlog rows per the repository's standard machinery (no plan-specific disposition rule needed); no anticipated candidate leads beyond that route.

## Assumptions

- assume the census run rows are the terminal-evidence producer of record; basis: scripts/maintenance_fire_outcomes.py reads the runtime task-index store and its terminal-evidence boundary vocabulary (succeeded/failed), and the state file's children[] entries record census row outcomes verbatim (the automation-eb997ea4 entry: run row terminal succeeded 16:24:22Z).
- assume the runtime's idle-task listing exposes queue positions; basis: scheduler state decision_reasons record idle positions ("idle pos 232", "queue position 328") from OffPeakList reads.
- assume the sibling plans' surfaces stay disjoint from this plan's spans; basis: the five open plans' Surface headers re-derived from disk at authoring (the backbone plan owns the recipe's re-arm and discharge spans, the ladder, duties-core, templates, state-file, and the SKILL.md Step 0 turn-start bullet; this plan owns the guard arms, the chaining consult, the dispatch limits, the SKILL.md fleet spans (the Invariants line, the description line, the loop intro sentence, the Step 5 module-dispatch pointer), the recipe's scheduler-prompt dispatch sentence (zero dispatch-wording mentions in the backbone plan's task text, verified at authoring), and the quota-effort fallback shape (no open-plan mention)).
- assume the operator's recorded 2026-11-24 directions (the admission witness above) cover both design axes: the work-conservation mandate (the answered question file) and the execution-lane limit retirement (the origin row's verbatim direction); basis: the machinery admission protocol's operator-answer clause.
- Decision points requiring a grill: none remain.

## Standing constraints

- Every amendment lands inside an existing bullet or span of its target module; no new top-level arms, sections, or state fields; the modules' contracts stay byte-verbatim outside the edited spans (the entry's own constraint set).
- The frozen-span fixtures (scripts/test_maintenance_d17_continuation_scenarios.py) are reconciled beside their provenance comments: a pin over a deleted span is deleted with a dated comment, a pin over a re-aimed span is re-aimed; no fixture semantics change.
- Added lines carry no em dashes; the byte-budget gate (scripts/skill_text_budget.py --check) stays blocking: scheduling.md is pilot-over advisory, so Task 5 must net-shrink it; any file this plan grows past its ceiling deletes equivalent bytes in the same change.
- Sibling boundary: shared vocabulary only, no restatement, and no edits to the sibling plans' named surfaces beyond the arms below; the backbone plan's SKILL.md span (the Step 0 turn-start bullet) is untouched here, and this plan's SKILL.md spans (the fleet Invariants line, the description line, the loop intro sentence, and the Step 5 module-dispatch pointer) are untouched by it.
- Arm 5 keeps the load-bearing holds byte-intact: same-target collision holds, audit and re-triage exclusivity, the merge landing lock's serialized landings, the quota governor's load shaping, runtime-fit, the rate-pressure condition, the distribution-spacing floor, and the duplicate dispatch tripwires.
- The lean claim binds the landing: net non-test harness lines across the six surface files (guards.md, failure-cap.md, decisions.md, scheduling.md, zcode-scheduling-primitives.md, SKILL.md) plus the single-line CHANGELOG entry must be zero or less; every task pairs its additions with named deletions or in-place amendments.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every release rule's evidence predicate is observable from disk artifacts (listing output, census rows, state entries) and names its fail-closed fallback for unavailable evidence.
- minimality: the net non-test line delta over the six surface files is zero or less; deletions land in the same tasks as additions.
- constraint compliance: em-dash added-lines gate, public hygiene scan, byte-budget gate, and the d17 fixture suite all green at the final boundary.

**Done when:**
- the per-task obligation greps from Validation Commands are green and each forbidden-form check confirms its retired phrase is gone.
- `python3 scripts/plan_readiness.py <plan-path>` exits 0 with `OUTCOME: pass` after the final review round records ready=yes with zero blocking.
- the landing lean check (scripts/cause_check.py lean-check) passes against the real diff at landing time.

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/guards.md` (Task 1, Task 2, Task 5)
- `agents/skills/maintenance/failure-cap.md` (Task 2)
- `agents/skills/maintenance/decisions.md` (Task 3, Task 4, Task 5)
- `agents/skills/maintenance/zcode-scheduling-primitives.md` (Task 4, Task 5)
- `agents/skills/maintenance/scheduling.md` (Task 4, Task 5)
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 5, the scheduler prompt template's dispatch sentence only; the recognition literals and the backbone-owned re-arm and discharge spans stay frozen)
- `agents/skills/maintenance/zcode-quota-effort.md` (Task 5, the Quota leg's probe-unknown fallback dispatch shape only)
- `agents/skills/maintenance/SKILL.md` (Task 5, the fleet Invariants line, the description line, the loop intro sentence, and the Step 5 module-dispatch pointer; all other paragraphs frozen)
- `agents/skills/maintenance/CHANGELOG.md` (Task 6, ledger entry)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (Task 6, reconcile-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. The CHANGELOG ledger entry is the only planned docs change; no other doc moves.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/operator-directives.md`; reason: D-3/D-17/D-18 records are operator-owned and only referenced here.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`, `agents/skills/maintenance/duties-core.md`, `agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/template-execution.md`, `agents/skills/maintenance/state-file.md`; reason: the sibling plans' surfaces (the backbone, quota-pause, orphan-claim, run-placement, and scoped-dry-exit plans); this plan coordinates by reference only. `zcode-recurring-recipe.md` and `zcode-quota-effort.md` are in scope through Task 5's enumerated spans only (the recipe seam with the backbone plan is span-disjoint: its tasks target the re-arm and discharge spans and carry zero mentions of the dispatch wording, verified at authoring against the plan's task text; the quota-effort file has no open-plan mention at all).
- `agents/skills/maintenance/SKILL.md` beyond the four converted spans named in Task 5 (the fleet Invariants line, the description line, the loop intro sentence, the Step 5 module-dispatch pointer); reason: runtime-agnostic router whose other spans belong to the siblings or stay accurate.

## Validation Commands

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# Task 1: idle-hold queue-position release (each obligation its own dedicated grep)
grep -qF "queue position implies a start beyond the operative window" agents/skills/maintenance/guards.md || { echo "FAIL: queue-position release missing in guards"; exit 1; }
grep -qF "listing unavailable, the hold stands" agents/skills/maintenance/guards.md || { echo "FAIL: fail-closed fallback missing in guards"; exit 1; }

# Task 2: terminal-run-row early adjudication
grep -qF "terminal run row" agents/skills/maintenance/guards.md || { echo "FAIL: terminal-row release missing in guards"; exit 1; }
grep -qF "launch evidence" agents/skills/maintenance/guards.md || { echo "FAIL: zero-launch conjunct missing in guards"; exit 1; }
grep -qF "terminal run row" agents/skills/maintenance/failure-cap.md || { echo "FAIL: terminal-row adjudication missing in failure-cap"; exit 1; }
grep -qF "child-behavior death" agents/skills/maintenance/failure-cap.md || { echo "FAIL: failure-credit classification missing in failure-cap"; exit 1; }

# Task 3: park-discharging coverage in the chaining consult
grep -qF "park-discharging coverage" agents/skills/maintenance/decisions.md || { echo "FAIL: park-discharger consult missing in decisions"; exit 1; }
grep -qF "missing-discharger" agents/skills/maintenance/decisions.md || { echo "FAIL: park fallback reason missing in decisions"; exit 1; }

# Task 4: scoped in-session work-conserving fallback
grep -qF "queued-idle hold" agents/skills/maintenance/decisions.md || { echo "FAIL: fallback scope missing in decisions"; exit 1; }
grep -qF "queued-idle hold" agents/skills/maintenance/zcode-scheduling-primitives.md || { echo "FAIL: fallback scope missing in primitives"; exit 1; }
grep -qF "queued-idle hold" agents/skills/maintenance/scheduling.md || { echo "FAIL: fallback scope missing in scheduling"; exit 1; }

# Task 5: P57 completion, same-target holds, fill-to-cap
grep -qF "fill-to-cap" agents/skills/maintenance/SKILL.md || { echo "FAIL: fill-to-cap missing in SKILL"; exit 1; }
grep -qF "fill-to-cap" agents/skills/maintenance/scheduling.md || { echo "FAIL: fill-to-cap missing in scheduling"; exit 1; }
grep -qF "hold same-target only" agents/skills/maintenance/guards.md || { echo "FAIL: same-target conversion missing in guards"; exit 1; }
# Retired per-turn-limit wording sweep (Task 5): directory-wide over the maintenance modules, any spelling; the two ledger files (CHANGELOG.md, templates-CHANGELOG.md) are exempt because their entries are dated history describing what was, not operative text
if git ls-files 'agents/skills/maintenance/*.md' | grep -v CHANGELOG | xargs grep -qiE "one execution and one authoring at most|at most one execution and one authoring|up to one execution and authoring child|one execution and one authoring per turn|per-turn dispatch limits|one-child-per-lane|at most one of each|the Step 5 per-lane cap|single authoring slot|second execution leg|per-turn bound|one child per lane"; then echo "FAIL: retired per-turn-limit wording survives"; exit 1; fi
if grep -qF "holds the lane as today" agents/skills/maintenance/guards.md; then echo "FAIL: retired lane-wide fired hold still present"; exit 1; fi

# Task 6: ledger entry
grep -qF "turn-level-work-conservation-quota-idle" agents/skills/maintenance/CHANGELOG.md || { echo "FAIL: changelog entry missing"; exit 1; }

# Focused suites (the repository's focused-never-full policy; interpreter per extension)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q

# Text and budget gates
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

Authoring-time outcomes (rule 29 record, re-run at execution): the fifteen obligation greps are RED-today by design (each pins a phrase its task introduces; the phrase need not quote the amended bullet contiguously, it is a presence pin over an introduced obligation; all fifteen verified zero-occurrence in their target files at authoring time by the authoring session, re-measured by the r1 panel). The forbidden sweep is directory-wide over the maintenance modules (the two ledger files exempt as dated history) and RED-today by measurement: its patterns hit seven module files today (guards.md, decisions.md, scheduling.md, SKILL.md, zcode-scheduling-primitives.md, zcode-recurring-recipe.md, zcode-quota-effort.md), every hit inside Task 5's enumerated conversion set; the six spans the base patterns do not textually reach (decisions.md's continue-loop, Exec-mode selection, in-session chaining, and prompt-entry duties spans, scheduling.md's second-leg bullet, zcode-scheduling-primitives.md's fallback-legs sentence) convert through the enumerated set, with the zero-survivor reconciliation arm folding any straggler the sweep later catches; the retired lane-wide fired-hold phrase occurs once in guards.md's Fired arm. The sweep flips GREEN exactly when Task 5 retires every span it names plus any straggler its zero-survivor reconciliation folds in. The suites, text gates, and the pre-round check run after the last plan write and their outcomes are recorded in the execution manifest, not predicted here. The pinned phrases deliberately avoid possessive apostrophes so single-quoted shell patterns stay syntax-safe. The lean check is a landing-time check (scripts/cause_check.py lean-check against the real diff); at execution, Task 5's deletions must cover Tasks 1 through 4's additions plus the single-line CHANGELOG entry for the net to hold zero or less (Task 6's lean-budget item owns the accounting).

### Task 1: idle-hold queue-position release in the guards

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/guards.md`

Primary class anchors:
- `State-file arm (release rules)` in `agents/skills/maintenance/guards.md`

- [x] State-file arm, idle-time child clause: the idle-time hold gains the queue-position release: when the runtime's idle listing shows the child queued (not running) at a position whose start cannot begin inside the operative window (the tasks ahead of it at the listing's observed dispatch rate cannot drain before the window closes), the hold releases for distinct-target candidates and the entry records the release reason with the observed position and window arithmetic; a child shown running keeps the hold; the operative window is the remaining probe minutes to the primary reset, or the six-hour horizon when no usable probe stands [class: IMPLEMENTATION_REQUIRED]
- [x] Fail-closed fallback in the same clause: when the idle listing is unavailable, unreadable, or omits the child ambiguously, the hold stands unchanged (the existing dead-probe posture governs); the release never fires on missing evidence [class: IMPLEMENTATION_REQUIRED]
- [x] The six-hour created_at horizon stays as the backstop for a child the listing keeps showing queued inside every window (no release fires before it) [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an idle-time child queued at position N whose observed dispatch rate cannot drain N-1 tasks inside the remaining window minutes, expects the arm to release the hold for a distinct-target candidate while the entry stays recorded and fleet-counted [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the same child with no usable probe and no listing, expects the hold to stand (no release recorded) [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 1 grep set from Validation Commands against the edited file; expect the obligation greps GREEN [class: REPOSITORY_TEST]
- [x] Commit: `skills: idle lane hold releases on queue position evidence`

### Task 2: terminal-run-row early adjudication in the release rules and the failure cap

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/guards.md`
- `agents/skills/maintenance/failure-cap.md`

Primary class anchors:
- `State-file arm (release rules)` in `agents/skills/maintenance/guards.md`
- `child-outcome check` in `agents/skills/maintenance/failure-cap.md`

- [x] guards.md State-file arm: a recorded dispatched execution child whose `fire_at` has passed, whose census run row reads terminal, and whose launch evidence is zero (no branch, worktree, manifest, or checkbox motion observable, and `dispatch_plan_sha` unchanged against the recorded value) releases the lane and its fleet slot at the decision that observes the conjunct, before the six-hour horizon; an ambiguous session linkage alone (a shared session identifier) never satisfies the conjunct without the zero-launch evidence [class: IMPLEMENTATION_REQUIRED]
- [x] guards.md same span, fail-closed fallback: a census row that is absent, unreadable, or non-terminal never adjudicates; the existing horizon rules govern unchanged, and the release never fires on missing evidence [class: IMPLEMENTATION_REQUIRED]
- [x] failure-cap.md child-outcome check: the same conjunct joins the execution child's check schedule (the bullet checking the oldest pending child past its horizon, beside the child-outcome check's own schedule sentence), not the authoring-scoped early outcome check bullet: the entry is marked `failed` at the decision with the census row and launch-evidence observations recorded as the outcome evidence, the failure credit accruing as child-behavior death (a dispatch whose child never launched), not provider-incident; the entry's existing requeue and evidenced-provider-stop exception arms stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] guards.md G2 span: the child cap's no-progress counting reads the early adjudication's `failed` mark like any other child-behavior failure (no new counter, no new threshold) [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a fired child whose run row reads terminal succeeded, whose plan sha equals the dispatch sha, and with no branch, worktree, manifest, or checkbox motion, expects the lane and fleet slot released at that decision and the entry marked failed with child-behavior credit [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a fired child whose run row reads terminal but whose worktree shows fresh commits, expects no adjudication (launch evidence present; the existing horizon rules govern) [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 2 grep set from Validation Commands; expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `skills: terminal run row with zero launch evidence releases the zombie slot`

### Task 3: park-discharging coverage in the occupied-lane chaining consult

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `Occupied-lane chaining` in `agents/skills/maintenance/decisions.md`

- [x] Occupied-lane chaining duty, coverage consult: when the held lane's candidate is a parked `pending_dispatch` entry, the consult's coverage match requires park-discharging coverage: an armed carrier whose payload reads the park (the scheduler prompt opening, the recognition span) or is the parked target's own dispatch payload (the entry's recorded target in the prompt); a same-lane carrier without the park-reading payload is not coverage for the park [class: IMPLEMENTATION_REQUIRED]
- [x] Same bullet: when no park-discharging carrier exists inside the coverage window, the duty arms its retry shape carrying the parked kind's own dispatch-slice payload (an existing payload kind, sanctioned for children; firing it discharges the park's work directly), or records the park fallback in `pending_dispatch` with the missing-discharger reason when the parked kind has no child-dispatchable payload or the dispatch primitives are absent (the sanctioned terminal; the next capable session's parked-dispatch discharge owns the arm), per the duty's existing park path; never a payload carrying the scheduler prompt opening (that span literal is the duplicate-parent tripwire's and is banned in child payloads per the primitives' child classification); no new state field, no new payload kind beyond the existing dispatch-slice payloads [class: IMPLEMENTATION_REQUIRED]
- [x] Same bullet, fail-closed fallback: a consult listing that is unusable or cannot-decide takes the duty's existing park fallback unchanged (the park coverage case inherits the duty's existing unusable-listing arm; nothing new fires on missing evidence) [class: IMPLEMENTATION_REQUIRED]
- [x] The duty's existing arms (fit test, one-listing consult, one-recorded-mutation, ownership allowlist, park pairing) stay byte-intact; this task amends only the coverage predicate's park case [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a parked retriage entry and an armed author one-shot whose payload carries no park-reading span, expects the consult to record not-covered and the duty to arm the retry carrying the parked kind's own dispatch-slice payload or record the missing-discharger park fallback [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a parked entry and an armed scheduler-prompt carrier firing inside the window, expects the consult to record coverage and arm nothing (the existing refresh-nothing semantics) [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 3 grep set from Validation Commands; expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `skills: park coverage requires a carrier that reads the park`

### Task 4: scoped in-session work-conserving fallback

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/zcode-scheduling-primitives.md`
- `agents/skills/maintenance/scheduling.md`

Primary class anchors:
- `D2 (author)` in `agents/skills/maintenance/decisions.md`
- `In-session authoring primitive` in `agents/skills/maintenance/zcode-scheduling-primitives.md`
- `In-session dispatch mode` in `agents/skills/maintenance/scheduling.md`

- [x] decisions.md D2 preamble: the guard-preamble read gains the scoped fallback: when the authoring lane's only hold is a queued-idle hold (a child entry shown queued, not running, in the idle listing, whose Task 1 release predicate holds: the child cannot start inside the operative window, so an in-session run cannot race it) and the boundary probe is abundant (the quota leg's continue decision with used_percent below the max-percent threshold), the lane proceeds to the scoped in-session run instead of D3; a hold with any other basis in the set (running child, fired child inside its window, branch claim, fleet cap, audit exclusivity) never enters the fallback [class: IMPLEMENTATION_REQUIRED]
- [x] decisions.md guard-trip resolution mapping: the bullet resolving tripped guards to lane D3s (its sentence reading a tripped `G1a` as D2-to-D3) gains the same queued-idle hold exception by reference to the D2 preamble's scoped fallback, so the mapping and the preamble resolve one lane decision identically and the fallback cannot be dead text [class: IMPLEMENTATION_REQUIRED]
- [x] decisions.md same span: the scoped run's target is the parked `pending_dispatch` entry's target when one is retained and eligible, otherwise the highest-priority eligible uncovered item; the run goes in-session under the authoring blueprint's duties (the existing blueprint governs), recording the existing `(in-session)` entry shape with the fallback reason beside the quota signal; no new entry shape, no new marker [class: IMPLEMENTATION_REQUIRED]
- [x] zcode-scheduling-primitives.md in-session authoring primitive: the primitive's condition set gains the same queued-idle hold scope so the primitive and the D2 preamble resolve one lane decision identically (by-reference naming, no restatement) [class: IMPLEMENTATION_REQUIRED]
- [x] scheduling.md in-session dispatch mode bullet: the mode's applicability line gains the same queued-idle hold scope by reference (the span names the D2 preamble's queued-idle hold scope, so the obligation needle lands in this file too); the bullet's existing gate and record disciplines stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] Same decision set, fail-closed fallback: an unusable or absent probe never enters the fallback (the D3 resolution stands; the fallback requires the quota leg's continue decision as evidence, and missing evidence never authorizes the in-session run) [class: IMPLEMENTATION_REQUIRED]
- [x] The execution lane's mirror case stays governed by the Execution-lane carrier-selection ordering and the fleet cap; this task adds no execution-lane fallback beyond what Task 5's fill-to-cap already authorizes [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an authoring lane held only by a queued idle audit child at a position beyond the window and an abundant probe, expects D2 to proceed to a scoped in-session authoring run recording the `(in-session)` entry with the fallback reason, the idle child's own hold unchanged for its own target [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a queued idle child whose position implies a start inside the window (the Task 1 predicate does not release it), expects no fallback (the hold stands; the admission's race-pricing bound keeps the in-session run from racing a child that can start) [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the same beyond-window hold plus a second hold basis (a running audit child on the lane), expects no fallback (D3 stands) [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 4 grep set from Validation Commands; expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `skills: queued-idle-only holds author in-session under abundant probe`

### Task 5: P57 completion: same-target lane holds and fill-to-cap dispatch

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/guards.md`
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/maintenance/scheduling.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/zcode-scheduling-primitives.md`
- `agents/skills/maintenance/zcode-recurring-recipe.md`
- `agents/skills/maintenance/zcode-quota-effort.md`

Primary class anchors:
- `G1e (execution lane)` in `agents/skills/maintenance/guards.md`
- `G1a (authoring lane)` in `agents/skills/maintenance/guards.md`
- `Fleet cap` in `agents/skills/maintenance/guards.md`
- `Fleet cap` in `agents/skills/maintenance/SKILL.md`
- `Recurring automation recipe` in `agents/skills/maintenance/zcode-recurring-recipe.md`
- `Quota leg` in `agents/skills/maintenance/zcode-quota-effort.md`

- [x] guards.md G1e State-file arm and Fired arm: the lane hold converts to same-target only: a recorded or fired child holds the lane for its own target (the branch, worktree, or plan claim named by the entry or its payload), and a distinct-target candidate below the fleet cap proceeds without an override; every in-flight child still counts as a fleet member toward the fleet-cap arm, and the same-target collision holds, the audit and re-triage exclusivity, the merge landing lock, the duplicate dispatch tripwires, and the rate-pressure and spacing disciplines stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] guards.md Widened arm: the arm's occupancy classification keeps classifying markers for the fleet cap's counting, and its lane-occupancy output reads same-target only (a classified child occupies its own target's lane slot, not the lane-wide hold) [class: IMPLEMENTATION_REQUIRED]
- [x] guards.md Fleet-cap bullet: the trailing per-turn-limits clause (the per-turn dispatch limits stand) is deleted; the bullet keeps its counting semantics (live peer sessions, pending entries, armed automations, worktrees, counted once) and its below-the-cap dispatch sentence reads through the fill-to-cap rule [class: IMPLEMENTATION_REQUIRED]
- [x] guards.md G1a bullet: the cross-lane independence sentences keep their fleet-member wording; the authoring branch arm's same-target semantics are already the shape and stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] SKILL.md fleet Invariants line: the one-child-per-lane-per-turn limit converts to fill-to-cap: a turn dispatches execution and authoring children until the fleet cap or a standing hold binds, making several concurrent plan authorings and executions (at least three when the cap allows) the normal operating point per the operator's recorded direction; the audit and re-triage cadence retention clauses in the same line stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] SKILL.md per-turn wordings beside the Invariants line: the description line's "schedule at most one execution and one authoring child", the loop intro's "schedules up to one execution and authoring child", and the Step 5 module-dispatch pointer's "one-child-per-lane" naming each convert to the fill-to-cap wording [class: IMPLEMENTATION_REQUIRED]
- [x] scheduling.md Step 5 one-child rule: the same fill-to-cap conversion; each dispatched child still passes the full guard set, the quota leg, the final-slot precondition, the branch claim, and the ladder precheck at its own dispatch moment, and the window distribution rule's spacing floor applies to every armed fire time unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] scheduling.md directive-bound second execution leg: retire the bullet as subsumed: the fill-to-cap shape authorizes distinct-target executions beside a working dispatch without a directive trigger; the bullet's guard-reread discipline is carried by the fill-to-cap wording's per-child re-read requirement; the bullet's date-tagged origin citation moves to the CHANGELOG entry [class: IMPLEMENTATION_REQUIRED]
- [x] decisions.md per-turn-limit spans: the two-lane ordering line (one turn may dispatch an execution child AND an authoring child, at most one of each), the continue-loop condition's per-turn wording, the Exec-mode selection rule's turn-cap wording, the in-session authoring chaining bullet's cap reference, and the prompt-entry duties bullet's cap reference each convert to the fill-to-cap shape with their date-tagged citations kept [class: IMPLEMENTATION_REQUIRED]
- [x] zcode-scheduling-primitives.md Execution-lane fallback legs bullet: the sentence naming the SKILL.md cap's directive-bound second execution leg retires with the scheduling.md bullet it mirrors, reworded to the fill-to-cap shape; the ordered fallback legs themselves stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] zcode-recurring-recipe.md scheduler prompt template: the template's dispatch sentence ("schedule at most one execution and one authoring child per the skill") converts to the fill-to-cap wording; the template's opening line (the recognition literal every matcher and tripwire reads) stays byte-intact, as do the recipe spans the backbone plan owns (its tasks target the re-arm and discharge spans; the backbone plan carries zero mentions of the dispatch wording, so the seam is span-disjoint) [class: IMPLEMENTATION_REQUIRED]
- [x] zcode-quota-effort.md Quota leg fallback: the probe-unknown fallback's dispatch shape ("proceed with the normal per-lane dispatch (one execution and one authoring at most)") converts to the fill-to-cap wording; the fallback's quota_status recording and diagnostic clauses stay byte-intact; no open plan touches this file (verified at authoring) [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given one in-flight execution child on plan A and a candidate dispatch of distinct plan B with the fleet count below three, expects G1e not tripped for B and the dispatch to proceed without any override token [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a fleet at the cap of three in-flight children, expects the next dispatch to resolve D3 with the fleet-cap reason regardless of target distinctness [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an execution child in flight on plan A and a second dispatch attempt of the same plan A, expects the same-target collision hold to trip (the byte-intact hold) [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 5 grep set from Validation Commands; expect the obligation greps GREEN and the retired-wording sweep GREEN after the edits; a sweep hit in a span outside this task's enumerated set folds that span into the conversion set before certification (zero-survivor reconciliation) [class: REPOSITORY_TEST]
- [x] Commit: `skills: complete P57 retirement: same-target holds and fill-to-cap dispatch`

### Task 6: ledger entry, fixture reconciliation, and the validation sweep

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/CHANGELOG.md`
- `scripts/test_maintenance_d17_continuation_scenarios.py`

Primary class anchors:
- `Revisions ledger` in `agents/skills/maintenance/CHANGELOG.md`

- [x] CHANGELOG entry: one dated entry citing this plan and the five origin rows, naming the arms landed (the queue-position release, the terminal-run-row adjudication, the park-discharging coverage, the scoped in-session fallback, the P57 completion), the retired spans (the lane-wide fired hold sentence, the per-turn one-child limits across the converted modules including the guards Fleet-cap bullet's trailing clause and the decisions.md ordering-line wording, the directive-bound second execution leg trigger), and the scheduling.md directive-bound bullet's moved date-tagged origin citation; the entry is a single added line (the ledger's one-bullet-per-landing shape), and that line is inside the lean budget the next item checks [class: IMPLEMENTATION_REQUIRED]
- [x] d17 fixture reconciliation: run the fixture suite; any pin over an edited span is re-aimed beside its provenance comment, any pin over a deleted span is deleted with a dated comment; fixture semantics unchanged [class: REPOSITORY_TEST]
- [x] Run the full Validation Commands block; expect every obligation and forbidden-form check GREEN, the fixture suite green, and the text and budget gates green; record the outcomes for the execution manifest [class: REPOSITORY_TEST]
- [x] Verify the lean budget: sum the non-test line deltas of the six surface files this plan edits (guards.md, failure-cap.md, decisions.md, scheduling.md, zcode-scheduling-primitives.md, SKILL.md) plus the single added CHANGELOG line, across Tasks 1 through 5; expect the net at zero or less (Task 5's deletions covering the earlier additions and the ledger line; the lean check counts CHANGELOG.md because it sits under agents/); a positive net folds back into the tasks before certification [class: REPOSITORY_TEST]
- [x] Commit: `skills: changelog entry and fixture reconciliation for work conservation`

## Disposition of question file

No question file governed this plan (no docs/history/questions/ entry names it). The header's `Resolution: lean` is the cause check's own adjudication; the machinery admission witness is the operator's recorded 2026-11-24 direction quoted verbatim in the Admission line above, with the operator's answer in the backbone question file approving the net growth. The five backlog origin rows named in the header are deleted in this archive transition's landing change, per the repository rule that a change completing a backlog item deletes its file. The executed work's pre-squash branch tip is 06598141c (exec/turn-level-work-conservation-quota-idle-t1); the Phase 3 review loop closed clean at the cap of 3 rounds (exit note .ai-playbook/reviews/2026-11-25-plan-review-turn-level-work-conservation-quota-idle-exec-r3.md, tally fixed 11 / dropped 12 / backlogged 0).
