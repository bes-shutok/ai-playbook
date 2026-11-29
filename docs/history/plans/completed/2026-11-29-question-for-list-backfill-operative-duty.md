# Plan: the question-file for-list backfill duty line in the authoring flow

Backlog origin: docs/history/backlog/2026-11-29-question-for-list-backfill-operative-duty.md
Driving force: efficiency
Surface: agents/skills/plans/plan-quality-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-29-plans-authoring-backfill-duty-line.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-question-for-list-backfill-operative-duty-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (9c52fe8f5 pre-squash tip)

## Terms

- question file: a file under docs/history/questions/ that holds one operator question; its `for:` list names the plans and backlog rows it decides.
- backfill: adding a new plan's own path to the backing question file's `for:` list so the readiness gate's decision check matches.
- pre-round: the readiness shape check run before the first review-plan round.
- duty line: one operative instruction sentence added to skill text.

## Why

When a plan names an answered question file as its decision witness, the readiness gate refuses until the plan's own path sits in that file's `for:` list. The duty lives only in corpus lesson 528, which the authoring flow never reads, so four sessions paid the same stop and fixed it late.

## Gist & Examples

TLDR: the authoring flow's pre-review sweep gains the backfill duty line, so sessions stage the question-file listing before the first review round instead of at a refusal; the driving force is efficiency.

Before: an authoring session writes a plan whose Resolution names a question file; the first pre-round refuses with `needs-operator: <question file> does not list <plan> in its for: list`; the session restructures mid-run (four witnessed bites: 2026-11-24 twice, 2026-11-25, 2026-11-29).

After: the same session reads the duty beside the pre-review sweep, adds the plan path to the question file before the first round, and the pre-round passes first try.

## Outcome

An authoring session whose plan names a question file stages the backfill before the first review round.

- The wasted readiness run and the mid-run restructure stop.
- The duty no longer depends on corpus recall.

Gate delta: one duty sentence added to the pre-review sweep block (machinery per the admission protocol); priced by the operator's answered approval of the net growth, the four witnessed bites being the catch evidence, and the line carries its own review date; no other refusal, check, field, or gate changes.

## Assumptions

- assume the duty line lands in the Pre-review text-policy sweep block of agents/skills/plans/plan-quality-gate.md; basis: that block is the operative pre-review home every authoring session loads; the origin row's `where:` names agents/skills/plans/SKILL.md, and that placement is rewritten to the SOT-correct home because the router never restates module-level step duties
- assume the line lands operative, not warning-only; basis: the answered question's option 1 approves the net growth explicitly, and the four witnessed bites are the promotion evidence
- assume the line cites its witness and carries a review date in the same change; basis: the machinery admission protocol's citation and sunset duties, and the row's follow-up wording

Decision points requiring a grill: operator decision: option 1 add-the-line approved (question file docs/history/questions/2026-11-29-plans-authoring-backfill-duty-line.md answered verbatim "1" on 2026-11-29; affects Task 1 and the Assumptions above).

## Evaluation Criteria

**Quality dimensions:**
- correctness: a session following the sweep block stages the backfill before the first review round
- minimality: one duty sentence, no new section, no restatement of gate mechanics
- maintainability: the line cites its witness and review date, so the admission protocol's reader finds them

**Done when:**
- the sweep block carries the duty line with the witness citation and review date
- `python3 scripts/skill_text_budget.py --check` exits 0
- the em-dash gate and the public hygiene scan exit 0

**Ship when:**
- none (repository-only change)

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/plan-quality-gate.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront. A doc-closure task should include search/grep for stale references, not only pre-listed paths.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`; reason: the maintenance payload already loads the plans skill's sweep, so the one line covers dispatched runs without a payload edit
- `docs/maintenance/development_lessons.md`; reason: lesson 528 stays as the witness record; the operative home moves, the corpus line is not edited

## Validation Commands

```bash
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: Add the backfill duty line beside the pre-review sweep

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/plan-quality-gate.md`

Primary class anchors:
- `Pre-review text-policy sweep` in `agents/skills/plans/plan-quality-gate.md`

- [x] `Pre-review text-policy sweep` carries the backfill duty as one added line: given an authored plan whose decision names a question file, expects the session to add the new plan's path to that file's `for:` list before the first review round, the line citing the answered approval docs/history/questions/2026-11-29-plans-authoring-backfill-duty-line.md, the four witnessed bites recorded on corpus lesson 528, and the review date 2027-02-27 [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands above → expect exit 0 on all three [class: REPOSITORY_TEST]
- [x] Commit: `plan: carry the question-file backfill duty beside the pre-review sweep`
