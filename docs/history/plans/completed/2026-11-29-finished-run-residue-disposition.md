# Plan: Finished-run residue disposition

Backlog origin: docs/history/backlog/2026-11-28-run-worktrees-and-branches-need-manual-operator-sweeps.md
Driving force: automation
Surface: agents/skills/done/SKILL.md, docs/history/backlog/
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-29-done-landing-run-tail-retirement.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-finished-run-residue-disposition-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 1h
Executed: yes (c00550abe pre-squash tip)

## Terms

- residue pass: the one manual walk over the six stranded branches from the 2026-11-28 census, one decision per branch.
- cargo: the rows, prompt entries, and lessons hunks a stranded branch holds but main lacks.
- harvest-or-drop decision: the per-branch choice to land the cargo through its own lane, or to record a conscious drop naming the supersession evidence.
- safe delete: `git branch -d`, a branch delete that refuses when the branch carries commits the base branch lacks.
- decision-gated force delete: `git branch -D` applied to a census branch only after its harvest-or-drop decision is recorded and the fresh containment check passes; the named exception to worktree-first step 6's merged-only fence.
- retirement arm: worktree-first step 6: after a landed run and a verified transfer, remove the run worktree, then delete the task branch.
- transfer-out: moving a run's gitignored artifacts out of its worktree and verifying them present in the primary home before removal.
- reverse-apply containment check: applying a branch's changes in reverse to test whether main already holds them.
- resume-debt row: a durable backlog row that tracks unlanded work a later session must resume.
- admission witness: the approval a new duty sentence needs; here the operator's recorded answer in the question file named in the header.
- worktrees resolution: the placement resolution where every run works in its own worktree on its own branch.
- primary resolution: the placement resolution where the primary checkout on the task branch is the placement root and no run worktree exists.

## Why

Run worktrees and branches survive their own landing on every lane except execute-plan, so stranded tails regrow between manual operator sweeps; the operator asked three times in five days. The operator approved the landed-run retirement clause in the done landing step, plus one residue pass over the six stranded branches from the 2026-11-28 census.

## Gist & Examples

TLDR: The done landing step retires each landed run's own worktree and branch, and one residue pass dispositions the six stranded branches from the 2026-11-28 census, because stranded tails regrow between manual sweeps; the driving force is automation.

Before: a learn run lands and its worktree and branch stay behind. Weeks later the operator sweeps by hand and reverse-applies each branch to guess whether its cargo landed.

After: the same run lands and removes its own worktree and branch through the arm execute-plan already uses. The six already-stranded branches get one harvest-or-drop decision each. The next census finds only live runs and declared keeps.

## Outcome

A run's worktree and branch no longer outlive their own landing, and no stranded branch is left without a recorded decision.

- After a successful landing through done, the run retires its own worktree and branch with the safe delete, so landed tails stop accumulating.
- Each of the six census branches carries a recorded harvest-or-drop decision; harvested cargo is present on main; the emission-retention debt is tracked by a durable row.
- A census re-run reports zero unadjudicated run tails.

Gate delta: +1 duty sentence on the done landing step (a landed-tail duty addition on a harness surface), priced by the operator's recorded answer, which the question file carries as the addition's admission witness. The residue pass adds no machinery: it is a one-time manual pass whose decisions land in the executed plan's Disposition section. Nothing is removed.

Follow-up disposition: a cargo item whose harvest would need a review this pass cannot price is re-filed as its own backlog row with a ready-to-dispatch prompt, never expanded in place; a drop is recorded in the executed plan's Disposition section with its supersession evidence; no candidate is left unrecorded.

## Assumptions

- The census facts of record (six branches and their cargo, disk-verified 2026-11-28) still hold at execution; every task below orders a fresh per-branch verification before its decision.
- The answered question named in the header owns the direction; its answer, "Approve clause + residue pass (Recommended)", is the admission witness for the Task 1 duty sentence.
- All six branches still exist as of this authoring walk on 2026-11-29 (git branch and git worktree list from the primary checkout), and the emission-retention branch still carries a registered worktree.

Decision points requiring a grill: none remain.

## Standing constraints

- The repository's byte-budget gate binds Task 1's growth of agents/skills/done/SKILL.md: a change growing the file past its cap deletes equivalent bytes in the same change.
- Every skill-text landing runs the text gates: the em-dash gate, the public-hygiene scan, and the byte-budget gate.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the Task 1 clause matches the retirement arm's semantics (transfer-out verified first, safe delete, never force, confirm no registration remains).
- maintainability: the clause cites worktree-first step 6 by name and adds no duplicated procedure; no other skill file restates the clause.
- auditability: every per-branch decision is recorded with its evidence; deletions happen only after decisions are recorded.

**Done when:**
- The done landing step carries the retirement bullet, and the bullet's pinned span verifies in the file exactly once.
- Each of the six census branches has a recorded decision; harvested cargo is present on main; deleted branches and worktrees are gone from the listings.
- The resume-debt row for the emission-retention series exists on main.
- The census re-run reports zero unadjudicated run tails.
- The validation block exits green.

**Ship when:**
- none; this is a local repository change with no external release surface.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/done/SKILL.md` (Task 1)

**Docs:**
- `docs/history/backlog/2026-11-29-emission-retention-wip-resume-debt.md` (Task 2) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it completes a residue-pass harvest, records a drop decision the plan orders, or contradicts a contract the plan changed. If the link is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Any skill file other than agents/skills/done/SKILL.md; only Task 1's Files list carries skill-text scope.
- Content edits inside harvested cargo beyond what the cargo's own lane rules require; the pass adjudicates presence, not content.

## Validation Commands

Preamble (authoring-time outcomes, recorded per the validation authoring rules): the em-dash `touched` scan over this plan exits 0 at authoring; the byte-budget gate `python3 scripts/skill_text_budget.py --check` exits 0; the public-hygiene scan `bash scripts/scan-public-hygiene.sh` exits 0; the pre-round structural check passes. Command 1 is RED at authoring by design and flips GREEN when Task 1 lands; command 3 is GREEN at authoring (no other skill file restates the clause today) and stays GREEN unless a restatement appears; their authoring-time reads are recorded in the execution record.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
fail() { echo "VALIDATION FAIL: $1" >&2; exit 1; }

# 1. The Task 1 retirement bullet exists exactly once in the done landing step (RED at authoring, GREEN after Task 1).
c=$(grep -cF 'After a successful landing, remove the run' agents/skills/done/SKILL.md)
[ "$c" -eq 1 ] || fail "retirement bullet count $c (want 1)"

# 2. The anchor bullet that orders the insertion survives.
grep -qF 'A failed run deletes its worktree' agents/skills/done/SKILL.md || fail "failed-run anchor bullet missing"

# 3. No other skill file restates the clause (the sweep is scoped to agents/skills so this plan's own bytes never match).
hits=$(grep -rlF 'After a successful landing, remove the run' agents/skills 2>/dev/null || true)
extra=$(printf '%s\n' "$hits" | grep -vx 'agents/skills/done/SKILL.md' || true)
[ -z "$extra" ] || fail "clause restated in: $extra"

# 4. Text gates over the run's own changes.
bash scripts/check-no-em-dash.sh added-lines --base main || fail "em-dash gate"
python3 scripts/skill_text_budget.py --check || fail "byte-budget gate"
bash scripts/scan-public-hygiene.sh || fail "public hygiene scan"
python3 scripts/check_review_agent_portability.py || fail "review-agent portability (shared skill body gate)"

# 5. Final census state: every disposed branch is gone, and no worktree registration remains for any of them.
for b in learn/sample_task-session-backlog learn/proof-mode-witness fix/plan-stack-vertical-slices codex/week-recurrence-20261128 plan/maintenance-work-conservation-indefinite-lanes plan/indefinite-operation-emission-retention-gaps; do
  git rev-parse --verify --quiet "refs/heads/$b" 2>/dev/null; rc=$?
  [ "$rc" -eq 0 ] && fail "branch still present: $b"
  [ "$rc" -le 1 ] || fail "git error checking $b (rc $rc)"
  n=$(git worktree list --porcelain | grep -cF "$b" || true)
  [ "$n" -eq 0 ] || fail "worktree registration remains for $b (count $n)"
done
```

### Task 1: Landed-run retirement clause in the done landing step

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/done/SKILL.md`

- [x] Insert one bullet in Step 3, immediately after the bullet that begins `A failed run deletes its worktree`, with this text: `After a successful landing, remove the run: transfer out and verify the run's gitignored artifacts exactly per the failed-run bullet's transfer-out step, then remove the run's own worktree under the worktrees resolution (the primary resolution keeps no run worktree) and delete the task branch with the safe delete, completing the worktree-first standard's step 6 arm; when the transfer cannot be verified, or the branch still carries commits the base branch lacks, keep both and report the kept branch and the reason; never force; confirm with git worktree list --porcelain that no registration remains. Admission witness: the answered question docs/history/questions/answered/2026-11-29-done-landing-run-tail-retirement.md.` [class: IMPLEMENTATION_REQUIRED]
- [x] Name the reuse in the done skill's Integration Points section with one line when that section does not already carry it, so the execute-plan contract stays bidirectional. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify no other skill file restates the clause; the dedicated sweep in Validation Commands stays green. [class: REPOSITORY_TEST]
- [x] Run the touched-surface text gates (em-dash added-lines against main, byte-budget --check, public hygiene) and expect green. [class: REPOSITORY_TEST]
- [x] Commit: `done: retire a landed run's worktree and branch after landing`

### Task 2: Residue pass over the six census branches

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/backlog/2026-11-29-emission-retention-wip-resume-debt.md` *(new)*

- [x] For each branch below, re-verify the census facts from disk before its decision (the branch exists, and the reverse-apply containment check still shows its commits absent from main), apply the disposition, and record the decision: a harvest records what landed and where beside the cargo itself, a drop records the supersession evidence, and every decision line lands in the executed plan's Disposition section. Then complete the worktree-first standard's retirement procedure for the branch: when the branch carries a registered worktree (resolve registrations from git worktree list at execution), transfer out and verify the worktree's gitignored artifacts per the standard's transfer-out step, and remove the worktree. Because a census branch's own commits never reach main (a harvest lands the cargo through other lanes, never by merging the branch), the branch deletes with the force delete `git branch -D`, named here as the deliberate exception to worktree-first step 6's merged-only fence: the recorded decision (harvest evidence landed, or the drop's supersession evidence) plus the fresh reverse-apply containment check are its gate; when the decision cannot be recorded, or the verification fails, keep the branch and worktree and report both (keep-and-report fallback). Delete the branch only after its decision is recorded. [class: IMPLEMENTATION_REQUIRED]
- [x] `learn/sample_task-session-backlog`: harvest the two backlog rows it adds, docs/history/backlog/2026-11-27-investigate-no-anchor-invocation.md and docs/history/backlog/2026-11-27-restack-trunk-equivalent-fix.md, through the backlog lane; a row whose finding is already covered or obsolete takes the drop record instead; the branch carries a registered worktree, so the preamble's retirement procedure applies. [class: IMPLEMENTATION_REQUIRED]
- [x] `learn/proof-mode-witness`: harvest its cargo through their own lanes: the row docs/history/backlog/2026-11-28-required-suite-runner-load-flakes.md, its prompt entry, and the ambient-pin lessons hunk, which lands through the learn skill's rules; the branch carries a registered worktree, so the preamble's retirement procedure applies. [class: IMPLEMENTATION_REQUIRED]
- [x] `fix/plan-stack-vertical-slices`: re-apply its skill-text delta onto current main only where the edits' premise still holds, land through the standard fix lane with the touched-surface gates and the branch-delta review panel; when the evolved text superseded the edits, record the drop with that evidence; the branch carries a registered worktree, so the preamble's retirement procedure applies. [class: IMPLEMENTATION_REQUIRED]
- [x] `codex/week-recurrence-20261128`: for each file its payload adds that main lacks at execution, harvest it through its lane or record the drop; the 2026-11-28 census counted four of six files landed byte-identical and two branch-only, and the executing session re-derives the branch-only remainder from disk rather than trusting that stale count; delete the branch and its worktree after the decisions. [class: IMPLEMENTATION_REQUIRED]
- [x] `plan/maintenance-work-conservation-indefinite-lanes`: record the conscious drop naming the covering plan docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md, verifying first that the covering plan is landed and that the draft's three origin rows still exist nowhere on main; the branch holds no registered worktree, so after the decision only the preamble's decision-gated force delete applies. [class: IMPLEMENTATION_REQUIRED]
- [x] `plan/indefinite-operation-emission-retention-gaps`: file the resume-debt row named in Files, covering the eleven-commit series, its reachable wip state, the landed draft docs/history/plans/completed/2026-11-25-near-reset-deferred-execution-retention.md, and the remaining retention debt; then apply the preamble's retirement procedure to the branch's registered worktree and the branch, and verify the registration is gone. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: one commit per branch decision, `residue: <branch> harvest|drop decision recorded`

### Task 3: Census re-run and tail report

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- none (read-only census and the executed plan's Disposition record)

- [x] Re-run the census from the primary checkout: the registered worktree list, the branch listing over the run namespaces, and the reverse-apply containment check per remaining branch; expect only live in-flight runs and the declared keep set. [class: REPOSITORY_TEST]
- [x] Record the exit tally (fixed, dropped, and backlogged counts) in the executed plan's Disposition section, and report zero unadjudicated run tails beside it. [class: IMPLEMENTATION_REQUIRED]
- [x] On completion, delete the origin backlog row per the plans lifecycle (the completion pass folds the disposition into the archived plan and deletes the row); this plan's dispatch entry is pruned earlier, at the authoring landing, so completion verifies its absence rather than deleting it. [class: IMPLEMENTATION_REQUIRED]

## Disposition

Census facts re-verified from disk at execution (2026-11-29 ~20:5xZ): all six branches exist; five carry registered worktrees (all but plan/maintenance-work-conservation-indefinite-lanes); reverse-apply containment re-run per branch before its decision.

- learn/sample_task-session-backlog: HARVEST. Both rows landed through this run's landing (2026-11-27-investigate-no-anchor-invocation.md, 2026-11-27-restack-trunk-equivalent-fix.md); triage found neither covered nor obsolete on main.
- learn/proof-mode-witness: HARVEST. Row and prompt entry landed; the ambient-pin lessons hunk landed through the learn lane's rules, renumbered #584 to #585 on the landing collision (#584 was taken by a peer landing after the branch forked; content unchanged).
- fix/plan-stack-vertical-slices: HARVEST (re-applied on current bytes). plan-stack/SKILL.md hunks applied byte-identical; the task-design.md sentence re-applied onto the evolved paragraph after verifying its premise still holds (the anchor sentence byte-identical on main; the branch's surrounding context had drifted, so the plain patch was re-applied sentence-wise, not blindly).
- codex/week-recurrence-20261128: fresh re-derivation at execution found 2 of 6 files landed byte-identical on main (the 2026-11-28 census recorded the reverse split; the fresh check wins). Of the 4 branch-only files, 3 harvested (file-stores row, zcode-failures row, file-store-timestamp-scope entry) and 1 drop-recorded: the session-rem-lesson-use-failure-evidence entry's plan executed and archived tonight (ca84f5874) and pruned the entry at that landing, superseding the branch's copy.
- plan/maintenance-work-conservation-indefinite-lanes: DROP. Supersession evidence: the covering plan docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md verified landed (blob cb832520a on main); the draft plan, its three origin rows, and the net-growth question verified absent from main (git ls-tree empty for all five paths).
- plan/indefinite-operation-emission-retention-gaps: BACKLOGGED. Resume-debt row docs/history/backlog/2026-11-29-emission-retention-wip-resume-debt.md filed, covering the eleven-commit series, its reachable wip tip 16cabf5a7, the landed draft docs/history/plans/completed/2026-11-25-near-reset-deferred-execution-retention.md, and the remaining retention debt.

Exit tally: fixed (harvested or re-applied) 4 branches, dropped 1 branch (plus one cargo-level drop inside the codex branch), backlogged 1 branch; six of six branches carry recorded decisions; zero unadjudicated run tails (Task 3 census below).

Task 3 census re-run (primary checkout, post-retirement): the worktree list carries only the primary checkout and this run's own exec worktree; the branch listing over exec/*, plan/*, fix/* carries exactly one non-census tail, plan/session-rem-isolate-manual-windows, the frozen claim the 2026-11-29 sessions reported to the operator and this plan's six-branch census never covered (declared keep, pending its consult-side classification); zero unadjudicated run tails from the plan's census.
