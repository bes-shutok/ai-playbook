---
asked: 2026-11-28
for:
  - docs/history/backlog/2026-11-28-maintenance-primary-reset-handoff-gap.md
  - docs/history/plans/2026-11-29-reset-wake-one-time-fallback.md
answer: "Existing scheduler + one-time wake fallback (Recommended)"
---

# Question: How should maintenance resume after the quota reset when the current session cannot schedule a run?

## Options

1. Use a verified existing scheduler when available and authorize a small one-time wake fallback when it cannot cover the reset, because that closes the gap without restoring the old subsystem.
2. Use only schedulers already available to the current session and leave uncovered work for the next routine turn, which keeps the code small but allows a longer wait.
3. Restore the old same-session wake subsystem, which gives the original session a dedicated wake but brings back its repair and bookkeeping code.

## What happened

At 18:41 UTC on 2026-11-28, the Codex maintenance run had 13 minutes left before its reported 18:54:21 UTC reset. No comparable authoring job fit and the run deferred. It left the existing dispatch and re-arm fields empty. Its next recurring turn was 20:15 UTC, 80 minutes and 39 seconds after reset. The operator had to say resume in between. The probe reported continue, so this is a near-reset handoff witness rather than a hard-wall witness.

The primary wall rule in docs/maintenance/operator-directives.md already requires handoff at reset. Commit e7abdec40 deleted the old Codex timing code and changed agents/skills/maintenance/codex.md to wait for a recurring turn. The shared scheduling text still mentions a Codex wake. The task index later showed an existing ZCode author run armed at 22:03 UTC for a 22:02:44 UTC reset, but the Codex session had no matching creation tool. The installed Codex queue command can address a session. Its help exposes immediate queue delivery, with an optional resume, and no timed arm.

## Why it matters

A normal recurring run can be healthy yet fire much later than the reset. The operator has already chosen continuous work and prompt resume. The open decision is how to fulfill that timing when the current runtime cannot create a verified scheduled run.

## What I tried

Seen is 7 across the shared scheduling surface and Codex adapter, excluding the new backlog item. The cause is the loss of a timed delivery owner, compounded by conflicting instructions. The earlier Codex reset-wake plan built a local timer, queue delivery receipt and recovery state. The simplification removed that code, while the later carrier conservation plan addressed child continuation and silent execution-strand recovery under existing carriers.

Competing causes: a full quota wall did not explain the 18:41 stop because the Codex probe still said continue. A failed recurring scheduler did not explain the gap because the task index confirmed it fired at 20:15. Waiting for routine cadence is not a fix for prompt reset coverage. Deleting the stale Codex claim resolves the contradictory text but leaves timed delivery absent. Reusing current scheduled delivery can handle the capable runtime, as shown by the 22:03 listing. The inspected Codex tools did not show a timer or a supported cross-runtime create route. The uncovered case therefore reaches ask condition A1 because a guaranteed fallback adds back a scheduling duty. Keep any new fallback limited to one verified wake, existing park records, and ordinary guard rechecks.

## Examples

- Option 1: when a compatible run is already armed for the first safe slot, reuse it. If no capable scheduler covers the reset, a small verified fallback wakes the retained work once.
- Option 2: the same compatible run is reused when available. If the next routine turn is eighty minutes later, the work stays parked until then.
- Option 3: a stopped Codex run arms its own local timer and resumes the same session, with the former receipt and recovery machinery returned.

## Words used

- Primary quota: the runtime's five-hour usage allowance and reported reset time.
- Near-reset deferral: the allowance permits work, but a safe available unit does not fit before reset.
- Wake: a one-time scheduled handoff that makes a later session recheck and resume work.
- Task index: the scheduler's read-only source for scheduled and completed runs.
- Seen: the count of recent backlog and plan records that name the same surface.
- A1: the root-cause ask condition for a change that needs more machinery to close the gap.
- Codex and ZCode: separate assistant runtimes whose scheduler tools and quota evidence can differ.
