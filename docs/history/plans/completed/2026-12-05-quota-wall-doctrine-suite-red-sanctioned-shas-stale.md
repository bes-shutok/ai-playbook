# Plan: Join the D-21 directives rewrites into the sanctioned landing constants

Backlog origin: docs/history/backlog/2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale.md
Driving force: automation
Surface: scripts/test_quota_wall_doctrine.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale.md
Lean claim: no machinery added; the change extends existing pinning constants per the existing lesson 473 join duty; no new gate, validator, or test
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-quota-wall-doctrine-suite-red-sanctioned-shas-stale-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (6f473a0bf)

## Terms

- Sanctioned landing constants: `SANCTIONED_LANDING_SHAS` and `SANCTIONED_PREAMBLE_LANDING_SHAS` in `scripts/test_quota_wall_doctrine.py`, the full-SHA allowlists the witness arms check committed directives rewrites against.
- Constant join: the lesson 473 duty that a landed directives rewrite extends the pinning constants in the same change; the suite's own failure report names the missing entries ("constant join: extend SANCTIONED_LANDING_SHAS or revert").
- D-21 rewrites: the two landed fleet-cap directives rewrites, `b6254e38907d45950ed0920afa253765a128041d` and `181e1ca2e604e86ae7053f44730a3ad40737647a`.

## Why

`scripts/test_quota_wall_doctrine.py` runs 2 failed / 26 passed on a clean main checkout: both witness arms fail because the two landed D-21 directives rewrites are absent from both sanctioned landing constants (verified 2026-12-05; both full SHAs absent from both constant blocks, both commits touching `docs/maintenance/operator-directives.md`). The landings skipped the lesson 473 join, and nothing at those landings' boundaries ran the pinning suite, so the red surfaced days later from an unrelated run's intermediate-review sweep. The suite is red on main today; the repair is the join the corpus already directs, as a repair commit naming this row.

## Gist & Examples

TLDR: the two D-21 rewrites join the sanctioned landing constants with row-naming comments and the doctrine suite runs green again, completing the lesson 473 join the landings missed (driving force: automation).

Before: a clean checkout runs the doctrine suite red (2 failed / 26 passed); every landing gate that consults the witness arms inherits the red.

After: both constants carry both full SHAs with comments naming this row's origin; the suite exits green (28 passed); the same commit sweeps any further rewrite the suite's report names.

Edge cases: a third-and-later directives rewrite the suite's report still names (for example an older landing the witness arms flag once the two D-21 entries land) joins in the same commit under the same duty; the constants' entry shape (full 40-character SHA plus a comment carrying the landing's subject) stays the existing one; `docs/maintenance/operator-directives.md` itself is never edited.

## Outcome

The doctrine suite is green on main and the sanctioned landing constants carry the two D-21 rewrites.

- Both constants carry both full SHAs, each entry commented with the landing's subject and this row's origin path.
- The suite exits green under the pinned command.
- Any residual rewrite the suite's report names after the two entries land joins in the same commit.

Gate delta: none unchanged; the change extends existing constants under the existing lesson 473 join duty; no gate, validator, or refusal class is added, and the suite's own witness arms stay the enforcement.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The suite's witness arms fail exactly on the missing constant joins (basis: the 2026-12-05 red run, 2 failed / 26 passed, the two witness-arm tests failing; re-derived from disk at plan authoring).
- The two D-21 rewrites are `b6254e38907d45950ed0920afa253765a128041d` ("maintenance: fleet cap counts corroborated-live workers only (D-21)") and `181e1ca2e604e86ae7053f44730a3ad40737647a` ("maintenance: fleet cap number 4 per runtime (D-21 same-day refinement)"), both touching `docs/maintenance/operator-directives.md` and absent from both constants (basis: `git show` and constant-block reads, 2026-12-05).
- The suite's failure report names each unjoined rewrite and its remedy line ("constant join: extend SANCTIONED_LANDING_SHAS or revert"), so the sweep duty is executable from the suite's own output (basis: `scripts/test_quota_wall_doctrine.py:1090`, read 2026-12-05).
- Lesson 473 (`docs/maintenance/development_lessons.md`) owns the join duty (basis: the row's citation, read 2026-12-05).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the constants carry the exact full SHAs of the two D-21 rewrites, and the suite's witness arms pass against the real git history.
- simplicity: constant entries only; no helper, no new test, no prose.

**Done when:**
- Baseline demonstration: on the base tip before any edit, the doctrine suite runs 2 failed / 26 passed with both witness-arm tests failing. [class: REPOSITORY_TEST]
- Both `SANCTIONED_LANDING_SHAS` and `SANCTIONED_PREAMBLE_LANDING_SHAS` carry both D-21 full SHAs, each entry commented with the landing subject and this row's origin path. [class: IMPLEMENTATION_REQUIRED]
- The doctrine suite exits green under the pinned command (28 passed, 0 failed). [class: REPOSITORY_TEST]
- Any further rewrite the suite's report names after the two entries land joins in the same commit with the same entry shape. [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree. [class: REPOSITORY_TEST]
- Commit: `fix: join the D-21 directives rewrites into the sanctioned landing constants (row 2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale)`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/test_quota_wall_doctrine.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/operator-directives.md`; the landed D-21 text is the baseline the constants witness, never edited by this plan.
- The witness arms' logic and the suite's other tests; the enforcement is consumed as-is.
- The landed D-21 commits themselves; history is never rewritten.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Join the two D-21 rewrites into both constants

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/test_quota_wall_doctrine.py`

Primary class anchors:
- `SANCTIONED_LANDING_SHAS` and `SANCTIONED_PREAMBLE_LANDING_SHAS` in `scripts/test_quota_wall_doctrine.py`

- [x] Baseline demonstration: on the base tip before any edit, the doctrine suite runs 2 failed / 26 passed with both witness-arm tests failing. [class: REPOSITORY_TEST]
- [x] Both constants carry both D-21 full SHAs (`b6254e38907d45950ed0920afa253765a128041d`, `181e1ca2e604e86ae7053f44730a3ad40737647a`), each entry commented with the landing subject and this row's origin path. [class: IMPLEMENTATION_REQUIRED]
- [x] Re-run the suite; any further rewrite its report names joins in the same commit with the same entry shape. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the doctrine suite exits green (28 passed, 0 failed), and the Validation Commands block exits 0 on the executed tree. [class: REPOSITORY_TEST]
- [x] Commit: `fix: join the D-21 directives rewrites into the sanctioned landing constants (row 2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale)`

## Disposition of question file

- No question file under `docs/history/questions/` names this plan in its `for:` list (verified 2026-12-05 at execution; nothing to remove or dispose).
- Plan `Resolution:` lean.
- Deciding commit: the executed run branch's rider commit for this flip (branch `exec/quota-wall-doctrine-suite-red-sanctioned-shas-stale-t1`, pre-squash tip 6f473a0bf; landing recorded by `scripts/land_squash.sh` on main).
