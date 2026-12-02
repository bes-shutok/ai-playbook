# Plan: Simplify runtime deployment verifier CLI, interpreter lookup, probe dedup, deployer header, and test outcome helpers

Backlog origin: docs/history/backlog/2026-11-27-runtime-verifier-design-simplification-remainder.md
Driving force: simplicity + efficiency
Surface: scripts/verify_runtime_deployment.py, scripts/deploy_runtime_helpers.sh
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/verify_runtime_deployment.py:125, scripts/verify_runtime_deployment.py:234, scripts/verify_runtime_deployment.py:311, scripts/verify_runtime_deployment.py:367, scripts/deploy_runtime_helpers.sh:33, scripts/test_deploy_runtime_helpers.py:64
Lean claim: no machinery; harness non-test lines <= 0 (deletes redundant CLI flags, a 30-second subprocess version probe, inert deduplication, a dead Python-3.10 guard, duplicated header prose, and overlapping test helpers; net non-test harness lines shrink by roughly 65 lines)
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-runtime-verifier-design-simplification-remainder-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.75h
Executed: yes (43d60106312db1b48ae440b62a4f102dc2ed38f3)

## Terms

- `assert_outcome`: the shared test helper in `scripts/test_deploy_runtime_helpers.py` that verifies exit code and that stdout carries exactly one `OUTCOME: <value>` line at the final non-empty line.
- `closure_scan`: the transitive plain-import AST walk in `scripts/verify_runtime_deployment.py` that reports any unadmitted local sibling under `scripts/`.
- `deployer`: `scripts/deploy_runtime_helpers.sh`, the shell carrier that symlinks admitted scripts from `scripts/runtime-scripts.list` into the runtime home and runs `verify_runtime_deployment.py` post-walk.
- `manifest_entries`: the helper in `scripts/verify_runtime_deployment.py` that reads `scripts/runtime-scripts.list`, strips comments/blanks, maps `scripts/` prefixes to basenames, and deduplicates entries in order.
- `PROBE_CHILD_CODE`: the inline Python probe snippet in `scripts/verify_runtime_deployment.py` run inside each isolated `-I -S -B` child to import one module and assert every newly imported non-stdlib file resolves inside the probe root.
- `probe_one`: the helper in `scripts/verify_runtime_deployment.py` that spawns one isolated `python3 -I -S -B` child process to import an admitted `.py` entry from the materialized probe root and enforce module provenance.
- `py_guard.sh`: the repository memory-guard wrapper (`scripts/py_guard.sh`) that caps summed process-group RSS and child count for agent-initiated Python runs.
- `run_probe`: the function in `scripts/verify_runtime_deployment.py` that materializes verified canonical-linked files into a private temporary probe root and invokes `probe_one` for each admitted `.py` entry.
- `runtime home`: the flat directory (`$HOME/.ai-playbook/scripts` by default, overridden by `--home`) holding symlinks to admitted scripts from `scripts/runtime-scripts.list`.
- `verifier`: `scripts/verify_runtime_deployment.py`, the post-walk deployment verifier that checks import closure and isolated import provenance over the runtime home.

## Why

The verifier, deployer, and contract tests carry six pieces of dead or duplicated design debt. `scripts/verify_runtime_deployment.py` duplicates the deployer's `--check` mode through `--manifest`/`--mode`, spawns an extra 30-second-timeout subprocess (`resolve_interpreter`) for values `sys.executable` and `sys.version` already hold, runs inert deduplication in `run_probe` and a single-caller `remember()` helper, and checks `hasattr(sys, "stdlib_module_names")`. `scripts/deploy_runtime_helpers.sh` copies 28 lines of verifier internals into its header comment. `scripts/test_deploy_runtime_helpers.py` uses `assert_pass`/`assert_refused` helpers that do not verify a single final `OUTCOME:` line. Removing all six simplifies the boundary, saves a subprocess spawn per run, and tightens test assertions.

## Gist & Examples

TLDR: simplify `scripts/verify_runtime_deployment.py`, `scripts/deploy_runtime_helpers.sh`, and `scripts/test_deploy_runtime_helpers.py` by removing `--manifest`/`--mode`, `resolve_interpreter`, `remember()`/inert `run_probe` dedup, dead `stdlib_module_names` checks, duplicated deployer header prose, and overlapping test assertion helpers, advancing simplicity + efficiency.

Before: `verify_runtime_deployment.py` accepts `--manifest` and `--mode {deploy,check}` (duplicating the deployer's `--check` advisory mapping), spawns an extra subprocess (`resolve_interpreter`, 30s timeout) even though `probe_one` runs with `-I -S -B` (site-packages disabled), calls `remember(named, ...)` in `run_probe` even though `manifest_entries` already deduplicates entries, guards `hasattr(sys, "stdlib_module_names")`, and lets `OSError` escape `probe_one`. `deploy_runtime_helpers.sh` passes `--manifest`/`--mode` and repeats 28 lines of verifier internals in its header comment. `test_deploy_runtime_helpers.py` uses `assert_pass`/`assert_refused` (missing duplicate `OUTCOME:` lines) at 18 call sites.

After: `verify_runtime_deployment.py` accepts only `--repo` and `--home`, always reads `<repo>/scripts/runtime-scripts.list`, exits `1` (`OUTCOME: fail`) on any violation and `0` (`OUTCOME: pass`) on zero violations, uses `sys.executable` and `sys.version.split()[0]` directly with `OSError` caught in `probe_one`, deletes `remember()` (appending directly in `run_probe` and keeping a local `gaps = set()` in `closure_scan`), and drops the dead `stdlib_module_names` guard. `deploy_runtime_helpers.sh` invokes the verifier with `--repo` and `--home` only, maps verifier exit `1` **carrying `OUTCOME: fail`** to advisories (`OUTCOME: pass`, exit `0`) in `--check` mode while routing any crash (`rc != 0, 1` or `rc == 1` without `OUTCOME: fail`) to the skipped-verification advisory (and deploy-mode `"could not run"` error), and trims its header to integration facts pointing at the verifier docstring. `test_deploy_runtime_helpers.py` deletes `assert_pass`/`assert_refused` and uses a hardened `assert_outcome` everywhere.

Edge cases: in `--check` mode, the deployer checks BOTH `verify_rc == 1` AND an exact `OUTCOME: fail` line in verifier output before mapping violations to advisories, so a pre-`main()` Python `SyntaxError` or `ImportError` (which exits `1` with no `OUTCOME:` line) still triggers the skipped-verification advisory in `--check` mode and the `"could not run"` error banner in deploy mode; `closure_scan` retains a local `gaps = set()` check because multiple entrypoints can import the same unadmitted sibling; `probe_one` catches `OSError` separately from `TimeoutExpired` so a broken interpreter yields a named `probe-fail` reason; and standalone `verify_runtime_deployment.py` rejects removed `--manifest`/`--mode` flags with exit `3` (`OUTCOME: tool_error`) and `"unrecognized arguments"` on stderr.

### Concrete examples

1. **Deployer `--check` run against a runtime home with a closure gap or stale copy:** `deploy_runtime_helpers.sh --check` runs `python3 "$verifier" --repo "$canonical" --home "$RUNTIME_HOME"`; the verifier emits `verify-*` lines plus `OUTCOME: fail` and exits `1`; the deployer sees `verify_rc == 1` with `OUTCOME: fail`, strips `OUTCOME: fail`, prints the `verify-*` advisories and summary, and exits `0` with one final `OUTCOME: pass`.
2. **Deployer run when the verifier hits a tool error (`rc 3`) or Python startup crash (`rc 1` without `OUTCOME: fail`):** `--check` mode emits `advisory: deployment verification skipped: the verifier could not run (exit <rc>); run python3 <verifier> --repo <canonical> --home <runtime> for its evidence` and exits `0` with `OUTCOME: pass`; deploy mode emits `error: deployment verification could not run (verifier exit <rc>)`, forwards any non-`OUTCOME:` diagnostic lines, and exits `1` with `OUTCOME: fail`.
3. **Standalone verifier run:** `python3 scripts/verify_runtime_deployment.py --repo <repo> --home <home>` probes all admitted `.py` entries with `sys.executable -I -S -B` (no extra interpreter-discovery subprocess), exits `0` (`OUTCOME: pass`) on zero violations, `1` (`OUTCOME: fail`) on any violation, and `3` (`OUTCOME: tool_error`, stderr naming `unrecognized arguments`) if `--mode` or `--manifest` is passed.

## Outcome

All six remaining design simplifications from `docs/history/backlog/2026-11-27-runtime-verifier-design-simplification-remainder.md` land across the verifier, deployer, and contract test suite with strictly negative net harness lines and zero new machinery.

- `scripts/verify_runtime_deployment.py` drops `--manifest`, `--mode`, `resolve_interpreter`, `remember()` (plus inert `run_probe` dedup, keeping a local `gaps = set()` in `closure_scan`), and the `hasattr(sys, "stdlib_module_names")` check, uses `sys.executable` / `sys.version.split()[0]`, and catches `OSError` in `probe_one`.
- `scripts/deploy_runtime_helpers.sh` calls the verifier with `--repo` and `--home` only, maps verifier `rc 1` with `OUTCOME: fail` to advisories in `--check` mode while keeping `rc != 0, 1` and crash-`rc 1` (no `OUTCOME: fail`) as skipped-verification advisories / deploy errors, and replaces its 28-line verifier restatement header with concise integration facts plus a pointer to `scripts/verify_runtime_deployment.py`.
- `scripts/test_deploy_runtime_helpers.py` removes `assert_pass`/`assert_refused`, strengthens `assert_outcome` to pin single-occurrence final-line `OUTCOME:`, updates all 18 call sites, all 8 `run_verifier` call sites, and two stale docstrings/comments (`:634-635,879`), and adds regression tests covering `probe_one` `OSError`, removed `--mode`/`--manifest` flags, `--check` vs deploy handling of verifier `rc 3` and crash `rc 1`, and `assert_outcome` rejection of duplicate/non-final `OUTCOME:` lines.

Gate delta: none added; removes redundant CLI options, dead code, duplicated header prose, and weak test helpers across three existing files. No new gate, validator, receipt, seal, pin, ledger, or duty sentence is introduced.

## Assumptions

- Design input: `docs/history/backlog/2026-11-27-runtime-verifier-design-simplification-remainder.md` (origin row stays in place with `plan:` front matter at plan landing and is deleted when execution archives this plan).
- Repo-wide caller verification at `8ee878205`: `rg` over `agents/`, `scripts/`, `docs/maintenance/`, `projects/`, `README.md`, and `mise.toml` confirmed ONLY `scripts/deploy_runtime_helpers.sh` and `scripts/test_deploy_runtime_helpers.py` invoke `scripts/verify_runtime_deployment.py`; no other script, doc, or skill passes `--manifest` or `--mode`.
- Interpreter compatibility verified empirically at `8ee878205`: `probe_one` runs with `-I -S -B` (disabling site-packages), and probing all 37 admitted `.py` entries in `scripts/runtime-scripts.list` directly under bare `python3`'s `sys.executable` (`/opt/homebrew/opt/python@3.15/bin/python3.15`, Python 3.15.2) passed with `probed=37 violations=0`.
- Deduplication analysis: in `run_probe` (`lines 311-348`), `manifest_entries` already deduplicates `entries`; in `closure_scan` (`lines 171-222`), `unreadable` and `unparseable` are already once-per-`filename` via `visited`, leaving only `closure-gap` needing a local `gaps = set()` check, so `def remember(...)` can be deleted completely.
- Baseline measurements at `8ee878205` (with 60-day recurrence counts):
  - `scripts/verify_runtime_deployment.py`: 421 lines / 16,860 B (60-day recurrence count: 2)
  - `scripts/deploy_runtime_helpers.sh`: 255 lines / 10,161 B (60-day recurrence count: 1)
  - `scripts/test_deploy_runtime_helpers.py`: 946 lines / 42,836 B (baseline suite: `28 passed in 10.35s`; 16 `assert_pass` calls + 1 `def`, 2 `assert_refused` calls + 1 `def`, 8 `run_verifier` calls)
- Shared-seam check: zero open plans and zero live `exec/*` or `plan/*` branches touch any of these three files at `8ee878205`.

Decision points requiring a grill: none remain.

## Out of scope

- Modifying `scripts/runtime-scripts.list` or any script admitted by it beyond `verify_runtime_deployment.py`, `deploy_runtime_helpers.sh`, and `test_deploy_runtime_helpers.py`.
- Changing `PROBE_CHILD_CODE` provenance checks or ambient-env handling in untouched `run_carrier`/`run_verifier` helpers.

## Standing constraints

- Modify only `scripts/verify_runtime_deployment.py`, `scripts/deploy_runtime_helpers.sh`, and `scripts/test_deploy_runtime_helpers.py`. Do not add new files, scripts, or gates.
- Keep `scripts/verify_runtime_deployment.py` and `scripts/deploy_runtime_helpers.sh` strictly smaller than their baselines in both lines and bytes (enforced directly in `## Validation Commands` alongside a post-commit diff scope allowlist check over `agents/`, `scripts/`, and `AGENTS.md`).
- Preserve all 28 existing test behaviors in `scripts/test_deploy_runtime_helpers.py` (updating standalone `--mode check` tests to verify standalone `fail/1` plus deployer `--check` `pass/0`), plus add the new regression tests.
- Zero em-dashes in all three files (`CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file ...`), `bash -n scripts/deploy_runtime_helpers.sh`, `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`, and `scan-public-hygiene.sh --files` on all three files must exit 0.
- Wrap every agent-initiated Python command in `scripts/py_guard.sh` and run `pytest` via `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_deploy_runtime_helpers.py -q`.

## Documentation Impact Assessment

- Only inline script documentation changes: `scripts/verify_runtime_deployment.py`'s module docstring, `scripts/deploy_runtime_helpers.sh`'s header comment, and two stale test docstrings/comments in `scripts/test_deploy_runtime_helpers.py:634-635,879`.
- No skill file, `README.md`, or `projects/.ai-playbook/agent-runtime-layout.md` references `--manifest`, `--mode`, or `resolve_interpreter`, so no external documentation update is needed.

## Evaluation Criteria

**Quality dimensions:**
- Behavioral parity and crash discrimination: deploy mode fails (`rc 1`, `OUTCOME: fail`) on any violation or verifier failure (printing `"could not run"` whenever the verifier did not emit `OUTCOME: fail` on `rc 1`); `--check` mode maps verifier `rc 1` with `OUTCOME: fail` to advisories (`rc 0`, `OUTCOME: pass`) and maps `rc != 0, 1` or crash-`rc 1` (no `OUTCOME: fail`) to a skipped-verification advisory (`rc 0`, `OUTCOME: pass`); standalone verifier exits `0` on clean, `1` on violations, and `3` on usage/tool errors (including removed `--manifest`/`--mode`).
- Simplicity and efficiency: `resolve_interpreter`, `remember()`, inert `run_probe` dedup, dead `hasattr(sys, "stdlib_module_names")` guard, duplicated deployer header restatement, and overlapping `assert_pass`/`assert_refused` helpers are deleted; `probe_one` handles `OSError` cleanly; and `assert_outcome` pins both single occurrence and final-line position of `OUTCOME:`.
- Verification and hygiene: all contract tests pass (including new regression tests), `bash -n`, `check-no-em-dash.sh`, `scan-public-hygiene.sh`, real-repo deploy+verify smoke test, and the post-commit scope allowlist + line/byte shrink checks all exit 0.

**Done when:**
- Both tasks are checked `[x]` and all commands in `## Validation Commands` (including the post-commit scope allowlist check) exit 0.
- Both `scripts/verify_runtime_deployment.py` and `scripts/deploy_runtime_helpers.sh` shrink strictly below their baseline line and byte counts, and no file outside the three declared paths changes under `agents/`, `scripts/`, or `AGENTS.md`.

## Review Scope

- `scripts/verify_runtime_deployment.py`
- `scripts/deploy_runtime_helpers.sh`
- `scripts/test_deploy_runtime_helpers.py`

## Implementation Tasks

### Task 1: Simplify `verify_runtime_deployment.py` internals (`sys.executable`, `probe_one` `OSError`, delete `remember()`, dead `stdlib_module_names` guard) and test `probe_one` `OSError`

**Files:** `scripts/verify_runtime_deployment.py`, `scripts/test_deploy_runtime_helpers.py`

**Specification:**
1. **Replace `resolve_interpreter()` with `sys.executable` + version string (`scripts/verify_runtime_deployment.py:234-255,385-392`):** delete `resolve_interpreter()` and the `if interpreter is None:` block in `run()`; set `interpreter = sys.executable` and `version = sys.version.split()[0]` directly in `run()`; update the module docstring lines 28-29 to say `"the running interpreter"` instead of `"the repo's pinned validator interpreter preferred"`.
2. **Catch `OSError` in `probe_one()` (`scripts/verify_runtime_deployment.py:257-282`):** add `except OSError as exc:` right after `except subprocess.TimeoutExpired:` returning `"the probe child could not start: %s" % exc` so an unlaunchable interpreter returns a `probe-fail` reason string instead of raising an uncaught exception.
3. **Delete `remember()` and remove inert `run_probe` / `closure_scan` dedup (`scripts/verify_runtime_deployment.py:164-222,311-348`):**
   - Delete `def remember(...)` (`lines 164-168`).
   - In `run_probe()`, delete `named = set()` and replace its four `remember(named, violations, ...)` calls (`canonical-missing`, `home-absent`, `not-canonical`, `unreadable`) with direct `violations.append((...))`.
   - In `closure_scan()`, append directly to `violations` for `unreadable` and `unparseable` (already once-per-`filename` via `visited`), and replace `named` + `remember(...)` on `closure-gap` with a local `gaps = set()` check (`if sibling not in admitted and sibling not in gaps: gaps.add(sibling); violations.append(...)`).
4. **Remove dead `hasattr(sys, "stdlib_module_names")` guard (`scripts/verify_runtime_deployment.py:367-370`):** delete the `if not hasattr(sys, "stdlib_module_names"):` check in `run()` and remove `an interpreter without sys.stdlib_module_names,` from the module docstring (lines 50-51).
5. **Add `probe_one` `OSError` and multi-importer `closure-gap` deduplication tests (`scripts/test_deploy_runtime_helpers.py`):** import `verify_runtime_deployment` (from `SCRIPTS_DIR`), create an existing `probe_scripts` directory under `self.tmp` (so `OSError` fires on the missing interpreter path rather than a missing `cwd`), call `probe_one(str(missing_interpreter), probe_scripts, "stub.py")`, and assert the returned string is non-None and contains both `"the probe child could not start"` and the missing interpreter path (or filename). Also add a multi-importer `closure-gap` deduplication test where two admitted entrypoints both import the same unadmitted local sibling (e.g., `shared_gap.py`) and assert `violation_names(proc, "closure-gap") == ["shared_gap.py"]` (exact length 1).

**Observable acceptance witness:**
- `scripts/verify_runtime_deployment.py` defines no `resolve_interpreter` and no `remember`, has no `hasattr(sys, "stdlib_module_names")`, deduplicates `closure-gap` with local `gaps` in `closure_scan` (never in `run_probe`), catches `OSError` in `probe_one`, and passes `scripts/test_deploy_runtime_helpers.py` (including the new `probe_one` `OSError` and multi-importer `closure-gap` deduplication tests, `>= 30 passed`).

**Checklist:**
- [x] Delete `resolve_interpreter()` and its `None` guard in `scripts/verify_runtime_deployment.py`, using `sys.executable` and `sys.version.split()[0]` directly
- [x] Add `except OSError as exc:` to `probe_one()` returning `"the probe child could not start: %s" % exc`
- [x] Delete `def remember(...)`, append directly in `run_probe()` and `closure_scan()` `unreadable`/`unparseable`, and keep local `gaps = set()` for `closure-gap`
- [x] Delete the dead `hasattr(sys, "stdlib_module_names")` check in `run()` and update the docstring lines 28-29 and 50-51
- [x] Add the `probe_one` `OSError` test (with an existing `probe_scripts` directory) and multi-importer `closure-gap` deduplication test in `scripts/test_deploy_runtime_helpers.py` and run pytest to confirm all tests pass

### Task 2: Retire `--manifest`/`--mode` CLI axis across verifier, deployer, and tests; trim deployer header restatement; unify test outcome helpers

**Files:** `scripts/verify_runtime_deployment.py`, `scripts/deploy_runtime_helpers.sh`, `scripts/test_deploy_runtime_helpers.py`

**Specification:**
1. **Remove `--manifest` and `--mode` from `scripts/verify_runtime_deployment.py` (`lines 5-7, 48-51, 120-130, 373-377, 400-404`):**
   - Delete `--manifest` and `--mode` arguments from `build_parser()`, leaving only `--repo` and `--home`.
   - In `run()`, always resolve `manifest = repo / "scripts" / "runtime-scripts.list"` and change `if args.mode == "deploy" and violations:` to `if violations:` (always exit `1` with `OUTCOME: fail` on any violation, `0` with `OUTCOME: pass` on zero violations).
   - Update the module docstring (lines 5-7, 48-51) to drop `mode`, check-mode exit `0`, and `--manifest` wording, documenting the single contract (`0` pass, `1` violations, `3` tool_error).
2. **Update `scripts/deploy_runtime_helpers.sh` invocation, sentinel-guarded exit mapping, and header (`lines 33-60, 232-255`):**
   - Line 233: invoke `verify_out="$(python3 "$verifier" --repo "$canonical" --home "$RUNTIME_HOME" 2>&1)" || verify_rc=$?` (dropping `--manifest "$manifest" --mode "$MODE"`).
   - Lines 236-255: classify `verify_rc == 1` as a normal violation run ONLY when `verify_out` contains an exact `OUTCOME: fail` line (`verifier_reported_fail=0; if [ "$verify_rc" -eq 1 ] && printf '%s\n' "$verify_out" | grep -qx 'OUTCOME: fail'; then verifier_reported_fail=1; fi`).
     - When `verify_rc -eq 0` OR (`MODE = "check"` AND `verifier_reported_fail -eq 1`): print `$verify_lines` (if non-empty), emit `OUTCOME: pass`, exit `0`.
     - Otherwise when `MODE = "check"` (any `rc != 0, 1`, or `rc == 1` without `OUTCOME: fail` such as a Python startup crash): emit `advisory: deployment verification skipped: the verifier could not run (exit $verify_rc); run python3 $verifier --repo $canonical --home $RUNTIME_HOME for its evidence` (no `--mode check`), emit `OUTCOME: pass`, exit `0`.
     - Otherwise (`MODE = "deploy"`): when `verifier_reported_fail -ne 1`, print `error: deployment verification could not run (verifier exit $verify_rc)`; print `$verify_lines` (if non-empty), emit `OUTCOME: fail`, exit `1`.
   - Lines 33-60: replace the 28-line verifier-internals restatement with concise integration facts (~10 lines): adjacent realpath lookup (never from runtime home), `--repo`/`--home` invocation, deploy vs check exit-code mapping (verifier `rc 1` with `OUTCOME: fail` mapped to advisories in check mode; missing verifier, `rc != 0, 1`, or crash-`rc 1` mapped to skipped advisory in check mode and failure in deploy mode), `OUTCOME:` line stripping, and a direct pointer to `scripts/verify_runtime_deployment.py`'s docstring for scan, probe, and per-class remedy details.
3. **Unify test outcome helpers and update/extend tests in `scripts/test_deploy_runtime_helpers.py`:**
   - Strengthen `assert_outcome(proc, outcome, code)` (`lines 82-92`) to assert BOTH `outcome_lines == ["OUTCOME: %s" % outcome]` AND `bool(lines) and lines[-1] == "OUTCOME: %s" % outcome` (matching its docstring `"Exactly one final OUTCOME line"`).
   - Delete `assert_pass` (`lines 64-70`) and `assert_refused` (`lines 73-79`) and replace all 16 `assert_pass(...)` call sites with `assert_outcome(..., "pass", 0)` and both `assert_refused(...)` call sites with `assert_outcome(..., "tool_error", 3)` (18 call sites total).
   - Update all 8 `run_verifier(...)` call sites to drop `--mode` and clean up stale docstrings/comments (`lines 634-635, 879`):
     - Remove `"--mode", "deploy"` from the 6 deploy-mode `run_verifier` calls (`lines 488, 645, 682, 757, 880, 937`) and update comment line 879 (`# Standalone verifier:`).
     - Update `test_unadmitted_broken_sibling_remedy_is_restore_only` (`line 564`) and the second leg of `test_stale_regular_file_copy_is_named_not_canonical_and_never_executed` (`line 656`, updating docstring lines 634-635): assert standalone `run_verifier("--repo", canonical, "--home", runtime)` exits `1` (`OUTCOME: fail`) with the violation and remedy (and zero marker creation), AND `run_carrier("--check", "--repo", canonical, "--home", runtime, cwd=self.tmp)` exits `0` (`OUTCOME: pass`) with the same violation advisory and remedy (and zero marker creation).
   - Add regression tests verifying:
     1. **Removed flags rejected:** against a valid, clean deployed `--repo canonical --home runtime` fixture (passing standalone `run_verifier` with `OUTCOME: pass` / `0`), passing `--mode deploy`, `--mode check`, or `--manifest <path>` each satisfies `assert_outcome(proc, "tool_error", 3)` and prints `"unrecognized arguments"` plus the rejected flag token (`--mode` or `--manifest`) on `proc.stderr`.
     2. **Verifier `rc 3` and crash-`rc 1` handling (plus normal `rc 1` banner suppression):** using a temp copy of `deploy_runtime_helpers.sh` beside (a) a stub verifier printing `error: simulated verifier failure` + `OUTCOME: tool_error` and exiting `3`, and (b) a crash stub raising a startup error / exiting `1` without `OUTCOME: fail`: in both cases `--check` mode prints `advisory: deployment verification skipped: the verifier could not run` naming `(exit 3)` / `(exit 1)`, omits `--mode check`, omits raw stub output, and passes `assert_outcome(proc, "pass", 0)`; deploy mode prints `error: deployment verification could not run`, forwards the diagnostic line (stripping `OUTCOME: tool_error`), and passes `assert_outcome(proc, "fail", 1)`. Also assert `self.assertNotIn("could not run", proc.stdout)` on a normal deploy-mode violation run (for example `test_closure_gap_refusal_names_member_and_is_post_walk`) where the verifier exits `1` with `OUTCOME: fail`.
     3. **`assert_outcome` strictness:** `assert_outcome` raises `AssertionError` on duplicate `OUTCOME:` lines and on trailing stdout lines after `OUTCOME:`.

**Observable acceptance witness:**
- `verify_runtime_deployment.py` contains no `--manifest`, `--mode`, `resolve_interpreter`, `remember`, or `stdlib_module_names` guard and shrinks strictly below 421 lines / 16,860 B; `deploy_runtime_helpers.sh` passes only `--repo` and `--home`, checks `OUTCOME: fail` alongside `verify_rc == 1`, passes `bash -n`, and shrinks strictly below 255 lines / 10,161 B; `test_deploy_runtime_helpers.py` contains zero `assert_pass`/`assert_refused` occurrences, passes all existing and new tests (`>= 32 passed`), and real-repo deploy + check + standalone verify pass cleanly.

**Checklist:**
- [x] Remove `--manifest` and `--mode` from `scripts/verify_runtime_deployment.py` parser, `run()`, and module docstring
- [x] Update `scripts/deploy_runtime_helpers.sh` verifier invocation, `OUTCOME: fail`-guarded check-mode `rc 1` advisory mapping, non-violation skip hint (no `--mode check`), and trimmed header comment
- [x] Harden `assert_outcome`, delete `assert_pass` and `assert_refused`, update all 18 call sites, all 8 `run_verifier` call sites, and stale docstrings/comments (`:634-635,879`), and add the 3 contract regression tests in `scripts/test_deploy_runtime_helpers.py`
- [x] Run the working-tree checks and pytest in `## Validation Commands`, commit the task edits, then run the post-commit diff scope allowlist block and confirm all checks exit 0

## Validation Commands

```bash
set -euo pipefail

REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"

expect_no_match() {
  local pattern="$1" file="$2" rc=0
  grep -nE -- "$pattern" "$file" || rc=$?
  case "$rc" in
    1) return 0 ;;
    0) echo "FAIL: forbidden pattern '$pattern' found in $file" >&2; return 1 ;;
    *) echo "FAIL: grep error (rc=$rc) on $file" >&2; return "$rc" ;;
  esac
}

# Task 1 & Task 2: verify_runtime_deployment.py structural pins
expect_no_match 'def resolve_[i]nterpreter' scripts/verify_runtime_deployment.py
expect_no_match 'def [r]emember\(' scripts/verify_runtime_deployment.py
expect_no_match 'stdlib_module_[n]ames.*3\.10|hasattr\(sys, "stdlib_module_[n]ames"\)' scripts/verify_runtime_deployment.py
expect_no_match '"--[m]anifest"|"--[m]ode"' scripts/verify_runtime_deployment.py
expect_no_match 'args\.[m]ode|args\.[m]anifest' scripts/verify_runtime_deployment.py
awk '/^def probe_one\(/{f=1; next} /^def /{f=0} f' scripts/verify_runtime_deployment.py | grep -qF 'except OSError'
awk '/^def probe_one\(/{f=1; next} /^def /{f=0} f' scripts/verify_runtime_deployment.py | grep -qF 'the probe child could not start'
awk '/^def run\(/{f=1; next} /^def /{f=0} f' scripts/verify_runtime_deployment.py | grep -qF 'sys.executable'
awk '/^def run\(/{f=1; next} /^def /{f=0} f' scripts/verify_runtime_deployment.py | grep -qF 'sys.version.split()[0]'
awk '/^def run_probe\(/{f=1; next} /^def /{f=0} f' scripts/verify_runtime_deployment.py | { ! grep -qF 'named = set()'; }
awk '/^def closure_scan\(/{f=1; next} /^def /{f=0} f' scripts/verify_runtime_deployment.py | grep -qF 'gaps = set()'
test "$(wc -l < scripts/verify_runtime_deployment.py)" -lt 421
test "$(wc -c < scripts/verify_runtime_deployment.py)" -lt 16860

# Task 2: deploy_runtime_helpers.sh structural & syntax pins
bash -n scripts/deploy_runtime_helpers.sh
expect_no_match '--[m]anifest|--[m]ode' scripts/deploy_runtime_helpers.sh
grep -qF "grep -qx 'OUTCOME: fail'" scripts/deploy_runtime_helpers.sh
grep -qF 'verify_runtime_deployment.py' scripts/deploy_runtime_helpers.sh
test "$(wc -l < scripts/deploy_runtime_helpers.sh)" -lt 255
test "$(wc -c < scripts/deploy_runtime_helpers.sh)" -lt 10161

# Task 1 & Task 2: test_deploy_runtime_helpers.py structural pins
expect_no_match 'def assert_[p]ass\(|def assert_[r]efused\(|assert_[p]ass\(|assert_[r]efused\(' scripts/test_deploy_runtime_helpers.py
grep -qF 'the probe child could not start' scripts/test_deploy_runtime_helpers.py
grep -qF 'unrecognized arguments' scripts/test_deploy_runtime_helpers.py

# Focused pytest suite (must run via test venv under py_guard.sh)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" \
  scripts/py_guard.sh python3 -m pytest scripts/test_deploy_runtime_helpers.py -q

# Live real-repo smoke check (deploy, check, standalone verify against a fresh temp home)
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT
bash scripts/deploy_runtime_helpers.sh --repo "$REPO" --home "$TMP_HOME"
bash scripts/deploy_runtime_helpers.sh --check --repo "$REPO" --home "$TMP_HOME"
scripts/py_guard.sh python3 scripts/verify_runtime_deployment.py --repo "$REPO" --home "$TMP_HOME"

# Repo gates: em-dash hygiene and public hygiene (all 3 files fail-closed)
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file \
  scripts/verify_runtime_deployment.py \
  scripts/deploy_runtime_helpers.sh \
  scripts/test_deploy_runtime_helpers.py
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh --files \
  scripts/verify_runtime_deployment.py \
  scripts/deploy_runtime_helpers.sh \
  scripts/test_deploy_runtime_helpers.py

# Post-commit scope allowlist check (branch-agnostic: resolves base_branch from .ai-playbook/facts.md)
git diff --quiet -- agents/ scripts/ AGENTS.md
git diff --cached --quiet -- agents/ scripts/ AGENTS.md
test -z "$(git ls-files --others --exclude-standard -- agents/ scripts/ AGENTS.md)"
BASE_REF="$(awk -F'"' '/^base_branch[[:space:]]*=/{print $2; exit}' .ai-playbook/facts.md)"
test -n "$BASE_REF"
BASE_SHA="$(git merge-base "$BASE_REF" HEAD)"
test "$BASE_SHA" != "$(git rev-parse HEAD)"
CHANGED_HARNESS="$(git diff --name-only "$BASE_SHA"..HEAD -- agents/ scripts/ AGENTS.md)"
test -n "$CHANGED_HARNESS"
while IFS= read -r changed_path; do
  case "$changed_path" in
    scripts/verify_runtime_deployment.py|scripts/deploy_runtime_helpers.sh|scripts/test_deploy_runtime_helpers.py) ;;
    *) echo "FAIL: out-of-scope harness edit: $changed_path" >&2; exit 1 ;;
  esac
done <<< "$CHANGED_HARNESS"
```

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-27-runtime-verifier-design-simplification-remainder.md` (closed and deleted 2026-12-03 in this archive commit; landed across `scripts/verify_runtime_deployment.py` 421->373 lines / 16860->15070 B, `scripts/deploy_runtime_helpers.sh` 255->243 lines / 10161->9208 B, and `scripts/test_deploy_runtime_helpers.py` 33 passed + 5 subtests; net non-test harness delta -60 lines / -2743 B).

## Disposition of question file

- `Resolution: lean` (no question file under `docs/history/questions/` referenced this plan or its backlog origin; no operator answer required; deciding commit recorded in the landing commit message).
