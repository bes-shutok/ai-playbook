# Backlog: review persisted write values at database precision boundaries

- **Filed:** 2026-10-05, consumer review follow-up
- **Status:** deferred (2026-10-06, operator adjudication: foreign-origin; the Java/PostgreSQL nanosecond-vs-microsecond precision mismatch in the consumer service belongs in the consumer repo's backlog, not here)
- **Workflow:** backlog
- **Priority:** high
- **Origin class:** consumer-feedback (company)
- **Consumer urgency:** consumer projects using code review need persistence-boundary checks; the skills-repo personal priority profile must not defer this as formal-hardening for the skills repo alone.
- **Class:** fence-class
- **Driving force:** reliability

## Problem

Reviewers need tests for boundary cases that a successful example can miss.

## Exact location

- `agents/skills/review-agents/testing.md`, persistence write witnesses and integration-test evidence.
- `agents/skills/review-agents/quality.md`, database boundary and response-value tracing.
- `agents/skills/review-agents/review-panel-selection.md`, targeted follow-up coverage for write paths backed by precision-limited scalar types.

## Suggested fix

For create and replacement flows that persist server-owned timestamps or other representation-limited values, require a witness that compares the API write response to a fresh persisted read. Drive the fixture with a value more precise than the database column and verify the chosen normalization policy at both the service and HTTP boundaries. Keep assertion tolerance only when the contract deliberately permits an unspecified difference.
