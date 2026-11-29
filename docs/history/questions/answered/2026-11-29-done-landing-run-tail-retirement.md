---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-28-run-worktrees-and-branches-need-manual-operator-sweeps.md
  - docs/history/prompts/plan/2026-11-28-finished-run-residue-disposition.md
  - docs/history/plans/2026-11-29-finished-run-residue-disposition.md
answer: "Approve clause + residue pass (Recommended)"
---
# Question: Should every landed run's worktree and branch be removed right after landing, or does deletion stay limited to failed runs?

## Options

1. **Approve the landing cleanup clause plus the one-time residue pass (recommended).** After a successful landing the run removes its own worktree and deletes its own branch with the safe delete, reusing the arm the execution lane already has, and the six stranded branches from the 2026-11-28 census each get a harvest-or-drop decision before removal; recommended because the census is fresh and the stock grows back between manual sweeps; the cost is one new sentence in the landing step of the done skill, a file that 53 queued items named in 60 days, so the addition needs your approval as its admission witness.
2. **Run the one-time residue pass only.** The six stranded branches get their per-branch decisions, but the landing step keeps deletion for failed runs only; run tails grow back and the next manual sweep or ask follows; the cost is the repeat sweep burden the origin row witnessed three times in five days.
3. **Decline both.** Nothing changes; stranded tails pile up until a manual sweep, and the census ages past its disk-verified date, so the per-branch decisions get harder.

## What happened

- 2026-11-28: the residue census (disk-verified: registered worktrees, local branches, and a reverse-apply containment check per branch) found six branches with unlanded cargo: learn/sample_task-session-backlog, learn/proof-mode-witness, fix/plan-stack-vertical-slices, codex/week-recurrence-20261128, plan/maintenance-work-conservation-indefinite-lanes, and plan/indefinite-operation-emission-retention-gaps. All six still exist on 2026-11-29.
- The plan-lane entry docs/history/prompts/plan/2026-11-28-finished-run-residue-disposition.md routed the fix: one sentence in the landing step of the done skill (after a successful landing, remove the run's own worktree and delete its branch with the safe delete, reusing worktree-first step 6's arm), then one manual pass that harvests or consciously drops each branch's cargo, re-files the emission-retention resume-debt row, and deletes each branch only after its decision is recorded.
- 2026-11-29: this authoring walk measured 53 touching records on agents/skills/done/SKILL.md within 60 days (scripts/cause_check.py seen), so the recurrence rule replaced the fix with this question. The entry and its origin row are removed in the same landing that adds this file; if you approve a fix, both come back from git history as design input.
- The landing step today keys deletion on a failed run only (agents/skills/done/SKILL.md:85), and no landed plan already covers the landed-run retirement arm.

## Why it matters

Stranded branches hold unlanded findings: backlog rows, lessons hunks, and investigate cargo that no later session revisits. Each manual sweep costs your time, and a branch removed without its per-branch decision loses findings permanently.

## What I tried

The cause pass: symptom, run worktrees, branches, and stray checkouts pile up between operator sweeps; mechanism, worktree-first step 6 retires only an execute-plan run's own worktree, while the learn, investigate, plan, and fix lanes land through the done skill, whose landing step states deletion only for a failed run; cause, the landed-run retirement arm exists in one lane only, so every other lane's run tail survives its own landing. Level: mechanism. The proposed clause adds a duty sentence to a harness surface, so it is not lean: it needs your approval as the admission witness, and the recurrence rule (53 touching records in 60 days) asked this question before any fix. Rejected alternatives: a recurring sweep script that deletes merged-looking branches on a timer (the origin row rejected it: the removal duty has an owner, and only its landed-run arm is missing); post-stop strand-harvest machinery (quarantined by the completed cause pass on the strand side); bulk-deleting the six branches during the census itself (destroys unlanded findings and a lineage already adjudicated once as reachable work in progress).

## Examples

- Before: one learn run lands; its worktree and branch stay; weeks later you sweep by hand and reverse-apply each branch to guess whether the cargo landed.
- Option 1 after: the same run lands and removes its own worktree and branch; the six already-stranded branches get their decisions in one pass; the next census finds only in-flight runs.
- Option 2 after: the six branches get their decisions, but the next non-execute run strands a new tail the same day.
- Option 3 after: nothing changes; the next ask repeats this one with a staler census.

## Words used

- done skill: the skill whose landing step finishes every non-execute-plan run's landing.
- landing step: the part of the done skill that squashes, tests, and merges the run's branch.
- worktree-first step 6: the retirement arm the execution lane already uses: remove the run's worktree, then delete its branch.
- safe delete: a git branch delete that refuses when the branch carries commits the base branch lacks.
- reverse-apply containment check: the census test that applies a branch's changes in reverse to learn whether the base branch already holds them.
- residue pass: the one manual walk over the six stranded branches, one harvest-or-drop decision each.
- recurrence rule: the rule that asks a question instead of landing another fix when a surface has three or more touching records in 60 days.
- touching records: the queued rows and plans that name a surface, counted over the last 60 days.
- admission witness: the approval a new duty sentence needs: an incident from another project, or your explicit approval.
- cargo: the rows, lessons, and entries a stranded branch holds but the base branch lacks.
- harvest-or-drop decision: the per-branch choice to land the cargo through its own lane or to record a conscious drop naming the supersession evidence.
- lean: a fix at cause level that adds no machinery and does not grow harness files net.
