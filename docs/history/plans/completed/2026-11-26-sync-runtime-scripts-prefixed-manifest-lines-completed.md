# Plan: Resolve prefixed runtime script manifest entries

Backlog origin: docs/history/backlog/2026-10-21-sync-runtime-scripts-prefixed-manifest-lines.md
Driving force: efficiency
Surface: scripts/sync_runtime_scripts.sh, scripts/test_sync_runtime_scripts.py
Fix level: mechanism
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-26-plan-review-sync-runtime-scripts-prefixed-manifest-lines-r*.md (the highest rN is authoritative, including any residual-findings list; the execution code-review series -code-review-r1/r2 sits beside it)
Execution budget: 1h total, largest task 1h
Executed: yes (040551a8a52bf26157daaa210c84e06fddce1686)

## Terms

- **Manifest entry:** One non-comment line in `scripts/runtime-scripts.list`; entries may be bare script names or repo-relative `scripts/` paths.
- **Deployed basename:** The script filename beneath the runtime's deployed `scripts/` directory.

## Why

The manifest contains `scripts/`-prefixed paths, but `sync_runtime_scripts.sh` joins each raw entry beneath the canonical and deployed `scripts/` directories. This duplicates the directory for those entries and makes sync report them missing.

## Gist & Examples

TLDR: basename-map manifest entries, so prefixed runtime helpers sync correctly under the efficiency force.

Before: `scripts/land_squash.sh` is treated as `scripts/scripts/land_squash.sh` in the canonical tree and as a nested deployed path.

After: the prefixed entry resolves to the canonical `scripts/land_squash.sh` and deployed `land_squash.sh`; a bare `land_squash.sh` keeps its current paths.

## Outcome

Resolve every manifest entry to the same basename convention used by the runtime deployer.

- Prefixed manifest rows sync to the canonical script and deployed basename without escalating.
- Bare rows keep their current install, current, conversion, and escalation behavior.

Gate delta: no gates, checks, fences, protocol layers, schema fields, or dispatch conditions are added or removed; no blocking review duties are added.

## Assumptions

- The manifest's `scripts/` prefix is a repo-relative spelling and the deployed helper is stored by basename; basis: `scripts/deploy_runtime_helpers.sh` basename handling and the backlog item's source comparison.
- Bare manifest entries must keep their current resolution; basis: the sync script and its existing tests.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a prefixed entry maps to the canonical source and deployed basename, while bare entries remain unchanged.
- Regression coverage: fixtures exercise both path forms through the existing script test suite.

**Done when:**
- The focused regression passes for prefixed and bare entries.
- The implementation does not add non-test lines to the harness script.

**Ship when:** none; this plan changes only repository files.

## Review Scope

**Explicit must-fix:**

**Production code:**
- `scripts/sync_runtime_scripts.sh` (Task 1)

**Tests:**
- `scripts/test_sync_runtime_scripts.py` (Task 1)

**Out of scope; reject unless plan-related:**
- `scripts/runtime-scripts.list`; the entries are valid and the runtime deployer already accepts prefixed entries.
- `scripts/deploy_runtime_helpers.sh`; it already establishes basename behavior.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m unittest discover -s scripts -p test_sync_runtime_scripts.py -q
```

### Task 1: Resolve manifest entries by basename

Context surface: the plan's Terms and this task.

Files:
- `scripts/sync_runtime_scripts.sh`
- `scripts/test_sync_runtime_scripts.py`

Primary class anchors:
- `canon_entry` in `scripts/sync_runtime_scripts.sh`

- [x] `canon_entry` resolves prefixed entries: given manifest entries `scripts/land_squash.sh` and `scripts/test_land_squash.py` with canonical files present, expects the script to use the canonical files and deployed basenames, with no missing-entry escalation. [class: IMPLEMENTATION_REQUIRED]
- [x] Existing bare-entry behavior remains: given a bare script name, expects the same canonical and deployed paths and disposition as before. [class: REPOSITORY_TEST]
- [x] Run the focused suite and confirm the prefixed fixture fails before the change and passes after it. [class: REPOSITORY_TEST]
- [x] Replace the raw joins with basename resolution matching `deploy_runtime_helpers.sh`; keep the line count on `scripts/sync_runtime_scripts.sh` level or lower. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `fix: resolve prefixed runtime script manifest entries`
