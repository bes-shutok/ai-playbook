# Plan: Continuity Probe Single Home Pointer

Backlog origin: docs/history/backlog/2026-11-26-worktree-first-continuity-probe-mechanics-homeless.md
Driving force: simplicity + code-quality
Surface: agents/skills/execute-plan/run-setup.md, agents/skills/execute-plan/runtime-contract.md, agents/skills/execute-plan-stack/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40, agents/skills/execute-plan/run-setup.md:145, scripts/OUTCOME_CONTRACT.md:61
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-continuity-probe-single-home-pointer-r*.md
Execution budget: 0.75h total, largest task 0.25h
Executed: yes

## Terms

- **continuity probe**: the script `scripts/check_run_continuity.py`. It checks worktree link, registration, branch identity, facts file, reviews directory, and baseline files at task boundaries.
- **contract home**: the authoritative definition of probe checks, flags, and exit codes. It lives in `scripts/OUTCOME_CONTRACT.md` (row `check_run_continuity.py`) beside `scripts/check_run_continuity.py`.
- **primary placement**: running execution in the primary checkout instead of a linked worktree. The probe runs there with `--skip-worktree-checks`.
- **non-pass outcome**: any continuity probe exit code other than 0 (`OUTCOME: pass`). It covers exit 1 (`fail`), exit 2 (`indeterminate`), and exit 3 (`tool_error`).
- **harness surface**: repository skill and script files under `agents/`, non-test `scripts/`, and `AGENTS.md`.
- **stack orchestrator**: the workflow in `agents/skills/execute-plan-stack/SKILL.md` that advances serial task branches and invokes `--stack-task`.

## Why

The continuity probe pointer in `agents/skills/execute-plan/run-setup.md` points to `agents/skills/execute-plan/runtime-contract.md`, which defines no checks or failure rules. Meanwhile, `scripts/OUTCOME_CONTRACT.md` and `scripts/check_run_continuity.py` already hold the complete contract for all six checks, `--skip-worktree-checks`, and exit codes 0 through 3. Retargeting all three skill caller sites to that one contract home removes homeless pointers and duplicate prose without adding machinery.

## Gist & Examples

TLDR: Point continuity-probe callers in `execute-plan` and `execute-plan-stack` to `scripts/check_run_continuity.py` and `scripts/OUTCOME_CONTRACT.md` for simplicity and code quality.

**Before:**
- `agents/skills/execute-plan/run-setup.md` line 145 points to `agents/skills/execute-plan/runtime-contract.md`. It also repeats what `--skip-worktree-checks` skips and keeps.
- `agents/skills/execute-plan/runtime-contract.md` line 89 tells the stack orchestrator to pass the continuity probe. It gives no link to the script or contract home.
- `agents/skills/execute-plan-stack/SKILL.md` lines 18 and 20 run the continuity probe with no contract link. Line 20 mentions only probe failure, not any non-pass outcome.

**After:**
- `agents/skills/execute-plan/run-setup.md` line 145 points to `scripts/check_run_continuity.py` and `scripts/OUTCOME_CONTRACT.md`. One short sentence stops the boundary for repair on any non-pass outcome.
- `agents/skills/execute-plan/runtime-contract.md` line 89 cites `scripts/check_run_continuity.py` and `scripts/OUTCOME_CONTRACT.md` beside the continuity probe requirement.
- `agents/skills/execute-plan-stack/SKILL.md` line 18 cites `scripts/check_run_continuity.py` and `scripts/OUTCOME_CONTRACT.md`. Line 20 cites `scripts/check_run_continuity.py` and stops on any non-pass outcome.

**Edge cases:**
- Exit 2 (`indeterminate`) and exit 3 (`tool_error`) are non-pass outcomes in `scripts/OUTCOME_CONTRACT.md`. Both `run-setup.md` and `execute-plan-stack/SKILL.md` stop on any non-pass outcome, not only exit 1.
- Primary placement keeps `--skip-worktree-checks`. Its exact skipped and enforced check list stays in `scripts/OUTCOME_CONTRACT.md` rather than in `run-setup.md`.

## Outcome

Give the continuity probe one authoritative contract home across all `execute-plan` and `execute-plan-stack` callers with zero new machinery.

- Readers following any continuity-probe rule in `run-setup.md`, `runtime-contract.md`, or `execute-plan-stack/SKILL.md` land directly on `scripts/check_run_continuity.py` and `scripts/OUTCOME_CONTRACT.md`.
- Task boundaries in `run-setup.md` and stack transitions in `execute-plan-stack/SKILL.md` explicitly stop on any non-pass outcome (exit 1, 2, or 3).
- Net non-test harness lines stay at zero (0 net lines, -129 net bytes across the three files), satisfying `cause_check.py lean-check`.

Gate delta: none. This change retargets existing prose pointers and trims redundant text. It adds no gate, check, validator, receipt, seal, pin, ledger, field, or duty sentence.

## Assumptions

- assume `scripts/check_run_continuity.py` and `scripts/test_check_run_continuity.py` stay unchanged; basis: `scripts/OUTCOME_CONTRACT.md:61` defines all checks and exits, and all 9 unit tests pass (2026-12-03).
- assume the backlog suggestion to add a prose definition paragraph is replaced by citing `scripts/OUTCOME_CONTRACT.md`; basis: duplicating `scripts/OUTCOME_CONTRACT.md:61` violates the anti-growth and single-source-of-truth rules.
- assume `agents/skills/execute-plan/read-only-verification-lane.md:7` and `agents/skills/execute-plan/implementation-loop.md:26` need no edits; basis: repo-wide grep (2026-12-03) found no stale pointer in either file.
- assume all three skill files stay below `scripts/skill_text_budget.py` caps; basis: 2026-12-03 simulation measures `run-setup.md` at 33894/40936 bytes (-238B). `runtime-contract.md` measures 14541/20634 bytes (+35B), and `execute-plan-stack/SKILL.md` measures 12186/18035 bytes (+74B). Total net change is -129B and +0L.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Single source of truth: all three caller files cite `scripts/check_run_continuity.py` and `scripts/OUTCOME_CONTRACT.md`. Zero continuity-probe pointers to `runtime-contract.md` remain in `run-setup.md`.
- Failure semantics clarity: `run-setup.md` and `execute-plan-stack/SKILL.md` state that any non-pass outcome stops execution before proceeding.
- Harness leanness: net non-test harness line change is `<= 0`, net byte delta is `<= 0`, and `scripts/skill_text_budget.py --check` passes (`OUTCOME: pass`).
- Verification and hygiene: `scripts/test_check_run_continuity.py` passes (9/9), `scripts/check-no-em-dash.sh file` passes on all three edited files, and `scripts/scan-public-hygiene.sh` passes (`OUTCOME: pass`).

**Done when:**
- All three files in Task 1 have the exact pointer text, preserved neighboring clauses, and 0 net non-test harness lines.
- Every command in `## Validation Commands` exits 0 on the post-edit tree.

**Ship when:**
- Class: none (local skill-prose alignment; no external release gate). Evidence owner: repository maintainer via landed commit on the default branch. Closure condition: landed commit passes all Validation Commands.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation / skill surfaces:**
- `agents/skills/execute-plan/run-setup.md` (Task 1): only the continuity-probe sentences on line 145. All other lines and clauses are frozen; reject findings touching them.
- `agents/skills/execute-plan/runtime-contract.md` (Task 1): only the continuity-probe sentence on line 89. All other lines and clauses are frozen; reject findings touching them.
- `agents/skills/execute-plan-stack/SKILL.md` (Task 1): only lines 18 and 20 (step 4 continuity-probe bullets). All other lines and sections are frozen; reject findings touching them.

**Tests:**
- `scripts/test_check_run_continuity.py` (review-only): verify passing unchanged.

**Plan-related extension:** edit unlisted files only when **causally related to this plan** (such as a continuity-probe citation contradicting the contract home). Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/check_run_continuity.py`; script behavior, flags, and exit codes already match `scripts/OUTCOME_CONTRACT.md:61`.
- `scripts/OUTCOME_CONTRACT.md`; row `check_run_continuity.py` (line 61) already defines the six checks, `--skip-worktree-checks`, and exit codes 0-3.
- `agents/skills/execute-plan/read-only-verification-lane.md` and `agents/skills/execute-plan/implementation-loop.md`; mention the probe by name with no stale pointer.

## Validation Commands

Pre-round authoring verification (recorded 2026-12-03): `bash -n` syntax check passed. On today's tree, the block failed RED at check 1 (`rc=1`, stale `runtime-contract.md` pointer in `run-setup.md`). On a scratch simulation applying Task 1 verbatim, all pointer and tail checks passed GREEN with net `-129B` and `+0L`. Also verified: `scripts/test_check_run_continuity.py` (9/9 pass), `scripts/skill_text_budget.py --check` (`OUTCOME: pass`), `bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-03-continuity-probe-single-home-pointer.md`, `bash scripts/check-no-em-dash.sh file` on the three target files, `bash scripts/scan-public-hygiene.sh` (`OUTCOME: pass`), and `scripts/plan_readiness.py --pre-round` (`OUTCOME: pass`).

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
(
  cd "$REPO"

  expect_rg_no_match() {
    local pattern="$1"
    shift
    local rc=0
    rg -q -- "$pattern" "$@" || rc=$?
    if [ "$rc" -eq 0 ]; then
      echo "FAIL: forbidden pattern matched: $pattern" >&2
      rg -n -- "$pattern" "$@" >&2 || true
      exit 1
    elif [ "$rc" -ne 1 ]; then
      echo "FAIL: rg tool error rc=$rc for pattern: $pattern" >&2
      exit 1
    fi
  }

  # 1. Stale pointer removed from run-setup.md (wrap-tolerant, markdown-stripped)
  flat_run_setup="$(tr -d '`*' < agents/skills/execute-plan/run-setup.md | tr '\n' ' ' | tr -s ' ')"
  if printf '%s\n' "$flat_run_setup" | grep -qiF 'continuity probe (scripts/check_run_continuity.py; the probe'"'"'s contract clause in agents/skills/execute-plan/runtime-contract.md'; then
    echo "FAIL: stale runtime-contract.md continuity-probe pointer remains in run-setup.md" >&2
    exit 1
  fi
  expect_rg_no_match 'continuity probe.*runtime-contract\.md' agents/skills/execute-plan/run-setup.md

  # 2. Dedicated positive and Rule-40 tail-survival pins for run-setup.md
  grep -qF 'Each green task boundary also runs the continuity probe (`scripts/check_run_continuity.py`, with `--skip-worktree-checks` under primary placement; contract in `scripts/OUTCOME_CONTRACT.md`). Any non-pass outcome stops the boundary for repair instead of marking it resumable. **Wall-time overrun line:** When a plan declares an execution budget, check elapsed wall-clock hours from the run'"'"'s recorded start timestamps.' agents/skills/execute-plan/run-setup.md \
    || { echo "FAIL: run-setup.md missing retargeted continuity-probe span or Wall-time tail" >&2; exit 1; }

  # 3. Dedicated positive and Rule-40 tail-survival pins for runtime-contract.md
  grep -qF 'The stack orchestrator must record a `stack_branch_transition:` row, update manifest `run_branch`, and pass the continuity probe (`scripts/check_run_continuity.py`, `scripts/OUTCOME_CONTRACT.md`) on that branch. When that transition receipt is present and the manifest agrees, the stack-task adoption arm accepts the intentional branch change;' agents/skills/execute-plan/runtime-contract.md \
    || { echo "FAIL: runtime-contract.md missing retargeted continuity-probe span or adoption-arm tail" >&2; exit 1; }

  # 4. Dedicated positive pins for execute-plan-stack/SKILL.md lines 18 and 20
  grep -qF -- '- run the continuity probe (`scripts/check_run_continuity.py`, `scripts/OUTCOME_CONTRACT.md`) on the current placement and recorded branch, then switch only to the exact task branch selected from the predecessor;' agents/skills/execute-plan-stack/SKILL.md \
    || { echo "FAIL: execute-plan-stack/SKILL.md missing step-4 pre-switch continuity-probe pointer" >&2; exit 1; }
  grep -qF -- '- re-read the manifest and run `scripts/check_run_continuity.py` on the new branch before launching the worker; transition row, predecessor order, and pre-worker probe stay as written. If the identity write fails or the probe returns any non-pass outcome, stop before task execution with claim and manifest retained for recovery. The stack-task caller then uses the verified transition as existing-run adoption evidence; it does not apply the ordinary resume refusal to the intentionally switched branch.' agents/skills/execute-plan-stack/SKILL.md \
    || { echo "FAIL: execute-plan-stack/SKILL.md missing step-4 post-switch continuity-probe pointer or non-pass stop" >&2; exit 1; }

  # 5. Continuity probe unit tests, skill text budget, em-dash, and hygiene gates
  scripts/py_guard.sh python3 -m unittest discover -s scripts -p 'test_check_run_continuity.py' -q
  scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
  bash scripts/check-no-em-dash.sh file \
    agents/skills/execute-plan/run-setup.md \
    agents/skills/execute-plan/runtime-contract.md \
    agents/skills/execute-plan-stack/SKILL.md
  bash scripts/scan-public-hygiene.sh
)
```

### Task 1: Point execute-plan and execute-plan-stack continuity-probe callers to the single contract home

Review tier: L

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan-stack/SKILL.md`

- [ ] Update `agents/skills/execute-plan/run-setup.md` line 145 using the exact before/after spans below, preserving the `**Wall-time overrun line:**` tail verbatim [class: IMPLEMENTATION_REQUIRED]

Before (`agents/skills/execute-plan/run-setup.md` line 145):
```text
Each green task boundary also runs the per-boundary continuity probe (scripts/check_run_continuity.py; the probe's contract clause in `agents/skills/execute-plan/runtime-contract.md`'s Stack-task entry point section) before the boundary stands as resumable state. Under the worktrees resolution the probe runs plain; under the primary resolution it runs with `--skip-worktree-checks`, the probe's documented primary-placement form (the worktree checks report skipped; facts, reviews, and baseline stay enforced).
```

After (`agents/skills/execute-plan/run-setup.md` line 145; preserves ` **Wall-time overrun line:** When a plan declares an execution budget, check elapsed wall-clock hours from the run's recorded start timestamps.` verbatim):
```text
Each green task boundary also runs the continuity probe (`scripts/check_run_continuity.py`, with `--skip-worktree-checks` under primary placement; contract in `scripts/OUTCOME_CONTRACT.md`). Any non-pass outcome stops the boundary for repair instead of marking it resumable.
```

- [ ] Update `agents/skills/execute-plan/runtime-contract.md` line 89 using the exact before/after spans below, preserving the adoption-arm tail verbatim [class: IMPLEMENTATION_REQUIRED]

Before (`agents/skills/execute-plan/runtime-contract.md` line 89):
```text
The stack orchestrator must first record a `stack_branch_transition:` row, update the manifest identity's `run_branch`, and pass the continuity probe against that exact branch.
```

After (`agents/skills/execute-plan/runtime-contract.md` line 89; preserves ` When that transition receipt is present and the manifest agrees, the stack-task adoption arm accepts the intentional branch change;` verbatim):
```text
The stack orchestrator must record a `stack_branch_transition:` row, update manifest `run_branch`, and pass the continuity probe (`scripts/check_run_continuity.py`, `scripts/OUTCOME_CONTRACT.md`) on that branch.
```

- [ ] Update `agents/skills/execute-plan-stack/SKILL.md` lines 18 and 20 using the exact before/after spans below [class: IMPLEMENTATION_REQUIRED]

Before (`agents/skills/execute-plan-stack/SKILL.md` lines 18 and 20):
```text
   - the continuity probe verifies the current placement and recorded branch; run it, then switch only to the exact task branch selected from the predecessor;
```
```text
   - re-read the manifest and run the continuity probe with the new branch before launching the worker; the transition row, predecessor order, and pre-worker probe stay as written. If either identity write or the probe fails, stop before task execution with the claim and manifest retained for recovery. The stack-task caller then uses the already verified transition as its existing-run adoption evidence; it does not apply the ordinary resume refusal to the intentionally switched branch.
```

After (`agents/skills/execute-plan-stack/SKILL.md` lines 18 and 20):
```text
   - run the continuity probe (`scripts/check_run_continuity.py`, `scripts/OUTCOME_CONTRACT.md`) on the current placement and recorded branch, then switch only to the exact task branch selected from the predecessor;
```
```text
   - re-read the manifest and run `scripts/check_run_continuity.py` on the new branch before launching the worker; transition row, predecessor order, and pre-worker probe stay as written. If the identity write fails or the probe returns any non-pass outcome, stop before task execution with claim and manifest retained for recovery. The stack-task caller then uses the verified transition as existing-run adoption evidence; it does not apply the ordinary resume refusal to the intentionally switched branch.
```

- [ ] Run `## Validation Commands` and verify exit 0, 0 net non-test harness lines, and -129 net bytes [class: REPOSITORY_TEST]
- [ ] Commit: `docs: point execute-plan continuity-probe callers to single contract home` [class: IMPLEMENTATION_REQUIRED]
