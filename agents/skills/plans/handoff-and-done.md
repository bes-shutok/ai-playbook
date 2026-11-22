## Execution Handoff

### Runtime-neutral handoff contract

The sequential execution contract and structured worker-result requirements
live in `agents/skills/execute-plan/runtime-contract.md`. Execute-plan uses the
host-native sub-agent capability to implement one task at a time; the parent
owns task selection, validation, checkpointing, commit, and review handoff.

After saving, offer:

> "Plan saved to `{plans_dir}/<filename>.md`. Ready to execute with `execute-plan`, in this session manually, or hand off to a new session?"

**Plan path without invocation:** If the user references an existing plan file under `{plans_dir}` (`@` mention or filename only) without invoking execute-plan (no `execute plan`, no shorthand `execute`/`implement`/`run` + plan path, no `/execute-plan`, skill not attached), **do not** assume implementation. Run the three-way gate from the `execute-plan` skill (execute-plan / manual / read-only) before any production code edits.

**Automated execution:** Use the `execute-plan` skill (reads same paths from `.ai-playbook/facts.md`). Archive to `{plans_completed_dir}/`; session logs under `{tmp_dir}/execute-plan/<slug>/` on success only.

**Manual execution in this session:** Use `tdd-guide` and `unit-test-runner` per task (fresh output before marking the task complete). One task per commit. Use `done` only when the user ends the session (learn + commit across repos). Do not use this path when the user asked for `execute-plan` / `/execute-plan`. A manual run's completion pass performs the same follow-up conversion duty the `execute-plan` skill's Phase 4 carries, ordered to precede the manual lane's archive move, prose-only with no fail-closed net.

## Final Step: Run `done`

**Budget gate:** run the Budget gate here per the Budget gate section before the final `done` handoff.

After the plan file is saved, the review gate reports `ready=yes` (or the user accepted the plan's `## Residual findings`), and the execution-handoff choice has been offered, invoke the `done` skill as the last step of the plans workflow. This finalizes the plan-creation session: `learn` captures any cross-repo lessons, the plan file and its review artifact are committed on the authoring branch (`plan/<slug>`), and the branch lands with `land_squash.sh`.

**Loop-duty binding:** the authoring lane's closeout under this Final Step records the same D-18 exit duties the With-`maintenance` integration point binds for maintenance-lane work (`docs/maintenance/operator-directives.md`; the closing `loop-liveness:` line, its dispatched-child duty in `agents/skills/maintenance/duties-core.md`; the exit-token recording; the boundary quota probe per the Step 4 quota leg; the starvation composition per the Loop modes Starvation switch paragraph in `agents/skills/maintenance/SKILL.md`, with the composed D2 scan-hold sentence in `agents/skills/maintenance/decisions.md` as the in-file composition home) even when the dispatch never routed the session through the maintenance router, under the same structural trigger (a scheduler state file existing at the primary checkout, the first `git worktree list --porcelain` entry's `.ai-playbook/scheduler-state.json`), the same per-run-directive classification (an interactive one-shot ask whose picks are complete exits through D-18's per-run-directive composition clause, `directive-cap` naming the ask, never `queue-empty`), and the same survey-only precedence clause with its resolution mechanics (never firing where the Project-class guard's survey-only resolution or the state file's `survey_only` flag stands the lanes down, resolved by reading the facts document's `project_type` under the guard's confirmation semantics and the `survey_only` flag at the primary checkout's state file before composing).

**Landing handoff:** the authoring session works in its own worktree on `plan/<slug>`. Its `wip:` checkpoint commits stay on that branch, and the plans skill never commits in the primary checkout. The `done` skill's Step 3 lands the branch (`land_squash.sh land plan/<slug> --test-cmd <cmd>`): squash, rebase onto the base branch, tests outside the lock, then `git merge --ff-only` inside the merge lock. A refusal after the single retry keeps the authoring branch (the claim) and reports it to the operator. After the landing, the closeout follows the Worktree-first standard (lifecycle steps 5 and 6): copy the gitignored review artifacts to the primary reviews home and verify each with `cmp`, then run `git worktree remove` and `git branch -d plan/<slug>`. A worktree with uncommitted owned files is not removed: make a `wip:` checkpoint commit on the branch or copy the file first. A run that stands down before its first plan-file write removes its own empty worktree and branch the same way. A stopped landing keeps the branch and deletes the worktree after the artifact check. In this orchestrated authoring closeout the owning orchestrator performs the removals and verifies that the registration and the ref are gone. When this closeout answers a cleanup request spanning multiple resources, its report follows the Resource cleanup disposition contract (`## Resource cleanup disposition` in agents/skills/self-heal/SKILL.md).

**Scope:** the `done` run covers only this plan-creation session's changes (plan file, review artifact). It does **not** start implementation or mark plan tasks complete.

**Skip only when:**
- The user explicitly says "not yet" / "wait" / "I'll commit myself"; honor that and stop.
- The execution-handoff gate selected `execute-plan` and the user wants the plan commit folded into the first task's `done`; in that case, say so and let `execute-plan` own the first commit.

**Completion claims:** this session reports completion of the plan-creation work only after the landing succeeded (the landed commit hash, or the kept branch name and reason when the landing stopped), the plan and review artifacts are verified at their primary homes, and the authoring branch and worktree are removed or reported as kept. A review verdict (`ready=yes`) is review-readiness evidence, never completion evidence. Each sanctioned deferral (the user saying "not yet" / "wait" / "I'll commit myself"; the execute-plan first-task-ownership fold) is honored and reported as the deferral it is, never as completion.

**Continuation discipline (closeout phase):** at every resumption boundary inside the closeout phase, the session first re-derives the remaining Final Step obligations from durable state (the plan's task boxes, the review-gate state, the worktree's existence, the landing state), answers a status question briefly from that derivation, and continues to the next obligation. The completion report claims verified completion only and names remaining exceptions precisely.

**Do not skip** just because the plan file looks small or the session feels incomplete. The plan file and its review artifact are deliverables; `done` is the canonical commit path for them.

Announce: "Running `done` to finalize the plan-creation session (learn + commit + land)."
