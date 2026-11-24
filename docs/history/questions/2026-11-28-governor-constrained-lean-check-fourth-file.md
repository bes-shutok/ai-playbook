---
asked: 2026-11-28
for:
  - docs/history/plans/2026-11-26-governor-constrained-defer-doctrine-conflict.md
answer: ""
---
# Question: May the governor plan's landing keep its reviewed fourth changed file outside the plan's declared file list?

## Options

1. **Keep the run branch as landed on its own tip (recommended).** The fourth file is the runtime overlay twin of the plan's own obedience clause, both review lenses called it required for the plan's outcome, and keeping it avoids a known-defective partial landing; cost: the plan's declared file list stays narrower than its true change set.
2. **Revert the fourth file before landing.** The landed delta then matches the declared list exactly; cost: overlay readers still defer constrained work and the demoting plan lands with its outcome unachieved at that reader.
3. **Amend the plan's declared file list, re-review, and land.** The list then names all four files; cost: one more focused review round and a longer tail before the fix lands.

## What happened

- The governor demotion plan (three declared skill files) was executed on the run branch (tip 827e59ba9, archive commit included).
- The first review round found the plan's demotion incomplete: the runtime overlay's obedience command still deferred constrained work, and both review lenses required a qualifying edit to agents/skills/maintenance/zcode-quota-effort.md as part of the outcome.
- That edit is in the branch delta, so the landing touches four files while the plan declares three.

## Why it matters

The landing is blocked on a mechanical file-list check while the review content that justified the fourth file already passed; without an answer the fix stays unlanded and constrained-class pressure keeps deferring eligible work for overlay readers.

## What I tried

- The landing lean check refused with measured values (ask condition A5): needs-operator lean-check, plan docs/history/plans/2026-11-26-governor-constrained-defer-doctrine-conflict.md, extra file agents/skills/maintenance/zcode-quota-effort.md, reason outside the plan surfaces; the branch was kept and the worktree deleted per the stopped-landing rule.
- The D-17 continuation suite (14 passed + 16 subtests), the byte-budget gate (0 blocking breaches), and the public hygiene scan all pass at the branch tip; the fourth file is the only surface-list delta.
- Both round-one review lenses independently marked the fourth-file edit blocking-required for the plan's outcome; the post-fix rounds passed over the full four-file delta.

## Examples

- Keep: main gains the full demotion at four sites; the plan's file list reads three; a later reader diffing list against landing sees one extra file, explained by this question.
- Revert: main gains a three-file demotion whose overlay twin still defers; the witnessed Before behavior survives at that reader.

## Words used

- `lean check`: the landing gate that compares a landing's changed files against the plan's declared file list and refuses with a needs-operator line on extras.
- `twin site`: the runtime overlay file that repeats the quota-leg obedience command for this runtime.
- the run branch: the execution branch named in What happened that this question's plan ran on, kept unlanded for the operator.
- A5: the landing lean check ask condition of the root-cause skill; it routes a landing blocked by the lean check into this question file with the measured values.
