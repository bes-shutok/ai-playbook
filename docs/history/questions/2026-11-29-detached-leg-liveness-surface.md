---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-29-compacted-session-detached-leg-no-liveness-surface.md
answer: "Q2 -1"
---
# Question: Should a detached background worker stamp its work boundaries into the state entry, or stay poll-only?

## Options

1. **Approve the boundary-stamp duty (recommended).** A detached worker refreshes its state entry's progress mark under the existing write lock at each of its own work boundaries, so a resuming turn decides ownership from the state read alone; recommended because the witnessed resume spent four bounded filesystem polls discovering a live worker, and the stamp is one bounded write on a surface that already exists; the cost is a duty sentence on the dispatch ladder plus refresh churn on the entry, which needs this approval because the admission witness is inside this repository only.
2. **Stay poll-only.** Nothing changes; the corpus lesson and the bounded-observation discipline carry the cost, and every post-compaction resume of a run with a live detached worker re-runs the polling windows.
3. **Add a survey classifier.** The survey classifies nonterminal entries as worker-live or stalled from branch and record signals; the cost is a new read surface plus heuristics that can misclassify, built ahead of a second witnessed incident.

## What happened

- 2026-11-29: an authoring run converted to in-session dispatch recorded its state entry with a nonterminal outcome (created 2026-11-29T16:37:33Z). The owning session compacted. The run's detached review worker kept working through a review record, a fold commit, rider commits, a verification section on the shared verdict record, the landing (17:26:10Z), and the teardown.
- A resuming thread acting on the operator's directive could not tell worker-live from stalled from the state file alone; it polled the branch head and the review-record directory over four bounded windows, then held single-writer discipline until the worker finished. No double write occurred.
- The dispatch ladder surface carries six touching records in 60 days (scripts/cause_check.py seen), so the recurrence rule routed this decision here instead of into a plan.

## Why it matters

Every post-compaction resume of a run with a nonterminal in-session entry faces the same ambiguity. Without a liveness surface the resuming turn either polls (a time cost and a race window) or risks writing beside a live worker on the claim.

## What I tried

The cause pass: symptom, a resumed run cannot price its detached worker's liveness; mechanism, the in-session entry vocabulary marks run state only and no duty makes the worker stamp its boundaries; cause, the dispatch ladder's in-session leg carries no writer-liveness surface. Level: cause. Self-made: yes, the ladder and the state entry are this repository's own machinery, and the stamp reuses the existing state lock and entry. Delete option: removing the entry's progress fields would take the only run-state signal with it. The fix is a duty sentence on operative text, so it is machinery under the admission protocol, and its witness (an incident from another project, or an answered question) does not exist yet, which is why this question asks for the net-growth approval. Ask condition A1 holds: no lean option fixes the cause. Rejected alternatives: corpus knowledge only (the lesson is not operative text, and the next resuming turn has no guaranteed read path); a filesystem-polling detector in the survey (a new read surface and heuristics ahead of a second incident, option 3); keeping poll-only (every resume re-runs the observation cost, option 2).

## Examples

- Before: a resuming turn reads a progress entry, cannot price the worker, and spends four bounded polls watching the branch head and the record directory.
- Option 1 after: the same read shows a fresh boundary stamp (a progress mark with a wall-clock at-time), so ownership is decidable from the state read; a stale stamp still resolves through the poll discipline as the fallback.
- Option 2 after: unchanged; each resume re-runs the bounded observation windows.
- Option 3 after: the survey gains a liveness classifier; the entry stays unstamped and the classifier's errors are silent.

## Words used

- detached worker: a background worker of a session that keeps running after the interactive thread compacted or ended.
- boundary stamp: the worker's progress-mark refresh under the state write lock at each of its own work boundaries.
- poll-only: today's shape, where the resuming turn watches branch and record surfaces over a bounded window before writing.
- liveness surface: the state-side signal a resuming turn reads to decide ownership without polling.
- admission protocol: the repository guidelines rule that new machinery needs a witness from another project or an answered question before it lands.
- A1: the root-cause ask condition meaning no lean option fixes the cause, so the fix must add machinery or grow the harness.
