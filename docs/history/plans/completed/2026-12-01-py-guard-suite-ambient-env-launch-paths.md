# Plan: Single-home the guard suite's launch environment

Backlog origin: docs/history/backlog/2026-11-24-py-guard-suite-ambient-env-launch-paths.md
Driving force: code-quality
Surface: scripts/test_py_guard.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/test_py_guard.py:72, scripts/test_py_guard.py:246, docs/history/backlog/2026-11-24-py-guard-suite-ambient-env-launch-paths.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-py-guard-suite-ambient-env-launch-paths-r*.md
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (e1172a811)

## Terms

- Ambient variables: host environment variables that leak into guard launches and pollute or false-red suite pins (`AI_PLAYBOOK_GUARD_DEBUG`, `BASH_ENV`, `SHELLOPTS`, `PYTHONVERBOSE`).
- `guard_env()`: the new module-level helper returning `dict(os.environ)` with the four ambient variables popped, carrying the neutralization rationale beside the mechanism.
- Launch path: a place in the suite that starts the guard (`run_guard`, the suite's shared launcher, and the signal-trap pin's raw `subprocess.Popen`).

## Why

The suite neutralizes ambient variables on one launch path only: `run_guard` pops the four ambient variables before launch, but the signal-trap pin launches the guard through a raw `subprocess.Popen` that inherits `os.environ` wholesale, so an exit-bomb `BASH_ENV` aborts the guard at startup and false-reds the pin with a misleading pgrep message. Single-homing the neutralization in one `guard_env()` helper used by both launch paths closes the per-path drift class.

## Gist & Examples

TLDR: Extract the ambient-variable pop loop into a `guard_env()` helper and route both guard launch paths through it so the suite's hermeticity stops depending on which launch path a check uses, improving code-quality.

- Before: `run_guard` (line 72) carries the neutralization block inline (lines 78-85: `env = dict(os.environ)`, the five-line rationale comment, and the pop loop), and the signal-trap pin (`test_signal_trap_kills_group_on_sigterm`, line 246) launches `subprocess.Popen([str(GUARD), ...], cwd=..., stdout=..., stderr=..., text=True)` with no `env=` argument, inheriting `os.environ` wholesale.
- After: a module-level `guard_env()` helper (the moved neutralization block plus `return env`) sits beside `run_guard`; `run_guard` sets `env = guard_env()` after its stdin comment; the signal pin's `Popen` gains `env=guard_env(),`.
- Edge cases: `env_extra` merging in `run_guard` keeps its update-after-helper order; no new pinned variable is added beyond the four recorded ones; the suite still runs with `python3 scripts/test_py_guard.py` and under pytest.

## Outcome

Every guard launch path in the suite carries the same ambient neutralization from one helper.

- `guard_env()` is the single home of the pop loop and its rationale; `run_guard` and the signal pin both launch through it.
- A live exit-bomb `BASH_ENV` no longer false-reds the signal-trap pin; the neutralization rationale lives beside the mechanism.

Gate delta: none. Refactors a test file's launch plumbing around an existing inline loop; adds no gate, refusal class, field, or pinned variable.

## Assumptions

- The suite has exactly two guard launch paths; basis: `rg "Popen|subprocess.run|GUARD" scripts/test_py_guard.py` shows `run_guard`'s guard-launch `subprocess.run` (line 94) plus five `pgrep`/`ps` helper `subprocess.run` calls (lines 133, 261, 277, 298, 336), and the signal pin's single `Popen` (the L243 `Popen` string is inside the grandchild code literal, not a suite launch).
- The four recorded ambient variables need no addition; basis: the origin row's correction ("Add no new pinned variable beyond the four recorded ones without a probe-backed witness") and the inline rationale comment.
- Measured baseline at base `ec4eff070` (2026-12-01): `scripts/test_py_guard.py` is 17,171 bytes / 426 lines. The Task 1 refactor moves 8 lines (78-85) into the helper and changes 2 launch lines; the suite's own runs pin behavior, so the byte-budget gate is the only cap surface and test files carry no cap entry.
- Root-cause pass: `cause_check.py seen` on `scripts/test_py_guard.py` reads 3 with the origin row and this plan excluded, 4 when this plan file is left unexcluded (its own Surface line matches) -> T1 yes under every reading; why chain: an exit-bomb ambient false-reds the signal pin (symptom); the pin's raw `Popen` skips the neutralization `run_guard` applies (mechanism); each new launch path copies the invocation shape it sees locally rather than a shared helper, so per-path drift accumulates (cause, the row's own why-chain; the shared helper closes the class). Delete option rejected: deleting the neutralization would un-hermeticize the suite.

Decision points requiring a grill: one `guard_env()` helper versus marking only the signal pin's `Popen` with an inline pop loop: helper selected (simpler-design comparison: the row's prescribed correction, single-homes the mechanism so a future ambient class is patched once, and keeps the rationale text beside the code instead of duplicated), source direct read of `scripts/test_py_guard.py` lines 72-90 and 240-252 under standing maintenance authorization, date 2026-12-01, affected sections Gist, Assumptions, and Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Single-homing: the pop loop and its rationale exist exactly once (in `guard_env()`); both launch paths call it; no second inline copy remains.
- Behavior preserved: `env_extra` still overrides the neutralized baseline; the signal pin's assertions and the suite's pins stay green with the suite's own runs.

**Done when:**

- `guard_env()` exists at module level; `run_guard` uses it; the signal pin's `Popen` passes `env=guard_env()`; `## Validation Commands` all exit 0.

**Ship when:**

- The patch lands on the local repository base. The suite is a test file, so no runtime sync is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- None (the surface is a test file).

**Tests:**
- `scripts/test_py_guard.py` (Task 1; the launch-plumbing lines only: `run_guard`'s env setup and the signal pin's `Popen` call; all pins' assertions are frozen)

**Plan-related extension:** none.

**Out of scope; reject unless plan-related:**
- `scripts/py_guard.sh`; the wrapper under test is behavior-frozen here.
- Any other suite file; no other suite launches the guard.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_py_guard.py -q
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import re, subprocess, sys

base = sys.argv[1]
rel = "scripts/test_py_guard.py"
before = subprocess.check_output(["git", "show", f"{base}:{rel}"]).decode("utf-8")
text = Path(rel).read_text(encoding="utf-8")
failures = []

if text.count("def guard_env()") != 1:
    failures.append("guard_env helper missing or duplicated")
if "env = guard_env()" not in text:
    failures.append("run_guard does not use guard_env")
if "env=guard_env()" not in text:
    failures.append("signal pin Popen does not pass env=guard_env()")
# The helper carries the pop loop exactly once and the rationale marker moved with it.
pops = len(re.findall(r'for ambient in \("AI_PLAYBOOK_GUARD_DEBUG", "BASH_ENV", "SHELLOPTS", "PYTHONVERBOSE"\):', text))
if pops != 1:
    failures.append(f"pop loop count is {pops}, expected exactly 1")
if "Ambient startup output would false-red" not in text.split("def guard_env()", 1)[-1].split("def run_guard", 1)[0]:
    failures.append("rationale comment did not move beside the helper")
# Launch-path census unchanged: the guard launch keeps exactly one subprocess.run,
# and the file's total subprocess.run count (one guard launch + five pgrep/ps
# helper calls) is unchanged against the base.
if len(re.findall(r"subprocess\.run\(\s*\[str\(GUARD\)", text)) != 1:
    failures.append("guard-launch subprocess.run census changed")
if len(re.findall(r"subprocess\.run\(", text)) != len(re.findall(r"subprocess\.run\(", before)):
    failures.append("subprocess.run total census changed")
suite_popens = len(re.findall(r"subprocess\.Popen\(", text))
if suite_popens != 2:
    failures.append(f"subprocess.Popen census changed: {suite_popens} (grandchild literal + signal pin expected)")
# env_extra merge order preserved: neutralized baseline first, override merge after.
merge_present = "env = guard_env()" in text and "if env_extra:" in text and "env.update(env_extra)" in text
if merge_present and not text.index("env = guard_env()") < text.index("if env_extra:") < text.index("env.update(env_extra)"):
    failures.append("env_extra merge order changed")
if "if env_extra:" not in text or "env.update(env_extra)" not in text:
    failures.append("env_extra merge lost")
if len(text.splitlines()) > len(before.splitlines()) + 6:
    failures.append("line growth beyond the helper extraction bound")

if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("guard env single-homing check: PASS")
PY
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- scripts/test_py_guard.py
git diff --check "$BASE"
```

### Task 1: Extract guard_env and route both launch paths through it

Context surface: Terms, `## Assumptions`, `scripts/test_py_guard.py` (lines 72-90 and 240-252).

Files:
- `scripts/test_py_guard.py`

Primary class anchors:
- `run_guard` in `scripts/test_py_guard.py`, the launcher and its env setup
- `test_signal_trap_kills_group_on_sigterm` in `scripts/test_py_guard.py`, the raw `Popen` launch

Evidence:
- Red baseline (before edits): `rg -n "def guard_env|env=guard_env" scripts/test_py_guard.py` finds nothing and the Python check fails on the missing helper, the missing `env=guard_env()`, and the rationale marker not yet sitting between `def guard_env()` and `def run_guard` (the pop-loop count assertion already reads 1 on Before and stays green).
- Green target (after edits): the suite passes (`pytest scripts/test_py_guard.py -q`) and the check prints PASS.

Steps:
- [x] In `scripts/test_py_guard.py`, move `run_guard`'s neutralization block (lines 78-85: `env = dict(os.environ)`, the five-line rationale comment, and the pop loop) into a new module-level `def guard_env():` ending in `return env`, placed directly above `run_guard`, keeping the file's existing two blank lines above it and two blank lines between it and `run_guard`, with no docstring on the helper; replace the moved block inside `run_guard` with a single `env = guard_env()` line (the `# stdin:` comment above it and the `if env_extra:` merge after it stay); add `env=guard_env(),` to the signal pin's `Popen` argument list; change nothing else. [class: REPOSITORY_TEST]
- [x] Run every command in `## Validation Commands` and confirm exit 0 on each. [class: REPOSITORY_TEST]
- [x] Commit the verified edit with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Resolution: lean.
- Question file: none lists this plan under `docs/history/questions/`.
- Deciding commit: 1f7b64a83 (the authoring landing that certified the lean resolution on 2026-12-04).
