---
worth: yes
reason: carried 2026-11-27 from the origin row the executed plan closed; the remaining items change the deployment contract or cross files, so none is a verified no-effect edit
where: scripts/verify_runtime_deployment.py
added: 2026-11-27
seen: 1
level: mechanism
---
# Backlog: runtime deployment verifier design simplifications, remaining items

Quarantine: 2026-10-27

Carried from docs/history/backlog/2026-10-21-runtime-verifier-design-simplification.md, which the landing of docs/history/plans/completed/2026-11-26-runtime-verifier-design-simplification-completed.md deletes after executing two of its items. Those two are not repeated here: the dual exception classes and the impossible empty-top-name filter in `imported_tops`.

## Problem

The verifier and its carrier still carry accepted non-blocking design debt. Each item is a simplification, not a behavior bug, but each changes observable behavior or crosses a file boundary, so it needs its own reviewed change:

- The verifier carries a needless `--mode` axis duplicating the deployer's own check contract: delete `--manifest` and `--mode`, exit 1 on any violation, and the deployer maps rc 1 to advisories in check mode.
- `resolve_interpreter` spends 30 lines and a 30s subprocess probe on a fact `sys.executable` already carries: replace with `sys.executable` plus its version string, and add OSError to `probe_one`'s except set.
- Inert named/remember dedup in `run_probe` (each entry is visited once per loop).
- Dead defensive guard: the `hasattr(sys, "stdlib_module_names")` check.
- The deployer header restates the verifier docstring; keep the integration facts and point at the docstring for the rest.
- Test helpers `assert_pass`/`assert_refused` overlap `assert_outcome` and never pin exactly-one-OUTCOME-line.

## Evidence

Line numbers re-derived 2026-11-27:

- `scripts/verify_runtime_deployment.py`: the `--manifest` argument at line 125, `--mode` at line 129, `resolve_interpreter` at line 234, `probe_one` at line 257, `run_probe` at line 296, the `hasattr` guard at line 367.
- `scripts/deploy_runtime_helpers.sh`: the header comment block runs from line 2 to line 64; the verifier contract restatement sits inside it, from about line 37.
- `scripts/test_deploy_runtime_helpers.py`: `assert_pass` at line 64, `assert_refused` at line 73, `assert_outcome` at line 82.

## Suggested fix

One simplification pass per item or per coherent group (the `--mode` axis together with the deployer mapping; `resolve_interpreter` together with the `probe_one` except set), each landing its deletions with the suite green and its contract change reviewed.

## Why not fixed now

The executed plan isolated only the verified no-effect edits. These items alter the CLI contract, the interpreter selection, the deployer, or the test helpers, which that plan placed out of scope.

## Why it keeps happening

Why chain: the simplification debt sits beside contract-bearing surfaces (symptom); removing it changes what the deployer or the consumer observes, so a no-effect plan cannot carry it (mechanism); the original row bundled mechanically redundant constructs with behavior-bearing cleanup ideas, and only the former have a zero-risk edit (cause).

## Source

Executed plan: docs/history/plans/completed/2026-11-26-runtime-verifier-design-simplification-completed.md (its disposition section). capture hygiene: scan-public-hygiene --files pass.
