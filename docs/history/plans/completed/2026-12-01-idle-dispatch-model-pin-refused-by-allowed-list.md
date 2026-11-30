# Plan: Omit the coding-plan model pin on idle-time dispatches

Backlog origin: docs/history/backlog/2026-11-30-idle-dispatch-model-pin-refused-by-allowed-list.md
Driving force: efficiency
Surface: agents/skills/maintenance/zcode-quota-effort.md, agents/skills/maintenance/zcode-dispatch-ladder.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/zcode-quota-effort.md:24, agents/skills/maintenance/zcode-quota-effort.md:25, agents/skills/maintenance/zcode-dispatch-ladder.md:31, docs/history/backlog/2026-11-30-idle-dispatch-model-pin-refused-by-allowed-list.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-idle-dispatch-model-pin-refused-by-allowed-list-r*.md
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (e3a16d7a1 pre-squash tip)

## Terms

- Idle-time dispatch: a deferred child task submitted through `OffPeakCreate`, which runs unattended when off-peak compute is granted at zero coding-plan quota cost.
- Coding-plan model pin: the `GLM-5.3-Flash` policy in `agents/skills/maintenance/zcode-quota-effort.md:24`, chosen for its 0.4x off-peak deduction multiplier on the individual coding plan.
- Idle-time allowed-model list: the runtime-managed set of idle-plan model identifiers accepted by `OffPeakCreate`, which is separate from bare coding-plan model names and defaults to the newest allowed idle-plan model when `model` is omitted.
- Effort pairing: the mode-coupled effort selection (`High` for authoring, exec entries, and ad-hoc runs; `Low` for routine exec-mode scheduled plan executions; dual-mode per-lane defaults) in `agents/skills/maintenance/zcode-quota-effort.md:24`, applied across clocked template `{EFFORT_DIRECTIVE}` fills, in-session effort naming, and `OffPeakCreate` `thoughtLevel`.

## Why

The maintenance overlay's Child model and effort policy applied the coding-plan `GLM-5.3-Flash` model pin to `OffPeakCreate`, and the dispatch ladder instructed callers to pass both `model` and `thoughtLevel` on every idle-time dispatch. Because `OffPeakCreate` bills zero coding-plan quota, validates `model` against a separate host-managed idle-plan list, and defaults to the newest allowed idle-plan model when `model` is omitted, passing the bare coding-plan pin caused repeated allowed-model refusals (3 of 9 `OffPeakCreate` errors in one 24-hour window). Removing the `model` pin from idle-time dispatches deletes the failing pin at its cause while preserving coding-plan model selection and idle-time effort pairing.

## Gist & Examples

TLDR: Omit `model` by default on `OffPeakCreate` idle-time dispatches so the host's default newest allowed idle-plan model applies while keeping `thoughtLevel` pairing and coding-plan `GLM-5.3-Flash` selection, improving efficiency.

- Before: `zcode-quota-effort.md:24-25` states `GLM-5.3-Flash stays the child model in every mode` and `governs the idle-time lane today through its model and effort fields`, and `zcode-dispatch-ladder.md:31` directs callers to `dispatch via OffPeakCreate with the model and effort per "Child model and effort policy"`. Dispatchers pass `model: "GLM-5.3-Flash"` to `OffPeakCreate` and hit allowed-model-list refusals whenever the bare coding-plan name is not in the idle-plan allowed list.
- After: `zcode-quota-effort.md:24-25` scopes `GLM-5.3-Flash` to plan-billed modes (and future clocked per-child selection) and directs idle-time dispatches to omit `model` by default (honoring an explicit operator-named idle-plan model) while passing `thoughtLevel` per the effort pairing. `zcode-dispatch-ladder.md:31` directs `OffPeakCreate` dispatches to omit `model` by default and pair `thoughtLevel` per "Child model and effort policy".
- Edge cases: When an operator explicitly names an idle-plan model id for an idle-time task, the caller honors that explicit request. Effort pairing (`thoughtLevel`) remains governed by `zcode-quota-effort.md:24`, and the `GLM-5.3-Flash` multiplier policy remains intact for plan-billed runs and future clocked per-child selection.

## Outcome

Idle-time dispatches stop failing on allowed-model-list refusals without introducing lookup or validation machinery.

- `agents/skills/maintenance/zcode-quota-effort.md` scopes the `GLM-5.3-Flash` model pin to plan-billed and future clocked modes, instructs `OffPeakCreate` dispatches to omit `model` by default (honoring explicit operator-named idle-plan models), and keeps `thoughtLevel` pairing and all existing clocked and in-session rules intact.
- `agents/skills/maintenance/zcode-dispatch-ladder.md` aligns step 3's `OffPeakCreate` instruction to omit `model` by default and pair `thoughtLevel` per "Child model and effort policy".
- Both edited skill files strictly shrink in bytes with zero net added lines, preserving `scripts/skill_text_budget.py --check` and `scripts/test_quota_wall_doctrine.py`.

Gate delta: none. Removes the hardcoded `model` pin on `OffPeakCreate` dispatches in two maintenance overlay skill files; adds no gate, refusal class, lookup step, caller duty, or state field.

## Assumptions

- `OffPeakCreate` defaults to the newest allowed idle-plan model when `model` is omitted and bills zero coding-plan quota; basis: live `OffPeakCreate` tool schema ("at no plan-quota cost"; `model`: "omit to use the default (the newest allowed model). Set only when the user names a specific model.") and the 2026-11-30 backlog row evidence (`sess_52619038`, `sess_59602c3f`).
- Existing `thoughtLevel` effort pairing on `OffPeakCreate` is preserved unchanged rather than introducing a new omission rule; basis: the origin backlog row reports only `model` allowed-list refusals and no `thoughtLevel` defect.
- No other skill file instructs passing `model` to `OffPeakCreate`; basis: full search of `agents/` for `OffPeakCreate`, `Child model`, `GLM-5.3-Flash`, and `thoughtLevel` showed only `zcode-quota-effort.md:24-25` and `zcode-dispatch-ladder.md:31` prescribe passing `model` (`zcode-scheduling-primitives.md:6` and `zcode-dispatch-ladder.md:41` pass no model pin; `agents/skills/maintenance/CHANGELOG.md:88` is a dated 2026-09-15 historical log entry).
- No test in `scripts/` pins the edited sentences in `zcode-quota-effort.md:24-25` or `zcode-dispatch-ladder.md:31`; basis: `rg` across `scripts/` found only `scripts/test_quota_wall_doctrine.py` reading `zcode-dispatch-ladder.md`, anchored strictly on the `Dispatch discipline and loop stand-down` bullet (line 38).
- Measured byte and line baselines at base `13eb3e082` (2026-12-01): `agents/skills/maintenance/zcode-quota-effort.md` is 15,177 bytes / 25 lines (cap 23,196); `agents/skills/maintenance/zcode-dispatch-ladder.md` is 56,020 bytes / 43 lines (cap 67,278). Applying the verbatim Task 1 replacements changes `zcode-quota-effort.md` by `-93` bytes (`+62` on line 24, `-155` on line 25; 25 lines unchanged) and `zcode-dispatch-ladder.md` by `-21` bytes (43 lines unchanged).
- Root-cause pass completed for `T1 yes` (`cause_check.py seen` = 10 across the two surfaces, excluding the origin row): re-pinning to another literal idle-plan model id (Branch A) was dropped because host model lists roll over and idle compute bills zero plan quota; deleting the idle `model` pin (Branch B) passes all four lean tests (`Fix level: cause`, no machinery, net harness non-test lines `<= 0`, in-scope surfaces only) and prevents all witnessed allowed-model refusals.

Decision points requiring a grill: omit `model` on `OffPeakCreate` versus re-pinning to a listed idle-plan model id: omit `model` by default selected (simpler-design comparison: deletes the brittle pin completely, follows `OffPeakCreate`'s own contract to omit `model` unless the user names a specific model, avoids future rollover breakage, and matches the zero-plan-quota billing of idle compute without adding a pre-dispatch model-list lookup), source direct inspection of `OffPeakCreate` tool schema, `ListModels`, `zcode-quota-effort.md:24-25`, `zcode-dispatch-ladder.md:31`, and origin backlog row under standing maintenance authorization, date 2026-12-01, affected sections Outcome, Assumptions, and Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Cause elimination: neither `zcode-quota-effort.md` nor `zcode-dispatch-ladder.md` instructs callers to pass `GLM-5.3-Flash` or a pinned `model` field on default `OffPeakCreate` dispatches.
- Policy preservation: mode-coupled effort pairing (`thoughtLevel`), coding-plan / future clocked `GLM-5.3-Flash` policy, clocked-deviation output naming, in-session effort naming, and advisory framing all remain intact.
- Anti-growth and lean compliance: both edited files have strictly fewer bytes than `$BASE` and zero net added lines (`lines_after <= lines_before`), `scripts/skill_text_budget.py --check` passes, and `scripts/cause_check.py lean-check` passes at execution landing.

**Done when:**

- `agents/skills/maintenance/zcode-quota-effort.md` (lines 24-25) and `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 31) carry the updated idle-dispatch omit-`model` rule and preserved effort/clocked rules.
- Every command in `## Validation Commands` exits 0 with zero breaches, zero em-dash violations, and zero hygiene findings.

**Ship when:**

- The patch lands on the local repository base and the updated skill files are synced to runtime homes via the standard skill sync. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-quota-effort.md` (Task 1; lines 24-25 only; all other lines are frozen)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1; line 31 only; all other lines are frozen)

**Tests:**
- None modified (skill-text-only change; verified by existing `scripts/test_quota_wall_doctrine.py`, `scripts/skill_text_budget.py --check`, and the `## Validation Commands` assertions).

**Plan-related extension:** include `agents/skills/maintenance/zcode-scheduling-primitives.md` only if a verified contradiction in its idle-leg wording is discovered during execution.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/CHANGELOG.md`; historical dated log entry from 2026-09-15.
- `agents/skills/maintenance/zcode.md`; line 14 links the heading name only and carries no model pin.
- `scripts/quota_window_probe.py` and `scripts/quota_governor.py`; handle quota windows and rate-limit classes, not `OffPeakCreate` model arguments.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import subprocess, sys

base = sys.argv[1]
targets = [
    "agents/skills/maintenance/zcode-quota-effort.md",
    "agents/skills/maintenance/zcode-dispatch-ladder.md",
]
failures = []
for rel in targets:
    before = subprocess.check_output(["git", "show", f"{base}:{rel}"])
    after = Path(rel).read_bytes()
    if len(after) >= len(before):
        failures.append(f"{rel} bytes did not shrink: {len(after)} >= {len(before)}")
    if len(after.splitlines()) > len(before.splitlines()):
        failures.append(f"{rel} line count grew: {len(after.splitlines())} > {len(before.splitlines())}")

qe_lines = Path(targets[0]).read_text(encoding="utf-8").splitlines()
l24 = qe_lines[23] if len(qe_lines) >= 24 else ""
l25 = qe_lines[24] if len(qe_lines) >= 25 else ""

if "GLM-5.3-Flash stays the child model in every mode" in l24:
    failures.append("zcode-quota-effort.md:24 still pins GLM-5.3-Flash in every mode")
for needle in (
    'GLM-5.3-Flash stays the child model for plan-billed modes (0.4x off-peak; see "Quota leg");',
    "idle-time dispatches omit `model` by default (see Runtime limitation).",
):
    if needle not in l24:
        failures.append(f"zcode-quota-effort.md:24 missing expected clause: {needle}")

if "governs the idle-time lane today through its model and effort fields" in l25:
    failures.append("zcode-quota-effort.md:25 still applies the model field pin to the idle-time lane")
for needle in (
    "`CronCreate` and `CronUpdate` expose no per-automation model or effort fields, so clocked children inherit the host default model.",
    "`OffPeakCreate` has no clock, bills zero plan quota, and validates against a separate idle-plan allowed-model list:",
    "omit `model` by default (honoring an explicit operator-named idle-plan model)",
    "pass `thoughtLevel` per the pairing above.",
    "This section governs idle-time effort today and binds clocked children once per-child selection exists, superseding the payload's template pin;",
    "deviates from the host default",
    "in-session exec-entry or ad-hoc execution",
    "advisory until a launch-time effort control exists, since in-session effort binds at session creation",
):
    if needle not in l25:
        failures.append(f"zcode-quota-effort.md:25 missing expected clause: {needle}")

dl_lines = Path(targets[1]).read_text(encoding="utf-8").splitlines()
l31 = dl_lines[30] if len(dl_lines) >= 31 else ""
if "with the model and effort per" in l31:
    failures.append("zcode-dispatch-ladder.md:31 still instructs passing model on OffPeakCreate")
if "carries model/thoughtLevel" in l31:
    failures.append("zcode-dispatch-ladder.md:31 still carries stale model/thoughtLevel pin")
if 'dispatch via `OffPeakCreate` omitting `model` by default and pairing `thoughtLevel` per "Child model and effort policy"' not in l31:
    failures.append("zcode-dispatch-ladder.md:31 missing updated omit-model instruction on OffPeakCreate")

if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("idle-dispatch model pin removal check: PASS")
PY
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/maintenance/zcode-quota-effort.md agents/skills/maintenance/zcode-dispatch-ladder.md
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Omit `model` on idle-time `OffPeakCreate` dispatches in the maintenance overlay

Context surface: Terms, `## Assumptions`, `agents/skills/maintenance/zcode-quota-effort.md` (lines 22-25), and `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 31).

Files:
- `agents/skills/maintenance/zcode-quota-effort.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`

Primary class anchors:
- `Child model and effort policy` in `agents/skills/maintenance/zcode-quota-effort.md`, lines 22-25
- `Child dispatch ladder` in `agents/skills/maintenance/zcode-dispatch-ladder.md`, step 3 on line 31

Evidence:
- Red baseline (before edits): `rg -n 'GLM-5\.3-Flash stays the child model in every mode|governs the idle-time lane today through its model and effort fields' agents/skills/maintenance/zcode-quota-effort.md` matches lines 24-25, `rg -n 'with the model and effort per|carries model/thoughtLevel' agents/skills/maintenance/zcode-dispatch-ladder.md` matches line 31, and the Python check in `## Validation Commands` fails on byte shrinkage, stale pins, and all expected line-24/25/31 clauses.
- Green target (after edits): both files pass the `## Validation Commands` check with strictly fewer bytes (`-93` bytes on `zcode-quota-effort.md`, `-21` bytes on `zcode-dispatch-ladder.md`) and zero net added lines, `scripts/skill_text_budget.py --check` exits 0, and `scripts/test_quota_wall_doctrine.py` passes unchanged.

Steps:
- [x] In `agents/skills/maintenance/zcode-quota-effort.md`, replace line 24's final sentence `GLM-5.3-Flash stays the child model in every mode (multiplier-optimal; see "Quota leg" for pricing).` with `GLM-5.3-Flash stays the child model for plan-billed modes (0.4x off-peak; see "Quota leg"); idle-time dispatches omit \`model\` by default (see Runtime limitation).` keeping all preceding effort-pairing clauses on line 24 intact. [class: IMPLEMENTATION_REQUIRED]
- [x] In `agents/skills/maintenance/zcode-quota-effort.md`, replace line 25 (`- Runtime limitation: ...`) verbatim with the continuation-line text below; the replacement ends `...binds at session creation).` [class: IMPLEMENTATION_REQUIRED]
  `- Runtime limitation: \`CronCreate\` and \`CronUpdate\` expose no per-automation model or effort fields, so clocked children inherit the host default model. \`OffPeakCreate\` has no clock, bills zero plan quota, and validates against a separate idle-plan allowed-model list: omit \`model\` by default (honoring an explicit operator-named idle-plan model) so the default allowed idle-plan model applies, and pass \`thoughtLevel\` per the pairing above. This section governs idle-time effort today and binds clocked children once per-child selection exists, superseding the payload's template pin; the deciding turn names required model/effort in its output when a clocked dispatch deviates from the host default, and names the paired effort for an in-session exec-entry or ad-hoc execution (advisory until a launch-time effort control exists, since in-session effort binds at session creation).`
- [x] In `agents/skills/maintenance/zcode-dispatch-ladder.md`, replace the `OffPeakCreate` sentence on line 31 (`Otherwise dispatch via \`OffPeakCreate\` with the model and effort per "Child model and effort policy" (not gated, carries model/thoughtLevel, no clock: the run happens when off-peak compute is granted, inside an existing session), or defer the lane to the next scheduler turn.`) with `Otherwise dispatch via \`OffPeakCreate\` omitting \`model\` by default and pairing \`thoughtLevel\` per "Child model and effort policy" (not gated, no clock: runs inside an existing session when off-peak compute is granted), or defer the lane to the next turn.` keeping all surrounding sentences on line 31 intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Run every command in `## Validation Commands` and confirm exit 0 on each. [class: REPOSITORY_TEST]
- [x] Commit the verified edits to `agents/skills/maintenance/zcode-quota-effort.md` and `agents/skills/maintenance/zcode-dispatch-ladder.md` with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

Resolution: lean. No question file names this plan or its origin backlog row (checked docs/history/questions/ at closeout), so no for: entry is removed and no question file is disposed by this archive. Deciding commit: e3a16d7a1 (exec/idle-dispatch-model-pin-t1 pre-squash tip; this plan lands as its run squash commit on main).
