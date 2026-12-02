# Plan: Add the detached-worker boundary-stamp liveness surface to the maintenance dispatch ladder

Backlog origin: `docs/history/backlog/2026-11-29-compacted-session-detached-leg-no-liveness-surface.md`
Surface: `agents/skills/maintenance/zcode-dispatch-ladder.md`, `agents/skills/maintenance/state-file.md`
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md`
Cause evidence: `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md`, `docs/history/backlog/2026-11-29-compacted-session-detached-leg-no-liveness-surface.md`, `222490f29`
Driving force: efficiency
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-detached-worker-boundary-stamp-liveness-surface-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (cfaf58de3)

## Terms

- **Advisory ratchet cap:** per-file byte watch limit in `scripts/skill_text_budget_caps.json`, distinct from the blocking single-read ceiling.
- **Boundary stamp:** a `<boundary>@<iso8601-utc>` string written into an authoring entry's `progress_mark` field at each active work boundary (with `done@<iso8601-utc>` or `null` at teardown or failure).
- **children[]:** the bounded array (keep-last-20) of dispatched and in-session run records inside `.ai-playbook/scheduler-state.json`.
- **Detached worker:** a background worker or leg of an in-session run that keeps executing after the interactive thread compacts or hands off.
- **Em-dash check:** the repository script `scripts/check-no-em-dash.sh` that rejects U+2014 em dashes in tracked files.
- **Gate delta:** the required `## Outcome` summary line stating net changes to checks, gates, or fields.
- **In-session entry:** a `children[]` record in `.ai-playbook/scheduler-state.json` whose `target` carries the `(in-session)` suffix (with `automation_id: null` and `fire_at: null`).
- **In-session write pair:** the targeted `Scheduler turns` write mode in `agents/skills/maintenance/state-file.md` covering an in-session entry's append, completion outcome update, and boundary-stamp `progress_mark` refresh.
- **Memory guard:** the wrapper script `scripts/py_guard.sh` that caps agent-initiated Python process-group memory usage.
- **Operator decision:** an answered question file under `docs/history/questions/` recording the operator's approval for net machinery growth under the Machinery admission protocol.
- **outcome_checked_at:** the timestamp field on a `children[]` entry refreshed independently by Step 1 survey outcome checks.
- **Poll discipline:** the existing bounded filesystem observation fallback (checking branch head, review records, and worktree state) used when no fresh state-side liveness signal is present.
- **progress_mark:** the existing per-entry field on `children[]` records (owned by `agents/skills/maintenance/failure-cap.md` for `execute` checkbox counts and `adhoc` branch tips, and used for boundary stamps on `author` in-session entries).
- **Public hygiene scan:** the repository script `scripts/scan-public-hygiene.sh` that rejects personal paths and sensitive strings.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Sanctioned writer class:** one of the eight authorized writers enumerated in `agents/skills/maintenance/state-file.md` allowed to mutate `.ai-playbook/scheduler-state.json` under `scheduler_state_write_lock`.
- **Single-writer discipline:** holding off from modifying a claimed branch or worktree while another live worker owns it.
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking `100,000`-byte single-read ceiling and advisory per-file ratchet caps.
- **State write lock:** the advisory file lock `scheduler_state_write_lock` in `scripts/scheduler_state_lock.py` that serializes reads, mutations, and atomic replacements of `.ai-playbook/scheduler-state.json`.
- **Step 1 survey:** the maintenance turn survey step whose child-outcome check refreshes `outcome_checked_at` on pending entries independently of detached-worker boundary stamps.
- **Validation Commands:** the plan section containing executable commands that prove the plan's task obligations.

## Why

After a session compacts, a detached worker on an active authoring in-session entry can keep writing review records, commits, and landings while the state file shows no liveness signal. A resuming turn must spend repeated filesystem polling windows to tell a live worker from a stalled one or risk breaking single-writer discipline. The operator decision (`docs/history/questions/2026-11-29-detached-leg-liveness-surface.md`, answer `"Q2 -1"`, Option 1) approves adding a lightweight boundary-stamp duty on `progress_mark` under the existing state write lock.

## Gist & Examples

TLDR: Improve **efficiency** by eliminating repeated post-compaction filesystem polling through one authoritative **Detached-worker boundary stamp** bullet in `agents/skills/maintenance/zcode-dispatch-ladder.md` plus writer-mode registration and a pointer in `agents/skills/maintenance/state-file.md` (`net -80` bytes), with zero schema, gate, or code changes.

- Before (post-compaction resume): a resuming turn reads an active authoring in-session entry with `progress_mark: null`, cannot tell whether a detached worker is still active, and spends four bounded filesystem polls watching the branch head and review directory.
- After (active boundary stamp): every active authoring in-session run stamps `"<boundary>@<iso8601-utc>"` (for example `"review-r1@2026-11-29T17:10:00Z"`) onto `progress_mark` under the state write lock at each in-flight work boundary (`review-rN`, `fold`, `landing`). A resuming turn reading a non-`done` stamp fresher than 30 minutes from `progress_mark` alone (on an entry without completion evidence) treats the worker as live and holds single-writer discipline without polling.
- After (teardown or completion): at teardown or failure the run writes `"done@<iso8601-utc>"` (or clears `progress_mark` to `null`). A resuming turn treats `"done@<iso8601-utc>"`, `outcome: "failed"`, or observed completion evidence as finished rather than worker-live.
- After (absent, stale, evicted, or non-author): an absent stamp, a non-stamp value, or a stamp 30 minutes or older is never proof of death and falls back to poll discipline; an evicted (keep-last-20) or already-terminal entry is skipped without re-appending; `execute` and `adhoc` entries keep their existing `progress_mark` ownership; and Step 1 survey refreshes of `outcome_checked_at` cannot spoof liveness because readers inspect `progress_mark` alone.

## Outcome

A resuming session can decide from the scheduler state file alone whether an active authoring in-session worker is still running, avoiding redundant post-compaction filesystem polling while keeping single-writer discipline intact.

- Active authoring in-session runs unconditionally stamp each in-flight work boundary onto their state entry's `progress_mark` under the existing state write lock and clear or mark it `done` at teardown or failure.
- Resuming turns treat a fresh non-`done` boundary stamp (fresher than 30 minutes, read from `progress_mark` alone on an entry without completion evidence) as worker-live, treat `done`, `failed`, or completion evidence as finished, and fall back to poll discipline when the stamp is absent, non-stamp, or stale.
- Sanctioned writer registration and cross-referencing stay within the existing eight sanctioned writer classes and shrink the state-file specification by 80 bytes while leaving non-author `progress_mark` ownership and Step 1 survey checks untouched.

Gate delta: adds one non-blocking advisory boundary-stamp duty in `agents/skills/maintenance/zcode-dispatch-ladder.md` (reusing `progress_mark`, the existing state write lock, and the `Scheduler turns` in-session write pair in `agents/skills/maintenance/state-file.md`), with zero new blocking gates, zero new refusal classes, zero schema-version or required-key changes, zero new files or scripts, and a net `-80`-byte reduction on `agents/skills/maintenance/state-file.md`; approved by operator decision `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md` (`answer: "Q2 -1"`, Option 1, commit `222490f29`), expected catch every post-compaction resume with a live detached worker, false-positive cost bounded by the 30-minute staleness fallback to poll discipline, review `2027-03-02`.

## Assumptions

- `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md` (`answer: "Q2 -1"`, recorded in `222490f29`) selects Option 1 ("Approve the boundary-stamp duty") and explicitly authorizes net skill-text growth on `agents/skills/maintenance/zcode-dispatch-ladder.md`, rejecting Option 2 (stay poll-only) and Option 3 (add a survey classifier).
- Because the runtime exposes no compaction event to an active or detached worker, boundary stamping is unconditional for every active authoring in-session run (`outcome` `pending`, `in_progress`, or `progress` without completion evidence) so each completed boundary is already recorded on disk whenever compaction or handoff occurs.
- The existing state-file verifier checks only that `progress_mark` is present on each `children[]` entry and tolerates string or `null` values without schema changes, so no Python verifier or lock edits are needed.
- Scoping the `<boundary>@<iso8601-utc>` `progress_mark` format to authoring in-session entries and reading liveness from `progress_mark` alone (never `outcome_checked_at`) preserves existing `execute` and `adhoc` `progress_mark` ownership and prevents Step 1 survey refreshes from spoofing worker liveness.
- Discovery stays strictly within Option 1's two-file scope (`agents/skills/maintenance/zcode-dispatch-ladder.md` and `agents/skills/maintenance/state-file.md`): agents creating or inspecting an in-session entry read the pointer in `state-file.md`'s `(in-session)` `children[]` entries paragraph.
- At execution archive time (`Executed: yes`), closeout deletes `docs/history/backlog/2026-11-29-compacted-session-detached-leg-no-liveness-surface.md`, removes this plan from `for:` in `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md`, and moves that standing-approval question file to `docs/history/questions/answered/2026-11-29-detached-leg-liveness-surface.md` once its `for:` list is empty (`docs/history/questions/README.md:17`). Therefore, the permanent operative citation inserted into `zcode-dispatch-ladder.md` uses the post-archive `answered/` path while this open plan's `Operator decision:` header keeps the live pre-archive path until closeout.

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only `agents/skills/maintenance/zcode-dispatch-ladder.md` (append one bullet directly after `- Idle-time lane visibility:`, leaving every other line byte-identical) and `agents/skills/maintenance/state-file.md` (the `Scheduler turns` in-session write pair line and `(in-session)` `children[]` entries line only, leaving every other line and every untouched clause byte-identical).
- Keep `agents/skills/maintenance/zcode-dispatch-ladder.md` at or below its advisory ratchet cap (`67,278` bytes) and well below the blocking `100,000`-byte single-read ceiling, and keep `agents/skills/maintenance/state-file.md` net byte delta `<= 0` against the execution base commit.
- Do not add a ninth sanctioned writer class, a new state-file field, a schema version bump, a survey classifier, a blocking gate, or any new script or test file.
- Keep zero U+2014 em dashes across both edited files, pass the public hygiene scan and the skill-text budget check, and keep focused existing tests (`scripts/test_quota_wall_doctrine.py`, `scripts/test_scheduler_state_verify.py`) green under the memory guard.

## Evaluation Criteria

**Quality dimensions:**
- **Single authoritative home:** `agents/skills/maintenance/zcode-dispatch-ladder.md` adds `- Detached-worker boundary stamp` directly after `- Idle-time lane visibility:`, naming the section it extends and the absence it fills, citing the permanent post-archive operator decision path `docs/history/questions/answered/2026-11-29-detached-leg-liveness-surface.md` (`"Q2 -1"`, Option 1, review `2027-03-02`), making active boundary stamping unconditional for every `kind: "author"` `(in-session)` run (`pending`, `in_progress`, or `progress` without completion evidence), separating active boundaries (`review-rN`, `fold`, `landing`) from terminal closeout (`done@<iso8601-utc>` or `null`), reading liveness from `progress_mark` alone (never `outcome_checked_at`), treating `done`, `failed`, or completion evidence as finished, preserving `failure-cap.md` ownership for `execute`/`adhoc`, and handling keep-last-20 eviction, already-terminal entries, and lock/write errors non-blockingly.
- **Sanctioned writer and pointer parity:** `agents/skills/maintenance/state-file.md` registers detached-worker boundary-stamp `progress_mark` refreshes inside the existing `Scheduler turns` in-session authoring write pair (keeping eight sanctioned writer classes) and adds a one-sentence pointer from `(in-session)` `children[]` entries to `agents/skills/maintenance/zcode-dispatch-ladder.md` (`Detached-worker boundary stamp`) without restating the stamp format or 30-minute threshold.
- **Scope, intra-line preservation, and budget discipline:** Exact line-level diff isolation holds on both target files, no files outside `docs/` besides the two target Markdown files are modified or untracked, `zcode-dispatch-ladder.md` stays at or below its `scripts/skill_text_budget_caps.json` advisory cap (`67,278`B) and `100,000`B blocking ceiling, and `state-file.md` shrinks by 80 bytes (`net delta <= 0` vs base).

**Done when:**
- All `## Validation Commands` (`F0` through `F6`) exit 0 after Task 1, including `scripts/skill_text_budget.py --check`, `scripts/check-no-em-dash.sh file`, `scripts/scan-public-hygiene.sh --files`, and focused pytest suites (`scripts/test_quota_wall_doctrine.py`, `scripts/test_scheduler_state_verify.py`) under the memory guard.

**Ship when:**
- Execution archive closeout deletes the origin backlog row, removes this plan from `for:` in `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md`, and moves that standing-approval question file to `docs/history/questions/answered/2026-11-29-detached-leg-liveness-surface.md` once `for:` is empty.

## Review Scope

- **Explicit must-fix:**
  - `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
  - `agents/skills/maintenance/state-file.md` (Task 1)
- **Plan-related extension rule:** any review finding directly caused by the edits to those two files (for example, a byte-budget regression, a broken focused test pin in `scripts/test_quota_wall_doctrine.py` or `scripts/test_scheduler_state_verify.py`, or a prose contradiction between `zcode-dispatch-ladder.md` and `state-file.md`) is fixed in the same run.
- **Out-of-scope paths and frozen lines:** every line of `agents/skills/maintenance/zcode-dispatch-ladder.md` other than the newly appended bullet immediately after `- Idle-time lane visibility:`, every line of `agents/skills/maintenance/state-file.md` other than the `Scheduler turns` line and the `(in-session)` `children[]` entries line (plus every untouched clause on those two lines), and all other repository files outside `docs/` closeout metadata (`agents/skills/maintenance/failure-cap.md`, `decisions.md`, `survey-arms.md`, `guards.md`, `zcode.md`, `scripts/scheduler_state_verify.py`, `scripts/scheduler_state_lock.py`, `README.md`, `projects/`).

## Validation Commands

Authoring-time measurement provenance (Rules 29, 39, 47; measured `2026-12-03` on `main` commit `23acbcf38` via `wc -c agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/state-file.md`; re-derive at execution with the same `wc -c` command and `scripts/skill_text_budget_caps.json`):
- Baselines at `23acbcf38`: `agents/skills/maintenance/zcode-dispatch-ladder.md` = `50,798` bytes (advisory ratchet cap `67,278`B, blocking single-read ceiling `100,000`B); `agents/skills/maintenance/state-file.md` = `62,301` bytes (advisory ratchet cap `63,252`B, blocking single-read ceiling `100,000`B).
- Simulated Task 1 outcomes: pre-edit RED fails F1 (`Detached-worker boundary stamp` absent) and F2 (writer registration and pointer absent); post-edit GREEN passes F0-F6 cleanly from both root and subdirectory cwds (`zcode-dispatch-ladder.md`: `50,798 -> 52,501` bytes, `+1,703` bytes, `14,777` bytes below advisory cap `67,278`; `state-file.md`: `62,301 -> 62,221` bytes, `-80` bytes net, `-57` on line 13 and `-23` on line 122; `65 passed`).
- Pre-round plan checks: `scripts/plan_task_span.py --task 1 --spans-only` exits 0; `scripts/check-no-em-dash.sh file` exits 0; `scripts/scan-public-hygiene.sh --files` exits 0; `scripts/cause_check.py lint-question` exits 0; `scripts/plan_readiness.py` clears all header, trigger, `Operator decision:`, `Cause evidence:`, and `for:` checks (gated only on the review record).

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"
ZDL="agents/skills/maintenance/zcode-dispatch-ladder.md"
SF="agents/skills/maintenance/state-file.md"

# Resolve comparison base (fallback to HEAD~1 if run post-commit on main without PLAN_BASE_REF)
if [[ -n "${PLAN_BASE_REF:-}" ]]; then
  BASE_REF="$PLAN_BASE_REF"
else
  BASE_REF="$(git merge-base HEAD main 2>/dev/null || git rev-parse HEAD~1)"
  if [[ "$BASE_REF" == "$(git rev-parse HEAD)" ]] && git diff --quiet -- "$ZDL" "$SF"; then
    BASE_REF="$(git rev-parse HEAD~1)"
  fi
fi

# F0: both target files exist
test -f "$ZDL" && test -f "$SF"

# F1: single authoritative boundary-stamp bullet appended after Idle-time lane visibility with polarity-bearing needles
ZDL="$ZDL" "$REPO/scripts/py_guard.sh" python3 - <<'PY'
import os, pathlib
text = pathlib.Path(os.environ["ZDL"]).read_text(encoding="utf-8")
lines = text.splitlines()
idle_idx = [i for i, l in enumerate(lines) if l.startswith("- Idle-time lane visibility:")]
stamp_idx = [i for i, l in enumerate(lines) if l.startswith("- Detached-worker boundary stamp (")]
assert len(idle_idx) == 1, f"Expected 1 Idle-time lane visibility bullet, found {len(idle_idx)}"
assert len(stamp_idx) == 1, f"Expected 1 Detached-worker boundary stamp bullet, found {len(stamp_idx)}"
assert stamp_idx[0] == idle_idx[0] + 1, f"Expected stamp bullet right after Idle-time lane visibility ({idle_idx[0]+1}), got {stamp_idx[0]}"
bullet = lines[stamp_idx[0]]
required_needles = [
    "extends `## Child dispatch ladder` beside `Idle-time lane visibility`",
    "docs/history/questions/answered/2026-11-29-detached-leg-liveness-surface.md",
    'answer `"Q2 -1"`, Option 1, review `2027-03-02`',
    'every active `kind: "author"` `(in-session)` run (`outcome` `pending`, `in_progress`, or `progress` without completion evidence, whether attached or continuing detached after compaction or handoff)',
    "stamps its own `children[]` entry's `progress_mark` via one targeted edit under `agents/skills/maintenance/state-file.md` lock and post-write verification discipline",
    '"<boundary>@<iso8601-utc>"` at active boundaries (`review-rN`, `fold`, `landing`) and `"done@<iso8601-utc>"` or `null` at teardown or failure',
    '`kind: "execute"` and `kind: "adhoc"` entries keep `agents/skills/maintenance/failure-cap.md` ownership of `progress_mark`',
    "read liveness from `progress_mark` alone (never `outcome_checked_at`)",
    '`"done@<iso8601-utc>"`, `outcome: "failed"`, or observed completion evidence marks the run finished',
    "a non-`done` stamp fresher than 30 minutes signals worker-live and holds single-writer discipline without polling",
    "an absent, non-stamp, or 30-minutes-or-older value is not proof of death and falls back to bounded filesystem observation (branch head, review records, worktree state)",
    "re-locate the entry by `kind` and `target` under the lock; skip without re-appending if absent (keep-last-20 evicted) or already terminal; on lock timeout or write error, continue and retry at the next boundary",
]
for needle in required_needles:
    assert bullet.count(needle) == 1, f"F1 missing or duplicated needle in stamp bullet: {needle}"
print("F1_PASS")
PY

# F2: state-file.md sanctions boundary-stamp progress_mark refreshes under Scheduler turns, links from (in-session), and avoids restating format/threshold
SF="$SF" "$REPO/scripts/py_guard.sh" python3 - <<'PY'
import os, pathlib
text = pathlib.Path(os.environ["SF"]).read_text(encoding="utf-8")
lines = text.splitlines()
assert "The file has eight sanctioned writer classes; peers may read it:" in text, "F2 writer-class count changed"
sched_lines = [l for l in lines if l.startswith("  - Scheduler turns, whose write modes are")]
insess_lines = [l for l in lines if l.startswith("`(in-session)` children[] entries are the records of")]
assert len(sched_lines) == 1 and len(insess_lines) == 1, "F2 expected unique Scheduler turns and (in-session) lines"
s_line = sched_lines[0]
i_line = insess_lines[0]
assert "detached-worker boundary-stamp `progress_mark` refresh" in s_line, "F2 missing boundary-stamp refresh in Scheduler turns"
assert "the in-session authoring write pair" in s_line, "F2 lost in-session authoring write pair anchor"
assert "Detached-worker boundary-stamp refreshes on `progress_mark` follow `agents/skills/maintenance/zcode-dispatch-ladder.md` (`Detached-worker boundary stamp`)." in i_line, "F2 missing pointer in (in-session) paragraph"
assert "`(authoring, in-session)`" in i_line, "F2 lost legacy (authoring, in-session) marker clause"
assert "six-hour `created_at` horizon" in i_line, "F2 lost six-hour horizon clause"
assert "idle-listing attribution inapplicable" not in i_line, "F2 stale redundant phrase still present"
assert "so the state file alone attests the lane decision" not in i_line, "F2 stale redundant phrase still present"
assert "<boundary>@<iso8601-utc>" not in i_line, "F2 state-file.md must not restate stamp format"
assert "30 minutes" not in i_line, "F2 state-file.md must not restate staleness threshold"
print("F2_PASS")
PY

# F3: dynamic byte-budget bounds (zcode-dispatch-ladder.md <= advisory cap and < 100000; state-file.md net delta <= 0 vs base and < 100000)
BASE_REF="$BASE_REF" "$REPO/scripts/py_guard.sh" python3 - <<'PY'
import json, os, pathlib, subprocess
base = os.environ["BASE_REF"]
caps = json.loads(pathlib.Path("scripts/skill_text_budget_caps.json").read_text(encoding="utf-8"))["files"]
zdl_cap = caps["agents/skills/maintenance/zcode-dispatch-ladder.md"]
zdl_now = pathlib.Path("agents/skills/maintenance/zcode-dispatch-ladder.md").stat().st_size
sf_now = pathlib.Path("agents/skills/maintenance/state-file.md").stat().st_size
sf_base = len(subprocess.check_output(["git", "show", f"{base}:agents/skills/maintenance/state-file.md"]))
assert zdl_now <= zdl_cap, f"F3 zcode-dispatch-ladder.md exceeded advisory cap: {zdl_now} > {zdl_cap}"
assert zdl_now < 100000, f"F3 zcode-dispatch-ladder.md breached blocking ceiling: {zdl_now}"
assert sf_now <= sf_base, f"F3 state-file.md grew vs base ({base}): {sf_now} > {sf_base}"
assert sf_now < 100000, f"F3 state-file.md breached blocking ceiling: {sf_now}"
print(f"F3_PASS zdl={zdl_now} (cap={zdl_cap}) sf={sf_now} sf_base={sf_base} sf_delta={sf_now - sf_base}")
PY

# F4: exact line-level & intra-line scope isolation across both files plus repo-wide non-docs/ file guard
BASE_REF="$BASE_REF" "$REPO/scripts/py_guard.sh" python3 - <<'PY'
import os, pathlib, subprocess
base = os.environ["BASE_REF"]
zdl_base = subprocess.check_output(["git", "show", f"{base}:agents/skills/maintenance/zcode-dispatch-ladder.md"], text=True).splitlines()
zdl_now = pathlib.Path("agents/skills/maintenance/zcode-dispatch-ladder.md").read_text(encoding="utf-8").splitlines()
idle_idx = next(i for i, l in enumerate(zdl_base) if l.startswith("- Idle-time lane visibility:"))
assert zdl_now[:idle_idx + 1] == zdl_base[:idle_idx + 1], "F4 unexpected edit before/on Idle-time lane visibility in zcode-dispatch-ladder.md"
assert zdl_now[idle_idx + 2:] == zdl_base[idle_idx + 1:], "F4 unexpected edit after new bullet in zcode-dispatch-ladder.md"
assert zdl_now[idle_idx + 1].startswith("- Detached-worker boundary stamp ("), "F4 inserted line mismatch"

sf_base = subprocess.check_output(["git", "show", f"{base}:agents/skills/maintenance/state-file.md"], text=True).splitlines()
sf_now = pathlib.Path("agents/skills/maintenance/state-file.md").read_text(encoding="utf-8").splitlines()
assert len(sf_base) == len(sf_now), f"F4 state-file.md line count changed: {len(sf_base)} -> {len(sf_now)}"
diff_idx = [i for i, (a, b) in enumerate(zip(sf_base, sf_now)) if a != b]
sched_idx = next(i for i, l in enumerate(sf_base) if l.startswith("  - Scheduler turns, whose write modes are"))
insess_idx = next(i for i, l in enumerate(sf_base) if l.startswith("`(in-session)` children[] entries are the records of"))
assert diff_idx == [sched_idx, insess_idx], f"F4 unexpected modified line indices in state-file.md: {diff_idx} (expected [{sched_idx}, {insess_idx}])"

expected_sched = sf_base[sched_idx].replace(
    "the in-session authoring write pair (the in-session children[] append and its completion-time outcome update are scheduler-turn write modes, each a targeted edit under the existing retry rule; Step 5's in-session dispatch mode; the ad-hoc kind's state writes join this same pair per the `(in-session)` children[] paragraph)",
    "the in-session authoring write pair (the in-session children[] append, completion outcome update, and detached-worker boundary-stamp `progress_mark` refresh are targeted scheduler-turn edits under the retry rule; `adhoc` writes join per the `(in-session)` paragraph)",
    1,
)
assert sf_now[sched_idx] == expected_sched, "F4 Scheduler turns line drifted outside prescribed replacement"

expected_insess = (
    sf_base[insess_idx]
    .replace(
        "and the deciding turn's `decision_reason.authoring` names the in-session carrier and the observed quota signal per Step 4's token rule, so the state file alone attests the lane decision.",
        "and `decision_reason.authoring` records the in-session carrier and quota signal per Step 4.",
        1,
    )
    .replace(
        "idle-listing attribution inapplicable (no automation exists for an in-session run, so the entry joins no idle-task listing);",
        "idle-listing attribution does not apply;",
        1,
    )
    .replace(
        "The in-session write pair joins the sanctioned-writer enumeration above and the Step 6 carry-forward list,",
        "Detached-worker boundary-stamp refreshes on `progress_mark` follow `agents/skills/maintenance/zcode-dispatch-ladder.md` (`Detached-worker boundary stamp`). The in-session write pair joins the sanctioned-writer enumeration above and the Step 6 carry-forward list,",
        1,
    )
)
assert sf_now[insess_idx] == expected_insess, "F4 (in-session) paragraph drifted outside prescribed replacements"

allowed = {"agents/skills/maintenance/zcode-dispatch-ladder.md", "agents/skills/maintenance/state-file.md"}
repo_diff = [p for p in subprocess.check_output(["git", "diff", "--name-only", base], text=True).splitlines() if p and not p.startswith("docs/")]
unexpected = [p for p in repo_diff if p not in allowed]
assert not unexpected, f"F4 unexpected modified non-docs files: {unexpected}"
untracked = [p for p in subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], text=True).splitlines() if p and not p.startswith("docs/")]
assert not untracked, f"F4 unexpected untracked non-docs files: {untracked}"
print("F4_PASS")
PY

# F5: skill-text budget, em-dash check, and public hygiene scan (repo-relative paths)
"$REPO/scripts/py_guard.sh" python3 "$REPO/scripts/skill_text_budget.py" --check
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$ZDL" "$SF"
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files "$ZDL" "$SF"

# F6: focused existing test suites under memory guard
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" "$REPO/scripts/py_guard.sh" python3 -m pytest \
  "$REPO/scripts/test_quota_wall_doctrine.py" \
  "$REPO/scripts/test_scheduler_state_verify.py" -q
```

### Task 1: Add the Detached-worker boundary stamp duty and register its writer and pointer

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/state-file.md`

#### Exact replacements

1. In `agents/skills/maintenance/zcode-dispatch-ladder.md`, insert the following single-line bullet immediately after the `- Idle-time lane visibility:` bullet (leaving every other line byte-identical):

```markdown
- Detached-worker boundary stamp (extends `## Child dispatch ladder` beside `Idle-time lane visibility`, which covers occupancy and release horizons rather than live-writer stamping; non-blocking advisory signal approved by `docs/history/questions/answered/2026-11-29-detached-leg-liveness-surface.md`, answer `"Q2 -1"`, Option 1, review `2027-03-02`): every active `kind: "author"` `(in-session)` run (`outcome` `pending`, `in_progress`, or `progress` without completion evidence, whether attached or continuing detached after compaction or handoff) stamps its own `children[]` entry's `progress_mark` via one targeted edit under `agents/skills/maintenance/state-file.md` lock and post-write verification discipline (`"<boundary>@<iso8601-utc>"` at active boundaries (`review-rN`, `fold`, `landing`) and `"done@<iso8601-utc>"` or `null` at teardown or failure; `kind: "execute"` and `kind: "adhoc"` entries keep `agents/skills/maintenance/failure-cap.md` ownership of `progress_mark`). Reader rule: read liveness from `progress_mark` alone (never `outcome_checked_at`); `"done@<iso8601-utc>"`, `outcome: "failed"`, or observed completion evidence marks the run finished; otherwise a non-`done` stamp fresher than 30 minutes signals worker-live and holds single-writer discipline without polling, while an absent, non-stamp, or 30-minutes-or-older value is not proof of death and falls back to bounded filesystem observation (branch head, review records, worktree state). Non-blocking path: re-locate the entry by `kind` and `target` under the lock; skip without re-appending if absent (keep-last-20 evicted) or already terminal; on lock timeout or write error, continue and retry at the next boundary.
```

2. In `agents/skills/maintenance/state-file.md` on the `  - Scheduler turns, whose write modes are...` line (`line 13` at `23acbcf38`; net `-57` bytes, preserving the immediately following surviving tail `, the hand-off refusal rearm_note record`), replace:

```markdown
the in-session authoring write pair (the in-session children[] append and its completion-time outcome update are scheduler-turn write modes, each a targeted edit under the existing retry rule; Step 5's in-session dispatch mode; the ad-hoc kind's state writes join this same pair per the `(in-session)` children[] paragraph)
```

with:

```markdown
the in-session authoring write pair (the in-session children[] append, completion outcome update, and detached-worker boundary-stamp `progress_mark` refresh are targeted scheduler-turn edits under the retry rule; `adhoc` writes join per the `(in-session)` paragraph)
```

3. In `agents/skills/maintenance/state-file.md` on the `` `(in-session)` children[] entries are the records of... `` line (`line 122` at `23acbcf38`; net `-23` bytes on this line, `-80` bytes total on `state-file.md`), apply these three exact in-line edits:

- Replace:
```markdown
and the deciding turn's `decision_reason.authoring` names the in-session carrier and the observed quota signal per Step 4's token rule, so the state file alone attests the lane decision.
```
  with:
```markdown
and `decision_reason.authoring` records the in-session carrier and quota signal per Step 4.
```

- Replace (preserving the immediately following surviving tail ` the branch's marker matching covers both`):
```markdown
idle-listing attribution inapplicable (no automation exists for an in-session run, so the entry joins no idle-task listing);
```
  with:
```markdown
idle-listing attribution does not apply;
```

- Replace (preserving the immediately following surviving tail ` overlap with the next cadence turn being covered by the existing carry-forward and lost-update rules.`):
```markdown
The in-session write pair joins the sanctioned-writer enumeration above and the Step 6 carry-forward list,
```
  with:
```markdown
Detached-worker boundary-stamp refreshes on `progress_mark` follow `agents/skills/maintenance/zcode-dispatch-ladder.md` (`Detached-worker boundary stamp`). The in-session write pair joins the sanctioned-writer enumeration above and the Step 6 carry-forward list,
```

#### Verification
- Run the full `## Validation Commands` block (`F0` through `F6`) with `PLAN_BASE_REF` set to the worktree's base commit before Task 1 (from both the worktree root and a subdirectory) and confirm every check exits 0, with zero em dashes, zero hygiene findings, `state-file.md` net byte delta `-80` bytes (`<= base`), `zcode-dispatch-ladder.md` at or below its `scripts/skill_text_budget_caps.json` advisory cap (`67,278`B), and both focused pytest suites green.

#### Checklist
- [x] Append the `- Detached-worker boundary stamp` bullet immediately after `- Idle-time lane visibility:` in `agents/skills/maintenance/zcode-dispatch-ladder.md` and apply the targeted writer-registration and pointer edits (`net delta <= 0`) to `agents/skills/maintenance/state-file.md`, leaving all other lines untouched [class: IMPLEMENTATION_REQUIRED]
- [x] Run `## Validation Commands` (`F0` through `F6`) and verify every check exits 0 [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-29-compacted-session-detached-leg-no-liveness-surface.md`: completed and deleted on 2026-12-03 when this plan executed and archived.

## Disposition of question file

- `docs/history/questions/2026-11-29-detached-leg-liveness-surface.md`: moved to `docs/history/questions/answered/2026-11-29-detached-leg-liveness-surface.md` with `for: []` on 2026-12-03 (standing Option 1 approval cited by `agents/skills/maintenance/zcode-dispatch-ladder.md`).
