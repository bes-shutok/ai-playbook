# Plan: Restore slot continuity when a fired carrier delivers into its arming session

Backlog origin: docs/history/backlog/2026-12-05-fired-carrier-delivery-leaves-slot-uncovered.md
Driving force: reliability
Surface: agents/skills/maintenance/zcode-scheduling-primitives.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-06-fired-carrier-lean-check-line-net.md
Cause evidence: docs/history/backlog/2026-12-05-fired-carrier-delivery-leaves-slot-uncovered.md
Machinery admission: operator answer recorded in docs/history/questions/2026-12-05-delivery-continuity-for-fired-carriers.md, option 1 ("Add continuity duty (Recommended)", 2026-12-05); the answer is the approved net growth per the machinery admission protocol; expected catch every delivered-into-arming-session fire (witnessed three uncovered slots in one night, 2026-12-05); false-positive cost one redundant fresh-session one-shot carrier when a worker did serve the slot; review 2027-03-06.
Lean claim: one duty bullet added to the named home; the sibling dispatch ladder needs no change; the bullet's net growth is the admission answer's approved growth, bounded by honest same-file tightening first and recorded with a wc -c net-delta receipt at the boundary
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-fired-carrier-delivery-leaves-slot-uncovered-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.0h total, largest task 0.5h
Executed: yes

## Terms

- Arming session: the session that created an automation record; the runtime delivers that record's fire into the same session while it stays alive (lesson 607).
- Delivered-but-unserved fire: a fire the arming session received without any worker session serving the record's payload, the record retiring at the fire (runCount 1, then absent from the listing; a later patch attempt reads "Scheduled task not found").
- Slot continuity: the named ask slot staying covered by a live carrier for the same mandate without operator intervention.
- Fresh-session one-shot: a newly created one-shot record (a fresh create), as opposed to repairing the retired record in place; its fire follows the runtime's delivery rules (lesson 607).
- Usable slot: a fire time admitted by the file family's existing fit-test discipline (the occupied-lane chaining duty's probe fit test, agents/skills/maintenance/quota-policy.md Step 4 Runtime-fit rule).
- Successor window: the span from the delivery moment through the successor's fire time.

## Why

The runtime delivers a one-shot fire into its still-alive arming session and retires the record at the fire; the maintenance skill owns no duty for that moment, so the slot idles and every later reschedule re-creates the mandate as a fresh record that races its siblings (three uncovered slots and a 3-carrier race for 2 open plans witnessed 2026-12-05, the primary quota then at 1.0 percent used with 292 minutes remaining). Lesson 607 records the delivery mechanism; no duty restores continuity after it. The operator approved the duty sentence (the admission line above), so the fix composes the existing child one-shot shapes at the existing arming surface instead of inventing a record form.

## Gist & Examples

TLDR: the scheduling primitives gain a delivery-continuity arm that re-arms a delivered-but-unserved mandate as one fresh-session one-shot at the next usable slot, so a fire delivered into its arming session keeps its slot covered without operator intervention (driving force: reliability).

Before: the arming session receives its own record's fire, the record retires, the slot idles, and each human reschedule creates another racing carrier.

After: the same moment triggers one continuity re-arm (in-place repair when the runtime allows it, one fresh-session one-shot otherwise), disk-deconflicted, reported; a served slot re-arms nothing.

Edge cases: a fire whose payload a worker session already served re-arms nothing (the deconfliction reads claims and landings from disk first); an in-place repair verifies the returned record before treating it landed (the recipe's verification discipline); a refused create takes the sanctioned park-with-payload route instead of a third emission; the operator-ordered schedule surface and its delete gates stay untouched.

## Outcome

A delivered-but-unserved fire keeps its slot covered without operator intervention.

- The scheduling primitives carry one delivery-continuity arm bullet naming the arming-session trigger, the fresh-session one-shot arm carrying the same mandate and payload at the next usable slot (quota-leg fit-tested per the Terms' fit-test discipline), the in-place-repair leg pinned to a one-shot result (a lingered record re-times in place to the next usable slot in one-shot form, the rescheduling bullet's CronUpdate shape with the reactivation bullet supplying the returned-record verification discipline, never its recurring-form patch shape; an absent record takes the fresh create), the disk deconfliction extended to armed peer carriers (one same-mandate listing coverage consult before the create, the chaining duty's shape; an already-exists refusal is success only after a same-mandate ENABLED match verification), and the report duty.
- The bullet cites the admission line once and adds no gate, validator, or refusal class.
- The sibling dispatch ladder stays unchanged; its operator-ordered schedule surface keeps its own population.

Gate delta: none unchanged; the arm composes the existing one-shot child shapes at the existing arming surface; no gate, validator, or refusal class is added, and the new bullet is the admission record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The runtime delivers a one-shot fire into its still-alive arming session and retires the record at the fire, with a later patch attempt reading "Scheduled task not found" (basis: lesson 607, landed 794b09066; the row's three witnessed slots, read 2026-12-05).
- The scheduling primitives file owns the loop-carrier continuity vocabulary this arm extends (basis: its Loop carrier, child shapes, and occupied-lane retry bullets, read 2026-12-06).
- The operator's recorded answer approves this specific net growth (basis: the admission line's question file, answer field read 2026-12-06).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the arm fires only on the delivered-but-unserved shape (arming-session delivery plus no serving worker), and the re-arm reuses the file's own child shapes and verification discipline.
- simplicity: one bullet in one file; the sibling ladder untouched; net operative-text delta paid by tightening in the same file.

**Done when:**
- `agents/skills/maintenance/zcode-scheduling-primitives.md` carries the delivery-continuity arm bullet naming the arming-session trigger, the fresh-session one-shot arm carrying the same mandate and payload at the next usable slot (quota-leg fit-tested per the fit-test discipline the Terms name), the in-place-repair leg pinned to a one-shot result (a lingered record re-times in place in one-shot form per the rescheduling bullet's CronUpdate shape, the reactivation bullet supplying only the verification discipline; an absent record takes the fresh create), the disk deconfliction extended to armed peer carriers (the same-mandate listing coverage consult before the create; already-exists per the same-mandate ENABLED match arm), the report duty, and the admission citation naming option 1. [class: IMPLEMENTATION_REQUIRED]
- The bullet's net operative-text delta is measured at the boundary and recorded as the receipt: `wc -c` on the executed file against `git show main:agents/skills/maintenance/zcode-scheduling-primitives.md | wc -c`, honest tightening of dated narrative clauses applied first, and any residual delta standing on the admission answer's approved net growth (the byte-budget gate's cap check stays green beside it). [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree (the gate verifies the cap; the receipt above verifies the delta claim). [class: REPOSITORY_TEST]
- Commit: `feat: add the delivery-continuity arm for fired carriers`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-scheduling-primitives.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; the ladder stays unchanged by this plan (its operator-ordered schedule surface and rungs keep their own populations).
- `agents/skills/maintenance/zcode.md` and the recipe files; the re-arm recipe's own populations are untouched.
- The runtime's delivery behavior itself; lesson 607 records it as a runtime fact.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-fired-carrier-delivery-leaves-slot-uncovered.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Add the delivery-continuity arm bullet

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/zcode-scheduling-primitives.md`

Primary class anchors:
- The loop-carrier continuity bullets of `agents/skills/maintenance/zcode-scheduling-primitives.md` (the occupied-lane retry and reset-anchored successor bullets are the neighboring shape)

- [ ] Baseline demonstration: neither the scheduling primitives file nor the dispatch ladder carries any delivered-fire or arming-session continuity duty today (grep both files for the delivery vocabulary before any edit). [class: REPOSITORY_TEST]
- [ ] The delivery-continuity arm bullet lands beside the occupied-lane retry bullet: the arming-session trigger; the fresh-session one-shot arm (delayMinutes or cron-pinned per the file's own child-shape bullet) carrying the same mandate and payload at the next usable slot, quota-leg fit-tested per the fit-test discipline the Terms name; the in-place-repair leg pinned to a one-shot result (a lingered record re-times in place to the next usable slot in one-shot form, the rescheduling bullet's CronUpdate shape; the reactivation bullet supplies the returned-record verification discipline, never its recurring-form patch shape; an absent record takes the fresh create); the disk deconfliction extended to armed peer carriers (one listing coverage consult matching an enabled repository-contained carrier that carries the same mandate, by the lane's marker or the scheduler prompt opening per the chaining duty's conjuncts, with a fire time inside the successor window the Terms define, before the create; an already-exists refusal is success only after a same-mandate ENABLED match verification, the scheduler recognition-match span being that verification's scheduler-mandate instance); a served slot re-arms nothing; the report duty naming the new id beside the retired one; the admission citation in one line, citing the question by name and date (the 2026-12-05 delivery-continuity question, option 1, the answer field's label), never by mutable path. [class: IMPLEMENTATION_REQUIRED]
- [ ] Payment receipt lands in the task log: honest tightening of dated narrative clauses in this file's own bullets applied first (never a machinery admission or witness citation clause), then `wc -c` on the executed file against `git show main:agents/skills/maintenance/zcode-scheduling-primitives.md | wc -c` recorded as the net-delta receipt, any residual delta standing on the admission answer's approved net growth with the measured numbers written out. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree (the gate verifies the cap; the receipt above verifies the delta claim). [class: REPOSITORY_TEST]
- [ ] Commit: `feat: add the delivery-continuity arm for fired carriers`

## Disposition of question file

Question file: docs/history/questions/answered/2026-12-06-fired-carrier-lean-check-line-net.md (recorded and disposed to answered/ by the deciding commit).
Resolution: operator.
Operator answer: "Approve the net growth and land the branch as reviewed (Recommended)".
Deciding commit: b96e9b8be (answer recording landed on main 2026-12-06; the landing lean check had refused net non-test harness lines +1 against the lean claim; the operator sanctioned the carry under the recorded 2026-12-05 machinery admission).
