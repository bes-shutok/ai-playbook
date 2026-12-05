# Plan: Hold the plans leg on a pending authoring entry before wip decay

Backlog origin: docs/history/backlog/2026-12-03-plans-leg-paused-authoring-wip-decay-claim-over.md
Driving force: reliability
Surface: agents/skills/execute-plan/worktree-first.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-plans-leg-paused-authoring-wip-decay-claim-over.md
Lean claim: no machinery added; worktree-first.md net operative-text delta paid by tightening in the same file; the entry arm reuses the held-root test's own maintenance-leg witness class
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-plans-leg-paused-authoring-wip-decay-claim-over-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (c6f9d2690532cd37bbc86a4ff2268756342599c2)

## Terms

- Held-root test: the claim-step test in `agents/skills/execute-plan/worktree-first.md` that reads the placement root free only when its tree is clean and no live-run witness stands.
- Plans leg: the held-root test's witness arm for `plans` runs (a `plan/<slug>` branch carrying a fresh `wip:` commit).
- Maintenance leg: the held-root test's witness arm for `maintenance` runs (a `children[]` entry matching the branch whose completion evidence is absent per `failure-cap.md`).
- Completion evidence: the per-kind evidence set `agents/skills/maintenance/failure-cap.md` defines; for an authoring child, the target plan passing the certification oracle.
- `wip:` checkpoint: the plan checkpoint commit an authoring run leaves on its branch.

## Why

The plans leg dates a claim's liveness solely by `wip:` commit age (two hours), while a budget-paused or quota-walled authoring run writes no checkpoints while paused: after two idle hours its branch reads free, a waiting successor claims and checks out over the paused run, and the resume flips the checkout back. The origin row witnessed this collision twice in one run's reviews (2026-12-03). The row's Expected names the shape: an authoring-side state witness holds first, and commit age decays only runs that left no record. That witness class already exists in the same test's maintenance leg (a `children[]` entry matching the branch, held until its completion evidence stands per `failure-cap.md`), so the fix composes an existing witness class at an existing boundary rather than inventing an authoring-side state field, which is the route the filing run declined for its admission cost.

## Gist & Examples

TLDR: the held-root test's plans leg holds on a pending authoring `children[]` entry first and keeps the two-hour `wip:` decay solely as the fallback for entry-less runs, so a paused authoring branch never reads free while its run holds a live entry (driving force: reliability).

Before: an authoring run parks at a budget pause; two idle hours pass; the branch's last `wip:` ages out; a successor claims and checks out its own branch in the shared root; the resume flips the checkout back.

After: the same pause keeps the run's pending `children[]` entry standing; the plans leg reads the entry and holds the root; the successor waits or stands down at the claim step; the resume re-enters without checkout contention.

Edge cases: an authoring run that left no `children[]` entry keeps today's decay behavior (the recognized residual, unchanged); an entry whose completion evidence stands releases the hold per `failure-cap.md`, so an ended run still frees the root; an authoring run that dies leaving its entry pending resolves through the same `failure-cap.md` recovery the maintenance leg already uses at this test, so the hold is never unbounded; the existing `plan-requirements-<slug>.md` two-hour hold sentence is untouched.

## Outcome

A paused authoring run holding a pending `children[]` entry keeps its branch held past two idle hours.

- The plans leg reads the entry arm first: a `children[]` entry matching the branch whose primary-resolution completion evidence is absent per `failure-cap.md` holds the root, and stamp age does not decay this witness.
- The two-hour `wip:` commit-age decay stands solely as the fallback for runs that left no entry, with the ordering stated in the leg's own sentence.
- No new field, store, gate, or refusal class is created; the matching language stays the maintenance leg's own ("matching the branch").

Gate delta: none unchanged; the plans leg composes the maintenance leg's existing witness class (`children[]` entry plus `failure-cap.md` completion evidence) at its existing boundary; no gate, validator, or refusal class is added, and the amended sentence stays the admission record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The held-root test carries the three legs on one sentence family in `agents/skills/execute-plan/worktree-first.md` (basis: the Held-root test paragraph, read 2026-12-05; the maintenance leg already names the `children[]` entry and `failure-cap.md` completion evidence there).
- Authoring `children[]` entries bind their branch and worktree (basis: the state file's children field paragraph and guards.md's G1a authoring branch arm, read 2026-12-05; in-session authoring entries record the worktree on the `plan/<slug>` branch).
- A budget-paused authoring run stops writing `wip:` checkpoints for the pause's duration (basis: the Budget-gate pause protocol in `agents/skills/plans/budget-gate.md`, read 2026-12-05; the boundary parks and ends the turn).
- `failure-cap.md` already defines the authoring completion evidence the maintenance leg consumes (basis: the maintenance leg's pinned citation, read 2026-12-05).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the entry arm's witness class matches the maintenance leg's own wording (matching the branch, completion evidence per `failure-cap.md`), and the fallback ordering is explicit.
- simplicity: net operative-text growth is paid by tightening in the same file; no new surface is created.

**Done when:**
- The plans leg names the entry arm: a `children[]` entry matching the branch whose primary-resolution completion evidence is absent per `failure-cap.md` holds the root, undecayed by stamp age. [class: IMPLEMENTATION_REQUIRED]
- The leg states the ordering: the two-hour `wip:` commit-age decay stays the fallback for runs that left no entry. [class: IMPLEMENTATION_REQUIRED]
- Payment lands in the same file: the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- Commit: `feat: hold the plans leg on a pending authoring entry before wip decay`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/worktree-first.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/failure-cap.md`; consumed as-is, the completion-evidence rule's home.
- `agents/skills/maintenance/guards.md` and `docs/maintenance/operator-directives.md`; the capacity-counting side (D-21) is a different question from this target hold.
- The execute-plan leg and the `plan-requirements-<slug>.md` hold sentence; both are pinned unchanged.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-plans-leg-paused-authoring-wip-decay-claim-over.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Add the entry arm to the plans leg

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/execute-plan/worktree-first.md`

Primary class anchors:
- The plans leg of the Held-root test in `agents/skills/execute-plan/worktree-first.md`

- [x] The plans leg names the entry arm before the decay arm: a `children[]` entry matching the branch whose primary-resolution completion evidence is absent per `failure-cap.md` holds the root, and stamp age does not decay this witness. [class: IMPLEMENTATION_REQUIRED]
- [x] The leg states the ordering: the two-hour `wip:` commit-age decay stays the witness for runs that left no entry. [class: IMPLEMENTATION_REQUIRED]
- [x] Payment lands in the same file: the plans-leg sentence is tightened so the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `feat: hold the plans leg on a pending authoring entry before wip decay`
