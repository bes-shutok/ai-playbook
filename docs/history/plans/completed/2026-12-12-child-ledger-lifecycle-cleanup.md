# Plan: Child Ledger Lifecycle Cleanup

Backlog origin: `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`
Driving force: simplicity
Surface: `agents/skills/maintenance/`, `scripts/maintenance_fire_outcomes.py`, `scripts/scheduler_state_verify.py`, `scripts/OUTCOME_CONTRACT.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-12-12-bounded-preterminal-refusal-policy.md`
Cause evidence: `agents/skills/maintenance/state-file.md:22`, `scripts/maintenance_fire_outcomes.py:1875`, `scripts/scheduler_state_verify.py:161`
Plan review record: `.ai-playbook/reviews/2026-12-12-plan-review-child-ledger-lifecycle-cleanup-r*.md`
Execution budget: 3.5h total, largest task 1h
Executed: yes (cc2700ac6b2878775f6f589acd29c36e9ba5caa7)

## Terms

- **Child ledger:** the scheduler state's `children[]` rows for child runs and creation permits.
- **Creation permit:** a row reserving one target while a worker is being created.
- **Child outcome value:** the `children[]` field uses the existing enum `pending`, `progress`, `in_progress`, or `failed`; refusal classification such as `deferred` belongs in `outcome_reason`, not `outcome`.
- **Terminal task-index event:** a matching task-index record with terminal run status establishes that the child run has ended. A failed-outcome row written before that event is run-unresolved.
- **Terminal-run row:** a child row whose matching terminal task-index event has been observed.
- **Retry lineage:** fire-time evidence that lets the retry reader identify and bound a retry of a failed scheduled child.
- **Released row:** an outcome-set row that no remaining lane, liveness, outcome, permit, or retry reader needs; a run-unresolved row is never released until its event is observed or a named reader proves it has no event dependency.
- **Liveness reader:** a maintenance check that uses a child row to decide whether work still occupies a lane or needs follow-up.
- **Retry evidence window:** the current 24-hour period after a scheduled child's recorded fire time when retry lineage can still be selected.
- **Outcome-check time:** the existing `outcome_checked_at` timestamp recorded when a child outcome or progress observation is written.
- **Terminal-event evidence window:** the 24-hour period after the task-index event timestamp (`updated_at`, falling back to `created_at`) during which strand-liveness may attribute the event. The separate local retention period lasts 24 hours from `outcome_checked_at`, which is stamped at or after the observed event; delayed observation can extend row retention but does not extend attribution eligibility.
- **Concurrent-worker fleet cap:** the separate limit on active child workers; this plan leaves it unchanged.

## Why

The shared maintenance rules retain at most 20 child rows, even though no source explains why 20 is enough. An append can leave 21 rows and make the read-only verifier fail, while trimming too early can erase active work, unresolved permits, or retry evidence.

## Gist & Examples

TLDR: For simplicity, replace the fixed child-row cap with lifecycle cleanup, so storage follows live work and still-needed evidence.

Before (today): when the ledger has 20 rows, a new child may leave 21 after an incomplete pre-append check. The verifier then rejects the file, even if the rows describe real workers or permits. A terminal scheduled row can also remain useful to the retry reader for 24 hours after its fire time.

After (this plan): the ledger may contain more than 20 rows. Keep active rows and unresolved permits. Keep terminal-run scheduled rows while either the retry reader needs their fire-time evidence or strand-liveness can attribute a matching task-index failure during the 24-hour window after its event timestamp (`updated_at`, falling back to `created_at`). The separate local retention period lasts 24 hours from `outcome_checked_at`. Remove a row only after every reader releases it. Missing optional runtime/session identity does not by itself retain a terminal-run row after those reader windows close. For example, a 21st append succeeds and verifies when existing rows are still needed; a later child-ledger write removes only rows that have become safe to release. When a child refusal remains unreadable in the task index, do not add more scheduled children while its outcome is unresolved: the same maintenance session continues eligible work in-session through the existing execution fallback when its guards allow it.

Edge cases: an unresolved `before-create` or `create-submitted` permit remains; a failed child inside either applicable 24-hour reader window remains; a row without an outcome remains until the outcome reader adjudicates it; an unparseable fire time cannot supply retry lineage but does not prevent release when no other reader needs the outcome-set row; a terminal-run row's outage retention uses its recorded local observation window; before recording a refusal, the same agent uses the existing self-heal path and retries the refused gate once; a refusal that remains becomes a potential blocker on the original plan/dependency, with no new helper dispatched solely to remove or retry that same refusal while the resolving-ref tip is unchanged; the existing `refused_tip` permits another attempt when the dependency tip changes. When the task-index event for a child outcome is unreadable, the deciding maintenance session first uses the existing self-heal path to diagnose the reader failure and retry the read once; if the event remains unreadable, it keeps the original task marked as a potential blocker, continues eligible work in-session under the existing execution fallback when its guards allow it, and schedules no further child. The separate concurrent-worker cap stays unchanged.

## Outcome

The shared ledger keeps coordination and retry evidence for as long as readers need it, and does not reject valid state because it contains more than 20 rows.

- Active in-session and scheduled children remain visible to lane, liveness, and outcome readers.
- Unresolved permits, retry-lineage evidence, and terminal task-index failure evidence remain available through their existing decision windows, including during task-index outages. A fixable gate refusal first triggers the existing self-heal path in the same agent, which tries an in-scope correction and retries the gate once. If it remains blocked, the agent marks it as a potential blocker on the original plan/dependency and records the refusal. The existing `refused_tip` suppresses another unblock dispatch for that unchanged dependency tip; a changed tip resets the refusal cycle and permits a fresh attempt. No helper is dispatched solely to remove or repeat the same refusal. While a preterminal refusal remains unreadable, the maintenance session continues eligible work in-session through the existing execution fallback when its guards allow it, and does not add scheduled children; after Step 1 observes and records the task-index event, normal dispatch resumes.
- The Step 1 outcome writer and unblock gate-refusal writer use one lock-protected `record-child-outcome` operation in `scripts/maintenance_fire_outcomes.py` to update the selected row's outcome fields atomically.
- Released rows are removed during a later child-ledger mutation without a replacement numeric cap or periodic cleanup job.

Follow-up disposition: if implementation discovers a reader or writer outside the explicit task scope that is required for this lifecycle, update this plan before changing it; any independent issue found during the audit becomes a backlog item with its evidence and owner.

Gate delta: remove the children keep-last-20 restriction and its `child-permit-retention-saturated` append deferral; retain child-row shape validation and the independent concurrent-worker cap; add no new state field, periodic job, refusal class, or blocking review layer; reuse the existing self-heal path and `refused_tip` for same-agent refusal recovery and same-tip redispatch suppression; use the existing in-session execution fallback during an unreadable refusal outcome; use the existing `outcome_checked_at` field for terminal observation time; add lifecycle cleanup to existing child-ledger mutations and preserve uncertain rows.

## Assumptions

- assume the existing 24-hour fire-time window is the retry reader's retention window; basis: `within_own_slot` and `derive_retry_candidates` in `scripts/maintenance_fire_outcomes.py` use that window. The strand-liveness attribution window begins at the task-index event timestamp (`updated_at`, falling back to `created_at`); `outcome_checked_at` separately anchors conservative local row retention.
- assume cleanup belongs at successful child-ledger mutation boundaries; basis: existing append, permit, and outcome writes already use the shared locked state editor, and adding a scheduled sweep would add machinery outside the selected scope.
- assume missing or conflicting lifecycle evidence is not proof that a row is released; basis: the selected requirement says to delete only after all readers release a row, and uncertainty can otherwise remove the only available coordination evidence.
- assume the 20-row verifier check is a retention rule, not a schema invariant; basis: the operator-selected question and the verifier's independent entry-shape checks.
- assume the same agent can resolve a gate refusal when the cause is within its work authority; basis: the existing `self-heal` recovery permits one bounded diagnosis and one retry, while unsafe ownership and unresolved design choices remain user-only.
- assume the scheduler can preserve progress without adding uncertain child rows by switching to its existing in-session execution fallback while any preterminal refusal outcome is unreadable; basis: the fallback already runs the execution payload in the deciding session when child dispatch is unavailable or refused, subject to the existing quota, ownership, and lane guards.

Decision points requiring a grill: none remain. The operator selected lifecycle cleanup in `docs/history/questions/2026-12-11-keep-cap-writer-guard.md`, selected the existing `outcome_checked_at` field as its local terminal timestamp in `docs/history/questions/2026-12-12-child-ledger-outage-retention.md`, and directed same-agent active recovery in `docs/history/questions/2026-12-12-bounded-preterminal-refusal-policy.md`, superseding the earlier retention-only choice; the maintenance-selected authoring path records the repository-supported cleanup boundary and uncertainty policy above.

## Standing constraints

- Keep `children[]` as the shared record for scheduled and in-session child work and for create permits.
- Do not change the child retry window, the concurrent-worker fleet cap, runtime-specific task limits, or other scheduler state fields.
- Perform cleanup inside the existing lock-protected state mutation; do not make a state edit outside the current writer protocol.
- A missing cleanup opportunity must not make state invalid or block a new child solely because the array is large.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: only released outcome-set rows are removed; active children, unresolved permits, retry evidence, and terminal task-index evidence survive.
- Maintainability: every child-ledger mutation uses one lifecycle decision, and all operative text describes the same contract.
- Validation: the verifier accepts valid arrays above 20 while still reporting malformed arrays and child entries.

**Done when:**
- Focused tests prove lifecycle retention and removal, including both 24-hour reader boundaries, claimant lineage, fixed-clock evaluation, and task-index outages.
- A valid state with 21 or more rows passes the verifier, while malformed state still fails with its existing structural finding.
- Every operative reference to the old children count cap or saturation deferral is removed or replaced with the lifecycle rule.
- The separate concurrent-worker cap and other state-field caps remain unchanged.

**Ship when:** none; this is a repository-only change.

## Scope ledger

Base: `main@20db2e0fae683d2d895f3f96b28cc00a074ae115`.

Task-owned implementation and contract surfaces, verified at that base:

| Path | Owned area |
|---|---|
| `scripts/maintenance_fire_outcomes.py` | `_child_entry_protected` and `_plan_children_trim` (current lines 2371-2440); `append_child_row` (2446-2468); permit acquisition (2580-2694 and 3604-3729), `mark_permit_submitted` (2718-2733), and `transfer_before_create_permit` (3352-3441); terminal completion/refusal and repair writers (2793-2896, 3194-3348); retry readers/discharge writers (2148-2165, 3460-3760). Replace count trimming with one release decision at each child-ledger mutation and stamp each terminal outcome's `outcome_checked_at`. |
| `scripts/scheduler_state_verify.py` | `_children_findings` and the 20-row constant (current lines 161, 259-293); remove only the array-length finding. |
| `scripts/OUTCOME_CONTRACT.md` | Child-array verifier inventory (current line 62); align with the remaining structural checks. |
| `scripts/execute_plan_runtime.py` | `_strand_claim_wall_attribution` (current lines 957-1002); read-only consumer of terminal task-index evidence. Confirm its 24-hour event-time attribution window remains covered by lifecycle retention, which may extend 24 hours from the later local outcome-check time. |
| `scripts/test_maintenance_fire_outcomes.py` | Child-row retention, append, permit, retry lineage, and outage behavior tests; exercise the lifecycle predicate through its public mutation paths. |
| `scripts/test_scheduler_state_verify.py` | Verifier acceptance for arrays above 20 and retained structural rejection cases. |
| `scripts/test_strand_liveness.py` | `_strand_claim_wall_attribution` reader-window regression test using the terminal outcome writer's recorded timestamp and the matching task-index failure. |
| `agents/skills/maintenance/state-file.md` | Current child-array cap contract (line 22); replace with lifecycle rules. |
| `agents/skills/maintenance/failure-cap.md` | `## Failure detection and the failure cap` (current lines 6-8) owns Step 1 outcome writes, including `outcome_checked_at`; align terminal stamps with this contract. |
| `agents/skills/maintenance/template-unblock.md` | `GATE-REFUSAL DEFERRAL` (current lines 63-69) writes terminal `outcome: failed`; route that terminal update through the timestamped outcome transition. |
| `agents/skills/maintenance/survey-arms.md` | Current child-retention saturation deferral (line 38); remove that deferral and keep the separate retry-marker rule. |
| `agents/skills/maintenance/decisions.md` | Current keep-last-20 in-session registration wording; remove it. |
| `agents/skills/maintenance/zcode-dispatch-ladder.md` | Current progress-reader eviction assumption; align it with lifecycle cleanup. |
| `agents/skills/maintenance/template-execution.md` | Detached-worker boundary-stamp explanation (current line 160) attributes a missing row to keep-last-20 eviction; replace it with the lifecycle/missing-row condition. |
| `agents/skills/maintenance/zcode-scheduling-primitives.md` | Existing in-session execution fallback; invoke it while any preterminal child refusal remains unreadable, instead of dispatching more children. |

Other audited readers are frozen unless evidence shows a necessary behavior change: `agents/skills/maintenance/guards.md`, `template-authoring.md`, `scripts/rearm_on_touch.py`. Do not change unrelated task-index, runtime-specific task limits, or fleet-cap behavior.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope:

- `agents/skills/maintenance/state-file.md`: replace the 20-row state contract with lifecycle retention and cleanup semantics.
- `agents/skills/maintenance/failure-cap.md`: ensure Step 1 terminal outcome writes use `outcome_checked_at` at or after the observed terminal event.
- `agents/skills/maintenance/template-unblock.md`: route the gate-refusal terminal update through the same outcome transition so it records `outcome_checked_at` with `outcome: failed`.
- `agents/skills/maintenance/survey-arms.md`: remove the child-retention saturation hold while preserving the independent retry-marker retention rule.
- `agents/skills/maintenance/decisions.md`: remove the keep-last-20 wording from in-session child registration.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`: update the child progress-reader eviction assumption.
- `agents/skills/maintenance/template-execution.md`: replace the detached-worker boundary-stamp explanation that attributes an absent row to keep-last-20 eviction.
- `agents/skills/maintenance/zcode-scheduling-primitives.md`: use the existing in-session execution fallback while an earlier refusal outcome remains unreadable, subject to its existing start-floor, ownership, and lane guards.
- `scripts/maintenance_fire_outcomes.py`: lifecycle predicate and all child-row append, permit, and outcome mutation paths.
- `scripts/test_maintenance_fire_outcomes.py`: pin lifecycle retention, outage, and append/permit behavior.
- `scripts/test_scheduler_state_verify.py`: verify count removal preserves structural checks.
- `scripts/test_strand_liveness.py`: verify the task-index attribution reader remains covered through its 24-hour window.
- `scripts/scheduler_state_verify.py`: remove only the array-length finding; retain schema and entry validation.
- `scripts/OUTCOME_CONTRACT.md`: synchronize the verifier's declared check inventory.

**Plan-related extension:** unlisted paths are in scope only when needed to close the reader/writer map or keep the lifecycle contract aligned. Audit `agents/skills/maintenance/guards.md`, `agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/template-execution.md`, `scripts/execute_plan_runtime.py`, and `scripts/rearm_on_touch.py`. Add a path to Explicit must-fix if it requires a change. Do not edit unrelated lane or state behavior.

**Out of scope; reject unless plan-related:**
- Runtime task-count limits or the concurrent-worker fleet cap, which are separate mechanisms with separate owners.
- Removing or replacing `children[]`, which the operator's selected option rejected.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py scripts/test_scheduler_state_verify.py scripts/test_strand_liveness.py -q
scripts/py_guard.sh python3 scripts/scheduler_state_verify.py --help
if rg -n 'keep[- ]last[- ]20|at most 20|20 child rows|child-permit-retention-saturated|CHILD_RETENTION_CAP' agents/skills/maintenance/state-file.md agents/skills/maintenance/failure-cap.md agents/skills/maintenance/survey-arms.md agents/skills/maintenance/decisions.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/template-unblock.md scripts/maintenance_fire_outcomes.py scripts/scheduler_state_verify.py scripts/OUTCOME_CONTRACT.md; then echo 'stale child-ledger cap reference found' >&2; exit 1; else search_status=$?; if [ "$search_status" -ne 1 ]; then exit "$search_status"; fi; fi
```

## Tasks

### Task 1: Pin lifecycle behavior before implementation

Context surface: the plan's Terms, this task, Standing constraints, and Scope ledger.

Files:
- `scripts/maintenance_fire_outcomes.py`
- `scripts/scheduler_state_verify.py`
- `scripts/test_maintenance_fire_outcomes.py`
- `scripts/test_scheduler_state_verify.py`
- `scripts/test_strand_liveness.py`

Primary class anchors:
- `append_child_row` in `scripts/maintenance_fire_outcomes.py`
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py`

- [x] Add a failing append check: seed more than 20 valid rows that the current trim predicate protects (for example live rows), append a child, and expect success, structurally valid child entries, and preservation of every seeded row. Do not use the scheduler-state verifier's 20-row acceptance as the validity assertion; that remains covered by the separate verifier check below. [class: REPOSITORY_TEST]
- [x] Add a separate failing permit-creation check: seed more than 20 valid terminal-run rows still needed by the retry reader, keep runtime-local capacity available, and pass a fixed `now_ms` plus matching `now_iso` to permit creation; derive each protected row's `fire_at` from that fixed instant. Expect success plus preservation of every seeded row. [class: REPOSITORY_TEST]
- [x] Add failing lifecycle checks with a fixed injected `now_ms`: live children and unresolved permits remain just before, at, and after 24 hours; terminal-run rows remain at exactly 24 hours while a mapped reader still accepts the evidence, and release just after that point when no other reader needs the row. [class: REPOSITORY_TEST]
- [x] Add a discriminating terminal-event check: given an outcome-set row whose `fire_at` is more than 24 hours old, plus a matching terminal task-index event for its automation ID and target, expect retention until 24 hours after the locally recorded `outcome_checked_at` time. Set that time at or after the task-index `updated_at` (and separately the `created_at` fallback). This must fail against the current fire-time-only predicate. [class: REPOSITORY_TEST]
- [x] Add failing CLI-level tests for `record-child-outcome` in `scripts/maintenance_fire_outcomes.py`, invoked with `--state`, `--selector-json`, `--expected-json`, `--update-json`, and fixed `--now-ms`. The selector identifies exactly one row by `target`, `automation_id`, `fire_at`, and `created_at`; include near-match rows differing in each selector field and assert only the full-tuple match changes. The expected JSON compares the observed `outcome`, `outcome_checked_at`, and `progress_mark` under the lock; a stale mismatch must report a no-write result and preserve the file. The update supplies `outcome`, reason/metadata, and an optional `task_index_terminal_ms`. Run the CLI tests with a controlled environment, including fixture `HOME` and explicit or removed `ZCODE_DATA_BASE_DIR`, so unrelated path resolution cannot reach developer state. A refusal remains nonterminal while its outcome is written before the task-index event; the subsequent public mutation must retain it during an outage, then stamp it after the event is observed. Assert the refresh sets the exact `max(now_ms, task_index_terminal_ms)` in both time orderings and keeps the row through the event's inclusive 24-hour boundary. Also test missing/ambiguous selectors and unchanged progress timestamp behavior. The realistic same-agent refusal and dispatch scenarios are checked after Task 4 updates their policy sources. The Step 1 and unblock writers will both call this same operation in Task 4. [class: REPOSITORY_TEST]
- [x] Add outage checks with fixed `now_ms` through public child-ledger mutation paths: a newly stamped terminal-run row remains until its local 24-hour window closes and is releasable after that even when the task index is unreadable; an outcome-set row with no observed run event remains through a later cleanup-triggering mutation while the task index is unreadable, then is stamped or released when its reader window is proved closed. [class: REPOSITORY_TEST]
- [x] Add ordered source-contract checks for `template-unblock` and the task-index-outage policy, then record a same-agent dry run against the current wording. These checks define the refusal behavior before implementation; realistic behavior checks run after Task 4 updates the policy sources. [class: REPOSITORY_TEST]
- [x] Add a claimant-lineage check with one fixed injected `now_ms` used for both mutations: given a terminal claimant row whose `retry_origin` matches an unresolved retry marker with non-null `payload_path`, and all other reader windows closed, expect retention; after marker finalization, expect release on a later child-ledger mutation. [class: REPOSITORY_TEST]
- [x] Add a strand-liveness reader check in `scripts/test_strand_liveness.py`: given the timestamp written by the terminal outcome transition and a matching failed task-index run, expect `_strand_claim_wall_attribution` to retain attribution through its inclusive 24-hour endpoint and stop attributing just after the window. Use the same fixed clock for the child row and task-index run, and verify the reader uses the observed task-index terminal time (`updated_at`, with its existing `created_at` fallback), not the child row's `fire_at`. Pin `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` to `/dev/null` in the CLI probe environment alongside the existing controls. [class: REPOSITORY_TEST]
- [x] Add uncertainty checks: a missing outcome remains until adjudicated; an unparseable fire time is retained only if another mapped reader needs it; missing optional runtime/session identity alone does not retain an outcome-set row after all reader windows close; a terminal in-session row with no task-index identity or event is released after its named readers no longer need it, including a legacy row without `outcome_checked_at`; live rows remain protected. [class: REPOSITORY_TEST]
- [x] In `scripts/test_scheduler_state_verify.py`, replace `test_children_over_keep_cap_exit_1` with acceptance of structurally valid arrays of 21 or more rows, and retain malformed child-structure rejection checks. This acceptance check must fail against the current verifier cap. [class: REPOSITORY_TEST]
- [x] Replace existing keep-last-20 and `child-permit-retention-saturated` assertions in `scripts/test_maintenance_fire_outcomes.py` with the lifecycle behavior pinned above, including current append, permit, retry-discharge, and claimant-trim expectations. Rewrite `test_r8_case4_claimant_row_survives_trim_under_unresolved_marker` to exercise the public lifecycle mutation path, asserting retention while the retry marker is unresolved and release after finalization; remove private helper `cap=20` and victim-index expectations. Keep independent retry-marker retention saturation assertions unchanged. These revised expectations must fail against the current cap implementation. [class: REPOSITORY_TEST]
- [x] Run the targeted RED checks with `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py scripts/test_scheduler_state_verify.py scripts/test_strand_liveness.py -q`; record the expected failures specific to the new lifecycle assertions and the not-yet-implemented 21-row verifier acceptance check. [class: REPOSITORY_TEST]
- [x] Commit: `test: define child ledger lifecycle retention`

### Task 2: Apply lifecycle cleanup to child-ledger mutations

Context surface: the plan's Terms, this task, Standing constraints, and Scope ledger.

Files:
- `scripts/maintenance_fire_outcomes.py`
- `scripts/test_maintenance_fire_outcomes.py` for required Task 1 fixture corrections and discriminating lifecycle checks. `scripts/maintenance_fire_outcomes.py` may add optional fixed-clock injection to the finalizer mutation to keep both claimant mutations deterministic.

Primary class anchors:
- `_child_entry_protected` in `scripts/maintenance_fire_outcomes.py`
- `append_child_row` in `scripts/maintenance_fire_outcomes.py`
- `derive_retry_candidates` in `scripts/maintenance_fire_outcomes.py`

- [x] Inventory every child-ledger mutation in the selected code and cross-check it against the append, permit, completion, refusal, repair, and retry-discharge paths. [class: IMPLEMENTATION_REQUIRED]
- [x] Inventory every sanctioned `children[]` writer class listed in `agents/skills/maintenance/state-file.md`, including scheduler turns, child re-arm, rearm-on-touch, idle-time watchdog, successor dispatch, unblock, and direct in-session writes. For each, trace the concrete write path and require it to use the shared lifecycle cleanup decision under the existing state lock; identify any required policy or implementation path additions before editing them. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace count-based trimming with one lifecycle cleanup decision used by every child-ledger mutation, under the existing state lock. [class: IMPLEMENTATION_REQUIRED]
- [x] Preserve every non-terminal child outcome and unresolved permit; retain outcome-set scheduled rows while either the exact retry reader can select them or the strand-liveness task-index join can attribute a failure inside its existing 24-hour window; retain claimant rows while an unresolved retry marker needs their lineage. [class: IMPLEMENTATION_REQUIRED]
- [x] For each outcome update that observes a terminal task-index event, write the child row's existing `outcome` value, its reason/metadata, and `outcome_checked_at` in the same locked mutation. Set the timestamp to the later of fixed mutation time and event time (`updated_at`, or `created_at` fallback), so it cannot predate the observed event. A preterminal gate-refusal write leaves the timestamp unset until Step 1 observes the event; cleanup retains this uncertain row while the event is unobserved, including during an outage. The field remains the last outcome-check time for progress updates and anchors terminal rows' conservative local 24-hour retention period. Strand-liveness attribution remains anchored to the task-index event timestamp, so delayed observation does not extend that reader's 24-hour eligibility. [class: IMPLEMENTATION_REQUIRED]
- [x] For a terminal in-session row without a task-index identity or event, stamp `outcome_checked_at` from the fixed mutation time and release it after every named reader no longer needs it; do not treat a nonexistent task-index event as unresolved evidence. [class: IMPLEMENTATION_REQUIRED]
- [x] Implement the `record-child-outcome` CLI contract tested in Task 1: require `--state`, `--selector-json`, `--expected-json`, and `--update-json`, accept optional injected `--now-ms`, and under the existing state lock update only one exact row matching `target`, `automation_id`, `fire_at`, and `created_at` when its current `outcome`, `outcome_checked_at`, and `progress_mark` equal the expected values. Report missing, ambiguous, or stale matches without writing. Set terminal `outcome_checked_at` to the later of mutation time and supplied `task_index_terminal_ms`; when an initial refusal write has no terminal task-index event yet, leave `outcome_checked_at` unset so cleanup retains it while the task-index event is unobserved, including during an outage. Step 1 writes the terminal timestamp after observing the event. Preserve progress timestamp behavior and apply the shared lifecycle cleanup in this mutation. [class: IMPLEMENTATION_REQUIRED]
- [x] For an outcome-set row without `outcome_checked_at`, including a new preterminal refusal, use its matching readable terminal task-index event timestamp (`updated_at`, or `created_at` fallback) once available. If the task-index row is not terminal yet or its store/timestamp cannot be read, retain the failed-outcome/run-unresolved row for this mutation. Once stamped from the observed event, outage cleanup uses the bounded local 24-hour retention anchor. [class: IMPLEMENTATION_REQUIRED]
- [x] Remove outcome-set rows only after all mapped readers release them. Missing outcomes remain until adjudicated. An unparseable fire time cannot satisfy retry lineage, and missing optional runtime/session identity alone does not retain an outcome-set row after both reader windows close. [class: IMPLEMENTATION_REQUIRED]
- [x] When an eligible row is not cleaned because no child-ledger write occurs, expect the state to remain valid and the next child-ledger mutation to retry cleanup. [class: IMPLEMENTATION_REQUIRED]
- [x] Confirm every sanctioned writer identified above applies the same cleanup contract before persisting a `children[]` mutation, or show that the writer delegates to a mutation path that does; update the affected task file lists and Explicit must-fix paths before changing any newly identified path. [class: IMPLEMENTATION_REQUIRED]
- [x] Remove count-driven append deferral and its saturation result; do not add a periodic cleanup job or a replacement numeric bound. [class: IMPLEMENTATION_REQUIRED]
- [x] Correct the Task 1 `created_at` fallback fixture so it remains valid under the `updated_at NOT NULL` schema. Add a discriminating public lifecycle-mutation case with an unset `outcome_checked_at` and an unparsable, non-null `updated_at`; omit `task_index_terminal_ms` from the outcome CLI update and verify cleanup itself falls back to the matching `created_at`, retains through the inclusive 24-hour boundary, and releases just after. Pin `mfo.resolve_db_path` to the fixture task-index database in the pytest process and assert the selected path before cleanup runs. Record the fixture cause in the task log. [class: REPOSITORY_TEST]
- [x] Add optional `now_ms` injection to `finalize_parked_retry_discharge` and pass it to the existing lock-bound state edit, preserving the default clock behavior for current callers. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep lifecycle tests deterministic: inject `ORIGIN_SLOT_NOW_MS` into the former cap test so its failed fillers remain inside the mapped reader window; use the same fixed `BEYOND_SLOT_MS` for claimant cleanup before and after retry-marker finalization, and expect only the still-protected rows after the expired claimant is released. [class: REPOSITORY_TEST]
- [x] Run `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py scripts/test_strand_liveness.py -q --deselect=scripts/test_maintenance_fire_outcomes.py::test_template_unblock_refusal_recovery_stays_with_original_work_item --deselect=scripts/test_maintenance_fire_outcomes.py::test_task_index_outage_keeps_refusal_blocked_and_uses_in_session_fallback` and expect GREEN, including fixed-clock boundaries, writer timestamps, reader attribution, task-index outage behavior, claimant retention, the created_at fallback case, and a 21-row append. The two policy-contract tests are deferred to Task 4, after its policy-source changes. The scope-intersecting full validation command also includes `scripts/test_scheduler_state_verify.py`; its 21-row acceptance check remains deferred to Task 3. [class: REPOSITORY_TEST]
- [x] Commit: `fix: retire child rows by lifecycle`

### Task 3: Remove the count cap from verification

Context surface: the plan's Terms, this task, Standing constraints, and Scope ledger.

Files:
- `scripts/scheduler_state_verify.py`
- `scripts/OUTCOME_CONTRACT.md`
- `scripts/test_scheduler_state_verify.py` for the two existing negative-polarity witnesses that used valid 21-row arrays as their failure trigger.

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py`

- [x] Remove the children-array length limit and its finding text while retaining required top-level fields, entry keys, optional note validation, and unrelated note caps. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the verifier's outcome contract inventory to describe the retained structural checks and omit the removed children count check. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the repo-anchor and read-only safety tests so their failure-polarity fixtures use malformed state or entry evidence instead of a structurally valid 21-row array; preserve the repo-root resolution assertion, unchanged-byte/mtime assertion, and both outcome polarities. [class: REPOSITORY_TEST]
- [x] Run `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_fire_outcomes.py scripts/test_scheduler_state_verify.py scripts/test_strand_liveness.py -q --deselect=scripts/test_maintenance_fire_outcomes.py::test_template_unblock_refusal_recovery_stays_with_original_work_item --deselect=scripts/test_maintenance_fire_outcomes.py::test_task_index_outage_keeps_refusal_blocked_and_uses_in_session_fallback` and expect a valid 21-plus-row array to pass while malformed state and entries still fail. The two policy-contract tests are deferred to Task 4. [class: REPOSITORY_TEST]
- [x] Run `scripts/py_guard.sh python3 scripts/scheduler_state_verify.py --help` and confirm the verifier starts and exposes its documented interface. [class: REPOSITORY_TEST]
- [x] Commit: `fix: allow lifecycle-sized child ledgers`

### Task 4: Align maintenance policy with the lifecycle contract

Context surface: the plan's Terms, this task, Standing constraints, and Scope ledger.

Files:
- `agents/skills/maintenance/state-file.md`
- `agents/skills/maintenance/failure-cap.md`
- `agents/skills/maintenance/template-unblock.md`
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/zcode-scheduling-primitives.md`
- `scripts/test_maintenance_fire_outcomes.py` for policy-contract and same-agent recovery checks gated on these policy updates.

Primary anchor: the existing `Execution-lane fallback legs` paragraph.

- [x] Replace the state-file count rule with the active, permit, retry-evidence, terminal-run release, and uncertainty rules. Define `outcome_checked_at` as the last outcome-check time; for an update paired with an observed terminal task-index event, require the stamp to be at or after that event. State that delayed cleanup does not invalidate state. [class: IMPLEMENTATION_REQUIRED]
- [x] Update `failure-cap.md`'s Step 1 child-outcome instruction to invoke the `record-child-outcome` CLI with the exact row selector, expected prior values, and update JSON; preserve the existing timestamp meaning and refresh terminal rows at or after an observed task-index event. Keep progress stamping behavior intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Update `template-unblock.md`'s gate-refusal path to use the existing `self-heal` skill in the same agent before writing a terminal refusal: investigate the refused gate, fix its cause when the correction is in scope and safe, and retry that gate once. If it remains refused, record it as a potential blocker on the original plan/dependency and update the existing refusal fields; do not create another helper solely to remove or repeat the refusal. Since the task-index row is not terminal before this child exits, leave `outcome_checked_at` unset on the final refusal write; Step 1 sets it after the terminal event is observed. Preserve the existing refusal-count semantics and ownership gates. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the parked-dependency survey/unblock selection to treat a refusal against the unchanged `refused_tip` as a potential blocker, suppressing another helper dispatch for that dependency after its first same-agent recovery cycle; the existing tip-change reset permits a fresh attempt when the dependency moves. Preserve the existing retry count's meaning, clear arms, live-work checks, and ownership rules. [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the existing in-session execution fallback so that when any preterminal refusal outcome is unreadable, the deciding maintenance session first uses the existing `self-heal` path to diagnose the task-index reader failure and retry the read once. If it remains unreadable, mark the original plan as a potential blocker, continue eligible work in-session, and dispatch no additional scheduled child until Step 1 reads the refusal's task-index event. Preserve all existing quota, lane, ownership, and fleet-cap guards; once the event is readable, normal dispatch resumes. [class: IMPLEMENTATION_REQUIRED]
- [x] Remove only the child-ledger saturation hold; preserve the unrelated retry-marker retention saturation rule. [class: IMPLEMENTATION_REQUIRED]
- [x] Update child-registration and progress-reader wording so neither assumes a fixed retained-row count; keep terminal writes of `outcome_checked_at` consistent with the last outcome-check meaning without changing the existing row shape. [class: IMPLEMENTATION_REQUIRED]
- [x] Run realistic same-agent behavior checks for a fixable refusal, an unchanged-tip potential blocker, a changed dependency tip, and a genuine safety/ownership conundrum. The same agent diagnoses a fixable refusal with self-heal and retries its gate once; a remaining refusal stays on the original work item as a potential blocker, with no helper dispatched to remove or repeat it for the unchanged tip; a changed tip permits one fresh attempt, and real ownership or safety uncertainty remains protected. With several distinct dependencies and ordinary child dispatch primitives available during a sustained task-index outage, verify one self-heal diagnosis and one read retry, no additional scheduled child, guarded in-session continuation of eligible work, normal dispatch after the event becomes readable, and the existing five-hour successor path. [class: REPOSITORY_TEST]
- [x] Run the Task 1 source-contract checks `test_template_unblock_refusal_recovery_stays_with_original_work_item` and `test_task_index_outage_keeps_refusal_blocked_and_uses_in_session_fallback` after these policy-source changes and require them to pass. [class: REPOSITORY_TEST]
- [x] Re-read the audited consumer paths and verify each relevant row reader has a corresponding retention period or release condition. Extend this task's file set before changing any additional path. [class: REPOSITORY_TEST]
- [x] Run this fail-closed stale-reference check over the scoped operative paths and resolve every hit without changing the concurrent-worker cap:
  `if rg -n 'keep[- ]last[- ]20|at most 20|20 child rows|child-permit-retention-saturated|CHILD_RETENTION_CAP' agents/skills/maintenance/state-file.md agents/skills/maintenance/failure-cap.md agents/skills/maintenance/survey-arms.md agents/skills/maintenance/decisions.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/template-unblock.md scripts/maintenance_fire_outcomes.py scripts/scheduler_state_verify.py scripts/OUTCOME_CONTRACT.md; then echo 'stale child-ledger cap reference found' >&2; exit 1; else search_status=$?; if [ "$search_status" -ne 1 ]; then exit "$search_status"; fi; fi` [class: REPOSITORY_TEST]
- [x] Commit: `docs: describe child ledger lifecycle`

## Disposition of question file

- Resolution: operator.
- Operator answer: “I don't like pausing and stopping idea. Why can't the same agent take and fix the refusal instead as a blocker to the plan? I'd rather prefer active attempt to solve the problem rather then asking operator to act each time. We should always prefer active problem solving if possible, operator should only be ever asked if there is a real conuncdrum or uncertainty how to move on. Moreover, can we get rid the source of refusal or at least mark it as a potential blocker not helper for removal.”
- The plan's entries were removed from the `for:` lists in `docs/history/questions/2026-12-12-bounded-preterminal-refusal-policy.md`, `docs/history/questions/2026-12-12-child-ledger-prompt-behavior-disposition.md`, `docs/history/questions/2026-12-12-child-ledger-outage-retention.md`, `docs/history/questions/2026-12-11-keep-cap-writer-guard.md`, `docs/history/questions/2026-12-12-preterminal-refusal-retention.md`, and `docs/history/questions/2026-12-12-child-ledger-task1-recovery-disposition.md`. Each answered record is retained under `docs/history/questions/answered/`.
- Deciding commit: this archive commit.

## Disposition of migrated backlog items

- Promoted origin completed by this plan: `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`.
