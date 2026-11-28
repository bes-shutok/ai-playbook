# Plan: Keep workers active during long checks

Backlog origin: docs/history/backlog/2026-11-05-execute-plan-implement-template-long-command-liveness.md
Driving force: efficiency
Surface: agents/skills/execute-plan/subagent-prompts.md
Fix level: cause
Triggers: T1 no, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-28-execute-plan-long-command-liveness.md
Plan review record: .ai-playbook/reviews/2026-11-28-plan-review-execute-plan-implement-template-long-command-liveness-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (branch tip 04feba24bb73e22b7c9436d8451ab2ac3a54ca8f; pre-archive flip; squash-landed via land_squash)

## Terms

- **Worker:** an agent assigned to complete one task.
- **Worker prompt:** the shared instructions sent to an implement worker.
- **Bound check:** a command listed in the worker prompt that must pass before the worker returns.
- **Long check:** a bound check expected to run longer than the worker-inactivity window.
- **Worker-inactivity window:** the time the runtime allows a worker to give no sign of activity before it can stop the worker.
- **Foreground:** a command runs while the worker waits for it.
- **Background:** a command runs while the worker can do other work.
- **Poll:** read the current status of a running command.
- **Command log:** a file that stores output from a running command.
- **Execution log:** the worker's task log at `<IMPLEMENT_LOG_PATH>`.
- **Progress entry:** a record in the execution log that names one finished check and its result.
- **Rule 8:** the current worker instruction to update the execution log before return.
- **Primary class anchor:** the source section that owns the prompt behavior in this task.
- **T1 recurrence:** three or more recent backlog items or plans name the same changed file.
- **T2 machinery on machinery:** the harness made the failing behavior possible, and the fix adds a shared duty, check, or similar rule.
- **T3 shallow fix:** the fix does not reach the deepest cause supported by the evidence.
- **T4 scope:** a cause-level fix needs a file outside the plan's declared scope.
- **Machinery:** a shared duty, gate, check, or record that changes how work is done.
- **Witness:** a record that supports the need for new machinery or duty.
- **Expected catch frequency:** how often the new duty is expected to prevent the observed failure.
- **False-positive cost:** extra work when the duty runs but the worker would not have stopped.
- **Review date:** the date to decide whether to keep, change, or remove the new duty.
- **ASD-STE100 Issue 9:** the standard and dictionary the repository uses for authored technical English where they apply.
- **Resolution: operator:** the plan follows an answer in a question file because the cause fix adds a shared duty or changes behavior across projects.

## Why

Workers must pass every check listed in their prompt. A long check can run with no worker activity, so the runtime can stop the worker before it records the result. Rule 8 requires an end log but gives no steps for a long check.

## Gist & Examples

TLDR: Efficiency: add clear steps for long checks to the shared worker prompt so workers can save results and avoid repeated test runs.

**Before:** A worker starts a long test in the foreground. The worker gives no sign of activity. The runtime stops the worker before it records the result.

**After:** The worker finds the active worker-inactivity window in the runtime context or runtime documentation. The worker starts a long check in the background, saves its output to a command log, and polls at an interval shorter than that window. The worker adds a progress entry when each check ends.

**Edge cases:** A short check keeps its current path. If the runtime does not state its worker-inactivity window, do not guess. Use short, output-producing parts or record enough state to resume. If neither option can keep the check active and its result available, save the resumable state and report blocked. Do not report success until every bound check passes.

## Outcome

Workers complete and record every required check, even when a command runs longer than the worker-inactivity window.

- The shared prompt says when to run a check in the background and where to save its output.
- The prompt tells the worker where to find the active worker-inactivity window and to poll before that window. It also tells the worker not to guess when the value is unavailable.
- When the value is unavailable, the worker uses short, output-producing parts or records resumable state. If neither option can keep the check active and its result available, the worker saves the state and reports blocked.
- The worker records each finished check while keeping the rule that all bound checks must pass before return.

Gate delta: add one shared worker duty for long checks. Refusal classes: none added. Hard gates: none added. Fences: none added. Protocol layers: no runtime protocol change. Schema fields: none. Task-pause conditions: the worker reports blocked when it cannot find the inactivity window and cannot keep the check active with short parts or saved resumable state. External surveys: none. Blocking review duties: none added. The answered operator question in `docs/history/questions/2026-11-28-execute-plan-long-command-liveness.md` is the admission witness. Expected catch frequency: every bound check expected to outlast the worker-inactivity window; two lost-worker cases were recorded in 2026. False-positive cost: status polls while the command runs and one progress entry for each long check. Review date: 2027-02-28; keep the duty only while it reduces lost results and repeated checks. The change reduces worker restarts and repeat test runs.

## Assumptions

- The shared worker prompt is the only maintained copy; the runtime skills path resolves to the canonical `agents/skills/` tree. Basis: the local runtime path is a symlink to that tree.
- The inactivity window can vary by runtime. The rule will use the value in the runtime context or documentation and will not set a fixed time. If the value is unavailable, the worker will not guess and will use the stated fallback. Basis: the backlog records a window of about ten minutes for one observed runtime.
- The current execution log format can hold a progress entry after each check. Basis: `agents/skills/execute-plan/agent-logs.md` allows workers to update their log before return and records each command result.
- Sources inspected: the backlog item, the shared worker prompt, lesson 230, the log format, and the plan rules, read on 2026-11-28. This is not a tracker-linked request.
- Scope extensions: none proposed.

Decision points requiring a grill: add one shared rule for long checks; accepted by the operator's "sure" reply; source: `docs/history/questions/2026-11-28-execute-plan-long-command-liveness.md`; date: 2026-11-28; affected section: Task 1.

## Standing constraints

- Follow the ASD-STE100 Issue 9 policy in `docs/AGENTS.md` for authored prose where it applies. Keep project terms clear and consistent.
- Keep all bound checks required and passing before the worker returns.
- Do not name a specific runtime or command tool in the shared worker prompt.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: each long check runs with saved output, a poll interval shorter than the inactivity window found in runtime context or documentation, and a progress entry after it ends. If the value is unavailable, the worker does not guess and reports blocked when it cannot keep the check active and its result available.
- Completeness: Rule 8 still requires the worker to pass every bound check and to write the full return log.
- Portability: the prompt describes how to find the worker-inactivity window and names no runtime or command tool.
- Cost: for each long check, the worker finds the inactivity window, runs the check in the background, saves its output, polls while it runs, and adds one progress entry when it ends. If the window is not available, the worker uses short parts or saves state to resume.

**Done when:** Rule 8 gives the worker the required long-check steps, all current return and check requirements remain, and each Validation Command passes.

**Ship when:** none; this is a local prompt change with no external release step.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:** none.

**Tests:** none.

**Documentation:**
- `agents/skills/execute-plan/subagent-prompts.md` (Task 1; the `Implement Task` prompt, Rule 8).

**Plan-related extension:** include another file only if source review shows that Rule 8 cannot meet this plan's acceptance checks by itself.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/implementation-loop.md`; it passes the bound checks into the shared prompt and does not hold a second copy of the worker rule.
- `agents/skills/execute-plan/agent-logs.md`; the current log format supports command results and worker updates, so this plan does not change its format.
- `README.md`; this plan does not change the skill catalog or usage.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check --skills-dir agents/skills
```

### Task 1: Add long-check steps to the shared worker prompt

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/subagent-prompts.md`

Primary class anchors:
- `Implement Task` in `agents/skills/execute-plan/subagent-prompts.md`, the shared worker prompt.

- [x] Long-check behavior: for a bound check that can outlast the worker-inactivity window, the worker finds the active window in runtime context or documentation, runs the check in the background with output saved to a command log, polls more often than the window, records each finished check in the execution log, and returns success only after every bound check passes.
- [x] Update Rule 8 to require background output capture for a long check, a poll interval shorter than the worker-inactivity window, no silent wait past that window, and a progress entry after each check ends.
- [x] When the runtime does not state the worker-inactivity window, direct the worker not to guess. It uses short, output-producing parts or records enough state to resume. If neither option can keep the check active and its result available, it saves the state and reports blocked.
- [x] Keep every bound check required before return and keep the existing full-return log requirement.
- [x] Check the skill text budget. If this file exceeds its blocking cap, delete at least the added byte count from this same file in the same change; treat advisory ratchet results as warnings, and add no separate growth note.
- [x] Read Rule 8 after the change and confirm each acceptance check above. Do not add a runtime-specific command tool or a second copy of the new rule.
- [x] Run all Validation Commands.
- [x] Commit: `skills: prevent lost results from long checks`

## Documentation Impact Assessment

- `agents/skills/execute-plan/subagent-prompts.md`: update Rule 8 in the shared `Implement Task` prompt (Task 1).
- `agents/skills/execute-plan/agent-logs.md`: no change; it already supports worker log updates and command results.
- `docs/maintenance/development_lessons.md`: no change; lesson 230 already records the failure and the recovery steps.
- `README.md`: no change; the skill name, path, and use do not change.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-05-execute-plan-implement-template-long-command-liveness.md` was promoted into this plan and completed. The origin file is deleted in this archive transition.

## Disposition of question file

- Resolution: operator
- Operator answer: "sure" (`docs/history/questions/2026-11-28-execute-plan-long-command-liveness.md`, answered 2026-11-28)
- Deciding commit: `17a5ec6ff` (the commit that carried the answered question and this plan; the question file drops the plan and promoted backlog paths in this archive transition)
