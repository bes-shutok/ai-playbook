# Plan: Remove Redundant Runtime Verifier Code

Backlog origin: docs/history/backlog/2026-10-21-runtime-verifier-design-simplification.md
Driving force: simplicity
Surface: scripts/verify_runtime_deployment.py
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-26-plan-review-runtime-verifier-design-simplification-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (b35f5d27807855f063650bac7ec784c7b93aed15)

## Terms

- `AST`: Python's abstract syntax tree, used here to read import statements.
- `ToolError`: the verifier exception whose message is formatted as a `tool_error` result.
- `UsageError`: the current parser-specific exception that this plan removes.
- `Closure scan`: the verifier's transitive scan for local script imports.
- `Runtime import probe`: the verifier's isolated import check for admitted scripts.

## Why

The backlog groups two mechanically redundant constructs with contract-bearing cleanup ideas. This plan isolates only the verified no-effect edits and preserves the verifier's deployment contract.

## Gist & Examples

TLDR: Remove two redundant constructs while preserving the verifier contract through simplicity.

Before:

- `Parser.error` raises `UsageError`, and `main` catches both `UsageError` and `ToolError` only to send them to the same `tool_error` handler.
- `imported_tops` filters empty names even though its AST construction cannot produce an empty top-level name.

After:

- `Parser.error` raises `ToolError` directly, with parser failures keeping their current text and `OUTCOME: tool_error` result.
- `imported_tops` returns the names its AST cases construct; relative imports still yield an empty list.

Edge cases: missing or invalid CLI arguments keep their current error behavior; relative imports remain outside the flat local-sibling scan. `--manifest`, `--mode`, the Python floor, pinned interpreter, closure scan, import probe, and deployer contract stay unchanged.

## Outcome

The verifier keeps its deployed contract with less redundant code.

- Parser failures still reach the same `tool_error` formatter and exit status.
- Closure scanning and runtime import probing preserve their existing behavior.
- No new test pins, checks, or runtime machinery are added.

Gate delta: no machinery added; merge the redundant parser-exception route into ToolError and remove the impossible empty-top-name filter; preserve parser refusals and their external result; existing review duties remain unchanged.

## Assumptions

- Assume Python 3.10+ remains the verifier floor; basis: `run` checks `sys.stdlib_module_names` and the deployment plan depends on that runtime requirement.
- Assume parser failures remain externally represented by the same message, exit 3, and `OUTCOME: tool_error`; basis: both current exception classes reach `tool_error`.
- Assume relative imports stay outside the flat sibling scan; basis: `imported_tops` already excludes nonzero `node.level` imports.
- Cause pass: the safe redundancies were bundled with behavior-bearing interfaces; a separate narrow task reaches that mixed-scope cause. The alternatives of removing the verifier or changing its contract are rejected by the completed deployment plan and the deployer's current flag usage.
Decision points requiring a grill: none remain.

## Standing constraints

- Keep `--manifest` and `--mode`, the Python 3.10+ floor, and pinned probe-interpreter selection.
- Keep the closure scan, import probe, deploy-mode refusal, check-mode advisory behavior, and deployer integration unchanged.
- Change only the two redundant constructs in `scripts/verify_runtime_deployment.py`; add no test files, test pins, or machinery.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: parser errors retain the existing text, exit 3, and `OUTCOME: tool_error`; the verifier preserves its current closure findings and mode outcomes.
- Maintainability: the duplicate exception route and impossible name filter are removed without adding code or changing the deployed contract.

**Done when:**

- The focused existing deploy-helper suite and the verifier check complete successfully after the change.
- Only `scripts/verify_runtime_deployment.py` changes in the implementation, and the required text and hygiene scans pass.

**Ship when:** None. No external prerequisite or release gate applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:**

- `scripts/verify_runtime_deployment.py` (Task 1)

**Tests:**

- No test files are changed or added; the existing deploy-helper suite is a validation command.

**Plan-related extension:** implementation and review may change files not listed above only when causally related to this plan, such as correcting a regression introduced by the two removals. Otherwise reject with a one-line reason.

**Out of scope; reject unless plan-related:**

- `scripts/deploy_runtime_helpers.sh`; no change is proposed to its verifier invocation or contract.
- Test helper refactors, new assertions, or other backlog cleanups.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_deploy_runtime_helpers.py -q
scripts/py_guard.sh python3 scripts/verify_runtime_deployment.py --repo . --home "$HOME/.ai-playbook/scripts" --mode check
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh --files scripts/verify_runtime_deployment.py
```

### Task 1: Remove the redundant verifier constructs

Context surface: the plan's Terms and this task; Standing constraints apply.

Files:

- `scripts/verify_runtime_deployment.py`

Primary class anchors:

- `Parser.error` in `scripts/verify_runtime_deployment.py`
- `imported_tops` in `scripts/verify_runtime_deployment.py`
- `main` in `scripts/verify_runtime_deployment.py`

Evidence:

- `main` maps both current exception types through `tool_error`.
- The AST cases in `imported_tops` construct only non-empty top-level names or no names.

- [x] Make `Parser.error` raise `ToolError`, remove `UsageError`, and catch `ToolError` in the parse-arguments branch before `run(args)`; given missing or invalid CLI arguments, expect the same error text, exit 3, and `OUTCOME: tool_error`. [class: IMPLEMENTATION_REQUIRED]
- [x] Remove the impossible falsy-name filter from `imported_tops`; given a plain or absolute import, expect the same non-empty top-level name, and given a relative import, expect no local sibling name. [class: IMPLEMENTATION_REQUIRED]
- [x] Run `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_deploy_runtime_helpers.py -q`, `scripts/py_guard.sh python3 scripts/verify_runtime_deployment.py --repo . --home "$HOME/.ai-playbook/scripts" --mode check`, `bash scripts/check-no-em-dash.sh touched`, and `bash scripts/scan-public-hygiene.sh --files scripts/verify_runtime_deployment.py`; expect the existing deployment contract and verifier outcomes to remain unchanged. [class: REPOSITORY_TEST] (receipt: all four commands exit 0 in the run worktree: pytest 28 passed; verifier `--mode check` `OUTCOME: pass` with 47 advisory violations, the worktree-placement shape; `check-no-em-dash.sh touched` exit 0; `scan-public-hygiene.sh --files` PASS; bad-argument and relative-import probes identical before and after the edit; probes run in the run worktree at head ed06f923f95ea with the Task 1 edit applied)
- [x] Commit the isolated code simplification as `refactor: remove redundant verifier code`. [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

Former backlog path: docs/history/backlog/2026-10-21-runtime-verifier-design-simplification.md (deleted by this landing on 2026-11-27).

- Executed by this plan: the dual exception classes (the `Parser.error` raise and the catch in `main`), and the impossible empty-top-name filter in `imported_tops`.
- Carried forward: every other item of the former row (the `--mode` axis, `resolve_interpreter`, the inert dedup in `run_probe`, the `hasattr` guard, the deployer header restatement, the overlapping test helpers) moves with its substance unchanged to docs/history/backlog/2026-11-27-runtime-verifier-design-simplification-remainder.md, because the landing deletes the former file and the items were re-triaged as current on 2026-11-25.
- Rejected ruling (review finding, Low, 2026-11-27): the suite has no repeatable witness for the closure scan's absolute from-import arm (phase 3 round 1), nor for the parser-error route and the relative-import exclusion (task 1 intermediate review). The gaps existed before this plan, which neither introduces nor worsens them. The only fix is a new test pin in `scripts/test_deploy_runtime_helpers.py`, the class the operator declined on 2026-11-23 for the same file (docs/history/backlog/rejected/2026-10-21-runtime-deployer-test-pin-gaps.md), and the meta freeze of 2026-11-22 admits a pin only with an incident from another project or an answered operator question. Evidence: `.ai-playbook/reviews/2026-11-27-runtime-verifier-design-simplification-code-review-r1.md` (with the from-import arm disabled the suite stays green while a fixture the verifier refuses passes clean). No backlog row was filed; the operator can overrule.
