# Plan: Drop the retired evidence-establishment predicate from the authoring adoption path

Backlog origin: docs/history/backlog/2026-11-28-evidence-establishment-dangling-referent.md
Driving force: code-quality + maintainability
Surface: agents/skills/plans/phase-0-placement.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/phase-0-placement.md:19
Lean claim: no machinery; one unsatisfiable predicate sentence group replaced with the canonical adoption-check form; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-evidence-establishment-dangling-referent-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (9a3b0b59e pre-squash tip)

## Terms

- already-provisioned recognition path: the arm of `agents/skills/plans/phase-0-placement.md` (line 19) that adopts a dispatch-provisioned ad-hoc worktree instead of creating a second.
- evidence-establishment step: the retired Phase 0 duty the 2026-10-10 plan added (`docs/history/plans/completed/2026-10-10-plan-authoring-done-closeout.md`: the closeout-baseline capture and its skip sibling, "the worktree setup is incomplete until one of the two records exists"); the capture leg is retired from the live authoring flow and no live text defines the step.
- adoption check: the provisioned-worktree adoption rule the path already applies (Worktree-first standard, lifecycle step 1).
- canonical sibling form: `agents/skills/execute-plan/run-setup.md:21`, whose already-provisioned arm treats the setup as complete "once the adoption check and the session bootstrap pass", with no evidence-establishment predicate.

## Why

`agents/skills/plans/phase-0-placement.md:19` completes the already-provisioned recognition path with "the evidence-establishment step above has produced one of its two records". No live file defines an evidence-establishment step or its two records: the defining paragraph was lost in the module split, and the closeout-baseline capture duty it established is retired from the live authoring flow (the done skill carries no baseline reference and the canonical sibling arm in `agents/skills/execute-plan/run-setup.md:21` keys completion on the adoption check alone). As written, the predicate is unsatisfiable: an authoring session on the adoption path can never satisfy it.

## Gist & Examples

TLDR: replace the adoption path's unsatisfiable evidence-establishment predicate with the canonical adoption-check completion form, so a dispatch-provisioned authoring worktree can complete its setup again (code-quality + maintainability).

Before: "Treat the worktree setup as complete when two things hold. First, the adoption check passes. Second, the evidence-establishment step above has produced one of its two records." No live step defines the evidence-establishment records, so the completion condition can never hold.

After: "Treat the worktree setup as complete once the adoption check passes." The predicate matches the canonical sibling form in `agents/skills/execute-plan/run-setup.md:21` and is satisfiable by the check the path already runs.

Edge cases: the file's sentence-length gate (20-word maximum) holds; the byte budget gate holds (the file shrinks); no test pins the removed predicate wording (verified by repo-wide grep over `scripts/`); the target's other sentences stay byte-unchanged.

## Outcome

The already-provisioned recognition path completes on its own adoption check, matching the execute-plan sibling arm, with the retired predicate gone.

- The two predicate sentences are replaced by one sentence keyed on the adoption check.
- Net bytes in `agents/skills/plans/phase-0-placement.md` strictly decrease; no other byte changes.

Gate delta: zero machinery; one prose predicate replacement on an existing lifecycle sentence; no new gate, validator, schema field, or blocking review step.

## Assumptions

- assume the evidence-establishment step has no live definition to restore; basis: repo-wide grep finds the phrase only at `agents/skills/plans/phase-0-placement.md:19`, the 2026-10-10 plan is the lost definer, and the done skill's current contract carries no baseline leg.
- assume the canonical sibling form is the sanctioned completion shape; basis: `agents/skills/execute-plan/run-setup.md:21` states it for the execution-side adoption arm of the same Worktree-first standard.
- assume no required test pins the removed wording; basis: repo-wide grep over `scripts/` returns no pin on the predicate sentences.

Decision points requiring a grill: delete versus restore versus re-point: the origin row offers three options and requires the original decision record be read first; the record (`docs/history/plans/completed/2026-10-10-plan-authoring-done-closeout.md`) shows the referent was the closeout-baseline establishment duty whose capture leg is retired from the live flow, so restore and re-point both name retired machinery and the delete-and-align arm is the cause-level fix; affects Task 1

## Standing constraints

- Clear technical English per `docs/AGENTS.md`; new lines carry no em dash.
- Every sentence in `agents/skills/plans/phase-0-placement.md` stays at or under 20 words (`scripts/check_sentence_length.py`).
- Net non-test harness lines <= 0 and net file bytes <= 0 (satisfies `Resolution: lean` and the anti-growth pay-for-growth rule).
- Every Python gate or test invocation runs under `scripts/py_guard.sh`.
- `agents/skills/execute-plan/run-setup.md` and every other file stay byte-unchanged; the plan touches one file.

## Evaluation Criteria

**Quality dimensions:**
- accuracy: the phrase "evidence-establishment" no longer appears in `agents/skills/plans/phase-0-placement.md`, and the replacement completion sentence matches the canonical sibling form's shape.
- plain-English compliance: `scripts/check_sentence_length.py agents/skills/plans/phase-0-placement.md` reports 0 sentences over 20 words and exits 0.
- lean / anti-growth compliance: `git diff --numstat` shows net added lines <= 0 and strictly fewer bytes; `scripts/skill_text_budget.py --check` exits 0.
- compatibility: `scripts/check-no-em-dash.sh touched`, `scan-public-hygiene.sh`, and `mise run test:required` all exit 0.

**Done when:**
- The predicate sentences are replaced and every validation command below exits 0.

**Ship when:**
- None; repository local. The next adoption-path authoring session reads the satisfiable predicate.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation / skill text:**
- `agents/skills/plans/phase-0-placement.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/run-setup.md`; canonical sibling read for shape only, frozen for this plan.
- `scripts/check_run_continuity.py` and the closeout-baseline record modeling; outside this plan's single-sentence surface.
- The plain-English batch plans; the origin row explicitly excludes folding this fix into them.

## Validation Commands

```bash
! grep -n "evidence-establishment" agents/skills/plans/phase-0-placement.md
scripts/py_guard.sh python3 scripts/check_sentence_length.py agents/skills/plans/phase-0-placement.md
bash scripts/check-no-em-dash.sh touched
python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
mise run test:required
```

### Task 1: Replace the adoption path's evidence-establishment predicate

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/phase-0-placement.md`

Primary class anchors:
- `Already-provisioned recognition path` in `agents/skills/plans/phase-0-placement.md` (line 19)

- [x] Confirm RED: run `grep -n "evidence-establishment" agents/skills/plans/phase-0-placement.md` and observe the predicate at line 19 [class: REPOSITORY_TEST]
- [x] Replace the two predicate sentences ("Treat the worktree setup as complete when two things hold. First, the adoption check passes. Second, the evidence-establishment step above has produced one of its two records.") with the single canonical-form sentence "Treat the worktree setup as complete once the adoption check passes.", touching no other bytes in the file: given the edited file, expects the sentence to match the sibling completion shape at `agents/skills/execute-plan/run-setup.md:21` minus the execution-side session-bootstrap clause, with the file's other 107 sentences byte-unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Confirm GREEN: run all commands in `## Validation Commands` (zero grep hits, sentence-length gate pass, em-dash gate pass, budget gate pass, hygiene pass, required suite pass) and verify `git diff --numstat` shows net non-test harness lines <= 0 with strictly fewer bytes [class: REPOSITORY_TEST]
- [x] Commit: `docs: drop the retired evidence-establishment predicate from authoring phase 0`
