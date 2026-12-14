# Plan: Name where the landing test command comes from

Backlog origin: docs/history/backlog/2026-12-14-done-landing-test-cmd-lacks-test-venv.md
Driving force: efficiency
Surface: agents/skills/done/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: README.md mise.toml:1-10 scripts/run_required_test_suite.py:1428 agents/skills/done/SKILL.md:81 b5f409892
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-15-plan-review-done-landing-test-cmd-lacks-test-venv-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.5h total, largest task 0.5h
Executed: yes

## Terms

- Landing test command: the string given to `land_squash.sh land --test-cmd`. The helper runs it before the merge lock and again after each rebase.
- Required suite: the full test inventory that the repository's own docs name as its required tests.
- Test environment: the Python virtual environment that the required-suite runner needs. The runner refuses to start without it.
- Task runner: a tool that runs a named repository task with its environment already set. This repository uses `mise`.
- Dry patch: a trial edit of the planned text, measured and then reverted, used to price the plan.
- Net growth: non-test lines added to harness surfaces (paths under `agents/` or `scripts/`, and `AGENTS.md`) minus lines removed.

## Why

The `done` skill tells a session to give the landing the repository's own required tests, but it does not say where the repository names that command. A session that guessed a bare runner call failed two landings, because the runner needs its test environment and the repository already sets it in a task. The skill must point at the source that the repository already has.

## Gist & Examples

TLDR: reword one bullet of `done` Step 3 so the landing test command comes from the repository's own docs and runs through its task runner, for efficiency (no failed landings from a missing environment).

The change is in place and adds no line. The first sentence of the first bullet of Step 3 in `agents/skills/done/SKILL.md` changes. The rest of that bullet (the narrowing rule and the attribute-before-retry rule) stays word for word.

- Before: "Give the test command the repository's own required tests."
- After: "Use the command the repository's own docs (its `AGENTS.md` or `README.md`) name for the required suite as the test command, and run it through the repository's task runner when one is named, so the test environment is set."

The new sentence names no tool, path, or variable of this repository, so the skill stays language-agnostic and repository-agnostic.

Examples:

- Before: a closeout runs `land_squash.sh land <branch> --test-cmd "python3 scripts/run_required_test_suite.py"`. The runner refuses ("run the required-suite runner with the configured test virtual environment active"), and the landing fails before the merge lock. After: the session reads `README.md`, finds `mise run test:required`, and passes that command. The task sets the environment, and the suite runs.
- A repository whose docs name no required-suite command. The sentence gives no source there, so the session behaves as it did before this change. The change does not make that case worse.
- A repository whose docs name a plain command and no task runner. The session passes that command as it is.
- A delta that touches no witness-pinned surface. The narrowing rule in the same bullet is unchanged, so the session can still narrow to the changed paths and record it.
- The full task run goes red under host load (seen once in the two measurement runs, in the runner's own self-tests). The attribute-before-retry sentence, unchanged, tells the session to wait for the load to drop and retry once.

Rejected shapes, each with its evidence:

- A facts key that holds the command. It adds a key and a reader for one command that `README.md` already names, and no incident beyond this landing is witnessed.
- A wrapper script that sets its own environment. `mise.toml` already sets it for the task, so a wrapper is a second place to drift.
- Removing the runner's refusal (`scripts/run_required_test_suite.py:1428`). It stopped both failed attempts before the merge lock and named its cause, so it has shown protective value.
- Leaving the text unchanged. It cost two failed landings in the witnessed closeout, and nothing in the skill prevents a repeat (`docs/history/backlog/2026-12-14-done-landing-test-cmd-lacks-test-venv.md`).

## Outcome

Aim: a closeout takes the landing test command from a source the repository already has, so the landing does not fail on a missing test environment.

- The first landing attempt of a closeout runs the required suite in the right environment.
- The skill adds no new key, script, check, or line.
- The runner keeps its refusal, so a wrong environment still stops a landing before the merge lock.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and it removes none. It adds no blocking review-layer step beyond the standing pre-landing skill review that `done` Step 3 already requires for skill changes. Measured by dry patch on 2026-12-15 on a temporary copy (the working tree was not edited): line 81 of `agents/skills/done/SKILL.md` stays one line, and the file stays at 125 lines. The bullet grows from 590 to 754 characters (+164 bytes), and the file stays far under its cap of 20281 bytes in `scripts/skill_text_budget_caps.json` (15541 bytes now, 15705 after the edit). Task 1 re-measures the real edit.

## Assumptions

- assume the repository names its required-suite command in `README.md`; basis: its Required Test Suite section gives `mise run test:required`, and `mise.toml` sets `AI_PLAYBOOK_TEST_VENV` and the PATH entry for that task.
- assume the full required suite fits inside the task's own limits when run through the task runner; basis: two runs of `mise run test:required` on 2026-12-15 in this plan's authoring worktree, at a machine load average near 17. The first took 177 seconds and ended red, with three failures in the runner's own self-test suite (`scripts/test_required_test_suite.py`). The second took 154 seconds and passed (1907 tests, 72 suites). The self-test suite passes alone (76 of 76 tests, 56 seconds), so the first red was host load, which the attribute-before-retry sentence of the same bullet already covers. The task entry in `mise.toml` has a 270 second suite timeout and a 295 second task timeout, so both runs fit.
- assume no test pins the first bullet of Step 3; basis: a search of `scripts/` and `agents/` for the bullet's sentences found only the skill file itself. `scripts/test_linked_sync_instruction_contract.py` reads only the delegation sentence of Step 3, and `scripts/test_lessons_recovery_contract.py` reads only the Step 1 recovery span.
- assume the task and its environment variable came from commit `b5f409892` (2026-11-20), which also edited `agents/skills/done/SKILL.md`; basis: a search of the repository history for the variable in `mise.toml` returns that commit only, and its diff of the skill changes unrelated lines (punctuation in Step 0 and the workflow continuity paragraph), not the Step 3 test-command bullet. The prompt entry's claim that this commit did not touch the done skill is therefore replaced by this narrower reading.
- assume the runner's refusal stays; basis: it stopped both failed attempts before the merge lock and named its cause (`scripts/run_required_test_suite.py:1428`), so it has shown protective value.
- assume a repository that names no required-suite command is out of scope; basis: no such repository is witnessed, and the skill's other text already covers a session that must choose a command.
- assume the `test_suite_policy` reading is a separate question; basis: the facts key `test_suite_policy` (value `focused-never-full`) is read by the execute-plan run setup, while `done` Step 3 states its own default of the full inventory. This plan does not decide between them. The backlog row names the question, and a new row is filed only when the difference causes a witnessed failure.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the new sentence names a source (the repository's own docs) and a method (the task runner), and the rest of the bullet is unchanged word for word.
- simplicity: the file keeps 125 lines, and nothing is added to the runner, `mise.toml`, the facts document, or `land_squash.sh`.
- portability: the sentence names no tool, path, or variable of this repository.

**Done when:**
- Line 81 of `agents/skills/done/SKILL.md` starts with the new sentence and keeps the narrowing rule and the attribute-before-retry rule unchanged.
- The skill file still has 125 lines, and the Validation Commands pass.
- The pre-landing skill review check that `agents/skills/how-to-write-skills/SKILL.md` names (section "Finish with Review") passes for the diff.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/done/SKILL.md` (Task 1)

**Tests:**
- none: the change is prose only, and no existing test pins the reworded sentence.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/run_required_test_suite.py`, `mise.toml`, the facts document, and `scripts/land_squash.sh`; the runner and its task already work, and a wrapper or a changed refusal is a rejected alternative.
- The `test_suite_policy` question; it gets its own row if it causes a witnessed failure.

## Validation Commands

```bash
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/done/SKILL.md
grep -c "Use the command the repository's own docs" agents/skills/done/SKILL.md
grep -c "Give the test command the repository's own required tests" agents/skills/done/SKILL.md
wc -l agents/skills/done/SKILL.md
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/done/SKILL.md
```

Expected: the numstat shows one added and one removed line; the first grep prints 1; the second prints 0; `wc -l` prints 125.

### Task 1: Reword the first bullet of done Step 3

Context surface: the plan's Terms, this task, and the Gist & Examples before and after text; referenced, never restated.

Files:
- `agents/skills/done/SKILL.md`

The change is prose only, so its witnesses are review checks of the skill text and the Validation Commands.

- [ ] In `agents/skills/done/SKILL.md` Step 3, the first bullet starts with the "After" sentence of Gist & Examples, and its narrowing rule and attribute-before-retry rule are unchanged; given the diff, expects exactly one changed line, with the same line count. [class: IMPLEMENTATION_REQUIRED]
- [ ] Review witness: given the new sentence, expects no tool, path, or variable name of this repository in it, and expects `AGENTS.md` and `README.md` as the only file names. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the Validation Commands; expects the numstat, grep, and `wc -l` results stated there and no new blocking class from `skill_text_budget.py`. [class: REPOSITORY_TEST]
- [ ] Run the pre-landing skill review check that `agents/skills/how-to-write-skills/SKILL.md` names, on the exact diff; expects no blocking finding on the revised bytes. [class: REPOSITORY_TEST]
- [ ] Commit: `skills: name where the done landing test command comes from`; the message states the re-measured `git diff --numstat` for the file, and the Gate delta line is updated if it differs from one line and about 164 bytes. [class: IMPLEMENTATION_REQUIRED]
