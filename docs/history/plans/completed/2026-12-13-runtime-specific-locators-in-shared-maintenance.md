# Plan: Use the active runtime's maintenance stores

Backlog origin: docs/history/backlog/2026-12-12-runtime-specific-locators-in-shared-maintenance.md
Driving force: code-quality
Surface: agents/skills/maintenance/SKILL.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/failure-cap.md, agents/skills/maintenance/zcode-context-audit.md, agents/skills/maintenance/zcode-primitive-verification.md, scripts/execute_plan_runtime.py, scripts/maintenance_fire_outcomes.py, scripts/tool_runtime_stats.py, agents/skills/maintenance/scripts/friction_audit_quant.py, docs/maintenance/recurring-tasks/weekly-measurement-rider.md, docs/maintenance/recurring-tasks/friction-audit.md, agents/skills/session-rem/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/SKILL.md:49, agents/skills/maintenance/survey-arms.md:33
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-13-plan-review-runtime-specific-locators-in-shared-maintenance-r*.md
Execution budget: 3h total, largest task 1h
Executed: yes

## Terms

- Runtime: the tool that runs the maintenance session, for example ZCode, Codex, or Claude Code.
- Runtime adapter: the part of the maintenance instructions that supplies data and tools specific to a runtime.
- Session store: the local database of recorded tool and session activity.
- Fire ledger: the local database of automation runs.
- Store reader: an existing script that reads one of these data sources.

## Why

Maintenance can look for a ZCode database while it runs under Codex. The common instructions and scripts repeat paths that the ZCode adapter already owns.

## Gist & Examples

TLDR: Use the active runtime's stores, so maintenance cannot read another runtime's records by default.

Before: On a host with both tools installed, a Codex run can resolve the weekly report and the fire check to ZCode stores.
After: ZCode still supplies its existing stores. A runtime with no source for a check reports unavailable data and continues.
Edge cases: Explicit fixtures still select their own stores. Each reader keeps its current behavior for a missing store and for an error while reading a supplied store.

## Outcome

Make each maintenance read use a source selected by the active runtime.

- ZCode keeps its existing store choices and overrides.
- Maintenance continues when its runtime supplies no source for a check.
- The same checks and reports use the same result formats.

Gate delta: none. Remove shared fallback paths and use existing adapter selection, input fields, and unavailable-data results. Add no release check, setting, or state field.

## Assumptions

- On the same Codex host, `detect_harness()` returned Codex, while the weekly store resolver, liveness session resolver, and fire ledger resolver returned ZCode paths without explicit inputs. The probe resolved paths only.
- The already active maintenance adapter is the source owner. Reuse its session identity. The presence of a locator or a configured path cannot select an adapter. One shared default fails on a mixed host. A new registry duplicates the adapter lookup. Removing the readers discards current ZCode evidence. The Codex and Claude Code adapters name no compatible store for these readers.
- The weekly report, liveness, post-fire check, and friction readers keep their existing data shapes. The registry friction audit uses the current adapter. Session-rem reads the named ZCode friction source alongside its independent digest. Keep that deliberate source selection explicit. The multi-runtime digest is outside the change.
- The shared ledger retention policy, child dispatch limits, and the two-hour liveness grace window are outside scope. Their policy applies independently of either database path.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Correctness. On a host with ZCode stores, a maintenance run with a different runtime or no identified runtime does not open those stores through the shared workflow.
- Compatibility. ZCode and explicitly selected fixtures keep their source order and result formats.
- Maintainability. Shared consumers carry the required input and point to the existing adapter for its default.

**Done when**

- Store selection permits positive ZCode and explicit-path checks. It also distinguishes a missing session store from a missing fire ledger.
- An unavailable source produces the current no-data or unknown result and does not add a failure to the maintenance work lane.

## Review Scope

**Explicit must-fix**

- `agents/skills/maintenance/SKILL.md` (Task 1)
- `agents/skills/maintenance/zcode-context-audit.md` (Task 1)
- `docs/maintenance/recurring-tasks/weekly-measurement-rider.md` (Task 1)
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 1)
- `agents/skills/session-rem/SKILL.md` (Task 1)
- `scripts/tool_runtime_stats.py` (Task 1)
- `agents/skills/maintenance/scripts/friction_audit_quant.py` (Task 1)
- `agents/skills/maintenance/survey-arms.md` (Task 1) (Task 2)
- `agents/skills/maintenance/zcode-primitive-verification.md` (Task 2)
- `scripts/execute_plan_runtime.py` (Task 2)
- `scripts/maintenance_fire_outcomes.py` (Task 2)
- `agents/skills/maintenance/failure-cap.md` (Task 2)

**Plan-related extension**

Include a direct reader, fixture, or documentation reference when it must change to deliver the source choice in these tasks.

**Out of scope**

- New store readers or a translated schema for Codex or Claude Code.
- Scheduler cadence, quota, ledger retention, and audit output changes.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_tool_runtime_stats.py scripts/test_maintenance_fire_outcomes.py scripts/test_strand_liveness.py -q
scripts/py_guard.sh python3 -m unittest discover -s agents/skills/maintenance/tests
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
```

### Task 1: Resolve session inputs in the existing ZCode adapter

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/zcode-context-audit.md`
- `docs/maintenance/recurring-tasks/weekly-measurement-rider.md`
- `docs/maintenance/recurring-tasks/friction-audit.md`
- `agents/skills/session-rem/SKILL.md`
- `scripts/tool_runtime_stats.py`
- `agents/skills/maintenance/scripts/friction_audit_quant.py`

Primary class anchors:
- `resolve_store_path` in `scripts/tool_runtime_stats.py`
- `run_audit` in `agents/skills/maintenance/scripts/friction_audit_quant.py`

- [x] Route the managed weekly and registry friction reads through the adapter already bound to the maintenance session. Pass its chosen inputs through the existing script arguments. ZCode keeps the existing order of explicit path, configured store where supported, and home path. Keep the separate session-rem harvest's chosen ZCode session and log inputs explicit. A diagnostic or fixture call can supply its chosen sources directly. A shared invocation with no source cannot infer an adapter from environment paths, facts paths, or files on the host. [class: IMPLEMENTATION_REQUIRED]
- [x] Use the registry consult's existing defer result before it selects a dispatch carrier for a due friction audit whose adapter supplies no input. Apply the same pre-dispatch defer during revalidation of a parked friction audit. With no compatible input, keep the audit due and keep its existing park. Neither pre-dispatch path creates a child row, occupies a slot, or records a failure or completion. If a launched worker loses its source, keep the existing read-error and child-outcome handling, with no fallback to another runtime's source. For a weekly run with no input or no fresh output, do not append an older digest or emit backlog items. Keep the rider's existing fail-open behavior on real read errors. [class: IMPLEMENTATION_REQUIRED]
- [x] Exercise the managed call boundary with no explicit path. With a valid ZCode fixture under a temporary home, known Codex selects no foreign store. On separate Claude Code and unresolved runs, inherit the ZCode locator and a configured ZCode path. Verify zero foreign source reads, no stale weekly publication, and no worker launch, child row, completion, or failure for the due friction audit. Repeat with an existing parked audit and verify that the park remains and no authoring slot is used. On a subsequent eligible ZCode turn, verify normal parked-audit discharge. Given a source lost after launch, expect no foreign fallback and the existing worker failure disposition. Make the ZCode default, configured path, and explicit path fixtures produce distinct counts, then verify the existing precedence and each successful output. Verify the ZCode registry audit and named session-rem harvest still publish counts from the chosen session and log sources. Given a ZCode audit with a configured database path whose file is absent and valid logs, expect a source warning, log counts and an updated log checkpoint, with database checkpoints preserved. [class: REPOSITORY_TEST]

### Task 2: Supply a compatible ledger to liveness and post-fire checks

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/failure-cap.md`
- `agents/skills/maintenance/zcode-primitive-verification.md`
- `scripts/execute_plan_runtime.py`
- `scripts/maintenance_fire_outcomes.py`

Primary class anchors:
- `_carrier_liveness_operation` in `scripts/execute_plan_runtime.py`
- `_strand_liveness_operation` in `scripts/execute_plan_runtime.py`
- `resolve_db_path` in `scripts/maintenance_fire_outcomes.py`
- `resolve_session_db_path` in `scripts/maintenance_fire_outcomes.py`

- [x] Supply the adapter-selected fire ledger and session inputs to the shared survey through the existing explicit inputs and verdict fields. Cover the survey's separate read-only retention-horizon query as well as read, census, and correction commands. Keep ZCode's variable override, home fallback, and read-only opens. Direct fixture calls can supply explicit compatible databases. An absent shared input carries no ledger or session evidence. Keep the repository precondition operation and state-only carrier results independent of store availability. [class: IMPLEMENTATION_REQUIRED]
- [x] Pass the adapter-selected ledger through `record-child-outcome` using the existing `--db` option name. Update the failure-cap call and share the optional input through the managed dispatch and child writers that invoke common cleanup, including parked retry and finalization. Remove the hidden store fallback from common cleanup without changing its lock or compare-and-set order. Without a trusted event, retain only the failed automation-bearing rows whose timestamp depends on ledger evidence. Keep local expiry and release rules for other rows. A ledger event applies only to a matching runtime. For older rows without identity, use existing independent carrier attribution when it proves the same runtime, and retain the row when it cannot. Keep the existing unique-match and timestamp rules for proven events. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the existing claim-level strand checks that use local state and Git evidence when no compatible stores exist. Only the rows and attribution that require the missing source become unknown. In the survey, point to the existing separate predicates for a tracked session and an independently supported local claim. Retain the existing grace, activity, and dispatch rules. [class: IMPLEMENTATION_REQUIRED]
- [x] Repeat the omitted-input mixed-host cases at the real carrier, strand, post-fire, and child-outcome entry points. Count SQLite opens, including the nested census before a carrier is due. Seed a tracked strand and a separate over-grace claim with a local stall witness. Expect the tracked database-dependent evidence to be unknown and the qualified local claim to keep its existing verdict. Post-fire reconciliation must write no outcome from the unread foreign ledger. A valid repository-evidenced child update must still commit with an unrelated failed automation row that needs a timestamp and an expired in-session terminal row present, retaining the failed row and releasing the expired row without any SQLite open. [class: REPOSITORY_TEST]
- [x] Verify ZCode's home and variable-override cases with distinguishable ledger fixtures. Verify the existing carrier result plus unavailable session-dependent census with just the session store absent. Check the unknown ledger result with just the fire ledger absent, and the existing results when both compatible fixture paths are explicit. Verify timestamp and retention through the actual ZCode child-outcome CLI and a managed dispatch writer with a compatible ledger. Seed equal automation keys and fire times on same-runtime, explicitly foreign, and unattributed legacy rows. Expect only the same-runtime row to receive the stamp. Repeat the state-only case without a ledger. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

Former backlog path: `docs/history/backlog/2026-12-12-runtime-specific-locators-in-shared-maintenance.md`. Resolved by this plan on 2026-12-14. The work landed through the branches `exec/runtime-specific-locators-in-shared-maintenance-t1`, `exec/runtime-specific-locators-tests-t2`, `exec/runtime-specific-locators-tests-t3`, and `exec/runtime-specific-locators-closeout`.

Follow-up backlog items created at completion:

- `docs/history/backlog/2026-12-14-zcode-only-managed-boundary-checks.md`: the Task 1 item 3 checks that only a live ZCode maintenance turn can run. Parked as ZCode-only, because ZCode is not expected to be used again.
- `docs/history/backlog/2026-12-14-runtime-locators-review-deferred-findings.md`: the review findings F1, F6, F7, F10, F11, F18 to F21, and F22 to F24.

Rejected rulings:

| Finding | Ruling | Evidence |
|---------|--------|----------|
| F5 | Declined: removing the store-blind strand branch | Task 2 item 3 requires the store-blind claim-level checks. |
| F17 | Declined in review triage | The reason is recorded in `.ai-playbook/reviews/2026-12-14-runtime-specific-locators-code-review-r1.md`. |

Verification scope: Task 1 items 1 and 2 and Task 2 items 1 to 4 are implemented by the landed commits. Their skill-prose behavior is not run by repository tests. The ZCode-only backlog item above covers that gap.

## Disposition of question file

No question file under `docs/history/questions/` lists this plan. Resolution: lean. The operator's direction on 2026-12-14 extracted the ZCode-only checks to a backlog item and completed the plan. Deciding commit: the completion commit on branch `exec/runtime-specific-locators-closeout`, dated 2026-12-14.
