---
asked: 2026-12-05
for:
  - docs/history/backlog/2026-12-05-memory-index-over-load-budget-no-open-cleanup-request.md
answer: "Option 1: run the audit here now (Recommended)"
---
# Question: Should the standing cleanup of the memory index run at the next audit, or should a larger one-time consolidation replace it?

## Words used

- **Memory index**: the file that lists a project's memory notes. A session reads its head at start and follows its lines to the notes.
- **Load budget**: the part of the index the runtime reads at session start. Lines past it are not read.
- **Audit**: the weekly task that measures the index. Its charter is the procedure it follows.
- **Standing cleanup**: the audit's own cleanup step, named the retirement pass in the charter. It removes lines about finished runs, after a checked backup.
- **Consolidation pass**: the larger one-time cleanup. It compresses the notes, indexes them, then prunes under your review.
- **Quiet window**: a period in which no maintenance branch or worktree is active.
- **Drift check**: a re-read of the index before each write. One change is re-derived, and a second change stops the cleanup for that run.
- `docs/maintenance/recurring-tasks/memory-index-audit.md`: the audit's charter.
- `docs/history/backlog/2026-12-05-memory-index-over-load-budget-no-open-cleanup-request.md`: the backlog row this question decides.
- `.ai-playbook/maintenance/memory-index-audit.json`: the audit's local state record. Git does not track it.

## Options

Recommended: Let the standing cleanup run at the next audit.
Why: The charter already sanctions it, it is the lighter step, and the two reasons its last run gave do not hold on disk.
1. **Let the standing cleanup run at the next audit.** The audit removes lines about finished runs until the index fits the load budget. Live markers stay. Cost: the audit has not run since November, so the loop or a session you direct must run it.
2. **Open a quiet window and authorize one consolidation pass.** The pass compresses and indexes the notes, then prunes under your review. Cost: you pause the carriers until live runs finish, and you review the prune list.
3. **Change the write convention to add new entries at the top.** New entries load without any cleanup. Cost: the unread tail stays, and it changes a rule you set.

## What happened

At 10:33 on 2026-12-05 the memory index held 350,619 bytes in 1,242 lines. The runtime context of this session carried its first 74 lines, about 24,900 bytes, and reported 1,168 lines cut off. The write convention adds entries at the end, so entries past the first 74 lines are never read. Two entries written by this session sit at lines 1218 and 1235.

The audit's state record shows its last run on 2026-11-27. It measured 245,254 bytes and did not run the standing cleanup. It gave two reasons. First, an operator direction was pending on an execution-request row dated 2026-11-13. Second, the quiet-window precondition failed, because three foreign worktrees and one idle child were active.

Neither reason holds on disk today. That row has sat in the rejected folder since 2026-11-23 with the reason "request resolved". The charter names the quiet window for the consolidation pass only. The standing cleanup carries no window check, and its drift check covers other writers.

The record shows no run since, although the next due time passed on 2026-12-04. The index grew by about 105,000 bytes in the eight days after that run.

## Why it matters

Sessions keep writing notes that no later session reads. These notes carry do-not-redo markers and routing decisions for the maintenance loop. The standing cleanup is the designed remedy. Its last run held it on reasons that no longer exist, and no later run has checked them again.

## What I tried

The cause is found and fits one page. Entries are added at the end, the runtime reads only the head, and the cleanup has not fired since 2026-11-16. I checked both recorded reasons against the backlog and the charter. The charter answers how the cleanup may fire. The audit's record still says a direction is pending, so I ask you for it. Changing the write convention changes a rule you set, so that choice stays yours.

## Examples

- Option 1: before, 1,242 lines with 1,168 unread. After the cleanup, lines about finished runs leave the index, and the backup keeps them.
- Option 2: before, as above. After the pass, the index fits the load budget, and the prune list carries your review.
- Option 3: before, new entries sit past the load budget. After, new entries load, and the tail of about 1,160 lines stays unread.
