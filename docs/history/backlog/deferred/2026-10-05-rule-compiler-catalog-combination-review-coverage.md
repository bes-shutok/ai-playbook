# Backlog: review rule compilers against finite catalog combinations

- **Filed:** 2026-10-05, consumer review follow-up
- **Status:** deferred (2026-10-06, operator adjudication: foreign-origin; the consumer's compiler and its catalog belong in the consumer repo's backlog, not here)
- **Workflow:** backlog
- **Priority:** high
- **Origin class:** consumer-feedback (company)
- **Consumer urgency:** consumer projects using code review need compiler-to-catalog semantic checks; the skills-repo personal priority profile must not defer this as formal-hardening for the skills repo alone.
- **Class:** fence-class
- **Driving force:** reliability

## Problem

Reviewers need tests for boundary cases that a successful example can miss.

## Exact location

- `agents/skills/review-agents/review-panel-selection.md`, catalog-enumeration trigger and follow-up worker duties.
- `agents/skills/review-agents/quality.md` and `agents/skills/review-agents/testing.md`, compiler and catalog evidence requirements.

## Suggested fix

Extend the catalog-enumeration review trigger to rule compilers that map caller-visible operations or values onto finite catalog keys. Require the review to enumerate each supported operation/value class and verify both sides: accepted caller input maps to a published key, and every generated complement or presence anchor is checked against the catalog and its normative existence rule. Add a reusable fixture recipe with both a valid published complement and an otherwise-valid catalog missing its required anchor.
