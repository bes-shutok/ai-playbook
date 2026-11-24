# Plan: Correct learn counter reset hashing

Backlog origin: docs/history/backlog/2026-11-22-learn-counter-shasum-directory-argument.md
Driving force: efficiency
Surface: agents/skills/learn/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-11-22-learn-counter-shasum-directory-argument.md:11
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-11-26-plan-review-learn-counter-shasum-directory-argument-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (70eb226b7fb5986648e83483d5b61cb30c0e90ec)

## Terms

- Learn counter: the temporary per-session/project file that reminds the learn workflow to run before compaction.
- `<dir_hash>`: the 12-hex prefix used in that counter path, derived from the current working-directory string digest.

## Why

The learn skill describes hashing `$PWD` in a way that can pass the directory itself to `shasum`, which refuses it. The reset instruction needs to hash the path string so the counter can be deleted.

## Gist & Examples

TLDR: Specify stdin hashing for the learn counter, improving efficiency by removing a repeated reset failure.

**Before:** Goal item 2 says to use the first 12 hex characters of `shasum` of `$PWD`; read as `shasum "$PWD"`, this fails because `$PWD` is a directory.

**After:** Derive `<dir_hash>` from `printf '%s' "$PWD" | shasum`, keeping the first 12 hex characters.

**Edge cases:** none stated.

## Outcome

This plan makes the learn counter reset instruction name a working hash command.

- The documented command hashes the current directory path string from stdin.
- The counter file path, session/project scope, and 12-hex suffix remain the same.

Gate delta: no runtime machinery changes; the existing plan review gate remains in effect. Blocking review layer: the existing plan review gate, as required by `agents/skills/plans/plan-quality-gate.md`.

## Assumptions

- The fix belongs in the existing Goal item 2 sentence; the completion checklist already agrees on the counter path, and the origin records this as a single-surface text fix.
- The simplest correction is to state the stdin command directly; a helper or new check would add machinery without being needed for this correction.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the skill names the stdin form and retains the intended 12-hex counter suffix.
- Maintainability: the existing line is replaced, and the skill file does not grow.

**Done when:**
- Goal item 2 names the working stdin command and retains the current counter path.
- The direct command probe yields a 12-hex prefix for a directory-valued cwd.
- The skill file remains at or below its authoring baseline of 11,529 bytes; the skill text budget check passes.

**Ship when:** none; this is a repository-local instruction correction with no external release condition.

## Review Scope

**Explicit must-fix:**

**Production code:** none.

**Tests:** none.

**Documentation:**
- `agents/skills/learn/SKILL.md` (Task 1)

**Plan-related extension:** Review may address findings causally related to this sentence and its counter-path or hash semantics.

**Out of scope; reject unless plan-related:**
- `agents/skills/learn/step-completion.md`; it already names the counter file and does not derive the hash.

## Validation Commands

Run from the repository root. The block starts its own Bash process so zsh callers use the same Bash semantics.

```bash
bash <<'BASH'
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
SKILL="$REPO/agents/skills/learn/SKILL.md"
BASE_COMMIT=7bcb28eecf364a6f4fed8aaf36343c710bd8f0a8
BASE_DIGEST=2147fbbfd04a0d614d914557e4eb9bc3d1dc53b8dbd21965b28f8f6679a3c35f
BASE_SOURCE="$(git show "${BASE_COMMIT}:agents/skills/learn/SKILL.md" | shasum -a 256 | awk '{print $1}')"
test "$BASE_SOURCE" = "$BASE_DIGEST"

COMMAND="printf '%s' \"\$PWD\" | shasum"
GOAL_ITEM="$(awk '
  /^## Goal$/ { in_goal=1; next }
  in_goal && /^### / { exit }
  in_goal && /^2[.] / { print; exit }
' "$SKILL")"
test -n "$GOAL_ITEM"
printf '%s\n' "$GOAL_ITEM" | rg -Fq "$COMMAND"
printf '%s\n' "$GOAL_ITEM" | rg -Fq 'first 12 hex chars of the digest from'
printf '%s\n' "$GOAL_ITEM" | rg -Fq '/tmp/learn-counter-${PPID}-<dir_hash>'
if printf '%s\n' "$GOAL_ITEM" | rg -Fq 'of `shasum` of `$PWD`'; then
  echo "old directory-operand formula remains" >&2
  exit 1
else
  rc=$?
  test "$rc" -eq 1 || exit "$rc"
fi

probe_hash() {
  printf '%s' "$PWD" | shasum | awk '{print $1}'
}
HASH="$(probe_hash)"
HASH12="${HASH:0:12}"
test "${#HASH12}" -eq 12
case "$HASH12" in *[!0-9a-fA-F]*) echo "hash prefix is not hexadecimal" >&2; exit 1 ;; esac

BYTES="$(wc -c < "$SKILL" | awk '{print $1}')"
test "$BYTES" -le 11529
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
BASH
```

Byte-budget provenance: `wc -c` and `shasum -a 256` measured 11,529 bytes and digest `2147fbbfd04a0d614d914557e4eb9bc3d1dc53b8dbd21965b28f8f6679a3c35f` for the target at base commit `7bcb28eecf364a6f4fed8aaf36343c710bd8f0a8` on 2026-11-26; no module breakdown applies. The owning gate has a blocking single-read ceiling of 100,000 bytes and an advisory file cap of 19,368 bytes. Keeping the final file at or below 11,529 bytes preserves 88,471 bytes of blocking-ceiling headroom and 7,839 bytes under the advisory cap. If source drift changes these measurements, re-derive them through a plan correction; do not edit the target to chase a stale pin.


Validation preamble (authoring-time, 2026-11-26):

- Rule 19 RED-today probe at base commit `7bcb28eecf364a6f4fed8aaf36343c710bd8f0a8`: `shasum "$PWD"` exited 1 with `Is a directory`; `printf '%s' "$PWD" | shasum` emitted a digest.
- Rule 22 mechanical audit: the Validation Commands block passed `bash -n`; the command, 12-hex description, and counter-path pins matched the Task 1 prescription.
- No-em-dash added-lines scan: exit 0. Public hygiene: `OUTCOME: pass`. `plan_readiness.py --pre-round`: `OUTCOME: pass`.
### Task 1: Correct the learn counter hash instruction

Context surface: the plan's Terms, this task.

Files:
- `agents/skills/learn/SKILL.md`

- [x] Replace Goal item 2 with: `Reset the counter by deleting /tmp/learn-counter-${PPID}-<dir_hash>, where <dir_hash> is the first 12 hex chars of the digest from printf '%s' "$PWD" | shasum (session/project reminder to run learn before compaction).` Preserve the counter path, session/project scoping, and 12-hex suffix. [class: IMPLEMENTATION_REQUIRED]
- [x] Given `$PWD` names a directory, expect the old `shasum "$PWD"` form to fail with “Is a directory”; the replacement command hashes the literal path string from stdin and produces a 12-hex prefix. [class: REPOSITORY_TEST] (receipt: shasum "$PWD" exit 1 "Is a directory"; printf '%s' "$PWD" | shasum | cut -c1-12 gave ca75fe6f2bdd, 12 hex chars, equal to the creator script's derivation; probes run in the run worktree at head e4c71212c2fc with the Task 1 edit applied)
- [x] Commit: `docs: correct learn counter reset instruction` [class: IMPLEMENTATION_REQUIRED]

## Documentation Impact Assessment

The `docs/` directory was scanned. The only content change is the existing learn skill sentence listed in Task 1. No README or other reference document needs an update because the skill catalog and runtime registration do not change.
