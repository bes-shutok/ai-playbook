# Plan: Write the budget pause record before the resume carrier

Backlog origin: docs/history/backlog/2026-11-25-budget-gate-pause-record-after-carrier-order.md
Driving force: automation
Surface: agents/skills/plans/budget-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/budget-gate.md, docs/history/backlog/2026-11-25-budget-gate-pause-record-after-carrier-order.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-budget-gate-pause-record-after-carrier-order-r*.md
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (87fdb5cbe pre-squash tip)

## Terms

- Pause protocol: the four numbered steps under "On `pause`, run the pause protocol" in `agents/skills/plans/budget-gate.md` (the plan-authoring Budget gate).
- `budget_pause` record: the durable record the protocol appends to `{tmp_dir}/plan-requirements-<slug>.md` holding the runtime, reset epoch and ISO time, thresholds, the next step that would have run, and `resume_scheduled: yes|no`.
- Resume carrier: the one-shot resume automation the protocol creates at the reset time (protocol step 4 after this plan; step 3 before it).
- Canonical home: the execute-plan Budget gate section (`agents/skills/execute-plan/run-setup.md`, "Budget gate (quota-window pause and resume)"), which orders its manifest pause record before its resume-automation sentence.

## Why

The plans Budget gate appended its `budget_pause` record after creating the resume automation, so an authoring turn that ended right after the carrier's creation left the resume path with no record to reconcile (witnessed 2026-11-25: the resumed session reconstructed the record from inherited history an automation-born session lacks). Writing the record first, with `resume_scheduled: no`, and updating it to `yes` after the carrier exists makes the durable state precede the step that can end the turn, matching the canonical home's record-before-carrier order.

## Gist & Examples

TLDR: Swap the plans Budget gate pause protocol's record and carrier steps so the `budget_pause` record is written first with `resume_scheduled: no` and updated to `yes` after the resume automation exists, improving automation reliability.

- Before: protocol step 3 creates the resume automation and step 4 appends the `budget_pause` record; `resume_scheduled` is derived at record time ("`yes` when step 3's automation exists"). An interruption between steps 3 and 4 leaves no record on disk for the resume path to reconcile.
- After: protocol step 3 appends the `budget_pause` record before the scheduling step with `resume_scheduled: no`; step 4 creates the resume automation and then updates the record's `resume_scheduled` line to `yes`, naming the automation; when no automation can be created the record keeps `no` and the resume is reported as manual. Protocol step 2's weekly-secondary reference renumbers to step 3.
- Edge cases: the weekly `secondary` binding still writes no flag, appends the record with `resume_scheduled: no`, and schedules nothing; the existing resume reconcile paragraph ("Every resume path first reconciles a budget_pause record that carries resume_scheduled: no") keeps its semantics unchanged and now always finds its input.

## Outcome

An interrupted pause always leaves the `budget_pause` record on disk before the resume carrier is created.

- The record precedes the carrier in the protocol order, so every interruption point after the boundary leaves the resume path its input.
- The record's `resume_scheduled` line starts `no` and is updated to `yes` only after the carrier exists, so the record never claims a scheduling that did not happen.
- The plans module's protocol order converges to the canonical home's record-before-carrier order; no canonical-home edit is needed.

Gate delta: none. Reorders two existing protocol steps and renumbers one cross-reference in `agents/skills/plans/budget-gate.md`; adds no gate, refusal class, field, watcher, or caller duty.

## Assumptions

- The canonical home already orders the pause record before the resume automation: `agents/skills/execute-plan/run-setup.md` ("When it says pause, record the quota window and resume condition in `manifest.md` ... Use a supported one-shot automation only when its capability is available") needs no edit; basis: direct read of the canonical Budget gate section.
- No test reads `agents/skills/plans/budget-gate.md`; basis: `rg` across `scripts/*.py` finds no reader of the file (`scripts/execute_plan_runtime.py` scans run records for the `budget_pause` token, which survives unchanged; the other `budget-gate` matches are the plan name `operative-file-read-budget-gate.md` in comments and the caps entry in `scripts/skill_text_budget_caps.json`).
- The `scripts/test_quota_wall_doctrine.py` suite reads `agents/skills/execute-plan/run-setup.md` only as part of its whole-execute-plan-corpus absence sweeps and pins no `budget-gate.md` text; basis: direct read of its fixtures (`EXEC_CORPUS`, `_dispatch_bullet` anchored on the untouched line 38 bullet of `agents/skills/maintenance/zcode-dispatch-ladder.md`).
- Measured baselines at base `68e1017fe` (2026-12-01): `agents/skills/plans/budget-gate.md` is 8,994 bytes / 130 lines (cap 17,186). Applying the Task 1 verbatim swap yields 9,090 bytes / 129 lines (+96 bytes paid by deleting the two-line `resume_scheduled` derivation block and adding the record-first rationale and the update-to-yes duty; the file stays 8,096 bytes under its cap, the gate stays green, and net lines are -1).
- Root-cause pass: `cause_check.py seen` = 3 on `agents/skills/plans/budget-gate.md` (excluding the origin row and this plan's own committed row) -> T1 yes; why chain: the resumed session reconstructed its own record (symptom); the protocol lists the record append after the carrier creation (mechanism); the record was framed as the log of a completed step rather than the state the resume depends on, so nothing forced it ahead of the step that can end the turn (cause). The fix reframes the record as pre-carrier durable state (cause level). Delete option rejected: deleting the record would strip the resume path's only reconciliation input.

Decision points requiring a grill: swap the record and carrier steps in the plans module versus adding a post-carrier crash-repair sweep: swap selected (simpler-design comparison: reorders existing steps with no new machinery, matches the canonical home's already-landed record-before-carrier order, and makes the interrupted-pause case leave exactly the record the resume path already reconciles; a crash-repair sweep would add a new mechanism with no witness), source direct read of `agents/skills/plans/budget-gate.md` steps 2-4, the canonical `agents/skills/execute-plan/run-setup.md` Budget gate section, and the origin backlog row under standing maintenance authorization, date 2026-12-01, affected sections Gist, Assumptions, and Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Interruption safety: at every protocol step after the boundary, an interrupted pause leaves a `budget_pause` record carrying `resume_scheduled: no` on disk before any carrier exists.
- Canonical convergence: the plans protocol's step order matches the canonical home's record-before-carrier order with no canonical-home edit.
- Zero machinery: no new gate, check, watcher, field, or caller duty; the reconcile paragraph and the weekly-secondary rule keep their semantics.

**Done when:**

- Protocol step 3 appends the record before the scheduling step with `resume_scheduled: no`; step 4 creates the carrier and updates the line to `yes` naming the automation, keeping `no` with the manual-resume report when no automation can be created; step 2 references the record of step 3.
- Every command in `## Validation Commands` exits 0.

**Ship when:**

- The patch lands on the local repository base and the updated skill module is synced to runtime homes via the standard skill sync. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/budget-gate.md` (Task 1; the pause protocol numbered steps 1-4 and the resume reconcile paragraph only; all other lines are frozen)

**Tests:**
- None modified (skill-text-only reorder; verified by the `## Validation Commands` assertions, `scripts/skill_text_budget.py --check`, and `scripts/test_quota_wall_doctrine.py`).

**Plan-related extension:** include the canonical `agents/skills/execute-plan/run-setup.md` Budget gate section only if the swapped order is found to contradict a canonical sentence during execution.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/run-setup.md`; its existing order is already record-before-carrier.
- `agents/skills/execute-plan/recovery-and-integration.md`; its deltas list already assigns the `budget_pause` record sink to the plans module.
- `scripts/quota_window_probe.py` and `scripts/execute_plan_runtime.py`; they read or write probe output and run records, not the protocol's step order.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import subprocess, sys

base = sys.argv[1]
rel = "agents/skills/plans/budget-gate.md"
before = subprocess.check_output(["git", "show", f"{base}:{rel}"])
after_bytes = Path(rel).read_bytes()
text = after_bytes.decode("utf-8")
failures = []

# Anti-growth: net lines never grow; the byte-budget gate governs the cap.
if len(text.splitlines()) > len(before.decode("utf-8").splitlines()):
    failures.append("budget-gate.md line count grew")

# Old post-carrier record framing is gone.
for stale in (
    "Append a `budget_pause` record to `{tmp_dir}/plan-requirements-<slug>.md`.\n",
    "resume_scheduled: yes|no.",
    "resume_scheduled is `yes` when step 3's automation exists.",
    "It is `no` when nothing could be scheduled (the report-only and weekly-secondary cases).",
    "Still append the record of step 4, with resume_scheduled: no.",
):
    if stale in text:
        failures.append(f"stale post-carrier wording still present: {stale!r}")

# New record-first protocol order.
i_pause = text.find("On `pause`, run the pause protocol:")
i_reconcile = text.find("Every resume path first reconciles a budget_pause record")
if i_pause == -1 or i_reconcile == -1 or i_reconcile < i_pause:
    failures.append("pause protocol or reconcile paragraph anchors missing")
else:
    block = text[i_pause:i_reconcile]
    i_step3 = block.find("  3. Append a `budget_pause` record to `{tmp_dir}/plan-requirements-<slug>.md` before the scheduling step.")
    i_step4 = block.find("  4. On a host whose agent runtime supports one-shot scheduled automations, create one resume automation at the reset time.")
    if i_step3 == -1 or i_step4 == -1 or i_step4 < i_step3:
        failures.append("record step is not step 3 before the carrier step 4")
    else:
        step3 = block[i_step3:block.find("  4. ")]
        step4 = block[i_step4:]
        for needle in (
            "and resume_scheduled: no.",
            "The record exists before the carrier, so an interruption leaves the resume path its input.",
        ):
            if needle not in step3:
                failures.append(f"step 3 missing expected clause: {needle!r}")
        for needle in (
            "update the record's resume_scheduled line to `yes` and name the automation.",
            "When no automation can be created, keep resume_scheduled: no, report the exact manual resume command and reset time, and treat the resume as manual.",
        ):
            if needle not in step4:
                failures.append(f"step 4 missing expected clause: {needle!r}")
    if "Still append the record of step 3, with resume_scheduled: no." not in block:
        failures.append("step 2 weekly-secondary reference not renumbered to step 3")
# Reconcile paragraph untouched in meaning.
if "Reconcile it by completing the scheduling step before continuing work." not in text[i_reconcile:]:
    failures.append("resume reconcile paragraph lost its completing-scheduling duty")

if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("budget pause record order check: PASS")
PY
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/plans/budget-gate.md
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Reorder the pause protocol so the record precedes the carrier

Context surface: Terms, `## Assumptions`, `agents/skills/plans/budget-gate.md` (the pause protocol numbered steps and the resume reconcile paragraph).

Files:
- `agents/skills/plans/budget-gate.md`

Primary class anchors:
- `Budget gate (plan-authoring pause and resume)` in `agents/skills/plans/budget-gate.md`, pause protocol steps 2-4

Evidence:
- Red baseline (before edits): the Python check in `## Validation Commands` fails on the stale post-carrier wording and the missing record-first clauses; `rg -n 'resume_scheduled is .yes. when step 3' agents/skills/plans/budget-gate.md` matches.
- Green target (after edits): the check passes with 129 lines and 9,090 bytes; `scripts/skill_text_budget.py --check` exits 0; `scripts/test_quota_wall_doctrine.py` passes unchanged.

Steps:
- [x] In `agents/skills/plans/budget-gate.md`, renumber step 2's weekly-secondary sentence from `Still append the record of step 4, with resume_scheduled: no.` to `Still append the record of step 3, with resume_scheduled: no.` [class: IMPLEMENTATION_REQUIRED]
- [x] Replace protocol steps 3 and 4 verbatim with the swapped block on the continuation line below, deleting the old `resume_scheduled: yes|no` derivation lines. [class: IMPLEMENTATION_REQUIRED]
  Replace the old steps 3-4 (from `3. On a host whose agent runtime supports one-shot scheduled automations` through `It is \`no\` when nothing could be scheduled (the report-only and weekly-secondary cases).`) with exactly:
  `  3. Append a \`budget_pause\` record to \`{tmp_dir}/plan-requirements-<slug>.md\` before the scheduling step.` newline `     The record holds the runtime, the reset epoch and ISO time, and the thresholds used.` newline `     The thresholds include the protocol margin.` newline `     It also holds the next step that would have run, and resume_scheduled: no.` newline `     The record exists before the carrier, so an interruption leaves the resume path its input.` newline `  4. On a host whose agent runtime supports one-shot scheduled automations, create one resume automation at the reset time.` newline `     Round the reset time up to the whole minute, then add one.` newline `     A resume automation is a prompt that resumes this plan.` newline `     It stands down when the plan is archived or completed.` newline `     When the automation exists, update the record's resume_scheduled line to \`yes\` and name the automation.` newline `     When no automation can be created, keep resume_scheduled: no, report the exact manual resume command and reset time, and treat the resume as manual.`
- [x] Leave the pause-protocol preamble, step 1, the flag sentences, and the resume reconcile paragraph byte-identical. [class: REPOSITORY_TEST]
- [x] Run every command in `## Validation Commands` and confirm exit 0 on each. [class: REPOSITORY_TEST]
- [x] Commit the verified edit to `agents/skills/plans/budget-gate.md` with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

Resolution: lean. No question file names this plan or its origin backlog row (checked docs/history/questions/ at closeout), so no for: entry is removed and no question file is disposed by this archive. Deciding commit: 87fdb5cbe (exec/budget-gate-pause-record-t1 pre-squash tip; this plan lands as its run squash commit on main).
