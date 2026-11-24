# Plan: Retain integrity-deferred execution work

Backlog origin: docs/history/backlog/2026-11-25-quota-deferred-dispatch-no-retention-on-occupied-park-slot.md
Cluster: docs/history/backlog/2026-11-25-rearm-discharge-create-emission-loop.md (runtime emission issue; deliberately open and outside this plan)
Prompt entry: docs/history/prompts/plan/2026-11-25-indefinite-operation-emission-retention-gaps.md
Driving force: efficiency + simplicity
Surface: agents/skills/maintenance/decisions.md, agents/skills/maintenance/state-file.md, scripts/runtime-scripts.list, scripts/scheduler_state_lock.py, scripts/rearm_on_touch.py, scripts/maintenance_fire_outcomes.py, scripts/test_scheduler_state_lock.py, scripts/test_rearm_on_touch.py, scripts/test_maintenance_fire_outcomes.py, scripts/test_maintenance_d17_continuation_scenarios.py, scripts/test_deploy_runtime_helpers.py, docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md, docs/history/prompts/plan/2026-11-25-indefinite-operation-emission-retention-gaps.md, docs/history/backlog/2026-11-25-quota-deferred-dispatch-no-retention-on-occupied-park-slot.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md
Plan review record: the review series .ai-playbook/reviews/2026-11-25-plan-review-near-reset-deferred-execution-retention-r*.md (the highest rN is authoritative)
Execution budget: 2h total, largest task 1h
Executed: yes (13de8f470e2952db732e36332971cc34a680b5ca)

## Terms

- integrity defer: selected execution work held by the near-reset quota or rate-pressure condition.
- occupied park slot: `pending_dispatch` already holds another intent and cannot be overwritten.
- execution queue: the existing ordered list of plan paths, rechecked by normal selection at its head.

## Why

A maintenance turn selected a plan but deferred it because the primary quota window was too short. The single `pending_dispatch` slot already held retriage work, so the selected plan was not durably retained. Rate pressure uses the same occupied-slot limitation. When the defer clears, the loop has no durable record ensuring that selected plan will be reconsidered. Merge-lock holds occur before D1 selects a plan, so they do not lose a decided target and remain outside this retention change.

## Gist & Examples

TLDR: preserve quota- and rate-pressure-deferred execution targets in the existing path-only execution queue when `pending_dispatch` is occupied.

Before: a turn selects plan A, quota or rate pressure defers it, and the park slot already contains retriage intent B. The new decision is skipped, so plan A survives only in the turn report and can be lost when later work changes the next selection.

After: the turn keeps B unchanged and adds plan A to the execution queue only if A is not already present. Every writer takes the same short operating-system lock around a fresh state read, its field change, and the atomic replacement; the sidecar records PID, start time, and operation as diagnostic metadata. A writer that cannot acquire the lock within two seconds makes no write and reports the last-recorded metadata, which may not identify the live holder; kernel ownership is authoritative. A stays open outside the queue, loses queue priority, and later selection is not guaranteed. The turn does not claim it was queued. When A reaches the queue head, the normal quota, certification, branch, lane, and other guards run again.

Edge cases: an already queued target is not duplicated; a prepend visible to the successful latest-queue read keeps its order; park contents stay intact; an invalid or newly blocked target follows the existing queue-head disposition.

## Design Invariants (CR Guard)

1. Keep `execution_queue` entries as plan paths; do not add fields or change its schema.
2. Never overwrite an occupied `pending_dispatch` entry.
3. Append a deferred target only when absent; preserve the relative order of existing entries.
4. Re-evaluate a retained target through the complete existing queue-head and guard path.
5. Every state-file writer, including Step 6, reads and changes the state while holding the shared lock; a writer that resumes after interruption reacquires the lock and rereads before writing. Kernel ownership is authoritative; timeout metadata is the last recorded diagnostic and may not identify the live holder. An append refused at two seconds makes no write and provides no queue-priority or later-selection guarantee.
6. Do not change the separate runtime carrier-emission behavior; that backlog row remains open.

## Assumptions

- The operator's answer in `docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md` authorizes continued maintenance through queue exhaustion or the five-hour quota boundary.
- The existing `execution_queue` path-only format is the smallest durable retention surface; a second park slot or per-entry metadata is unnecessary. The shared lock uses the repository's existing Unix `flock` pattern.
- Simpler design: keep target-specific defer evidence in the existing turn decision and put only the path in the queue.

## Tasks

### Task 1: Retain quota- and rate-pressure-deferred targets

- [x] Amend the quota near-reset and rate-pressure defer branches in `agents/skills/maintenance/decisions.md`: when an execution target is selected and `pending_dispatch` is occupied, append its path to `execution_queue` only when absent. Use the existing targeted-edit rule to re-read the latest queue and retry once on drift. Preserve every entry in the successful fresh read and its order. Record the target, defer reason, and decision time in the existing `decision_reason`. The later queue-head pass re-evaluates the target through all normal guards. Merge-lock holds remain outside this change because they occur before D1 selects a target. The append and child prepend serialize through Task 2's shared state-write lock.
- [x] Update the `execution_queue` writer enumeration in `agents/skills/maintenance/state-file.md` to include this scheduler-turn targeted append and preserve Step 6 carry-forward under the shared lock. Keep the current path-only queue shape. Replace equivalent wording in this file to pay for any byte growth.
- [x] Update the investigation prompt to scope this plan to the queue-retention origin only; keep the carrier-emission origin open for separate work. Preserve the quota/rate-pressure coverage and the merge-lock preselection explanation.
- [x] Narrow the origin backlog's Expected section to selected quota and rate-pressure deferrals and explain why a preselection merge-lock hold does not lose a decided target; remove the origin when this plan completes.
- [x] Add focused assertions that occupied `pending_dispatch` remains unchanged for both defer reasons; an absent target is appended once; an already queued target is not duplicated; a prepend visible to the append's successful fresh read stays in order; `decision_reason` includes target, defer reason, and decision time; the state-file writer enumeration includes the append and Step 6 carries forward the latest value it observed; a later queue-head pass re-runs ordinary guards; and a lock timeout reports diagnostic metadata, makes no write, leaves the selected target open outside the queue without guaranteed queue priority or later selection, and does not claim queue retention.
- **Files:** `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/state-file.md`, `scripts/test_maintenance_d17_continuation_scenarios.py`, `docs/history/prompts/plan/2026-11-25-indefinite-operation-emission-retention-gaps.md`, `docs/history/backlog/2026-11-25-quota-deferred-dispatch-no-retention-on-occupied-park-slot.md`

### Task 2: Serialize scheduler-state replacements

- [x] Add `scripts/scheduler_state_lock.py`, using a stable sibling lock file and the platform's advisory `flock`; record PID, operation, and start time while held. Use a two-second acquisition limit, never delete the lock file, and treat kernel lock ownership (not stale metadata) as authoritative. Process exit releases the lock; resumed work reacquires and rereads before writing.
- [x] Route every whole-file scheduler-state replacement through the shared lock around only reread, mutation, and replace. Update Step 6 and the general targeted-edit rule so scheduler turns, children, and other writer classes participate; do not hold it during surveys, model work, or scheduling calls.
- [x] Update the `rearm_on_touch.py` and `maintenance_fire_outcomes.py` state writers to acquire the shared lock and preserve their current targeted-update, no-op, drift, and error behavior. Map all other repository code paths that write scheduler state; readers remain lock-free.
- [x] Add hermetic lock tests for recorded metadata, bounded refusal with best-effort metadata, process-exit recovery from stale metadata, and parallel read-modify-write preservation. Open the lock sidecar with `O_NOFOLLOW`; check its opened descriptor is a regular file owned by the current user with one link before permission or metadata changes. Reject negative, non-finite, and over-two-second timeout inputs before creating or opening the lock path, while allowing shorter finite test limits. Keep the immediate nonblocking lock attempt, then check the monotonic deadline before each retry. Verify both rearm writers refuse without changing state on timeout and label timeout metadata as last-recorded diagnostics; cover `classify_with_listing` separately. Add the helper to the runtime script manifest and verify deployment closure.
- [x] Record the operator's approval in `docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md` by adding the exact answer “go on” and its scope to the existing answer record. Admission: expected catch is rare overlap among a scheduler turn, child, or touching session; false-positive cost is a skipped state write after a two-second wait, reported for the next turn; review by 2027-02-25. This lock replaces duplicated per-writer assumptions about a fresh reread being enough; it adds no state schema field or committed ledger.
- **Files:** `agents/skills/maintenance/state-file.md`, `scripts/runtime-scripts.list`, `scripts/scheduler_state_lock.py`, `scripts/rearm_on_touch.py`, `scripts/maintenance_fire_outcomes.py`, `scripts/test_scheduler_state_lock.py`, `scripts/test_rearm_on_touch.py`, `scripts/test_maintenance_fire_outcomes.py`, `scripts/test_deploy_runtime_helpers.py`, `docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md`

## Evaluation Criteria

- A successful queue append retains the selected target when `pending_dispatch` is occupied; a two-second lock timeout is the explicit exception and can leave the open target without queue priority or guaranteed later selection.
- Existing park contents and all queue entries present in the successful locked read are preserved in order, and the target appears at most once.
- A later queue-head evaluation applies the existing guard path to the retained target.
- A queue-append lock timeout is reported as a failed queue write; the target remains open outside `execution_queue`, has no reserved queue priority, and later selection is not guaranteed under ordinary D1 ordering. The turn does not claim it was queued.
- Queue entries remain plan paths; the ignored lock sidecar is the only new scheduler-state data artifact. The shared lock helper is deployed through the runtime script manifest. Every scheduler-state replacement uses the same two-second bounded lock.
- The lock helper refuses symlink, non-regular, wrong-owner, or multiply linked lock files before changing them; timeout values are finite and between zero and two seconds, and retries cannot acquire after the monotonic deadline. Timeout metadata is diagnostic and may be stale; kernel lock ownership is authoritative.

## Documentation Impact Assessment

No README or runtime-layout change. The changed behavior belongs to the maintenance decision and state-file contracts and their existing test suite.

## Review Scope

- **Must fix:** The occupied-slot quota and rate-pressure defers, the `execution_queue` writer description, idempotent append behavior, prompt and origin scope alignment, the shared state-write lock across all replacement writers, safe lock-inode validation, finite two-second timeout bounds, deadline checks before retries, accurate last-recorded metadata wording, and tests for preservation, decision stamp, lock contention, Step 6 carry-forward, listing-writer timeout refusal, and re-selection.
- **Plan-related extension policy:** Include both quota and rate-pressure deferrals. Do not include the separate automation mutation-emission failure, merge-lock holds, a second park slot, or a queue schema change. A merge-lock hold resolves D1 to D3 before plan selection, so no decided execution target is lost; the open plan remains eligible for a later turn.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_lock.py scripts/test_rearm_on_touch.py scripts/test_maintenance_fire_outcomes.py scripts/test_deploy_runtime_helpers.py -q`
- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q`
- `bash scripts/check-no-em-dash.sh touched`
- `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`
- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`

## Ship when

- The latest plan review record says `ready=yes` with zero unresolved blocking findings.
- The task is complete, focused validation passes, and the branch lands through the repository's `land_squash.sh` path.

## Origin dispositions

- `docs/history/backlog/2026-11-25-quota-deferred-dispatch-no-retention-on-occupied-park-slot.md`: consumed by this plan. Its quota and rate-pressure cases are retained here; the merge-lock case is already handled as a preselection lane hold, where D1 resolves to D3 before selecting a target and the open plan remains eligible on a later turn.
- `docs/history/backlog/2026-11-25-rearm-discharge-create-emission-loop.md`: deliberately open; this plan does not claim to resolve the runtime's failure to emit a decided automation mutation.

## Disposition of question file

- Resolution: operator.
- Operator answer: “Continue maintenance until no tasks remain or the five-hour limit is reached, then schedule the next run after the limit; the operator approved the shared short state-write lock with go on.”
- Deciding commit: the 2026-11-25 archive commit for this plan, which also removes this plan from the question file's `for:` list.
