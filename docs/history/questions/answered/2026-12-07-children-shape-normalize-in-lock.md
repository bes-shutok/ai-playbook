---
asked: 2026-12-07
for:
  - docs/history/backlog/2026-12-07-children-writer-shape-drift-recurred-post-remedy.md
answer: "Normalize in the lock (Recommended)"
---
# Question: should the scheduler state lock normalize child entries to the required fifteen keys?

## Words used

- Normalize: the write lock fills absent required child-entry keys with the schema defaults before the atomic replace. Every sanctioned writer then emits complete entries.
- Choke point: the scheduler_state_write_lock context manager. Every sanctioned writer mutates state through it. The lock users are named in the origin row.

## Situation

- The drift class has two landed remedies. Append-site key enumeration executed 39a3c0b04 on 2026-12-06, then the contract consolidation 1a7a5bfad at 13:40:27Z today. At 16:40:58Z a live session appended children[19] missing requested_at, quota_status, and resume_count. The strict verifier flagged those three at 16:53:03Z under the closed tracking row's class token.
- The foreign-claim fence bars repairing another session's entry. The malformed record is therefore permanent. No consumer hard-indexes the missing fields, so nothing breaks today. Every later verify leg still reports a fail the loop cannot act on.
- The well-shaped fix normalizes inside the existing lock, the one choke point every writer already uses. It adds a defaulting step to existing machinery. The admission protocol needs an operator answer for that net growth. No cross-project incident exists, and in-repo incidents never qualify alone.

## Options

Recommended: Option 1.

Why: the lock is the one choke point every sanctioned writer already uses, so defaulting there heals stale-copy writers without a new surface.

1. **Normalize in the lock (recommended)**: scripts/scheduler_state_lock.py fills absent required child-entry keys with schema defaults inside the write lock. Tests go in scripts/test_scheduler_state_lock.py. Mid-flight stale-copy sessions heal at write time. Net harness lines are positive, so the plan carries this answer as its admission witness.
2. **Documented residual only**: state-file.md gains a residual note. Writers repair their own entries at later writes. No new machinery. The class has outlived two documentation remedies, so recurrence stays expected.
3. **Fail-closed verify**: the verify leg blocks the turn on shape drift. Rejected in the origin row. A new blocker over a defect no consumer trips on.

## What happened

- At 16:40:58Z children[19] landed missing three required keys. The 16:53:03Z verify note flagged them and recorded report-only action.
- The two landed remedies did not hold. Drift recurred the same day the consolidation landed.

## Why it matters

- The loop cannot act on a verify fail that has no disposition. The state ledger carries the malformed record permanently.
- Autonomous operation depends on a coordination ledger whose entries mean what the contract says.

## What I tried

- Append-site key enumeration landed with 39a3c0b04. Drift recurred the same day the consolidation landed.
- The strict verifier already detects the drift. Its report-only action has no sanctioned disposition under the foreign-claim fence.

## Examples

- children[19] written 16:40:58Z missing requested_at, quota_status, and resume_count. Flagged by the 16:53:03Z scheduler-state-verify note.
- The 2026-12-06 completed plan's own example. A writer that never opens state-file.md improvises the shape and omits outcome_checked_at and outcome_reason.
