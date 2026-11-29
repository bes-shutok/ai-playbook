# Plan: Stack Review Round Safety and Follow-ups

Backlog origin: `docs/history/backlog/2026-11-20-stack-review-round-helper-follow-ups.md`
Driving force: code-quality
Surface: `scripts/stack_review_round.sh`, `scripts/OUTCOME_CONTRACT.md`, `agents/skills/execute-plan-stack/SKILL.md`, `agents/skills/receiving-review/SKILL.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-11-29-stack-review-followups-harness-growth.md`
Plan review record: the review series `.ai-playbook/reviews/2026-11-30-plan-review-stack-review-round-helper-follow-ups-r*.md`
Execution budget: 2h total, largest task 1.5h
Executed: yes (40542b578 pre-squash branch tip)

## Terms

- **Recorded chain**: the published stack's ordered branch names from its run record, lowest branch first.
- **Recorded base**: the base commit SHA recorded for one task branch in that run record.
- **Backup ref**: the local `refs/stack-review-backup/<branch>` reference holding a descendant's tip before the restack begins.
- **Old boundary**: the recorded base commit after which the descendant's own commits are replayed.
- **Reply-only round**: a review round where no code change is needed, so no restack, retest, push, or description refresh occurs before the reply.
- **Method C**: the explicit `git rebase --onto` method owned by `update-stacked-branches`; the helper keeps its mechanics and hard rules.

## Why

The helper checks each link immediately before replay and restores branch references without restoring the checked-out index or worktree. A wrong later link can therefore be detected after an earlier branch changed, and a refusal can leave staged work behind. The cause census returned 10 related records across the changed surfaces (four on the outcome-contract surface), so T1 fired; the operator approved the full follow-up scope and its harness growth in the answered question.

## Gist & Examples

TLDR: preflight and restore stack review rounds, improving code quality by preventing partial local state after a refusal and clarifying the reply-only path.

**Before (today):** Given the ordered chain `branch-a, branch-b`, if `branch-b` is based on the wrong recorded parent, the helper can replay `branch-a` before it notices the mismatch at `branch-b`. On refusal, the branch reference may return to its backup while the checked-out index and worktree still show staged changes, and the caller can remain checked out on a descendant branch. A multi-edit test can also pass while the printed affected branches are in the wrong order.

**After (this plan):** The caller supplies each branch's current recorded base from the stack run record. The helper checks the whole chain and a clean starting worktree before creating backups or replaying; after a later failure it restores every changed reference, the caller's original checkout target, and the checked-out index and worktree. Focused fixtures pin the refusal and outcome edges. The round documentation also permits a reply-only path when no code change is needed, refreshes recorded identities after a successful restack and verified push, and keeps replies, thread resolution, and description refresh with their owning skills.

**Edge cases:** a wrong chain order; a supplied old boundary that is an ancestor but not the recorded base; an initially dirty worktree; a refusal after at least one successful rebase while the caller began on either a symbolic branch or detached `HEAD`; a restore operation that itself fails; a push lease read failure mixed with another branch refusal; and a no-code-change reply round with no push.

## Outcome

A refused stack review round preserves the saved local chain state and sends each review action to its documented owner.

- An incoherent or wrong-base chain is refused before any backup reference or branch rewrite.
- A later refusal restores branch references, the caller's original checkout target (symbolic branch or detached `HEAD`), the checked-out index, and the worktree to the saved state; a failed restore is reported as a tool error.
- Fixtures pin affected-branch order and the push lease indeterminate outcome.
- A reply-only round does not require a push, while a round that pushes still verifies the push before replying.

Gate delta: replace the late ancestry-only check with whole-chain recorded-base preflight and refuse a dirty starting worktree; a failed restore reports `tool_error`; remove only the late ancestry-only check; add no schema field, validator, ledger, or blocking review layer; existing review-plan certification remains. The answered question `docs/history/questions/2026-11-29-stack-review-followups-harness-growth.md` approves the growth; expected catch is one per malformed or dirty affected restack (rare); false-positive cost is one refusal before replay; review date 2027-02-28.

## Design Invariants (CR Guard)

- Preserve Method C as the restack method of record, including backups before a tip rewrite, conflict abort and restore, protected-branch refusal, and per-link parentage verification. Rationale: the completed parent plan selected Method C as the shared mechanical contract.
- Keep the helper responsible for mechanics and `execute-plan-stack` responsible for workflow order. Rationale: the completed parent plan introduced that owner split.
- Preserve the helper's four `OUTCOME` values and final-line contract. Rationale: callers rely on the shared outcome vocabulary; this plan adds a register row, not a new vocabulary.
- Keep active stack-run fixes on the existing `update-stacked-branches` hand-off. This plan covers post-publish review-fix rounds only.
- Keep personal and pet project work local. No remote operation is part of implementation or validation.

## Assumptions

- assume the stack run record remains authoritative for the ordered branch chain and each task's current base/head; after a successful post-publish restack and verified push, refresh the recorded identities before another review round reads them. Basis: `execute-plan-stack` records these values per task, and its round procedure owns the refresh.
- assume the helper can receive the recorded base SHA for every descendant through its local command-line input; basis: the round caller already reads the same run record to supply the ordered chain.
- assume the helper refuses a dirty starting index or worktree before a `git reset --hard` recovery can erase user changes; basis: the restore operation is permitted only for changes made by this helper.
- assume `github-pr-workflow`'s existing `With execute-plan-stack` integration remains the reciprocal description-refresh owner; basis: its Integration Points section already defines the stack consumer relation.
- assume the raw Phase 3 code-review record is absent from the canonical review home and the origin row is its consolidated actionable record; basis: searches of `.ai-playbook/reviews/` and `docs/tmp/` found no such review record, and every listed behavior was checked against the implementation commit and current source.

Decision points requiring a grill: the complete growth-bearing follow-up scope, including the preflight checks, outcome-contract row, and integration links, was approved by the operator in `docs/history/questions/2026-11-29-stack-review-followups-harness-growth.md` on 2026-11-29; affected sections: Task 1, Task 2, Gate delta. On 2026-11-30, the operator directed this plan to follow `.ai-playbook/facts.md`'s `focused-never-full` policy; the conflicting AGENTS instruction is tracked in `docs/history/backlog/2026-11-30-agent-test-policy-conflict.md`.

## Standing constraints

- Keep Method C and its hard rules as the source of truth for restacking.
- Execution selects supporting test paths, fixture wiring, and exact task commands from repository evidence; the plan does not predict them.
- The project test policy owns which tests run. The helper scopes or reports commands but does not invent project commands.

## Evaluation Criteria

**Quality dimensions:**
- correctness: invalid chain/base and dirty-start cases refuse before mutation; later failures restore the full local state, including the caller's checkout target; a subsequent code-changing round uses refreshed recorded identities.
- outcome consistency: every modeled result has the correct final outcome line, and indeterminate dominates a multi-branch result when any branch cannot be verified.
- workflow clarity: code-change rounds verify pushes before replies; no-code-change rounds can reply without a push; description refresh follows pushed heads.

**Done when:**
- Every source finding in the origin row maps to an observable acceptance scenario and the selected fixtures pass.
- The outcome register and both skill documents agree with the helper's command inputs and round ownership.
- The focused regression checks selected from repository evidence, the touched em-dash scan, and the public-hygiene scan pass for the implementation delta.

**Ship when:**
- None. The plan changes local scripts and workflow documentation only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/stack_review_round.sh` (Task 1)

**Tests:**
- Execution selects supporting fixtures from repository evidence for Task 1; exact test paths and identities are not predicted.

**Documentation:**
- `scripts/OUTCOME_CONTRACT.md` (Task 2)
- `agents/skills/execute-plan-stack/SKILL.md` (Task 2)
- `agents/skills/receiving-review/SKILL.md` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop it as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/update-stacked-branches/SKILL.md`; Method C remains its existing contract and owner.
- Any active stack-run workflow step; its existing `update-stacked-branches` hand-off is unchanged.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
```

### Task 1: Preflight and restore stack restacks safely

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/stack_review_round.sh`

Primary class anchors:
- `cmd_restack` in `scripts/stack_review_round.sh`
- `restore_chain_from_backups` in `scripts/stack_review_round.sh`
- `cmd_affected` in `scripts/stack_review_round.sh`
- `cmd_push_leases` in `scripts/stack_review_round.sh`
- `finish_severity` in `scripts/stack_review_round.sh`

- [x] RED: Given a wrong chain order or an old tip that is an ancestor but not a descendant's recorded base, expects refusal before any backup reference, checkout, or rebase; given a valid chain whose branch contains multiple commits, expects the descendant's own commits to replay without replaying its parent's commits. [class: REPOSITORY_TEST]
- [x] RED: Given a dirty starting index or worktree, expects refusal before mutation and preservation of the caller's changes; given a parentage refusal after an earlier link replayed, expects every changed ref, the caller's original checkout target (symbolic branch or detached `HEAD`), and the checked-out index/worktree restored from backups; if restoration itself fails, expects the failed path named and `OUTCOME: tool_error`. [class: REPOSITORY_TEST]
- [x] RED: Given multiple edited branches, expects the complete affected set in recorded chain order; given a push lease read failure, expects that branch named and no push for it; given that read failure plus a modeled refusal on another branch, expects all branch evidence and `OUTCOME: indeterminate`. [class: REPOSITORY_TEST]
- [x] Write the minimal implementation: require one current recorded-base input for each descendant, preflight the complete ordered chain and clean starting tree before backup refs or rewrites, preserve Method C replay and parentage checks, and restore the checked-out index/worktree and original checkout target after restoring refs. [class: IMPLEMENTATION_REQUIRED]
- [x] GREEN: Given every RED scenario above, expects the observed result and final outcome to match the acceptance contract while ordinary amend and appended-fix rounds still succeed. [class: REPOSITORY_TEST]
- [x] Commit: `fix: preflight and restore stack review restacks` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Register the contract and clarify round handoffs

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/OUTCOME_CONTRACT.md`
- `agents/skills/execute-plan-stack/SKILL.md`
- `agents/skills/receiving-review/SKILL.md`

- [x] Add the helper to the decision-script register with its existing four outcomes, local input assumptions, restore failure behavior, and metadata-mode exception; keep the shared vocabulary unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the published-stack round procedure to pass current recorded bases from the run record, refresh the recorded base/head identities after a successful restack and verified push, route replies and thread resolution to `receiving-review`, route description refresh after verified pushes to `github-pr-workflow`, and describe the refresh as an action rather than a helper subcommand. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a review disposition that needs no code change, expects a reply-only path with no push or description refresh required; given a round that pushes, expects replies only after push verification and descriptions refreshed after the pushed heads are verified. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a successful code-changing round that restacks and verifies its push, expects the run record to hold the verified current base/head identities before the next round; given a subsequent code-changing round, expects it to supply those refreshed bases and pass preflight. [class: IMPLEMENTATION_REQUIRED]
- [x] Add the reciprocal `execute-plan-stack` consumer entry to `receiving-review`'s Integration Points and make its reply-order sentence conditional on a push occurring; preserve target-thread verification for every reply. [class: IMPLEMENTATION_REQUIRED]
- [x] After both tasks, run `bash scripts/check-no-em-dash.sh touched` and `bash scripts/scan-public-hygiene.sh`; expect both repository gates to pass. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: clarify stack review round handoffs` [class: IMPLEMENTATION_REQUIRED]
