---
worth: yes
reason: execute-plan Step 3.3 requires an address worker for any blocking finding, so a three-line prose fix was applied inline by the parent and recorded as a deviation; a rule that is always bent trains the parent to bend it
where: agents/skills/execute-plan/phase-3-review.md Step 3.3 and the graded Phase 3 exit
added: 2026-12-13
seen: 1
level: symptom
plan: docs/history/plans/2026-12-13-execute-plan-review-loop-context-and-inline-fix.md
---
# Step 3.3 has no sanctioned inline path for a small in-diff fix, and no re-review rule for it

## Observed versus expected

Observed: a round-1 blocking Medium and a Low, both small prose edits in the diff, were fixed inline instead of by an address worker. A round-2 prose fix then landed with no panel re-review because round 2 had no blocking finding. Both were recorded as deviations in the plan Disposition.

Expected: the skill names what a parent may fix inline (size, kind, path) and what re-review that fix needs, so the choice is a rule and not a deviation.

## Evidence

Step 3.3 says "launch one address-review worker" with no exception. Step 1.2b has an in-diff carve-out and the graded exit has a comment-only re-bind; neither covers a prose edit to skill text after a blocking finding.

## Why it keeps happening

Workers cost a round trip that a three-line edit does not justify, and the rule gives no cheaper lawful path. One witness.

## Candidate repair

Add an arm to Step 3.3: a parent may apply a fix inline when it touches only text the diff added, stays under a stated line bound, and is followed by a focused re-review of those lines by the owning lens. Otherwise keep the worker. Check `review-reconciliation` first for overlap.
