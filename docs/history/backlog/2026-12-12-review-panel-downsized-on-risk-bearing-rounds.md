---
worth: yes
reason: per-PR review rounds on a consumer, Redis-state and logging change ran with 4, 2 and 1 workers, and external reviewers then found bugs in the lenses that were left out
where: agents/skills/review-agents/review-panel-selection.md
added: 2026-12-12
seen: 6
level: mechanism
---

# Review rounds shrink below the recommended panel on risk-bearing diffs

## Observed versus expected

Observed: in one stacked run, the review-loop rounds on three PRs used 4 workers (design merged with docs), 2 workers, and 1 inline reviewer. External reviewers then raised a claim race after a failed set-if-absent, an `Error` escaping a cleanup path, a missing latency metric, and an undocumented log-context key. Each sits in a lens (concurrency, implementation, observability, documentation) that the small round did not run.

Expected: a diff that touches message consumers, shared state, failure handling, or log redaction gets the recommended five-worker panel in every round that can publish, whatever its size.

## Why it keeps happening

Symptom: thin rounds report clean, and external review finds what they skipped.

Mechanism: the panel-selection rules let the orchestrator pick fewer workers for a small diff or a follow-up round. Nothing ties the minimum panel to the risk surfaces the diff touches, so "small diff" wins over "risky surface".

Why this class recurs: worker count is chosen for cost at round start, and a missing lens leaves no finding to show it was missing.

## Candidate fix

Investigate a risk-surface floor in `review-panel-selection.md`. When the diff touches a consumer, shared state, a lock or claim, a fail-open path, or log redaction, the round runs the full panel. Otherwise it records which lens it dropped and why. Keep follow-up targeted rounds as they are, but require that the first round on each PR is full.

Source: generalized account of one stacked run and its external review. Not fixed now: needs a choice of risk-surface list. capture hygiene: scan-public-hygiene --files pass.
