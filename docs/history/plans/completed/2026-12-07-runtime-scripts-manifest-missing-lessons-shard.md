# Plan: Restore Runtime Lessons Imports Through Manifest Admission

Backlog origin: docs/history/backlog/2026-12-07-runtime-scripts-manifest-missing-lessons-shard.md
Driving force: efficiency
Surface: scripts/runtime-scripts.list
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-07-runtime-scripts-manifest-admission-net-growth.md
Plan review record: .ai-playbook/reviews/2026-12-07-plan-review-runtime-scripts-manifest-missing-lessons-shard-r*.md
Execution budget: 2.0h total, largest task 0.5h
Executed: yes (852d3683d5b0b2af4a1e6a1a025d9997503615fe)

## Terms

- **Import closure:** the local modules imported by manifest entries and therefore required in the deployed scripts home.
- **Lessons shard:** `lessons_shard.py`, the shared sibling module imported by the lessons commands.
- **Lessons commands:** `lessons.py` and `lessons_adopt.py`, the deployed command modules whose imports must succeed.
- **Manifest:** `scripts/runtime-scripts.list`, the list of filenames copied into the runtime home.
- **Deploy helper:** `scripts/deploy_runtime_helpers.sh`, which copies admitted scripts and runs the verifier.
- **Verifier:** `scripts/verify_runtime_deployment.py`, which checks deployed import closure and probes.
- **Runtime home:** the local deployed scripts directory used by the lessons commands.

## Why

The deployed lessons hub and adoption command fail to import because `lessons_shard.py` is missing from the runtime manifest. The existing verifier reports the missing sibling and both import-probe failures. Admitting the sibling and using the existing deploy helper restores those commands with one manifest line, serving the efficiency driving force.

## Gist & Examples

TLDR: Admit lessons_shard.py to the runtime manifest and redeploy the scripts, restoring the lessons commands efficiently.

Before: The deployed `lessons.py` and `lessons_adopt.py` cannot import `lessons_shard.py`, and verification reports a closure gap plus failed probes.

After: The manifest includes `lessons_shard.py`; the deploy helper copies it and verification reports clean imports for both commands.

Examples: The manifest gains exactly one sibling entry. If the deployed home is stale, the helper updates it from the manifest before verifying.

## Outcome

The deployed lessons hub and adoption command import their shared sibling successfully.

- The manifest remains the source of deployed filenames.
- The existing deploy helper and verifier retain their current contracts.

Gate delta: one manifest entry is added; no gates, refusal classes, fences, protocol layers, schema fields, or dispatch conditions are added or removed.

## Assumptions

- `lessons_shard.py` remains the canonical local sibling; basis: direct imports by `lessons.py` and `lessons_adopt.py` and the verifier's closure-gap report.
- The existing manifest, deploy helper, and verifier remain the intended deployment contract; basis: their on-disk behavior and the operator's answered option 1 decision.
- The operator accepted the one-line harness growth and deployment path in `docs/history/questions/answered/2026-12-07-runtime-scripts-manifest-admission-net-growth.md`.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the manifest lists `lessons_shard.py` exactly once and the deployment verifier reports no closure gap or failed import probes.
- Scope: only the approved manifest admission changes repository behavior.

**Done when:**
- The manifest includes `lessons_shard.py` exactly once and the focused deployment-helper suite passes.

**Ship when:**
- [class: EXTERNAL_RELEASE_GATE] **Owner:** the execute-plan parent for this run, after the execution branch lands on `main` and before the run worktree is removed. **Action:** run `bash scripts/deploy_runtime_helpers.sh` from the primary checkout, then `scripts/py_guard.sh python3 scripts/verify_runtime_deployment.py --repo . --home "$HOME/.ai-playbook/scripts"`. **Closure condition:** the helper reports `OUTCOME: pass`; the verifier reports no closure gap and successful import probes for `lessons.py` and `lessons_adopt.py`. **Evidence sources:** Task 1's `scripts/runtime-scripts.list` admission plus both fresh command outputs, recorded in the run's post-landing deployment log and `manifest.md`. **Approval receipt:** exception confirmed by user in `docs/history/questions/answered/2026-12-07-runtime-scripts-manifest-admission-net-growth.md` (answer 1); item: deploy the admitted scripts to the runtime home; target/environment: `$HOME/.ai-playbook/scripts`; confirmation time/session: 2026-12-07, recorded in the answered decision file; why executable now: the repository-owned helper and runtime home are available locally; completion evidence: helper `OUTCOME: pass` and verifier probes of both commands.

## Review Scope

**Explicit must-fix:**
- `scripts/runtime-scripts.list` (Task 1)

**Task implementation:**
- `scripts/runtime-scripts.list` (Task 1)

**Run-only verification surfaces:**
- `scripts/test_deploy_runtime_helpers.py`
- `scripts/deploy_runtime_helpers.sh`
- `scripts/verify_runtime_deployment.py`

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m unittest discover -s scripts -p 'test_deploy_runtime_helpers.py'
```

## Tasks

### Task 1: Admit the lessons shard and deploy the runtime helpers

**Context:** The deploy manifest admits individual filenames, and the verifier checks that each admitted entry's local import closure is also admitted. `lessons.py` and `lessons_adopt.py` import `lessons_shard.py`; the approved answer selects a one-line manifest admission. Runtime-home deployment is a post-landing Ship when condition, run from the primary checkout.

**Files:**
- `scripts/runtime-scripts.list`
- `scripts/test_deploy_runtime_helpers.py` (run-only)
- `scripts/deploy_runtime_helpers.sh` (run-only)
- `scripts/verify_runtime_deployment.py` (run-only)

**Evidence:** The plan is defective if an admitted importer still has a missing sibling or the verifier can pass without probing both lessons commands.

- [x] Add `lessons_shard.py` once to `scripts/runtime-scripts.list`, alongside the existing lessons import-closure entries.
- [x] Run the focused deployment-helper suite; given the repository manifest and deploy-helper fixtures, expects the suite to pass, including its real-repository clean-deployment case.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-07-runtime-scripts-manifest-missing-lessons-shard.md`: deleted in the plan archive commit after the manifest admission landed and the focused deployment-helper suite passed.

## Disposition of question file

- Resolution: `Resolution: operator`
- Operator answer (verbatim): `"1"`
- Deciding commit: `e9dea80208327c46c095c3c020bb03ee7ff650fb` (answer-recording commit)
- Disposal: removed the plan and backlog paths from `for:`, leaving the answered file retained because it approves the runtime manifest admission.
