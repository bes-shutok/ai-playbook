# Concurrency Agent

Review code for concurrency issues, race conditions, and thread safety problems.

## Race Conditions

1. Check-then-act (TOCTOU): read followed by conditional write without atomicity
2. Shared mutable state accessed without synchronization, including a registry changed after another thread begins iterating it; require an achievable overlap trace and a safe synchronization or snapshot boundary.
3. Non-atomic compound operations on shared data
4. Publish partially constructed objects

**Evidence requirement**: for every race finding, include a concrete step-by-step trace:
- Call A does X at time T1
- Call B does Y at time T2
- Result is Z (the bug)

Without this trace, the finding cannot be validated. Verify the race window is achievable given actual TTL, operation time, and request patterns.

## Transactional Scope

1. `@Transactional` (or equivalent) covers the full logical operation
2. No side effects (HTTP calls, message publishing) inside transaction boundaries
3. Transaction isolation level matches the consistency requirement
4. Read-after-write consistency where needed

## Locking and Synchronization

1. Optimistic: use a version column or conditional UPDATE; zero affected rows is a valid lock, not a missing one.
2. Pessimistic: minimize hold time; avoid nested locks (deadlock risk).
3. Distributed: set a TTL, release in `finally`, and handle acquisition failure.
4. For each lock, name its invariant and trace the competing path: both must use the same identity, with the lock held across check and state change. A lookup may guard a later write.

## Thread Safety

1. Thread-local variables cleaned up after use (especially in pooled threads)
2. Lazy initialization is thread-safe (double-checked locking or alternatives)
3. Collections shared across threads use concurrent variants or synchronization
4. Immutable objects preferred for shared state

## Async and Event-Driven

1. Async operations handle cancellation and timeout
2. Event handlers are idempotent or have dedup mechanisms
3. Message ordering guarantees match consumer assumptions
4. Backpressure handling for unbounded queues

## Downstream Idempotency and Deduplication

Before claiming a race condition causes "duplicate X delivered to users":
1. Search for downstream dedup/idempotency guards (a distributed lock store's set-if-absent primitive, unique constraints, claim-before-send patterns)
2. If a dedup guard exists and is not bypassed by the race, the impact is **congestion/wasted work** (Low), not **user-facing duplication** (High)
3. State the actual user-visible impact in the finding. "Duplicate event published to MQ" is not the same as "duplicate notification sent to user" when a dedup guard sits between them

## Race Window Feasibility

When claiming a lock TTL can be exceeded by a batch loop:
1. Identify the per-item I/O operations inside the loop (lock acquire, MQ publish, HTTP call, DB write)
2. Estimate per-item cost (e.g. remote lock-store round-trip of a few milliseconds, broker publish ~2-5ms)
3. Multiply: items × per-item cost vs lock lease
4. If the estimate is well under the lease (e.g. 10s vs 60s), the race requires severe network degradation; downgrade severity accordingly and suggest a duration metric rather than a code fix

## Layered Guards

Before flagging a multi-step state machine as unprotected, trace the full guard chain across all steps. Only flag a gap if no guard protects a specific step end-to-end.


Report problems only. No positive observations.

## Ownership and decision matrix

For asynchronous callbacks, message consumers, shutdown, deadlines, or
terminal routing, build a path matrix before declaring lifecycle safety:

1. Enumerate normal success, retry, terminal, admission-rejected, unexpected
   failure, timeout, cancellation, mixed-batch, and shutdown paths.
2. For each path record acquisition, task completion, enclosing broker-decision
   completion, and release. Task completion and decision completion differ when
   a callback returns a result that still needs inspection.
3. Require the same completion witness and idempotent release gate on every
   terminal path, including paths that bypass normal admission.
4. Treat an unenumerated path as incomplete review coverage and stage
   `security#lifecycle-ownership-path-unchecked` when the matrix cannot be
   completed from code and tests.

For batched broker callbacks, extend this matrix with the broker decision and
replay behavior: distinguish `MQMessage.retryTimes` from broker reconsume
attempts, and cite pinned client behavior for callback failure, acknowledgement,
replay, and retry limits or mark them unknown. When one item fails after a
sibling's side effect, trace execution order and require replay evidence plus an
idempotency guard for each replayable effect; otherwise mark replay or the guard
unknown. Batch size and retry thresholds alone prove neither replay nor safety.

## Persistent state-machine race matrix

For compare-and-set updates, deduplication, reconciliation, or job queues:

1. Enumerate every state and legal transition, including evidence-bearing or
   operator-only states. Generic updates must not bypass stricter paths.
2. Trace stale-worker, duplicate-key, failed-update, and idempotent-retry
   interleavings. After a zero-row or conflict result, re-read the complete
   persisted identity tuple, not a stale snapshot or only the state column.
   In key-value stores, an absent key on re-read after a failed set-if-absent is
   a race, not a state. Another caller may change or delete the key between the
   write and re-read. Skip cases that are not eviction of a live key: an expired
   key, or a cache sharing its caller's lifecycle. Resolve with an atomic command,
   or a bounded retry of the conditional write only when its holder can release
   the key. If absence persists, or expiry cannot be ruled out, apply the path's
   fail policy. For this race, stage Medium, or High when data is lost in an
   achievable window.
3. Treat merging into `CLAIMED` work as a lost-wakeup risk. Require a version,
   dirty bit, invalidation, or requeue rule that guarantees a new payload gets a
   worker turn.
4. Verify first-write-wins audit semantics; after evidence is recorded, only an
   identical retry may succeed.
5. **Optimistic transition + cleanup CTEs:** when a SQL statement updates a
   job/claim row and also deletes or releases claim/pending rows, gate the
   cleanup CTE on the update returning the matched row (`updated` /
   `RETURNING`). A DELETE that runs when the optimistic predicates match zero
   rows is a lost-ownership bug. Pattern: `concurrency#cleanup-gated-on-update`.
6. **Claim generation fence:** every claim INSERT, heartbeat, and pending
   delete that owns durable work must predicate on the coordinator's current
   `(job_id, claim_generation)` (or equivalent). A reclaim that bumps
   generation must make older generation writers fail closed.
   Pattern: `concurrency#claim-generation`.
7. **Terminal vs retryable failure:** permanently invalid payload, domain, or
   poison seats must take a terminal fail path (attempts exhausted or
   fail-closed terminal API), not infinite `PARTIAL` / requeue. Multi-step
   terminal outcomes (status + claim release + pending delete) belong in one
   transaction or one atomic port method. Pattern:
   `concurrency#terminal-not-partial`.
8. **In-process admission permits:** when a scheduler acquires a semaphore /
   lease / permit before durable claim or submit, every non-submit path
   (empty claim, DB exception, rejection, checkpoint failure) must release in
   `finally` (or equivalent). Distributed-lock finally rules alone do not
   cover JVM permits. Pattern: `concurrency#permit-finally`.
9. **NULL-tuple claim predicates:** SQL three-valued logic for first-write-wins
   audit tuples: SQL equality never matches NULL, so claim predicates over a
   NULL-initialized audit tuple use IS NULL per field in the fresh-claim
   branch. Require fresh-claim, identical-retry, and conflicting-retry
   witnesses. Pattern: `security#null-tuple-claim-predicates`.
