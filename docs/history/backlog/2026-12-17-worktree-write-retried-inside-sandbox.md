---
worth: maybe
reason: three sessions in one daily window tried a git worktree write inside the command sandbox, were refused with Operation not permitted on the worktree index, and retried; the maintenance Worktree notes already say such a write needs the sandbox disabled for that call, so the note did not reach the moment of use
where: agents/skills/maintenance/claude.md (Worktree notes)
added: 2026-12-17
seen: 10
level: symptom
---
# Worktree git writes are attempted inside the sandbox and refused

## Observed versus expected

Observed: in day folder 2026-12-17T212603Z (session-rem daily pass), three sessions ran a git worktree or index write inside the command sandbox. Each got "Operation not permitted" on a path under the repository's .git/worktrees folder. Sessions: 21c6ed5a-b35c-44aa-860f-db20b18e0c1d, 09cf22a7-a446-413f-b301-9ec9df7d995a, 078d946c-7786-49a7-81fc-f0553b4d5f34.

Expected: the first worktree write in a sandboxed session is run with the sandbox disabled for that call, as the Worktree notes state, so no refused attempt is needed.

## Evidence

Witnessed again 2026-12-18 in an interactive session that answered a question file: `git worktree add` under .git/worktrees and a copy into the new worktree both returned "Operation not permitted" until the call ran with the sandbox disabled. That session had opened no maintenance or execute-plan skill, so the Worktree notes were not in its context.

The friction signals of the day folder list three distinct git failures with exit 128 that name .git/worktrees paths. The Worktree notes in agents/skills/maintenance/claude.md say the worktrees root is outside the default sandbox write allowlist. The sandbox rules the session receives say the same.

## Why it keeps happening

Inferred (not verified): the note sits in the maintenance skill file, and sessions that open a worktree from another skill (execute-plan, done) do not load it before the first write.

## Candidate repair

Name the sandbox-disabled call for worktree writes in each skill that opens a worktree, and check the first worktree write of a session against the note before running it. Close the row as no-op if a read of those skills shows the step already present.

## Recurrence (2026-12-18)

A later interactive session hit the refusal again. Its task text said only `git branch` and `git worktree add` need the sandbox disabled.

Observed: after the worktree was created, `git add` inside it returned "Operation not permitted" on `.git/worktrees/<name>/index.lock`. `git diff` in the same worktree ran inside the sandbox and worked. The `git commit` and `git worktree remove` calls ran with the sandbox already disabled, so no refusal was seen for them. A task text that names only the create calls leaves at least the first index write to a refused try.

Inferred (not verified): the sandbox rules treat only a session's own worktrees as writable. A worktree made with the sandbox disabled is probably not one of them. If so, every later index write in it needs the same bypass. The cause check is the same as above: the note sits in one skill file and in task text, and neither names the later writes. Level stays `symptom`.

Seen refresh: `cause_check.py seen --repo . --exclude <this row> agents/skills/maintenance/claude.md` prints 10 (it was 4). The matches were not sampled. The count shows rows and plans that cite that file. It does not show repeats of this failure.
