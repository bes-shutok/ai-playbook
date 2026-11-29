# Plan: Main-checkout facts fallback for plan readiness in worktrees

Backlog origin: docs/history/backlog/2026-11-29-plan-readiness-worktree-facts-resolution.md
Driving force: automation + efficiency
Surface: scripts/plan_readiness.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-29-plan-readiness-worktree-facts-resolution.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-plan-readiness-worktree-facts-resolution-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 1h
Executed: yes (d1d443e71 pre-squash tip)

## Terms

- readiness gate: `scripts/plan_readiness.py`, the repository's plan certification check.
- facts document: the gitignored `.ai-playbook/facts.md` file whose opening TOML block carries repository path keys such as `reviews_dir`.
- start checkout: the git checkout containing the plan operand (or the process working directory when the plan is outside a git checkout), resolved by `git rev-parse --show-toplevel`.
- main checkout: the repository's primary checkout, returned as the first `worktree <path>` line of `git worktree list --porcelain` (the same idiom used by `scripts/done_run.sh` and `scripts/land_squash.sh`).
- linked worktree: a secondary checkout created by `git worktree add`; because `.ai-playbook/` is gitignored, a fresh linked worktree owns no `.ai-playbook/facts.md`.
- checkout-anchored resolution: resolving a relative `reviews_dir` value against the root of the checkout whose `.ai-playbook/facts.md` supplied it, instead of against process CWD.

## Why

Every full-mode `scripts/plan_readiness.py` invocation inside a fresh linked worktree fails with `readiness FAILED: reviews_dir is missing or not a directory` (exit 3) because `scripts/plan_readiness.py:183` reads `.ai-playbook/facts.md` only from `_repo_root()` (the worktree toplevel, where the gitignored file is absent) and calls `facts_paths.resolve_toml_key` (which resolves relative paths against process CWD instead of the owning checkout root). Every authoring run pays a diagnosis round and passes `--reviews-dir` by hand. The operator approved Option 1 (`answer: "1"`) to fall back to the main checkout's configuration when the worktree owns none.

## Gist & Examples

TLDR: `scripts/plan_readiness.py` falls back to the main checkout's `.ai-playbook/facts.md` when the start checkout has no `reviews_dir` configuration, and anchors relative `reviews_dir` values at the checkout that supplied them, removing the recurring worktree certification stop (automation + efficiency).

Before: inside a fresh linked worktree with no `.ai-playbook/facts.md`, `python3 scripts/plan_readiness.py docs/history/plans/2026-11-29-demo.md` exits 3 with `readiness FAILED: reviews_dir is missing or not a directory` unless `--reviews-dir <primary>/.ai-playbook/reviews` is supplied by hand.

After: the same command reads `reviews_dir` from the main checkout's `.ai-playbook/facts.md`, anchors relative values such as `.ai-playbook/reviews/` at the main checkout root, locates the review record, and exits 0 with `OUTCOME: pass` with no extra flag.

Edge cases: `--reviews-dir` still overrides everything; a linked worktree that owns its own `.ai-playbook/facts.md` with `reviews_dir` keeps its local resolution (and an explicit nonexistent local `reviews_dir` still fails closed with exit 3 rather than silently falling back); a linked worktree whose `.ai-playbook/facts.md` omits `reviews_dir` falls back to the main checkout; absolute or tilde-prefixed `reviews_dir` values expand without double-anchoring; invoking the gate from a subdirectory anchors relative paths at the owning checkout root instead of CWD; non-git directories, missing git, timeouts, and missing `reviews_dir` in both checkouts still exit 3 with `OUTCOME: tool_error`.

## Outcome

Full-mode plan readiness certification works inside fresh linked worktrees with no manual `--reviews-dir` flag while preserving local worktree overrides and fail-closed errors.

- `scripts/plan_readiness.py` resolves `reviews_dir` through `facts_paths.resolve_toml_key_raw` with checkout-anchored relative-path resolution, checking the start checkout first and falling back to the main checkout (`git worktree list --porcelain`, first `worktree ` entry) when the start checkout has no `facts.md` or no `reviews_dir` key.
- `scripts/facts_paths.py` stays byte-unchanged.
- `scripts/test_plan_readiness.py` pins linked-worktree fallback, local worktree override, fail-closed local misconfiguration, missing key in worktree facts, absolute/tilde paths, subdirectory invocation, and missing-in-both tool error.

Gate delta: runtime resolution repair on existing machinery (`scripts/plan_readiness.py`), priced as permanent harness growth approved by operator decision `docs/history/questions/2026-11-29-plan-readiness-worktree-facts-resolution.md` (`answer: "1"`, Option 1); no new gate, CLI flag, schema field, refusal class, or blocking review step; exit codes (0 pass, 1 fail, 3 tool_error) and refusal wording stay unchanged.

## Assumptions

- assume `git worktree list --porcelain`'s first `worktree <path>` line always names the main checkout for a linked worktree; basis: verified git contract and existing repository idiom in `scripts/done_run.sh` (commit `2a08b3756`) and `scripts/land_squash.sh:49`.
- assume `scripts/facts_paths.py` stays byte-unchanged; basis: `facts_paths.resolve_toml_key_raw` already exists as the single TOML parser used by `execute_plan_runtime.py`, `cause_check.py`, `invocation_telemetry.py`, and `check_run_continuity.py` for checkout-anchored lookups, and Option 1 explicitly scopes the change to the gate script.
- assume `--pre-round` continues to skip `reviews_dir` resolution unchanged; basis: `scripts/plan_readiness.py:179`.

Decision points requiring a grill: scope in `plan_readiness.py` not `facts_paths.py`: `facts_paths.py` serves six other callers with strict selftests and documents that callers anchor `resolve_toml_key_raw` at their chosen root, and Option 1 names "a few added lines in the gate script", affects Task 1; start checkout derived from the plan operand's checkout with CWD fallback: `cause_gate` (`scripts/plan_readiness.py:79`) already resolves the git toplevel from `plan.parent`, so anchoring `reviews_dir` resolution at the plan operand's checkout (falling back to process CWD when the plan is outside a git repo) makes `plan_readiness.py <worktree-plan>` consistent regardless of caller CWD, affects Task 1

## Standing constraints

- Clear technical English per `docs/AGENTS.md`; new lines carry no em dash.
- Every Python test or script run uses `scripts/py_guard.sh`.
- `scripts/facts_paths.py` is frozen for this plan.
- Existing exit codes (0, 1, 3), `OUTCOME:` stdout contract, and `--reviews-dir` / `--pre-round` CLI flags stay unchanged.

## Evaluation Criteria

**Quality dimensions:**
- correctness: linked worktree without `.ai-playbook/facts.md` resolves relative `reviews_dir` from the main checkout and certifies `ready=yes` with exit 0; linked worktree with its own `reviews_dir` uses its own checkout and fails closed on local misconfiguration.
- path hygiene: relative `reviews_dir` values anchor at the checkout whose `facts.md` supplied them (never process CWD); absolute and `~`-prefixed values expand cleanly without double-anchoring.
- resilience: non-git checkouts, git subprocess failures/timeouts, and absent `reviews_dir` in both checkouts degrade cleanly to the existing exit-3 `tool_error` without unhandled exceptions.
- compatibility: all existing tests in `scripts/test_plan_readiness.py` and the full required test suite stay green.

**Done when:**
- The new fixture tests in `scripts/test_plan_readiness.py` pass under `scripts/py_guard.sh`.
- `mise run test:required` passes.
- `bash scripts/check-no-em-dash.sh touched` and `python3 scripts/skill_text_budget.py --check` pass.

**Ship when:**
- None; repository local. The next worktree-side readiness run uses the fallback automatically.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/plan_readiness.py` (Task 1)

**Tests:**
- `scripts/test_plan_readiness.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/facts_paths.py`; frozen leaf module (Standing constraints).
- `scripts/done_run.sh`, `scripts/cause_check.py`, and other `facts_paths` callers; outside the operator-approved Option 1 gate-script scope.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m unittest discover -s scripts -p test_plan_readiness.py -q
bash scripts/check-no-em-dash.sh touched
python3 scripts/skill_text_budget.py --check
mise run test:required
```

### Task 1: Main-checkout facts fallback and checkout-anchored reviews_dir resolution

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/plan_readiness.py`
- `scripts/test_plan_readiness.py`

Primary class anchors:
- `_repo_root` and `main` in `scripts/plan_readiness.py`
- `PlanReadinessTests` in `scripts/test_plan_readiness.py`

- [x] Add a helper in `scripts/plan_readiness.py` (e.g. `_resolve_reviews_dir(plan_path: Path) -> Path | None`) and a primary-checkout lookup helper (`_primary_root(checkout_root: Path) -> Path | None` parsing the first `worktree <path>` line from `git -C <checkout_root> worktree list --porcelain` with `timeout=5`, returning `None` on git failure/timeout/non-git) that: (1) derives `checkout_root` via `git -C <start> rev-parse --show-toplevel` starting from `plan_path.parent` (or `plan_path` when it is a directory) when inside a git checkout, falling back to process CWD's toplevel or `Path.cwd().resolve()`; (2) reads `raw = facts_paths.resolve_toml_key_raw(checkout_root, "reviews_dir")`, and if `raw is not None`, resolves `Path(raw).expanduser()` anchored at `checkout_root` when relative (or `.resolve()` directly when absolute); (3) when `raw is None`, resolves `primary_root = _primary_root(checkout_root)` and, if `primary_root is not None` and `primary_root != checkout_root`, reads `raw = facts_paths.resolve_toml_key_raw(primary_root, "reviews_dir")` and anchors relative values at `primary_root`; (4) returns `None` if neither checkout provides `reviews_dir`. Update `main` to call this helper when `--reviews-dir` is omitted, keeping `--reviews-dir` override precedence and the existing exit-3 `OUTCOME: tool_error` check intact, and update the module docstring's `{reviews_dir}` sentence to document the main-checkout fallback: given a fixture linked worktree with no `.ai-playbook/facts.md` and a main checkout whose `.ai-playbook/facts.md` declares `reviews_dir = ".ai-playbook/reviews/"` containing a `ready=yes` review record, expects `plan_readiness.py <worktree-plan>` (no `--reviews-dir`) to exit 0 with `OUTCOME: pass` [class: IMPLEMENTATION_REQUIRED]
- [x] Add fixture tests in `scripts/test_plan_readiness.py` covering every resolution branch: (a) linked worktree with no `.ai-playbook/facts.md` falls back to the main checkout's relative `reviews_dir` and exits 0 (`OUTCOME: pass`); (b) linked worktree whose `.ai-playbook/facts.md` defines other keys without `reviews_dir` falls back to the main checkout and exits 0; (c) linked worktree with its own `.ai-playbook/facts.md` setting `reviews_dir` uses the worktree's own directory (even when the main checkout has a different verdict), and when that local `reviews_dir` points to a nonexistent directory it fails closed with exit 3 (`OUTCOME: tool_error`) instead of silently falling back; (d) explicit `--reviews-dir` still overrides both checkouts; (e) invoking the gate from a subdirectory inside the checkout resolves a relative `reviews_dir` against the owning checkout root rather than process CWD, and an absolute `reviews_dir` in the main checkout's `facts.md` resolves without double-anchoring; (f) missing `reviews_dir` in both worktree and main checkout exits 3 (`OUTCOME: tool_error`) [class: REPOSITORY_TEST]
- [x] Run → expect RED: the new linked-worktree and subdirectory fixture tests fail on the current `_repo_root()` + `resolve_toml_key` code [class: REPOSITORY_TEST]
- [x] Write minimal implementation
- [x] Run → expect GREEN: `scripts/test_plan_readiness.py` passes under `scripts/py_guard.sh`, and `mise run test:required` passes [class: REPOSITORY_TEST]
- [x] Commit: `fix: fall back to main-checkout facts for worktree plan readiness`
