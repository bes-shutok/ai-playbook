## Budget gate (plan-authoring pause and resume)

Plan authoring runs the same long review loops that quota exhaustion kills mid-flight.
This skill therefore carries its own quota-window pause-and-resume gate.
Resolve four settings from the opening TOML block of `.ai-playbook/facts.md`.
The settings are `budget_pause_minutes_before_reset` (fallback `20`), `budget_pause_max_used_percent` (fallback `90`), `budget_pause_min_protocol_minutes` (fallback `10`), and `budget_probe_runtime` (fallback `auto`, unchanged semantics).

**Boundaries:**
The orchestrator runs the probe before it launches each `review-plan` round in the Plan Quality Gate loop.
It runs the probe before every fold batch and every mechanical audit pass inside the loop.
These are the between-boundary probes.
It also runs the probe before the final done handoff.
Never run it mid-worker and never mid-fold.
The runtime budget-guard backstop hook (`agents/hooks/budget-guard/`) enforces the pause at the tool-call level once registered.
One runtime is fixture-verified.
The other runtime still waits for the first-start trust-prompt approval and the deny-envelope drive.
See the budget-guard README.
Once registered, the hook stops a mid-round quota exhaustion from silently burning the window.
A wall that kills the run off-boundary routes to the maintenance decisions' 5h-wall arm.
The off-boundary class covers an unregistered backstop hook, or a provider exhaustion kill mid-worker or mid-fold.
That option records the wall, and its reset-anchored one-shot carries the resume right after the reset.
A mid-run usage-wall refusal this boundary can still act on is the at-boundary class.
It is distinct from the off-boundary kill above.
It routes instead to the quota leg's mid-run wall arm in `agents/skills/maintenance/quota-policy.md`.
That option by reference owns the conversion, the coverage consult, the automation scheduling, and the pause-surface recording.
Under the kill-case create route this Boundaries paragraph owns, the first capable turn after the reset schedules the resume automation.
It schedules from the work stream's recorded quota evidence when no standing scheduled automation covers the resume.
A relayed quota reset notice counts as recorded evidence.
The notice can be carried by the work stream's stop record or by an operator or peer relay.
The kill case's schedule slot keys on the wall notice's own reset instant.
It never keys on the fresh probe's next-window reset.
The coverage consult's scheduler-slot part does not satisfy this route's coverage check.
Only a scheduled automation that carries this work stream's own marker satisfies it.
The automation's prompt carries the marker the coverage consult matches.
A turn capable only after that slot has passed never schedules a past instant.
This guards against the runtime's silent year-roll.
Such a turn checks the work stream live.
A live work-stream session counts that step as already resumed.
Otherwise the turn leaves the resume to the first fresh-probe boundary after the reset.
It records the wall evidence in its decision_reason.

**Unsupported harness budget skip:**

Before resolving the probe, run `scripts/harness_detection.py`.
Resolve that helper like BUDGET_PROBE minus its env-override part: repo-local copy first, then the deployed home copy.
When it reports `harness: none` and no `budget_probe_runtime` override is configured, record `budget_skip` in `{tmp_dir}/plan-requirements-<slug>.md`.
Then skip the probe, the pause protocol, and the resume watcher, and continue.
Leave any existing pending resume watcher to its own stand-down checks.
The skip path never arms or clears the guard flag.
A `budget_probe_runtime` override routes the run back through the probe.
The probe's own flag semantics then apply.
That override is the only way to run this family on an unsupported harness.
A missing or erroring helper counts as unsupported.
Record that evidence.
The family must not run against an unknown harness.

At each boundary, resolve and run the probe:

```bash
# Three-step probe resolution mirroring the execute-plan Budget gate: BUDGET_PROBE env override first; then the repo-local `scripts/quota_window_probe.py` when present; then the deployed $HOME/.ai-playbook/scripts/quota_window_probe.py.
BUDGET_TOP="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
BUDGET_PROBE="${BUDGET_PROBE:-}"
if [ -z "$BUDGET_PROBE" ] && [ -f "$BUDGET_TOP/scripts/quota_window_probe.py" ]; then
  BUDGET_PROBE="$BUDGET_TOP/scripts/quota_window_probe.py"
  echo "budget gate: using repo-local probe at $BUDGET_PROBE" >&2
fi
BUDGET_PROBE="${BUDGET_PROBE:-$HOME/.ai-playbook/scripts/quota_window_probe.py}"
python3 "$BUDGET_PROBE" --minutes-before <N> --max-percent <P> [--runtime <id>] --plan <plan-slug> --write-flag ~/.ai-playbook/runtime/budget-guard.flag [--min-protocol-minutes <N>] [--plan-cost <percent>]
```

- Exit codes: `0` = pause decision, `1` = continue, wait-for-reset, or `status: unknown`.
  Parse `pause_decision` from the probe's stdout JSON report, never from the exit code.
- Usage gate first: a pause is a candidate only when used_percent is at or above the max-percent threshold.
  It is also a candidate when the next round cannot fit the remaining quota.
  Clock proximity with low usage is a continue.
- When the notes name a comparable earlier round panel's observed window cost, pass it as --plan-cost <percent>.
  Then follow the report's wave_recommendation: full, split with wave_size, or pause (advisory).
  A wave pause never triggers the pause protocol on its own: with `pause_decision: continue` (primary start floor met, work-to-wall) the round launches.
  A pause decision always outranks any wave_recommendation.
  On `pause_decision: pause`, run the pause protocol instead of launching.
  Without a recorded comparable cost, omit the flag.
- On `pause_decision: continue`, continue the normal flow.
  A missing or unopenable probe script is treated as `status: unknown`.
  Note it in `{tmp_dir}/plan-requirements-<slug>.md`, and the flow continues.
  It must never block authoring.
- On `pause_decision: wait-for-reset`, ride the boundary through in-session.
  Wait the reported wait_minutes minutes, re-run the probe, and let the fresh report govern the boundary.
  This writes no flag and no `budget_pause` record.
  Details stay canonical: this section defers to the execute-plan Budget gate section on conflict.
- The `--write-flag` argument makes `write_flag_if_paused` arm the guard flag on a pause decision.
  The flag lives at `~/.ai-playbook/runtime/budget-guard.flag`.
  The registered backstop hook then has something to enforce.
  The weekly `secondary` binding still writes no flag and schedules nothing.
- On `pause_decision: continue`, continue.
  This skill runs no standing resume watcher.
- On `pause`, run the pause protocol:
  1. Finish the current boundary only.
     Do not start new work.
  2. Keep the guard flag armed.
     The flag is host-global: while armed it gates every session's tool calls on the host until expiry or manual removal.
     When the binding window is the weekly `secondary`, write no flag.
     Still append the record of step 3.
     Schedule nothing, and report for user decision instead.
  3. Append a `budget_pause` record to `{tmp_dir}/plan-requirements-<slug>.md` before the scheduling step.
     The record holds the runtime, the reset epoch and ISO time, and the thresholds used.
     The thresholds include the protocol margin.
     It also holds the next step that would have run, and resume_scheduled: no.
     The record exists before the carrier, so an interruption leaves the resume path its input.
  4. On a host whose agent runtime supports one-shot scheduled automations, create one resume automation at the reset time.
     Round the reset time up to the whole minute, then add one.
     A resume automation is a prompt that resumes this plan.
     It stands down when the plan is archived or completed.
     When the automation exists, update the record's resume_scheduled line to `yes` and name the automation.
     When no automation can be created, keep resume_scheduled: no, report the exact manual resume command and reset time, and treat the resume as manual.

Every resume path first reconciles a budget_pause record that carries resume_scheduled: no.
The resume paths are the scheduled automation's prompt and any manual resume.
Reconcile it by completing the scheduling step before continuing work.
A record whose binding is the weekly secondary window stays report-only.
Report for user decision, and never schedule.

**Canonical home:**
This section mirrors the execute-plan Budget gate section.
That section is the canonical home of the shared pause protocol.
The protocol covers the thresholds, the weekly secondary rule, the resume timing, the flag clearing, and the fallbacks.
On conflict that section wins.
The deltas owned here are the two authoring boundaries.
The other deltas are the `budget_pause` record sink, the mandatory `--plan <plan-slug>` argument at this boundary, and the pause-path claim-line write.
That last write records the held-for-later pause state.
