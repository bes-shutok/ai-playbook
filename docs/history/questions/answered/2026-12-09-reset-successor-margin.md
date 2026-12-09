---
asked: 2026-12-09
for:
  - docs/history/backlog/2026-12-09-reset-successor-ten-minute-margin-conflicts-with-request.md
  - docs/history/plans/2026-12-10-runtime-scoped-reset-successors.md
answer: "First of all, \"agents/skills/maintenance/zcode-scheduling-primitives.md\" is for zcode by name; we should have a separate rule for each agent type. We might need to extract each agent's details from the generic instruction and name those accordingly. Otherwise, I agree with option 1, but maybe add one second just for safety."
---
# Question: Should the reset successor use the exact reset time without its ten-minute margin?

## Words used

- **Reset successor**: the one-time maintenance wake scheduled after the five-hour quota window resets.
- **Ten-minute margin**: the current delay added after the recorded quota reset time.
- **Verified reset time**: the timestamp returned by the active runtime's quota probe.
- **Reset timestamp field**: `reset_at_epoch`, the quota probe's reset-time value.
- **Scheduling rule file**: `agents/skills/maintenance/zcode-scheduling-primitives.md`, which defines the current margin.

## Options

Recommended: Use the verified reset time when the active scheduler's precision is confirmed.

Why: This meets the requested timing while keeping the wake anchored to the quota probe.

1. Remove the ten-minute margin for a runtime whose scheduler can verify a wake at or after the reset timestamp. This may waste a wake if provider or scheduler timing is less precise than the probe.
2. Keep the ten-minute margin. This preserves the current safety buffer but leaves ten minutes unused after each quota reset.
3. Set a smaller runtime-specific margin only after measuring its scheduling precision. This needs evidence and may still leave some idle time.

## What happened

The scheduling rule file sets the successor at the reset timestamp field plus ten minutes. The operator asks for a wake right after the five-hour limit. The Codex adapter has no verified timed-create operation, so Codex cannot arm it now.

## Why it matters

The default can leave useful quota idle after reset. Removing the margin without timing evidence can also trigger the successor before the provider has reset.

## What I tried

The cause pass found the ten-minute delay in the adopted successor rule. The rule itself disproves the claim that the quota wall requires that delay. The margin was adopted to avoid an early fire. Removing it changes that accepted safety rule. The request names the desired timing but does not accept the early-wake risk or define runtime scope. I have not changed the rule.

## Examples

- Option 1: a runtime with proven timestamp precision wakes at the verified reset time and probes quota again.
- Option 2: the successor wakes ten minutes after reset and retains the current buffer.
- Option 3: a runtime-specific measured margin shortens the wait without claiming exact timing.
