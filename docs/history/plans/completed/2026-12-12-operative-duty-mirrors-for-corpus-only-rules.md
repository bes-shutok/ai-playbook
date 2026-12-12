# Plan: Mirror Recurring Archive and Plan Rules at Their Action Sites

Backlog origins (scope of record):
- `docs/history/backlog/2026-12-09-archive-staging-git-mv-preedit-recurrence.md`
- `docs/history/backlog/2026-12-09-plan-readiness-unrendered-placeholder-gap.md`
Driving force: code-quality
Surface: agents/skills/execute-plan/archive-and-cleanup.md, agents/skills/plans/plan-quality-gate.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: `.ai-playbook/reviews/2026-12-12-plan-review-operative-duty-mirrors-for-corpus-only-rules-r*.md`
Execution budget: 2h total, largest task 1.5h
Executed: yes (ee25665b2)

## Terms

- Duty mirror: one operative sentence at the action site that restates a verified corpus rule.
- Unrendered placeholder: a template token left in a completed plan header field where the field expects a resolved value.

## Why

Two writer flows repeated failures whose preventive rules were recorded in the lessons corpus but absent where the actions occur.

## Gist & Examples

TLDR: Add two source-linked duty mirrors, code-quality through clearer action-time guidance.

Before, an archive rider could move a path before staging its edits and a plan could retain a template token in a completed header. After, the archive and plan procedures state their missing checks at the action site.

## Outcome

The two owning procedures expose source-backed discipline for the recurring writer flows.

- Archive riders stage edited paths before moving them.
- Plan authors resolve header placeholders before review or landing, while preserving field-defined syntax such as the review-series `r*` glob.

Gate delta: net machinery adds two operative duty sentences. No refusal class, hard gate, fence, protocol layer, schema field, dispatch pause, or blocking review step is added. Any unbalanced operative-text growth remains the existing `shrink:` review finding class.

## Assumptions

- The archive rider and plan-quality-gate pre-review sweep are the owning action sites for the two unclaimed origins; basis: their backlog rows and `agents/skills/plans/plan-quality-gate.md`'s pre-review sweep.
- The answered standing policy authorizes small priced net growth after its admission tests; basis: the named operator decision file, which records this plan path in its `for:` list.
- The source entry's `Seen 185` and `T2 no` values are superseded by re-derivation: Seen is 11 after excluding these two origins and this plan, and a duty sentence is machinery under the root-cause definition; basis: the exact `scripts/cause_check.py seen` command below and `agents/skills/root-cause/SKILL.md`.
- The plan-readiness origin names `scripts/plan_readiness.py`, while the authorized skill-level correction is placed in the plan quality procedure; T4 is yes and no script or validator change is proposed.
- The keep-cap origin is excluded because `docs/history/plans/2026-12-12-child-ledger-lifecycle-cleanup.md` already claims it and its active branch replaces the same state-file rule. This plan has no state-file task or origin claim; basis: the sibling plan's origin, task scope, and committed `state-file.md` diff.
- Admission witness: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`, which lists this plan in `for:` and authorizes small priced net growth after its admission tests.
- Expected catch frequency: six documented misses underpin the two reminders (five archive-stage-before-move witnesses and one plan-header placeholder). The reminders should catch the matching issue the next time either affected procedure reaches its action.
- False-positive cost: one concise source-linked action-time check in each of two procedures; no dispatch pause or refusal is introduced.
- Review date: 2027-03-12.
Decision points requiring a grill: none remain.

## Standing constraints

- Keep each mirror to one sentence and cite its corpus lesson or originating evidence row. Do not add a gate, validator, receipt, seal, pin, or ledger.
- Keep any skill file under its blocking byte cap; if a change would exceed its cap, delete equivalent bytes in that same file. Report any operative-text growth without a paired deletion through the existing `shrink:` finding class.
- Verify exact lesson numbers and the field's accepted syntax from the source before wording each sentence.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each sentence states the source rule at its owning action site.
- Simplicity: each sentence adds no machinery beyond the priced duty addition.
- Maintainability: the source reference is accurate and no duplicate rule is introduced elsewhere.

**Done when:** both source-linked duty sentences are present, and the root-cause, skill-text budget, changed-file hygiene, and em-dash checks pass.

**Ship when:** none.

## Review Scope

**Explicit must-fix:**

**Production code:**
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 1)
- `agents/skills/plans/plan-quality-gate.md` (Task 1)

**Tests:** none; this plan changes documentation only.

**Plan-related extension:** accept changes causally required to keep these two procedures accurate and internally consistent. Treat unrelated edits as out of scope.

**Out of scope; reject unless plan-related:**
- `scripts/plan_readiness.py`; the source evidence supports an operative-text reminder, and the machinery admission bar does not support a new validator.
- `agents/skills/review-agents/simplification.md`; the existing `shrink:` finding class already covers unbalanced operative-text growth.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/cause_check.py seen --repo . --until 2026-12-12 --exclude docs/history/backlog/2026-12-09-archive-staging-git-mv-preedit-recurrence.md --exclude docs/history/backlog/2026-12-09-plan-readiness-unrendered-placeholder-gap.md --exclude docs/history/plans/2026-12-12-operative-duty-mirrors-for-corpus-only-rules.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/plans/plan-quality-gate.md
```

### Task 1: Add the two action-site reminders

Context surface: Terms, this task, and Standing constraints.

Files:
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/plans/plan-quality-gate.md`

- [x] In the archive rider procedure, add one sentence requiring the edited path to be staged before `git mv`, citing lesson `#432`; verify the citation and placement against the corpus and the existing archive sequence.
- [x] In the plan pre-review text-policy sweep, add one sentence requiring completed header fields to be checked for unresolved template tokens, naming the allowed field-defined review-series glob syntax and citing the placeholder origin row.
- [x] Preserve the existing `shrink:` finding class for operative-text growth without a paired deletion; add no panel duty.
- [x] Run the validation commands and inspect their outcome for each changed file.
- [x] Commit: `docs: mirror recurring rules at action sites`

## Disposition

Executed as written, with two wording changes found by review and recorded here. The check sentence in `agents/skills/plans/plan-quality-gate.md` sits after the exit-code gate line, so "all three checks" still counts only the commands, and the step's closing line now reads "existing scripts and one header read". The sentence asks authors to replace a literal `YYYY-MM-DD` with its concrete date (`agents/skills/plans/plan-format.md` tolerates the placeholder but prefers the date) and keeps only the `r*` series glob as field-defined syntax. A first fix during Task 1 had also exempted the date prefix; round 1 found that this contradicted the plan format note and the origin row, and it was reverted.

Two rounds of the Phase 3 panel ran. Round 1 (correctness-completeness, contract-docs, design-simplicity): 4 findings, 1 blocking fixed, 1 Low fixed, 2 Low dropped (the origin row citation follows existing convention and the plan requires it; the unpaired growth is priced in the Gate delta). Round 2 (blind correctness-completeness, contract-docs): no blocking finding, 3 Low (2 fixed, 1 duplicate dropped). The final prose-only fix after round 2 was validated by the plan's validation commands but was not re-reviewed by a panel, because round 2 had no blocking finding. Review records: `.ai-playbook/reviews/2026-12-13-operative-duty-mirrors-for-corpus-only-rules-code-review-r1.md` and `...-r2.md`.

The parent applied the review fixes inline instead of launching a `receiving-review` worker (three-line prose edits).

## Disposition of question file

Resolution: operator. Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy that authorizes small priced net growth after the admission tests; the file stays in `answered/` as a standing approval and this plan is removed from its `for:` list). Deciding commit: the archive commit of this plan.

