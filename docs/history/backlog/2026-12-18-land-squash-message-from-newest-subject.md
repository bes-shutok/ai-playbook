---
worth: yes
reason: land_squash.sh names the squashed commit after the newest branch subject only, so a multi-commit branch lands under a subject that does not describe its code change
where: scripts/land_squash.sh (prepare, the squash message from git log --format=%s)
added: 2026-12-18
seen: 1
level: cause
---
# The squash commit on main takes its subject from the newest branch commit only

## Observed versus expected

**Observed:** the landing of `exec/ad-hoc-landing-panel-gate-unreachable-in-session-t1` had two commits: the decision edit in `agents/skills/maintenance/decisions.md`, then the plan archive. The squashed commit on main (`9a011e300`) is titled `plans: archive the panel-gate stop plan as executed`. That title names the archive move, not the code change the landing carried.

**Expected:** the squashed commit's subject describes the change set the landing adds, or it lists each branch subject, so the history of main shows the behavior change.

## Cause check

`prepare` in `scripts/land_squash.sh` sets `msg` from `git log --format=%s fork..BRANCH`, with `awk` printing the first non-`wip:` line. `git log` lists newest first, so the first line is the newest commit. The other commits' subjects never reach the message.

## Why it keeps happening

The squash was written for single-commit branches, where the one subject is the change. The multi-commit case (a change plus an archive commit) was not checked when the rule was written.

## Candidate remedies (not decided)

- Join the non-`wip:` subjects into the message, newest first, one per line.
- Refuse the landing when the branch has more than one non-`wip:` subject and no `--subject` override is given.
- Prefer the subject of the first (oldest) non-`wip:` commit when the newest commit only archives.
