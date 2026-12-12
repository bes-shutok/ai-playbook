---
worth: yes
reason: a review-lens rule placed under a heading whose run condition does not cover it never fires, and nothing in the review panel or the tests checks rule placement
where: agents/skills/review-agents/ (lens files), review-panel-selection.md, scripts tests for the catalog
added: 2026-12-12
seen: 1
level: symptom
---
# A lens rule under the wrong phase heading has no run condition and no tag

## Observed versus expected

Observed: a new documentation-lens rule about prose clarity was first written under a phase-1 heading (missing documentation). Phase 1 runs only when code changes lack docs, so the rule would not fire on a comment-only diff, and it had no pattern tag. A reviewer caught it by reading the lens text. No test or checklist would have.

Expected: each lens rule sits under a heading whose run condition covers the cases the rule targets, and carries a pattern tag that findings can cite.

## Evidence

The 2026-12-12 catalog change needed one review round to move two rules from phase 1 to phase 2 and add the tags `documentation#prose-class-doc-unclear` and `documentation#prose-unsourced-third-party-claim`. This is one witness; the catalog edit pattern repeats in every lens change.

## Candidate repair

Add one line to the documentation lens or the plan-review checklist for catalog edits: name the phase and run condition of the new rule and its tag. Consider a small test that every rule line in a lens file lies under a heading and names a tag. Admission rules ask for a second witness before a new test; record this row as pressure until then.
