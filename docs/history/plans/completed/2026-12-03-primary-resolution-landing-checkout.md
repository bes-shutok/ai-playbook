# Plan: Primary-resolution closeout stays on the task branch

Backlog origin: docs/history/backlog/2026-11-26-primary-resolution-landing-base-checkout-vs-operator-direction.md
Driving force: code-quality
Surface: agents/skills/execute-plan/worktree-first.md, agents/skills/execute-plan/run-setup.md, agents/skills/maintenance/template-authoring.md. More surfaces: agents/skills/maintenance/template-execution.md, agents/skills/maintenance/template-unblock.md, agents/skills/maintenance/guards.md, agents/skills/maintenance/failure-cap.md. More surfaces: agents/skills/done/SKILL.md, agents/skills/investigate/SKILL.md, agents/skills/plans/handoff-and-done.md, agents/skills/execute-plan/archive-and-cleanup.md. More surfaces: agents/skills/execute-plan/runtime-contract.md, agents/skills/execute-plan/recovery-and-integration.md, agents/skills/execute-plan/invocation-and-orchestration.md. More surfaces: agents/skills/plans/plan-lifecycle.md, agents/skills/plans/phase-0-placement.md, agents/skills/bootstrap-ai-playbook/SKILL.md, agents/skills/learn/SKILL.md. Final surfaces: agents/skills/learn/step-1-extract.md, agents/skills/receiving-review/SKILL.md, agents/skills/maintenance/decisions.md, agents/skills/doing-code-review/SKILL.md.
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/2026-12-03-primary-resolution-landing-checkout.md
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-primary-resolution-landing-checkout-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3.5h total, largest task 0.5h
Executed: yes (2828676c82b70c51d191b5fe4251c8deef365c76)

## Terms

- placement root: the checkout where a run works and lands (its own worktree, or the primary checkout).
- primary resolution: the `worktree_policy = "primary"` facts value; the primary checkout on the run's task branch is the placement root.
- worktrees resolution: the `worktree_policy = "worktrees"` facts value; each run works in its own worktree.
- helper: `scripts/land_squash.sh`, the squash, rebase, test, and fast-forward landing script.
- merge lock: the mutual-exclusion lock the helper holds while it merges into the default branch.
- closeout: the end-of-run steps that commit, land, and clean up a run's work.
- commit-and-report closeout: the primary-resolution closeout that commits on the task branch, keeps it checked out, and reports the branch.
- task branch: the branch a run creates and commits on, for example `plan/<slug>` or `exec/<plan>-t<N>`.
- direct-to-base writers: investigate entry files, backlog capture, learn artifacts, and plan checkpoint commits.
- clause family: the twenty-two files whose setup, landing, completion-visibility, or closeout text directs behavior per placement resolution.
- held-root test: the claim-step test that decides whether the primary checkout is free for the next primary-resolution run.
- live-run witness: observable evidence on existing runtime surfaces that a live run owns the checked-out branch. It covers `execute-plan` manifests, `plans` authoring checkpoints, and incomplete maintenance `children[]` entries. It excludes `done-lock.sh`, which governs only release and docs-branch runs.
- blocked-on branch: the dependency branch `<blocked_on>` a parked-dependency entry waits on; distinct from the unblock run's own claim branch.

## Why

The landed landing clause directs a primary-resolution run to switch the primary checkout to the base branch before landing. The operator directed the opposite on 2026-11-25. The direction lived only in a deleted backlog row, so the conflict sat unadjudicated for a week. The operator has now decided: a primary-resolution closeout commits on the task branch and keeps it checked out.

## Gist & Examples

TLDR: Primary-placement closeouts stop switching the checkout to the base branch, honoring the operator's recorded direction.

**Before (today).** A project sets `worktree_policy = "primary"`. A run finishes its work on the task branch in the primary checkout. The landed clause then directs the run to check out the base branch, invoke the helper, and stay on base. The operator watches the working checkout flip at every closeout. The flip is also the only shape the helper accepts, because its `merge_locked()` function stops whenever the primary checkout is not on the base branch.

**After (this plan).** The same run finishes on the task branch. The closeout commits there, keeps the branch checked out, and reports the branch. No checkout switch happens. The helper never runs under the primary resolution, because its merge lock requires the primary checkout on the base branch. Merging the task branch to base stays a manual or review-driven step, per the operator's chosen option. The claim step frees an ended run's branch: the root reads free when the tree is clean and no live-run witness stands. Maintenance completion visibility checks the kept task branch under the primary resolution, so ended runs release immediately. The next run creates its own task branch from the resolved base. The ended branch stays put for its manual merge.

**Edge cases.** A run that started on the base branch creates its task branch first and ends on it, as placement rules require. A live `execute-plan` run holds the root via its active manifest. A live `plans` run holds the root via its fresh `wip:` commit or fresh requirements file. An ended run deletes its manifest or makes its non-`wip:` closeout commit, freeing the root immediately. A primary-resolution unblock run reports its rebased blocked-on branch for the manual merge. The ledger entry clears only when that branch merges to base, per the standing survey rules. The worktrees resolution keeps its current helper landing, byte for byte. The helper script itself takes no change in this plan.

## Outcome

A primary-placement closeout keeps the operator's checkout stable on the task branch.

- Closeout no longer switches the primary checkout to the base branch under the primary resolution.
- The helper stays byte-identical, and its invariant keeps guarding the worktrees resolution.
- Consumers of primary placement see one consistent closeout across the clause family.
- The second and every later primary-resolution run claims the placement root without waiting, and no run stacks on an ended branch's unmerged commits.

Gate delta: none added. No refusal class, hard gate, fence, schema field, or pause condition changes. One hold condition narrows with concrete existing-surface witnesses: the primary-resolution held-root test frees a clean tree with no live-run witness. Primary-resolution completion visibility reads the kept task branch so ended maintenance runs release immediately instead of holding for six hours. The removed item is a closeout behavior directive (the primary-resolution base switch), not a gate. The helper's `merge_locked()` primary-on-base invariant stays byte-unchanged.

## Assumptions

- assume the operator answer "yes" accepts the Recommended option: closeout stays on the task branch. Basis: the answer field in docs/history/questions/2026-12-03-primary-resolution-landing-checkout.md, recorded in commit f8ec761bf on 2026-12-03.
- assume the helper stays byte-unchanged. Basis: the question's Option 1 cost line names "one small skill update". The 2026-11-26 executed plan recorded the helper invariant as contract.
- assume base-branch merges under primary placement become manual or pull-request driven. Basis: Option 1 wording in the same question.
- assume the clause family is the twenty-two files listed under Surface. Basis: unfiltered directive sweeps over `agents/skills` from review rounds r1, r2, and r3, which found every file at named lines.

Decision points requiring a grill: closeout shape: operator decision, source docs/history/questions/2026-12-03-primary-resolution-landing-checkout.md, 2026-12-03, affected: Tasks.

## Standing constraints

- Skill-file byte budgets: the repo-wide byte-budget gate (`scripts/skill_text_budget.py`) is blocking. A touched skill file that grows past its cap deletes equivalent bytes in the same change.
- Plain language: skill text follows the hard rule "Clear technical English" (`docs/AGENTS.md`). Added lines carry no em dashes. Added sentences stay within the gate limits. The whole-file sentence gate is out of scope for the touched skill files, because they carry pre-existing over-limit sentences that the byte-intact constraints protect.
- Helper contract: `scripts/land_squash.sh` stays byte-identical to its state on the base branch.
- No new machinery: the held-root witness and primary completion visibility read existing runtime surfaces only, and add no state field, gate, or lock.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the unfiltered clause-family sweeps find no primary-resolution directive to check out the base branch or invoke the helper, after adjudication.
- consistency: every worktrees-resolution sentence in the touched files stays byte-intact.
- maintainability: the helper-invariant reason is stated once, in the policy home; every reworded tail defers to it by reference.

**Done when:**
- the three Task 4 unfiltered sweeps report zero unexplained directive hits after classification.
- `git diff <base-branch> -- scripts/land_squash.sh` prints nothing.
- the em-dash added-lines gate, the plan-file sentence gate, the byte-budget gate over touched paths, and the hygiene scan each exit 0.

**Ship when:**
- Operators of projects with `worktree_policy = "primary"` observe a closeout that leaves their checkout on the task branch. This observation is human-owned; no repository check covers it.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/worktree-first.md` (Task 1)
- `agents/skills/execute-plan/run-setup.md` (Task 1)
- `agents/skills/maintenance/template-authoring.md` (Task 2)
- `agents/skills/maintenance/template-execution.md` (Task 2)
- `agents/skills/maintenance/template-unblock.md` (Task 2)
- `agents/skills/maintenance/guards.md` (Task 2)
- `agents/skills/maintenance/failure-cap.md` (Task 2)
- `agents/skills/done/SKILL.md` (Task 3)
- `agents/skills/investigate/SKILL.md` (Task 3)
- `agents/skills/plans/handoff-and-done.md` (Task 3)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 3)
- `agents/skills/execute-plan/runtime-contract.md` (Task 3)
- `agents/skills/execute-plan/recovery-and-integration.md` (Task 3)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 3)
- `agents/skills/plans/plan-lifecycle.md` (Task 3b)
- `agents/skills/plans/phase-0-placement.md` (Task 3b)
- `agents/skills/bootstrap-ai-playbook/SKILL.md` (Task 3b)
- `agents/skills/learn/SKILL.md` (Task 3b)
- `agents/skills/learn/step-1-extract.md` (Task 3b)
- `agents/skills/receiving-review/SKILL.md` (Task 3b)
- `agents/skills/maintenance/decisions.md` (Task 3b)
- `agents/skills/doing-code-review/SKILL.md` (Task 3b)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan. The link holds when a finding removes another base-switch or unscoped-helper directive the Task 4 sweeps find. It also holds for a regression introduced by plan work, or a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/land_squash.sh`; reason: the operator chose the skill-text-only option, and the helper invariant is the worktrees-resolution contract.
- `docs/history/questions/**`; reason: the answer flow owns question files; this plan only cites them.
- `agents/skills/maintenance/state-file.md` and `agents/skills/maintenance/survey-arms.md`; reason: the parked-dependency contract already clears entries when the blocked-on branch merges to base; this plan keeps that contract byte-intact.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh added-lines --base <base-branch>
python3 scripts/check_sentence_length.py docs/history/plans/2026-12-03-primary-resolution-landing-checkout.md
python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
git diff <base-branch> -- scripts/land_squash.sh
grep -rniE "primary(\s+resolution)?\b" agents/skills --include='*.md' | grep -iE "base branch|default branch|staying on base|stay on base"
grep -rn "land_squash" agents/skills --include='*.md'
grep -rniE "self-landing|merge-lock-serialized|merge-locked" agents/skills --include='*.md' --exclude='*CHANGELOG.md'
```

### Task 1: Rewrite the policy landing clause and the hold test

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/run-setup.md`

Primary class anchors:
- `Project worktree policy` in `agents/skills/execute-plan/worktree-first.md`
- `held-root test` in `agents/skills/execute-plan/run-setup.md`

- [x] The paragraph directs a primary-resolution closeout to commit on the task branch: given `worktree_policy = "primary"`, expects the run to end on that branch, branch reported. The clause must not direct a base checkout or a helper run [class: IMPLEMENTATION_REQUIRED]
- [x] The paragraph states the helper-invariant reason once: given a reader, expects one sentence naming the merge-lock requirement. That requirement is the primary checkout on the base branch [class: IMPLEMENTATION_REQUIRED]
- [x] The held-root test uses concrete existing-surface witnesses without phantom locks: given a clean tree with no live-run witness, expects the root free. For `execute-plan`, the witness is `{tmp_dir}/execute-plan/<PLAN_SLUG>/manifest.md` matching `run_branch` with `workflow_state` not `terminal` per the `invocation-and-orchestration.md` state table. Stamp age does not decay it (budget pauses outlast two hours). For `plans`, the witness is a `plan/<slug>` `HEAD` carrying `wip:` committed within two hours. It also holds when `{tmp_dir}/plan-requirements-<slug>.md` changed within two hours before any non-`wip:` closeout commit. For `maintenance`, the witness is a `children[]` entry matching the branch whose primary-resolution completion evidence is absent per `failure-cap.md`. Do not list `done-lock.sh` as a general witness. Given any witness or a dirty tree, expects the root held [class: IMPLEMENTATION_REQUIRED]
- [x] The next run claims from the resolved base. Given the claim step on any root state, expects the new branch created from the resolved base. The run checks out its own new branch. No unrelated run stacks on an ended branch's unmerged commits [class: IMPLEMENTATION_REQUIRED]
- [x] The Terms entry preserves both resolutions: given `worktree-first.md:7`, expects worktrees base-branch rest kept beside primary task-branch rest [class: IMPLEMENTATION_REQUIRED]
- [x] The run-setup references align with the policy home: given `run-setup.md:17`, expects the held-root restatement to defer to `worktree-first.md` without a local copy. Given `run-setup.md:75`, expects branch deletion after merge scoped to the worktrees resolution [class: IMPLEMENTATION_REQUIRED]
- [x] The direct-to-base writers sentence carries the same closeout: given a learn artifact under the primary resolution, expects the commit-and-report closeout. No class of edit is exempt [class: IMPLEMENTATION_REQUIRED]
- [x] Every worktrees-resolution sentence in the paragraph stays byte-intact: given a diff against the base state, expects no changed worktrees-only line [class: REPOSITORY_TEST]
- [x] Commit: `docs: primary-resolution closeout keeps the task branch checked out`

### Task 2: Retarget payload landing tails and scheduler completion visibility

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/template-unblock.md`
- `agents/skills/maintenance/guards.md`
- `agents/skills/maintenance/failure-cap.md`

Primary class anchors:
- `self-land this task's changed files` in `agents/skills/maintenance/template-authoring.md`
- `the run lands with` in `agents/skills/maintenance/template-execution.md`
- `Land the branch with` in `agents/skills/maintenance/template-unblock.md`
- `State-file arm` in `agents/skills/maintenance/guards.md`
- `Per-run archival visibility` in `agents/skills/maintenance/failure-cap.md`

- [x] Execution and authoring tails direct the commit-and-report closeout under the primary resolution: given a primary-placement run, expects a commit on the task branch. The checkout stays there, and the tail reports the branch. Unblock closeout follows checkbox 3 [class: IMPLEMENTATION_REQUIRED]
- [x] Post-landing verification, cleanup, and continuation scope to the resolution: given a primary execution run, expects `template-execution.md:144,148` archived-path checks to read the kept branch. No branch deletion runs. Its successor-dispatch stopped-landing conjunct does not fire on primary commit-and-report closeout. Given a primary authoring run, expects `template-authoring.md:15` digest checks to read `refs/heads/<authoring-branch>:<landed-path>`. No branch deletion runs. Its `Closeout continue-loop pointer` (`template-authoring.md:11`) fires without branch deletion under primary resolution. Worktrees-resolution verification and deletion wording stays byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] The unblock tail keeps its ledger contract under the primary resolution. Given a primary-resolution unblock run, expects the rebased blocked-on branch reported for manual merge. The ledger entry stays standing until the standing clear arm fires. The entry clears when the blocked-on branch merges to base. The claim branch stays distinct from the blocked-on branch [class: IMPLEMENTATION_REQUIRED]
- [x] Primary-resolution completion visibility releases ended maintenance runs immediately: given `failure-cap.md:12-13`, expects archival visibility to check `refs/heads/<task-branch>:<archived-plan-path>` under primary resolution. Authoring progress checks the kept `plan/<slug>` branch for the certified plan. Given `guards.md:9,15`, expects completion evidence to consult that primary arm so ended runs release without holding for six hours. Scope `G1a` merge-lock landing to the worktrees resolution [class: IMPLEMENTATION_REQUIRED]
- [x] Each file keeps its worktrees-resolution helper wording byte-intact: given a diff against the base state, expects no changed worktrees-only line [class: REPOSITORY_TEST]
- [x] Commit: `docs: payload landing tails and completion visibility honor primary placement`

### Task 3: Align the closeout references outside the placement policy

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/done/SKILL.md`
- `agents/skills/investigate/SKILL.md`
- `agents/skills/plans/handoff-and-done.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan/recovery-and-integration.md`
- `agents/skills/execute-plan/invocation-and-orchestration.md`

Primary class anchors:
- `closeout` in `agents/skills/done/SKILL.md`
- `entry write` in `agents/skills/investigate/SKILL.md`
- `done` in `agents/skills/plans/handoff-and-done.md`
- `task branch was deleted` in `agents/skills/execute-plan/archive-and-cleanup.md`
- `Preserve the Worktree-first standard` in `agents/skills/execute-plan/runtime-contract.md`
- `Consumes \`done\` skill` in `agents/skills/execute-plan/recovery-and-integration.md`
- `Worktree-first standard` in `agents/skills/execute-plan/invocation-and-orchestration.md`

- [x] The done body, front matter, Rules, and Step 3 carry the primary arm. Given a primary-resolution run, expects every landing directive scoped to a resolution. The helper directive scopes to the worktrees resolution. The primary arm ends at the task-branch commit, reports the branch, and never deletes it [class: IMPLEMENTATION_REQUIRED]
- [x] A grep over done/SKILL.md finds no unconditional helper directive: given the grep, expects zero unscoped helper hits [class: REPOSITORY_TEST]
- [x] The investigate landing line names the placement-dependent closeout: given a primary-resolution investigate run, expects the landing sentence to reference the task-branch commit. It must not prescribe an unconditional helper run [class: IMPLEMENTATION_REQUIRED]
- [x] The plans handoff file carries the primary arm. Given a primary-resolution run at the done handoff, expects the task-branch commit closeout in all its sections. The branch stays kept and checked out. A kept branch reads as normal success, not a stopped landing. It must not check the base branch out [class: IMPLEMENTATION_REQUIRED]
- [x] The archive closeout keeps the task branch: given the closeout steps and the completion checklist, expects branch deletion scoped to the worktrees resolution. The queue-drain continuation claims and lands its next task per the same closeout. The primary arm keeps the branch checked out and reports it [class: IMPLEMENTATION_REQUIRED]
- [x] The three remaining execute-plan docs scope helper mentions: given `runtime-contract.md:74-76`, `recovery-and-integration.md:29`, and `invocation-and-orchestration.md:174`, expects each `land_squash.sh` line scoped to worktrees. Deferring to `worktree-first.md` by reference also passes [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: closeout references honor primary task-branch landing`

### Task 3b: Align direct-to-base writers, placement setup, and maintenance decisions

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/plan-lifecycle.md`
- `agents/skills/plans/phase-0-placement.md`
- `agents/skills/bootstrap-ai-playbook/SKILL.md`
- `agents/skills/learn/SKILL.md`
- `agents/skills/learn/step-1-extract.md`
- `agents/skills/receiving-review/SKILL.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/doing-code-review/SKILL.md`

Primary class anchors:
- `Landing closeout` in `agents/skills/plans/plan-lifecycle.md`
- `Step 0.4: Authoring checkpoint rule` in `agents/skills/plans/phase-0-placement.md`
- `primary` in `agents/skills/bootstrap-ai-playbook/SKILL.md`
- `skills-repo commit` in `agents/skills/learn/SKILL.md`
- `commit rule` in `agents/skills/learn/step-1-extract.md`
- `Backlog capture` in `agents/skills/receiving-review/SKILL.md`
- `Ad-hoc backlog arm` in `agents/skills/maintenance/decisions.md`
- `With \`maintenance\` skill` in `agents/skills/doing-code-review/SKILL.md`

- [x] The setup wording defines primary placement faithfully: given `bootstrap-ai-playbook/SKILL.md:181`, expects the primary definition to describe the commit-and-report closeout. It must not present base checkout as the landing shape [class: IMPLEMENTATION_REQUIRED]
- [x] Every direct-to-base writer and checkpoint doc scopes its landing. Given `learn/SKILL.md:60`, `learn/step-1-extract.md:185,205`, `receiving-review/SKILL.md:456`, `plans/plan-lifecycle.md:3`, and `plans/phase-0-placement.md:35`, expects every `land_squash.sh` mention scoped to the worktrees resolution. Under primary resolution, the closeout commits on the kept task branch and reports it. Under primary resolution, `wip:` checkpoint commits stay on that kept authoring branch [class: IMPLEMENTATION_REQUIRED]
- [x] Maintenance decisions and review integration scope all landing mentions: given `decisions.md:25,30,35,44` and `doing-code-review/SKILL.md:778`, expects `land_squash.sh`, `merge-locked`, and `merge-lock-serialized self-landing` scoped to the worktrees resolution. Under primary resolution, each arm follows the commit-and-report closeout per `worktree-first.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: direct-to-base writers and decisions honor primary task-branch landing`

### Task 4: Family sweep and gates

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/worktree-first.md` (review-only)
- `agents/skills/execute-plan/run-setup.md` (review-only)
- `agents/skills/maintenance/template-authoring.md` (review-only)
- `agents/skills/maintenance/template-execution.md` (review-only)
- `agents/skills/maintenance/template-unblock.md` (review-only)
- `agents/skills/maintenance/guards.md` (review-only)
- `agents/skills/maintenance/failure-cap.md` (review-only)
- `agents/skills/done/SKILL.md` (review-only)
- `agents/skills/investigate/SKILL.md` (review-only)
- `agents/skills/plans/handoff-and-done.md` (review-only)
- `agents/skills/execute-plan/archive-and-cleanup.md` (review-only)
- `agents/skills/execute-plan/runtime-contract.md` (review-only)
- `agents/skills/execute-plan/recovery-and-integration.md` (review-only)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (review-only)
- `agents/skills/plans/plan-lifecycle.md` (review-only)
- `agents/skills/plans/phase-0-placement.md` (review-only)
- `agents/skills/bootstrap-ai-playbook/SKILL.md` (review-only)
- `agents/skills/learn/SKILL.md` (review-only)
- `agents/skills/learn/step-1-extract.md` (review-only)
- `agents/skills/receiving-review/SKILL.md` (review-only)
- `agents/skills/maintenance/decisions.md` (review-only)
- `agents/skills/doing-code-review/SKILL.md` (review-only)

Primary class anchors:
- `clause family` in `docs/history/plans/2026-12-03-primary-resolution-landing-checkout.md`

- [x] The unfiltered family sweeps find no unexplained directive: given all three sweep commands, expects every hit classified as worktrees-scoped, changelog/historical, or explained non-directive. The count of unexplained directive hits is zero. Question and history files stay outside the count [class: REPOSITORY_TEST]
- [x] The gates pass: given the em-dash, plan-file sentence, byte-budget, and hygiene gates, expects exit 0 from each [class: REPOSITORY_TEST]
- [x] The helper is byte-identical to its base state: given the diff command against the base branch, expects empty output [class: REPOSITORY_TEST]
- [x] Commit: `test: landing-clause family sweep and gates green`

## Amendments (execution)

- 2026-12-03, origin: executing session sess_4e2c89a3-106b-4046-93a6-ca1b32cc0db7, Step 1.2b contract-docs review round 1. Task 1 held-root witness, `execute-plan` leg: the `workflow_state` enumeration widened from `active|recovering` to not-`terminal`. The state table in `agents/skills/execute-plan/invocation-and-orchestration.md` names `terminal` the only non-live state. The two-hour `updated:` decay is removed from this leg. The reviewed shape: a budget-paused run records live state `paused` and stops refreshing `updated:`. After two hours its placement root read free, so a waiting successor could claim and check out its own branch in the paused run's root. The resume would flip the checkout back. That is the collision the one-holder invariant exists to prevent. Stamp age is not a liveness signal on this leg: budget pauses outlast two hours (this run's own probe showed 186 minutes to reset). A dead run's non-terminal manifest resolves through the recovery path, never by age. The `plans` leg keeps its two-hour `wip:` decay: a commit carries no state field. Commit age is the release signal that frees an ended authoring run's branch. Terms `Primary checkout` line in `worktree-first.md`: the base-branch rest is scoped to the worktrees resolution. The primary-resolution rest now states the between-runs behavior this plan adds. It stays on the ended run's task branch until the next claim checks out that run's own new branch. The Terms checkbox's both-rests expectation stays satisfied. The "no closeout step" sentence takes a primary-scoped subject so it cannot read against the worktrees helper sentence.

- 2026-12-03, gate compliance: sentence splits in this block, the Task 1 held-root witness split, and colon splits in five checkboxes after Task 4's sentence gate. No semantic change in any split.

## Disposition of question file

- Resolution: operator (header; answered 2026-12-03 by commit f8ec761bf). The operator's answer, verbatim: "yes" (Option 1: stay on the task branch and skip base-branch merging).
- Why the question existed: the landed closeout clause switched a primary-placement checkout to the base branch. That contradicted the operator's 2026-11-25 direction. No unattended session could resolve the conflict or grow the landing helper. This plan implements Option 1 on the skill-text surfaces. The helper stays byte-identical to base.
- The question file's for list named this plan and the origin backlog row. Both leave in this change. The plan archives here. The origin row's file was deleted by the rider commit (no Status flip). The list then holds no live entries.
- Disposition arm: keep. The answer is standing policy for projects with `worktree_policy = "primary"`, so the file moves to `docs/history/questions/answered/` in this commit.
