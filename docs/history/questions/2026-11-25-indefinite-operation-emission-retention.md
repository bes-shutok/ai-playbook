---
asked: 2026-11-25
for:
  - docs/history/backlog/2026-11-25-rearm-discharge-create-emission-loop.md
  - docs/history/backlog/2026-11-25-quota-deferred-dispatch-no-retention-on-occupied-park-slot.md
  - docs/history/plans/2026-11-25-indefinite-operation-emission-retention-gaps.md
answer: "Continue maintenance until no tasks remain or the five-hour limit is reached, then schedule the next run after the limit; the operator approved the shared short state-write lock with go on."
---
# Question: Which maintenance changes should keep the loop working until its tasks are done or the five-hour limit arrives?

## Options

1. **Recommended:** Keep the requested queue-empty or five-hour behavior and make the carrier and deferred-work handoffs reliable; this needs focused changes to existing maintenance duties.
2. Keep the current one-turn behavior and rely on a later manual restart; this avoids changing maintenance rules but leaves work idle when a carrier or park fails.

## What happened

The 2026-11-25 operator direction requested maintenance continue until no tasks remain or the five-hour limit is reached, then schedule the next run after the limit. Two open backlog records describe concrete gaps: a decided re-arm emitted listings without a mutation, and a quota-deferred execution target was not retained because the park slot was occupied.

## Why it matters

Without a reliable handoff and durable retention, eligible work can stop while quota remains or after the quota window resets.

## What I tried

The cause check in `docs/history/prompts/plan/2026-11-25-indefinite-operation-emission-retention-gaps.md` traced both failures to missing fallthrough between a decision and its mutation or durable retention. The operator's later “go on” approves the short shared state-write lock proposed in this session, including its two-second acquisition limit. The lock protects the existing state file without adding a state field or park slot.

## Examples

- With the recommended option, a decided carrier mutation is emitted after its inputs are assembled, and an occupied park slot sends deferred work to the existing execution queue for later guarded selection.
- With the second option, a failed carrier emission or occupied park slot can leave selected work waiting for a later manual restart.

## Words used

- `docs/history/prompts/plan/2026-11-25-indefinite-operation-emission-retention-gaps.md`: the investigation entry that groups the two backlog origins.

- `re-arm`: restore the scheduled maintenance carrier.
- `quota-deferred`: selected work held until the quota window allows it.
- `execution queue`: the existing ordered scheduler-state field for planned execution work.
- `pending_dispatch`: the scheduler-state field for one parked dispatch intent.
