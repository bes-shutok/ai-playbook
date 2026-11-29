---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-20-stack-review-round-helper-follow-ups.md
  - docs/history/plans/2026-11-30-stack-review-round-helper-follow-ups.md
answer: "Q5 ok"
---

# Question: May the stack review helper fixes add net new lines to the helper, its contract register, and two skill documents?

## Options

1. (Recommended) Approve the growth: all follow-up fixes land, including the new pre-flight checks, the register row, and the two missing integration rows; the cost is roughly thirty new non-test lines across the helper script, the contract register, and two skill documents, and the review rounds challenge each addition.
2. Split the item: land only the fixes that replace or delete lines, such as the restore reset and the wording fixes, and re-file the growth-bearing checks as a new item; the cost is that the wrong-order replay refusal and the missing test fixtures keep waiting.
3. Decline: close the backlog item as not important now; the cost is that a refused restack can still leave the checked-out branch with staged changes, and the silent-regression risk stays.

## What happened

Backlog row docs/history/backlog/2026-11-20-stack-review-round-helper-follow-ups.md (filed 2026-11-20, re-triaged 2026-11-25 with the helper unchanged since filing) names the follow-up fixes for scripts/stack_review_round.sh, the published-stack review round helper: the restore arm of the restack subcommand calls `git update-ref` only, so a witness or parentage refusal mid-replay leaves the checked-out chain member with staged changes (witnessed: a wrong-order probe left `M a.txt` staged on the checked-out branch); the wrong chain order surfaces only after link 0 already replayed; the parentage-failure arm, the ls-remote read-failure arm, and the indeterminate-dominates aggregation have no suite fixtures; scripts/OUTCOME_CONTRACT.md has no register row for the helper; the round section of agents/skills/execute-plan-stack/SKILL.md lacks an integration row toward receiving-review and carries a step label that reads like a helper subcommand; agents/skills/receiving-review/SKILL.md states "Replies post only after the push verifies" unconditionally although a reply-only round has no push.

The authoring pick ran the cause check today: the trigger census prints `seen: 4` for scripts/OUTCOME_CONTRACT.md (four rows and plans touching the register in 60 days), so the recurrence trigger fires, and the lean option test fails: every option that fixes the named defects adds net non-test lines on harness surfaces (the helper script, the register, and the two skill documents all live under scripts/ or agents/).

## Why it matters

Without the question answered, the fixes cannot land as a lean plan: the loop's lean rule forbids a self-approved harness-surface growth, so the item stays held and the witnessed staged-tree desync after a refused restack stays possible. The missing fixtures also mean the helper's refusal arms can regress without the suite noticing.

## What I tried

The cause pass framed the expected behavior (a refused restack leaves every touched branch clean at its backup; chain-order incoherence refuses before any replay), listed the earlier fixes on the register surface (four in 60 days; each landed a per-script row or reading, none added the missing wiring), and ran the lean tests: the fix sits at cause level and adds no gate or validator, but its net non-test line change on harness surfaces is positive, so the lean option test fails and ask condition A1 applies. No deleting option exists for the missing checks themselves: the checks are absent, so there is no mechanism to remove; the only line-neutral pieces are the restore reset swap and the two wording fixes.

## Examples

Option 1 before: a refused restack leaves `M a.txt` staged on the checked-out branch; after: the restore arm resets the checked-out member to its backup and the suite pins it. Option 2 before and after: the restore reset lands, the staged-tree desync closes, but a wrong-order chain still replays link 0 before refusing. Option 3: today's behavior stays.

## Words used

- restack: the helper subcommand that replays a chain of dependent branches onto an amended branch, restoring backups when any link refuses.
- lease push: a forced push guarded by the remote tip read immediately before the push, so a concurrent remote change refuses the push.
- register row: the line in scripts/OUTCOME_CONTRACT.md that declares a decision script's exit contract under the outcome contract.
- harness surfaces: paths under agents/ or scripts/ (test files excluded) and `AGENTS.md`; the lean rule limits net new non-test lines there.
- lean test: the root-cause gate's four conditions that let a fix land without an operator question; one condition requires zero or negative net non-test line growth on harness surfaces.
- T1: the recurrence trigger; it fires when the trigger census counts three or more items touching one surface in 60 days.
- A1: the ask condition that fires when no lean option fixes the cause because the fix must grow the harness.
- integration row: the bullet in a skill's Integration Points section that names another skill and splits the work between them.
- `git update-ref`: the low-level git command that moves a branch ref without touching the working tree; using it alone is why the checked-out branch kept staged changes.
- `M a.txt`: the git status line showing a file with staged modifications, the witnessed residue of the refused restack.
- `seen: 4`: the trigger census output counting four items that touched the register surface in the last 60 days.
