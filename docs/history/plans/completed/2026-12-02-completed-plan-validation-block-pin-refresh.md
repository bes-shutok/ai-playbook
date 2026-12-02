# Plan: Refresh the stale V5 validation block in the completed intermediate-task-reviews plan

Backlog origin: `docs/history/backlog/2026-12-02-completed-plan-v5-pin-block-stale.md`
Dispatch prompt: `docs/history/prompts/plan/2026-12-02-completed-plan-validation-block-pin-refresh.md`
Surface: `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Driving force: code-quality
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-completed-plan-validation-block-pin-refresh-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (a0f18dc5c41cd1b26f13d7e908e085953a3f279d)

## Terms

- **Completed plan record:** the archived historical plan at `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` whose V5 block is refreshed without rewriting its tasks, Gist, or history.
- **Em-dash check:** the repository script `scripts/check-no-em-dash.sh` that rejects U+2014 em dashes in tracked files.
- **Gate delta:** the required `## Outcome` summary line stating net changes to checks, gates, or fields.
- **Light boundary:** the parent-owned per-task Step 1.4 commit, learn, mirror, and manifest boundary that replaced the older done-subagent commit flow in `agents/skills/execute-plan/`.
- **Memory guard:** the wrapper script `scripts/py_guard.sh` that caps agent-initiated Python process-group memory usage.
- **Plan lifecycle:** the closeout rules in `agents/skills/plans/plan-lifecycle.md` governing prompt retirement, backlog deletion, and plan archiving.
- **Public hygiene scan:** the repository script `scripts/scan-public-hygiene.sh` that rejects personal paths and sensitive strings.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Sibling module:** one of the load-on-dispatch files split out of the former `agents/skills/execute-plan/SKILL.md` monolith (`implementation-loop.md`, `launch-rules-and-gates.md`, `invocation-and-orchestration.md`, `recovery-and-integration.md`, `phase-3-review.md`, `run-setup.md`).
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking single-read ceiling (`100,000` bytes) and advisory per-file ratchet caps (`scripts/skill_text_budget_caps.json`).
- **V5 check block:** the `# V5 execute-plan step, gates, and wiring` validation subsection (`lines 135-150`) inside the Completed plan record's `## Validation Commands`.
- **Validation Commands:** the plan section containing executable commands that prove the plan's task obligations.

## Why

The V5 check block in the Completed plan record still searches the old monolithic `agents/skills/execute-plan/SKILL.md` file after later refactors split its content into Sibling modules. As a result, re-running that validation block fails against current repository files and cannot certify the invariants it names. Re-basing the surviving checks to their current Sibling modules and annotating retired rules preserves the record's witness value accurately.

## Gist & Examples

TLDR: Re-base the 12 surviving pins in the Completed plan record's V5 check block onto their current Sibling modules and annotate the 3 superseded rules with witnesses, restoring code-quality certification value without adding machinery.

Before:
- `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md:135-150` runs all 15 V5 checks against `$EP` (`agents/skills/execute-plan/SKILL.md`), where 14 of 15 fail today (only `Intermediate reviews: off` matches `$EP:25`), and 9 of 15 fail even when pointed at `implementation-loop.md` alone.

After:
- Lines 135-150 in `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` declare the four owning Sibling module paths (`implementation-loop.md`, `launch-rules-and-gates.md`, `invocation-and-orchestration.md`, `recovery-and-integration.md`), verify all 12 surviving invariants live against current bytes, and preserve the 3 retired checks (`Step 1.2 batch launch`, negative `Step 1.2b` budget-boundary sentence, inline Phase 3 `Driving force line` restatement) as explicit `# V5 superseded` witness comments citing their superseding rules.
- Every other line of the Completed plan record (lines 1-134 and lines 151 onward, including all tasks, checkboxes, Gist, V1-V4, V6-V8, and disposition notes) remains byte-identical.

Edge cases:
- Three original V5 pins were intentionally retired by later plans (task batching banned by sequential Hard Gate 3; budget-gate boundaries stated affirmatively in `run-setup.md:133`; Phase 3 backlog capture delegated to `receiving-review` in `phase-3-review.md:94,156`). Annotating them as superseded avoids fabricating false pins while keeping historical traceability intact.
- Four surviving V5 invariants were updated when the Light boundary replaced the old done-subagent flow (`Hard Gate 25`, launch-rules row wording, boundary commit wording, and skip-Step-1.2b anti-pattern row). Re-pinning them to the current operative wording lets the V5 block execute green against live files.
- Running the extracted refreshed V5 block directly with `bash -e` proves all 12 live pins pass against the current repository tree.

## Outcome

The archived plan `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` has an accurate, executable V5 validation block with zero new machinery and zero edits to live skill files.

- Twelve surviving intermediate-review checks run green against their current owning files (`implementation-loop.md`, `launch-rules-and-gates.md`, `invocation-and-orchestration.md`, and `recovery-and-integration.md`).
- Three retired checks stay visible as dated `# V5 superseded` witness comments naming the exact rules that replaced them.
- All other sections of the archived record (checklists, Gist, V1-V4, V6-V8, and disposition history) remain byte-identical.

Gate delta: none (zero new scripts, validators, locks, ledgers, receipts, or fields; zero edits under `agents/` or `scripts/`).

## Assumptions

- **Pin-by-pin audit on disk (HEAD `c6985b850`):**
  - **Group A (12 live invariants -> re-pin to current Sibling modules):**
    - `agents/skills/execute-plan/implementation-loop.md`: `### Step 1.2b: Intermediate task review` (:102), `Intermediate reviews: off` (:104), `the Recovery path does not run this step` (:104), `cap 2 rounds then stop for user direction` (:110), `repository-file captured items ride the task's boundary commit` (:112), `inter_review task` (:114), `inherit the 20-minute timeout` (:116).
    - `agents/skills/execute-plan/launch-rules-and-gates.md`: `| Intermediate task review workers | Yes, within the selected tier. |` (:7), `25. **Intermediate review before the boundary commit**` (:50).
    - `agents/skills/execute-plan/invocation-and-orchestration.md`: `Skip Step 1.2b and run the light boundary directly` (:131), `Fix off-plan review findings in-task instead of backlogging` (:132).
    - `agents/skills/execute-plan/recovery-and-integration.md`: ``### Consumes `review-panel-selection` skill (per-task intermediate tiers)`` (:37).
  - **Group B (3 retired checks -> annotate as superseded with exact witnesses):**
    - `per member under a Step 1.2 batch launch`: superseded by sequential-implementation Hard Gate 3 (`launch-rules-and-gates.md:28` and `implementation-loop.md:88`, banning task batching).
    - `Step 1.2b is not a budget-gate boundary`: superseded by affirmative boundary listing in `run-setup.md:133`.
    - `Driving force line per receiving-review Backlog capture`: superseded by single-home delegation to `receiving-review` **Backlog capture** in `phase-3-review.md:94,156` and `recovery-and-integration.md:41`.
- **Scope boundary (`plan-lifecycle.md:6` and dispatch prompt):** the backlog row and dispatch prompt authorize refreshing only the V5 check block (`lines 135-150`); lines 1-134 and 151 onward (including tasks, checkboxes, Gist, V1-V4, V6-V8, and disposition notes) remain untouched, and the completed record is never deleted.
- **Open-plan file-overlap check (HEAD `c6985b850`):** open plans (`needle-pinned-advisory-plan-amendment-surface`, `question-recommendation-and-rationale-visibility`, `review-language-ste100-single-statement`) have zero overlap with `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`.
- **Recurrence check (HEAD `c6985b850`):** `scripts/cause_check.py seen` over the target path (excluding the origin row) returns `seen: 0`; no root-cause trigger fires (`T1 no, T2 no, T3 no, T4 no`).

Decision points requiring a grill: none remain.

## Standing constraints

- Zero new scripts, validators, gates, locks, ledgers, receipts, or schema fields; zero edits to any file under `agents/` or `scripts/`.
- Edit only lines 135-150 (the V5 check block) of `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`; never delete the completed record or modify its tasks, checkboxes, Gist, V1-V4, V6-V8, or disposition history.
- Pin every line of the refreshed V5 block occurrence-exact (`count == 1`) in this plan's Validation Commands and execute the extracted refreshed V5 block live against the repository tree so silent rot cannot pass.
- Wrap every agent-initiated Python command in the Memory guard (`scripts/py_guard.sh`).
- Preserve zero em dashes (verified by the Em-dash check), green Skill-text budget, and green Public hygiene scan with pinned repository root.

## Evaluation Criteria

**Quality dimensions:**
- V5 executable accuracy: all 12 re-pinned Sibling module assertions in the refreshed V5 check block execute and exit 0 against the live repository tree.
- Superseded-rule traceability: all 3 retired V5 checks stay explicitly documented as `# V5 superseded` witness comments naming their superseding files and rules.
- Historical preservation: every line outside `# V5` (`lines 1-134` and `# V6` onward) in `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` stays byte-identical, with zero edits under `agents/` or `scripts/`.
- Policy hygiene: exact occurrence-exact Validation Commands pass, Em-dash check passes, Skill-text budget passes, and Public hygiene scan passes with pinned repository root.

**Done when:**
- Task 1 replaces lines 135-150 of `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` with the prescribed refreshed V5 block and changes nothing else.
- Every command in Validation Commands exits 0 on the post-edit tree.

**Ship when:**
- No external release gate applies; evidence owner: execution run validation log; closure condition: landed commit on `main` with all Done-when checks passing and full Plan lifecycle closeout per `agents/skills/plans/plan-lifecycle.md` (dispatch prompt retired at authoring landing; execution archive, origin backlog deletion, disposition sections, and temporary scratch cleanup completed at execution closeout).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` (Task 1; V5 check block lines 135-150 only; all other lines frozen)

**Tests:**
- none (target is an archived completed plan document verified by executable shell probes in Validation Commands)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/` and `agents/skills/plans/`; read-only targets that the refreshed V5 block pins against.
- V1-V4, V6-V8, tasks, checkboxes, Gist, and disposition sections of `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`; outside the V5 scope of record.
- `docs/history/backlog/2026-12-02-completed-plan-v5-pin-block-stale.md` and `docs/history/prompts/plan/2026-12-02-completed-plan-validation-block-pin-refresh.md`; handled by Plan lifecycle riders, not task edits.

## Validation Commands

Authoring-time mechanical record (HEAD `c6985b850`, 2026-12-02):
- Baseline RED run on current tree: F1 (exact V5 refreshed-block pins) and F2 (absence of stale `$EP` V5 pins) fail pre-edit (exit 1).
- Simulated post-edit GREEN run on a scratch copy built mechanically from Task 1's prescribed V5 block: F1 (all 21 refreshed V5 lines occurrence-exact == 1), F2 (all 14 stale `$EP` V5 lines absent), F3 (live `bash -e` execution of the extracted V5 block against current `agents/skills/execute-plan/` modules), F4 (prefix/suffix byte-identity outside V5), and F5-F7 all exit 0.
- Pre-round plan checks: `bash scripts/check-no-em-dash.sh added-lines --base c6985b850`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-02-completed-plan-validation-block-pin-refresh.md` all pass.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
TARGET="docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md"
BASE="$(git merge-base main HEAD 2>/dev/null || git merge-base origin/main HEAD)"

# 1. Extract the V5 block (from '# V5 ' up to '# V6 ') and verify every refreshed line occurrence-exact (count == 1).
V5_BLOCK="$(awk '/^# V5 / { in_v5=1 } /^# V6 / { in_v5=0 } in_v5 { print }' "$TARGET")"
test -n "$V5_BLOCK" || { echo 'F0 V5 block missing'; exit 1; }
exact_v5() {
  local tag="$1" line="$2"
  test "$(printf '%s\n' "$V5_BLOCK" | grep -xF -- "$line" | wc -l)" -eq 1 || { echo "$tag missing or duplicated: $line"; exit 1; }
}
exact_v5 F1.01 '# V5 execute-plan step, gates, and wiring (re-based 2026-12-02 onto post-split sibling modules)'
exact_v5 F1.02 'EP_IL=agents/skills/execute-plan/implementation-loop.md'
exact_v5 F1.03 'EP_LRG=agents/skills/execute-plan/launch-rules-and-gates.md'
exact_v5 F1.04 'EP_IO=agents/skills/execute-plan/invocation-and-orchestration.md'
exact_v5 F1.05 'EP_RI=agents/skills/execute-plan/recovery-and-integration.md'
exact_v5 F1.06 'test -f "$EP_IL" && test -f "$EP_LRG" && test -f "$EP_IO" && test -f "$EP_RI" || fail "V5 sibling modules missing"'
exact_v5 F1.07 "grep -qF '### Step 1.2b: Intermediate task review' \"\$EP_IL\" || fail \"V5 step heading missing\""
exact_v5 F1.08 "grep -qF 'Intermediate reviews: off' \"\$EP_IL\" || fail \"V5 opt-out line missing\""
exact_v5 F1.09 "grep -qF '25. **Intermediate review before the boundary commit**' \"\$EP_LRG\" || fail \"V5 hard gate missing\""
exact_v5 F1.10 "grep -qF '| Intermediate task review workers | Yes, within the selected tier. |' \"\$EP_LRG\" || fail \"V5 launch-rules row missing\""
exact_v5 F1.11 "grep -qF 'inherit the 20-minute timeout' \"\$EP_IL\" || fail \"V5 timeout clause missing\""
exact_v5 F1.12 "grep -qF 'inter_review task' \"\$EP_IL\" || fail \"V5 manifest tracking line missing\""
exact_v5 F1.13 '# V5 superseded (batch-member): Step 1.2 batch launches retired by sequential Hard Gate 3 (launch-rules-and-gates.md:28, implementation-loop.md:88).'
exact_v5 F1.14 "grep -qF 'cap 2 rounds then stop for user direction' \"\$EP_IL\" || fail \"V5 round-cap clause missing\""
exact_v5 F1.15 "grep -qF 'the Recovery path does not run this step' \"\$EP_IL\" || fail \"V5 recovery-exclusion clause missing\""
exact_v5 F1.16 "grep -qF \"repository-file captured items ride the task's boundary commit\" \"\$EP_IL\" || fail \"V5 backlog commit-path clause missing\""
exact_v5 F1.17 "grep -qF 'Skip Step 1.2b and run the light boundary directly' \"\$EP_IO\" || fail \"V5 skip anti-pattern row missing\""
exact_v5 F1.18 "grep -qF 'Fix off-plan review findings in-task instead of backlogging' \"\$EP_IO\" || fail \"V5 off-plan-fix anti-pattern row missing\""
exact_v5 F1.19 '# V5 superseded (budget non-boundary): replaced by affirmative boundary list in agents/skills/execute-plan/run-setup.md:133.'
exact_v5 F1.20 '# V5 superseded (Phase 3 capture touch): delegated single-home to receiving-review Backlog capture in phase-3-review.md:94,156 and recovery-and-integration.md:41.'
exact_v5 F1.21 "grep -qF '### Consumes \`review-panel-selection\` skill (per-task intermediate tiers)' \"\$EP_RI\" || fail \"V5 integration point missing\""

# 2. Fail-closed absence check: zero stale pre-split '"$EP"' pins survive inside V5 (rc 1 required).
rc=0
printf '%s\n' "$V5_BLOCK" | grep -qF '"$EP"' || rc=$?
if [ "$rc" -eq 0 ]; then echo 'F2 stale $EP reference still present inside V5 block'; exit 1; fi
if [ "$rc" -ge 2 ]; then echo "F2 grep tool error ($rc)"; exit 1; fi

# 3. Live execution of the extracted refreshed V5 block against current sibling modules.
bash -eu -c 'fail() { echo "VALIDATION FAILED: $1"; exit 1; }; '"$V5_BLOCK" || { echo 'F3 refreshed V5 block failed live execution'; exit 1; }

# 4. Historical preservation and zero-harness-edit isolation against BASE.
bash scripts/py_guard.sh python3 - "$BASE" "$TARGET" <<'PY' || { echo 'F4 historical preservation or scope isolation failed'; exit 1; }
import pathlib, subprocess, sys
base, target = sys.argv[1], sys.argv[2]
cur = pathlib.Path(target).read_text(encoding="utf-8")
orig = subprocess.check_output(["git", "show", f"{base}:{target}"], text=True)
def split_v5(text):
    start = text.index("\n# V5 ")
    end = text.index("\n# V6 ", start)
    return text[:start], text[end:]
assert split_v5(cur) == split_v5(orig), "Lines outside # V5..# V6 were modified in the completed plan"
harness_diff = subprocess.check_output(["git", "diff", "--name-only", base, "--", "agents/", "scripts/"], text=True).strip()
assert harness_diff == "", f"Unexpected edits under agents/ or scripts/: {harness_diff}"
PY

# 5. Text policy, budget, and hygiene gates (repo root pinned on hygiene).
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file "$TARGET" || { echo 'F5 em dash found'; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'F6 skill-text budget failed'; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files "$TARGET" || { echo 'F7 public hygiene failed'; exit 1; }
```

### Task 1: Refresh the V5 check block in the completed intermediate-task-reviews plan

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`

Prescribed replacement: in `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`, replace lines 135-150 (`# V5 execute-plan step, gates, and wiring` through `fail "V5 integration point missing"`, leaving the blank line before `# V6` and every line outside lines 135-150 byte-identical) with the exact block below:

```bash
# V5 execute-plan step, gates, and wiring (re-based 2026-12-02 onto post-split sibling modules)
EP_IL=agents/skills/execute-plan/implementation-loop.md
EP_LRG=agents/skills/execute-plan/launch-rules-and-gates.md
EP_IO=agents/skills/execute-plan/invocation-and-orchestration.md
EP_RI=agents/skills/execute-plan/recovery-and-integration.md
test -f "$EP_IL" && test -f "$EP_LRG" && test -f "$EP_IO" && test -f "$EP_RI" || fail "V5 sibling modules missing"
grep -qF '### Step 1.2b: Intermediate task review' "$EP_IL" || fail "V5 step heading missing"
grep -qF 'Intermediate reviews: off' "$EP_IL" || fail "V5 opt-out line missing"
grep -qF '25. **Intermediate review before the boundary commit**' "$EP_LRG" || fail "V5 hard gate missing"
grep -qF '| Intermediate task review workers | Yes, within the selected tier. |' "$EP_LRG" || fail "V5 launch-rules row missing"
grep -qF 'inherit the 20-minute timeout' "$EP_IL" || fail "V5 timeout clause missing"
grep -qF 'inter_review task' "$EP_IL" || fail "V5 manifest tracking line missing"
# V5 superseded (batch-member): Step 1.2 batch launches retired by sequential Hard Gate 3 (launch-rules-and-gates.md:28, implementation-loop.md:88).
grep -qF 'cap 2 rounds then stop for user direction' "$EP_IL" || fail "V5 round-cap clause missing"
grep -qF 'the Recovery path does not run this step' "$EP_IL" || fail "V5 recovery-exclusion clause missing"
grep -qF "repository-file captured items ride the task's boundary commit" "$EP_IL" || fail "V5 backlog commit-path clause missing"
grep -qF 'Skip Step 1.2b and run the light boundary directly' "$EP_IO" || fail "V5 skip anti-pattern row missing"
grep -qF 'Fix off-plan review findings in-task instead of backlogging' "$EP_IO" || fail "V5 off-plan-fix anti-pattern row missing"
# V5 superseded (budget non-boundary): replaced by affirmative boundary list in agents/skills/execute-plan/run-setup.md:133.
# V5 superseded (Phase 3 capture touch): delegated single-home to receiving-review Backlog capture in phase-3-review.md:94,156 and recovery-and-integration.md:41.
grep -qF '### Consumes `review-panel-selection` skill (per-task intermediate tiers)' "$EP_RI" || fail "V5 integration point missing"
```

- [x] Run -> expect RED: run the Validation Commands block on the pre-edit tree and confirm F1.01 fails (exit 1) [class: REPOSITORY_TEST]
- [x] Replace lines 135-150 of `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` with the exact prescribed V5 block above without altering any other line or deleting the record [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (executable V5 pins and superseded-rule witnesses): given the updated `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md`, expects all 21 refreshed V5 lines (12 live Sibling module pins plus 3 `# V5 superseded` witness comments) to match occurrence-exact (`count == 1`), zero stale `"$EP"` references to remain in V5, and the extracted V5 block to execute live under `bash -eu` with exit 0 against current `agents/skills/execute-plan/` modules [class: REPOSITORY_TEST]
- [x] Safety and non-regression witness (historical preservation and scope isolation): given the post-edit tree, expects every line outside `# V5`..`# V6` in `docs/history/plans/completed/2026-09-20-execute-plan-intermediate-task-reviews.md` to stay byte-identical against `BASE`, zero files under `agents/` or `scripts/` to change, zero em dashes, green Skill-text budget, and green Public hygiene scan [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the full Validation Commands block (F0 through F7) on the post-edit tree and confirm every check exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs: refresh stale V5 pins in completed intermediate-task-reviews plan` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-completed-plan-v5-pin-block-stale.md`: completed by Task 1 and deleted in this archive pass (2026-12-02).

## Disposition of question file

- Resolution: `lean` (no operator question file required; zero triggers fired).
- Deciding commit: `c63a473a9` (Task 1 implementation; checkbox commit `a0f18dc5c`, 2026-12-02).
