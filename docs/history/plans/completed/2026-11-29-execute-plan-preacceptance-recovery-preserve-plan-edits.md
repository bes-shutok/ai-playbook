# Plan: Preserve unaccepted plan edits during pre-acceptance recovery

Backlog origin: `docs/history/backlog/2026-11-18-execute-plan-preacceptance-recovery-preserve-plan-edits.md`
Driving force: code-quality
Surface: `agents/skills/execute-plan/runtime-contract.md`, `agents/skills/execute-plan/agent-logs.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/answered/2026-11-29-execute-plan-preacceptance-recovery-preserve-plan-edits.md`
Plan review record: `.ai-playbook/reviews/2026-11-29-plan-review-execute-plan-preacceptance-recovery-preserve-plan-edits-r*.md`
Execution budget: 2h total, largest task 2h
Executed: yes (d56edd081 pre-squash tip)

## Terms

- `Accepted checkbox projection`: launch-source plan bytes plus only checkbox changes backed by a completed matching `task_boundary` row and its task evidence.
- `Launch digest`: the saved full-byte SHA-256 of the plan at worker start.
- `Held plan bytes`: current plan bytes outside a verified accepted checkbox projection, including bytes held when projection evidence is unresolved.
- `Held-plan digest`: SHA-256 identity of current plan bytes left in place when recovery stops.
- `Pre-acceptance recovery`: recovery before a worker result has a terminal acceptance receipt.
- `Recovery worker`: the distinct worker that verifies existing changes after the original worker ends.
- `Recovery log`: the existing append-only per-task log that records recovery evidence.
- `Task-scope digest`: the independent digest of the task section checked during recovery.
- `Completed task_boundary row`: manifest evidence that Step 1.4 completed and records the task commit and verification results.
- `Operator-gated stop`: a recovery pause awaiting operator disposition of held plan bytes.
- `Held-plan disposition`: the operator's recorded choice to keep held bytes, explicitly discard them, or abort recovery.
- `Conditional restore`: an atomic compare-and-write that replaces plan bytes only if their full-byte digest still matches the final guard; on a hold, that digest is recorded for the operator.
- `Post-launch formatting change`: formatting-only bytes changed after launch; the current validation path is check-only and makes no plan writes.
- `T1`: the recurrence trigger, three or more matches on one surface.
- `T2`: a harness-built failure whose fix adds machinery.
- `A1`: the root-cause ask condition for a problem with no lean fix.

## Why

Pre-acceptance recovery can use the digest-verified launch plan as its restore source without first accounting for current edits outside accepted checkbox changes. That leaves an operator edit vulnerable to being overwritten during recovery. The operator approved a stop that preserves and surfaces those bytes.

## Gist & Examples

TLDR: hold recovery when unaccepted plan edits appear, so they survive for the operator's decision and protect code quality.

Before: for a pending task without terminal evidence, recovery selects a launch source whose full-byte digest matches the saved launch digest. The current contract does not require unexplained current edits to be preserved or surfaced before that source is restored.

After: recovery builds the accepted projection from launch bytes and checkbox changes with completed matching `task_boundary` evidence; missing or conflicting evidence leaves it unresolved. Mismatches hold before writes, and conditional restore can replace only the bytes checked by the final guard. Attended chat and unattended reports offer keep, discard, or abort; the existing log records held identity and the exact answer. Resume reruns recovery checks, and changed bytes re-hold. Current format validation is read-only; unexpected formatting changes use the same hold. A matching projection continues bounded recovery.

## Outcome

Recovery protects held edits and resumes only through the evidence-backed path in Task 1.

- Mismatches hold before plan, task-path, or state writes; conditional restore binds to the checked bytes.
- The existing log distinguishes held and restored digests and records the operator's disposition; resumption reruns recovery checks.
- Only completed, matching boundary evidence accepts checkbox changes. Formatting checks do not write.

Gate delta: adds one operator-approved hold-and-resume path with conditional restore, using the existing log and no separate schema, receipt, snapshot, question file, or retry rule. Witness: answered question; true catch: code-review r4 F2. Expected frequency: every recovery with unaccepted or unresolved bytes. False-positive cost: one operator round. Review: 2027-02-28.

## Assumptions

- The answered question approves a surfaced hold that the operator can unblock; attended sessions ask in chat, unattended runs report choices without filing a per-run question. Basis: the answer and plan prompt.
- Keep retains held bytes; discard is explicit and digest-conditional; abort or no answer stays held. Re-entry reruns the existing worker, launch-source, and task-scope checks. Basis: the approved stop-and-surface behavior.
- Only checkboxes backed by a completed matching `task_boundary` row and agreeing task evidence enter the projection. Basis: `implementation-loop.md:142` and `agent-logs.md:19`.
- Current formatting validation is read-only; unexpected formatting edits use the same disposition path. Basis: `agents/skills/plans/SKILL.md` and the stale-fixer disposition.
- No deployment or external team prerequisite exists. Basis: prompt and source scope.

Decision points requiring a grill: hold and surface held bytes; answer in `docs/history/questions/answered/2026-11-29-execute-plan-preacceptance-recovery-preserve-plan-edits.md`, 2026-11-29; affects recovery. Keep/discard/abort are concrete answers to the approved disposition question. Checkbox acceptance requires a matching completed boundary row and task evidence; source: `implementation-loop.md:142`, `agent-logs.md:19`; selected under standing maintenance authorization on 2026-11-29.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: unexplained edits and unresolved ticks hold; accepted ticks continue.
- Resumption: the log records the exact choice; changed bytes re-hold.
- Safety: preserve worker termination, launch and task-scope digests, and conditional restore; never call held bytes restored.
- Validation: seeded skill contexts exercise hold, disposition, accepted-tick, formatting, and concurrent-edit cases; check outputs, bytes, log, and question-file inventory.

**Done when:**
- The contracts define the hold, conditional restore, exact disposition, and log evidence; fixtures verify them under the existing recovery gates.
- The origin remains open with the plan and is disposed of and deleted by the plan's archive step, per the plans lifecycle.
- No standalone recovery driver or generic test harness is added.

**Ship when:** not applicable; no deployment or external-owner action is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/runtime-contract.md` (Task 1)
- `agents/skills/execute-plan/agent-logs.md` (Task 1)

**Tests:**
- Task 1's realistic contexts seed verified termination and matching launch-source/task-scope digests; invoke the skill and check outputs, log, plan/task/runtime bytes, and unattended question-file inventory, not static text alone.

**Backlog origin:**
- `docs/history/backlog/2026-11-18-execute-plan-preacceptance-recovery-preserve-plan-edits.md` (keep while the plan is open; record disposition and delete with its archive commit).

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan.

**Out of scope; reject unless plan-related:**
- `scripts/reconcile_execute_plan_handoff.py`; it handles accepted post-completion reconciliation, not this pending-task recovery boundary.
- Unrelated execute-plan recovery and task-acceptance behavior.

## Validation Commands

```bash
# Run the execute-plan skill against realistic fixture contexts, as required by the repo skill-testing guideline.
# Record the active-runtime invocation and check file bytes and output; no repo recovery driver exists.
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
```

### Task 1: Preserve unexplained plan edits during recovery

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan/agent-logs.md`

Primary class anchors:
- `Recovery after plan-byte drift or an interrupted task` in `agents/skills/execute-plan/runtime-contract.md`
- `Path convention` in `agents/skills/execute-plan/agent-logs.md`

- [x] Prepare realistic execute-plan contexts with verified original-worker termination, manifest-selected launch source matching its saved full-byte digest, and matching task-scope evidence. Cover unexplained edits, missing or conflicting checkbox evidence, an accepted tick plus another pending task, formatting drift, an edit between projection evaluation and restore, and keep, discard, and abort. [class: REPOSITORY_TEST]
- [x] Run disposable pre-change contexts and record existing outcomes without expecting the new hold. Re-seed after the change and assert each mismatch reaches the projection guard first. [class: REPOSITORY_TEST]
- [x] Update the recovery contract to build the projection from launch bytes plus checkbox changes backed by completed matching boundary rows and agreeing task evidence. After recovery-worker checks, serialize the final full-byte guard and conditional restore under recovery ownership; any changed digest re-holds before plan, task-path, or state writes. Define attended and unattended keep, discard, and abort choices; log answers; re-check held identity; rerun termination, source, scope, and recovery-worker checks; continue only if task scope matches. Current format checks are read-only; unexpected formatting changes use this hold path. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the recovery log to record held digest, disposition prompt, and exact answer separately from restored digest. Preserve append-only and recovery-worker requirements. [class: IMPLEMENTATION_REQUIRED]
- [x] Re-run the skill. Verify plan/task-path/runtime-state bytes on holds, concurrent edits defeat restore, disposition and accepted-checkbox cases pass repeated checks, unattended holds create no question file, and held cases never claim restoration. [class: REPOSITORY_TEST]
- [x] Commit: `docs: preserve unaccepted plan edits during recovery` [class: IMPLEMENTATION_REQUIRED]
