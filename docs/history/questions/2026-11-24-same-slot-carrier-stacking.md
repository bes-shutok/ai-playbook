---
asked: 2026-11-24
for:
  - docs/history/backlog/2026-11-24-same-slot-carrier-race-third-witness.md
  - docs/history/plans/2026-11-29-carrier-select-next-parallel-create-window.md
answer: "List before arming (2026-11-25, interactive): every scheduling ask pays a lookup covering at least the live claim branches and worktrees, and the automation listing, so same-slot twins stop racing and the witnessed wasted-window cost goes away. This retires the standing no-lookup preference; the operator will drop the don't-look-up-duplicates phrase from future asks on the stated condition that a duplicate at work time never forces a stand-down while other eligible work remains - the fired session skips the claimed task and selects the next available one, which is the standing availability-pass and branch-claim consult behavior, and a stand-down stays correct only when no eligible work remains at all. The original intent - sessions should not stand down merely because another session appears to own the work - is preserved on the other leg too: the operator personally clears stale branches and worktrees, so a live claim the lookup finds is genuine coverage, not stale residue. Answered interactively 2026-11-25."
---
# Question: Should the scheduler keep stacking same-slot carrier asks without a duplicate lookup, accepting the redundant-session races?

## Options

1. **Keep stacking (recommended).** Every scheduling ask arms a fresh carrier without listing live ones, and the races' destructive edge stays covered by the run-side rule that re-derives claim state from disk immediately before any claim-sensitive action. Why recommended: this matches the standing preference on record that repeated asks arm fresh carriers without a lookup pass, and all three witnessed races resolved without losing work. Cost: a redundant session can spend its whole window evaluating a lane its twin already owns.
2. **List live carriers before arming.** Each scheduling ask pays one automation listing, and a live carrier covering the ask's window and mandate is patched or reported instead of stacked. Cost: every ask pays the lookup the standing preference declined, and arming gets slower.

## What happened

On 2026-11-24 at 22:00 the repository's author carrier and its same-slot twin fired together (carriers armed without a duplicate-lookup pass per the standing preference). Both sessions walked the queue's single entry; the twin's session claimed it at 22:05 (plan branch plus authoring worktree), while the second session had already completed its Pass 1 evaluation and prepared a decline that would have deleted the entry file and five origin rows. A disk re-check immediately before acting found the fresh claim, and the session skipped instead; the walk ended with no plan, no decline, and no question file. This is the third same-slot race in 60 days; the lessons corpus records the 2026-10-18 and 2026-11-16 races, and all three resolved through work-time disk re-derivation without losing work.

## Why it matters

The stacking preference makes same-slot races a recurring operating condition, not an accident. So far the run-side discipline has held every time, so the witnessed cost is redundant sessions' spent quota windows, not lost work; the question is whether that trade stays acceptable now that it has a third witness, or whether arming should pay the lookup.

## What I tried

The recurrence trigger fired (seen: 5 for the scheduling surface by the repository counter), so the cause pass ran. The cause is the standing no-lookup arming preference itself: same-slot twins are armed by design, so every twin pair reruns this race. No lean option removes the redundant-session cost, because only arm-time de-duplication does, and that is exactly the lookup the preference waived; a duty sentence forcing an action-time availability re-check would add machinery whose only witnesses are this repository's own races, which the admission protocol does not accept. The alternative reading, that the run-side re-check is already the fix, does not hold: it prevents destruction but not the spent window, and it is already recorded. So the ask condition holds (no lean option fixes the cause), and this file replaces the fix.

## Examples

- Option 1: the next twin pair races the same way, one session skips on the fresh claim, the redundant window is the only cost; this file's answer records the acceptance.
- Option 2: the next ask lists live carriers first and patches or reports instead of stacking; twins stop firing together, at one listing per ask.

## Words used

- **scheduler**: the maintenance loop sessions that survey the queue and arm or run carriers.
- **carrier**: a scheduled automation task (one-shot or recurring) that fires a session.
- **same-slot**: two carriers whose fire times coincide (twins).
- **duplicate lookup**: listing existing automations before arming to check whether a live carrier already covers the ask.
- **standing preference**: the operator's recorded decision that repeated asks arm fresh carriers without a lookup pass.
- **redundant session**: the twin whose walk finds the entry already claimed and spends its window without producing work.
- **run-side rule**: the discipline of re-deriving claim state from disk immediately before acting (the branch-is-claim check and the availability pass).
- **claim**: ownership of a queue entry or plan, marked by a live plan branch or authoring worktree.
- **availability pass**: the authoring walk's second pass, which makes an entry with a live claim branch or worktree unavailable.
- **Pass 1**: the authoring walk's first pass, which evaluates decline rules on every queue entry.
- **decline**: deleting a queue entry file and its origin rows in one commit when a decline rule fires.
- **origin rows**: the backlog rows a queue entry was filed from.
- **plan branch**: the branch named for the plan's slug that marks a plan as claimed.
- **authoring worktree**: the working checkout an authoring session creates beside the claim branch.
- **window**: the five-hour provider quota window a session works inside.
- **recurrence trigger**: the root-cause trigger that fires when a surface has three or more records in 60 days.
- **seen**: the repository counter for how many rows and plans name a surface in 60 days.
- **cause pass**: the structured root-cause procedure that runs when a trigger fires.
- **lean option**: a fix that passes the four lean tests: fixes at cause level, adds no machinery, net non-test lines on harness surfaces zero or less, changes only the plan's surfaces.
- **machinery**: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence.
- **admission protocol**: the repository guideline requiring new machinery to carry a witness from outside this repository or an answered question file.
- **arm-time de-duplication**: the duplicate lookup performed when a carrier is created.
- **ask condition**: the root-cause rule naming when the operator must decide (here: no lean option fixes the cause).
- **lessons corpus**: docs/maintenance/development_lessons.md.
