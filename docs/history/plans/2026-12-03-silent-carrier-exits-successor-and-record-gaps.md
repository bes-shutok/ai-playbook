# Plan: Silent carrier exit successor and record gaps

Backlog origins (scope of record):
- docs/history/backlog/2026-12-03-zero-turn-fired-carrier-silent-death-no-successor.md
- docs/history/backlog/2026-12-03-carrier-exit-records-unreliable-or-absent.md

Driving force: automation, efficiency
Surface: agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/scheduling.md, agents/skills/maintenance/duties-core.md, agents/skills/maintenance/state-file.md, scripts/scheduler_state_verify.py, scripts/test_scheduler_state_verify.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-silent-carrier-exits-successor-and-record-gaps-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 1h
Executed: no

## Terms

- zero-turn death: a fired carrier whose session ends before any session turn; in the fire ledger every such death records as a failed row.
- own slot: the window of the fire being read; `scheduled_at` within the last 24 hours of the observing turn.
- blocked-retry successor: the one-shot a blocked stop arms through the Occupied-lane chaining duty's arm shape (`agents/skills/maintenance/decisions.md`); its payload re-derives the block from disk before any dispatch.
- post-fire verification arm: the survey read in `agents/skills/maintenance/survey-arms.md` that checks fire-ledger run rows against armed one-shots.
- fire ledger: the task-index automation_runs rows read by `scripts/maintenance_fire_outcomes.py`.
- arming marker: the keyed free-form state note `carrier-retry-arm|automation_id=<id>|scheduled_at=<epoch ms>|disposition=<armed|parked>|carrier=<new-id-or-null>`; the only record that marks a key's retry as already decided, pruned newest-30 by prefix.
- carrier-exit note: the keyed free-form state note class `carrier-exit|automation_id=<id-or-null>|outcome=<landed|no-op>|detail=<...>`; one per carrier exit, pruned newest-30 by prefix.
- coverage consult: the Occupied-lane chaining duty's one automation listing; it matches only a carrier carrying the lane's marker or the scheduler prompt opening, and a carrier whose payload does not read the dead key's target is not coverage.
- dispatch-slice payload: the per-lane child payload kind the Occupied-lane chaining duty arms for a held lane.

## Why

A fired carrier that dies before its first turn can run no park or resume duty, and the survey arm that sees the death only writes a warning note, so the slot stays dark until an unrelated carrier happens to fire. The same night also showed exits and record mutations that no durable record describes with the right ids, so later turns and the operator need ledger archaeology to read what happened. Cause evidence: the two origin rows named above and the landed detection arm docs/history/plans/completed/2026-11-30-carrier-fire-failure-silent-gap.md; the recurrence trigger fired (cause_check seen 24+ on the surfaces), and the operator resolution below prices the net growth.

## Gist & Examples

TLDR: detected dead carrier fires arm their own bounded retry and every carrier exit writes a durable outcome note, so the loop stops going silently dark; driving force: automation.

**Before (today):** the 03:00Z exec carrier fired into a window 11 minutes from reset. Its session lived 3 seconds, wrote nothing, and the ledger recorded outcome failed with zero turns. The next observer was a stranger turn 79 minutes later, and it wrote a warning note. The post-reset queue stayed covered only because three unrelated pre-armed carriers happened to fire. In the same window, two carrier exits that landed nothing wrote no record at all, and durable notes credited a moved record with a fire time the ledger never carried.

**After (this plan):** the same 03:00Z failed row is read by the next survey turn inside the fire's own slot, after the census's record writes. The turn checks the keyed arming marker (the only dedup), runs the Occupied-lane duty's coverage consult with its payload-scoped reading, arms at most one bounded retry per turn carrying the dead carrier's own payload re-derived from disk, and parks or records the rest. A key whose lineage already shows one armed-then-failed successor parks for the operator. Every carrier session closes with one `carrier-exit|` note under a newest-30 cap, every durable record takes its automation id and fire time from the ledger row or the recorded children[] entry, and every automation-record mutation names the mutating session on the mutation's own existing trace.

**Edge cases:** a zero-turn death has no session to run any duty, so the arming actor is always a later touching turn; a succeeded exit that landed nothing is not a failed row and stays outside the arming predicate; a row older than its own slot reads as stale news and never arms; an unknown or demoted row keeps the existing unknown-no-write path; a correlated failure wave arms one retry per turn at most, never one per key.

## Outcome

The loop converts a detected dead fire into its own bounded successor instead of a dark slot, and carrier exits and record mutations become readable from durable records alone.

- A failed fire inside its own slot arms exactly one marker-deduplicated, fit-checked retry successor, bounded to one arm per survey turn, or parks with a recorded reason when a leg refuses.
- Every carrier exit leaves one `carrier-exit|` note under a newest-30 cap; a no-op exit is distinguishable from a dropped one without querying the ledger.
- Durable records carry ledger-derived attribution, and record mutations name the mutating session on the trace the mutation already writes.

Gate delta: one added arming leg on the post-fire verification arm with a keyed marker note class, two notes retention cap classes (`carrier-exit|` and `carrier-retry-arm|`, each newest-30 by prefix, both mirrored into the state verifier and its test), one amended admission clause in survey-arms.md plus its one-sentence carve-out in scheduling.md, and three closing-record duty sentences; machinery admission priced by the operator resolution recorded in the answered question file (the recorded net-growth approval) and three same-repo witnessed catches, with a review date pinned three months after landing; no removed refusal, check, or field; blocking review-layer steps: none added.

## Assumptions

- assume the arming leg lands operative (not warning-only-first); basis: the answered question file's recorded net-growth approval ("the operator's live answer to this question is the recorded net-growth approval" for duty text on harness-internal surfaces) plus three witnessed true catches in three weeks, which already meet the admission protocol's promotion bar; the origin row's warning-only-first line is the pre-approval posture and is superseded by the operator resolution for this plan.
- assume the own-slot predicate is `scheduled_at` within 24 hours of observation; basis: the origin entry's "inside that fire's own slot" wording plus the existing 24-hour windows (the `rate_limited_events` derivation, the strand-recovery window) as the repository precedent.
- assume the arming marker is a free-form notes[] class, not a member on the pinned `one-shot-fire-outcome|` shape; basis: that shape's paragraphs pin its member set, and a new prefix-scoped cap class has the `carrier-liveness|` precedent end to end.
- assume dedup keys on the `(automation_id, scheduled_at)` pair carried in the marker text; basis: the keyed-note idempotency precedent in the state file field paragraphs.

Decision points requiring a grill: Arming leg operative at landing: operative landing chosen over warning-only-first; source: answered question file 2026-11-28 indefinite-carrier-work-conservation (recorded net-growth approval) plus three witnessed catches meeting the promotion bar; date 2026-12-03; affected plan section: Task 1; Own-slot bound 24h: 24-hour bound chosen over the 6-hour post-fire horizon; source: repository 24-hour window precedent; date 2026-12-03; affected plan section: Task 1; Record classes and bounds: marker and exit notes as free-form keyed classes with prefix caps, mutation attribution riding existing capped surfaces; source: review r1 F5 fold on the state file cap precedents; date 2026-12-03; affected plan section: Task 2

## Standing constraints

- Each edited file cites the incident stack in at most one line (repository skill-text anti-growth rules).
- No new state schema field; the two new note classes are free-form `notes[]` entries with prefix-scoped newest-30 retention, and the verifier plus its test take the mirrored cap change in the same tasks. Both caps' prose lives in `state-file.md`; `survey-arms.md` binds the marker class by name and does not restate the cap, so the mirrored-contract duty is satisfied inside Task 2's change.
- D-18's two-consecutive-blocked-retry rule keeps governing the armed successor's own session exits; the survey-side lineage stop below is the survey leg's own counter, read from existing records.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the arming leg fires only on a terminal failed row (executed failed or dispatch-terminal) inside its own slot, only when no keyed arming marker stands, at most one per turn, and never on an unknown, demoted, stale, or foreign row.
- simplicity: no new state schema field; the note classes reuse the free-form notes[] family with prefix caps; the gates below all pass on the touched files.
- observability: every carrier exit leaves a capped `carrier-exit|` note; every automation-record mutation names the mutating session on its own trace.

**Done when:**
- `agents/skills/maintenance/survey-arms.md` carries the arming leg with the marker dedup, slot bound, per-turn bound, lineage stop, and admission fields; `agents/skills/maintenance/scheduling.md` carries the carve-out.
- `agents/skills/maintenance/duties-core.md` carries the three closing-record duties; `agents/skills/maintenance/state-file.md` documents both caps (`carrier-exit|` and `carrier-retry-arm|`) and carries the outcome-note delivery sentence; the verifier and its test mirror both caps.
- The Validation Commands all exit 0 on the touched files, and the Task 3 delta assertions hold.

**Ship when:**
- The arming leg's review date (three months after landing) passes without a false arm; the operator retains the indefinite-operation direction.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/survey-arms.md` (Task 1)
- `agents/skills/maintenance/scheduling.md` (Task 1)
- `agents/skills/maintenance/duties-core.md` (Task 2)
- `agents/skills/maintenance/state-file.md` (Task 2)
- `scripts/scheduler_state_verify.py` (Task 2)
- `scripts/test_scheduler_state_verify.py` (Task 2)

**Tests:**
- `scripts/test_scheduler_state_verify.py` (Task 2); the plan's other verification is the Validation Commands plus the Task 3 read-back and delta assertions.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/maintenance_fire_outcomes.py`; reason: the helper already provides the record path the duties cite, and no script change is in scope.
- Any other file under `agents/skills/maintenance/` beyond the four named above; reason: the entry and the r1 reconciliation name exactly these surfaces.

## Validation Commands

```bash
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q
```

### Task 1: Arming leg in the post-fire verification arm

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/scheduling.md`

- [ ] The post-fire verification arm gains one arming leg with its input named: given a census or read-outcome member keyed `(automation_id, scheduled_at)` whose outcome is terminal failed (an executed failed row or a dispatch-terminal failed row; every ledger-visible zero-turn death records as a failed row), and whose `scheduled_at` is within the last 24 hours of the observing turn, and whose key carries no `carrier-retry-arm|` marker note, expects the turn to arm at most one bounded retry successor per turn (the oldest eligible key first; surplus eligible keys are recorded report-only in the survey output and re-evaluated next survey, never parked into an occupied slot) through the Occupied-lane chaining duty's arm shape bound by name (its one-listing coverage consult with the payload-scoped reading, its fit test at the slot through the quota probe's fire-at mode, the dead carrier's own dispatch payload re-derived from disk), or to park the keyed retry as `pending_dispatch` with its paired payload copy when a leg refuses (when the `pending_dispatch` slot is already occupied, the leg skips with the recorded occupied-slot reason and writes no marker, so the key re-evaluates next survey; `disposition=parked` is written only when a landing park record exists), with the park-path pairing rule [class: IMPLEMENTATION_REQUIRED]
- [ ] Evaluation ordering and dedup: given the census's own record writes for the same key (its keyed outcome note and correction), expects them to never suppress the arm; the keyed `carrier-retry-arm|` marker note (written by the arming decision itself, disposition armed or parked, carrying the successor's carrier id) is the only already-decided marker, and an arm that already fired for the key is recorded in the turn output and skipped [class: IMPLEMENTATION_REQUIRED]
- [ ] Generational stop: given a key whose arming marker exists and whose successor carrier's own ledger row reads failed within the successor's own slot, expects the survey to park the lineage for the operator instead of arming a second generation, with the stop recorded in the turn's `decision_reason` (the survey-side mirror of D-18's two-consecutive bound, read from the marker and the keyed outcome note, no new field) [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given an unknown, demoted, or session-store-contradicted row, or a row older than its own slot, expects the existing unknown-no-write and dispatch-neutrality bounds to hold and no arm to fire for that row [class: IMPLEMENTATION_REQUIRED]
- [ ] The arm's own admission clause is amended in place to the promoted shape: the warning-only posture stays for every row the arming predicate does not name, and the arming leg is admitted by the operator resolution with its admission fields recorded once in the arm text: the witness (the answered 2026-11-28 indefinite-carrier-work-conservation question file and the two origin rows), the expected catch frequency (every failed or zero-turn fire, witnessed three times in three weeks), the false-positive cost (one bounded extra one-shot dispatch that deconflicts at fire), and the review date (three months after landing) [class: IMPLEMENTATION_REQUIRED]
- [ ] scheduling.md's no-outcome-inputs sentence gains the one-sentence carve-out naming the arming leg, byte-intact otherwise [class: IMPLEMENTATION_REQUIRED]
- [ ] The incident stack is cited in at most one line in each edited file [class: REPOSITORY_TEST]
- [ ] Run → expect GREEN: `python3 scripts/skill_text_budget.py --check` and `bash scripts/check-no-em-dash.sh touched` exit 0 [class: REPOSITORY_TEST]
- [ ] Commit: `feat: arm blocked-retry successor on detected dead fire in own slot`

### Task 2: Closing-record duties in the duties core

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/duties-core.md`
- `agents/skills/maintenance/state-file.md`
- `scripts/scheduler_state_verify.py`
- `scripts/test_scheduler_state_verify.py`

- [ ] Outcome-note duty: given any carrier session reaching its closing report (scheduler turn, dispatched child, in-session run, every exit class included, empty-queue, stand-down, and quota pause not excluded), expects the report to append one `carrier-exit|` note recording the exit as landed (with the recorded tip or product) or no-op (with the reason), through one targeted notes[] edit under the scheduler_state_write_lock with the drift-retry discipline (never through the fire-outcome helper, whose vocabulary is terminal-only), pruned newest-30 by prefix; the duty's delivery is dual: the duty sentence lands in `duties-core.md` for the dispatched child (the only class its home reaches, through the three child blueprints), and `state-file.md` gains the delivery sentence beside the note class binding the same duty to the scheduler turn and the in-session run through the notes writer-mode module every state-writing session consults [class: IMPLEMENTATION_REQUIRED]
- [ ] Ledger-derived attribution duty: given any durable record a session writes about a carrier (a state note, a memory entry, a correction record), expects the automation id and fire time in that record to come from the fire ledger row or the state file's recorded children[] entry, never from session context [class: IMPLEMENTATION_REQUIRED]
- [ ] Mutation-attribution duty: given a session mutating an automation record (create, update, delete, pause, re-enable, or reschedule), expects an attribution note naming the mutating session to ride the mutation's own existing durable trace (a children[] entry's additive note member for entry-recorded mutations, the turn's decision_reason for turn-side mutations), never a new record class [class: IMPLEMENTATION_REQUIRED]
- [ ] Both new note classes' caps are mirrored in the same change: state-file.md documents both prefix-scoped newest-30 retentions (the `carrier-exit|` note class and the `carrier-retry-arm|` arming marker class beside it), `scripts/scheduler_state_verify.py` gains the `carrier-exit|` prefix constant and cap check plus a `CARRIER_RETRY_ARM_PREFIX` constant and cap check beside `CARRIER_LIVENESS_PREFIX`/`CARRIER_LIVENESS_KEEP_CAP`, and `scripts/test_scheduler_state_verify.py` gains the matching assertions for both (the `test_carrier_liveness_over_cap_exit_1`/`test_notes_total_over_30_subset_within_cap_exit_0` precedent) [class: IMPLEMENTATION_REQUIRED]
- [ ] The incident stack is cited in at most one line in each edited file [class: REPOSITORY_TEST]
- [ ] Run → expect GREEN: the Validation Commands exit 0 [class: REPOSITORY_TEST]
- [ ] Commit: `feat: make carrier closing records obligatory, capped, and ledger-attributed`

### Task 3: Gate sweep, read-back, and delta assertions

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- none (verification only)

- [ ] All four Validation Commands exit 0 from the repository root [class: REPOSITORY_TEST]
- [ ] Read-back with pinned tokens: `carrier-retry-arm|`, `carrier-exit|`, `last 24 hours`, `three months after landing`, and `indefinite-carrier-work-conservation` each resolve by search in the files that pin them [class: REPOSITORY_TEST]
- [ ] Incident-citation count: each of the four edited skill files cites the incident stack exactly once [class: REPOSITORY_TEST]
- [ ] Sentence delta: `check_sentence_length.py` over-25 counts on survey-arms.md and duties-core.md are at or below the recorded base at this plan's branch point (110 and 13) [class: REPOSITORY_TEST]
