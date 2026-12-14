---
worth: no
status: covered (2026-12-16): the placement wording this row asks for has been in agents/skills/answer/SKILL.md Stage 2 since 2026-12-03 (commit 335f9da0d); the 2026-12-16 commit in the primary checkout is an instruction not followed, not missing text. Closed as stale.
reason: the answer skill's recording step names a task branch but no placement, so a run under the worktrees policy committed the answer in the primary checkout and left the merged branch behind
where: agents/skills/answer/SKILL.md (Stage 2: Record the answer; Stage 4: Dispose the served file)
added: 2026-12-16
seen: 1
level: cause
---
# Answer recording ignores the worktree-first placement

## Observed versus expected

Observed: on 2026-12-16 an operator answer was recorded by creating a task branch in the primary checkout, committing there, and switching back. Under the `worktrees` policy a run never commits in the primary checkout. The task branch was then left in place after its fast-forward merge until the operator asked whether the run had cleaned up.

Expected: Stage 2 resolves placement through `agents/skills/execute-plan/worktree-first.md`. Under the `worktrees` resolution the recording lands from a worktree on its own branch through the placement module's landing step. After a verified landing the branch and worktree are removed.

## Why it keeps happening

Stage 2 says to write the recording "on the run's own task branch (under the resolved placement root)" but does not name the resolution, the worktree, or the teardown. The run read "task branch" as permission to branch in place.

## Scope and related rows

Related: `2026-12-14-ad-hoc-landing-leaves-worktree-and-branch` (teardown after a landing, other arm). `2026-12-14-question-asked-in-app-box-without-answer-presentation` (same skill, presentation side).

Witness: commit `9b6a7ecb0` on branch `answer/review-round-park-stranded`, created in the primary checkout, then fast-forwarded into `main`.
