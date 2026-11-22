# Plan: dropped verdict for silent one-shot carrier loss

Backlog origin: docs/history/backlog/2026-11-22-oneshot-automation-silent-pre-fire-drop.md
Driving force: automation
Plan review record: the review series .ai-playbook/reviews/2026-11-22-plan-review-oneshot-automation-silent-pre-fire-drop-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (landing d6c0629c4)

## Terms

- dropped carrier: an armed one-shot automation whose fire time has passed with no retained run row in the fire ledger, the store present and readable, and the fire time within the ledger's retention horizon.
- fire ledger: the host task-index store's `automation_runs` table documented in `agents/skills/maintenance/zcode-primitive-verification.md` (Task-index fire ledger); read-only.
- retention horizon: the workspace's oldest retained run row's `scheduled_at`; a fire time at or after it is within retention, older is beyond retention.
- absent-row signature: a read outcome of `unknown` with the adapter's `missing-event` reason (the absent run row) at the exact `(automation_id, scheduled_at)` key; note-side `error=` values are member coinages and never adapter reason tokens.
- one-shot-fire-outcome note: the durable post-fire record in the state file's `notes[]` array; shape owned by the state-file field paragraph.
- armed memory line: the persistent memory-index record an arming session writes for a scheduled carrier, reading "scheduled not executed" until a keyed correction supersedes it.
- fire-outcome-correction entry: the keyed append-first memory entry (`supersedes=<automation_id>@<scheduled_at>`) the post-fire arm writes beside the preserved armed line.
- twin carriers: two or more one-shot automations armed for the same payload and slot by different sessions under the standing no-duplicate-lookup rule.
- census: the survey turn's bulk post-fire verification read (`scripts/maintenance_fire_outcomes.py census`).
- workspace key: the resolved repository root the fire ledger scopes rows by.
- post-fire verification arm: the survey turn's warning-only outcome-verification arm (`agents/skills/maintenance/survey-arms.md`, Step 1); it owns the dropped disposition and every unknown-class write decision.
- unknown-no-write default: an unknown-class read writes no state note and no memory correction; owned by the post-fire verification arm.
- dispatch-terminal row: a run row with terminal `dispatch_status` of `failed_to_dispatch` or `skipped`.
- executed row: a run row with terminal `outcome` of `succeeded` or `failed`.
- demoted terminal row: a terminal run row whose outcome the session-store cross-check demotes to unknown (the post-fire arm's demotion reasons).

## Why

Four one-shot carriers in one 2026-11-21 arming burst were deleted host-side before their slots with no run row, no lingered record, and no error, so schedule bookkeeping cannot distinguish fired, refused, and silently dropped, and sessions re-derive the forensics by hand. The post-fire verification arm already owns outcome notes and keyed memory corrections, but its unknown class writes nothing for exactly these carriers because their rows are absent.

## Gist & Examples

TLDR: The post-fire verification arm records an explicit `dropped` verdict for armed one-shot carriers whose slot passed with an absent run row inside the ledger's retention horizon, and the later-armed twin's records name the earlier twin's id, so bookkeeping distinguishes fired, refused, and dropped without manual forensics; driving force automation.

Before: carrier automation-15b4a576 (02:00 slot, 2026-11-22) vanished pre-fire; its armed memory line reads "scheduled not executed" indefinitely; the census's unknown class writes nothing for its absent row; reconstructing the loss took three manual investigation passes.
After: a survey past the slot records `outcome=dropped` through the existing note shape plus the keyed memory correction, the armed line's pending wording is suppressed by the existing read-side rule, and the later twin's records name the earlier twin so a dropped twin still leaves a live witness pointer.

Example dropped note (same members, same retention, same correction lifecycle as every existing note):

```
one-shot-fire-outcome|automation_id=<id>|scheduled_at=<epoch ms>|outcome=dropped|session_id=unknown|error=absent-row/within-retention|retryable=unknown|correction=pending
```

Edge cases: a store that is missing or unreadable, a fire time older than the oldest retained row (aged out), multiple rows at one key, a running or nonterminal row, and a demoted terminal row all keep the existing unknown-no-write default; recurring carriers stay outside the dropped class; dispatch-terminal rows keep their existing compound error forms, so `dropped` never conflates with a failed dispatch.

## Outcome

Schedule bookkeeping tells fired, refused-at-dispatch, and silently dropped apart from persisted records alone.

- A vanished carrier leaves an explicit dropped note and a keyed memory correction instead of a permanently pending armed line.
- Twin-slot arming leaves a one-directional witness pointer (the later dispatch's own records name the observed twin), so one twin's silent drop still names a live record.
- Every class the bounds do not pin down keeps the existing unknown-no-write default; no dispatch, retry, gate, or pre-fire lookup is added, and the fire path's no-outcome-inputs design stays byte-intact.

Gate delta: added, all record-only beside existing warning-only machinery: one warning-only record class (`outcome=dropped` extending the existing note vocabulary), one candidate leg in the post-fire arm, one arming bookkeeping duty (twin witness pointer in the dispatching session's own records), one fire-path bookkeeping sentence. Priced here as the durable admission record: incident docs/history/backlog/2026-11-22-oneshot-automation-silent-pre-fire-drop.md (four vanished carriers in one burst, zero trace); expected catch: every silently dropped carrier, previously indistinguishable from not-yet-verified; false-positive cost: a run row aged out of ledger retention misread as dropped, bounded by the retention-horizon arm; sunset and review: the arm's existing 2026-12-05 review date (the admission line on the post-fire verification arm). Removed: none; the unknown-no-write default survives for every unbounded class.

Follow-up disposition rule: the upstream host-side tombstone ask stays operator-owned and outside this plan; if the host later tombstones dropped carriers, a future backlog row re-derives the dropped class against that evidence (routed through receiving-review Backlog capture, never absorbed here); no other follow-up leads are anticipated.

## Assumptions

- assume the dropped verdict extends the existing `one-shot-fire-outcome` note vocabulary (`outcome=<succeeded|failed|dropped>`) rather than introducing a new record family; basis: the state-file field paragraph owns the note shape and forbids a `type` member, and the keyed memory-correction leg already handles "either outcome" (`agents/skills/maintenance/state-file.md`).
- assume the retention horizon is the per-workspace oldest retained run row's `scheduled_at`, re-derived from the live store at each survey (observed 2026-09-01 02:00 UTC, epoch 1788228000000, 1030 rows for this workspace at the 2026-11-22 pinning probe), not a fixed day count; the observed numbers are pinning evidence of the derivation's shape, never the operative bound; basis: live read-only ledger probe 2026-11-22; a fixed constant misclassifies within-store rows as the store's retention drifts, which is the false-positive class the machinery admission names.
- assume the twin-recording duty lands in the scheduling module's dispatch-record bullet as one-directional recording (the dispatching session's own records name any observed twin id), not the origin's mutual wording and not the recurring recipe; basis: twins arm sequentially in different sessions, so the earlier carrier's records predate the later twin's id, armed lines are immutable under the landed suppression contract (`agents/skills/maintenance/state-file.md`, `agents/skills/maintenance/survey-arms.md`), `agents/skills/maintenance/scheduling.md` owns child dispatch bookkeeping, and a vanished carrier's own persistent armed line already gives the candidate derivation its witness in the reverse configuration.
- assume no script change: the adapter's ledger-read unknown reasons (`missing-event`, `ambiguous`, `nonterminal`, `missing-database`, `missing-table`, `missing-columns`, `db-error`, with the session-store demotion reasons `session-store-contradiction`, `session-store-unavailable`, `session-store-missing-session`, `session-store-reuse-ambiguous` covered by the same no-write default) plus one direct read-only `MIN(scheduled_at)` horizons query at the documented locator give the arm everything the disposition needs, the horizons query being a stated exception beside the adapter-owned outcome reads; basis: `scripts/maintenance_fire_outcomes.py` unknown-reason vocabulary (its CLI exposes no horizon operation) and the Task-index fire ledger module.
- assume the upstream host-side tombstone fix stays operator-owned and outside plan scope; basis: the origin row's Suggested correction splits the legs that way.
- assume the AGENTS.md Scheduling-asks surface is owned by the year-roll sibling entry and is not touched here; basis: `docs/history/prompts/plan/2026-11-22-pinned-past-time-cron-silent-year-roll.md` scope arms (adjacent entry, no shared file seam with this plan).

Decision points requiring a grill: dropped-verdict record shape: extend the existing note vocabulary with `outcome=dropped`, the best-supported in-scope option under the maintenance standing authorization, a compound `failed` token rejected because the origin's Expected demands the fired/refused/dropped distinction (receipt: 2026-11-22, Task 1); retention-horizon bound: per-workspace oldest-retained-row rule re-derived per survey from the live store (receipt: maintenance standing authorization, 2026-11-22, Task 2); arming-duty home: scheduling.md dispatch-record bullet (receipt: maintenance standing authorization, 2026-11-22, Task 3); twin-recording direction: one-directional later-names-earlier recording replacing the origin's mutual wording, forced by the landed armed-line immutability invariant (receipt: maintenance standing authorization, 2026-11-22, Task 3).

## Standing constraints

- Every added write stays warning-only record-keeping: no dispatch, retry, gate, pre-fire lookup, or scheduling input changes; the fire path carries no outcome inputs (`agents/skills/maintenance/scheduling.md`).
- Operative skill text cites the incident in at most one line; the dossier narrative lives in the origin row (repository anti-growth rules).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the three-way distinction (executed row, dispatch-terminal row, dropped absent-row record) is observable in the note vocabulary and the arm's disposition text; every unbounded class keeps unknown-no-write.
- simplicity: text-only change; no script, gate, validator, or store-schema addition; each operative addition cites the incident in at most one line.
- maintainability: the dropped disposition reads as one bounded exception beside the existing unknown arm, reusing the existing note shape, retention bound, and correction machinery unchanged.

**Done when:**
- `agents/skills/maintenance/state-file.md` documents `outcome=dropped` with its member conventions inside the existing `one-shot-fire-outcome|` paragraph.
- `agents/skills/maintenance/survey-arms.md` post-fire arm carries the dropped-carrier disposition with all four bounds and the unknown-no-write default intact.
- `agents/skills/maintenance/scheduling.md` fire-path bullet states the clear-only-through rule and its dispatch-record bullet carries the twin witness-pointer duty in the dispatching session's own records.
- `bash scripts/check-no-em-dash.sh added-lines --base main`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/check-instruction-size.sh` all exit 0.

**Ship when:**
- none stated (repository-internal skill text; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/state-file.md` (Task 1)
- `agents/skills/maintenance/survey-arms.md` (Task 2)
- `agents/skills/maintenance/scheduling.md` (Task 3)

**Tests:**
- `scripts/test_maintenance_fire_outcomes.py` (review-only); the adapter is untouched by this plan, and the suite must keep passing unchanged

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. The changed surfaces are themselves the operative documentation; no separate docs task exists. A doc-closure finding names the module it lands in and stays within the three explicit must-fix files.

**Out of scope; reject unless plan-related:**
- `scripts/maintenance_fire_outcomes.py`; the adapter needs no change (named unknown reasons already expose the absent-row case, per Assumptions)
- `AGENTS.md` Scheduling-asks section; owned by the year-roll sibling entry
- the host automation store and its retained-task cleanup; operator-owned upstream leg

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
bash scripts/check-instruction-size.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py -q
python3 scripts/plan_readiness.py docs/history/plans/2026-11-22-oneshot-automation-silent-pre-fire-drop.md
```

### Task 1: dropped verdict in the fire-outcome note vocabulary

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/state-file.md`

Primary class anchors:
- the `one-shot-fire-outcome|` notes-records field paragraph in `agents/skills/maintenance/state-file.md`

- [ ] The note vocabulary gains `outcome=dropped` for the absent-row class: given the existing note shape, expects `dropped` to be a valid outcome member written with `session_id=unknown`, `error=absent-row/within-retention` (a note-side member value, distinct from the adapter's read-side `missing-event` reason token), and `retryable=unknown`, riding the existing correction lifecycle (`pending` until the keyed memory correction confirms, `ambiguous` on a conflicting entry) [class: IMPLEMENTATION_REQUIRED]
- [ ] The paragraph states the three-way distinction (an executed row, a dispatch-terminal row, a dropped absent-row record) so a dropped note never reuses the dispatch-terminal compound error forms [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a second outcome write at an existing `(automation_id, scheduled_at)` key, expects the paragraph's conflicting-data unknown-no-write rule to stay stated and unchanged, and expects the note-shape paragraph to carry no survey-arm class enumeration (the five-class default stays owned by the post-fire verification arm, Task 2's witness) [class: IMPLEMENTATION_REQUIRED]
- [ ] Retention (newest 30 by `scheduled_at`), idempotency by `(automation_id, scheduled_at)`, and the no-`type`-member rule stay unchanged for dropped notes [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: dropped verdict in the fire-outcome note vocabulary` [class: IMPLEMENTATION_REQUIRED]

### Task 2: dropped-carrier disposition in the post-fire verification arm

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors:
- the Post-fire verification arm in `agents/skills/maintenance/survey-arms.md` (Step 1)

- [ ] Candidate derivation: given the survey's own armed-record reads (memory-index armed lines and pending state `children[]` entries whose fire times have passed), expects the arm to derive per-candidate dropped checks for one-shot carriers, with no new automation primitive and no pre-fire lookup [class: IMPLEMENTATION_REQUIRED]
- [ ] Dropped disposition: given an armed one-shot past its fire time, a store present and readable, a read outcome reporting the adapter's `missing-event` unknown reason, and a fire time at or after the workspace's oldest retained run row's `scheduled_at`, expects exactly one dropped note write through the existing note shape plus the keyed `fire-outcome-correction|` memory entry, the incident cited in at most one line [class: IMPLEMENTATION_REQUIRED]
- [ ] Retention-horizon derivation: given the documented read-only ledger schema and locator, expects the arm to derive the operative horizon at each survey with one direct read-only `MIN(scheduled_at)` query over the workspace's run rows (a horizons-only exception beside the adapter-owned outcome reads; the adapter gains no operation), so a fire time below that bound is beyond retention; the plan's observed numbers are pinning evidence of the shape, never the operative bound [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a fire time older than the oldest retained row (aged out), a store problem (`missing-database`, `missing-table`, `missing-columns`, `db-error`), or any other unknown reason (`ambiguous`, `nonterminal`), expects the existing unknown-no-write default with no state note and no memory correction [class: IMPLEMENTATION_REQUIRED]
- [ ] The census duty, its zero-trace unwired report, the read-side suppression rule, and the re-derivation clause stay byte-intact, and dropped records ride the existing correction, suppression, and re-derivation machinery unchanged [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: dropped-carrier disposition in the post-fire verification arm` [class: IMPLEMENTATION_REQUIRED]

### Task 3: fire-path clear rule and twin-id recording

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/scheduling.md`

Primary class anchors:
- the fire-path bullet ("The fire path carries no outcome inputs") in `agents/skills/maintenance/scheduling.md`
- the dispatch-record bullet ("Record the child's automation id, kind, target, and fire time in the state file") in `agents/skills/maintenance/scheduling.md`

- [ ] The fire-path bullet states that an armed scheduled-not-executed record's pending wording stops being operative only through an observed fire correction or an explicit dropped record, never by elapsed time, the clearing being read-side suppression with the armed line itself immutable, and the no-outcome-inputs design otherwise byte-intact [class: IMPLEMENTATION_REQUIRED]
- [ ] Twin witness pointer: given a dispatch that observes an overlapping armed carrier for the same payload through the existing window-distribution armed-fire listing read (record-only, never a gate and never a new lookup), expects the dispatch-record bullet to require the dispatching session's own records (its state `children[]` entry, and its armed memory record when it maintains one) to name the observed twin's automation id, with earlier carriers' records left immutable [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given the witnessed configuration (the later-armed twin survives and fires while the earlier-armed twin was silently dropped), expects the surviving twin's own records to name the vanished twin's id, so the dropped verdict on the sibling stays discoverable from a live record; the reverse configuration is covered by the vanished twin's own persistent armed line, which the candidate derivation reads [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: fire-path clear rule and twin-id recording` [class: IMPLEMENTATION_REQUIRED]
