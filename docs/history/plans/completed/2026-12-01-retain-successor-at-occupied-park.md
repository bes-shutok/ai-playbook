# Plan: Keep an Execution Successor When Another Session Owns the Park

Backlog origin: docs/history/backlog/2026-11-24-pending-dispatch-single-value-collision.md
Driving force: efficiency
Surface: agents/skills/maintenance/template-execution.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/state-file.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: cf39e8c4a, 5a5e9bac3
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-01-plan-review-retain-successor-at-occupied-park-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (d6d88d5f0 pre-squash tip)

## Terms

- Dispatch park: the scheduler's single retained action and its matching payload.
- Successor: the execution plan selected by a finishing child for later dispatch.
- Execution queue: the scheduler's existing path list for eligible execution plans.

## Why

A finishing execution child selected a successor while an audit already occupied the dispatch park. The successor was left in a memory note with no durable path to normal dispatch. The current child template still tells the child to write the slot at setup and on refusal.

## Gist & Examples

TLDR: Retain a selected execution successor in the existing queue when a peer owns the dispatch park, so both actions remain available efficiently.

Before: a foreign park and its payload occupy the slot, and the next execution target can be lost when chaining cannot run.
After: the child preserves the existing park and queues the successor path for fresh selection under existing guards.
Edge cases: an already queued path is deduplicated, a lock timeout writes nothing, and a delayed success cannot clear a park replaced by another writer.

## Outcome

Make the existing successor write honor the slot's owner and retain an eligible execution plan for a later scheduler turn.

- A foreign park and its payload survive a collision and delayed completion byte-for-byte. The existing independent discharge duty can still act on the peer park if admitted.
- The next normal execution pass can select the retained target through the current queue, claims, readiness and quota rules.

Gate delta: replace the unconditional successor park write and duplicate failure-tail write with the existing lock-protected park or execution queue path. No new queue, note type, reader, retry, field or blocking gate.

## Assumptions

- The origin reports an execution successor colliding with an audit park. Existing writers for authoring, audit, re-triage and re-arm remain outside scope.
- The existing state-file `execution_queue` contract already allows a finishing execution child to prepend a successor. D1 reads and validates the head again.
- Commit `cf39e8c4a` supplies the related occupied-slot queue precedent for scheduler turns and the shared state lock. It did not replace the child template's unconditional park write.
- The recorded operator approval for a structured demotion note in `docs/history/questions/2026-11-29-pending-dispatch-demotion-record.md` permits growth. This plan uses the existing queue for the path-only execution successor and does not rely on that approval. Commit `c08dcfa42` records option 1 as permission for a broader mechanism. Its witness is the execution successor and no other actor's retention behavior is decided here. A queued path is selected afresh using the next turn's live timing and quota.

Decision points requiring a grill: retain the witnessed execution successor via the existing execution queue, maintenance-selected standing authorization 2026-12-01, Task 1.

## Standing constraints

- The existing state lock covers the reread, ownership decision and targeted edit. Do not hold it across provider calls.
- Retain the current dispatch and retry bounds. A queued-only outcome creates no payload copy, dispatch request or extra child attempt.
- After execution, close the witnessed successor origin under Plan Lifecycle. Preserve the answered question as standing authorization in the answered archive if its last link is removed. Do not mark the broader option implemented.

## Evaluation Criteria

**Quality dimensions:**

- State preservation: a peer's park and payload survive both the first collision and late completion.
- Work conservation: the execution queue retains the distinct plan exactly once and the normal lane can reconsider it.

**Done when:**

- Scratch state replay covers the occupied and free slots, a peer replacement, a duplicate queue item, and lock refusal. Existing focused tests and hygiene checks pass.

**Ship when:**

- The changed instructions reach the execution runtime through the existing deployment procedure.

## Review Scope

**Explicit must-fix:** the following paths own successor retention.

**Production code:**

- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/state-file.md` (Task 1 writer references)

**Tests:** none declared. Run existing lock and continuation suites and replay the recorded scenarios in scratch.

**Plan-related extension:** include regressions in the touched successor handoff and its existing consumer.

**Out of scope; reject unless plan-related:** changing the scope of general park writers, new queue formats, or mutating a live carrier to validate the change.

## Validation Commands

Capture `TASK_BASE` before editing the task-owned files.

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_lock.py scripts/test_maintenance_d17_continuation_scenarios.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$TASK_BASE" -- agents/skills/maintenance/template-execution.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/state-file.md
bash scripts/scan-public-hygiene.sh
git diff --check "$TASK_BASE" -- agents/skills/maintenance/template-execution.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/state-file.md
```

### Task 1: Own the park or retain the path in the execution queue

Context surface: Terms, Standing constraints, `execution_queue` in the State file, D1 queue and priority ordering, and ZCode successor dispatch.

Files:

- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/state-file.md`

- [x] Given a child with a selected successor and a foreign audit park, expects the locked decision to preserve the park and payload and prepend the plan to the existing queue if absent. When the current execute park already retains the same live target, including a quota-pause resume, keep that pair without adding a generic queue entry. A guarded next execution pass sees a distinct queued path. A held or no-longer-open path follows D1's existing skip or pop rule.
- [x] Given an empty slot, expects the existing paired park and single successor attempt. A definitive launch failure retains the owned pair if it still stands. If the slot was cleared or replaced, preserve its current value. Queue the still-open, eligible successor unless an exact live park, an existing queue entry, a verified dispatch or a landing already covers it. A displacement note or orphaned payload alone does not count. An unverified launch follows current verification and recovery without adding a second candidate. A verified launch records its child under the existing append and trim rule, even if a replacement prevents park cleanup. It clears only the same recorded pair and pops a queue head only when it matches the dispatched target under lock. Capture the exact park object and paired payload identity at the initial edit and compare them under the existing lock before clearing. Missing or ambiguous ownership leaves the pair standing. Keep cleanup serialized with that comparison and the verified clear, since the payload key is reused by another writer parking the same target on the same date. A replacement keeps its slot and payload.
- [x] Given a path already queued, expects no duplicate and existing order retained. Given a lock timeout, expects no mutation or claim of retention and an accurate report.
- [x] Replay both competing writers using a scratch state and payload. Compare the current and proposed actions at the initial park, failed-attempt tail and success clear. Verify the following D1 pass recognizes the queued path without a parked payload copy. Include same-target same-date replacement and definitive failure after the original pair was cleared, including a displacement note with no dispatchable record. Also replay occupied slot with no verified parent. Queue retention leaves carrier liveness to the existing independently guarded re-arm or continuation duty and is not evidence that the carrier is armed. Replay the independent Closing park discharge duty: a primitive-capable child can discharge an admitted peer pair with its own guard and fresh identity checks, and a child unable to discharge leaves it standing.
- [x] Replace the duplicate park-first text in ZCode successor dispatch and Successor park-first ordering with one rule in the child template and a pointer in the ladder. Replace the child's later unconditional write with a reference to the already-recorded owned disposition. In the state-file writer list and the pending-dispatch and pending-rearm paragraphs, replace references to the retired second write with pointers to the child-owned disposition. Preserve the execution queue's documented writer and pop rules, and all existing re-arm and closing-discharge behavior.
- [x] Run the validation commands and compare each edited file's byte count with the pre-change baseline.
- [x] Commit: `maintenance: preserve the owner's park and queue the execution successor`

## Disposition of question file

Resolution: lean. The answered question docs/history/questions/2026-11-29-pending-dispatch-demotion-record.md named this plan's origin row as its last live for: entry; this run's archive change deletes that origin, so per the plan's standing constraint the answered question moves to docs/history/questions/answered/ in the same change as standing authorization. Deciding commit: d6d88d5f0 (exec/retain-successor-at-occupied-park-t1 pre-squash tip; this plan lands as its run squash commit on main).
