# Plan: Run placement honors the project worktree policy

Backlog origin: docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md
Driving force: code-quality
Surface: agents/skills/execute-plan/worktree-first.md, agents/skills/done/SKILL.md, agents/skills/plans/phase-0-placement.md, agents/skills/plans/SKILL.md, agents/skills/plans/integration-points.md, AGENTS.md, agents/skills/bootstrap-ai-playbook/SKILL.md, agents/skills/execute-plan/run-setup.md, agents/skills/execute-plan/runtime-contract.md, agents/skills/execute-plan/recovery-and-integration.md, agents/skills/execute-plan/invocation-and-orchestration.md, agents/skills/investigate/SKILL.md, agents/skills/learn/SKILL.md, agents/skills/learn/step-1-extract.md, agents/skills/receiving-review/SKILL.md, agents/skills/plans/handoff-and-done.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/template-unblock.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-26-run-placement-plan-surface-lean-check-adjudication.md
Cause evidence: agents/skills/bootstrap-ai-playbook/SKILL.md:245
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-run-placement-must-honor-project-policy-r*.md (the highest rN is authoritative, including any residual-findings list)
Executed: yes (0f86114be)

## Terms

- `worktree_policy`: the persisted project facts key (values `"worktrees"` or `"primary"`) that selects where a run works and commits.
- Placement resolution: reading `worktree_policy` from the project's facts document and applying the matching arm of the Project worktree policy.
- Worktrees resolution: the `"worktrees"` value; every run works in its own worktree on its own branch (today's blanket rule).
- Primary resolution: the `"primary"` value; the project primary checkout is the placement root and the run works there on its task branch, with no run worktree; one run holds the placement root at a time.
- Placement root: the worktree (worktrees resolution) or the project primary checkout (primary resolution) where a run edits, commits, and lands from.
- Placement serialization: the primary resolution's one-run-at-a-time rule; one run holds the placement root while other runs wait or stand down at the claim step.
- Policy paragraph: the Project worktree policy section of `agents/skills/execute-plan/worktree-first.md`, the single policy home the consumers cite.
- Shared placement contract: the Worktree-first standard (its canonical bytes in `agents/skills/execute-plan/worktree-first.md`) together with the consumer citations that defer to it.
- Direct-to-base writer: a run whose own artifacts land on the base branch through the landing helper without an owning plan (investigate entries, backlog capture, learn artifacts, plan checkpoints).

## Why

The shared placement contract never defines how the project's persisted `worktree_policy` choice resolves: its text still mandates a worktree for every run and even states there is no primary placement, while the profile persists the choice and names `execute-plan`, `plans`, and `done` as consumers of it. A project that chooses primary placement therefore gets a forced worktree, and the conflicting instructions live in the same shared corpus the runs read.

## Gist & Examples

TLDR: the shared placement contract gains the missing `worktree_policy` resolution and every blanket worktree mandate becomes policy-conditional, so a project choosing primary placement runs there; driven by code-quality.

Before: a project facts document sets `worktree_policy = "primary"`; the next `done` closeout still creates a task worktree, because `agents/skills/done/SKILL.md` says every run works in its own worktree and the standard says there is no primary placement. After: the same closeout reads the policy, works in the project primary checkout on its task branch, and lands from there (checking the base branch out for the landing step), while a project with `worktree_policy = "worktrees"` keeps today's behavior unchanged.

## Outcome

Runs place themselves by the project's persisted choice instead of a blanket worktree mandate.

- A `worktree_policy = "primary"` project runs closeout, authoring, execution, and direct-to-base writer work in its primary checkout on the run's task branch, one run holding the placement root at a time, committing there and landing by checking out the base branch for the landing step.
- A `worktree_policy = "worktrees"` project keeps the current worktree-per-run behavior unchanged.
- An absent key keeps the documented consumer defaults (ordinary work in the primary checkout, plan lanes in worktrees) instead of an undefined read.
- Every pointer that cites the policy paragraph by path names the policy home, and the wrong-path Worktree-first-standard pointer family is re-pointed to the canonical homes.

Gate delta: none; no gate, refusal class, fence, protocol layer, or schema field is added or removed. The blanket placement prose is replaced in place by the policy-resolution rule; the primary arm's placement-serialization sentence states the checkout's single-HEAD consequence as prose and adds no enforcement; the reference edits re-point path citations to the policy home and the canonical standard section.

Follow-up disposition: a further operative restatement of the blanket placement rule discovered mid-execution is an in-scope plan-related finding under Review Scope (its causal link is this plan's contract rewrite), fixed in the same run through Task 4's classification sweep; no separate backlog origin is anticipated.

## Assumptions

- assume the policy paragraph's single home is `agents/skills/execute-plan/worktree-first.md`; basis: two consumers cite it there by path (`agents/skills/plans/phase-0-placement.md` Step 0.2, `agents/skills/plans/SKILL.md` module dispatch), two more attribute the paragraph to the standard without a path (`agents/skills/execute-plan/run-setup.md` configuration row, `agents/skills/execute-plan/recovery-and-integration.md` consumed-by note), and the file's own header declares the canonical lifecycle; `agents/skills/bootstrap-ai-playbook/SKILL.md` lines 181 and 245 cite `agents/skills/execute-plan/SKILL.md` and are the wrong-path outliers the audit re-points.
- assume absent-key behavior is the documented consumer defaults (ordinary work in the primary checkout, plan lanes in worktrees); basis: `agents/skills/bootstrap-ai-playbook/SKILL.md:128` and the origin's directive to resolve absent-key behavior from the existing documented consumer defaults.
- assume `AGENTS.md` is ordinary consumer-alignment scope: its placement bullet restates the blanket rule (own worktree on its own branch, never commit in the primary checkout, including the direct-to-main writers), and the origin directs auditing all named consumer references for contradictions; leaving it unconditional reproduces the defect at the highest-priority instruction layer, which the backward check rejects.
- assume landing is placement-conditioned, not placement-independent: `scripts/land_squash.sh` requires the primary checkout to be on the base branch inside its merge lock (a mismatch is a fatal stop that keeps the branch), so the primary resolution's landing step checks out the base branch in the placement root once the tree is clean and invokes the helper from there; basis: the helper's header contract and `merge_locked` check, verified against `scripts/land_squash.sh:7-8` and `:90-92`; the helper itself stays unchanged.

Decision points requiring a grill: none remain.

## Standing constraints

- Every edit is line-neutral or line-negative on harness surfaces: the Lean claim bounds net non-test lines at zero or less, and the touched skill files must pass the byte-budget gate (`scripts/skill_text_budget.py --check`).
- The policy stays in its existing configuration surface (the project facts document's `worktree_policy` key); no new key, validator, or gate is added.
- `base_branch` and `worktree_root` keep their meanings under both resolutions; the placement resolution never rewrites project facts.

## Evaluation Criteria

**Quality dimensions:**
- correctness: both policy values and the absent key resolve to their documented placement in the contract text, the primary arm states the placement-serialization and landing-step semantics, and no touched surface states the blanket rule unconditionally.
- coherence: every pointer to the policy paragraph resolves to the paragraph, the wrong-path standard-pointer family is re-pointed, and no touched consumer contradicts the resolution rule.
- consistency: the touched files pass the byte-budget gate and the em-dash added-lines gate, and net non-test lines across the touched surfaces is zero or less.

**Done when:**
- `agents/skills/execute-plan/worktree-first.md` carries the Project worktree policy section defining both values, the absent-key default, the placement-serialization rule, the landing step, and the commit, cleanup, and direct-to-base writer behavior under each resolution.
- `agents/skills/done/SKILL.md`, `agents/skills/plans/phase-0-placement.md`, `agents/skills/plans/SKILL.md`, and `AGENTS.md` condition their placement wording on the resolution.
- The operative restatements the Task 4 sweep classifies as fixable are conditioned line-neutrally, and every wrong-path pointer the sweep finds is re-pointed.
- The Validation Commands block passes from a clean tree.

**Ship when:**
- none; the change is repository text only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/worktree-first.md` (Task 1)
- `agents/skills/done/SKILL.md` (Task 2)
- `agents/skills/plans/phase-0-placement.md` (Task 3)
- `agents/skills/plans/SKILL.md` (Task 3)
- `AGENTS.md` (Task 4)
- `agents/skills/bootstrap-ai-playbook/SKILL.md` (Task 4)
- `agents/skills/execute-plan/run-setup.md` (Task 4)
- `agents/skills/execute-plan/runtime-contract.md` (Task 4)
- `agents/skills/execute-plan/recovery-and-integration.md` (Task 4)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 4)
- `agents/skills/plans/integration-points.md` (Task 4)
- `agents/skills/investigate/SKILL.md` (Task 4)
- `agents/skills/learn/SKILL.md` (Task 4)
- `agents/skills/learn/step-1-extract.md` (Task 4)
- `agents/skills/receiving-review/SKILL.md` (Task 4)
- `agents/skills/plans/handoff-and-done.md` (Task 4)
- `agents/skills/maintenance/template-authoring.md` (Task 4)
- `agents/skills/maintenance/template-execution.md` (Task 4)
- `agents/skills/maintenance/template-unblock.md` (Task 4)
- `docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md` (Task 5) *(deleted)*

**Tests:**
- none; the change is skill and guideline text.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change (including a further operative restatement of the blanket placement rule found by the Task 4 contradiction sweep, or a further wrong-path pointer of the same citation family), or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/integration-points.md` and `agents/skills/maintenance/template-authoring.md` resolution prose; already describes both resolutions correctly; only their wrong-path standard citations are re-pointed (Task 4), no semantic edit planned.
- `scripts/land_squash.sh`; the landing helper stays unchanged: its primary-on-base merge-lock invariant is the contract the primary arm's landing step satisfies, not a defect.

## Validation Commands

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
# 1. The policy home carries the resolution section naming both persisted values and the absent-key default.
grep -q "## Project worktree policy" agents/skills/execute-plan/worktree-first.md \
  || { echo "FAIL: policy section missing"; exit 1; }
grep -q 'worktree_policy.*"primary"' agents/skills/execute-plan/worktree-first.md \
  || { echo "FAIL: primary resolution missing"; exit 1; }
grep -q "documented consumer defaults" agents/skills/execute-plan/worktree-first.md \
  || { echo "FAIL: absent-key default missing"; exit 1; }
# 2. The prescribed blanket sentences are gone from the touched operative surfaces, and each carries the conditioned wording.
test -f agents/skills/execute-plan/worktree-first.md || { echo "FAIL: missing worktree-first.md"; exit 1; }
flat_wf="$(tr '\n' ' ' < agents/skills/execute-plan/worktree-first.md | tr -s ' ')"
case "$flat_wf" in *"no primary placement"*) echo "FAIL: blanket absolute survives in worktree-first.md"; exit 1;; esac
case "$flat_wf" in *"works in its own worktree on its own branch. Agents never commit in the primary checkout"*) echo "FAIL: intro blanket survives in worktree-first.md"; exit 1;; esac
grep -q "primary resolution" agents/skills/execute-plan/worktree-first.md || { echo "FAIL: no conditioned wording in worktree-first.md"; exit 1; }
for span_target in "agents/skills/done/SKILL.md:Run from the task worktree, never from the primary checkout" \
                   "agents/skills/done/SKILL.md:Never commit in the primary checkout. Land only" \
                   "agents/skills/done/SKILL.md:Agents never commit in the primary checkout. Every run" \
                   "agents/skills/plans/phase-0-placement.md:Agents never author in the primary checkout." \
                   "agents/skills/plans/phase-0-placement.md:resolve the session's authoring placement in its own worktree" \
                   "agents/skills/plans/phase-0-placement.md:never improvise a fallback placement and never write in the primary checkout" \
                   "AGENTS.md:A run works in its own worktree on its own branch and lands with"; do
  f="${span_target%%:*}"; span="${span_target#*:}"
  test -f "$f" || { echo "FAIL: missing $f"; exit 1; }
  flat="$(tr '\n' ' ' < "$f" | tr -s ' ')"
  case "$flat" in
    *"$span"*) echo "FAIL: prescribed blanket span survives in $f"; exit 1;;
  esac
done
for f in agents/skills/done/SKILL.md agents/skills/plans/phase-0-placement.md agents/skills/plans/SKILL.md AGENTS.md; do
  test -f "$f" || { echo "FAIL: missing $f"; exit 1; }
  grep -qE "primary[ -]resolution" "$f" || { echo "FAIL: no conditioned wording in $f"; exit 1; }
done
# 2b. The wrong-path standard-pointer family is re-pointed (flattened sweep over the family files, line-split and markdown-formatting safe).
for f in agents/skills/plans/phase-0-placement.md agents/skills/plans/integration-points.md agents/skills/maintenance/template-authoring.md \
         agents/skills/maintenance/template-unblock.md agents/skills/maintenance/template-execution.md; do
  test -f "$f" || { echo "FAIL: missing $f"; exit 1; }
  flat="$(tr -d '`*' < "$f" | tr '\n' ' ' | tr -s ' ')"
  case "$flat" in
    *"Worktree-first standard section in agents/skills/execute-plan/SKILL.md"*)
      echo "FAIL: wrong-path standard pointer survives in $f"; exit 1;;
  esac
done
# 3. The profile's policy-paragraph pointers all name the policy home (positive) and none keeps the wrong path (negative, rc-split).
grep -qF "Worktree-first standard policy paragraph (agents/skills/execute-plan/worktree-first.md)" \
  agents/skills/bootstrap-ai-playbook/SKILL.md \
  || { echo "FAIL: pointer not re-pointed to the policy home"; exit 1; }
rc=0
grep -F "standard policy paragraph (agents/skills/execute-plan/SKILL.md)" agents/skills/bootstrap-ai-playbook/SKILL.md >/dev/null 2>&1 || rc=$?
if [ "$rc" -eq 0 ]; then echo "FAIL: wrong-path policy-paragraph pointer survives in bootstrap"; exit 1; fi
if [ "$rc" -ge 2 ]; then echo "FAIL: grep error on bootstrap"; exit 1; fi
# 4. Byte-budget gate stays green on the touched skill files.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check \
  || { echo "FAIL: byte-budget gate"; exit 1; }
# 5. Em-dash added-lines gate over the plan's own diff.
bash scripts/check-no-em-dash.sh added-lines --base main \
  || { echo "FAIL: em-dash gate"; exit 1; }
# 6. Required test inventory.
mise run test:required || { echo "FAIL: required suite"; exit 1; }
```

### Task 1: The policy resolution in the shared contract

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/worktree-first.md`

- [x] Replace the intro's blanket sentences (every run works in its own worktree on its own branch; agents never commit in the primary checkout) with the policy-resolved intro naming the placement resolution, and scope the intro's third sentence (the primary checkout changes only through the helper's ff-only merge) to the worktrees resolution, keeping the paragraph's line count [class: IMPLEMENTATION_REQUIRED]
- [x] Replace the `## Direct writers` section with a `## Project worktree policy` section carrying, in the section's existing one-prose-line shape: the resolution rule for `worktree_policy` with the values stated in their persisted quoted form (`"worktrees"` keeps the lifecycle above; `"primary"` keys the primary checkout as the placement root on the run's task branch with no run worktree, one run holding the placement root at a time while other runs wait or stand down at the claim step; an absent key keeps the documented consumer defaults, ordinary work in the primary checkout and plan lanes in worktrees), the facts-preservation clause (`base_branch` and `worktree_root` keep their meanings), the landing clause (always through `scripts/land_squash.sh` and its merge lock from the placement root; under the primary resolution the run checks out the base branch in the placement root once the tree is clean and invokes the helper from there, staying on base after landing), and the direct-to-base writer clause (direct-to-base writers follow the same resolution and land the same way as lifecycle step 4; no class of edit is exempt) [class: IMPLEMENTATION_REQUIRED]
- [x] Record `wc -l` of the file before and after the edits in the run log; the count must not grow [class: REPOSITORY_TEST] (receipt: `wc -l agents/skills/execute-plan/worktree-first.md` → 74 before, 74 after; not grown; recorded in manifest pre_prompt_scope and task-1-implement.log.md)
- [x] Commit: `docs: resolve run placement from the project worktree policy in the shared contract` (receipt: worktree commit 88d57c302 on exec/run-placement-must-honor-project-policy-t1, 1 file changed 3+/3-)

### Task 2: The done closeout follows the placement

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/done/SKILL.md`

- [x] Rewrite the Where-the-run-commits paragraph so the never-commit-in-primary rule and the own-worktree mandate are conditioned on the worktrees resolution, and the primary resolution names the primary checkout as the placement root on the run's task branch; cite the Project worktree policy by its file path; keep the paragraph's line count and the subagent-worker sentences unchanged; condition the two further unconditional mandates the same way (the Step 2 opener's run-from sentence and the Rules bullet's never-commit sentence) [class: IMPLEMENTATION_REQUIRED]
- [x] Verify no other unconditional placement mandate remains in the file (flatten the file and confirm the only primary-checkout mentions are the conditioned sentences or landing-mechanics prose) [class: REPOSITORY_TEST] (receipt: flatten-and-classify sweep re-derived independently by the Step 1.2b reviewer: conditioned sentences at done/SKILL.md lines 48/63/122; landing-mechanics prose at 77/80/84/85/94; resolution-neutral prose elsewhere; no unconditional placement mandate remains; SPAN-NEG + CONDITIONED-POS + BYTE-BUDGET + EM-DASH re-run pass, wc -l 125=125)
- [x] Commit: `docs: condition the done closeout placement on the project worktree policy` (receipt: worktree commit a98f4f425 on exec/run-placement-must-honor-project-policy-t1, 1 file changed 3+/3-)

### Task 3: The plans authoring placement follows the placement

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/phase-0-placement.md`
- `agents/skills/plans/SKILL.md`

- [x] Condition the phase's opening sentence ("resolve the session's authoring placement in its own worktree") on the resolution and re-aim its Worktree-first-standard citation from `agents/skills/execute-plan/SKILL.md` to the canonical section home (`agents/skills/execute-plan/invocation-and-orchestration.md`, whose section defers to `agents/skills/execute-plan/worktree-first.md`) or the policy home [class: IMPLEMENTATION_REQUIRED]
- [x] Condition the announce line ("I'll set up the session's ad-hoc worktree on its own branch...") on the resolution so the primary resolution announces the primary checkout as the placement root [class: IMPLEMENTATION_REQUIRED]
- [x] Condition the Step 0.1 opening sentence ("The setup creates the ad-hoc worktree on its own branch ...") on the resolution, so the primary resolution records the primary checkout as the placement root with the branch claim alone carrying the run [class: IMPLEMENTATION_REQUIRED]
- [x] Condition Step 0.3's write-target literal ("this phase's literal is the write target itself: the worktree root") on the resolution (the resolved placement root as the write target and marker key) [class: IMPLEMENTATION_REQUIRED]
- [x] Condition the hard gate's opening sentences ("Do not write the plan file until the worktree setup is complete") and its fallback clause so the fallback prohibition reads "never improvise a fallback placement and never write outside the resolved placement root" [class: IMPLEMENTATION_REQUIRED]
- [x] Re-key the company-profile gates to the persisted resolution: Step 0.2's applicability sentence ("Applies only to a company-profile primary-placement authoring run.") becomes the persisted-primary arm (any primary-resolution authoring run, whatever the profile type), the step's heading and the `agents/skills/plans/SKILL.md` module-dispatch description are retitled to the persisted-primary branch choice (the primary resolution), `agents/skills/plans/SKILL.md`'s module-dispatch read-gate (company profile requires the policy paragraph read) also fires when the facts carry a `worktree_policy` value, and the Create-vs-update sentence's "(the ad-hoc worktree)" parenthetical conditions on the resolution (the session's placement resolution deciding whether authoring runs in an ad-hoc worktree or the primary checkout); basis: the profile interview offers both values without a company gate [class: IMPLEMENTATION_REQUIRED]
- [x] Verify no unconditional worktree or primary-checkout mandate remains in either Task 3 file (`agents/skills/plans/phase-0-placement.md` and `agents/skills/plans/SKILL.md`: flatten each file and confirm every placement mention is resolution-conditional or quotes the policy paragraph) [class: REPOSITORY_TEST] (receipt: round-2 reviewer's own flatten-and-classify sweep, both files: resolution-conditional lines 5/7/10/14/26/28, predicate-conditioned arms 18/20/22, policy/canonical citations 5/14/22, neutral mechanics elsewhere; no unconditional mandate remains; one round-1 blocking residual at line 10 resolved by the parent's focused fix before this tick)
- [x] Commit: `docs: condition the plans authoring placement on the project worktree policy` (receipt: worktree commit 796b19492 on exec/run-placement-must-honor-project-policy-t1, 4 files changed: both Task 3 skill files + the two Step 1.2b backlog rows riding the boundary commit)

### Task 4: Contradiction audit, pointer reconciliation, and consumer alignment

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `AGENTS.md`
- `agents/skills/bootstrap-ai-playbook/SKILL.md`
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan/recovery-and-integration.md`
- `agents/skills/execute-plan/invocation-and-orchestration.md`
- `agents/skills/plans/integration-points.md`
- `agents/skills/investigate/SKILL.md`
- `agents/skills/learn/SKILL.md`
- `agents/skills/learn/step-1-extract.md`
- `agents/skills/receiving-review/SKILL.md`
- `agents/skills/plans/handoff-and-done.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/template-unblock.md`

- [x] Run the classification sweep over every placement mention (`rg -ni "primary checkout|own worktree" agents/ AGENTS.md projects/`), classify each hit in the run log (already resolution-conditional: leave; operative restatement: fix line-neutrally in this task and list it; descriptive history or foreign project's own rule: leave); the panel's verified restatement set to classify and condition line-neutrally: `execute-plan/runtime-contract.md` (the line-split preserve-standard sentence), `execute-plan/run-setup.md` (the Phase 0 preamble's dedicated-branch sentence, the Step 0.1 and hard-gate placement literals, and the Step 0.1 verification line), `execute-plan/recovery-and-integration.md:5`, `execute-plan/invocation-and-orchestration.md:119`, `investigate/SKILL.md:14`, `learn/SKILL.md:60`, `learn/step-1-extract.md:185`, `receiving-review/SKILL.md:454`, `plans/handoff-and-done.md:28`, `maintenance/template-execution.md` (the line-split PER-EXECUTION WORKTREE block and the dispatch sentence), and any further hits the broadened sweep returns; record the full hit list in the run log [class: IMPLEMENTATION_REQUIRED]
- [x] Re-point the wrong-path Worktree-first-standard pointer family to the canonical homes (the section heading lives in `agents/skills/execute-plan/invocation-and-orchestration.md`, the canonical lifecycle bytes in `agents/skills/execute-plan/worktree-first.md`): discover the family line-split-safely with a citation-path sweep (`rg -n "Worktree-first standard|execute-plan/SKILL.md" agents/`), then re-point every instance in `agents/skills/plans/integration-points.md`, `agents/skills/maintenance/template-authoring.md` (all instances), `agents/skills/maintenance/template-unblock.md`, `agents/skills/maintenance/template-execution.md`, plus any further wrong-path instance the sweep returns [class: IMPLEMENTATION_REQUIRED]
- [x] `AGENTS.md` placement bullet: condition the blanket wording on the placement resolution (worktrees resolution keeps the own-worktree rule including the direct-to-main writers; primary resolution keys the primary checkout on the run's task branch; absent facts or absent key defers to the project facts document), keeping the bullet's line count [class: IMPLEMENTATION_REQUIRED]
- [x] `agents/skills/bootstrap-ai-playbook/SKILL.md`: re-point both policy-paragraph citations that name `agents/skills/execute-plan/SKILL.md` (the placement ask's full-semantics pointer and the consumer row) to `agents/skills/execute-plan/worktree-first.md`, and align the ask's one-line primary summary with the operative resolution semantics (all work in the primary checkout on the run's task branch, one run at a time, base-branch checkout for landing), keeping the line counts [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: align the guidelines, profile pointers, and consumers with the placement resolution` (receipt: worktree commit 4b6850edb on exec/run-placement-must-honor-project-policy-t1, 16 files changed 42+/42- line-neutral: the 15 boundary files plus the sweep-returned plans/plan-lifecycle.md operative restatement folded in under the plan's Plan-related extension)

### Task 5: Validation and landing riders

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md` *(deleted)*

- [x] Run the `## Validation Commands` block from the worktree root; record each gate's outcome in the run log [class: REPOSITORY_TEST] (receipt: gates 1-5 pass fresh (GATE1 policy section, GATE2 span negatives + conditioned positives, GATE2b wrong-path family, GATE3 bootstrap rc-split, GATE4 byte-budget OUTCOME: pass, GATE5 em-dash exit 0); gate 6 `mise run test:required` first run status failed on one shard accounting_error (scripts/test_maintenance_d17_continuation_scenarios.py, f=0/e=0/sk=0, subtest-sharding artifact; suite green standalone x2: 13 passed + subtests), bounded retry full suite passed 1383/1383, 62 suites, 94.8s; outcomes recorded in task-5-implement.log.md)
- [x] Delete the origin backlog item as a delete-only rider commit on the run branch, so the implementation landing carries it (the plan's dispatch entry file is deleted by the plan's own authoring landing per the plans lifecycle, not by execution) [class: IMPLEMENTATION_REQUIRED] (receipt: worktree commit 602ecc41f, delete-only, 1 file changed 38 deletions, docs/history/backlog/2026-11-24-done-ignores-project-worktree-policy.md)
- [x] Land the run branch with the landing helper and the required suite as the test command; the landing lean check (A5) measures the Lean claim against the real diff [class: IMPLEMENTATION_REQUIRED] (receipt: parent-owned landing via bash scripts/land_squash.sh land exec/run-placement-must-honor-project-policy-t1 --test-cmd mise run test:required --base main, run from the placement root; this tick rides the landing squash; recorded pre-squash tip 0f86114be; the landing lean check A5 measures inside the landing; outcome verified by the landed-commit test recorded in the manifest and final report)

## Disposition of question file

- Question file: docs/history/questions/2026-11-26-run-placement-plan-surface-lean-check-adjudication.md
- Resolution: operator (answered 2026-11-28); the operator's answer, verbatim: "Approve the eleven files (Recommended)"
- Deciding commit: d78cf26d2 (2026-11-28) recorded the answer on the base branch.
- Why the question existed: the landing lean check refused the branch with eleven `outside the plan surfaces` paths (execute-plan-stack/SKILL.md, archive-and-cleanup, implementation-loop, launch-rules-and-gates, read-only-verification-lane, subagent-prompts, maintenance/SKILL.md, decisions, scheduling, plans/plan-lifecycle, self-heal/SKILL.md); the plan's Plan-related extension arm had admitted those files by prose the checker cannot parse.
- This landing deletes the question file in the same change: its `for:` list named only this plan, and this archived plan records the answer and the deciding commit.
