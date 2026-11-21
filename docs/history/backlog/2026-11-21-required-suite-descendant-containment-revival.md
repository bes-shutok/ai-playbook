# Backlog: revive or finally close the required-suite pre-reparented-grandchild containment gap

- **Filed:** 2026-11-21, operator direction in the covered-backlogs review session over the required-test-suite residual notes ("create backlogs and investigate")
- **Status:** covered-pending-execution (docs/history/plans/2026-11-21-required-suite-descendant-containment-revival.md)
- **Workflow:** backlog
- **Priority:** medium
- **Class:** fix-class (process-containment mechanism decision, machinery-admission-gated)
- **Origin class:** investigation follow-up routed to the operator (the covering plan's Task 2 filed no row out of its file scope; this row is that routing)
- **Cluster:** docs/history/backlog/2026-11-09-required-test-suite-five-minute-residual.md (the covered origin residual whose follow-up questions this row inherits; context, not an open sibling)

## Problem

The required-suite runner's two descendant-attribution paths share one blind spot: both walk the live parent chain at snapshot time, so a grandchild launched in its own session whose intermediate parent exits before the snapshot reparents to `ppid 1` and is invisible to both. The executed covering plan's Task 2 reproduced the shape four ways (normal completion, direct worker-side probe, mid-run cancellation, external worker SIGKILL), scored seven candidate mechanisms against pre-registered close-gap criteria, and landed no code: on the success path the leak is silent (runner exit 0, `status: passed`, no cleanup error), and on the cancellation and SIGKILL paths the run fails visibly but the grandchild still leaks. Durable evidence: docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md (transcripts, candidate table, decision, supported boundary).

Why the plan execution did not fix it: the only deterministic portable candidate, launch-time registration (each shard registers spawned descendants' pid/pgid at spawn; cleanup extends the kill set from registrations), requires a spawn-interception wrapper inside shard execution and an unfreeze of the runner paths the covering plan froze. The task record routed revival as an operator decision and filed no row because the row was outside the task's file scope; this row is the operator-directed routing of that pending decision.

## Suggested direction

One authoring pass that decides the boundary's final state under the machinery admission protocol: either (a) design launch-time registration as a witnessed proposal - kill set extending only from spawn-time registrations, CI-representable primitives, no persistent tool wrapper, the runner's two write-to-wake invariants and the decomposition assessment's coordination core preserved, with the scoped path unfreeze named in the plan - or (b) record the supported child-lifecycle boundary as final, with the admission fields showing the mechanism's cost outweighs the witnessed catch rate. No runner, gate, or wrapper change lands outside that decision.

## Machinery admission (pre-registered for the candidate mechanism)

- Concrete incident: the four-transcript silent leak, runner exit 0 with a live ppid-1 grandchild (docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md, transcripts 1-4).
- Expected catch frequency: rare - requires a suite spawning a setsid descendant whose intermediate exits before the cleanup snapshot; the witnessed corpus shows the shape only in synthetic fixtures so far.
- False-positive cost: bounded if and only if the kill set extends solely from spawn-time registrations; any heuristic matching unattributed ppid-1 processes is rejected on this field.
- Sunset/review: 2027-02-21, the next scheduled machinery review batch.

## Dedup probe

Searched open rows and both rolling logs for descendant, containment, reparented, and process group: the containment hits are the closeout-migrate error-containment family (unrelated surface), the origin residual row is covered (not open), and the covering plan's Task 2 record filed no entry. No open row or log entry owns this gap.
