#!/usr/bin/env python3
"""Hermetic pytest suite for the read-only scheduler-state verifier (Task 1).

Plan: docs/history/plans/2026-11-24-state-edit-corruption-inline-recovery-gap.md,
section "### Task 1: verifier family tests (RED)". The suite covers every plan
checkbox's contract plus the witnesses the review passes added at the address
passes; every test carries the plan's class tag in its docstring
(`[class: REPOSITORY_TEST]`).

Contract homes the fixtures derive from (read at authoring; the fixture is the
mirror, the modules stay the source of record):
- agents/skills/maintenance/state-file.md: the schema-4 field example, the
  targeted-edit discipline, and the children keep-last-20 cap;
- agents/skills/maintenance/survey-arms.md (the carrier-liveness consult
  bullet): the carrier-liveness notes newest-30 prefix-scoped cap;
- scripts/OUTCOME_CONTRACT.md: the four-outcome vocabulary (exit 0 pass,
  1 fail, 3 tool error) and the final stdout `OUTCOME:` line convention.

Hermeticity contract:
- every fixture lives under pytest ``tmp_path``; the verifier is invoked either
  with an explicit path argument and ``cwd`` set to the fixture root, or with no
  path argument under a scrubbed git environment inside ``tmp_path``, so the
  real ``.ai-playbook/scheduler-state.json`` is never read or written by a
  test;
- the suite runs the script as a subprocess (black-box CLI contract: exit
  code, named findings, final `OUTCOME:` line) and imports the module at
  collection time so the plan's class anchor (`SchedulerStateVerify`) is
  pinned at import;
- no network and no automation primitives.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import scheduler_state_verify  # noqa: E402  (collection-time class-anchor pin)

SCRIPT = SCRIPTS_DIR / "scheduler_state_verify.py"


# --------------------------------------------------------------------------- #
# Fixture plumbing: a full schema-4 state mirroring the recorded contract.
# --------------------------------------------------------------------------- #
def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def note_stamps(count: int) -> list[str]:
    """Distinct ascending `at` stamps so cap ordering is derivable."""
    base = datetime.now(timezone.utc) - timedelta(hours=6)
    return [iso_z(base + timedelta(minutes=i)) for i in range(count)]


def canonical_note(at_stamp: str, text: str = "incident or residue record") -> dict:
    return {"at": at_stamp, "note": text}


def carrier_liveness_note(at_stamp: str) -> dict:
    return {"at": at_stamp,
            "note": "carrier-liveness|status=ok|fire=" + at_stamp}


def unrelated_note(at_stamp: str) -> dict:
    return {"at": at_stamp, "note": "unrelated residue record"}


def default_notes() -> list:
    """Both tolerated object spellings the schema example carries."""
    stamps = note_stamps(2)
    return [
        canonical_note(stamps[0]),
        {"ts": stamps[1], "note": "legacy spelling, tolerated"},
    ]


def child_entry(automation_id: str, created_at: str) -> dict:
    return {
        "automation_id": automation_id,
        "kind": "execute",
        "target": "docs/history/plans/some-plan.md",
        "created_at": created_at,
        "requested_at": None,
        "fire_at": None,
        "quota_status": "ok",
        "outcome": "pending",
        "outcome_checked_at": None,
        "progress_mark": None,
        "resume_count": 0,
        "outcome_reason": None,
        "dispatch_plan_sha": None,
        "quota_signal": None,
        "worktree": None,
    }


def children_entries(count: int) -> list[dict]:
    stamps = note_stamps(count)
    return [child_entry("child-%02d" % i, stamps[i]) for i in range(count)]


def build_state(children=None, notes=None, drop_keys=(), extra=None,
                schema=4) -> dict:
    """A state document built from the recorded schema-4 contract example."""
    now = datetime.now(timezone.utc)
    lane_quota = {"status": "probe", "percent_used": None,
                  "minutes_to_reset": None, "pressure_class": None}
    state = {
        "schema": schema,
        "last_run_at": iso_z(now - timedelta(hours=1)),
        "parent_automation_id": "parent-live-1",
        "parent_automation_form": None,
        "parent_absent_since": None,
        "next_turn_at": None,
        "pending_dispatch": None,
        "authoring_cycle_gate": None,
        "pending_rearm": None,
        "execution_queue": [],
        "execution_priority": None,
        "parked_dependencies": [],
        "park_proposals": [],
        "queued_execution": [],
        "rate_limited_events": [],
        "rate_limited_dedup_ledger": [],
        "correction_authorizations": [],
        "survey": {"open_backlog": 0, "open_plans": 0, "digest_intact_plans": 0},
        "decision": {"execution": "noop", "authoring": "noop"},
        "decision_reason": {"execution": "nothing dispatchable",
                            "authoring": "nothing uncovered"},
        "quota_at_decision": {"execution": dict(lane_quota),
                              "authoring": dict(lane_quota)},
        "pricing_cache": {
            "peak_window": "Mon-Fri 14:00-18:00 UTC+8",
            "multipliers": "0.4x off-peak, 1.2x peak",
            "last_verified": "2026-11-01",
            "source": "usage-revision notice",
        },
        "turn_error": None,
        "rearm_note": None,
        "children": children if children is not None else [],
        "notes": notes if notes is not None else default_notes(),
        "consecutive_failures": 0,
        "consecutive_turn_errors": 0,
        "alert": None,
    }
    for key in drop_keys:
        state.pop(key, None)
    if extra:
        state.update(extra)
    return state


def write_fixture(root: Path, **kwargs) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / "scheduler-state.json"
    path.write_text(json.dumps(build_state(**kwargs), indent=2) + "\n",
                    encoding="utf-8")
    return path


def run_verifier(state_path: Path, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(state_path)],
        capture_output=True, text=True, timeout=120, cwd=str(cwd),
    )


def scrubbed_git_env(ceiling: Path | None = None) -> dict[str, str]:
    """Scrubbed subprocess env for no-arg and git-fixture runs: strips ambient
    GIT_*/XDG_* vars, nulls host global/system git config, and optionally pins
    GIT_CEILING_DIRECTORIES so upward .git discovery cannot escape tmp_path."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GIT_", "XDG_"))}
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_SYSTEM"] = os.devnull
    if ceiling is not None:
        env["GIT_CEILING_DIRECTORIES"] = str(ceiling.resolve())
    return env


def combined(proc: subprocess.CompletedProcess) -> str:
    return proc.stdout + proc.stderr


def final_outcome(proc: subprocess.CompletedProcess) -> str:
    lines = [l for l in proc.stdout.splitlines() if l.strip()]
    assert lines, "no stdout: rc=%s stderr=%r" % (proc.returncode, proc.stderr)
    return lines[-1]


def snapshot(path: Path):
    """The read-only witness: bytes, mtime in nanoseconds, and the checked
    file's directory entry set (a tmp-sibling write cannot hide)."""
    return (path.read_bytes(), path.stat().st_mtime_ns,
            tuple(sorted(p.name for p in path.parent.iterdir())))


# --------------------------------------------------------------------------- #
# The plan checkboxes' contracts, in plan order, followed by the review-pass
# witness tests (the address passes' additions, no plan checkbox of their own).
# --------------------------------------------------------------------------- #
def test_required_field_removed_names_field_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] A fixture built from the recorded schema-4
    contract with one required top-level field (last_run_at) removed:
    exit 1 and a finding naming that field, ending with the final
    `OUTCOME: fail` line."""
    state = write_fixture(tmp_path, drop_keys=("last_run_at",))
    before = snapshot(state)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    assert "last_run_at" in combined(proc), combined(proc)
    assert final_outcome(proc) == "OUTCOME: fail"
    assert state.read_bytes() == before[0], "the verifier wrote the checked file"


def test_children_over_keep_cap_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] A children array of 21 entries (the recorded
    keep cap is 20): exit 1 naming the children keep-cap."""
    state = write_fixture(tmp_path, children=children_entries(21))

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    text = combined(proc)
    assert "children" in text, text
    assert "20" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"


def test_carrier_liveness_over_cap_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] A notes array whose carrier-liveness subset
    reaches 31 entries (the recorded newest-30 prefix-scoped cap): exit 1
    naming the carrier-liveness cap."""
    notes = [carrier_liveness_note(s) for s in note_stamps(31)]
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    text = combined(proc)
    assert "carrier-liveness" in text, text
    assert "30" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"


def test_notes_total_over_30_subset_within_cap_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] More than 30 total notes whose
    carrier-liveness subset stays at or under 30 (here exactly 30 at the cap
    boundary plus 5 unrelated entries): exit 0; the cap counts the subset,
    not all notes, so a total-counting misread fails this test."""
    stamps = note_stamps(35)
    notes = [carrier_liveness_note(s) for s in stamps[:30]]
    notes += [unrelated_note(s) for s in stamps[30:]]
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_notes_entry_type_boolean_named_string_tolerated(tmp_path):
    """[class: REPOSITORY_TEST] A notes entry that is neither object nor
    string (a bare boolean, the witnessed corruption shape): exit 1 naming
    the entry; a notes entry that is a plain string (the witnessed legacy
    shape still present in the live file) takes no finding for it."""
    boolean_state = write_fixture(tmp_path / "boolean", notes=[True])
    proc = run_verifier(boolean_state, tmp_path)
    assert proc.returncode == 1
    text = combined(proc).lower()
    assert "notes" in text, text
    # index-naming (notes[0]) satisfies the plan's "naming the entry" too
    assert "true" in text or "bool" in text or "notes[" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"

    stamps = note_stamps(2)
    string_state = write_fixture(
        tmp_path / "string",
        notes=[canonical_note(stamps[0]), "legacy plain string note"],
    )
    proc = run_verifier(string_state, tmp_path)
    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_unknown_top_level_field_tolerated_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] A fixture with an extra unknown top-level
    field: exit 0; the required-field check is presence-based, not an
    exhaustive shape match."""
    state = write_fixture(
        tmp_path, extra={"brand_new_additive_field": {"note": "future"}})

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_schema_value_not_4_named_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] A schema-4 fixture whose schema field carries
    3 instead of the recorded 4 (present but the wrong value): exit 1 naming
    `schema` and the recorded 4; the presence-based tolerance for the other
    top-level fields is unchanged (an absent schema stays the required-field
    finding, not this one)."""
    state = write_fixture(tmp_path, schema=3)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    text = combined(proc)
    assert "schema" in text, text
    assert "4" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"


def test_malformed_json_tool_error_no_traceback(tmp_path):
    """[class: REPOSITORY_TEST] A malformed JSON file: exit 3 (tool error),
    never an unhandled traceback; the run ends with the final
    `OUTCOME: tool_error` line and exactly one `OUTCOME:` line on stdout."""
    state = write_fixture(tmp_path)
    state.write_text("{ this is not json", encoding="utf-8")
    damaged_before = snapshot(state)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 3
    assert snapshot(state) == damaged_before, "tool-error run touched the damaged file"
    assert "Traceback" not in proc.stderr, proc.stderr
    assert "Traceback" not in proc.stdout, proc.stdout
    assert final_outcome(proc) == "OUTCOME: tool_error"
    outcome_lines = [l for l in proc.stdout.splitlines() if l.startswith("OUTCOME:")]
    assert outcome_lines == ["OUTCOME: tool_error"]


def test_nan_constant_spec_malformed_json_tool_error(tmp_path):
    """[class: REPOSITORY_TEST] A state file carrying a JSON NaN literal
    (python's json.dumps emits them; RFC 8259 forbids them): exit 3 tool
    error through the same malformed-JSON arm, never a clean pass, and the
    damaged file stays untouched."""
    state = write_fixture(tmp_path)
    raw = state.read_text(encoding="utf-8").replace(
        '"turn_error": null', '"turn_error": NaN')
    assert '"turn_error": NaN' in raw
    state.write_text(raw, encoding="utf-8")
    damaged_before = snapshot(state)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 3
    assert "Traceback" not in proc.stderr, proc.stderr
    assert final_outcome(proc) == "OUTCOME: tool_error"
    assert snapshot(state) == damaged_before


CHILDREN_CONTRACT_KEYS = tuple(child_entry("probe", "2026-01-01T00:00:00Z").keys())


@pytest.mark.parametrize("missing_key", CHILDREN_CONTRACT_KEYS)
def test_child_entry_missing_required_key_named_exit_1(tmp_path, missing_key):
    """[class: REPOSITORY_TEST] A children entry missing one required key,
    parametrized over every key of the recorded schema-4 children[] entry
    example (the full required-key family, not one representative): exit 1
    naming the missing key (the children required-key family's witness)."""
    child = child_entry("child-missing-key", note_stamps(1)[0])
    del child[missing_key]
    state = write_fixture(tmp_path, children=[child])

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    assert missing_key in combined(proc), combined(proc)
    assert final_outcome(proc) == "OUTCOME: fail"


@pytest.mark.parametrize(
    "case,fragment",
    [
        ("top-level-array", "not a JSON object"),
        ("children-not-array", "children: not an array"),
        ("children-entry-not-object", "entry is not an object"),
        ("notes-not-array", "notes: not an array"),
    ],
)
def test_corrupted_shape_class_named_exit_1(tmp_path, case, fragment):
    """[class: REPOSITORY_TEST] Each implemented shape-corruption finding
    class carries its own witness: a whole-document non-object (a JSON array
    where the schema-4 object belongs), a children field that is not an
    array, a children entry that is not an object, and a notes field that is
    not an array; each expects exit 1 naming the class's stable phrase."""
    if case == "top-level-array":
        state = write_fixture(tmp_path)
        state.write_text(json.dumps([1, 2, 3]) + "\n", encoding="utf-8")
    elif case == "children-not-array":
        state = write_fixture(tmp_path, children="corrupted")
    elif case == "children-entry-not-object":
        state = write_fixture(tmp_path, children=[42])
    else:
        state = write_fixture(tmp_path, notes={"a": 1})

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    assert fragment in combined(proc), combined(proc)
    assert final_outcome(proc) == "OUTCOME: fail"
    if case == "children-entry-not-object":
        # the finding line carries the entry's own content identity (r3
        # correctness F1 harmonization with the notes finding's %r), the
        # identity the post-write leg's per-entry adjudication compares
        assert "found int: 42" in combined(proc), combined(proc)


def test_unreadable_path_tool_error_exit_3(tmp_path):
    """[class: REPOSITORY_TEST] An explicit operand naming a file that does
    not exist (load()'s OSError arm of the tool-error class): exit 3 with
    exactly one final OUTCOME: tool_error line, never a traceback."""
    state = tmp_path / "gone.json"
    proc = run_verifier(state, tmp_path)
    assert proc.returncode == 3
    assert final_outcome(proc) == "OUTCOME: tool_error"
    assert "Traceback" not in combined(proc)


def test_unknown_flag_usage_error_exit_3(tmp_path):
    """[class: REPOSITORY_TEST] A CLI invocation with an unknown flag (the
    register row's usage-error arm): exit 3 through the argparse override,
    no traceback, and exactly one final `OUTCOME: tool_error` line on
    stdout."""
    state = write_fixture(tmp_path)

    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--bogus-flag", str(state)],
        capture_output=True, text=True, timeout=120, cwd=str(tmp_path),
    )

    assert proc.returncode == 3
    assert "Traceback" not in proc.stderr, proc.stderr
    assert "Traceback" not in proc.stdout, proc.stdout
    outcome_lines = [l for l in proc.stdout.splitlines() if l.startswith("OUTCOME:")]
    assert outcome_lines == ["OUTCOME: tool_error"]


def test_dead_stdout_pipe_exit_3_no_traceback(tmp_path):
    """[class: REPOSITORY_TEST] The CLI with stdout to a pipe the driver
    closes before the child writes (the address-pass probe shape): exit 3
    with no Traceback on stderr, witnessing the __main__ wrap's
    BaseException arm (a post-verdict print failure such as EPIPE is
    classified tool error, never colliding with the findings class)."""
    state = write_fixture(tmp_path, children=children_entries(21))
    read_fd, write_fd = os.pipe()
    try:
        proc = subprocess.Popen(
            [sys.executable, str(SCRIPT), str(state)],
            stdout=write_fd, stderr=subprocess.PIPE, cwd=str(tmp_path),
        )
    finally:
        os.close(write_fd)
    os.close(read_fd)  # the reader drops the pipe before the child writes
    _, stderr = proc.communicate(timeout=120)
    if isinstance(stderr, bytes):
        stderr = stderr.decode("utf-8", "replace")

    assert proc.returncode == 3, stderr
    assert "Traceback" not in stderr, stderr


def test_children_at_keep_cap_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] Exactly 20 children (at the cap, not over):
    exit 0; pins the cap polarity so an off-by-one regression fails."""
    state = write_fixture(tmp_path, children=children_entries(20))

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_no_arg_from_non_repo_cwd_tool_error(tmp_path):
    """[class: REPOSITORY_TEST] The no-argument invocation from a non-repo
    cwd: exit 3 naming the unresolved repo anchor (the default path resolves
    against the git toplevel, never the process cwd)."""
    non_repo = tmp_path / "non-repo"
    non_repo.mkdir()
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=120, cwd=str(non_repo),
        env=scrubbed_git_env(ceiling=tmp_path),
    )

    assert proc.returncode == 3
    assert "anchor" in combined(proc).lower(), combined(proc)
    assert final_outcome(proc) == "OUTCOME: tool_error"


def test_no_arg_from_subdir_resolves_repo_anchor(tmp_path):
    """[class: REPOSITORY_TEST] The no-argument invocation from a non-root
    subdirectory inside a git repository resolves `.ai-playbook/scheduler-state.json`
    against the git toplevel (repo anchor), never the process cwd, verified
    across both pass and fail polarities with opposing fixtures at cwd."""
    repo = tmp_path / "repo"
    subdir = repo / "nested" / "subdir"
    subdir.mkdir(parents=True)

    scrubbed = scrubbed_git_env(ceiling=tmp_path)
    init = subprocess.run(
        ["git", "init", "-q"],
        capture_output=True, text=True, timeout=30, cwd=str(repo),
        env=scrubbed,
    )
    assert init.returncode == 0, combined(init)

    anchor_state = write_fixture(repo / ".ai-playbook")
    write_fixture(subdir / ".ai-playbook", children=children_entries(21))

    proc_pass = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=120, cwd=str(subdir),
        env=scrubbed,
    )
    assert proc_pass.returncode == 0, combined(proc_pass)
    assert final_outcome(proc_pass) == "OUTCOME: pass"
    assert str(anchor_state.resolve()) in proc_pass.stdout, proc_pass.stdout

    write_fixture(repo / ".ai-playbook", children=children_entries(21))
    write_fixture(subdir / ".ai-playbook")

    proc_fail = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=120, cwd=str(subdir),
        env=scrubbed,
    )
    assert proc_fail.returncode == 1, combined(proc_fail)
    assert final_outcome(proc_fail) == "OUTCOME: fail"
    assert "children" in proc_fail.stdout.lower(), proc_fail.stdout


def test_checked_file_bytes_and_mtime_unchanged(tmp_path):
    """[class: REPOSITORY_TEST] Any checked file: its bytes and mtime are
    unchanged after the run (the read-only safety witness), witnessed on
    both exit polarities: a clean pass run and a findings run."""
    clean = write_fixture(tmp_path / "clean")
    clean_before = snapshot(clean)
    proc = run_verifier(clean, tmp_path)
    assert proc.returncode == 0, combined(proc)
    assert snapshot(clean) == clean_before, "clean run touched the checked file"

    finding = write_fixture(tmp_path / "finding", children=children_entries(21))
    finding_before = snapshot(finding)
    proc = run_verifier(finding, tmp_path)
    assert proc.returncode == 1
    assert snapshot(finding) == finding_before, "finding run touched the checked file"


def test_valid_fixture_exit_0_outcome_pass(tmp_path):
    """[class: REPOSITORY_TEST] A fixture valid under the recorded contract:
    exit 0 and a final `OUTCOME: pass` line (exactly one `OUTCOME:` line on
    stdout, per the outcome contract)."""
    state = write_fixture(tmp_path)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"
    outcome_lines = [l for l in proc.stdout.splitlines() if l.startswith("OUTCOME:")]
    assert outcome_lines == ["OUTCOME: pass"]


def test_class_anchor_scheduler_state_verify_present():
    """[class: REPOSITORY_TEST] The plan's primary class anchor holds: the
    module exposes the `SchedulerStateVerify` behavior owner class."""
    assert hasattr(scheduler_state_verify, "SchedulerStateVerify")
