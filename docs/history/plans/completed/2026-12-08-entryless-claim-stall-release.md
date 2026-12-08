# Plan: Release entryless claim stalls through the approved takeover path

Backlog origin: docs/history/backlog/2026-12-04-interactive-exec-error-endings-stall-fleet-dispatch.md
Driving force: efficiency
Surface: agents/skills/maintenance/survey-arms.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-07-claim-stall-release-approval.md
Plan review record: the review series .ai-playbook/reviews/2026-12-08-plan-review-entryless-claim-stall-release-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 1h
Executed: yes (bf6d26bdde5135aa795e3dd325c9528457f8eb2e)

## Terms

- Claim: the branch, with its worktree, that a session creates before working a plan. The branch is the claim.
- Holder binding: scheduler-state child entries or matched `exec/*` run manifests that bind a holder to a claim.
- Entryless claim: an `exec/*` claim whose scheduler-state child binding set is empty. An in-session run claimed it without a child entry.
- Run manifest: an execution record defined in `agents/skills/execute-plan/run-setup.md`. It lives at `{tmp_dir}/execute-plan/<plan-slug>/manifest.md` and carries `run_session_id`, `session_id`, `run_branch`, `run_worktree`, `workflow_state`, and `updated` stamps.
- Stalled classification: the survey rule that marks a claim stalled when its holder reads dead, admitting takeover.
- Session status provider: the executable named by `session_status_command` in `.ai-playbook/facts.md`. It reports terminal, live, paused, or unresolved. This repository has never configured it.
- Activity measure: the newer of a branch's last own commit time and its reflog creation time.
- Live holder record: the stall consult's single-homed disk check for active or paused `exec/*` ownership over the approved six-hour horizon. It is independent of `guards.md` fleet-cap's one-day count, and terminal (`failed`) child entries alone never count as live.
- Fail closed: default to `unknown` evidence (keep the claim and report to the operator) whenever a required surface is unreadable, refused, unavailable, or ambiguous.
- Takeover-by-re-derivation: a fresh session claims a new branch, verifies the old worktree's landed work, and completes the remainder.
- Double-claim window: the period where an old holder and a takeover session both hold claims. The old holder's next own commit clears the stall flag.

## Why

Dead execution sessions leave `exec/*` claims holding dispatchable plans. The 2026-12-07 stall rule misses entryless in-session claims and stays inactive whenever `session_status_command` is unconfigured. As a result, the loop idles while dispatchable work sits claim-held.

## Gist & Examples

TLDR: unify `Branch-claim consult` with `exec/*` manifest holder binding, the approved six-hour activity fallback, a producer pause pin, and delegated release corroboration. Efficiency drives this change.

Before: an execution session claims a plan in-session, dies at a quota wall, and leaves no child entry. The survey reads an empty binding set and an unconfigured provider. It records unknown evidence and holds the claim for one day. The fleet dispatches nothing. This held both open plans overnight on 2026-12-08, repeating the 2026-12-03 and 2026-12-06 nights.

After: for `exec/*` claims, the survey reads matched worktree and primary run manifests (`run_branch` or `run_worktree` match). It binds both `session_id` and `run_session_id`. When `session_status_command` is absent or empty in `<primary>/.ai-playbook/facts.md`, the approved activity shape classifies the stall. Activity is older than six hours, a holder binds, and no live holder record exists. Takeover admits. At takeover landing, `template-execution.md` delegates live holder record corroboration to that consult rule. It excludes the takeover lineage and resume surface while keeping fail-closed read-error protection. A waking old holder still heals the window with its next own commit.

Edge cases: `plan/*` and `fix/*` claims stay fail-closed unknown when `session_status_command` is absent, protecting weekly-paused authoring runs. An `exec/*` claim with no matching manifest and no child entry keeps the unknown-evidence note. Any unreadable, refused, unavailable, or truncated config or live-holder surface records unknown (`facts.md`, `scheduler-state.json`, manifest or `updated:` stamp, child timestamps, or automation listing). A quota-paused holder is never stalled on either path. Protected pauses include active `workflow_state: paused`, unresumed `budget_pause`, paused `quota_signal`, pause `pending_dispatch`, and armed resume carriers. When `session_status_command` is configured and non-empty, its verdict rules and never falls back.

## Outcome

Dead `exec/*` execution claims release through the approved takeover path without a child entry or a configured status provider.

- For `exec/*` claims, the unified stalled classification joins `manifest-derived` holder identity (`session_id` and `run_session_id`) from matched worktree and primary manifests.
- When `session_status_command` is absent or empty, `exec/*` claims classify under `provider-unavailable-activity-stall` using the approval's six-hour activity shape.
- `plan/*` and `fix/*` claims, unattributed `exec/*` claims, and unreadable or unavailable corroboration surfaces stay fail-closed unknown with the one-day stale report.
- Quota-paused `exec/*` holders stay protected on both paths through producer-pinned `workflow_state: paused` and `budget_pause` records, child pause signals, pause parks, and armed resume carriers.
- Takeover landing in `template-execution.md` delegates live holder record corroboration to `Branch-claim consult`, removing the duplicate one-cadence-period check while retaining fail-closed keep-and-report.

Gate delta: adds one `exec/*` holder join (`manifest-derived`), one `exec/*` disposition (`provider-unavailable-activity-stall`), and one producer pause/resume contract in `run-setup.md`, per Option 4. It removes the duplicate inline corroboration clause in `template-execution.md`, shrinking that file. It bounds priced net growth in `survey-arms.md` well below the blocking ceiling by merging the 2026-12-08 citation and tightening line 18 parentheticals. No refusal, gate, fence, or field is removed. Priced by the answered 2026-12-07 approval and witnessed by the 2026-12-03, 2026-12-06, and 2026-12-07 idle nights.

## Assumptions

- Execution run manifests durably record in-session holder identity. Basis: live execution manifests read on 2026-12-08 carry `run_session_id`, `session_id`, `run_branch`, `run_worktree`, `workflow_state`, and `updated` stamps per `run-setup.md`.
- `decisions.md` D1/D2, `guards.md` Branch arm, and `template-authoring.md` consume the consult generically without edits. `template-execution.md:24` needs one aligned delegation clause so release corroboration matches the consult predicate.
- Under `worktrees` resolution, each worktree isolates `{tmp_dir}/execute-plan/<plan-slug>/manifest.md` (`run-setup.md:40-64`), so a takeover worktree never overwrites the stalled worktree's manifest. Limitation: under `primary` resolution, a takeover overwriting the single primary manifest fails closed to keep the old branch and report overlap to the operator.
- Entryless `plan/*` and `fix/*` claims remain fail-closed unknown without `session_status_command`, because neither creates an execution manifest and authoring pauses write `plan-requirements-<slug>.md`.
- The status provider stays unconfigured for now. Basis: absent since 2026-10 across completed plans including 2026-10-25 and 2026-11-20.
- The 2026-12-04 standing defaults answer binds small priced net growth, and the 2026-12-07 approval settles this mechanism.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: fires on dead `exec/*` claims (entryless or stale-pending) with matching manifests or child entries. Stays silent on `plan/*`, `fix/*`, unattributed, unreadable, unavailable, or paused claims.
- consistency: `survey-arms.md`, `template-execution.md`, and `run-setup.md` share one live holder record and pause/resume contract without divergent horizons.
- simplicity: unifies `Branch-claim consult`, removes duplicate release corroboration in `template-execution.md`, and bounds prose size across all three files.

**Done when:**
- `Branch-claim consult` defines the `exec/*` `manifest-derived` join over matched worktree and primary manifests. Matching requires `run_branch` or `run_worktree` equality, binds deduplicated `session_id` and `run_session_id`, and cites `run-setup.md`.
- `Branch-claim consult` defines `provider-unavailable-activity-stall`, scoped strictly to `exec/*` claims when `session_status_command` is absent or empty in `<primary>/.ai-playbook/facts.md`.
- The single-homed live holder record check reads current `workflow_state: paused`, newest readable `updated:` in matched manifests, and unresumed `budget_pause` lines (cleared by a later resume boundary). It also checks `fire_at`-or-`created_at` nonterminal children within six hours, paused `quota_signal`, pause `pending_dispatch`, and ENABLED resume carriers. Pause exclusions apply on both paths, and any unreadable, refused, unavailable, or truncated config or live-holder surface fails closed to unknown.
- `template-execution.md` line 24 delegates release corroboration to `Branch-claim consult`'s live holder record check and drops the duplicate one-cadence-period restatement. It excludes the takeover lineage and resume surface, and preserves fail-closed keep-and-report on unknown or unavailable reads.
- `run-setup.md` `### Budget gate` pins header `workflow_state: paused` plus a timestamped `budget_pause` entry on pause. Resume restores `workflow_state: active`, refreshes `updated:`, and appends a `workflow_state: active` plus `updated:` resume boundary line.
- All scoped grep checks, byte bounds, byte-budget gate, em-dash added-lines gate, hygiene scan, and sentence-length non-regression checks pass.

**Ship when:**
- The next survey turn re-derives live claims under the new text, owned by the maintenance scheduler. Closure: survey output records either `provider-unavailable-activity-stall` (naming holder ids or matched entry/manifest witness) or the named unknown note.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- agents/skills/maintenance/survey-arms.md (Task 1)
- agents/skills/maintenance/template-execution.md (Task 1)
- agents/skills/execute-plan/run-setup.md (Task 1)

**Tests:**
- none; operative skill prose validated by scoped greps, byte checks, and repository gates (review-only)

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when alignment is required. Not every path needs listing upfront. Doc closure should grep for stale references.

**Plan-related extension:** implementation and review may change unlisted files when **causally related to this plan**. A finding qualifies if it completes a task, fixes a regression, closes implied wiring, or resolves a contract contradiction. Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- scripts/session_status.py; reason: the provider code is untouched, and its configuration gate stays on its own release path.
- agents/skills/maintenance/guards.md; reason: fleet-cap admission keeps its own one-day capacity count, independent of the stall consult's six-hour live holder record predicate.
- agents/skills/plans/budget-gate.md; reason: `plan/*` claims stay fail-closed unknown without `session_status_command`, so authoring pause sinks need no cross-skill coupling.

## Validation Commands

```bash
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "provider-unavailable-activity-stall"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "manifest-derived"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "run_session_id"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "run_branch"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "run_worktree"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "session_status_command"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "workflow_state"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "budget_pause"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "updated:"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "fire_at"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "quota_signal"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "quota-pause-resume"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "stop-before-exhaustion"
sed -n '/^- Branch-claim consult:/p' agents/skills/maintenance/survey-arms.md | grep -c "2026-12-08-entryless-claim-stall-release"
sed -n '/^EXECUTION CLAIM,/p' agents/skills/maintenance/template-execution.md | grep -c "live holder record"
sed -n '/^EXECUTION CLAIM,/p' agents/skills/maintenance/template-execution.md | grep -c "resume surface"
! sed -n '/^EXECUTION CLAIM,/p' agents/skills/maintenance/template-execution.md | grep -q "parked-dependency live-work bound"
! sed -n '/^EXECUTION CLAIM,/p' agents/skills/maintenance/template-execution.md | grep -q "guards.md"
sed -n '/^### Budget gate/,/^### /p' agents/skills/execute-plan/run-setup.md | grep -c "workflow_state: paused"
sed -n '/^### Budget gate/,/^### /p' agents/skills/execute-plan/run-setup.md | grep -c "workflow_state: active"
sed -n '/^### Budget gate/,/^### /p' agents/skills/execute-plan/run-setup.md | grep -c '`budget_pause`'
bash scripts/check-no-em-dash.sh added-lines --base main
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
```

### Task 1: Unify stalled-claim classification, release corroboration, and pause contract for `exec/*` claims

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- agents/skills/maintenance/survey-arms.md
- agents/skills/maintenance/template-execution.md
- agents/skills/execute-plan/run-setup.md

Primary class anchors:
- `Branch-claim consult` in `agents/skills/maintenance/survey-arms.md`
- `EXECUTION CLAIM` in `agents/skills/maintenance/template-execution.md`
- `### Budget gate` in `agents/skills/execute-plan/run-setup.md`

- [x] Unify holder binding in `Branch-claim consult` (`survey-arms.md`). Keep existing `children[]` binding for all claim prefixes, reading `<primary>/.ai-playbook/scheduler-state.json`. For `exec/*` claims, add the `manifest-derived` join citing `agents/skills/execute-plan/run-setup.md`. Read the union of `<claim-worktree>/{tmp_dir}/execute-plan/<plan-slug>/manifest.md` (when a worktree exists) and `<primary>/{tmp_dir}/execute-plan/<plan-slug>/manifest.md`. Match a manifest only when `run_branch` equals the claim branch or `run_worktree` equals the claim worktree, never `plan_path` alone. Bind both non-empty `session_id` and `run_session_id` (deduplicated) from each matched manifest [class: IMPLEMENTATION_REQUIRED]
- [x] Unify the liveness decision in `Branch-claim consult` (`survey-arms.md`). Read `<primary>/.ai-playbook/facts.md` explicitly for `session_status_command`. When configured and non-empty, its verdict rules (preserving existing terminal and missing-`session_id` unknown rules, never falling back). When `session_status_command` is absent or empty, `exec/*` claims classify as `provider-unavailable-activity-stall` under three conjuncts. Activity must be older than six hours, holder binding must be non-empty, and no live holder record may exist. Apply the pause exclusions of live holder record on both paths. `plan/*` and `fix/*` claims, unattributed `exec/*` claims, and unreadable or unavailable surfaces stay fail-closed unknown with the one-day stale report. An old holder's next own commit still clears the stall flag [class: IMPLEMENTATION_REQUIRED]
- [x] Define the single-homed live holder record check in `Branch-claim consult` (`survey-arms.md`). State it is the stall consult's own six-hour plus pause predicate, independent of `guards.md` fleet-cap's one-day count. Check current `workflow_state:` (header line, or last `workflow_state:` line in file order, never a superseded historical line) for `workflow_state: paused`. Exclude when the newest readable `updated:` stamp anywhere in a matched manifest is within six hours. Exclude when a `budget_pause` line has no later resume boundary (`workflow_state: active` or a `resume` line with fresh `updated:`) in file order. Never clear a pause on a pause-time header `updated:` refresh alone. Exclude when a matched nonterminal `children[]` entry has `fire_at` unelapsed or within six hours past. When `fire_at` is null, check `created_at` within six hours; never use `outcome_checked_at`. Also exclude a nonterminal child carrying a pause token (`budget_pause`, `quota-pause`, `stop-before-exhaustion`) in `quota_signal`. Exclude when `pending_dispatch` holds the target with `quota-pause-resume` or `stop-before-exhaustion` in `note`, or an ENABLED resume carrier matches it. Stale unpaused `pending` child entries past six hours, or terminal (`failed`) entries alone, never count as live. Add one fail-closed rule: any unreadable, refused, unavailable, or truncated surface records unknown evidence. Covered surfaces are `facts.md`, `scheduler-state.json`, matched manifests or `updated:` stamps, child timestamps, and automation listings or invisible prompts. Merge the 2026-12-08 citation into line 18's existing 2026-12-07 parenthetical: `; extended 2026-12-08, plan docs/history/plans/completed/2026-12-08-entryless-claim-stall-release.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Align takeover release re-derivation in `EXECUTION CLAIM` (`template-execution.md` line 24). Remove the inline duplicate corroboration clause (`guards.md` fleet-cap reference and `fresh per the parked-dependency live-work bound` restatement). Delegate that check to `Branch-claim consult`'s single-homed live holder record predicate. Keep takeover own-exclusion owned in `template-execution.md`. Exclude the takeover lineage (any `children[]` entry matching its `run_session_id`, `session_id`, `run_worktree`, or `run_branch`) and its resume surface from holder binding and live holder checks. Retain fail-closed keep-and-report on any unknown, unreadable, refused, or unavailable delegated read, including reduced-toolset sessions lacking an automation listing. Note placement isolation without restating lookup order. Under `worktrees` resolution, the stalled worktree's manifest stays isolated from the takeover worktree. Under `primary` resolution, an overwritten manifest fails closed to keep the old branch and report overlap [class: IMPLEMENTATION_REQUIRED]
- [x] Pin the producer pause and resume contract in `### Budget gate` (`run-setup.md` line 135). Require a pausing execution run to set header `workflow_state: paused` and append a timestamped `` `budget_pause` `` entry (ISO8601) in `manifest.md`. On resume, restore header `workflow_state: active` and refresh header `updated:` per line 63. Also append a resume boundary line carrying `workflow_state: active` and `updated:` below the pause entry [class: IMPLEMENTATION_REQUIRED]
- [x] Bound prose size and verify hygiene on all three touched files. Tighten redundant parentheticals inside `survey-arms.md` line 18 alongside the merged 2026-12-08 citation. Verify `wc -c agents/skills/maintenance/survey-arms.md` stays at or below 94,500 B (bounded priced growth below the 100,000 B ceiling; snapshot: 92,713 B). Verify `wc -c agents/skills/maintenance/template-execution.md` shrinks strictly below its live pre-edit byte count (snapshot: 44,200 B). Keep every newly added or edited sentence at or below 25 words. Verify `scripts/py_guard.sh python3 scripts/check_sentence_length.py` over-25 counts do not exceed live pre-edit counts (snapshots: `survey-arms.md` 123, `template-execution.md` 3, `run-setup.md` 65) [class: REPOSITORY_TEST]
- [x] Run every command in `## Validation Commands`; expect exit 0 on each [class: REPOSITORY_TEST]
- [x] Commit: `feat: unify exec stall release with manifest holders, pause contract, and delegated corroboration`

## Disposition of migrated backlog items

- Promoted and completed: `docs/history/backlog/2026-12-04-interactive-exec-error-endings-stall-fleet-dispatch.md` (deleted in the archive commit).

## Disposition of question file

- Resolution: operator.
- Answer: Option 4, with the stale threshold changed from seven days to one day or 24 hours; preserve the existing work and delete the stalled claim after the takeover lands.
- Deciding commit: this archive landing, 2026-12-08.
