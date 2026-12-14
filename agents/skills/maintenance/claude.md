# Claude Code runtime overlay

Load for Claude Code. This overlay owns quota source acquisition and the successor carrier; `quota-policy.md`, D-17, and D-18 own every decision and arm, taken unchanged. This overlay also states whether high context can block a pick. A section absent here (peak-pricing deferral, recurring-parent re-arm) means that behavior is absent on Claude, as with `codex.md`.

## Identity and quota source

- Runtime id `claude` is established by the runtime-provided session identity (`CLAUDE_CODE_SESSION_ID`, resolved by `scripts/session_channel.py`), never inferred from the host. It supersedes the harness-detection skip arm at both sites: the `quota-policy.md` Step 4 unsupported-harness skip and the `survey-arms.md` Quota snapshot with its governor refresh condition. With the id absent the skip arm stands.
- Reports carry the source name `claude-code-get-usage`. The model calls the `get_usage` tool (`mcp__ccd_session_mgmt__get_usage`, deferred: load it with ToolSearch first). It reports `plan.status` (`ok`, `unavailable`, `not_applicable`) and `plan.windows`: a `5-hour limit` window with `percentUsed` and an ISO `resetsAt`, plus a weekly window.
- Write the JSON result to a per-session usage file under the resolved tmp dir, named with the session id. Run `python3 scripts/quota_window_probe.py --runtime claude` and `python3 scripts/quota_governor.py --refresh|--consult --runtime claude --state-path <claude-specific state file>` with `CLAUDE_USAGE_JSON=<that file>` set inline on each call (the probe also takes `--usage-file`).
- The usage file is fresh for 15 minutes. Call `get_usage` again before each probe or governor refresh.
- Fail-open: `get_usage` absent or failing, `plan.status` not `ok`, no 5-hour window, or a stale or malformed file means quota unknown, nothing armed, and the loop continues per default.

## Arm binding

Every `quota-policy.md` arm (pause, stop-before-exhaustion, wait-for-reset, mid-run usage-limit) and every D-18 exit arm is taken unchanged. This overlay supplies only the carrier: where an arm arms a resume or successor, arm a scheduled task at that time; record the parked pick in the existing `pending_dispatch` record. High context alone never ends a Claude run while `autoCompactsAtPercent` is readable and no compaction has failed: the run keeps its state on disk, records no `loop-exit:context-wall`, arms or offers no successor for context alone, and takes the next pick. After a summary replaces earlier conversation, the run re-reads operator directives, the scheduler state file and plan state from disk before it acts. If `autoCompactsAtPercent` is absent or unreadable, or a compaction failed, the shared context-wall rule and its D-18 route apply. An execute-plan checkpoint above 85 percent while compaction works is handled by automatic compaction: record the reading with telemetry action `shed`, and do not count the checkpoint as capped.

## Carrier

- Carrier: a scheduled task made with the scheduled-tasks connector `create_scheduled_task`, one-shot `fireAt` (verified by a live create, list, delete round trip on 2026-11-20 with `jitterSeconds` 0). It runs while the Claude app is open, or at next launch. `CronCreate` is session-only and expires in 7 days, so it is not a carrier.
- Recognition: title `Maintenance loop successor (<repository directory name>)`; prompt opening line `Run the maintenance successor turn for this repository: <resolved repository root>`. Title, opening line, and repository root in the prompt form the recognition rule.
- Payload: self-contained. Name the bound mode; tell the successor to re-derive state from disk (operator directives, the scheduler state file, plan and branch state); repeat the standing authorization and the local-only rules; tell it to probe quota first and, if the decision is still pause or wait-for-reset, re-arm at the new reset.
- Fire time: quota-policy.md Reset successor, ISO with offset.
- Record the task id through the existing carrier fields of `state-file.md`: `parent_automation_id` with `parent_automation_form` `one-shot`, and the fire time in `next_turn_at`.
- Retiring a carrier this run owns. Only carriers are in scope. Run the steps in order. A failed step ends the rule: no later step runs, and the closing report names the folder path, the retired id, and the reason.
  1. Re-read the state file. The retired id is the carrier that fired this run, and it equals `parent_automation_id`. A successor, if one exists, has a fresh id (the kept id).
  2. Gates, before any write. Id gate: the retired id matches `^[a-z0-9][a-z0-9-]*$`, and it differs from the kept id. Listing gate: the retired id's listing entry shows the recognition title in one-shot form and a non-null `fireAt` at or before this run's start, so the carrier has fired; a missing `fireAt` refuses; and with a successor, the kept id is listed. The rule reads no `lastRunAt` or `nextRunAt`. Creator gate: this session made the `create_scheduled_task` call for the retired id, since the connector deletes only a task the user named or one created in the calling session. A run woken by its carrier is another session, so it refuses here with no write. Folder gate: `~/.claude/scheduled-tasks/` and the task folder are real directories, not symlinks; the folder holds only `SKILL.md`, a regular file; its `name:` line equals the id; its body holds the recognition opening line as a whole line, byte for byte, with this repository's realpath root. An absent folder (`lstat` finds nothing) skips the folder gate and step 6. A symlink at the path is refused, never treated as absent.
  3. Under `scheduler_state_write_lock`, write the retirement note through the `carrier-exit|` class's targeted edit (never the fire-outcome helper) and re-read the state file to confirm it. The locked write first confirms that `parent_automation_id` still equals the retired id. An absent or invalid state file, a failed write, or a saturated prune ends the rule.
  4. Delete the task through the connector, which must report success, then list again. The retired id must be absent, and the kept id (if any) must be present. An error, a timeout, or a result the tool marks as cut short ends the rule.
  5. Under the lock, re-read the state. Only when `parent_automation_id` still equals the retired id, clear `parent_automation_id`, `parent_automation_form`, and `next_turn_at` in one targeted edit (with a successor, set them to the kept id's values). Any other value is left alone and reported.
  6. Repeat the step 2 folder checks, recheck that the task folder's realpath is unchanged immediately before removing `SKILL.md` by that realpath, then `rmdir`. A folder already absent needs nothing. A failed removal ends the rule.
  A failed step is report-only: nothing re-runs the rule by itself. When the connector already reported the delete, the report also says that the state still names the retired id.
  The retirement note uses the `carrier-exit|` class (shape in `state-file.md`): `automation_id=<retired id>|scheduled_at=null|outcome=no-op|detail=retiring:<reason>`, where the reason is a short token with no `|`. It records intent only, is written before the delete, stays if the delete fails, and is never evidence of deletion. Only an absent listing entry is that evidence.
- Sweep of spent carriers and leftover folders. At the start of each Claude maintenance turn, the run first reads the scheduler state file. When that file is absent or unreadable, the run deletes nothing and reports. The keep set holds `parent_automation_id`, the kept id, and every carrier whose `fireAt` is at or after this turn's start minus 10 minutes (the clock-skew allowance), so the carrier that woke this turn is never deleted. The run deletes a listed carrier only when every check holds: the listing is complete (every page); the entry shows the recognition title in one-shot form; its `fireAt` is set and before this turn's start minus 10 minutes; it is outside the keep set; and its task folder exists and passes the full folder gate of the retiring rule, including the repository root check, and this session created the task (the creator gate of step 2). A carrier an earlier session created is reported and kept. The run then deletes the task through the connector, lists again and confirms the id is absent, and removes the folder by step 6. A folder whose id a complete listing does not show is removed by the same folder gate and step 6. A missing `fireAt` refuses. A failed delete or listing ends that carrier only, and the run reports it.
- The closing report's `loop-liveness:` line names the task id and fire time and says the carrier needs the app open: a wake can be late or lost while the app is closed.

## One successor

Read back each new or reused enabled match against Reset successor and the coverage window. On create refusal or failure, take the D-18 arm-failure ladder to `operator-park`. A fired successor re-probes first.

## Child dispatch

A child started through the agent tool loads this overlay as its runtime adapter (`duties-core.md` directs it to the matching `<runtime-id>.md`). Each blueprint duty has one verdict: `applies` (run as written), `equivalent` (run the Claude form named), or `sanctioned skip` (not run; report the row's reason). An unlisted duty applies as written unless its text names a ZCode-only primitive.

| Duty | Verdict | Claude form or reason |
|---|---|---|
| `BRANCH CLAIM` (authoring), `EXECUTION CLAIM` (execution) | applies | Claim the branch before any plan work. |
| Pre-work gates (merge or rebase, done lock, covered or gone), stand-down marker, effort directive | applies | Plain git and file checks. |
| Directives-home read, dry-exit duties, work-conservation continuation, final step | applies | Carrier arms per the Carrier section. |
| Worktree duty | applies | The Worktree notes below. |
| Gist report, pre-review text-policy sweep, review rounds | applies | Nothing runtime specific. |
| Execute-plan `task_boundary` manifest rows, Step 1.4 gate, `scripts/check_run_continuity.py`, `runtime_state.json`, terminal receipt | applies | Parent-written files and Python scripts; `execute_plan_runtime.py` owns only precondition and liveness reads. |
| `CONTEXT CHECKPOINTS`, `TASK-BOUNDARY CHECKPOINT` | sanctioned skip | An agent-tool child's `get_usage` `self` reads the parent window (2026-12-06: child 210994, 211438 inside parent 209182, 212351). The ladder uses the run-setup char-count proxy labeled an estimate; record `no-primitive` only when it cannot run. |
| Quota probe | equivalent | The Identity and quota source recipe; the harness-none budget skip does not apply. |
| `QUOTA-PAUSE RESUME-ARM` | equivalent | The Carrier section. |
| `CLOSING PARK DISCHARGE`, closing `carrier-exit\|` note, `loop-liveness:` line | applies | State file edits as written. |
| `RE-ARM` first action and `SUCCESSOR CARRIER CLOSEOUT VERIFICATION` | sanctioned skip | Needs the ZCode automation primitives and recurring recipe; the recurring parent is absent on Claude. |
| `ZCODE SUCCESSOR DISPATCH` | sanctioned skip | Recycles a ZCode workload record. |

## Exit and residuals

- A certified authoring plan goes through the plans skill Final Step before any loop exit token.
- Record `loop-exit:queue-empty` only while an enabled matching scheduled task with a future fire time exists: the D-18 scheduler-darkness conjunct, read with that task as the recorded parent.
- With no such task, including a fired successor whose own task is consumed, an empty queue takes `loop-exit:blocked-retry` with one repair successor, never a queue-empty token. A second consecutive blocked retry over the same block ends in `operator-park`.
- A usage-limit refusal that ends the turn cannot self-arm. Record that; the next run re-derives from disk.

## Standing authorization

A manual invocation `/maintenance <mode>` with a mode word is standing authorization, the same as a recurring run: decide within the guards and ask the operator no question when the guards pass (an ask condition of the `root-cause` skill is not a guard and is never defaulted: write its question file and skip the item). A guard refusal, the company-class or undeclared-project survey-only guard and its confirmation, an explicit stop, and the `survey_only` flag stand unchanged with their tokens.

## Worktree notes

- A worktree authoring session writes its own skill-gate marker keyed to the session cwd with `--cwd`; see `agents/hooks/skill-gate/README.md`, section Marker WRITE RECIPE.
- The worktrees root is outside the default sandbox write allowlist, so a write there needs the sandbox disabled for that call.
- A hook-rewritten call that the auto-mode classifier returns without a verdict is re-issued once with exactly the rewritten input; that is the sanctioned route.
