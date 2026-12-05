# Plan: Reconcile recorded plan amendments in the task-span digest check

Backlog origin: docs/history/backlog/2026-12-03-task-span-digest-equality-no-amendment-path.md
Driving force: reliability
Surface: agents/skills/execute-plan/implementation-loop.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-task-span-digest-equality-no-amendment-path.md
Lean claim: no machinery added; implementation-loop.md net operative-text delta paid by tightening in the same file; the reconciliation arm composes existing surfaces only (the plan's own amendment record, the review record series, the manifest scope record)
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-task-span-digest-equality-no-amendment-path-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (eee249d8c)

## Terms

- Task-scope digest: the `task-span` sha256 line `scripts/plan_task_span.py --spans-only` derives for one task's span.
- Launch digest: the task-scope digest the pre-prompt scope record recorded at dispatch.
- Recorded amendment: the plan file's own record of a sanctioned mid-run plan change naming the task whose span changed, certified by the plan's review record series.
- Manifest scope record: the session manifest record carrying the plan digest, the task's `Files:` paths, and the launch digest.
- Reconcile: recompute the task-scope digest on the current plan bytes, adopt it as the derivation of record, and record launch and post-amendment digests together in the manifest scope record.

## Why

The Step 1.3 digest-equality requirement stops on any mismatch, written for the drift case (an outside actor changed the plan between launch and marking). A sanctioned mid-task amendment produces the same mismatch signature with the opposite meaning: the origin row witnessed a round-1 blocking finding force a certified amendment that changed Task 1's span, so the equality check could not hold, and the run could only proceed by improvising the both-digests manifest record with the amendment block and the round-2 certification as its witness. A bare stop either aborts certified work or invites silent exceptions, and no instruction distinguishes drift from amendment. The corpus already owns amendments authoring-side (the plans skill's update rule; the review record series certifies amended bytes), so the execution-side check only needs to read those existing records when they explain the mismatch.

## Gist & Examples

TLDR: the task-span digest check reconciles instead of stopping when the plan records the amendment that changed the task's span and its review record series certifies the amended bytes, keeping the bare stop for every other mismatch (driving force: reliability).

Before: a certified amendment changes Task 1's span; Step 1.3 recomputes the digest, sees a mismatch, and the rule as written stops without accepting the task; the run improvises an exception or aborts certified work.

After: the same mismatch reads the plan's amendment record and the certifying review round, recomputes the task-scope digest on the amended bytes as the new derivation of record, records both digests in the manifest scope record, and proceeds; a mismatch with no amendment record still stops.

Edge cases: a mismatch whose amendment record exists but whose certifying review round does not keeps the stop (both conditions are required); an amendment that does not name the task keeps the stop for that task; the archive-and-cleanup terminal receipt's full-plan digest contract is a different check and stays untouched.

## Outcome

A certified mid-task amendment reconciles in Step 1.3 instead of tripping a false stop.

- Both digest-equality sentences (the pre-light-boundary check and the Plan-file-edits preserve-task check) carry the same reconciliation arm: the plan records the span-changing amendment, the plan's review record series certifies the amended bytes, and the recomputed digest becomes the derivation of record with both digests in the manifest scope record.
- Any mismatch without the amendment record keeps the stop without accepting the task.

Gate delta: none unchanged; the arm narrows an existing check's refusal by reading existing records; it adds no gate, validator, refusal class, receipt, or state surface, and the amended sentences stay the admission record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The two digest-equality sentences sit in `agents/skills/execute-plan/implementation-loop.md` (the pre-boundary check and the Plan-file-edits preserve-task check), each reading "mismatch stops without accepting the task" (basis: the file read 2026-12-05).
- The plan's review record series and its highest-rN-authoritative rule are pinned by the plan format's `Plan review record` line (basis: `agents/skills/plans/plan-format.md` metadata block, read 2026-12-05).
- The plans skill owns plan amendments and their review (basis: `agents/skills/plans/integration-points.md` amendment entry, read 2026-12-05).
- The manifest scope record already exists as the pre-prompt record the launch digest lives in (basis: `agents/skills/execute-plan/implementation-loop.md` pre-prompt scope record paragraph, read 2026-12-05).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the arm fires only on both conditions (amendment record naming the task, certifying review round), and every other mismatch keeps the stop; the recomputed digest replaces the derivation of record exactly as the witnessed run recorded.
- simplicity: the two sentences gain one shared clause shape; net operative-text delta paid by tightening in the same file.

**Done when:**
- The pre-light-boundary digest-equality sentence carries the reconciliation arm: plan-recorded amendment naming the task plus certifying review round in the plan's review record series leads to recompute-adopt-record, not a stop. [class: IMPLEMENTATION_REQUIRED]
- The Plan-file-edits digest-equality sentence carries the same arm. [class: IMPLEMENTATION_REQUIRED]
- Any mismatch without the amendment record keeps the stop without accepting the task, stated beside each arm. [class: IMPLEMENTATION_REQUIRED]
- Payment lands in the same file: the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- Commit: `feat: reconcile recorded plan amendments in the task-span digest check`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/implementation-loop.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/plan_task_span.py`; the digest derivation is consumed as-is.
- `agents/skills/execute-plan/archive-and-cleanup.md`; its full-plan terminal-receipt digest is a different contract.
- The plans skill's amendment ownership (authoring-side update rule and review loop); consumed as the arm's evidence source, never edited here.
- The pre-prompt scope record's own paragraph; the record's shape is unchanged.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-task-span-digest-equality-no-amendment-path.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Add the recorded-amendment reconciliation arm to both digest-equality sentences

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/execute-plan/implementation-loop.md`

Primary class anchors:
- The pre-light-boundary digest-equality sentence and the Plan-file-edits preserve-task digest-equality sentence in `agents/skills/execute-plan/implementation-loop.md`

- [x] Both digest-equality sentences carry the reconciliation arm: a plan-recorded amendment naming the task whose span changed, plus a certifying round in the plan's review record series, leads to recompute on the amended bytes, adopt as the derivation of record, and record both digests in the manifest scope record. [class: IMPLEMENTATION_REQUIRED]
- [x] Each arm states the fallback: any mismatch without the amendment record keeps the stop without accepting the task. [class: IMPLEMENTATION_REQUIRED]
- [x] Payment lands in the same file: the two sentences are tightened so the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `feat: reconcile recorded plan amendments in the task-span digest check`
