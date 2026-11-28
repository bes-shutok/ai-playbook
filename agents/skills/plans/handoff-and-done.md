## Execution Handoff

### Runtime-neutral handoff contract

The sequential execution contract and structured worker-result requirements
live in `agents/skills/execute-plan/runtime-contract.md`. Execute-plan uses the
host-native sub-agent capability to implement one task at a time. The parent
owns task selection, validation, checkpointing, commit, and review handoff.

After saving, offer:

> "Plan saved to `{plans_dir}/<filename>.md`. Ready to execute with `execute-plan`, in this session manually, or hand off to a new session?"

**Plan path without invocation:** the user can reference an existing plan file under `{plans_dir}` without invoking execute-plan. The reference is an `@` mention or a filename only. The signs: no `execute plan`, no shorthand `execute`/`implement`/`run` + plan path, no `/execute-plan`, skill not attached. Then **do not** assume implementation. Run the three-way gate from the `execute-plan` skill (execute-plan / manual / read-only) before any production code edits.

**Automated execution:** use the `execute-plan` skill (reads same paths from `.ai-playbook/facts.md`). Archive to `{plans_completed_dir}/`. Write session logs under `{tmp_dir}/execute-plan/<slug>/` on success only.

**Manual execution in this session:** Use `tdd-guide` and `unit-test-runner` per task (fresh output before marking the task complete). One task per commit. Use `done` only when the user ends the session (learn + commit across repos). Do not use this path when the user asked for `execute-plan` / `/execute-plan`. A manual run's completion pass performs the same follow-up conversion step the `execute-plan` skill's Phase 4 carries. Order it to precede the manual path's archive move. The pass is prose-only, with no fail-closed net.

## Final Step: Run `done`

**Budget gate:** run the Budget gate here per the Budget gate section before the final `done` handoff.

Invoke the `done` skill as the last step of the plans workflow. Do this after three things. The plan file is saved. The review gate reports `ready=yes` (or the user accepted the plan's `## Residual findings`). The execution-handoff choice has been offered. This finalizes the plan-creation session. `learn` captures any cross-repo lessons. The plan file and its review artifact are committed on the authoring branch (`plan/<slug>`). The branch lands with `land_squash.sh`.

**Loop-step binding:** the authoring run's last steps record the same D-18 exit steps even outside maintenance work. The With-`maintenance` integration point binds those steps. The exit steps live in `docs/maintenance/operator-directives.md`. They include the closing `loop-liveness:` line. They include its dispatched-child step in `agents/skills/maintenance/duties-core.md`. They include the exit-token recording. They include the boundary quota probe per the quota part of maintenance's Step 4. They include the starvation composition per the Loop modes Starvation switch paragraph in `agents/skills/maintenance/SKILL.md`. The composed D2 scan-hold sentence in `agents/skills/maintenance/decisions.md` is the in-file composition home.
The binding applies even when the dispatch never routed the session through the maintenance router. The structural trigger is the same. It is a scheduler state file existing at the primary checkout. That file is the first `git worktree list --porcelain` entry's `.ai-playbook/scheduler-state.json`. The per-run-directive classification is the same. An interactive one-shot ask whose picks are complete exits through D-18's per-run-directive composition clause. `directive-cap` names the ask, never `queue-empty`. The survey-only precedence clause and its resolution mechanics are the same. The composition never fires where the Project-class guard's survey-only resolution or the `survey_only` flag stands the work streams down. Resolve that condition before composing. Read the facts document's `project_type` under the guard's confirmation semantics. Read the `survey_only` flag at the primary checkout's state file.

**Landing handoff:** under the worktrees resolution the authoring session works in its own worktree on `plan/<slug>`. Under the primary resolution the primary checkout on `plan/<slug>` is the placement root. One run holds it at a time. Its `wip:` checkpoint commits stay on that branch. Under the worktrees resolution the plans skill never commits in the primary checkout. The `done` skill's Step 3 lands the branch. It runs `land_squash.sh land plan/<slug> --test-cmd <cmd>` from the placement root. Under the primary resolution, check the base branch out in the placement root first. The landing squashes, rebases onto the base branch, and runs tests outside the lock. Then it runs `git merge --ff-only` inside the merge lock. A refusal after the single retry keeps the authoring branch (the claim) and reports it to the operator. After the landing, the last steps follow the Worktree-first standard (lifecycle steps 5 and 6). Copy the gitignored review artifacts to the primary reviews home and verify each with `cmp`. Then, under the worktrees resolution, run `git worktree remove` and `git branch -d plan/<slug>`. Under the primary resolution the landing deletes the task branch per the policy's landing clause. A worktree with uncommitted owned files is not removed. Make a `wip:` checkpoint commit on the branch or copy the file first. A run that stands down before its first plan-file write also removes its own empty worktree and branch. This applies under the worktrees resolution. A stopped landing keeps the branch and deletes the worktree after the artifact check. Under the primary resolution the branch dispositions alone apply, per the landing clause. In the last steps of an orchestrated authoring run, the owning orchestrator performs the removals. It verifies that the ref is gone (the registration too under the worktrees resolution). When these last steps answer a cleanup request spanning multiple resources, the report follows the Resource cleanup disposition contract. The contract's home: `## Resource cleanup disposition` in agents/skills/self-heal/SKILL.md.

**Scope:** the `done` run covers only this plan-creation session's changes (plan file, review artifact). It does **not** start implementation or mark plan tasks complete.

**Skip only when:**
- The user explicitly says "not yet" / "wait" / "I'll commit myself"; honor that and stop.
- The execution-handoff gate selected `execute-plan`, and the user wants the plan commit folded into the first task's `done`. In that case, say so and let `execute-plan` own the first commit.

**Completion claims:** this session reports completion of the plan-creation work only after three conditions hold. First, the landing succeeded (the landed commit hash, or the kept branch name and reason when the landing stopped). Second, the plan and review artifacts are verified at their primary homes. Third, the authoring branch (and worktree under the worktrees resolution) are removed or reported as kept. A review verdict (`ready=yes`) is review-readiness evidence, never completion evidence. Each sanctioned deferral is honored and reported as the deferral it is, never as completion. The sanctioned deferrals: the user saying "not yet" / "wait" / "I'll commit myself"; the execute-plan first-task-ownership fold.

**Continuation discipline (the last steps):** at every resumption boundary, the session first re-derives the remaining Final Step obligations. The boundaries sit inside the last steps. The re-derivation reads durable state: the plan's task boxes, the review-gate state, the placement's disposition state, the landing state. The session answers a status question briefly from that derivation. Then it continues to the next obligation. The completion report claims verified completion only and names remaining exceptions precisely.

**Do not skip** just because the plan file looks small or the session feels incomplete. The plan file and its review artifact are deliverables; `done` is the canonical commit path for them.

Announce: "Running `done` to finalize the plan-creation session (learn + commit + land)."
