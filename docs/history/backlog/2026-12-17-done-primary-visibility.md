---
worth: yes
reason: A user saw uncommitted changes on main without warning and a temporary test copy survived a successful landing.
where: agents/skills/done/SKILL.md (placement and Steps 3 and 5), agents/skills/execute-plan/worktree-first.md
added: 2026-12-17
seen: 50
level: cause
---
# Make checkout state visible before closeout and account for temporary copies

## Observed versus expected

On 2026-12-17 an interactive Codex session using the repository skills edited two tracked documents and created three files in the primary checkout. The agent reported the feature ready without saying those five paths were uncommitted on main. Only when the user requested done did the agent create a task worktree, copy the work, compare it and clear its copies from main. The single commit landed locally. The task branch and worktree were removed. The user still had to ask what happened.

A follow-up found four test files in a temporary directory, including a copy of personal notes, plus an empty worktree parent. The follow-up removed those specific leftovers. The intentional review archive stayed intact.

Expected behavior under the worktrees policy is isolation before the first write, immediate disclosure of misplaced edits, and a verified local squash landing with a clear account of anything retained. A user should know whether the primary checkout contains drafts, committed results or unrelated work.

## Why it keeps happening

Placement was already required. This run missed it. Reporting only at the end cannot reveal the earlier dirty checkout. A clean Git status also cannot show external test copies. Cover the initial editing step and the final handoff together. The separate 2026-12-14 ad-hoc landing item concerns a missing owner for merged branches. This incident occurred even with that cleanup complete.
