# Plan: audit slot capture and override proceed standard

Backlog origins (scope of record):
- docs/history/backlog/2026-11-25-soft-failing-audit-refire-captures-work-lane-slot.md
- docs/history/backlog/2026-11-25-interactive-lane-override-no-proceed-standard.md
Prompt entry (design input): docs/history/prompts/plan/2026-11-25-audit-slot-capture-and-override-standard.md
Driving force: efficiency
Surface: agents/skills/maintenance/decisions.md, agents/skills/maintenance/guards.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/decisions.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-25-plan-review-audit-slot-capture-and-override-standard-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (768e79101d00e7222226bf9cf626d04cda00eadb)

Admission (per the repository guidelines' Machinery admission protocol): the amendment adds no gate, validator, receipt, seal, pin, ledger, or schema field, and the landing lean check binds net non-test harness lines at zero or less; the operative-text growth carries the operator's answered work-conservation mandate as its witness (docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md, the mandate "until no tasks or 5h limit, in latter case just schedule right after 5h", quoted verbatim in both origin rows and re-issued by the operator verbatim on 2026-11-25 evening; the questions-home file the sibling plans cited, docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md, is consumed into that completed plan). Expected catch frequency: every soft-failing deterministic audit re-fire (up to six authoring slots per failure episode on today's text) and every explicit interactive lane ask facing deferral-class holds (the 2026-11-25 19:0xZ idle witness). False-positive cost: a retained audit whose cause clears re-enters the normal walk on its next due read after the named human record reset (one bounded record read), and a bare ask without the lane keyword keeps the decline (one keyword check). Sunset and review: 2027-02-21, aligned with the indefinite-operation family's reviews.

## Terms

- soft failure: a registry-task run that wrote its state record before dying; it counts as child progress, accrues no `G2` credit, and is governed by the per-task six-strike (the write-outcome partition in agents/skills/maintenance/survey-arms.md, Recurring-task registry consult).
- failure advance: the consult's write rule for a failed run: `last_result` recorded, `next_due` advanced one day, `consecutive_failures` incremented.
- deterministic cause: a failure cause the task record's `last_result` names whose fix is operator-owned or planned, so every re-fire replays the same failure until that fix lands (the memory-guard ack class: the log-mining phase kills under the 1 GiB cap until the operator creates the ack file).
- slot capture: an audit dispatch taking the authoring lane's slot for the turn (the `audit-lane-due` resolution, D2 to D3).
- retention: the consult's `pending_dispatch` write that holds an undispatchable audit target for a later turn (the null-slot write and the `pending-dispatch-occupied` skip, both in the amended bullet); the legs-refuse machinery, untouched by this plan.
- cause-keyed skip: the decision-record hold this plan adds: a due task whose record names a deterministic operator-owned or planned cause is skipped with the cause recorded in `decision_reason` on each due read (no dispatch child, no `pending_dispatch` write, no discharge path), until the record stops naming such a cause.
- lane keyword: the directive's explicit per-run mode selection (D-16, docs/maintenance/operator-directives.md): author, exec, or both-lanes wording in the live user message.
- Live-directive carve-out: the near-reset branch's evidence standard in agents/skills/maintenance/decisions.md (Quota-aware lane decisions bullet): the at most five most recent completed same-lane `children[]` records weighed against the target's declared scope, the lane's upper bound the ceiling.
- bare ask: a loop invocation with no lane keyword (no live directive on a lane).
- operative window: the span a deciding turn can still use work in: the remaining probe minutes to the primary reset, or the six-hour horizon when no usable probe stands (the definition the guards.md queue-position release already uses).
- G2: the loop-level failure cap (three hard crashes) in the maintenance failure-cap machinery, distinct from the per-task six-strike.
- D-5: the operator directive "a due-but-undispatchable audit entry never holds the work lanes" (docs/maintenance/operator-directives.md), the contention bullet's operator will of record.
- branch-claim consult: the pre-selection read of live `plan/*`, `fix/*`, and `exec/*` branches and worktrees that skips claimed targets (the D2 bullet's plan/* fix/* read for authoring targets and D1's branch-claim skip for execution targets in agents/skills/maintenance/decisions.md).
- children[]: the scheduler state file's recorded children entries (dispatch records and their outcomes).

## Why

The operator's work-conservation mandate prices shared-slot waste, and two older clauses keep producing it. The audit contention rule takes the authoring slot on any actual dispatch even when the task record already names a deterministic failure, so one soft failure re-captures the slot on each of its six strikes with zero product on either side. The user-directed override leaves its proceed-versus-defer choice to session judgment, so an explicit interactive lane ask idled its own lane while a ripe distinct target waited. Both fixes consume evidence the records already carry.

## Gist & Examples

TLDR: a soft-failing deterministic audit retains without recapturing the authoring slot, and an explicit interactive lane ask proceeds by a recorded evidence standard instead of judgment, so the operator's work-conservation mandate stops losing to older clauses (driving force: efficiency).

Before: the 2026-11-25 19:14Z soft failure (log-mining killed by the memory guard, deterministic over the 24-day delta, operator ack owed) dispatched with an `audit-lane-due` slot take first, so the operator's interactive auth session lost its authoring slot with zero authoring product, and the failure advance re-fires daily (next_due 2026-11-26T19:14:45Z, strike 1 of 6): up to six authoring slots burn with zero audit progress. The same evening, an explicit auth ask overrode two deferral-class holds for the audit dispatch yet stood its own named authoring lane down on judgment-based carrier-deference while a ripe unoccupied distinct target waited, the window fit a typical same-lane run (recent authoring completions 90 to 120 minutes in the children[] records), and the armed carrier's window opened only at the next reset.

After: an audit dispatch whose task record carries a soft-failure `last_result` naming a deterministic, operator-owned or planned cause retains the target without taking the authoring slot until the record stops naming such a cause; the work lane keeps its target and the dispatch-takes-slot rule stays intact for every non-failing record. An explicit interactive lane ask facing deferral-class holds proceeds by rule when a distinct target is available, the window fits a typical same-lane run by the carve-out standard, and the armed-carrier coverage is named in decision_reason; a bare ask still declines.

Edge cases: a hard crash that prevents the record write never reads as soft failure and keeps today's `G2` path; the sixth strike still defers with `turn_error` until a human resets; the audit and re-triage exclusivity holds, same-target collision holds, and the merge landing lock stay byte-intact; integrity guards are never overridable; an unattended session keeps today's stand-down semantics; the cause-keyed skip lifts itself on the first due read after the cause clears.

## Outcome

Maintenance lanes stop converting deterministic failures and explicit operator asks into idle slots.

- A deterministic soft failure costs zero work-lane slots while its cause stands, and the audit's cadence machinery advances unchanged.
- An explicit interactive lane ask proceeds or declines by recorded evidence a reviewer can replay from decision_reason.
- The operator's mandate carries into the two clauses without new machinery, new state, or a guard addition.

Gate delta: no new gates, checks, receipts, seals, pins, ledgers, schema fields, or dispatch primitives; additions priced by named removals: the audit dispatch's authoring-slot take is narrowed for the soft-failing deterministic-cause class (a removed hold on the authoring lane, paid by the operator's re-issued mandate as the admission witness above), and the override's judgment-dependent proceed predicate is replaced by a keyed evidence standard (net checked-set flat: the standard's three named legs substitute for the unbounded judgment, nothing new is checked). Removed refusal named: the slot capture on a soft-failing deterministic-cause re-fire. Blocking review-layer duties: none declared.

Follow-up disposition: residuals found by execution route through the run's learn tail into backlog rows per the repository's standard machinery (no plan-specific disposition rule needed); no anticipated candidate leads beyond that route.

## Assumptions

- assume the runtime overlay mirror needs no parallel amendment; basis: agents/skills/maintenance/zcode-dispatch-ladder.md (the User-directed override section) pins the rule's source of record in the maintenance skill's Step 2 and states it mirrors only the runtime-specific duties, so the guards.md amendment propagates by reference.
- assume the retriage-kind mirror needs no separate amendment; basis: the Retriage-lane same-turn contention bullet (agents/skills/maintenance/decisions.md) states the audit-lane bullet's D-5 contention frame applies to this lane, and both kinds ride the same consult's dispatch discipline. The reading of record is the delegation reading: the frame's current content, the cause-keyed skip included, reaches the retriage lane; a future narrowing of the named frame re-opens this assumption.
- assume the memory-guard ack stays operator-owned through execution; basis: the user-level agent rules (agents never edit the operator-owned ack file), so the witnessed cause class cannot self-clear mid-run.
- assume the sibling indefinite-operation plans stay disjoint from the two amended spans; basis: re-derived from disk at authoring (plan/indefinite-operation-emission-retention-gaps holds its own emission and retention spans; the near-reset retention plan landed as cf39e8c4a and touches the quota near-reset and rate-pressure defer branches, neither the contention bullet nor the override rule; no open plan in the plans root names either amended span).
- assume the cause-keyed hold is a decision-record skip, not a `pending_dispatch` park; basis: the simpler-design comparison at the r2 review fold: the park route is re-dispatched by discharge paths this plan does not own (the Step 1 Pending dispatch arm dispatches a still-due audit-kind target per its kind through the normal Step 5 path; the Parked-intent discharge duty and the occupied-lane chaining retry each discharge the park's work directly), so a park would bypass the cause key and re-enter the witnessed park-without-guaranteed-discharger class (docs/history/backlog/2026-11-24-pending-dispatch-park-no-guaranteed-discharger.md), while the skip re-decides fresh on each due read at the only decision point the plan owns, with the sixth-strike deferral's recording shape as the in-bullet precedent.
- Decision points requiring a grill: none remain.

## Standing constraints

- Every amendment lands inside the existing single-line bullet of its target module (an in-place splice); no new top-level arms, sections, bullets, or state fields; every other clause of each edited line stays byte-verbatim, and each file's other lines are untouched.
- The lean claim binds the landing: net non-test harness lines across agents/skills/maintenance/decisions.md and agents/skills/maintenance/guards.md must be zero or less (each in-place splice rewrites one line, so the expected diff is one removal plus one addition per file); no CHANGELOG entry is added (the module CHANGELOG carries an advisory ratchet breach and the lean claim binds the change).
- Added lines carry no em dashes; the byte-budget gate (scripts/skill_text_budget.py --check) stays blocking with its 0-breach authoring state as the bound (measured 2026-11-25 at main cf39e8c4a: decisions.md 74,823 bytes, guards.md 23,178 bytes, both under their blocking ceilings); any file this plan grows past its blocking ceiling deletes equivalent bytes in the same change.
- The frozen guards stay byte-intact: D-5's due-but-undispatchable principle, the audit and re-triage exclusivity holds, the same-target collision holds, the six-strike and corruption arms, the `G2` partition, the override's non-overridable integrity list, the unattended stand-down semantics, and the bare-ask decline.
- Plans stay branch-agnostic and push-agnostic; the authoring session's own placement constraints are session-scoped and never written into this plan.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each new clause keys only on evidence already recorded on disk (the task record's `last_result`, the `children[]` outcome records, the listing reads) and names its unchanged fallback when the evidence is absent or non-matching.
- minimality: the net non-test harness line delta is zero or less, achieved by in-place splices; no file beyond the two Surface paths changes.
- constraint compliance: the em-dash added-lines gate, the public hygiene scan, the byte-budget gate, and the d17 fixture suite are green at the final boundary.

**Done when:**
- the per-task validation pins pass in both polarities (positive pins red before the edit and green after; tail pins green before and after).
- `python3 scripts/plan_readiness.py docs/history/plans/2026-11-25-audit-slot-capture-and-override-standard.md` exits 0 with `OUTCOME: pass` after the final review round records ready=yes with zero blocking findings.
- the landing lean check passes against the real diff.

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/maintenance/guards.md` (Task 2)

**Tests:**
- none; the plan adds no test files, the d17 fixture suite (scripts/test_maintenance_d17_continuation_scenarios.py) runs as regression evidence and pins no span either task edits (verified at authoring by grep), and the validation pins in Validation Commands are the per-task verification evidence.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/survey-arms.md`; reason: the failure advance is read by the amended clause, never edited by this plan.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; reason: reference-only mirror of the override rule (its own text pins the source of record), frozen by the Assumptions.
- `docs/maintenance/operator-directives.md`; reason: D-5 and D-16 are the operator will of record; a plan never edits the directives home.
- `agents/skills/maintenance/CHANGELOG.md`; reason: no changelog entry under the lean claim (Standing constraints).

## Validation Commands

Authoring-time record: the battery below ran against the authoring worktree (base main cf39e8c4a) on 2026-11-25 before round 1; per-command outcomes: em-dash added-lines exit 0; hygiene scan OUTCOME: pass; byte-budget gate OUTCOME: pass (0 blocking breaches); d17 suite green; positive and boundary pins red against the pre-edit bytes and green against the simulated post-edit bytes; tail pins green in both states; bash -n clean; plan_readiness --pre-round OUTCOME: pass.

```bash
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
# Task 1 pins (decisions.md)
grep -F -q "dispatches no child for the task this turn and records the skip with its cause" agents/skills/maintenance/decisions.md || { echo "T1 positive pin missing"; exit 1; }
grep -F -q "a due read alone never takes the slot; when a due task's state record carries a soft-failure" agents/skills/maintenance/decisions.md || { echo "T1 boundary pin missing"; exit 1; }
grep -F -q "when the consult lists an audit-kind entry due and the dispatch legs all refuse" agents/skills/maintenance/decisions.md || { echo "T1 tail pin missing"; exit 1; }
grep -F -q "the audit dispatch takes the authoring lane's slot for the turn" agents/skills/maintenance/decisions.md || { echo "T1 D-5 pin missing"; exit 1; }
grep -F -q "the audit-lane bullet's D-5 contention frame above applies to this lane" agents/skills/maintenance/decisions.md || { echo "T1 mirror pin missing"; exit 1; }
# Task 2 pins (guards.md)
grep -F -q "An explicit interactive lane ask resolves the proceed choice by rule" agents/skills/maintenance/guards.md || { echo "T2 positive pin missing"; exit 1; }
grep -F -q "never confidence. An explicit interactive lane ask" agents/skills/maintenance/guards.md || { echo "T2 boundary pin missing"; exit 1; }
grep -F -q "Precedence: for every site that resolves a deferral-class trip" agents/skills/maintenance/guards.md || { echo "T2 tail pin missing"; exit 1; }
grep -F -q "Integrity guards are never overridable" agents/skills/maintenance/guards.md || { echo "T2 integrity pin missing"; exit 1; }
grep -F -q "Unattended sessions keep today's stand-down semantics unchanged" agents/skills/maintenance/guards.md || { echo "T2 unattended pin missing"; exit 1; }
# Landing lean check (executor runs at landing time with the real diff)
python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-11-25-audit-slot-capture-and-override-standard.md
```

### Task 1: a soft-failing deterministic audit retains without slot capture

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/decisions.md`

- [x] Splice one sentence into the Audit-lane same-turn contention bullet (the bullet's single line), immediately after the span "a due read alone never takes the slot;" in the instance introduced by "bounding the authoring starvation at one slot per cadence period)", preserving the single-line form and every other clause byte-verbatim. The inserted sentence verbatim: when a due task's state record carries a soft-failure `last_result` naming a deterministic, operator-owned or planned cause (the fix is the operator's action or a planned change, so every re-fire replays the same failure; the 2026-11-25 memory-guard kill is the witnessed instance; the record's own failure text names both the cause and its owner, and the consult reads that text), the consult dispatches no child for the task this turn and records the skip with its cause in `decision_reason` (the standing reason is the human-visible witness naming the record reset as the lift remedy beside the cause, the sixth-strike deferral's recording shape; no `pending_dispatch` write), the authoring lane keeping its own target with no `audit-lane-due` take; the skip lifts on the first due read whose record no longer names such a cause, which while the skip holds only a human's record reset delivers (the record's `last_result` is written only by the task's own runs, the skip leaves no park for a discharge path to clear, the sixth-strike arm's human-reset precedent), and the dispatch-takes-slot rule above stays byte-intact for every record that does not so read, the six-strike and corruption arms unchanged; [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given a due audit task whose state record's `last_result` names a deterministic, operator-owned or planned cause with every dispatch leg available, expects the consult to record the cause-keyed skip in `decision_reason` with no dispatch `children[]` entry and no `pending_dispatch` write, the authoring lane deciding on its own merits with no `audit-lane-due` take; given the same task later presenting a legs refusal unrelated to the cause key, expects the bullet's existing park retention machinery unchanged for that case. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a record with null or absent `last_result`, or a `last_result` that names no deterministic operator-owned or planned cause, expects today's rule byte-intact with an actual dispatch taking the authoring slot (`audit-lane-due`) exactly as before; given a hard crash that prevented the record write, expects the `G2` partition unchanged; given the sixth consecutive failure or a corruption deferral, expects the existing `turn_error` arms unchanged; given a due retriage-kind task with a deterministic-cause `last_result`, expects the same retention through the retriage bullet's frame mirror. [class: IMPLEMENTATION_REQUIRED]
- [x] Recovery witness: given the cause cleared (the record stops naming a deterministic operator-owned or planned cause; under the amended clause the stop is delivered by the human record reset after the operator's ack file exists or the planned fix lands, the sixth-strike arm's human-reset precedent), expects the skip to lift on that first due read and the normal dispatch walk to resume with the slot take intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 1 pins and the d17 fixture suite from Validation Commands; expect the positive and boundary pins red against the pre-edit bytes, green after the splice, the tail pins green in both states, and the suite green in both states. [class: REPOSITORY_TEST]
- [x] Commit: `fix: retain soft-failing deterministic audits without the authoring slot` [class: IMPLEMENTATION_REQUIRED]

### Task 2: the explicit-ask evidence standard in the User-directed override rule

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/guards.md`

- [x] Splice one sentence into the User-directed override rule bullet (the bullet's single line), immediately after "The override predicate is user presence, never confidence." and before the surviving "Precedence:" sentence, preserving the single-line form and every other clause byte-verbatim. The inserted sentence verbatim: An explicit interactive lane ask resolves the proceed choice by rule: when the live user directive carries the lane keyword (the D-16 per-run mode selection: author, exec, or both-lanes wording) and the tripped hold is deferral-class, the session proceeds when the evidence standard holds, recording the evidence in the `decision_reason` line beside the `user-directed-override:<guard name>` token: (a) a distinct available target for the named lane (the lane's live-claim read finds no claim on it: the D2 bullet's branch-claim consult for authoring targets and D1's branch-claim skip for execution targets, both in agents/skills/maintenance/decisions.md), (b) the operative window fits a typical same-lane run by the Live-directive carve-out's evidence standard (agents/skills/maintenance/decisions.md, the Quota-aware lane decisions bullet), and (c) the armed-carrier coverage and the window arithmetic are named in that record; a directive without the lane keyword (a bare loop invocation) or any failing standard leg keeps today's resolution unchanged: the interactive proceed-at-recorded-judgment route. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (the origin replay): given the 2026-11-25 19:0xZ auth session's shape replayed (the live directive carries the author keyword, the probe reads abundant and continue, a ripe unoccupied distinct target exists with no live claim, the window fits the 90 to 120 minute same-lane children[] records, the armed carrier's window opens at the next reset after the typical run completes), expects the amended rule to resolve proceed by rule with the evidence named in decision_reason; given the same evening's 18:36Z bare ask replayed (no lane keyword), expects the decline unchanged with the lane resolving D3 and no override recorded. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an integrity-guard trip (the merge-or-rebase arm, corrupted merge-lock metadata, rate pressure, the cycle gate), expects refusal unchanged with the non-overridable list byte-intact; given an unattended session facing the same holds, expects today's stand-down semantics unchanged; given user presence without the keyword or with a failing standard leg, expects the existing interactive proceed route unchanged (proceed or defer on the recorded judgment), the standard never forbidding a proceed today's rule permits. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 2 pins from Validation Commands; expect the positive and boundary pins red before the edit and green after the splice, the tail pins green in both states. [class: REPOSITORY_TEST]
- [x] Commit: `fix: resolve explicit interactive lane asks by the override evidence standard` [class: IMPLEMENTATION_REQUIRED]
