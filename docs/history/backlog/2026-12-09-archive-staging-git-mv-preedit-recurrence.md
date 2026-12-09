---
worth: yes
reason: the git-mv pre-edit staging trap re-witnessed a fourth time in an exec run's archive rider despite lesson 432's stage-before-move rule, and this bite was caught by post-commit inspection instead of a landing gate, so the recurrence route asks for a mechanical guard candidate (assert the staged blob equals the worktree bytes at the moved path before the rider commit) on the archive-rider surface
where: agents/skills/execute-plan/ (archive rider: content edits + git mv + commit sequence)
added: 2026-12-09
seen: 4
level: cause
---
# Fourth git-mv pre-edit staging witness asks for a staged-blob assert on archive riders

## Observed versus expected

Observed: an exec run's archive rider applied the plan-file content edits (the `Executed:` line and the exec note) before `git mv`, committed the move, and the landed blob held the pre-edit bytes; the moved path showed modified in the working tree only after the commit, and an amend re-staged the real content. Expected: lesson 432's rule (stage the edited path before the move/commit sequence) keeps the archive commit carrying the edited bytes, and the loss surfaces before the commit lands.

## Why it keeps happening

Four witnesses across three months (2026-11-10, 2026-12-01, 2026-12-06, 2026-12-09), three different run kinds (exec archive pass, question-answer landing, exec archive rider). The edit tools write working-tree bytes and leave staging to the run, while `git mv` stages the index's copy; the natural command order (edit, move, commit) is exactly the wrong order. A mechanical assert (compare `git show :<moved-path>` bytes to the working-tree file before the commit, or stage before move unconditionally) would catch every witness shape; machinery admission bars a new gate on this repo's incidents alone, so the row records the recurrence as fix pressure pending an external witness or an operator answer.
