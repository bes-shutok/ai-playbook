# Plan: Locate the shared docs-branch sync runner from consumer repositories

Backlog origin: docs/history/backlog/2026-11-27-docs-branch-consumer-runner-path.md
Driving force: efficiency
Surface: agents/skills/docs-branch/SKILL.md, scripts/test_docs_branch_sync.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/docs-branch/SKILL.md:43, agents/skills/docs-branch/SKILL.md:62, scripts/runtime-scripts.list:29, docs/history/backlog/2026-11-27-docs-branch-consumer-runner-path.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-docs-branch-consumer-runner-path-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (cd08c3f27 pre-squash tip)

## Terms

- Consumer repository: a project Git repository that uses shared `ai-playbook` skills but does not contain `ai-playbook`'s `scripts/` directory.
- Deployed runner path: `${HOME}/.ai-playbook/scripts/docs_branch_sync.sh`, the symlink installed by `scripts/runtime-scripts.list` pointing to the canonical `scripts/docs_branch_sync.sh` runner.
- Witness append: `docs-branch` Step 3 (`--append-witness`), which records a `lesson-scope-audit:` drift witness commit on `refs/heads/docs`.
- Override variable: `DOCS_BRANCH_SYNC_SCRIPT`, an optional environment variable that points the documented command at a specific runner copy for local testing without editing skill prose.
- Done-lock override variable: `DONE_LOCK_SCRIPT`, an optional environment variable pointing at a specific `done-lock.sh` copy for tests; the runner already falls back from the target repo's `scripts/done-lock.sh` to `${HOME}/.ai-playbook/scripts/done-lock.sh` when it is unset.

## Why

The `docs-branch` skill instructed callers to run `bash scripts/docs_branch_sync.sh` from the target repository root. In any consumer repository that does not carry `ai-playbook`'s `scripts/` directory, that relative path fails immediately with `No such file or directory` even though the shared runner is already deployed at the deployed runner path and resolves the target repository from the current working directory.

## Gist & Examples

TLDR: Point `docs-branch` Step 2, Step 3, and Rules at the deployed runner path so archive sync and witness append work from any consumer repository without a local `scripts/` folder, improving efficiency.

- Before: Running Step 2 (`bash scripts/docs_branch_sync.sh`) or Step 3 (`bash scripts/docs_branch_sync.sh --append-witness "$1"`) inside a consumer repository with no `scripts/` directory fails with exit `127` (`No such file or directory`).
- After: Step 2 runs `bash "${DOCS_BRANCH_SYNC_SCRIPT:-${HOME}/.ai-playbook/scripts/docs_branch_sync.sh}"` and Step 3 runs `bash "${DOCS_BRANCH_SYNC_SCRIPT:-${HOME}/.ai-playbook/scripts/docs_branch_sync.sh}" --append-witness "$1"` from the target repository root; both succeed in consumer repositories and in the playbook repository itself.
- Edge cases: Setting the override variable to a valid script path overrides the deployed runner path (even when the deployed symlink is absent); setting it to a missing path fails non-zero instead of silently falling back. The runner itself keeps resolving the target repository from the current working directory and `done-lock.sh` from the target repo or `${HOME}/.ai-playbook/scripts/done-lock.sh`.

## Outcome

Archive sync and witness append work out of the box from any consumer repository while keeping `scripts/docs_branch_sync.sh` as the single implementation.

- `agents/skills/docs-branch/SKILL.md` documents the deployed runner path with the override variable across Sync backend, Step 2, Step 3, and Rules, with zero bare `bash scripts/docs_branch_sync.sh` commands left.
- Executing the documented Step 2 and Step 3 commands inside a consumer repository with no `scripts/` directory and no `DONE_LOCK_SCRIPT` override creates `refs/heads/docs`, archives reviews, and appends the witness commit cleanly.
- Tightening verbose lead-in sentences on lines 40 and 58 keeps `agents/skills/docs-branch/SKILL.md` strictly smaller in bytes with zero net added lines.

Gate delta: none. Updates documented command paths in `agents/skills/docs-branch/SKILL.md` and adds consumer-repository tests in `scripts/test_docs_branch_sync.py`; adds no gate, refusal, caller duty, or state field.

## Assumptions

- `scripts/docs_branch_sync.sh` needs no changes; basis: direct read of lines 147-154 (`done_lock_script` already falls back to `Path.home() / ".ai-playbook" / "scripts" / "done-lock.sh"`) and lines 813-819 (`git rev-parse --show-toplevel` already runs in `Path.cwd()`).
- The deployed runner path is already installed by runtime deployment; basis: `scripts/runtime-scripts.list:29` lists `docs_branch_sync.sh`, `scripts/test_deploy_runtime_helpers.py:755` verifies the symlink, and `~/.ai-playbook/scripts/docs_branch_sync.sh` resolves live.
- No existing test pins `bash scripts/docs_branch_sync.sh` in `agents/skills/docs-branch/SKILL.md`; basis: `git grep` across `scripts/` and `agents/` returned zero test hits.
- Measured byte baseline at base `f72e595d5` (2026-12-01): `agents/skills/docs-branch/SKILL.md` is 10,406 bytes (cap 17,925, 111 lines); tightening lines 40 and 58 pays for the longer command strings so the file strictly shrinks in bytes with zero added lines.

Decision points requiring a grill: deployed runner path with override variable versus multi-line shell lookup in skill prose: single-line deployed runner with override variable selected (simpler-design comparison: mirrors `agents/skills/done/SKILL.md:43`'s `${LAND_SQUASH_SCRIPT:-${HOME}/.ai-playbook/scripts/land_squash.sh}` idiom, avoids multi-line bash in skill prose, works in both consumer repos and the playbook repo because `~/.ai-playbook/scripts/docs_branch_sync.sh` symlinks to `scripts/docs_branch_sync.sh`, and fails loud when the override variable points to a missing path), source direct inspection of `done/SKILL.md:43`, `docs_branch_sync.sh:147-154`, and `runtime-scripts.list:29` under standing maintenance authorization, date 2026-12-01, affected sections Assumptions and Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Executability: the exact Step 2 and Step 3 commands extracted from `agents/skills/docs-branch/SKILL.md` execute cleanly inside a scratch consumer repository that has no `scripts/` directory and no `DONE_LOCK_SCRIPT` env var.
- Override safety: the override variable uses a valid custom runner path when set and exits non-zero when pointed at a nonexistent path.
- Anti-growth compliance: `agents/skills/docs-branch/SKILL.md` has strictly fewer bytes than `$BASE` and zero net added lines (`lines_after <= lines_before`), and the byte-budget gate exits 0.

**Done when:**

- All four `docs_branch_sync.sh` references in `agents/skills/docs-branch/SKILL.md` (lines 18, 43, 62, 96) reflect the deployed runner path with override variable and zero bare `bash scripts/docs_branch_sync.sh` strings remain.
- The new consumer-repository CLI tests in `scripts/test_docs_branch_sync.py` fail RED before the skill edit and pass GREEN after it, and the full `## Validation Commands` block exits 0.

**Ship when:**

- The patch lands on the local repository base and the updated skill is synced to runtime homes via the standard skill sync. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/docs-branch/SKILL.md` (Task 1)

**Tests:**
- `scripts/test_docs_branch_sync.py` (Task 1)

**Plan-related extension:** include `scripts/docs_branch_sync.sh` only if the new consumer-repository test exposes a real path or lock-resolution bug when `DONE_LOCK_SCRIPT` is unset.

**Out of scope; reject unless plan-related:**
- `agents/skills/done/SKILL.md`; already delegates to the `docs-branch` skill without hardcoding a runner path.
- `scripts/runtime-scripts.list` and deployment scripts; already deploy `docs_branch_sync.sh` and `done-lock.sh`.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_docs_branch_sync.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import subprocess, sys

base = sys.argv[1]
skill = Path("agents/skills/docs-branch/SKILL.md")
before = subprocess.check_output(["git", "show", f"{base}:agents/skills/docs-branch/SKILL.md"])
after = skill.read_bytes()
text = after.decode("utf-8")
failures = []
if len(after) >= len(before):
    failures.append(f"SKILL.md bytes did not shrink: {len(after)} >= {len(before)}")
if len(after.splitlines()) > len(before.splitlines()):
    failures.append(f"SKILL.md line count grew: {len(after.splitlines())} > {len(before.splitlines())}")
if "bash scripts/docs_branch_sync.sh" in text:
    failures.append("SKILL.md still contains bare 'bash scripts/docs_branch_sync.sh'")
expected_cmd = 'bash "${DOCS_BRANCH_SYNC_SCRIPT:-${HOME}/.ai-playbook/scripts/docs_branch_sync.sh}"'
if text.count(expected_cmd) < 3:
    failures.append(f"expected deployed runner command in Step 2, Step 3, and Rules, found {text.count(expected_cmd)}")
sync_backend_lines = [ln for ln in text.splitlines() if ln.startswith("- **Sync backend**:")]
if not sync_backend_lines or not (
    "${HOME}/.ai-playbook/scripts/docs_branch_sync.sh" in sync_backend_lines[0]
    and "DOCS_BRANCH_SYNC_SCRIPT" in sync_backend_lines[0]
):
    failures.append("Sync backend bullet must name the deployed runner path and DOCS_BRANCH_SYNC_SCRIPT")
if f'{expected_cmd} --append-witness "$1"' not in text:
    failures.append("Step 3 witness command missing deployed runner form")
if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("docs-branch consumer runner check: PASS")
PY
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/docs-branch/SKILL.md scripts/test_docs_branch_sync.py
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Document the deployed docs-branch runner path and verify consumer-repository execution

Context surface: Terms, `## Assumptions`, `agents/skills/docs-branch/SKILL.md` (lines 18, 40-44, 58-63, 96), and `DocsBranchSyncTests` in `scripts/test_docs_branch_sync.py`.

Files:
- `agents/skills/docs-branch/SKILL.md`
- `scripts/test_docs_branch_sync.py`

Primary class anchors:
- `DocsBranchSyncTests` in `scripts/test_docs_branch_sync.py`

- [x] Given a scratch consumer Git repository with `.ai-playbook/facts.md` and a review file under `.ai-playbook/reviews/` but NO `scripts/` directory, a fake `HOME` containing symlinks `${HOME}/.ai-playbook/scripts/docs_branch_sync.sh` -> `SCRIPT` and `${HOME}/.ai-playbook/scripts/done-lock.sh` -> `DONE_LOCK_SCRIPT`, the subprocess environment built from the existing `fixture_git_environment(...)` helper with `DONE_LOCK_SCRIPT` removed, `DOCS_BRANCH_SYNC_SCRIPT` unset, `MERGE_LOCK_ROOT` pinned into the temp dir, and `DOCS_SYNC_NOW` set to the fixture's fixed `NOW`, expects executing the fenced Step 2 command extracted from `agents/skills/docs-branch/SKILL.md` (with cwd set to the consumer repo root) to exit `0`, create `refs/heads/docs`, and retain the consumer's review archive, and expects executing the fenced Step 3 command extracted from `agents/skills/docs-branch/SKILL.md` with `"lesson-scope-audit: consumer-witness"` to exit `0` and append the witness commit onto `refs/heads/docs` [class: IMPLEMENTATION_REQUIRED]
- [x] Given the same consumer repository and environment with `${HOME}/.ai-playbook/scripts/docs_branch_sync.sh` absent and `DOCS_BRANCH_SYNC_SCRIPT` set to `SCRIPT`, expects the documented Step 2 command to exit `0`; given `DOCS_BRANCH_SYNC_SCRIPT` set to a distinct nonexistent path in the temp directory (e.g. `missing-docs-branch-sync.sh`) while the fake-`HOME` symlink exists, expects the documented Step 2 command to fail loud non-zero with that nonexistent override path named in `result.stderr`, leaving `refs/heads/docs` unchanged or absent [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect RED: add the consumer-repository tests above to `DocsBranchSyncTests` in `scripts/test_docs_branch_sync.py` and confirm they fail against the unmodified `agents/skills/docs-branch/SKILL.md` (`bash scripts/docs_branch_sync.sh` exits `127` `No such file or directory` in the consumer repo) [class: REPOSITORY_TEST]
- [x] Update `agents/skills/docs-branch/SKILL.md` in place (zero net added lines, strictly fewer bytes): update line 18 (Sync backend) to note deployment at `${HOME}/.ai-playbook/scripts/docs_branch_sync.sh` and override via `DOCS_BRANCH_SYNC_SCRIPT`; tighten line 40 and replace line 43 with `bash "${DOCS_BRANCH_SYNC_SCRIPT:-${HOME}/.ai-playbook/scripts/docs_branch_sync.sh}"`; tighten line 58 and replace line 62 with `bash "${DOCS_BRANCH_SYNC_SCRIPT:-${HOME}/.ai-playbook/scripts/docs_branch_sync.sh}" --append-witness "$1"`; update line 96 (Rules) to name the same deployed runner command from the target repository root (noting the playbook repo's `scripts/docs_branch_sync.sh` is symlinked there) [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN: execute the full `## Validation Commands` block cleanly with exit `0`, confirming the new consumer-repository tests pass, `agents/skills/docs-branch/SKILL.md` strictly shrinks in bytes with `0` added lines, and `skill_text_budget.py --check`, em-dash, and hygiene checks pass [class: REPOSITORY_TEST]
- [x] Commit: `docs-branch: invoke deployed shared runner from consumer repos` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

Resolution: lean. No question file names this plan or its origin backlog row (checked docs/history/questions/ at closeout 2026-12-01), so no for: entry is removed and no question file is disposed by this archive. Deciding commit: cd08c3f27 (exec/docs-branch-consumer-runner-path-t1 pre-squash tip; this plan lands as its run squash commit on main).
