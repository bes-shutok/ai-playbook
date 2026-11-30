# Plan: Reconcile Stale Target-Linked Carrier Records

Backlog origin: docs/history/backlog/2026-11-24-carrier-fire-failure-silent-gap.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/survey-arms.md, scripts/maintenance_fire_outcomes.py, scripts/test_maintenance_fire_outcomes.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-29-carrier-fire-silent-gap-reconciliation-arm.md
Plan review record: .ai-playbook/reviews/2026-11-30-plan-review-carrier-fire-failure-silent-gap-r*.md
Execution budget: 2h total, largest task 2h
Executed: yes (92ed0b8b2)

## Terms

- **Liveness record:** A memory-index line saying a carrier is armed, paused, or in flight.
- **Fire ledger:** The task-index `automation_runs` rows read by `maintenance_fire_outcomes.py`.
- **Keyed correction:** The existing `fire-outcome-correction|` entry keyed by `automation_id` and `scheduled_at`.
- **Plan root:** The plans directory and its `completed/`, `deferred/`, and `rejected/` subdirectories.
- **Resolved plans directory:** The `plans_dir` value from project facts, resolved against the workspace root and passed explicitly to the census as `plans_root`; no process-relative fallback is used.
- **Retained workspace events:** All `automation_runs` rows still present for the workspace. Candidate lookup reads this retained set independently of the ordinary census's default 24-hour membership window.
- **Dropped disposition:** The existing `outcome=dropped` note and keyed correction, written only when all four one-shot bounds pass.
- **Writer command:** The existing `append-correction` CLI operation, which remains the entry point and gains a bounded dropped branch.
- **Resume carrier:** The exact automation ID and scheduled time named by a paused liveness record.

## Why

The 2026-11-23 failures and 2026-11-29 examples show memory-index liveness records still claiming coverage after the carrier fired or its target plan was archived. The current census starts with `automation_runs`; its terminal correction writer already handles exact, unique outcomes, but memory-only or unkeyed liveness records never become candidates. Extending the census to the memory index and plan root fixes the gap. The existing `append-correction` command keeps its terminal path and gains a bounded dropped branch using the already-approved note and correction shapes.

## Gist & Examples

TLDR: Reconcile stale carrier liveness in the existing census, so later turns stop citing dead coverage.

**Before (today):** A survey sees an `IN FLIGHT` or `PAUSED` memory-index line for a plan that has moved to `completed/`. The census enumerates task-index run rows, so an unkeyed liveness line may never reach the correction writer; later turns continue to read it as live.

**After (this plan):** The same census recognizes the supported armed, paused, and in-flight line shapes. The survey passes its resolved `plans_dir` as `--plans-root`; candidate lookup resolves exact keys or searches all retained workspace events, independently of the ordinary 24-hour census window. When the carrier and scheduled time resolve uniquely, and the plan or resume evidence proves the record stale, the survey uses the existing terminal writers or the existing `append-correction` command's bounded dropped branch, passing resolved `--index` and `--state` paths. The census stays read-only. A repeat survey suppresses that exact stale wording while leaving the original memory line intact.

**Edge cases:** A missing timestamp can use exactly one matching row among all retained workspace events for that automation id, independent of the ordinary 24-hour census window; zero, multiple, unavailable, or aged-out matches stay unknown. An open target plan alone stays unknown, but a paused record's exact named resume carrier at a terminal event independently proves that carrier stale, even while the target plan remains open. A queued, running, missing, or ambiguous resume event stays unknown. The dropped branch applies only to an explicitly recognized armed one-shot memory-index record when its four existing bounds pass; paused and in-flight records with a missing event stay unknown. Deferred/rejected targets alone are insufficient stale evidence. A recurring event is eligible only when the record names one target plan and one exact event; the standing maintenance parent is never suppressed because one recurrence fired.

## Outcome

Each survey can reconcile uniquely identified stale target-linked liveness records without changing dispatch decisions.

- Stale lines with a corroborated terminal event receive the existing exact-key correction; an exact terminal event for a named resume carrier is sufficient even if its target remains an open plan.
- Eligible missing-event one-shots from explicit armed memory-index records use the bounded dropped branch of the existing `append-correction` command, with the existing note and correction shapes.
- Ambiguous, active, absent-evidence, or unavailable cases remain visible as unknown and cause no correction.

Gate delta: Adds one bounded, report-only memory-index candidate scan inside the existing census, priced by the witnessed failures and the answered approval `docs/history/questions/2026-11-29-carrier-fire-silent-gap-reconciliation-arm.md`; adds no refusal class, hard gate, dispatch condition, schema field, recurring task, or duty sentence. The existing `append-correction` command dispatches eligible dropped records to the bounded writer, so no new command is added; no current blocker is removed. The existing plan review panel remains the only blocking review layer. Multiple stale records are documented in the 2026-11-23 and 2026-11-29 snapshots; the origin's 37 fleet-wide `turn.failed` events are context, not a carrier-failure rate. False-positive cost is hiding live coverage; exact event identity, target-plan evidence, terminal/session-store checks, and fail-closed unknown handling bound it. Keep the extension warning-only through 2026-12-05; any promotion requires a true catch from this extension and a separate review.

## Assumptions

- assume the defect is census candidate discovery, not inability to append a unique terminal correction; basis: `census_members` enumerates ledger rows while `append_correction` already accepts an exact unique terminal key (`scripts/maintenance_fire_outcomes.py`).
- assume only a target under `completed/` or absent from all plan-root locations proves target completion/absence; an open target alone remains live, but an exact terminal event for the resume carrier explicitly named by a paused record independently proves that carrier stale; `deferred/` or `rejected/` alone is insufficient; basis: the answered option names archived/absent targets or a long-fired resume carrier as separate evidence.
- assume a missing scheduled time may be derived only from exactly one matching row among all retained workspace events for that automation id, independently of the ordinary 24-hour census window; multiple or zero matches remain unknown; basis: the correction writer requires an exact numeric key and refuses ambiguity.
- assume an absent event never becomes a fabricated `succeeded` or `failed` outcome; Task 1 wires the existing `append-correction` CLI to a dropped-specific helper only for an explicitly recognized armed one-shot memory-index record, when the read returns adapter `missing-event` and the caller supplies `--state`. The helper verifies a one-shot whose fire time has passed, a present/readable task-index store, and fire time within the retained horizon; it writes the existing note and correction shapes under their current key, conflict, append-first, and retry rules. A paused record, including its named resume carrier, or an in-flight record with a missing event stays unknown. The census stays read-only and the general terminal-only writers stay unchanged. Basis: the completed 2026-11-22 dropped-carrier plan and current survey arm.
- assume a recurring event is eligible only for a unique target-bearing event key with stale plan evidence; the standing recurring maintenance parent without a target plan remains untouched; basis: one recurring fire does not end future coverage.
- assume the 2026-11-25 conditional fire-outcome redesign trigger remains unchanged; this plan promotes an existing backlog row and files no new defect/backlog row, so it does not by itself satisfy the trigger's new-row condition.
- Root-cause check: Seen 16 across the plan surfaces (excluding the origin); Why chain: stale record (symptom) → memory-index candidates never enter the run-driven census (mechanism) → no reconciliation connects target-bearing records to their fire/plan evidence (cause); Fix level cause; self-made machinery is being extended under the answered question; delete option rejected because removing liveness records would erase valid active-carrier evidence.

Decision points requiring a grill: Option 1 approved as `Q1 -1` in `docs/history/questions/2026-11-29-carrier-fire-silent-gap-reconciliation-arm.md` on 2026-11-29; extend the existing survey census over target-bearing memory-index records and reuse the keyed correction shape; affected sections: Gist, Outcome, Task 1. Unmatched and ambiguous evidence remains unknown/no-write.

## Standing constraints

- Keep the task-index and session-store reads read-only; do not persist raw provider messages or payloads.
- Preserve append-first correction idempotency, exact-key conflicts, immutable original memory lines, and the current `unknown` no-write default.
- The survey-text edit replaces the existing census-duty wording and must be byte-neutral or shorter; add no new duty sentence or dispatch gate.
- The answered question file is the machinery admission witness. Expected catch frequency, false-positive cost, warning-only period, and promotion criterion are stated in `Outcome`; no promotion is part of this plan.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: exact event identity, plan-root classification, and terminal/session-store corroboration produce only the expected keyed correction.
- Safety: active/open targets without an exact terminal event for a named resume carrier, deferred/rejected-only targets, recurring parent records, ambiguous matches, unavailable sources or plans root, paused/in-flight missing-event candidates, and missing-event cases outside the existing dropped bounds produce no correction or suppression; the existing `append-correction` CLI with a state path is the only dropped write entry point.
- Observability: unresolved liveness candidates remain visible in the census's existing unknown/report-only output.
- Maintainability: reuse the existing census, correction writer, dropped-carrier rule, and memory-entry shape without a new command or persistent field.

**Done when:**
- Focused fire-outcome tests cover terminal reconciliation, eligible dropped writes, repeat-survey suppression, unknown/no-write, ambiguity, and idempotency.
- The existing survey census duty describes the new candidate source without a positive byte delta.
- `plan_readiness.py` passes on the final plan bytes.

**Ship when:** No external or deployment condition; all work is local to this repository.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope:

**Production code:**
- `scripts/maintenance_fire_outcomes.py` (Task 1)
- `agents/skills/maintenance/survey-arms.md` (Task 1)

**Tests:**
- `scripts/test_maintenance_fire_outcomes.py` (Task 1)

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/state-file.md`; reason: the existing dropped note and correction shapes already cover the required record vocabulary.
- `agents/skills/maintenance/zcode-primitive-verification.md`; reason: the ledger schema and exact-key `read_fire_outcome` operation do not change.
- `docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md`; reason: the conditional new-defect-row trigger is unchanged and not activated by this plan.

**Plan-related extension:** implementation and review may change files not listed above when the finding implements a task, fixes a plan regression, or closes wiring implied by an explicit must-fix change. Drop weakly related findings with a one-line reason.

## Validation Commands

```bash
bash scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py -q
bash -o pipefail -c 'test "$(git show HEAD:agents/skills/maintenance/survey-arms.md | wc -c)" -ge "$(wc -c < agents/skills/maintenance/survey-arms.md)"'
bash scripts/py_guard.sh python3 scripts/plan_readiness.py docs/history/plans/2026-11-30-carrier-fire-failure-silent-gap.md
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

Validation preamble (authoring-time record, 2026-11-30; these checks passed against the revised plan bytes before r2 began):
- Em-dash added-lines scan against branch point `a975f84f237d97958ff60e0a88cddee5b77fa621`: exit 0.
- Public-hygiene scan: `OUTCOME: pass`.
- Plan pre-round readiness: `OUTCOME: pass`.
- Skill-text budget check: `OUTCOME: pass`, 0 blocking cap breaches and 2 advisory ratchet rows.
- Focused pytest was not run during plan authoring; Task 1 runs it after adding the RED fixtures.
- Full plan readiness remains the post-review delivery gate.

### Task 1: Reconcile target-linked liveness through the existing census

Context surface: Terms, this task, and Standing constraints.

Files:
- `scripts/maintenance_fire_outcomes.py`
- `scripts/test_maintenance_fire_outcomes.py`
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors:
- `census_members`, the `append-correction` CLI handler, `record_dropped_disposition`, and `append_correction` in `scripts/maintenance_fire_outcomes.py`
- the census-duty sentence in `agents/skills/maintenance/survey-arms.md`

- [x] Add RED fixtures for armed, paused, and in-flight memory-index records with an archived/absent target or a named resume carrier; given one exact terminal ledger event, expect one existing keyed correction candidate and the current session-store corroboration. [class: REPOSITORY_TEST]
- [x] Add a RED fixture for an unkeyed record with one matching retained workspace event older than the ordinary 24-hour census window; given multiple or no matching retained events, expect unknown and no writes. [class: REPOSITORY_TEST]
- [x] Add a RED CLI fixture for the existing `append-correction` command with both `--index` and `--state`; pin the module clock in the fixture; given an explicit armed memory-index record, `missing-event`, a one-shot whose fire time has passed, a present/readable task-index store, and a fire time within the retained horizon, expect the existing `outcome=dropped` note and keyed correction; given a paused record (including its named resume carrier), an in-flight record, a future fire time, any failed bound, a recurring carrier, or an aged-out event, expect unknown/no-write. [class: REPOSITORY_TEST]
- [x] Add RED witnesses for a non-default resolved plans directory and an absent `--plans-root` argument or unreadable directory; the census must classify unresolved memory-index candidates as unknown and leave state and index bytes unchanged. [class: REPOSITORY_TEST]
- [x] Add RED fixtures for an open target without terminal resume evidence, deferred-only and rejected-only targets, a standing recurring parent, a conflicting correction, unavailable ledger/index/plan/session-store evidence, and named resume carriers whose events are queued, running, or ambiguous; expect unknown and no state or index writes where stale evidence is absent or unresolved. Also pair an open target with an exact terminal event for its explicitly named resume carrier and expect one correction. [class: REPOSITORY_TEST]
- [x] Extend the successful candidate-scan fixture to pass a valid non-default `plans_root`, assert the candidate, and prove census remains read-only by comparing state/index bytes and SQLite sidecars before and after. [class: REPOSITORY_TEST]
- [x] Add repeat-survey recovery RED fixtures for terminal and dropped candidates; given a dropped note still pending after an interrupted append or an identical correction with a pending note, repeat the existing command and expect one exact correction, `correction=done`, and the original memory line unchanged; conflicting bodies remain unknown/no-write. [class: REPOSITORY_TEST]
- [x] Implement exact, anchored recognition of supported armed/paused/in-flight record shapes using only the explicit index path and explicit resolved `plans_root`; map each to one automation id and an explicit timestamp or exactly one ledger event. For memory-index candidates, resolve explicit timestamps by exact key and resolve keyless records against all retained rows for the candidate automation id in the workspace, independently of the ordinary 24-hour census window; preserve unknown/no-write for zero, multiple, unavailable, and aged-out evidence. Do not parse arbitrary record prose or raw provider payloads. [class: IMPLEMENTATION_REQUIRED]
- [x] Add an optional `plans_root` input to `census_members` and `--plans-root` to the existing `census` CLI; the survey passes the `plans_dir` value resolved from project facts. If the path is absent or unreadable, keep memory-index candidates unknown/no-write without guessing a default. Add resolved liveness candidates to the existing census member collection without adding a persistent field or a new command; retain the existing member fields, use the existing unknown class when a key or evidence is unresolved, and never pass an unresolved candidate to a writer. [class: IMPLEMENTATION_REQUIRED]
- [x] For terminal matches, reuse the existing terminal-only note and append-correction writers. For an exact missing-event one-shot sourced from one explicitly recognized armed memory-index record in the supplied `--index`, add an optional `--state` input to the existing `append-correction` CLI and route its `missing-event` branch through a bounded internal `record_dropped_disposition` path. The helper verifies that exact source shape and key is unique, the one-shot fire time has passed, the task-index store is present/readable, the adapter reports `missing-event`, and the fire time is within the retained horizon before writing the existing dropped note and keyed correction; paused, in-flight, missing-source, or ambiguous-source candidates remain unknown/no-write. Keep `record_outcome_note` and `append_correction` terminal-only, preserve append-first and idempotent retry behavior, and route future-fire, recurring, or aged-out cases to unknown/no-write. [class: IMPLEMENTATION_REQUIRED]
- [x] Amend the existing survey census-duty sentence in place: run the existing census with resolved `--plans-root`, `--state`, and `--index` paths; terminal members continue through `record-outcome` and `append-correction`; only an eligible missing-event member sourced from an explicit armed one-shot record invokes that same `append-correction` command with resolved `--index` and `--state` paths so the handler reaches `record_dropped_disposition`. Keep census report-only, preserve unknown-no-write and dispatch neutrality, pay for the added argument within the existing sentence, add no duty sentence, cite the incident once, and keep the file byte-neutral or shorter. [class: IMPLEMENTATION_REQUIRED]
- [x] Run `bash scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py -q`; expect RED before implementation and GREEN after, including proof that repeat scans, ambiguous candidates, and unavailable session-store evidence write nothing. [class: REPOSITORY_TEST]
- [x] Run `bash -o pipefail -c 'test "$(git show HEAD:agents/skills/maintenance/survey-arms.md | wc -c)" -ge "$(wc -c < agents/skills/maintenance/survey-arms.md)"'` before the task commit, while `HEAD` still identifies the task branch base; expect current `survey-arms.md` bytes to be no greater than the base bytes. [class: REPOSITORY_TEST]
- [x] Run `bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`; expect no blocking skill-text cap breach. [class: REPOSITORY_TEST]
- [x] Run `bash scripts/py_guard.sh python3 scripts/plan_readiness.py docs/history/plans/2026-11-30-carrier-fire-failure-silent-gap.md` after the reviewed plan and execution record are final; expect the plan readiness gate to pass. [class: REPOSITORY_TEST]
- [x] Commit: `feat: reconcile stale carrier liveness in census` [class: IMPLEMENTATION_REQUIRED]
