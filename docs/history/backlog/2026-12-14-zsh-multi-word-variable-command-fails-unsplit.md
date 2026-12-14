---
worth: maybe
reason: a Claude Code session stored a whole test command, with an `env PATH=...` prefix, in a shell variable and ran it unquoted; zsh does not split the variable, so five checks in one batch failed with "no such file or directory" and none of them ran
where: docs/maintenance/development_lessons.md (lesson index) and agents/hooks/lessons-recall/README.md (when recall fires)
added: 2026-12-14
seen: 1
level: symptom
---
# A multi-word command held in a variable fails under zsh, and five checks silently did not run

## Observed versus expected

Observed: in claude-code session 5efcfe06-26af-4ba7-91a0-63326b49b99c (day folder `2026-12-14T195614Z`), one verification batch built a command string in a variable (an `env PATH=...` prefix plus a pytest or unittest call) and ran it as `$VAR`. Five sections of the batch each printed `no such file or directory: env PATH=...` and exited without running the check. Only the sections that did not use the variable (the em dash scan, the hygiene scan) gave real results. The same batch also printed `hygiene rc=0`, so a reader skimming the tail could count the batch as green.

Expected: a verification batch either runs each check or fails loudly in a way that cannot read as a pass.

## Evidence

zsh does not word-split an unquoted variable, so `$VAR` is one word and the shell looks for a program with the whole string as its name. This is the same shell behavior an earlier daily pass hit on a path list in an `add` command. The project lessons corpus has a related lesson (an unquoted `=` word in zsh aborts a chain) and a lesson on passing a space-split option as one quoted argument; neither names the variable-holds-a-command shape. Inferred (not verified): recall did not fire because the lessons-recall hook keys on prompts, not on the shell command a session is about to compose.

## Why it keeps happening

Unknown. One session with direct evidence in this window; the shape also appeared once in the previous window.

## Candidate repair

Check whether a lesson already covers the variable-holds-a-command shape; if not, add the one-line corollary to the nearest zsh lesson. Do not add a hook for one shape.
