# Plan: Rule 29 disposition arm for pinned read-only reporters

Backlog origin: docs/history/backlog/2026-12-03-rule29-pinned-read-only-reporter-pre-existing-failure-disposition.md
Driving force: efficiency
Surface: agents/skills/plans/validation-authoring-rules.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-lean-check-net-growth-three-doc-plans.md (answered 2026-12-04, option 1)
Cause evidence: docs/history/backlog/2026-12-03-rule29-pinned-read-only-reporter-pre-existing-failure-disposition.md agents/skills/plans/validation-authoring-rules.md:296 ab972b389 4bf0cd114
Lean claim: no machinery; one rule-text amendment in the validation-authoring rules; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-rule29-pinned-reporter-disposition-arm-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes

## Terms

- Pinned command: a command listed in a plan's Validation Commands block.
- Read-only reporter: a check that prints findings and mutates nothing, such as the sentence-length check.
- Disposition arm: a recorded outcome plus the statement that reconciles a known failure with the plan's expectation.
- Out-of-span: outside the bytes the plan's tasks edit.
- Validation preamble: the record in a plan's Validation Commands section naming each pinned command's outcome.

## Why

Rule 29 runs every pinned validation command before round 1 and blocks the round on any exit 1, with no exception by gate class. A read-only reporter can exit 1 on pre-existing repository bytes outside the task's edited spans. That failure stalls the authoring lane or tempts an unrecorded outcome, and the contradiction then surfaces as a review finding instead of an authoring-time disposition.

## Gist & Examples

TLDR: rule 29 gains a disposition arm for pinned read-only reporters failing on pre-existing out-of-span bytes, so the author records the outcome instead of burning a blocking round, for efficiency.

Before: an authoring run pinned five commands and ran four. The fifth, `scripts/check_sentence_length.py`, exited 1 on three pre-existing over-length sentences in the target skill file, outside the paragraph the task edited. The run never recorded that outcome, and the contradiction surfaced later as a blocking r1 review finding.

After: when a pinned read-only reporter exits 1 on pre-existing findings outside the edited spans, the author runs it over the branch-point bytes and the edited bytes, then records the outcome and the disposition in the Validation preamble. The mechanical gates keep their blocking clause unchanged.

## Outcome

The authoring flow records a known reporter failure at authoring time instead of stalling or hiding it.

- A pinned read-only reporter failing on pre-existing out-of-span bytes takes the recorded disposition arm.
- The mechanical gates' exit 1 still blocks round 1 unchanged.
- No machinery is added: the fix is one rule-text amendment.

Gate delta: one prose-only disposition arm added inside rule 29; it adds no refusal path, gate, validator, fence, protocol layer, or state field, and removes none; the rule's blocking clause stays byte-unchanged for the mechanical-gate class; priced by the witnessed authoring-time failure in the origin row (a pinned reporter skipped at authoring, its exit 1 surfacing as a blocking r1 finding instead of a recorded disposition).

Follow-up disposition rule: no follow-up leads are anticipated. A recurrence of the witnessed shape after this fix routes through the normal investigate flow as new evidence, never as a revival of this plan.

## Assumptions

- assume the arm lives inside rule 29 rather than splitting the rule into mechanical and reporter rules; basis: the witnessed defect is a missing disposition arm, not a wrong blocking clause, the split would renumber the rules file and churn every textual cross-reference, and the lean claim binds one rule-text amendment (decided in-session 2026-12-03 under the maintenance-selected arm's standing pre-authorization, simpler-design comparison recorded here).
- assume the target file stays under its skill-text byte cap with the amendment; basis: the file holds 43,826 bytes and the budget gate reads 0 blocking breaches before the edit.
- assume the whole-file sentence gate over the target file stays green; basis: measured 579 sentences, 0 over 25 words at the branch point (155985d6a).

Decision points requiring a grill: rule-29-arm-shape: resolved in-session 2026-12-03 under the maintenance-selected arm's standing pre-authorization, the disposition arm lives inside rule 29, receipt in Assumptions bullet 1

## Standing constraints

- The amendment touches only rule 29's text; rule 28's em-dash scan-mode paragraphs and every other numbered rule stay byte-unchanged.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the arm covers exactly the read-only-reporter class failing on pre-existing out-of-span findings; the mechanical gates' blocking clause is byte-unchanged.
- simplicity: one rule-text amendment, no machinery; `python3 scripts/skill_text_budget.py --check` exits 0.
- maintainability: the arm mirrors the scan-mode arm's shape in rule 28, so the two read as one family.

**Done when:**
- Rule 29 carries the read-only-reporter disposition arm: the run-and-record duty over branch-point and edited bytes, the three disposition elements (branch-point baseline, post-edit expectation, upstream reconciliation), and the extend-the-task alternative.
- `git diff` over the rules file shows an insertion contained in rule 29: rule 29 gains the arm and no other line of the file changes.
- `bash scripts/check-no-em-dash.sh file agents/skills/plans/validation-authoring-rules.md`, `bash scripts/scan-public-hygiene.sh`, `python3 scripts/skill_text_budget.py --check`, and `python3 scripts/check_sentence_length.py agents/skills/plans/validation-authoring-rules.md` all exit 0.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/validation-authoring-rules.md` (Task 1)

**Tests:**
- none; the plan adds no test or harness surface.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** the must-fix path is a documentation surface; the plan changes no production code.

**Out of scope; reject unless plan-related:**
- every other numbered rule in `agents/skills/plans/validation-authoring-rules.md`; reason: the standing constraint fixes the amendment to rule 29 only.
- `agents/skills/plans/plan-format.md` and the plans skill router; reason: the rule module is the single home and the router already loads it on demand.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-rule29-pinned-reporter-disposition-arm.md
python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-rule29-pinned-reporter-disposition-arm.md
bash scripts/check-no-em-dash.sh file agents/skills/plans/validation-authoring-rules.md docs/history/plans/2026-12-03-rule29-pinned-reporter-disposition-arm.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/plans/validation-authoring-rules.md
```

### Validation preamble

Outcomes recorded at authoring time, branch point 155985d6a (merge-base with main; HEAD's plan-only commit changes no target bytes), worktree plan/rule29-pinned-reporter-disposition-arm:

- `bash scripts/check-no-em-dash.sh file agents/skills/plans/validation-authoring-rules.md`: exit 0 at the branch point; re-run post-edit with the expectation of exit 0.
- `bash scripts/scan-public-hygiene.sh`: run at the pre-review sweep; expectation exit 0.
- `python3 scripts/skill_text_budget.py --check`: exit 0 at the branch point with 0 blocking breaches; re-run post-edit with the expectation of exit 0.
- `python3 scripts/check_sentence_length.py agents/skills/plans/validation-authoring-rules.md`: exit 0 at the branch point (579 sentences, 0 over 25 words); post-edit expectation: exit 0, no sentence over the cap added.
- `python3 scripts/plan_readiness.py --pre-round <plan>`: run before round 1 launches; outcome recorded beside this preamble at the sweep.

### Task 1: Amend rule 29 with the read-only-reporter disposition arm

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/validation-authoring-rules.md`

- [x] Insert the disposition-arm paragraph at the end of rule 29, directly after the line "Record in the plan's Validation preamble each pinned command's outcome and the pre-round outcome.", with this verbatim text, indented four spaces to match the file's rule-body idiom [class: IMPLEMENTATION_REQUIRED]:

```text
    A pinned read-only reporter is a check that prints findings and mutates nothing, such as the sentence-length check.
    Such a reporter can exit 1 on pre-existing findings outside the bytes this plan's tasks edit.
    That exit indicts the repository baseline, not the edit, so it does not block round 1 by itself.
    Run the reporter once over the branch-point bytes and once over the edited bytes at authoring.
    Record the outcome and the disposition in the Validation preamble.
    The disposition names the branch-point exit 1 as baseline, the post-edit expectation, and the reconciliation with any upstream pass demand.
    The alternative disposition extends the task so the whole-file gate genuinely passes.
    The mechanical gates keep their blocking clause unchanged; only the read-only-reporter class takes this arm.
```

- [x] Span probes after the edit: the phrase "read-only reporter is a check that prints findings" appears exactly once in the file, and `git diff` against the base over the rules file shows an insertion contained in rule 29 with no other line changed [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `python3 scripts/skill_text_budget.py --check` exits 0 with 0 blocking breaches, and `python3 scripts/check_sentence_length.py agents/skills/plans/validation-authoring-rules.md` exits 0 (no sentence over the 25-word cap added) [class: REPOSITORY_TEST]
- [x] Commit: `docs(plans): rule 29 read-only-reporter disposition arm` [class: IMPLEMENTATION_REQUIRED]
- [x] Land the task branch with `bash scripts/land_squash.sh land <task-branch> --test-cmd <the run's required test command> --base main` [class: IMPLEMENTATION_REQUIRED]
