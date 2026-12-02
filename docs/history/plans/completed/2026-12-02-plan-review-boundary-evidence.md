# Plan: Verify direct contract consumers and decisive witnesses during plan review

Design input: docs/history/prompts/plan/2026-12-02-plan-review-boundary-evidence.md
Backlog origin: docs/history/backlog/2026-12-02-plan-review-boundary-evidence.md
Driving force: code-quality
Surface: agents/skills/review-plan/SKILL.md, agents/skills/plans/plan-quality-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/review-plan/SKILL.md:43, agents/skills/plans/plan-quality-gate.md:46-48, agents/skills/plans/plan-quality-gate.md:217-227, e7abdec40
Lean claim: no machinery; harness non-test line delta <= 0 per touched operative file
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-plan-review-boundary-evidence-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.0h total, largest task 0.5h
Executed: yes (42833011b)

## Terms

- **Contract-impact closure:** the phase-1 rule in `agents/skills/review-agents/documentation.md` requiring reviewers to enumerate and check directly dependent examples and live references when a contract invariant changes.
- **Decisive witness:** the acceptance assertion that would fail if the specified behavior regressed or disappeared; a positive-only assertion or a deduplication-masked replay cannot fail and decides nothing.
- **Direct consumer:** code, a test, or a live reference outside the plan's own edited file list that directly calls, queries, registers, or depends on a changed contract.
- **Effective flag state:** the runtime configuration value a declared stop or fallback control reads; evaluating a control under the wrong flag state proves nothing about the declared stop behavior.
- **Evidence requirement:** the rule in `agents/skills/review-agents/testing.md` requiring every test-quality judgment to name the behavior under test, distinct expected outcome, failing assertion, and harness layer.
- **Focused fold:** the existing re-review round in `agents/skills/plans/plan-quality-gate.md` that re-runs the workers owning folded findings plus the blind correctness probe over affected behavior.
- **Material contract:** an application, persistence, storage-key, format, or operational stop or fallback contract that callers, required tests, or live references depend on.
- **Pinned base:** the shared base revision on which the reviewed plan and its already-landed dependencies sit, used for direct-consumer reads so results stay reproducible.
- **Plan Stack:** the stacked pull-request planning workflow (`agents/skills/plan-stack/SKILL.md`) that shares `agents/skills/review-plan/SKILL.md` through `agents/skills/plans/SKILL.md`.
- **Readiness boundary:** the section of `agents/skills/review-plan/SKILL.md` defining which defects block execution readiness versus which implementation details stay non-blocking follow-ups.
- **Required suite consumer:** a test executed by the repository's required test suite that depends on the changed contract and would fail if left unaddressed.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Review summary:** the `## Summary` section of the existing plain-Markdown plan-review record (`agents/skills/review-plan/SKILL.md` Step 4).
- **Seam replay:** comparing one shared fixture or assertion against the common base of two sibling plans when both fixed revisions are available.
- **Shared-seam overlap:** the advisory adjudication in `agents/skills/plans/plan-quality-gate.md` for overlap between the reviewed plan and a sibling or named parallel plan.
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking single-read ceiling and advisory per-file ratchet caps on skill documents.
- **Sub-agent prompt template:** the caller prompt block in `agents/skills/plans/plan-quality-gate.md` used by `plans` and `plan-stack` to launch `review-plan` sub-agents.
- **Validation Commands:** the plan section containing executable commands that prove the plan's own task obligations.

## Why

Two plans passed authoring reviews as ready, yet later plan-only reviews of the same plan revisions found one blocker in each whose evidence already sat on the pinned base: a fallback expiry scheduler left active when claims were disabled, and a required integration test querying the old stored key. Both misses occurred because plan review (and its Sub-agent prompt template caller) closed its checks on the files listed inside the plan instead of following changed contracts to their direct consumers and checking whether decisive witnesses could fail.

## Gist & Examples

TLDR: replace the file-list-only plan-review scope wording and its duplicated caller template so reviewers follow changed material contracts to direct consumers on the pinned base, verify decisive witnesses can fail, record that evidence in the review summary, and apply shared-seam overlap to available sibling revisions, improving code quality with zero new machinery.

**Before (today):** `agents/skills/review-plan/SKILL.md` Step 1 item 2 and the duplicated Sub-agent prompt template in `agents/skills/plans/plan-quality-gate.md` tell reviewers to read only the source files the plan names and to write a narrower Review summary. On the stored-field plan, authoring review traced two SQL readers and added a quiescence step, but never checked effective flag states across scheduler entry points, leaving the fallback expiry scheduler active when claims were disabled (including during rollback) and accepting positive-only and deduplication-masked assertions. On the stored-identifier plan, the fold checked two changed witnesses and missed a required suite consumer querying the old stored key alongside an architecture-linked live contract reference and a copied operator example. On parallel work, Shared-seam overlap checked file-section paths without addressing shared methods, fixtures, or assertions when both sibling revisions are available.

**After (this plan):** `agents/skills/review-plan/SKILL.md` (which serves both ordinary plans and Plan Stack through `plans`) keeps the plan's named inventory as the starting point and replaces the scope-read line so that, for any material contract change, reviewers follow it on the pinned base (defined inline as the shared base revision the plan and its landed dependencies sit on) to direct runtime entry points (including effective flag states for stop or fallback controls), exact-key, query, or format consumers, required tests, and live linked references (reusing Contract-impact closure). The Readiness boundary clarifies that an ineffective safety or stop control and a known failing required suite consumer are readiness defects, while keeping optional commands, inventory, and fixture details non-blocking. Step 1 closure checks apply the existing Evidence requirement to each decisive witness by naming an incorrect result that could still pass, and Step 4 uses the existing Review summary to record checked direct consumer sources and expected failure counterexamples. In `agents/skills/plans/plan-quality-gate.md`, the Sub-agent prompt template drops its duplicated read-scope and Summary restatements and delegates both to `review-plan` Step 1 and Step 4, while Shared-seam overlap extends to shared methods, fixtures, and assertions against the common base when both fixed revisions of a named parallel plan are available (waiting without blocking when unavailable) in short sentences, and Focused fold stays unchanged.

**Edge cases:** an ordinary verified plan omitting optional test identities, path inventories, fixture details, and exact task commands reaches ready in one round with no new gate and no repository-wide review; a named parallel sibling whose fixed revision is not yet available waits without blocking review; existing roles, records, Contract-impact closure, Evidence requirement, and Focused fold are reused unchanged without editing lens catalogs or external consumer repositories.

## Outcome

Plan review catches broken direct consumers and non-discriminating witnesses on the pinned base before certification while eliminating duplicate read-scope and summary prose from the authoring launcher template.

- A plan that declares a stop or fallback control has its runtime entry points and effective flag states checked on the pinned base before ready, exposing an active destructive fallback when claims are disabled.
- A plan that changes a stored field, identifier, query, or format contract has its exact-key or query consumers, required suite consumers, and live linked references checked on the pinned base before ready.
- Every decisive witness names an incorrect result that could still pass if the assertion were weak, and the existing Review summary records both the checked direct consumer sources and the expected failure counterexamples.
- The Sub-agent prompt template delegates read scope and Summary format to `review-plan` Step 1 and Step 4, and Shared-seam overlap compares shared methods, fixtures, and assertions against the common base when both fixed revisions are available (waiting without blocking when unavailable).

Gate delta: zero new scripts, validators, ledgers, sidecars, refusal classes, or schema fields. Clarifies two existing blocking feasibility/unsafe-fallback conditions on `agents/skills/review-plan/SKILL.md:29` (`an ineffective safety or stop control, a known failing required-suite consumer`; consumer-project witness: `docs/history/backlog/2026-12-02-plan-review-boundary-evidence.md`; expected catch frequency: plans changing stored, query, or stop/fallback contracts; false-positive cost: bounded to direct consumers on the pinned base without blocking optional commands/inventories/fixtures; review date: 2027-03-02) and pairs the rewritten scope/closure/summary clauses with offsetting deletions of duplicated template prose in `agents/skills/plans/plan-quality-gate.md` (net -3 lines, net negative bytes) and unpinned redundancy in `agents/skills/review-plan/SKILL.md` (net -1 line).

## Assumptions

- Duplication audit verified on disk before authoring: `agents/skills/review-agents/testing.md` (`### Evidence requirement`, lines 76-85) already owns the four-part failing-assertion rule and `agents/skills/review-agents/documentation.md` (`### Contract-impact closure (phase 1)`, lines 101-109) already owns directly dependent example and live-reference replay; this plan points to both by section name and makes zero edits to either catalog.
- `agents/skills/plans/plan-quality-gate.md` lines 92-95 already define the Focused fold (workers owning folded findings plus the blind correctness probe over affected behavior), so the focused fold is reused unchanged.
- Shared-seam overlap adjudication at authoring (HEAD `36823b720`): zero open plans exist under `docs/history/plans/`, so no sibling open plan overlaps `agents/skills/review-plan/SKILL.md` or `agents/skills/plans/plan-quality-gate.md`.
- Measured line and Skill-text budget baselines at authoring (HEAD `36823b720`; blocking single-read ceiling `SINGLE_READ_CEILING = 100,000` bytes in `scripts/skill_text_budget.py`, per-file values in `scripts/skill_text_budget_caps.json` are advisory ratchet caps): `agents/skills/review-plan/SKILL.md` is 134 lines / 10,894 bytes (advisory ratchet cap 18,997 bytes; simulated post-edit 133 lines / 11,552 bytes, net -1 line with 148 bytes of unpinned redundancy deleted, 7,445 bytes below advisory cap); `agents/skills/plans/plan-quality-gate.md` is 255 lines / 16,098 bytes (advisory ratchet cap 23,847 bytes; simulated post-edit 252 lines / 16,004 bytes, net -3 lines / -94 bytes, 7,843 bytes below advisory cap); combined net non-test line delta is -4 <= 0.
- External consumer plans and consumer repositories stay outside this work; the focused replay runs against the sanitized origin case traces in `docs/history/backlog/2026-12-02-plan-review-boundary-evidence.md` and one ordinary verified plan control.

Decision points requiring a grill: none remain.

## Standing constraints

- Zero new scripts, validators, ledgers, receipts, refusal classes, or schema fields; reuse existing roles, lens catalogs, Review summary, and Focused fold.
- Net harness non-test line delta <= 0 per touched file (`agents/skills/review-plan/SKILL.md` <= 0, `agents/skills/plans/plan-quality-gate.md` <= 0), verified by a post-edit line-count check against `git merge-base main HEAD`.
- Preserve all pins in `scripts/test_linked_sync_instruction_contract.py` (Step 1 item 8 Cause inputs and Seen-definition pointer) and `scripts/test_harness_policy_contract.py` (no co-user threat-model wording or removed-control signatures on `agents/skills/review-plan/SKILL.md`); keep both edited files agent-agnostic per `AGENTS.md` Skill Design Guidelines.
- Plain technical English, short sentences in `plan-quality-gate.md` matching its existing style, zero em dashes, and clean public hygiene; keep consumer plans and external repositories out of scope.

## Evaluation Criteria

**Quality dimensions:**
- Direct-consumer and flag-state coverage: replaying the stored-field case trace against the updated `agents/skills/review-plan/SKILL.md` and `agents/skills/plans/plan-quality-gate.md` exposes the active fallback expiry scheduler (including rollback) as a blocking ineffective stop control, keeps both weak-assertion findings non-blocking with concrete false-green counterexamples (old+new field name passing; idempotent insert masking a replayed committed page), and records the checked scheduler entry/flag-state source plus both expected failures in the Review summary.
- Exact-key and live-reference coverage: replaying the stored-identifier case trace exposes the omitted exact-key required integration test as a blocking known failing required suite consumer, keeps both Contract-impact closure reference findings non-blocking, and records the checked direct consumer sources in the Review summary.
- Parallel seam replay and non-blocking wait: replaying the named parallel sibling trace compares one shared fixture or assertion against the common base and records an advisory `## Assumptions` disposition naming the sibling when both fixed revisions are available, and waits without blocking (never flagging an unadjudicated available seam) when the sibling revision is unavailable.
- Ordinary plan non-regression and focused-fold reuse: replaying an ordinary verified plan omitting optional test identities, path inventories, fixture details, and exact task commands reaches ready in one round without a new gate or a repository-wide review; amending one blocking replay defect and re-running exercises the unchanged Focused fold over affected behavior.
- Lean text and contract parity: net line delta <= 0 per touched file (and net byte reduction in `plan-quality-gate.md`), Skill-text budget green, zero em dashes, public hygiene clean with pinned repo root, and both focused contract test suites green.

**Done when:**
- All prescribed replacements in `agents/skills/review-plan/SKILL.md` and `agents/skills/plans/plan-quality-gate.md` are applied verbatim with net line delta <= 0 per file.
- The sample-context replay verification (stored-field, stored-identifier, post-fold focused-fold pass, parallel seam available/unavailable, and ordinary verified plan control omitting optional details) is executed and recorded in the execution summary with findings, blocking flags, Review summary evidence, and Verdict lines.
- Every command in Validation Commands exits 0 on the post-edit tree.

**Ship when:**
- none (`class: none`); evidence owner: execution run validation log; closure condition: landed commit on `main` with all Done-when checks passing and origin backlog row plus plan prompt entry retired per plan-lifecycle.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/review-plan/SKILL.md` (Task 1)
- `agents/skills/plans/plan-quality-gate.md` (Task 1)

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only)
- `scripts/test_linked_sync_instruction_contract.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/review-agents/testing.md` and `agents/skills/review-agents/documentation.md`; already own `Evidence requirement` and `Contract-impact closure` and are reused by reference without duplication.
- External consumer plans and consumer repositories; explicitly out of scope per origin and prompt entry.
- `docs/history/backlog/2026-12-02-plan-review-boundary-evidence.md` and `docs/history/prompts/plan/2026-12-02-plan-review-boundary-evidence.md`; handled by plan lifecycle riders, not task edits.

## Validation Commands

Authoring-time mechanical record (rules 19, 22, 29, 39, 44, 47; HEAD `36823b720`, 2026-12-02):
- Baseline sizes (blocking ceiling `SINGLE_READ_CEILING = 100,000` bytes; per-file advisory ratchet caps in `scripts/skill_text_budget_caps.json`): `agents/skills/review-plan/SKILL.md` = 134 lines / 10,894 bytes (advisory cap 18,997); `agents/skills/plans/plan-quality-gate.md` = 255 lines / 16,098 bytes (advisory cap 23,847).
- Pre-edit RED run on current tree: fails at F1 (exit 1; F1 through F9 and F11 through F18 fail pre-edit; F10 and F19 through F22 pass pre-edit).
- Simulated post-edit GREEN run on scratch copy built mechanically from Task 1's prescribed spans: every check F1 through F17 passes (`review-plan/SKILL.md` 133 lines / 11,552 bytes, net -1 line; `plan-quality-gate.md` 252 lines / 16,004 bytes, net -3 lines / -94 bytes) and F19 through F22 pass.
- Pre-round checks on this plan file: `bash scripts/check-no-em-dash.sh added-lines --base 36823b720`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-02-plan-review-boundary-evidence.md` all pass.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
expect_no_match() {
  local pat="$1" file="$2" label="$3"
  local rc=0
  grep -qF -- "$pat" "$file" || rc=$?
  if [ "$rc" -eq 0 ]; then echo "$label: forbidden pre-image still present in $file"; exit 1; fi
  if [ "$rc" -ge 2 ]; then echo "$label: grep tool error ($rc) on $file"; exit 1; fi
}
# 1. Dedicated positive pins (occurrence-exact = 1 each).
test "$(grep -cF 'ineffective safety or stop control, a known failing required-suite consumer' agents/skills/review-plan/SKILL.md)" -eq 1 || { echo 'F1 readiness boundary pin missing'; exit 1; }
test "$(grep -cF '**Contract-consumer scope read:**' agents/skills/review-plan/SKILL.md)" -eq 1 || { echo 'F2a scope-read heading pin missing'; exit 1; }
test "$(grep -cF 'on the pinned base (the shared base revision the plan and its landed dependencies sit on). For each material application, persistence, or operational contract change, follow it on that base to direct runtime entry points (including effective flag states for stop or fallback controls), exact-key, query, or format consumers, required tests, and live linked references (reusing `review-agents/documentation.md` Contract-impact closure), bounded to direct consumers rather than a full repository review.' agents/skills/review-plan/SKILL.md)" -eq 1 || { echo 'F2b scope-read body pin missing'; exit 1; }
test "$(grep -cF 'apply `review-agents/testing.md` Evidence requirement to each decisive acceptance witness by naming an incorrect result that could still pass' agents/skills/review-plan/SKILL.md)" -eq 1 || { echo 'F3 closure witness pin missing'; exit 1; }
test "$(grep -cF 'a Summary (recording checked direct consumer sources and each decisive witness expected failure)' agents/skills/review-plan/SKILL.md)" -eq 1 || { echo 'F4 summary pin missing'; exit 1; }
test "$(grep -cF 'Follow review-plan Step 1 for source and direct-consumer reads.' agents/skills/plans/plan-quality-gate.md)" -eq 1 || { echo 'F5 template scope delegation pin missing'; exit 1; }
test "$(grep -cF 'Write the plain-Markdown review record per review-plan Step 4 and review-staging (including `## Summary`' agents/skills/plans/plan-quality-gate.md)" -eq 1 || { echo 'F6 template summary delegation pin missing'; exit 1; }
test "$(grep -cF 'A plan can overlap a sibling or named parallel plan on the same file section, shared methods, fixtures, or assertions.' agents/skills/plans/plan-quality-gate.md)" -eq 1 || { echo 'F7 shared-seam scope pin missing'; exit 1; }
test "$(grep -cF 'When both fixed revisions are available, compare those shared methods, fixtures, and assertions against their common base.' agents/skills/plans/plan-quality-gate.md)" -eq 1 || { echo 'F8 shared-seam compare pin missing'; exit 1; }
test "$(grep -cF 'When the sibling revision is unavailable, record that the check waits and do not block review.' agents/skills/plans/plan-quality-gate.md)" -eq 1 || { echo 'F9a shared-seam wait pin missing'; exit 1; }
test "$(grep -cF 'An unadjudicated available seam is a review finding, never a mechanical stop.' agents/skills/plans/plan-quality-gate.md)" -eq 1 || { echo 'F9b shared-seam advisory pin missing'; exit 1; }
# 2. Readiness non-regression guard: optional commands/inventory/fixture details stay non-blocking.
test "$(grep -cF 'A plan with observable behavior witnesses is ready without test identities, path inventories, fixture details, or exact task commands.' agents/skills/review-plan/SKILL.md)" -eq 1 || { echo 'F10 non-blocking boundary line changed'; exit 1; }
# 3. Fail-closed pre-image removal pins (rc 1 required; rc 0 or >= 2 aborts).
expect_no_match 'Read the source files the plan names (Review Scope, task file lists) to learn the current code shape.' agents/skills/review-plan/SKILL.md F11
expect_no_match '- an unsafe fallback or an unbounded resource path;' agents/skills/review-plan/SKILL.md F12
expect_no_match 'witnessed 2026-11-27: workers read' agents/skills/review-plan/SKILL.md F13
expect_no_match 'Skip findings the plan already mitigates. Read the whole plan first.' agents/skills/review-plan/SKILL.md F14
expect_no_match 'Read the source files the plan references' agents/skills/plans/plan-quality-gate.md F15
expect_no_match 'There are three dispositions.' agents/skills/plans/plan-quality-gate.md F16
expect_no_match 'An unadjudicated seam is a review finding, never a mechanical stop.' agents/skills/plans/plan-quality-gate.md F17
# 4. Lean line-count check: net non-test line delta <= 0 per touched file against base.
BASE="$(git merge-base main HEAD 2>/dev/null || git merge-base origin/main HEAD)"
for f in agents/skills/review-plan/SKILL.md agents/skills/plans/plan-quality-gate.md; do
  read -r ADDED DELETED _ <<< "$(git diff --numstat "$BASE" -- "$f")"
  test -n "$ADDED" || { echo "F18 no diff data for $f"; exit 1; }
  test "$ADDED" -le "$DELETED" || { echo "F18 net line growth in $f (+$ADDED/-$DELETED)"; exit 1; }
done
# 5. Shared-body contract suites and text policy gates (repo root pinned on hygiene).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py scripts/test_linked_sync_instruction_contract.py -q || { echo 'F19 contract tests failed'; exit 1; }
bash scripts/check-no-em-dash.sh file agents/skills/review-plan/SKILL.md agents/skills/plans/plan-quality-gate.md || { echo 'F20 em dash found'; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'F21 skill-text budget failed'; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files agents/skills/review-plan/SKILL.md agents/skills/plans/plan-quality-gate.md || { echo 'F22 public hygiene failed'; exit 1; }
```

### Task 1: Replace plan-review scope, readiness, summary, template, and shared-seam wording and verify replays

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/review-plan/SKILL.md`
- `agents/skills/plans/plan-quality-gate.md`

Prescribed replacements (exact swaps; no other lines in either file change):

1. In `agents/skills/review-plan/SKILL.md` Readiness boundary (line 29), replace:
   `- an unsafe fallback or an unbounded resource path;`
   with:
   `- an unsafe fallback, an ineffective safety or stop control, a known failing required-suite consumer, or an unbounded resource path;`

2. In `agents/skills/review-plan/SKILL.md` Step 1 item 2 (line 43), replace:
   `2. Read the source files the plan names (Review Scope, task file lists) to learn the current code shape.`
   with:
   `2. **Contract-consumer scope read:** start from the plan's named files (Review Scope, task file lists) on the pinned base (the shared base revision the plan and its landed dependencies sit on). For each material application, persistence, or operational contract change, follow it on that base to direct runtime entry points (including effective flag states for stop or fallback controls), exact-key, query, or format consumers, required tests, and live linked references (reusing `review-agents/documentation.md` Contract-impact closure), bounded to direct consumers rather than a full repository review.`

3. In `agents/skills/review-plan/SKILL.md` Step 1 item 5 (line 46), replace:
   `5. **Closure check per task:** the task names its primary production classes and paths, states an observable witness for each behavior, names the invariants it keeps and the state transitions it adds, and holds any external release condition as Ship-when prose with a closure condition. Every task `Files:` path appears in the Review Scope inventory.`
   with:
   `5. **Closure check per task:** the task names its primary production classes and paths, states an observable witness for each behavior, names the invariants it keeps and the state transitions it adds, and holds any external release condition as Ship-when prose with a closure condition. Every task `Files:` path appears in the Review Scope inventory; apply `review-agents/testing.md` Evidence requirement to each decisive acceptance witness by naming an incorrect result that could still pass.`

4. In `agents/skills/review-plan/SKILL.md` Step 2 (line 55), trim the trailing witness story by replacing:
   `a catalog named by adjective alone invites a guessed filename (witnessed 2026-11-27: workers read `lens-<lens>.md`, a name that exists nowhere).`
   with:
   `a catalog named by adjective alone invites a guessed filename.`

5. In `agents/skills/review-plan/SKILL.md` Step 4 (line 80), replace:
   `` `<slug>` is the plan file name without its date prefix, in lowercase. The record has Metadata, findings by severity with Comment and Analysis, a Summary, and a last line `Verdict: ready=yes` or `Verdict: ready=no`. `ready=yes` needs zero unresolved blocking findings. There is no sidecar, digest, seal, or validator run. ``
   with:
   `` `<slug>` is the plan file name without its date prefix, in lowercase. The record has Metadata, findings by severity with Comment and Analysis, a Summary (recording checked direct consumer sources and each decisive witness expected failure), and a last line `Verdict: ready=yes` or `Verdict: ready=no`. `ready=yes` needs zero unresolved blocking findings. There is no sidecar, digest, seal, or validator run. ``

6. In `agents/skills/review-plan/SKILL.md` Signal-to-noise rules (line 115), delete the redundant line (already covered by Step 1 item 1 and Step 3 item 3):
   `- Skip findings the plan already mitigates. Read the whole plan first.`

7. In `agents/skills/plans/plan-quality-gate.md` Sub-agent prompt template (lines 46-48), replace:
   ```text
   Read the source files the plan references to verify assumptions about data types, function signatures,
   pipeline order, and return contracts. The plan file is READ-ONLY for you: record findings only in the
   review record, never edit the plan.
   ```
   with:
   ```text
   Follow review-plan Step 1 for source and direct-consumer reads. The plan file is READ-ONLY for you:
   record findings only in the review record, never edit the plan.
   ```

8. In `agents/skills/plans/plan-quality-gate.md` Sub-agent prompt template (lines 57-61), replace:
   ```text
   Write the review to `{reviews_dir}/YYYY-MM-DD-plan-review-<slug>-r<N>.md` (use -r1, -r2, ... for each
   round). `<slug>` is the plan file name without its date prefix, in lowercase. The record is plain
   Markdown per review-staging: Metadata, findings with Comment and Analysis, and a `## Summary` with the
   counts, every blocking finding by id, and a last line `Verdict: ready=yes` or `Verdict: ready=no`.
   The check reads the file, not the chat reply.
   ```
   with:
   ```text
   Write the plain-Markdown review record per review-plan Step 4 and review-staging (including `## Summary`
   and the final `Verdict: ready=yes` or `Verdict: ready=no`). The check reads the file, not the chat reply.
   ```

9. In `agents/skills/plans/plan-quality-gate.md` Shared-seam overlap (lines 217-227, ending at `An unadjudicated seam is a review finding, never a mechanical stop.`), replace the 11-line bullet with:
   ```markdown
   - **Shared-seam overlap:**
     A plan can overlap a sibling or named parallel plan on the same file section, shared methods, fixtures, or assertions.
     When both fixed revisions are available, compare those shared methods, fixtures, and assertions against their common base.
     Adjudicate the seam before you finalize.
     When the sibling revision is unavailable, record that the check waits and do not block review.
     Record the disposition in `## Assumptions`, naming the sibling plan.
     Re-anchor on the sibling's landed form when the sibling already executed.
     Declare the header execution dependency under the Seam rule when both plans are open.
     Drop the duplicated span as already covered when the sibling's landed form already delivers the edit.
     The posture is advisory.
     The adjudication adds no gate, validator, or refusal.
     An unadjudicated available seam is a review finding, never a mechanical stop.
   ```

- [x] Run -> expect RED: run the Validation Commands block on the pre-edit tree and confirm F1 fails (exit 1) [class: REPOSITORY_TEST]
- [x] Apply replacements 1 through 6 in `agents/skills/review-plan/SKILL.md` and replacements 7 through 9 in `agents/skills/plans/plan-quality-gate.md` verbatim, keeping all other lines unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Replay witness (stored-field trace): given a sample-context `review-plan` evaluation of the sanitized stored-field plan trace (stop control disabling claims while fallback expiry scheduler stays active including rollback; positive-only and deduplication-masked assertions), expects a blocking `ineffective safety or stop control` finding for the active fallback expiry scheduler, non-blocking witness findings naming both false-green counterexamples (old+new field name passing; idempotent insert masking a replayed committed page), `Verdict: ready=no`, and a Step 4 `## Summary` recording the checked scheduler entry/flag-state source and both expected failures [class: REPOSITORY_TEST]
- [x] Replay witness (stored-identifier trace): given a sample-context `review-plan` evaluation of the sanitized stored-identifier plan trace (unchanged public request with an omitted exact-key required integration test, architecture-linked live reference, and copied operator example), expects a blocking `known failing required-suite consumer` finding for the exact-key integration test, non-blocking `Contract-impact closure` findings for both linked references, `Verdict: ready=no`, and a Step 4 `## Summary` recording the checked direct consumer sources [class: REPOSITORY_TEST]
- [x] Replay witness (post-fold focused-fold reuse): given an amended version of either blocking replay (stored-field or stored-identifier) after folding its blocking finding, expects the follow-up round to reuse `plan-quality-gate.md:92-95` focused fold (workers owning folded findings plus blind `correctness-completeness` probe over affected behavior) and reach `Verdict: ready=yes` once the consumer gap is resolved [class: REPOSITORY_TEST]
- [x] Replay witness (parallel seam trace): given a named parallel plan sharing a fixture or assertion with the reviewed plan, expects `plan-quality-gate.md` Shared-seam overlap to compare that shared fixture or assertion against their common base and record an advisory `## Assumptions` disposition naming the sibling when both fixed revisions are available, and to record that the check waits without blocking review (never flagging an unadjudicated available seam) when the sibling revision is unavailable [class: REPOSITORY_TEST]
- [x] Safety and non-regression witness (ordinary plan control): given a sample-context evaluation of an ordinary verified plan carrying observable behavior witnesses while omitting test identities, path inventories, fixture details, and exact task commands (with no missed direct consumers or broken required-suite tests), expects `Verdict: ready=yes` in round 1 with no new gate and no repository-wide sweep [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the full Validation Commands block on the post-edit tree and confirm every gate passes with net line delta <= 0 per touched file [class: REPOSITORY_TEST]
- [x] Commit: `docs: verify direct contract consumers and decisive witnesses in plan review` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-plan-review-boundary-evidence.md`: completed and deleted in this archive commit on 2026-12-02 (`agents/skills/review-plan/SKILL.md` and `agents/skills/plans/plan-quality-gate.md` updated per Task 1 with all 22 validation checks and 5 sample-context replay witnesses verified).
