# Plan: Point investigate and ad-hoc landings at the teardown step

Backlog origins (scope of record):
- docs/history/backlog/2026-12-17-investigate-landing-has-no-teardown-step.md
- docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md
Driving force: code-quality
Surface: agents/skills/investigate/SKILL.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/investigate/SKILL.md:14 agents/skills/done/SKILL.md:75
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/YYYY-MM-DD-plan-review-investigate-landing-teardown-pointer-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 2h total, largest task 0.5h
Executed: yes

## Terms

- Done Step 3: the landing step of the done skill. It loads the placement module for the run's worktree policy.
- Placement module: the worktrees arm of the execute-plan skill (`agents/skills/execute-plan/placement-worktrees.md`). Its lifecycle steps 5 and 6 move run artifacts out and remove the finished worktree and branch.
- Teardown: removing a landed run's worktree and branch after a verified transfer. The placement module calls it "Delete after verification".
- Closeout: the end of a run after its work is committed. Under the worktrees resolution it is the landing plus teardown.
- Worktrees resolution and primary resolution: the two outcomes of the Project worktree policy in `agents/skills/execute-plan/worktree-first.md`. Under the first, a run works in its own worktree. Under the second, it works in the primary checkout and has no worktree to remove.
- Landing helper: `scripts/land_squash.sh`. It squashes, tests and fast-forwards the base branch. It always keeps the task branch.
- Ad-hoc arm: the "Ad-hoc backlog arm" bullet in `agents/skills/maintenance/decisions.md`.
- Entry point: a skill sentence where a run reads how its landing ends. Here these are the ad-hoc arm and the investigate closeout sentence.
- Pointer: one clause that names where a rule lives and copies none of its steps.
- Maintenance monitor: the prompt-entry duties of the maintenance skill (`agents/skills/maintenance/decisions.md`). It reads and removes plan-lane and exec-lane entries.
- Plan-lane entry: a file under `docs/history/prompts/plan/` that carries a ready prompt for one plan authoring run.
- Plan lifecycle rule: `agents/skills/plans/plan-lifecycle.md`, Landing closeout. A landing deletes only its own plan's dispatch entry.

## Why

A landed investigate entry or ad-hoc fix can leave its worktree and merged branch behind. The ad-hoc arm ends at the landing helper and names no teardown owner. The investigate closeout sentence sends the run to the landing helper beside done Step 3.

## Gist & Examples

TLDR: Re-point the investigate closeout sentence and the ad-hoc arm at done Step 3 teardown, to cut stale worktrees (driving force: code-quality).

- Title: Point investigate and ad-hoc landings at the teardown step.
- TLDR: Make each entry point name done Step 3 and the placement module as the owner of teardown.
- Before: After a landing, a run has no clause that sends it to teardown, so the worktree and branch can stay.
- After: Both entry points send a landed run through done Step 3 and the placement module. A refused or stopped landing keeps the task branch, and the placement module decides the worktree.
- Edge cases: The pointer copies no procedure. The landing helper stays unchanged. The primary resolution has no worktree to remove, so its sentence stays as it is.

## Outcome

Both entry points reach the existing teardown step by name.

- A reader of the ad-hoc arm finds who removes the run's worktree and branch.
- A reader of the investigate closeout finds that a landed entry ends in teardown.
- The teardown procedure keeps one home, the placement module.
- The owner choice the 2026-12-14 row leaves open is settled: the placement module owns teardown, and the entry points point to it.

Gate delta: none. The change adds no refusal, check, field, fence or blocking step.

Follow-up disposition: the pending 2026-12-14 plan-lane entry prescribes three teardown commands inside the ad-hoc arm. This plan rejects that design. The arm gets a pointer, because the done skill adds no duplicated procedure. The entry is left to the maintenance monitor, per the plan lifecycle rule that other prompt removals never ride a landing. The completion pass records the rejected ruling and its evidence as a rejected-ruling row in the archived plan's `## Disposition of migrated backlog items` section. A distinct viable lead found during execution becomes a backlog origin with a ready prompt.

## Assumptions

- The investigate skill's run-the-stages paragraph (line 14) already says closeout follows done Step 3, and also says the entry lands with the landing helper. Stage 4 has no closeout text. Basis: read of `agents/skills/investigate/SKILL.md`. The origin entry placed the pointer in Stage 4. This plan rewrites that to re-point the one closeout sentence, so the closeout is stated once.
- The ad-hoc arm lands with the landing helper directly and names no teardown or done Step 3. Basis: read of the arm in `agents/skills/maintenance/decisions.md`.
- The landing helper keeps the task branch by design. Basis: `scripts/land_squash.sh` header ("The branch is always kept.").
- The placement module keeps the worktree of a failed or stopped run only when its artifact transfer cannot be verified, and otherwise removes it while keeping the branch. Basis: placement module lifecycle step 6 and "Landing and removal". The pointers therefore state only that the branch is kept.
- The open plan `docs/history/plans/2026-12-17-done-primary-visibility.md` covers placement-module and done Step 3 wording only. Its Surface list names neither entry point. Basis: read of that plan on 2026-12-17. Recheck it on the execution base, and cite headings by name so a rewording there does not break the pointers.
- The pending entry `docs/history/prompts/plan/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md` is design input in prose only. Basis: investigate hard gate on citing entries.
- Prose edits need no test suite. The checks are the validation commands below.

Decision points requiring a grill: none remain.

## Standing constraints

- Each pointer names where teardown lives and copies none of its steps.
- Cite done Step 3 and the placement module by name, never by line number.
- No change to `scripts/land_squash.sh`, the placement module or the done skill.
- Leave each entry point's primary-resolution sentence unchanged.

## Evaluation Criteria

**Quality dimensions:**
- Single home: the teardown procedure appears only in the placement module after the change.
- Accuracy: each pointer matches the loaded text of done Step 3 and the placement module on the execution base, including what a stopped landing keeps.

**Done when:**
- The ad-hoc arm and the investigate closeout sentence each carry the pointer, or the ad-hoc arm already names done Step 3 or the placement module's teardown. A read of both files confirms it.
- The validation commands pass.

**Ship when:**
- Focused review of the two edited spans finds no blocking issue.

## Review Scope

**Explicit must-fix:**
- A pointer that copies teardown steps, names a wrong step, or contradicts done Step 3 or the placement module on the execution base.

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/investigate/SKILL.md` (Task 2)

**Tests:**
- none; prose change

**Plan-related extension:** Follow direct references if the pointer target is renamed on the execution base.

**Out of scope; reject unless plan-related:**
- `scripts/land_squash.sh`, the placement module and the done skill: owned by other plans.

## Validation Commands

Run on the committed task branch before landing.

```bash
git diff --check main...HEAD
git diff --stat main...HEAD
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/maintenance/decisions.md agents/skills/investigate/SKILL.md
bash scripts/scan-public-hygiene.sh
```

Expect clean checks and a diff confined to the two named files. Each edited line grows by about one clause. The stat line is informational.

### Task 1: Name the teardown owner in the ad-hoc arm

Context surface: the plan's Terms, this task, and Standing constraints.

Files:
- `agents/skills/maintenance/decisions.md`

- [x] On the execution base, read the ad-hoc arm, the 2026-12-14 plan-lane entry and the 2026-12-14 backlog row. If the arm already names done Step 3 or the placement module's teardown, record that in the execution report and stop this task, since Done-when is then met by that text. Otherwise continue. [class: IMPLEMENTATION_REQUIRED]
- [x] Anchor on the arm's landing sentence ("the run lands with `bash scripts/land_squash.sh land`"). Insert one clause directly after "`bash scripts/land_squash.sh land`" and before ", and the landing commit carries". Under the worktrees resolution, the clause says that after a successful landing the placement module owns worktree and branch teardown (done Step 3 loads it), and that a refused or stopped landing keeps the task branch. Name the owner without sequencing a second landing. Copy no teardown step. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the edited arm, expects one hit each for done Step 3 and the placement module (both have none today), no teardown command text, and the clause beginning "under the primary resolution the closeout commits on the claimed branch" and ending "before it" byte-equal to before. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: point the ad-hoc arm at the landing teardown step`

### Task 2: Re-point the investigate closeout sentence

Context surface: the plan's Terms, this task, and Standing constraints.

Files:
- `agents/skills/investigate/SKILL.md`

- [x] In the run-the-stages paragraph, change the sentence that says the entry lands with the landing helper. Under the worktrees resolution the entry lands through done Step 3, meaning the landing helper and then the placement module's teardown. A refused or stopped landing keeps the task branch. Add no line to Stage 4. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the edited paragraph, expects the sentence beginning "Under the primary resolution the run ends at the task-branch commit" byte-equal to before and the teardown procedure not copied. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands and read both edited spans once for wording that contradicts done Step 3 or the placement module. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `investigate: point the closeout at the landing teardown step`

## Disposition

Executed 2026-12-18. Task 1: the ad-hoc arm names the placement module (loaded by done Step 3) as the teardown owner and says a stopped landing keeps the task branch. Task 2: the investigate closeout sentence says the placement module's teardown follows through done Step 3. Both edits are in place (numstat 1/1 each), the primary-resolution sentences are unchanged, the budget gate, em-dash scan and hygiene scan pass.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-17-investigate-landing-has-no-teardown-step.md`: resolved by the pointers; row deleted.
- `docs/history/backlog/2026-12-14-ad-hoc-landing-leaves-worktree-and-branch.md`: resolved by the pointers; row deleted. Rejected ruling: the pending plan-lane entry for this row prescribes three teardown commands inside the ad-hoc arm. That design is rejected because the done skill adds no duplicated procedure and the placement module owns teardown (evidence: the arm now points to it). The entry is left to the maintenance monitor.

## Disposition of question file

None: the plan names no question file.
