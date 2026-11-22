---
worth: yes
reason: surface seen count 3; cause-level row per the recurrence rule (no open row shares the cause)
where: scripts/test_py_guard.py
added: 2026-11-24
seen: 3
level: cause
---
# Backlog: py_guard suite carries a second guard launch path outside the ambient-neutralization helper

## Skill/step

`scripts/test_py_guard.py` (test-suite hermeticity; the suite wraps every run through `scripts/py_guard.sh`).

## Observed versus expected

Observed: the suite launches the guard through two paths. `run_guard` (the launcher used by the stdin pins and the baseline argv-fed checks) neutralizes ambient variables before launch (AI_PLAYBOOK_GUARD_DEBUG, BASH_ENV, SHELLOPTS, PYTHONVERBOSE; r1/r2 review folds 2026-11-24), but `test_signal_trap_kills_group_on_sigterm` launches via a raw `subprocess.Popen` that inherits `os.environ` wholesale (line ~246). The signal pin's assertions are output-tolerant, so noise-only ambients stay green there, but a live-verified exit-bomb `BASH_ENV` (a startup file containing `exit 7`) aborts the non-interactive guard bash at startup with rc 7 and the pin false-reds with the misleading message "guarded child and grandchild never became visible to pgrep" instead of an ambient-startup diagnostic. Expected: one shared, single-homed launch environment so every guard launch path carries the same neutralization and the rationale lives beside the mechanism.

## Mechanism

The signal pin predates the ambient-pop mechanism (both are baseline surfaces; the pops were added by the stdin-forwarding plan's review folds 2026-11-24 and refined to the wrapped command's interpreter family). A second, independent launch path never picked the mechanism up, so the suite's hermeticity depends on which launch path a check uses rather than on the suite itself.

## Expected

One `guard_env()` helper (dict(os.environ) + the same pop tuple) used by both `run_guard` and the signal-trap pin's `Popen`, so the neutralization is single-homed and a future ambient class is patched once.

## Suggested correction

Extract the pop loop into `guard_env()`; launch the signal-trap pin's `Popen` with `env=guard_env()`; keep `run_guard` on the same helper. Add no new pinned variable beyond the four recorded ones without a probe-backed witness.

## Why it keeps happening

why chain: each new launch path copies the invocation shape it sees locally rather than a shared helper, so per-path drift accumulates; none: mechanical change (a shared helper closes the class).

## Evidence

- Source: run review record `.ai-playbook/reviews/2026-11-24-py-guard-heredoc-stdin-silent-noop-code-review-r3.md` (round 3, final pass, finding F1, testing worker, live probe).
- Surface seen count: `cause_check.py seen --repo . scripts/test_py_guard.py` = 3 (prior rows now under `docs/history/backlog/completed/`: 2026-11-21-py-guard-suite-docstring-unscoped-int-sentence, 2026-11-21-guard-suite-trap-and-refusal-pins).
- Why not fixed now: the final pass left no round budget for a post-pass code change, and the exposure needs an exotic ambient (exit-bomb BASH_ENV); filed at cause level per the recurrence rule (seen 3, no open row shares the cause).
