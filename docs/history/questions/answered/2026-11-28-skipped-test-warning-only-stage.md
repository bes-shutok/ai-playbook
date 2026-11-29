---
asked: 2026-11-28
for:
  - docs/history/backlog/2026-11-06-execute-plan-skipped-tests-pass-as-validation-evidence.md
  - docs/history/plans/2026-11-29-skipped-test-warning-only-validation-evidence.md
answer: "Yes, stage warning-only reporting now; leave the hard block for a later, witnessed promotion."
---
# Question: Should the shared workflows report skipped tests as a warning before any blocking rule is considered?

## Options

1. **Add warning-only reporting now (recommended).** Report skipped-test totals and compare them with the prior boundary or a documented baseline, then wait for a real warning to catch a consumer regression before proposing a block; this exposes the gap without halting valid runs.
2. Leave the shared workflows unchanged and keep the backlog item queued; this avoids an immediate behavior change but preserves the false-green risk.

## What happened

A consumer project's standard suite completed successfully while hundreds of container-backed tests were skipped because its container service was unavailable. Earlier work in that same run had executed the same suite with no skips. The operator found the difference by comparing per-module reports manually. The source record is docs/history/backlog/2026-11-06-execute-plan-skipped-tests-pass-as-validation-evidence.md.

## Why it matters

A successful exit can hide missing test coverage, so a commit may proceed without the integration checks the project expected.

## What I tried

The cause check counted 11 recent records naming the execute-plan validation surface, above the recurrence threshold; most concern other validation behaviors. The run produced skipped-test totals, so missing runner output is not the cause. The shared instructions ask for a test count but do not require skipped totals or a comparison. Reporting only the exit result would leave the false-green gap. A blocking comparison would add a new check before it has caught a real run; the user approved warning-only reporting now, with blocking left for a later witnessed promotion.

## Examples

- Option 1, before: the suite exits successfully and the workflow records that result. After: the report includes per-module skipped totals and a baseline comparison; an increase emits a warning, while the boundary remains non-blocking.
- Option 2, before and after: the suite exits successfully with skipped tests and the workflow records only the existing result; the missed coverage risk remains.

## Words used

- warning-only: reports a concern but does not block success.
- baseline: the expected skipped-test count used for comparison.
- consumer: a project that uses these shared workflows.
- false-green: a successful result that hides a missing check.
- cause check: the review of why the workflow allowed the observed result.
- witnessed promotion: a later decision to make a warning block only after a real run proves the warning catches the problem.
