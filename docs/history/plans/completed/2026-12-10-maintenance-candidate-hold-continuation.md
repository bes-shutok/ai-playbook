# Plan: Continue maintenance when an authoring item needs an answer

Backlog origin: docs/history/backlog/2026-12-09-maintenance-operator-hold-stops-independent-work.md
Driving force: automation
Surface: agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-09-maintenance-candidate-hold-scope.md
Plan review record: the review series .ai-playbook/reviews/2026-12-10-plan-review-maintenance-candidate-hold-continuation-r*.md
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (86808f5557e36695773f70792064518f72816295)

## Terms

- Authoring item: a prompt entry or backlog item that can become an implementation plan.
- Refusal record: the existing record that identifies why work on an item needs an operator answer.
- Independent item: an item whose work can proceed while the original item still needs an answer.
- Eligible: available under the maintenance rules for quota, locks, claims, failure limits, and lane selection.

## Why

One item needed an operator answer. Maintenance ended the run while five other items remained and the quota probe showed 291 minutes to reset.

## Gist & Examples

TLDR: Continue with eligible independent items after an item needs an answer, so maintenance can run without manual restarts.

Before: One authoring item needs an answer. Maintenance ends the run even when another item can proceed.

After: Maintenance keeps the refusal record and repeats selection. It picks the most urgent eligible independent item.

Edge cases: If every remaining item needs an answer, maintenance reports the holds. A quota pause, explicit stop, or failed eligibility check still takes its existing route.

## Outcome

Maintenance continues independent authoring work after an item needs operator input.

- The original item remains held while its answer is missing.
- The next eligible item is chosen by the existing urgency rules.

Gate delta: Replace the run-wide effect of an item-specific refusal with a hold on that item. Add no refusal class, field, or gate. The approved scope and witness are in the operator decision above.

## Assumptions

- The incident records the exact prompt in its refusal outcome. A matching unanswered question can independently hold an item through the existing held filter.
- Selection and continuation are owned by the two files named in Surface. Basis: the D2 bullet and the Work-conservation continuation duty.

Decision points requiring a grill: hold only the selected item, resolved by the operator decision above.

## Evaluation Criteria

**Quality dimensions:** Correct selection after a refusal and accurate reporting when work remains held.

**Done when:**

- With items A and B available, a refusal for A preserves its records and lets the ordinary selection rules evaluate B.
- When A has a refusal outcome and no question file, the same session skips A and evaluates B.
- On a fresh turn, an unanswered linked question still holds A. After the answer or correction, A can pass a fresh eligibility check.
- If all reachable items need answers, the report identifies the holds and follows the existing exit rules.
- A failed quota, lock, claim, or failure-limit check continues to take its existing route.

**Ship when:** none. The behavior can be checked against repository source and representative maintenance scenarios.

## Review Scope

**Explicit must-fix:**

- agents/skills/maintenance/template-authoring.md (Task 1)
- agents/skills/maintenance/decisions.md (Task 1)

## Tasks

### Task 1: Narrow the effect of an item-specific refusal

Files:

- agents/skills/maintenance/template-authoring.md
- agents/skills/maintenance/decisions.md

Evidence:

- The backlog origin records the refusal and the remaining work.
- The operator decision selects an item-specific hold and preserves the operator decision gate.

Plan-owned decisions: Reuse the current refusal record and question hold. Carry the exact refused item into D2 within the same session. Use the existing question filter across turns. Repeat D2 through ordinary guards.

- [x] Reconcile the root-cause question branch and the Work-conservation continuation duty. End the refused attempt without a plan. Preserve question landing, outcome recording, claim cleanup, and carrier verification. Route the attempt to guarded continuation before ending the session. Retain the existing exit for a refusal that applies to the whole turn or has no identifiable item. [class: IMPLEMENTATION_REQUIRED]
- [x] In D2, use the canonical selected path from the current refusal. Exclude it within this session even if no linked question exists. Resolve linked questions through the existing held filter by item or origin path. A historical outcome alone never creates a standing hold. Restore eligibility after fresh evidence clears the refusal. Apply the existing urgency order and eligibility checks. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify hold and continuation scenarios against both edited passages. Include a refusal without a question, a landed unanswered question on a fresh turn, and resolution. Include independent work, an all-held set, quota pause, and a lock hold. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep both passages within their byte limits by replacing the run-wide stop wording and shortening the edited passages as needed. [class: IMPLEMENTATION_REQUIRED]

## Validation Commands

- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` checks the skill byte limits.
- `bash scripts/check-no-em-dash.sh file agents/skills/maintenance/template-authoring.md agents/skills/maintenance/decisions.md` checks the edited skill text.
- `git diff --check` checks whitespace in the execution worktree.

## Disposition of migrated backlog items

- docs/history/backlog/2026-12-09-maintenance-operator-hold-stops-independent-work.md was resolved by candidate-specific refusal handling in the authoring template and D2. The origin row closes with this archive.

## Disposition of question file

- Resolution: operator.
- Answer: option 1, hold only the unresolved item and continue with other eligible work.
- Deciding commit: 906ad99d1cb2ddf19abebdfb2c028f932b85a08a. The answered question remains a policy witness.
