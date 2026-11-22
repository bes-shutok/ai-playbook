---
worth: no
reason: declined 2026-11-23 (stale): Checkpoint-anchor arm 1 gone from plan_readiness.py
where: scripts/plan_readiness.py:1534
added: 2026-11-20
---
# Backlog: checkpoint-anchor arm 1 false "untracked" on directory-shaped plan operands (gate asymmetry)

- **Skill/step:** `scripts/plan_readiness.py:1534` arm 1 membership test; call sites ~3042 (pre-round) vs ~3577 (full gate)
- **Dedup probe:** searched open rows for `directory operand`, `ls-files`; the quotePath row covers non-ASCII names only

## Observed versus expected

Observed: a directory operand whose plan files are all tracked gets "plan file `<dir>` is untracked in git" from pre-round while the full gate stays silent. Expected: the arm either treats directory operands as tracked when their contents are tracked, or skips with a distinct silent reason.

## Suggested correction

Normalize the operand (resolve directory to its tracked contents) or skip non-file operands with the plumbing-silence path; canary the directory shape.
