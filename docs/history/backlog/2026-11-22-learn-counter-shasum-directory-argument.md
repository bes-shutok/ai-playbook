---
worth: yes
reason: the documented reset formula fails as written; every learn run's final step hits it
where: agents/skills/learn/SKILL.md
added: 2026-11-22
---
# Backlog: learn counter reset formula hashes a directory argument shasum refuses

## Observed versus expected

Observed (2026-11-22): the learn skill's Goal item 3 derives `<dir_hash>` as "the first 12 hex chars of `shasum` of `$PWD`"; invoked as documented (`shasum "$PWD"`), shasum exits 1 with "Is a directory" and the documented form never deletes the counter file. The working form hashes the path string (`printf '%s' "$PWD" | shasum`). Expected: the formula text names the working invocation so the counter reset succeeds on the documented form.

## Mechanism

shasum reads files or stdin; a directory path argument is refused. The counter name keys on a hash of the cwd STRING, so the formula must hash the string, not stat the path. Single-surface text fix in one skill file; no design choice open.
