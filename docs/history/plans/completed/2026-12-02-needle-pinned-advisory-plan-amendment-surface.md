# Plan: Apply four deferred needle-pinned skill-text advisories

Backlog origin: `docs/history/backlog/2026-12-02-exec-fleet-needle-pinned-deferred-advisories.md`
Dispatch prompt: `docs/history/prompts/plan/2026-12-02-needle-pinned-advisory-plan-amendment-surface.md`
Surface: `agents/skills/plans/budget-gate.md`, `agents/skills/maintenance/zcode-quota-effort.md`, `agents/skills/maintenance/template-unblock.md`
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: `agents/skills/plans/budget-gate.md:102`, `agents/skills/maintenance/zcode-quota-effort.md:24`, `agents/skills/maintenance/template-unblock.md:57`
Lean claim: no machinery; harness non-test lines <= 0
Driving force: simplicity
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-needle-pinned-advisory-plan-amendment-surface-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (2a1e494d7)

## Terms

- **Budget gate:** the authoring quota-window pause protocol in `agents/skills/plans/budget-gate.md`.
- **Clocked child:** a scheduled automation child created via a clock schedule (`CronCreate`/`CronUpdate`), which inherits the host default model.
- **Em-dash check:** the repository script `scripts/check-no-em-dash.sh` that rejects U+2014 em dashes in tracked files.
- **Gate delta:** the required `## Outcome` summary line stating net changes to checks, gates, or fields.
- **Idle-time dispatch:** an off-peak queued child created via `OffPeakCreate` that bills zero plan quota and validates against the separate idle-plan allowed-model list.
- **Memory guard:** the wrapper script `scripts/py_guard.sh` that caps agent-initiated Python process-group memory usage.
- **Needle-pinned advisory:** a review-verified skill-text improvement deferred during an earlier execution run because a landed plan's validation block pinned the original text verbatim or placed a sibling file outside that run's scope.
- **Plan-billed mode:** a dispatch mode whose usage deducts from the paid plan quota window, as opposed to zero-quota idle-time dispatches.
- **Plan lifecycle:** the closeout rules in `agents/skills/plans/plan-lifecycle.md` governing prompt retirement, backlog deletion, and plan archiving.
- **Public hygiene scan:** the repository script `scripts/scan-public-hygiene.sh` that rejects personal paths and sensitive strings.
- **Queue-wide prepend guard:** the rule owned in `agents/skills/maintenance/state-file.md` (`execution_queue` paragraph) stating when a writer may prepend a plan path to `execution_queue`.
- **Quota and effort policy:** the ZCode quota, pricing, and child model/effort rules in `agents/skills/maintenance/zcode-quota-effort.md`.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking single-read ceiling (`100,000` bytes) and advisory per-file ratchet caps (`scripts/skill_text_budget_caps.json`).
- **Unblock template:** the parked-dependency unblock child prompt template in `agents/skills/maintenance/template-unblock.md`.
- **Validation Commands:** the plan section containing executable commands that prove the plan's task obligations.
- **Weekly secondary:** the weekly secondary quota window (`TIME_LIMIT`), which is report-only and never writes a guard flag or schedules a resume automation.

## Why

Four review-verified simplifications across three active skill files remained unapplied because earlier runs could not edit pinned needles or sibling surfaces. Leaving them unapplied keeps redundant clauses, an ungoverned multiplier copy, and a stale inline guard copy in live instructions. Grouping all four edits into one tracked amendment plan applies every simplification cleanly without adding machinery.

## Gist & Examples

TLDR: Apply four deferred Needle-pinned advisory edits across the Budget gate, Quota and effort policy, and Unblock template, removing redundant prose and pointing to one owning guard for simplicity.

Before:
- `agents/skills/plans/budget-gate.md:102` repeats `, with resume_scheduled: no` on step 2 even though step 3 already sets `resume_scheduled: no` and step 2 schedules nothing.
- `agents/skills/maintenance/zcode-quota-effort.md:24` applies GLM-5.3-Flash broadly to `"plan-billed modes"` (overlapping Clocked children that inherit host defaults on line 25) and carries an ungoverned inline `"0.4x off-peak"` copy of the multiplier owned at lines 16-17.
- `agents/skills/maintenance/zcode-quota-effort.md:25` repeats `(honoring an explicit operator-named idle-plan model)` even though `"by default"` and the tool schema already carry that override for Idle-time dispatches.
- `agents/skills/maintenance/template-unblock.md:57` keeps an inline `(prepend only when it is not already queued)` guard instead of pointing to the Queue-wide prepend guard in `agents/skills/maintenance/state-file.md` (which already names this step as a pointer).

After:
- `agents/skills/plans/budget-gate.md:102` reads `Still append the record of step 3.` (-27 bytes, 0 lines).
- `agents/skills/maintenance/zcode-quota-effort.md:24` scopes GLM-5.3-Flash to `plan-billed modes with a selectable model` and delegates pricing to `(see "Quota leg" for pricing)` without repeating `0.4x off-peak`.
- `agents/skills/maintenance/zcode-quota-effort.md:25` drops the schema-restating parenthetical so it reads ``omit `model` by default so the default allowed idle-plan model applies,`` (net -33 bytes, 0 lines across lines 24-25).
- `agents/skills/maintenance/template-unblock.md:57` points directly to `(per the queue-wide prepend guard in agents/skills/maintenance/state-file.md)` (+33 bytes, 0 lines; total net across the three files: 0 lines, -27 bytes).

Edge cases:
- Weekly secondary pause behavior in `agents/skills/plans/budget-gate.md` stays identical because step 3 (`line 107`) sets `resume_scheduled: no` and step 4 flips to `yes` only when a resume automation is created.
- Clocked children inheriting the host default model and Idle-time dispatches omitting `model` by default in `agents/skills/maintenance/zcode-quota-effort.md` stay identical while pricing multipliers stay owned at lines 16-17.
- Unblock step-7 ordering in `agents/skills/maintenance/template-unblock.md` (recording the landing commit first, clearing the blocked-dependency entry second, and prepending to the queue third) stays unchanged.

## Outcome

Four review-verified prose simplifications land across three active skill files with no added checks or fields and 27 fewer total bytes.

- `agents/skills/plans/budget-gate.md` removes the redundant `resume_scheduled: no` suffix from the weekly quota pause step while the record-append step keeps setting `resume_scheduled: no`.
- `agents/skills/maintenance/zcode-quota-effort.md` narrows the Flash model scope to selectable paid-plan modes, drops the duplicated inline `0.4x` multiplier copy, and drops the schema-restating parenthetical on idle model omission.
- `agents/skills/maintenance/template-unblock.md` replaces its stale inline queue-prepend condition with a direct pointer to the owning guard in `agents/skills/maintenance/state-file.md`.

Gate delta: none (zero new gates, validators, locks, ledgers, receipts, or fields; net 0 lines and -27 bytes across the three harness skill files).

## Assumptions

- **Source verification (HEAD `e15de75ce`):** all four target spans exist verbatim on disk (`agents/skills/plans/budget-gate.md:102`, `agents/skills/maintenance/zcode-quota-effort.md:24-25`, and `agents/skills/maintenance/template-unblock.md:57`), and `agents/skills/maintenance/state-file.md:88` already declares `"the unblock template's queue-prepend step point here"` so `state-file.md` needs no edit.
- **Open-plan file-overlap check (HEAD `e15de75ce`):** the sole open plan (`docs/history/plans/2026-12-02-question-recommendation-and-rationale-visibility.md`) touches `question-standard.md`, `answer/SKILL.md`, `cause_check.py`, `OUTCOME_CONTRACT.md`, and `questions/README.md`, with zero overlap against these three files.
- **Skill-text budget and line baseline (HEAD `e15de75ce`; blocking single-read ceiling `100,000` bytes in `scripts/skill_text_budget.py`, per-file values in `scripts/skill_text_budget_caps.json` are advisory ratchet caps):**
  - `agents/skills/plans/budget-gate.md`: 129 lines / 9,090 bytes (advisory cap 17,186 bytes; simulated post-edit 129 lines / 9,063 bytes, -27 bytes).
  - `agents/skills/maintenance/zcode-quota-effort.md`: 25 lines / 15,084 bytes (advisory cap 23,196 bytes; simulated post-edit 25 lines / 15,051 bytes, -33 bytes).
  - `agents/skills/maintenance/template-unblock.md`: 92 lines / 8,440 bytes (advisory cap 16,632 bytes; simulated post-edit 92 lines / 8,473 bytes, +33 bytes; total across the three files 0 lines / -27 bytes).
- **Focused suite baseline (HEAD `e15de75ce`):** `scripts/test_quota_wall_doctrine.py`, `scripts/test_scheduler_state_lock.py`, and `scripts/test_maintenance_d17_continuation_scenarios.py` pass (48 passed).

Decision points requiring a grill: none remain.

## Standing constraints

- Zero new scripts, validators, gates, locks, ledgers, receipts, or schema fields.
- Net harness non-test line delta <= 0 across all three surfaces (0 net lines: `+1/-1` on `budget-gate.md`, `+2/-2` on `zcode-quota-effort.md`, `+1/-1` on `template-unblock.md`; all other lines stay byte-identical).
- Edit only the three files declared in Review Scope; leave `agents/skills/maintenance/state-file.md` and all other files untouched.
- Wrap every agent-initiated Python process and pytest command in the Memory guard (`scripts/py_guard.sh`), using the test virtual environment `PATH` per `AGENTS.md`.
- Preserve zero em dashes (verified by the Em-dash check), green Skill-text budget, and green Public hygiene scan with pinned repository root.

## Evaluation Criteria

**Quality dimensions:**
- Budget gate clarity: `agents/skills/plans/budget-gate.md:102` drops the redundant `, with resume_scheduled: no` clause while step 3 (`line 107`) continues setting `resume_scheduled: no`.
- Quota and effort policy accuracy: `agents/skills/maintenance/zcode-quota-effort.md:24-25` scopes GLM-5.3-Flash to Plan-billed modes with a selectable model, delegates pricing to `"Quota leg"` without repeating `0.4x off-peak`, and removes the schema-restating parenthetical on line 25.
- Owning pointer parity: `agents/skills/maintenance/template-unblock.md:57` delegates its queue-prepend guard directly to the Queue-wide prepend guard in `agents/skills/maintenance/state-file.md`, removing the drifted inline condition.
- Lean scope and policy hygiene: exact per-file diff numstat (`+1/-1`, `+2/-2`, `+1/-1`) with zero other edits under `agents/` or `scripts/`, all three focused test suites pass under the Memory guard, Skill-text budget passes, Em-dash check passes, and Public hygiene scan passes with pinned repository root.

**Done when:**
- Task 1 applies all four verbatim replacements with no other lines changed.
- Every command in Validation Commands exits 0 on the post-edit tree.

**Ship when:**
- No external release gate applies; evidence owner: execution run validation log; closure condition: landed commit on `main` with all Done-when checks passing and full Plan lifecycle closeout per `agents/skills/plans/plan-lifecycle.md` (dispatch prompt retired at authoring landing; execution archive, origin backlog deletion, disposition sections, and temporary scratch cleanup completed at execution closeout).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/budget-gate.md` (Task 1; line 102 only, all other lines frozen)
- `agents/skills/maintenance/zcode-quota-effort.md` (Task 1; lines 24-25 only, all other lines frozen)
- `agents/skills/maintenance/template-unblock.md` (Task 1; line 57 only, all other lines frozen)

**Tests:**
- `scripts/test_quota_wall_doctrine.py` (review-only)
- `scripts/test_scheduler_state_lock.py` (review-only)
- `scripts/test_maintenance_d17_continuation_scenarios.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/state-file.md`; line 88 already owns the Queue-wide prepend guard and names the unblock template's queue-prepend step as a pointer.
- `agents/skills/maintenance/template-execution.md` and `agents/skills/maintenance/zcode-dispatch-ladder.md`; outside the four verified deferred advisories.
- `docs/history/backlog/2026-12-02-exec-fleet-needle-pinned-deferred-advisories.md` and `docs/history/prompts/plan/2026-12-02-needle-pinned-advisory-plan-amendment-surface.md`; handled by Plan lifecycle riders, not task edits.

## Validation Commands

Authoring-time mechanical record (HEAD `e15de75ce`, 2026-12-02):
- Baseline RED run on current tree: F1 through F8 and F12 fail pre-edit (exit 1); F9 through F11 and F13 through F16 pass pre-edit.
- Simulated post-edit GREEN run on scratch copies built mechanically from Task 1's four verbatim replacements: F1 through F11 and F13 through F16 pass (net 0 lines / -27 bytes across the three files).
- Pre-round plan checks: `bash scripts/check-no-em-dash.sh added-lines --base e15de75ce`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-02-needle-pinned-advisory-plan-amendment-surface.md` all pass.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
BG="agents/skills/plans/budget-gate.md"
ZQE="agents/skills/maintenance/zcode-quota-effort.md"
TU="agents/skills/maintenance/template-unblock.md"

# 1. Presence checks (whole-line match on F1/F4; exact occurrence count == 1 on F2/F3).
test "$(grep -xF '     Still append the record of step 3.' "$BG" | wc -l)" -eq 1 || { echo 'F1 budget-gate step-2 replacement missing'; exit 1; }
test "$(grep -oF 'GLM-5.3-Flash stays the child model for plan-billed modes with a selectable model (see "Quota leg" for pricing); idle-time dispatches omit `model` by default (see Runtime limitation).' "$ZQE" | wc -l)" -eq 1 || { echo 'F2 zcode-quota-effort line-24 replacement missing'; exit 1; }
test "$(grep -oF 'omit `model` by default so the default allowed idle-plan model applies, and pass `thoughtLevel` per the pairing above.' "$ZQE" | wc -l)" -eq 1 || { echo 'F3 zcode-quota-effort line-25 replacement missing'; exit 1; }
test "$(grep -xF '   serialized plan to "execution_queue" (per the queue-wide prepend guard in agents/skills/maintenance/state-file.md),' "$TU" | wc -l)" -eq 1 || { echo 'F4 template-unblock line-57 replacement missing'; exit 1; }

# 2. Fail-closed absence checks for each removed span (rc 1 required; rc 0 or >= 2 aborts).
absent() {
  local tag="$1" needle="$2" file="$3" rc=0
  grep -qF -- "$needle" "$file" || rc=$?
  if [ "$rc" -eq 0 ]; then echo "$tag old span still present in $file"; exit 1; fi
  if [ "$rc" -ge 2 ]; then echo "$tag grep tool error ($rc) on $file"; exit 1; fi
}
absent F5 'Still append the record of step 3, with resume_scheduled: no.' "$BG"
absent F6 'plan-billed modes (0.4x off-peak; see "Quota leg")' "$ZQE"
absent F7 '(honoring an explicit operator-named idle-plan model)' "$ZQE"
absent F8 '(prepend only when it is not already queued)' "$TU"

# 3. Surrounding-prose preservation checks across the three edited spans.
test "$(grep -oF 'It also holds the next step that would have run, and resume_scheduled: no.' "$BG" | wc -l)" -eq 1 || { echo 'F9 budget-gate step-3 resume_scheduled pin drifted'; exit 1; }
test "$(grep -oF 'GLM-5.3-Flash deducts 0.4x off-peak and 1.2x peak' "$ZQE" | wc -l)" -eq 1 || { echo 'F10 zcode-quota-effort pricing seed drifted'; exit 1; }
test "$(grep -oF '"landed_as" in its own targeted edit FIRST' "$TU" | wc -l)" -eq 1 || { echo 'F11 template-unblock step-7 ordering drifted'; exit 1; }

# 4. Lean line-count, exact per-file scope (+1/-1, +2/-2, +1/-1), and zero out-of-scope edits under agents/ or scripts/.
BASE="$(git merge-base main HEAD 2>/dev/null || git merge-base origin/main HEAD)"
EXPECTED_FILES="$(printf '%s\n' "$TU" "$ZQE" "$BG" | sort)"
ACTUAL_FILES="$(git diff --name-only "$BASE" -- agents/ scripts/ | sort)"
test "$ACTUAL_FILES" = "$EXPECTED_FILES" || { echo "F12 unexpected changed files under agents/ or scripts/: $ACTUAL_FILES"; exit 1; }
check_numstat() {
  local file="$1" exp_a="$2" exp_d="$3" a d _
  read -r a d _ <<< "$(git diff --numstat "$BASE" -- "$file")"
  test -n "$a" || { echo "F12 no diff data for $file"; exit 1; }
  test "$a" -eq "$exp_a" -a "$d" -eq "$exp_d" || { echo "F12 expected +$exp_a/-$exp_d in $file, got +$a/-$d"; exit 1; }
}
check_numstat "$BG" 1 1
check_numstat "$ZQE" 2 2
check_numstat "$TU" 1 1

# 5. Focused test suites and text policy gates (em-dash all-files mode; repo root pinned on hygiene).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py scripts/test_scheduler_state_lock.py scripts/test_maintenance_d17_continuation_scenarios.py -q || { echo 'F13 focused suites failed'; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file "$BG" "$ZQE" "$TU" || { echo 'F14 em dash found'; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'F15 skill-text budget failed'; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files "$BG" "$ZQE" "$TU" || { echo 'F16 public hygiene failed'; exit 1; }
```

### Task 1: Apply the four deferred needle-pinned skill-text advisories verbatim

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/budget-gate.md`
- `agents/skills/maintenance/zcode-quota-effort.md`
- `agents/skills/maintenance/template-unblock.md`

Prescribed verbatim replacements (all other lines in each file stay byte-identical):

1. In `agents/skills/plans/budget-gate.md` line 102 (step 2, weekly secondary clause), replace:
   `     Still append the record of step 3, with resume_scheduled: no.`
   with:
   `     Still append the record of step 3.`
2. In `agents/skills/maintenance/zcode-quota-effort.md` line 24 (closing sentence of Mode-coupled effort pairing), replace:
   ``GLM-5.3-Flash stays the child model for plan-billed modes (0.4x off-peak; see "Quota leg"); idle-time dispatches omit `model` by default (see Runtime limitation).``
   with:
   ``GLM-5.3-Flash stays the child model for plan-billed modes with a selectable model (see "Quota leg" for pricing); idle-time dispatches omit `model` by default (see Runtime limitation).``
3. In `agents/skills/maintenance/zcode-quota-effort.md` line 25 (Runtime limitation `OffPeakCreate` sentence), replace:
   ``omit `model` by default (honoring an explicit operator-named idle-plan model) so the default allowed idle-plan model applies, and pass `thoughtLevel` per the pairing above.``
   with:
   ``omit `model` by default so the default allowed idle-plan model applies, and pass `thoughtLevel` per the pairing above.``
4. In `agents/skills/maintenance/template-unblock.md` line 57 (Work order step 7 queue-prepend line), replace:
   `   serialized plan to "execution_queue" (prepend only when it is not already queued),`
   with:
   `   serialized plan to "execution_queue" (per the queue-wide prepend guard in agents/skills/maintenance/state-file.md),`

- [x] Run -> expect RED: run the Validation Commands block on the pre-edit tree and confirm F1 fails (exit 1) [class: REPOSITORY_TEST]
- [x] Apply all four verbatim replacements across `agents/skills/plans/budget-gate.md`, `agents/skills/maintenance/zcode-quota-effort.md`, and `agents/skills/maintenance/template-unblock.md` without modifying any other line or file [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (simplification and owning pointer parity): given the three edited skill files, expects `budget-gate.md:102` to omit the redundant `, with resume_scheduled: no` while step 3 keeps setting `resume_scheduled: no`, `zcode-quota-effort.md:24-25` to scope GLM-5.3-Flash to plan-billed modes with a selectable model without repeating `0.4x off-peak` or the honoring parenthetical, and `template-unblock.md:57` to delegate directly to the Queue-wide prepend guard in `agents/skills/maintenance/state-file.md` [class: REPOSITORY_TEST]
- [x] Safety and non-regression witness (lean bounds, scope isolation, and focused suites): given the edited tree, expects diff numstat `+1/-1` on `budget-gate.md`, `+2/-2` on `zcode-quota-effort.md`, and `+1/-1` on `template-unblock.md` (net 0 lines, -27 bytes) with zero other edits under `agents/` or `scripts/`, zero em dashes, green Skill-text budget, green Public hygiene scan, and all tests in `scripts/test_quota_wall_doctrine.py`, `scripts/test_scheduler_state_lock.py`, and `scripts/test_maintenance_d17_continuation_scenarios.py` passing [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the full Validation Commands block (F1 through F16) on the post-edit tree and confirm every check exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `skills: apply four deferred needle-pinned skill-text advisories` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-exec-fleet-needle-pinned-deferred-advisories.md`: completed and deleted on 2026-12-02 when this plan executed and archived.
