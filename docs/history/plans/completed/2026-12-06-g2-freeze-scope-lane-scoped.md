# Plan: lane-scoped G2 child-cap freeze

Backlog origin: docs/history/backlog/2026-12-05-g2-alert-freezes-loop-dispatch-fleet-wide.md
Driving force: efficiency
Surface: agents/skills/maintenance/state-file.md, agents/skills/maintenance/failure-cap.md, agents/skills/maintenance/guards.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-05-g2-freeze-scope-when-quota-is-abundant.md
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-g2-freeze-scope-lane-scoped-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 0.5h
Executed: yes (ee192ec47397d8e10b0a95391c4612af5ae74974 pre-squash branch tip)

## Terms

- G2: the maintenance failure-cap guard. It stops the scheduler from starting new children while an alert stands.
- Child-cap alert: the alert that the scheduler writes after three child runs in a row end with no progress.
- Alert: the `alert` object in the scheduler state file. Only a human clears it, except the bookkeeping-class self-clear that this plan leaves unchanged.
- Lane: one of the two scheduling lanes. The execution lane holds `execute` and `adhoc` children. The authoring lane holds `author`, `audit`, and `retriage` children. This is the same split that the lane guards `G1e` and `G1a` already use.
- Lane-scoped alert: an alert that carries a `lane` member. It freezes that lane only.
- Fleet-wide alert: an alert with no `lane` member. It freezes both lanes, as every alert does today.
- Tripping outcomes: the three consecutive no-progress child outcomes that cause a child-cap alert.

## Why

One child-cap alert froze all scheduler dispatch for hours on 2026-12-05 while the primary quota window sat near zero used, because the guard has no scope smaller than the whole fleet. The operator answered that the freeze must bind only the lane that failed.

## Gist & Examples

TLDR: the child-cap alert now freezes only the lane whose children failed, and the other lane keeps dispatching under its normal guards, to stop one lane's failures from idling an unrelated lane (driving force: efficiency).

Before: three execution children end with no progress. The alert stands. Every scheduler turn stands down both lanes until a human clears it. Authoring work that is healthy waits behind it.

After: the same three failures write an alert with `lane: execute`. The execution lane stays frozen until a human clears the alert. The authoring lane dispatches as usual, and every per-dispatch guard still runs for it (fleet cap, quota leg, merge lock, branch claims).

Edge cases:
- The three tripping outcomes span both lanes: no `lane` member is written, so the alert is fleet-wide. A failing pattern that spans lanes needs a human at once.
- A lane-scoped alert stands and the other lane then trips its own child cap: the alert widens to fleet-wide.
- A human-gated alert only ever widens. A `lane` member is written only when no alert stands, or when the standing alert is bookkeeping-class (the self-clearable `queued-execution-starved` reason), which a child-cap trip replaces with its own human-gated reason and the scope the derivation gives (a lane, or none). A fleet-wide alert plus three later same-lane outcomes (for example stragglers already in flight) leaves the alert unchanged, and a child-cap trip never overwrites a standing turn-tripwire alert or its reason. A turn-tripwire trip that widens a lane-scoped alert drops the `lane` member; its reason replaces the standing reason only when the tripwire reason is human-gated, and a bookkeeping-class tripwire reason (`queued-execution-starved`) never replaces a human-gated reason, so the self-clear arm cannot release a human-gated freeze.
- A turn-tripwire alert (three `turn_error` records, or a write-failure streak) is never lane-scoped. The scheduler itself is failing, so no lane is at fault.
- When the state file holds an alert, its `lane` governs. An alert recovered from the memory index read-back reads fleet-wide only when the state file holds no alert; so does any alert already on disk with no `lane` member. The memory note records no lane.
- Every other guard or duty that names G2 as a pre-claim check (parked-dispatch discharge, quota-pause-resume discharge) reads it for the lane of its target's kind, with no edit to those places.
- The human clear procedure is unchanged: it clears the whole alert, whatever its scope.
- The context-ceiling exit hands work back to the standing parent. After this change the parent can serve the unfrozen lane, so that handoff no longer idles both lanes. The frozen lane stays idle by design until a human clears it.

## Outcome

A child-cap alert idles only the lane that failed, so abundant quota is not wasted behind one lane's failures.

- Healthy lanes keep dispatching while a failing lane waits for a human.
- The failing lane stays frozen until a human clears it, and agents never self-clear it (unchanged).
- A failure pattern that spans lanes, or a second lane that also fails, still stops the whole fleet.
- The guard stays strict: no new counter, no new threshold, no bypass.

Gate delta: adds one optional alert member (`lane`), one lane-derivation sentence, and one widening sentence; removes the unconditional whole-turn stand-down for child-cap alerts (a lane-scoped alert stands down one lane); adds no refusal class, hard gate, fence, counter, or protocol layer; the refusal surface shrinks, since a lane-scoped alert blocks less than a fleet-wide one. The net text growth is approved by the operator's answer in the Operator decision file (the machinery admission protocol's approval path). Expected catch frequency: every child-cap trip (witnessed once in 2026-12, row `seen: 2`). False-positive cost: the healthy lane keeps using quota the operator may want kept, which the answer names as the option's cost. Review date: 2027-03-06. No blocking review-layer step is added beyond the standing plan-review rounds.

Follow-up disposition: the two options the answer rejected (bounded auto-downgrade, and the status quo with an operator-away question file) are recorded as rejected dispositions in Assumptions. No other follow-up lead is anticipated; a lead found during execution is captured as a backlog row with a ready prompt.

## Assumptions

- The scope is the child-cap alert only; basis: the answered question text speaks of "the failing child's lane or kind", and the turn tripwire has no child to attribute.
- The existing per-dispatch guard set and the Quota leg already decide whether the unfrozen lane may dispatch while quota is abundant or scarce, so no new quota clause is added; basis: the Step 4 quota leg and the guards run per dispatch today, and the answer says other lanes "keep dispatching with the existing per-dispatch guard set re-run at every dispatch".
- Child kinds in `children[]` are `execute|author|audit|retriage|adhoc` (`agents/skills/maintenance/state-file.md`, children entry example); `execute` and `adhoc` map to the execution lane and `author`, `audit`, and `retriage` to the authoring lane; the `lane` member takes the values `execute` and `author`, the vocabulary the `authoring_cycle_gate.lane` field already uses in the same file; basis: dispatch puts `adhoc` children in the execution lane (the `G1e` Widened arm's ad-hoc marker) and `G1a` covers authoring, audit, and re-triage children in `agents/skills/maintenance/guards.md`. The `G1a` branch arm assigns `fix/` ad-hoc claims to the authoring lane for branch claims only; that differs from child dispatch and is not the mapping used here.
- The `consecutive_failures` counter is the only counter reset, and it is set to 0 when a lane-scoped alert is written, so the other lane starts a fresh count; frozen-lane stragglers still count toward a later trip (the strict direction); basis: the Human clear procedure already sets the counter to 0, and a standing counter of 3 or more would make the first failure in the other lane widen the alert at once.
- The `scripts/scheduler_state_verify.py` checker needs no change; basis: it checks that the `alert` key is present and does not validate the members of the alert object (probe at authoring: `_schema_value_findings` checks only `schema`).
- Rejected: bounded auto-downgrade (option 2 of the answer): the fleet would resume partly without a human, which the human-clear rule exists to prevent.
- Rejected: status quo plus an operator-away question file (option 3): abundant quota keeps idling until a human looks.
- Rejected: advisory-only freeze, and bypassing G2 when quota is abundant: both drop the hold instead of scoping it.
- The decision to bind the answered question instead of asking again follows the root-cause skill (A1 binds a standing answered file); the plan path is added to that file's `for:` list before review.

Decision points requiring a grill: none remain.

## Standing constraints

- Keep the guard strict: no new counter, no new threshold, no bypass, no self-clear path. Every task references this section and never restates it.
- Plain edits to existing sentences: each edit lands in the paragraph or bullet that already owns the rule, with no new section or module.
- Byte budget: `python3 scripts/skill_text_budget.py --check` reports 0 blocking ceiling breaches before and after.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the write side and the read side agree on the same lane vocabulary and the same fleet-wide default.
- Strictness: the default for every case the plan does not name (turn tripwire, memory recovery, legacy alert, mixed lanes) is fleet-wide.
- Consistency: the lane mapping matches the `G1e` and `G1a` kind coverage, and no maintenance module still says that a child-cap alert always stands both lanes down.
- Simplicity: no new counter, threshold, or section.

**Done when:**
- `state-file.md` documents the optional `lane` member, `failure-cap.md` documents its derivation, reset, and widening, `guards.md` and `decisions.md` document the per-lane reading, and `CHANGELOG.md` records the change.
- The Validation Commands exit 0.

**Ship when:**
- none: the landed bytes are the deliverable (docs-only change to maintenance skill text).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code (skill text):**
- `agents/skills/maintenance/state-file.md` (Task 1)
- `agents/skills/maintenance/failure-cap.md` (Task 1)
- `agents/skills/maintenance/guards.md` (Task 2)
- `agents/skills/maintenance/decisions.md` (Task 2)
- `agents/skills/maintenance/CHANGELOG.md` (Task 2)

**Tests:**
- none named; docs-only plan, grep and gate commands carry the verification evidence

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/scheduler_state_verify.py`; reason: it does not validate alert members, so no code change is required
- `agents/skills/maintenance/zcode-dispatch-ladder.md` and `agents/skills/maintenance/zcode-recurring-recipe.md`; reason: the context-ceiling exit text does not assert that G2 blocks the parent, so it needs no edit
- the `Human clear` paragraph in `state-file.md`; reason: it clears the whole alert and stays correct unchanged
- `agents/skills/maintenance/survey-arms.md` and `agents/skills/maintenance/template-authoring.md` G2 pre-claim mentions; reason: the single G2 bullet in `guards.md` states that they read G2 for the target's lane, so they need no edit unless the Task 2 sweep finds a sentence that still binds the whole fleet despite that bullet

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-12-06-g2-freeze-scope-lane-scoped.md
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/state-file.md
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/failure-cap.md
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/guards.md
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/decisions.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
grep -qF '"lane": "execute|author"' agents/skills/maintenance/state-file.md || { echo "FAIL: alert lane member absent from state-file.md" >&2; exit 1; }
grep -q 'lane-scoped alert' agents/skills/maintenance/failure-cap.md || { echo "FAIL: lane derivation absent from failure-cap.md" >&2; exit 1; }
grep -q 'lane-scoped alert' agents/skills/maintenance/guards.md || { echo "FAIL: lane-scoped reading absent from guards.md" >&2; exit 1; }
grep -q 'lane-scoped alert' agents/skills/maintenance/decisions.md || { echo "FAIL: lane-scoped mapping absent from decisions.md" >&2; exit 1; }
```

The four `grep` content gates read exit 1 on the untouched files (each literal occurs 0 times today; the state-file literal is the full `"lane": "execute|author"` string because the bare `"lane"` token already matches `authoring_cycle_gate`), so they are RED by construction and flip GREEN when the matching task lands.

### Task 1: write side, the alert `lane` member and its derivation

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/state-file.md`
- `agents/skills/maintenance/failure-cap.md`

Primary class anchors:
- `alert` in `agents/skills/maintenance/state-file.md`, the schema sentence that defines the alert object
- `At three or more consecutive no-progress child outcomes` bullet in `agents/skills/maintenance/failure-cap.md`

- [x] The alert schema sentence documents the optional `lane` member: given the sentence `alert is null or an object {"tripped_at", "reason"}`, expects it to add an optional `"lane": "execute|author"` member (the value vocabulary of `authoring_cycle_gate.lane`), with an absent member reading fleet-wide. [class: IMPLEMENTATION_REQUIRED]
- [x] The child-cap trip bullet states the derivation and reset: given three tripping outcomes whose kinds all map to one lane (`execute` and `adhoc` to execution; `author`, `audit`, and `retriage` to authoring), expects the written alert to carry that `lane` and the tripping counter to be set to 0; given tripping outcomes in both lanes, expects no `lane` member. [class: IMPLEMENTATION_REQUIRED]
- [x] The same bullet states the monotonic rule: a `lane` member is written only when no alert stands or the standing alert is bookkeeping-class, and a standing human-gated alert only widens (a child-cap trip over a bookkeeping-class alert replaces its reason; a turn-tripwire trip that widens a lane-scoped alert drops `lane`, and its reason replaces the standing one only when human-gated). Given a lane-scoped alert standing and a new child-cap trip whose derived lane differs from the standing `lane` (or has none), expects the alert to widen to fleet-wide (drop `lane`, keep the one alert object); given a new trip with the same lane, expects no change in scope. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a standing fleet-wide alert (a turn-tripwire alert included) and three later same-lane child outcomes, expects the alert, its scope, and its reason to stay unchanged (no narrowing, no overwrite). [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a standing lane-scoped human-gated alert and a turn-tripwire trip with the bookkeeping-class reason `queued-execution-starved`, expects the alert to widen to fleet-wide while keeping the human-gated reason, so the self-clear arm cannot release it. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a standing bookkeeping-class alert (reason `queued-execution-starved`) and three real child failures, expects the child-cap trip to replace the alert with a human-gated reason, so the self-clear arm no longer applies. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a turn-tripwire trip (three `turn_error` records or a write-failure streak), an alert recovered from the memory index read-back with no state-file alert, or an alert already on disk with no `lane` member, expects the text to read fleet-wide with no lane written; given a state-file alert with a `lane` and a child-cap memory note, expects the state alert's `lane` to govern and the note to record no lane. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the `lane` content gate from Validation Commands; expect exit 0 for `state-file.md` and a clean read of the edited `failure-cap.md` bullet. [class: REPOSITORY_TEST]
- Commit: `docs: record the child-cap alert lane member and its derivation in maintenance state and failure-cap`

### Task 2: read side, the per-lane G2 reading and the change record

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/guards.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/CHANGELOG.md`

Primary class anchors:
- `G2 (failure cap)` in `agents/skills/maintenance/guards.md`
- `A tripped G1e` bullet in `agents/skills/maintenance/decisions.md`

- [x] The G2 guard bullet states the per-lane reading: given a lane-scoped alert, expects G2 to trip for the named lane only and every other guard to run unchanged for the other lane; given a fleet-wide alert, expects today's reading; the bullet also states that every other place naming G2 as a pre-claim check (the parked-dispatch and quota-pause-resume discharge arms in `survey-arms.md`, the closing park discharge duty in `template-authoring.md`) reads it for the lane of its target's kind. [class: IMPLEMENTATION_REQUIRED]
- [x] The decisions mapping bullet is updated: given a lane-scoped alert with `lane: execute`, expects D1 and D4 to resolve to D3 for that lane only; given one with `lane: author`, expects D2 to resolve to D3 for that lane only; given a fleet-wide alert, `G3`, or the duplicate-parent tripwire, expects the whole-turn stand-down to D3 for both lanes and D4 suppressed, as today. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an interactive session and a lane-scoped alert on the lane it wants, expects G2 to stay non-overridable for that lane (the integrity-guard list in the User-directed override rule is unchanged). [class: IMPLEMENTATION_REQUIRED]
- [x] Stale-reference sweep: grep `agents/skills/maintenance/` and `docs/maintenance/operator-directives.md` for every sentence that reads G2 or the alert as a binary whole-fleet check (the `G2` mentions in `survey-arms.md`, `template-authoring.md`, `decisions.md` line 39's D3 and D4 text, and `state-file.md`); expects each one either covered by the G2 bullet's per-lane sentence or fixed in the same task, and each hit dispositioned. [class: REPOSITORY_TEST]
- [x] `CHANGELOG.md` gains one dated Revisions entry naming this plan, the origin row, and the answered question. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched set. [class: REPOSITORY_TEST]
- Commit: `docs: scope the G2 child-cap freeze to the failing lane in maintenance guards and decisions`

## Execution record

Executed 2026-12-06 on branch exec/g2-freeze-scope-lane-scoped-t1 by an unattended maintenance child (claude runtime, sanctioned skips: context checkpoints, task-boundary checkpoint, re-arm, successor carrier closeout verification, ZCode successor dispatch). Task 1 and Task 2 each landed one task commit. Phase 3 ran 3 rounds with a focused four-lens panel (r1: correctness, contract-docs, risk, design-simplicity; zero blocking), a focused fresh correctness and risk pass (r2: one blocking finding, fixed), and a fresh final pass (r3: clean). The r4 Low finding of the plan review (the word human-gated in the Gist no-overwrite sentence) was not applied: plan bytes stay as certified. Residual lead: docs/history/backlog/2026-12-06-lane-scoped-g2-queued-execution-starvation-interplay.md. The recorded tip is the pre-squash branch tip before the Executed flip.

## Disposition of question file

Resolution: operator. Operator answer (docs/history/questions/answered/2026-12-05-g2-freeze-scope-when-quota-is-abundant.md): "Lane-scoped freeze (Recommended)". The answer file stays in docs/history/questions/answered/ as a standing policy answer with its `for:` list emptied (the origin row is deleted and this plan is archived). Deciding commit: the landing commit of this plan's squash merge.
