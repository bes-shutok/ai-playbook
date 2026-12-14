---
asked: 2026-12-14
for: []
answer: "1"
---

# Question: Should I fix the concurrent run risk or accept it?

## Words used

- `session-rem`: the skill that reads and distills saved agent session records.
- Shared-output lock: a mechanism that lets only one run write the same output root at a time.
- Warning-only: the first release of new machinery, which reports a match but does not stop work.
- True catch: a verified case where the new check detects the failure it was designed to catch.
- Full review round: a fresh review by all five review workers against the complete branch diff.
- `seen:`: the cause-check count of plans and backlog items that name the same source path.
- Current plan: `docs/history/plans/2026-12-14-session-rem-since-last-run.md`.
- Risk record: `.ai-playbook/reviews/2026-12-14-review-reconciliation-session-rem-since-last-run.md`.

## Options

Recommended: Option 1, approve the staged shared-output lock.
Why: The review confirmed that overlapping runs can erase saved records while another run marks the window covered.

1. Approve a shared-output lock and two more full review rounds. Cost: the plan stays open. The lock first lands warning-only. A true catch must be verified before promotion.
2. Accept the concurrency risk and close the plan. Cost: overlapping runs can remove digest files as the watermark advances. Later distillation can skip missing records.

## What happened

On 2026-12-14, the risk review confirmed a shared-output race. Two normal runs can read the same watermark and write one day folder. One run can remove files created by the other. The surviving run can still advance the watermark. See `.ai-playbook/reviews/2026-12-14-session-rem-since-last-run-code-review-r7.md`.

## Why it matters

The watermark can say a window is covered even when its digest or records file is missing. Later runs start after that window, and monthly distillation skips the incomplete folder.

## What I tried

The cause check reports `seen: 16` for the reader script. Shared temporary and rollback names can collide because no run owns the full read, write, and watermark sequence.

A unique temporary file does not stop one run from deleting another run's final file. The reconciliation record compares a shared-output lock with immutable run generations. The lock is the smaller change. No verified fix keeps the automatic default without coordination. New machinery must land warning-only before promotion. Promotion requires a true catch. The lock option also needs two review rounds because seven rounds are spent.

## Examples

- Option 1 before: the plan has no run coordination. An overlapping failure can erase another run's files. After: a warning-only lock is reviewed. A true catch is verified before promotion. The plan stays open through a fresh review.
- Option 2 before: the same shared-writer race remains. After: the plan closes with the risk recorded, and any overlapping run can still leave an incomplete folder marked covered.
