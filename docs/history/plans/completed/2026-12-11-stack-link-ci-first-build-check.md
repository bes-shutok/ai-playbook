# Plan: Record First-Build Host-Link Guidance for Stacked Pull Requests

Backlog origin: docs/history/backlog/2026-12-11-stack-host-merge-commit-breaks-ci-merge-with-target.md
Driving force: efficiency
Surface: agents/skills/execute-plan-stack/SKILL.md
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-11-stack-link-ci-first-build-check-machinery.md
Plan review record: .ai-playbook/reviews/2026-12-11-plan-review-stack-link-ci-first-build-check-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (ab96f8e0f3b4b69b167365ab62cded263f5dd0d5)

## Terms

- **Host stack link:** the hosting service's link between pull requests in a stack. It can change the reference used by a build.
- **Merge-with-target step:** a build step that merges a pull request branch with its target branch before checks.
- **First build:** the first finished build of the first draft pull request that started under the complete host stack link.
- **Draft pull request:** a pull request opened for review but not ready to merge.
- **Continuous integration:** automated builds and checks that run when a pull request changes.
- **Target repository facts file:** the local `.ai-playbook/facts.md` file for the repository where the stack runs.
- **Prose note:** a short plain-text fact in the facts file, without a new setting or key.
- **Non-blocking duty sentence:** an instruction to check or record something without stopping the workflow.
- **Non-test line change:** the changed line count after excluding test files.
- **Focused-never-full:** this repository's policy to run focused validation and not the full suite.
- **Stack-run-gates prompt:** `docs/history/prompts/plan/2026-12-10-stack-run-gates-check-no-artifact.md`, which covers stack steps 4, 5, and 8.
- **Skill text budget script:** `scripts/skill_text_budget.py`, which checks the shared skill files against their byte limits.
- **Pull request workflow:** `agents/skills/github-pr-workflow/SKILL.md`, which owns general pull request mechanics.

## Why

A host stack link changed the reference that a consumer project's build received. Every stacked pull request then failed at the merge-with-target step, and several review cycles passed before the cause was found. Recording the conditional diagnosis can save those cycles in future stack runs.

## Gist & Examples

TLDR: Read and record the first stacked pull request build that started under the complete host link, so future runs spend fewer cycles diagnosing host-link failures through the force of efficiency.

Before: Step 6 creates each draft pull request and verifies its base, draft status, and reviewer. It does not read a build result under the complete stack link.

After: Once all planned pull requests exist and the complete stack link is established, the run reads once the first finished build of the first draft pull request that started under that link. If no build has started under the link, it triggers a fresh build and reads the result after it finishes. A merge-with-target failure without a code cause leads the run to suspect a host stack link, follow the recovery path, and record a prose note for the next run. This deferred check does not delay creation of the next task.

Edge cases: The instruction applies only when the first build fails at merge-with-target and the diff shows no code cause. It says the host link can change the build reference; it does not claim that every link causes a failure.

## Outcome

A stack run checks the first finished build of its first draft pull request that started under the complete host stack link and records a conditional host-link diagnosis for future runs.

- After all planned pull requests have been created and the complete stack link exists, the run reads the first finished build that started under that link once; if no build has started under the link, it triggers a fresh build and reads the result after it finishes. This deferred check does not delay creation of the next task.
- A failure in the linked-state build's merge-with-target step with no code cause leads the run to suspect the host stack link before editing code.
- The run unlinks the stack or retargets the first pull request to the configured base branch, then closes and reopens each affected pull request to start a fresh build.
- The run records the finding as a prose note in the target repository facts file, without adding a key.

Gate delta: Add one non-blocking duty sentence and one linked-state first-build read per matching stack run; trigger a fresh build when the initial build predates the complete stack link. Witness: the consumer-project incident in the origin. Expected catch: each stack run with this CI shape and a host link. False-positive cost: one extra read plus a possible fresh build and unnecessary host-link unlink or retarget, close/reopen cycle, and rebuild. Review date: 2027-03-11. No blocking gate, refusal, validator, field, record type, or machinery removal. Operator approval is in the question file.

## Assumptions

- assume Step 6 owns the new clause; basis: it creates the draft pull request and verifies it immediately before the next task, while the separate stack-run-gates prompt covers Steps 4, 5, and 8.
- assume the note belongs in the target repository facts file as prose; basis: the prompt rejects a facts key and names the facts file as the persistent home.
- assume a failed merge-with-target step with no code cause is the only trigger; basis: the incident covers one host-link failure and the prompt rejects a universal claim.
- assume the sentence is replaced in place; basis: the prompt asks for one existing sentence and zero or lower net non-test line growth.
- assume the only new validation is a focused check of the changed instruction and the existing skill budget gate; basis: the target is prose and the project test policy is `focused-never-full`.
- assume only the stack skill needs a documentation edit; basis: it owns stack task order and draft creation, while the pull request workflow owns general mechanics and no catalog entry changes.

Decision points requiring a grill: Use Step 6 in `agents/skills/execute-plan-stack/SKILL.md` and keep the note as prose (decision, source: plan prompt and skill ownership; date: 2026-12-11; sections: Outcome and Task 1); add the non-blocking duty sentence (decision, source: operator answer `"1"` in `docs/history/questions/2026-12-11-stack-link-ci-first-build-check-machinery.md`; date: 2026-12-11; sections: Outcome and Task 1).

## Standing constraints

- Keep the check conditional and non-blocking. Use "can" and "suspect". Add no facts key. Leave Steps 4, 5, and 8 unchanged for the separate stack-evidence work.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: after the full link exists, the workflow reads a build that started under it, and suspects a host link only when that merge-with-target step fails with no code cause.
- Efficiency: the conditional diagnosis and recovery are recorded once, without a new key or blocking gate.

**Done when:**
- After all planned pull requests exist and the complete stack link is established, Step 6's deferred check reads once the first finished build of the first draft pull request that started under that link; if no build has started under the link, it triggers a fresh one and reads the result after it finishes. The check does not delay next-task creation. It names the conditional diagnosis and recovery and records a prose note for later runs.
- The change adds no facts key, blocking gate, or duplicate rule in `github-pr-workflow`.
- The net non-test line change in the target skill is zero or less, and the repository's focused validation passes.

**Ship when:**
- None. This change is shared workflow guidance; any repository-specific note remains local to that repository.

## Review Scope

**Explicit must-fix:**

**Production code:**
- `agents/skills/execute-plan-stack/SKILL.md` (Task 1)

**Tests:**
- No supporting test file is declared. Select focused validation from repository evidence during execution.

**Plan-related extension:** implementation and review may change files not listed above only when causally related to this plan.

**Out of scope; reject unless plan-related:**
- `agents/skills/github-pr-workflow/SKILL.md`; reason: the warning is specific to linked stack runs and this plan keeps one source.
- Steps 4, 5, and 8 of `agents/skills/execute-plan-stack/SKILL.md`; reason: the stack-run-gates prompt owns those sentences.
- A per-repository facts key, a blocking green-build gate, or a ban on host stack links; reason: the approved scope records a conditional warning without those additions.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh touched
```

### Task 1: Add a conditional first-build check

Context surface: the plan's Terms, this task, and Standing constraints.

Files:
- `agents/skills/execute-plan-stack/SKILL.md`

- [x] In Step 6, replace one existing sentence in place. After all planned pull requests exist and the complete stack link is established, read once the first finished build of the first draft pull request that started under that link; if no build has started under the link, trigger a fresh one and read its result after it finishes. Do not delay next-task creation for the deferred check. If merge-with-target fails and the diff shows no code cause, suspect a host stack link before editing code. [class: IMPLEMENTATION_REQUIRED]
- [x] Recover by unlinking the stack or retargeting the first pull request to the configured base branch, then close and reopen each affected pull request. When the run suspects a host link, record the finding as a prose note in the target repository facts file. Use no new key; say "can" and "suspect". [class: IMPLEMENTATION_REQUIRED]
- [x] Leave Steps 4, 5, and 8 unchanged. Hold the net non-test line change at zero or less. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the repository's focused validation for the changed skill, including the byte-budget gate, public-hygiene scan, and em-dash check. Select any supporting test from repository evidence. [class: REPOSITORY_TEST]
- [x] Commit: `docs: record first-build stack-link guidance`

## Disposition of migrated backlog items

- docs/history/backlog/2026-12-11-stack-host-merge-commit-breaks-ci-merge-with-target.md: completed by this plan; the origin row is deleted in the archive commit.

## Disposition of question file

- Resolution: operator.
- Question file: docs/history/questions/answered/2026-12-11-stack-link-ci-first-build-check-machinery.md (both for: entries are removed in the archive commit; the file moves to answered/ because it approves machinery).
- Answer: 1 (verbatim operator answer from the question file).
- Deciding commit: this archive landing, 2026-12-12.
