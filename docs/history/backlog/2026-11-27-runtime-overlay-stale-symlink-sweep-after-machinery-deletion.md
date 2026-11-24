---
seen: 1
level: Low
where: docs/maintenance/development_lessons.md #323, #3969; ~/.ai-playbook/scripts/ symlinks
---

# Runtime overlay stale-symlink sweep after machinery deletion

**Problem:** the 2026-11-22 no-shared-files concurrency migration deleted coordination scripts from the playbook repo (the execution-claim gateway among them), but the user-level runtime overlay kept pointing at the deleted paths, and corpus lessons still teach the deleted mechanics.

**Exact location:** `~/.ai-playbook/scripts/execution_claim.sh` and its `.bak-20261120` sibling are dangling symlinks into the playbook repo (witnessed broken 2026-11-27); `docs/maintenance/development_lessons.md` lessons 323 and 3969 still describe the deleted gateway as live machinery.

**Evidence:** an unattended execute-plan child followed the standing payload's claim-gateway step, tried the overlay path, hit the broken symlink, and spent several turns re-deriving the replacement model (branch name is the claim, worktree created by hand) from the 2026-11-22 feature note before it could claim; the discovery cost recurs for every session or payload that cites the old contract.

**Suggested fix:** one sweep change: delete or re-point overlay symlinks whose repo-side targets were deleted (the deploy/sync helpers gain a dangling-target check so future deletions catch the mirrors), and append dated supersession notes to lessons 323 and 3969 pointing at the 2026-11-22 feature note's branch-is-claim model.

**Why not fixed now:** witnessed inside an execution run whose lane owned only the plan under execution; the sweep is maintenance work outside that scope and needs its own lane.
