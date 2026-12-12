# Plan: Make Unwritable Merge-Lock Roots Fail Fast

Backlog origin: docs/history/backlog/2026-12-11-docs-branch-sync-lock-ambiguous-in-sandbox.md
Driving force: efficiency
Surface: scripts/done-lock.sh, agents/skills/docs-branch/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-11-merge-lock-sandbox-write-check-machinery.md
Plan review record: .ai-playbook/reviews/2026-12-11-plan-review-merge-lock-acquire-unwritable-root-fails-fast-r*.md
Execution budget: 1.5h total, largest task 1h
Executed: yes (9b46765a3df2b39e64efb4c435bd92e74dbb085f)

## Terms

- **Merge-lock acquire:** the step that creates a shared lock before a repository change.
- **Lock root:** the directory that stores the shared merge lock.
- **Held lock:** an existing lock that another run owns.
- **Indeterminate result:** a result that cannot tell whether another run owns the lock.
- **Tool error:** a failure caused by the command's environment or operation.

## Why

A sandboxed documentation sync waited five minutes because merge-lock acquire treated an unwritable lock root as a possible held lock. It then returned an indeterminate result even though no other run held the lock.

## Gist & Examples

TLDR: Fail fast when the merge-lock root is unwritable, so a sync does not waste time waiting because of an environment error through the force of efficiency.

Before: the shell cannot create the merge lock under the root, but `merge-wait-acquire` waits and later reports an indeterminate result.

After: when merge-lock creation fails and no lock exists, `merge-wait-acquire` reports that the shell cannot write the lock root and returns a tool error before waiting. A real held merge lock keeps its current result. The done-lock commands keep their current behavior.

Edge cases: an ambiguous merge-lock failure that is not caused by an unwritable lock root keeps its existing behavior. Done-lock behavior is unchanged. The error tells the operator to run outside the sandbox or allow writes to the lock root.

## Outcome

A documentation sync reports an unwritable merge-lock root before it waits for a lock that does not exist, while the done-lock commands keep their current behavior.

- An unwritable root produces a clear tool error before the merge-lock wait loop.
- A merge lock held by another run keeps the existing held-lock behavior.
- Documentation tells the operator how to resolve the sandbox restriction.
- The done-lock commands keep their current acquire behavior.

Gate delta: Add one fail-fast writability check to the merge-mode branch of the shared acquire function. Witness: the answered operator question approving the 2026-12-11 incident fix. Expected catch: sandboxed merge-lock acquires whose root is unwritable. False-positive cost: one permission check after merge-lock creation fails. Review by 2027-03-11. Done-lock acquire behavior stays unchanged. Remove no check or field; add no blocking gate, record, or protocol layer.

## Assumptions

- assume the shared acquire function can limit the new check to merge mode; basis: `scripts/done-lock.sh` selects the lock mode before calling `try_acquire`.
- assume the existing self-test is the right home for the regression; basis: the prompt identifies the built-in self-test harness, and the script exposes `selftest`.
- assume documentation can point to the sandbox remedy without adding a new workflow; basis: the approved question names the two remedies.
Decision points requiring a grill: Add the fail-fast check and regression case and document the remedy (decision, source: operator answer `1` in `docs/history/questions/answered/2026-12-11-merge-lock-sandbox-write-check-machinery.md`; date: 2026-12-11; sections: Outcome and Task 1).

## Evaluation Criteria

**Quality dimensions:**
- Correctness: an unwritable merge-lock root returns a tool error before the merge wait loop.
- Compatibility: done-lock behavior and held-lock and other ambiguous merge outcomes remain unchanged.
- Clarity: the sync instructions name the lock root and the remedy.

**Done when:**
- The built-in self-test has a merge-command regression for an unwritable merge-lock root and passes.
- The regression confirms that the done-lock acquire path keeps its current behavior.
- The fail-fast result names the lock root and tells the operator the shell cannot write it.
- The docs-branch sync instructions explain that the sync must run outside the sandbox or the operator must allow writes to the lock root.

**Ship when:** none stated.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:**
- `scripts/done-lock.sh` (Task 1)
- `agents/skills/docs-branch/SKILL.md` (Task 1)

**Tests:**
- The script's built-in self-test in `scripts/done-lock.sh` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above only when causally related to this plan.

**Out of scope; reject unless plan-related:**
- Other lock commands and lock namespaces; reason: the incident and approved scope concern merge-lock acquire only.
- Lock location, mutual-exclusion rules, and wait duration; reason: the question rejected those alternatives.

## Validation Commands

```bash
scripts/done-lock.sh selftest
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh touched
```

### Task 1: Fail fast on an unwritable merge-lock root

Context surface: the plan's Terms, this task, and the scope and invariants in `## Assumptions`.

Files:
- `scripts/done-lock.sh`
- `agents/skills/docs-branch/SKILL.md`

Primary class anchors:
- `try_acquire` in `scripts/done-lock.sh`

- [x] Before the code change, add a built-in self-test regression that runs `merge-wait-acquire` against a read-only lock root and expects the approved `tool_error` message; run it and confirm RED because the current path returns `indeterminate`. Bound the wait in the fixture so the regression does not repeat the five-minute incident delay. [class: REPOSITORY_TEST]
- [x] In `try_acquire`, apply the new check only in merge mode when merge-lock creation fails and no lock directory exists; report the root path and that the shell cannot write it, then return `tool_error` before the merge wait loop. Preserve held and other ambiguous merge behavior and leave done-lock behavior unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the same regression and confirm GREEN with `OUTCOME: tool_error` before any wait; confirm the built-in done-lock cases keep their current behavior. [class: REPOSITORY_TEST]
- [x] Add one sentence to `agents/skills/docs-branch/SKILL.md` Step 2 telling the operator to run outside the sandbox or allow the lock root. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the built-in self-test and the documentation hygiene and em-dash checks. [class: REPOSITORY_TEST]
- [x] Commit: `fix: fail fast on unwritable merge-lock roots`

## Disposition of migrated backlog items

- Completed and removed the origin row `docs/history/backlog/2026-12-11-docs-branch-sync-lock-ambiguous-in-sandbox.md` in this archive commit.

## Disposition of question file

- Question: `docs/history/questions/answered/2026-12-11-merge-lock-sandbox-write-check-machinery.md`
- Resolution: operator.
- Operator answer: `"1"` (approved the merge-lock root write check).
- Deciding commit: this completed-plan archive commit (`exec: complete unwritable merge-lock root fix`, 2026-12-12).
- Question file disposition: kept in `answered/`; it records the machinery approval and is cited by this archived plan.
