# Plan: Remove four dangling dispatch claims from the plans router

Backlog origin: docs/history/backlog/2026-11-28-plans-router-loud-finish-name-dangling.md
Driving force: code-quality + maintainability
Surface: agents/skills/plans/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/SKILL.md:63
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-plans-router-loud-finish-name-dangling-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (0307d8107 pre-squash tip)

## Terms

- plans router: `agents/skills/plans/SKILL.md`, the top-level dispatch file whose `## Module dispatch` entries describe each per-concern module beside it.
- dangling dispatch claim: a router sentence naming a gate, procedure, or policy that its target module does not contain.
- target modules: the three modules misdescribed by the four dangling claims: `agents/skills/plans/phase-0-placement.md`, `agents/skills/plans/plan-quality-gate.md`, and `agents/skills/plans/plan-lifecycle.md`.
- load-on-dispatch contract: the router rule (`agents/skills/plans/SKILL.md:57`) that each dispatch entry states what its target module actually holds without restating module rules.
- sentence-length gate: `scripts/check_sentence_length.py`, which checks that every sentence in plain-English pilot files stays at or under 20 words.

## Why

Four module-dispatch claims in `agents/skills/plans/SKILL.md` (lines 59, 63, and 65) name procedures and gates that no longer exist in their target modules ("the freeze and lock procedure", "the round budgets and convergence policy", "the readiness loud-finish gate", and "At a coverage-gate refusal, run the template's landing pre-check"). Sessions deciding which module to load read stale claims that cannot resolve in any module text.

## Gist & Examples

TLDR: rewrite the three stale dispatch entries in `agents/skills/plans/SKILL.md` (lines 59, 63, 65) to match the actual content of their target modules and drop all four dangling claims, restoring an accurate load-on-dispatch router at net-negative bytes (code-quality + maintainability).

Before: line 59 names "the freeze and lock procedure"; line 63 names "the round budgets and convergence policy" and "the readiness loud-finish gate"; line 65 ends with "At a coverage-gate refusal, run the template's landing pre-check before any refusal stop report." None of those four phrases resolves in any module under `agents/skills/plans/`.

After: line 59 names agent-type affinity, the `plan/<slug>` branch claim, and active-plan referral placement (plus worktree/placement setup, persisted-primary choice, and checkpointing); line 63 names the pre-review sweep, report and gist steps, three-round review loop, staging record contract, launch template, and readiness check; line 65 names landing closeout, cited-receipt checks, completion, docs/tmp cleanup, and archive/supersede/reject/question-file closeout rules. Net bytes decrease and every claim matches its target module.

Edge cases: `scripts/check_sentence_length.py` enforces a 20-word maximum per sentence on `agents/skills/plans/SKILL.md`, so every rewritten sentence stays at or under 20 words; `scripts/skill_text_budget.py --check` enforces per-file byte caps, and this edit shrinks the file; no existing test pins any of the four removed phrases (verified via repo-wide grep across `scripts/`).

## Outcome

Every dispatch claim on lines 59, 63, and 65 of `agents/skills/plans/SKILL.md` resolves directly to content present in its target module, with zero dangling references and net-negative harness bytes.

- Line 59 drops "the freeze and lock procedure" and names active-plan referral placement matching `agents/skills/plans/phase-0-placement.md`.
- Line 63 replaces "the round budgets and convergence policy" and "the readiness loud-finish gate" with the pre-review sweep, three-round review loop, and readiness check matching `agents/skills/plans/plan-quality-gate.md`.
- Line 65 drops "At a coverage-gate refusal, run the template's landing pre-check before any refusal stop report." and summarizes the actual closeout and archive sections of `agents/skills/plans/plan-lifecycle.md`.

Gate delta: zero new machinery; pure prose simplification on three existing lines in `agents/skills/plans/SKILL.md` with net non-test harness lines <= 0 and strictly fewer bytes than HEAD; no new gate, validator, schema field, or blocking review step.

## Assumptions

- assume the three target modules (`phase-0-placement.md`, `plan-quality-gate.md`, `plan-lifecycle.md`) are authoritative and stay byte-unchanged; basis: verified on disk (`e7abdec40` removed freeze/lock machinery; `plan-quality-gate.md:240` owns `**Readiness check:**`; `plan-lifecycle.md` has no coverage-gate refusal or landing pre-check).
- assume no required test pins any of the four removed phrases; basis: verified by repo-wide grep over `scripts/` (zero matches outside `agents/skills/plans/SKILL.md`).
- omit-extension note: the sibling row `docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md` targets the same line 59 freeze-procedure wording (carrying a `plan:` link to an already-archived 2026-11-24 plan); under single-origin authoring scope it is left untouched as `omit-extension` and can be closed as covered after this plan executes.

Decision points requiring a grill: none remain; all four dangling claims and their target module contents were verified directly on disk, and the fix is a lean net-deletion prose alignment.

## Standing constraints

- Clear technical English per `docs/AGENTS.md`; new lines carry no em dash.
- Every sentence in `agents/skills/plans/SKILL.md` stays at or under 20 words (`scripts/check_sentence_length.py`).
- Net non-test harness lines <= 0 and net file bytes <= 0 (satisfies `Resolution: lean` and the anti-growth pay-for-growth rule).
- Every Python gate or test invocation runs under `scripts/py_guard.sh`.
- Target modules (`phase-0-placement.md`, `plan-quality-gate.md`, `plan-lifecycle.md`) stay byte-unchanged.

## Evaluation Criteria

**Quality dimensions:**
- accuracy: zero grep hits in `agents/skills/plans/SKILL.md` for all four dangling phrases, and every remaining content claim on lines 59, 63, and 65 corresponds to an actual heading or paragraph in its target module.
- plain-English compliance: `scripts/check_sentence_length.py agents/skills/plans/SKILL.md` reports 0 sentences over 20 words and exits 0.
- lean / anti-growth compliance: `git diff --numstat` shows net added lines <= 0 and strictly fewer bytes in `agents/skills/plans/SKILL.md`; `scripts/skill_text_budget.py --check` exits 0.
- compatibility: `scripts/check-no-em-dash.sh touched`, `scan-public-hygiene.sh`, and `mise run test:required` all exit 0.

**Done when:**
- All four dangling phrases are gone from `agents/skills/plans/SKILL.md`.
- Every validation command below exits 0.

**Ship when:**
- None; repository local. The next authoring session loads the updated router automatically.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation / skill text:**
- `agents/skills/plans/SKILL.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/phase-0-placement.md`, `agents/skills/plans/plan-quality-gate.md`, `agents/skills/plans/plan-lifecycle.md`; authoritative target modules, frozen for this plan.
- `docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md`; sibling row outside this plan's single-origin scope (`omit-extension`).

## Validation Commands

```bash
! grep -En "freeze and lock procedure|round budgets and convergence policy|loud-finish gate|coverage-gate refusal" agents/skills/plans/SKILL.md
scripts/py_guard.sh python3 scripts/check_sentence_length.py agents/skills/plans/SKILL.md
bash scripts/check-no-em-dash.sh touched
python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
mise run test:required
```

### Task 1: Align the three stale module-dispatch entries in agents/skills/plans/SKILL.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/SKILL.md`

Primary class anchors:
- `## Module dispatch (the router contract)` in `agents/skills/plans/SKILL.md` (lines 59, 63, 65)

- [x] Confirm RED: run `grep -En "freeze and lock procedure|round budgets and convergence policy|loud-finish gate|coverage-gate refusal" agents/skills/plans/SKILL.md` and observe all four dangling claims on lines 59, 63, and 65 [class: REPOSITORY_TEST]
- [x] Re-verify the three target modules (`agents/skills/plans/phase-0-placement.md`, `agents/skills/plans/plan-quality-gate.md`, `agents/skills/plans/plan-lifecycle.md`) on disk, then update only lines 59, 63, and 65 of `agents/skills/plans/SKILL.md` in place so each entry accurately describes its target module with every sentence at or under 20 words and strictly fewer total bytes: (1) line 59 drops "the freeze and lock procedure" and names active-plan referral placement; (2) line 63 replaces "the round budgets and convergence policy" and "the readiness loud-finish gate" with the pre-review sweep, report and gist steps, three-round review loop, staging record contract, launch template, and readiness check; (3) line 65 drops "At a coverage-gate refusal, run the template's landing pre-check before any refusal stop report." and summarizes landing closeout, cited-receipt checks, completion, docs/tmp cleanup, and archive/supersede/reject/question-file closeout rules [class: IMPLEMENTATION_REQUIRED]
- [x] Confirm GREEN: run all commands in `## Validation Commands` (zero grep hits for the four removed phrases, `check_sentence_length.py` 0 sentences over 20 words, `check-no-em-dash.sh touched`, `skill_text_budget.py --check`, `scan-public-hygiene.sh`, and `mise run test:required`) and verify `git diff --numstat` shows net non-test harness lines <= 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs: remove four dangling dispatch claims from plans router`
