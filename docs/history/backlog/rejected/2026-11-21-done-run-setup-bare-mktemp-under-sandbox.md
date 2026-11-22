---
worth: no
reason: declined 2026-11-23 (stale): done_run.sh deleted in e7abdec40
where: scripts/done_run.sh
added: 2026-11-21
---
# done_run.sh setup: bare, unchecked mktemp hides a sandbox scratch failure as a lock tool error


## Skill and step
- `scripts/done_run.sh` setup, step 2 (done-lock wait-acquire), the `LOCK_ERR="$(mktemp)"` line; `agents/skills/done/SKILL.md` Step 0.

## Observed
Inside a sandboxed agent shell, `done_run.sh setup` printed `mktemp: mkstemp failed on /var/folders/...: Operation not permitted`, then `grep: : No such file or directory` and `done-lock: lock tool error (outcome: )`, exit 2. On macOS a bare `mktemp` with no template ignored the shell's writable `TMPDIR` and used the per-user system temp directory, which the sandbox denies. The empty path was not checked, so the real cause surfaced as an empty lock outcome. The same run outside the sandbox passed.

## Expected
Setup creates scratch with an explicit template under `${TMPDIR:-/tmp}` (as `done-lock.sh` self-test already does) and fails loud with a named scratch error when creation fails, like the commit stage's `mktemp ... || commit_die 3 "no scratch file available"`. Other bare `mktemp` calls in the runner get the same treatment.

## Evidence (trimmed)
- `done_run.sh:607`: `LOCK_ERR="$(mktemp)"` with no `||` guard.
- Exports written to a sandbox-only `TMPDIR` are not visible to a later unsandboxed shell; the skill text could note that setup and finalize must run in the same sandbox mode.

## Environment
- macOS, sandboxed agent shell, 2026-11-21, repo copy of the script.

## Suspected root area
- scratch-file creation in `scripts/done_run.sh` setup.
