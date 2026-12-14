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
  targeted-edit discipline, and child-entry structural validation;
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


def carrier_exit_note(at_stamp: str, automation_id="automation-exit",
                      scheduled_at_ms=None, outcome="landed",
                      detail="exit detail") -> dict:
    scheduled = str(int(scheduled_at_ms)) if scheduled_at_ms is not None \
        else "null"
    return {"at": at_stamp, "note":
            "carrier-exit|automation_id=%s|scheduled_at=%s|outcome=%s"
            "|detail=%s" % (automation_id if automation_id is not None
                            else "null", scheduled, outcome, detail)}


def retry_arm_note(at_stamp: str, automation_id="automation-arm",
                   scheduled_at_ms=None) -> dict:
    scheduled = str(int(scheduled_at_ms)) if scheduled_at_ms is not None \
        else "null"
    return {"at": at_stamp, "note":
            "carrier-retry-arm|automation_id=%s|scheduled_at=%s"
            "|disposition=armed|carrier=null|carrier_scheduled_at=null"
            "|payload_path=null" % (automation_id, scheduled)}


def permit_snapshot_note() -> str:
    """A finalized-permit-shaped note string (a valid `children[].note`)."""
    return ("child-create-in-progress|claim_runtime=rt-1|claim_session=sess-1|"
            "claim_started_at=2026-12-04T00:00:00Z|expected_fire_at="
            "2026-12-04T03:00:00Z|fire_lineage=ordinary")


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


def test_children_over_old_keep_cap_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] Structurally valid children arrays above
    the retired count cap pass while entry-shape validation stays active."""
    state = write_fixture(tmp_path, children=children_entries(21))

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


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


def test_carrier_exit_notes_over_cap_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] A notes array whose carrier-exit subset
    reaches 31 entries (the newest-30 prefix-scoped cap state-file.md
    records for the class, beside the carrier-liveness cap): exit 1 naming
    the carrier-exit cap."""
    notes = [carrier_exit_note(s, scheduled_at_ms=1793934000000 + i * 60_000)
             for i, s in enumerate(note_stamps(31))]
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    text = combined(proc)
    assert "carrier-exit" in text, text
    assert "30" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"


def test_carrier_exit_retiring_null_scheduled_at_cap_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] Thirty carrier-exit notes whose newest is a
    retirement note (scheduled_at null, detail retiring:...) stay at the cap:
    exit 0, the null-scheduled note counts inside the cap."""
    stamps = note_stamps(30)
    notes = [carrier_exit_note(s, scheduled_at_ms=1793934000000 + i * 60_000)
             for i, s in enumerate(stamps[:-1])]
    notes.append(carrier_exit_note(stamps[-1], outcome="no-op",
                                   detail="retiring:test"))
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_carrier_exit_retiring_null_scheduled_over_cap_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] Thirty-one carrier-exit notes whose newest is
    a retirement note (scheduled_at null) exceed the newest-30 cap: exit 1
    naming the carrier-exit cap."""
    stamps = note_stamps(31)
    notes = [carrier_exit_note(s, scheduled_at_ms=1793934000000 + i * 60_000)
             for i, s in enumerate(stamps[:-1])]
    notes.append(carrier_exit_note(stamps[-1], outcome="no-op",
                                   detail="retiring:test"))
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    text = combined(proc)
    assert "carrier-exit" in text, text
    assert "30" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"


def test_retry_arm_notes_over_cap_exit_1(tmp_path):
    """[class: REPOSITORY_TEST] A notes array whose carrier-retry-arm
    subset reaches 31 entries (the newest-30 prefix-scoped cap
    state-file.md records for the arming marker class): exit 1 naming the
    carrier-retry-arm cap."""
    notes = [retry_arm_note(s, scheduled_at_ms=1793934000000 + i * 60_000)
             for i, s in enumerate(note_stamps(31))]
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    text = combined(proc)
    assert "carrier-retry-arm" in text, text
    assert "30" in text, text
    assert final_outcome(proc) == "OUTCOME: fail"


def test_both_new_prefixes_at_cap_plus_unrelated_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] 30 carrier-exit notes and 30
    carrier-retry-arm notes (each exactly at its recorded cap) plus 5
    unrelated entries: exit 0; each cap counts its own prefix subset, not
    all notes, so a total-counting misread fails this test."""
    stamps = note_stamps(65)
    notes = [carrier_exit_note(s, scheduled_at_ms=1793934000000 + i * 60_000)
             for i, s in enumerate(stamps[:30])]
    notes += [retry_arm_note(s, scheduled_at_ms=1793934000000 + i * 60_000)
              for i, s in enumerate(stamps[30:60])]
    notes += [unrelated_note(s) for s in stamps[60:]]
    state = write_fixture(tmp_path, notes=notes)

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_child_note_valid_string_and_absent_accepted_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] A children entry whose optional note member
    carries a valid string (the finalized permit snapshot shape) and a
    sibling entry with the member absent: exit 0; absent stays valid and a
    present string takes no finding."""
    noted = child_entry("child-noted", note_stamps(2)[0])
    noted["note"] = permit_snapshot_note()
    bare = child_entry("child-bare", note_stamps(2)[1])
    state = write_fixture(tmp_path, children=[noted, bare])

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


@pytest.mark.parametrize("bad_note", [42, ["not-a-string"], {"tok": "x"},
                                      True, None])
def test_child_note_non_string_rejected_exit_1(tmp_path, bad_note):
    """[class: REPOSITORY_TEST] A children entry whose note member is
    present but not a string (number, array, object, boolean, null):
    exit 1 naming the member, one finding per bad entry shape."""
    child = child_entry("child-bad-note", note_stamps(1)[0])
    child["note"] = bad_note
    state = write_fixture(tmp_path, children=[child])

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 1
    assert "note member is not a string" in combined(proc), combined(proc)
    assert final_outcome(proc) == "OUTCOME: fail"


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


def test_child_entry_with_identity_keys_tolerated_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] A children entry carrying the additive
    runtime_id and session_id members beside the full schema-4 example key
    set (realistic values from the canonical sources): exit 0 with no
    finding naming either key; the children shape check tolerates the
    additive identity members (the tolerance the lean claim binds to the
    byte-unchanged verifier)."""
    child = child_entry("child-with-identity", note_stamps(1)[0])
    child["runtime_id"] = "zcode"
    child["session_id"] = "session-3f8a21"
    state = write_fixture(tmp_path, children=[child])

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    text = combined(proc)
    assert "runtime_id" not in text, text
    assert "session_id" not in text, text
    assert final_outcome(proc) == "OUTCOME: pass"


def test_child_entry_without_identity_keys_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] A children entry carrying exactly the
    schema-4 example key set with no runtime_id or session_id member at
    all: exit 0; absence of the additive identity members is not an error
    (the tolerance is additive, never a requirement)."""
    child = child_entry("child-no-identity", note_stamps(1)[0])
    assert "runtime_id" not in child
    assert "session_id" not in child
    state = write_fixture(tmp_path, children=[child])

    proc = run_verifier(state, tmp_path)

    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_child_identity_keys_not_in_required_key_family():
    """[class: REPOSITORY_TEST] The verifier's children required-key family
    (the only per-key presence check the children shape check runs) names
    neither runtime_id nor session_id: no check requires the additive
    identity keys, the direct complement of the parametrized missing-key
    witness above."""
    required = scheduler_state_verify.SchedulerStateVerify.CHILDREN_REQUIRED_KEYS
    assert "runtime_id" not in required
    assert "session_id" not in required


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


def test_twenty_children_exit_0(tmp_path):
    """[class: REPOSITORY_TEST] Twenty structurally valid child rows pass."""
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
    write_fixture(subdir / ".ai-playbook", children=[True])

    proc_pass = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=120, cwd=str(subdir),
        env=scrubbed,
    )
    assert proc_pass.returncode == 0, combined(proc_pass)
    assert final_outcome(proc_pass) == "OUTCOME: pass"
    assert str(anchor_state.resolve()) in proc_pass.stdout, proc_pass.stdout

    write_fixture(repo / ".ai-playbook", children=[True])
    write_fixture(subdir / ".ai-playbook")

    proc_fail = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=120, cwd=str(subdir),
        env=scrubbed,
    )
    assert proc_fail.returncode == 1, combined(proc_fail)
    assert final_outcome(proc_fail) == "OUTCOME: fail"
    assert "children[0]" in proc_fail.stdout, proc_fail.stdout


def test_checked_file_bytes_and_mtime_unchanged(tmp_path):
    """[class: REPOSITORY_TEST] Any checked file: its bytes and mtime are
    unchanged after the run (the read-only safety witness), witnessed on
    both exit polarities: a clean pass run and a findings run."""
    clean = write_fixture(tmp_path / "clean")
    clean_before = snapshot(clean)
    proc = run_verifier(clean, tmp_path)
    assert proc.returncode == 0, combined(proc)
    assert snapshot(clean) == clean_before, "clean run touched the checked file"

    finding = write_fixture(tmp_path / "finding", children=[True])
    finding_before = snapshot(finding)
    proc = run_verifier(finding, tmp_path)
    assert proc.returncode == 1
    assert "children[0]" in combined(proc), combined(proc)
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


# --------------------------------------------------------------------------- #
# Task 2 witnesses: the closing-record duties' mechanical embodiment. The
# writers in scripts/maintenance_fire_outcomes.py (landed by Task 1) are the
# targeted notes[] edit under scheduler_state_write_lock with the drift-retry
# discipline the duties prescribe, so each witness stubs the state write
# through that writer against a fixture state file and asserts the landed
# note's exact content. Every fixture lives under pytest tmp_path; the real
# scheduler state file is never touched; no automation primitives are used.
# --------------------------------------------------------------------------- #

import maintenance_fire_outcomes as mfo  # noqa: E402

EXIT_PINNED_FIRE_MS = 1793934000000  # the fire ledger row's scheduled_at
EXIT_NOW_ISO = "2026-12-04T12:00:00+00:00"
EXIT_LAND_DETAIL = "landed at recorded tip 1a2b3c4d5e6f"
EXIT_SECOND_PRODUCT = "landed at recorded tip 7f8e9d0c1b2a"
EXIT_NOOP_REASON = "empty dispatch queue at close"
MUTATION_TARGET = "docs/history/plans/plan-mutate.md"


def exit_notes(state_path: Path) -> list:
    state = json.loads(state_path.read_text(encoding="utf-8"))
    return [n for n in state["notes"]
            if isinstance(n.get("note"), str)
            and n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]


def exit_fields(state_path: Path) -> list:
    parsed = [mfo.parse_carrier_exit_note(n["note"])
              for n in exit_notes(state_path)]
    assert all(fields is not None for fields in parsed)
    return parsed


def test_closeout_contexts_record_exact_details(tmp_path):
    """[class: REPOSITORY_TEST] Stubbed state writes for the three closeout
    contexts (scheduler turn, dispatched child, in-session run) closing in
    sequence on one shared fixture per polarity: each context lands one
    carrier-exit note whose detail names the exact recorded tip or product
    and one whose detail equals the expected reason; distinct closes
    accumulate (a second unscheduled exit is never suppressed by the first
    one's key) and a verbatim resubmission of a close reuses its note; any
    empty or mismatched detail fails."""
    contexts = {
        "scheduler-turn": ("automation-turn", EXIT_PINNED_FIRE_MS),
        "dispatched-child": ("automation-child", EXIT_PINNED_FIRE_MS + 60_000),
        "in-session-run": (None, None),
    }
    landed_path = write_fixture(tmp_path / "landed")
    for name, (aid, ms) in contexts.items():
        result = mfo.record_carrier_exit_note(
            landed_path, aid, ms, "landed", EXIT_LAND_DETAIL, EXIT_NOW_ISO)
        assert result["status"] == "recorded", (name, result)
    # a second distinct unscheduled close accumulates beside the first
    second = mfo.record_carrier_exit_note(
        landed_path, None, None, "landed", EXIT_SECOND_PRODUCT, EXIT_NOW_ISO)
    assert second["status"] == "recorded", second
    # a drift-retry resubmission of the first unscheduled close reuses it
    repeat = mfo.record_carrier_exit_note(
        landed_path, None, None, "landed", EXIT_LAND_DETAIL, EXIT_NOW_ISO)
    assert repeat["status"] == "unchanged", repeat
    fields = exit_fields(landed_path)
    assert len(fields) == 4, fields
    assert sum(1 for f in fields
               if f["automation_id"] == "automation-turn") == 1
    assert sum(1 for f in fields
               if f["automation_id"] == "automation-child") == 1
    assert all(f["scheduled_at"] == str(EXIT_PINNED_FIRE_MS)
               for f in fields if f["automation_id"] == "automation-turn")
    in_session = [f for f in fields if f["automation_id"] == "null"]
    assert len(in_session) == 2, in_session
    assert sorted(f["detail"] for f in in_session) == sorted(
        [EXIT_LAND_DETAIL, EXIT_SECOND_PRODUCT])
    assert all(f["detail"] == EXIT_LAND_DETAIL
               for f in fields if f["automation_id"] != "null")
    for fields_row in fields:
        assert fields_row["outcome"] == "landed"
        assert fields_row["detail"], "empty landed detail"

    noop_path = write_fixture(tmp_path / "noop")
    for name, (aid, ms) in contexts.items():
        result = mfo.record_carrier_exit_note(
            noop_path, aid, ms, "no-op", EXIT_NOOP_REASON, EXIT_NOW_ISO)
        assert result["status"] == "recorded", (name, result)
    fields = exit_fields(noop_path)
    assert len(fields) == 3, fields
    assert sorted(f["automation_id"] for f in fields) == [
        "automation-child", "automation-turn", "null"]
    for fields_row in fields:
        assert fields_row["outcome"] == "no-op"
        assert fields_row["detail"], "empty no-op detail"
        assert fields_row["detail"] == EXIT_NOOP_REASON


def test_empty_queue_stand_down_quota_pause_exits_one_note_each(tmp_path):
    """[class: REPOSITORY_TEST] The excluded-class carve-out does not
    exist: empty-queue, stand-down, and quota-pause exits each record
    exactly one carrier-exit note with the expected reason, and a repeated
    close of the same exit class does not duplicate it."""
    cases = {
        "empty-queue": ("automation-queue", EXIT_PINNED_FIRE_MS,
                        "empty-queue stand-down, nothing dispatchable"),
        "stand-down": ("automation-stand", EXIT_PINNED_FIRE_MS + 60_000,
                       "covered stand-down, no dispatchable work"),
        "quota-pause": (None, None, "quota pause before exhaustion"),
    }
    for name, (aid, ms, reason) in cases.items():
        state_path = write_fixture(tmp_path / name)
        result = mfo.record_carrier_exit_note(
            state_path, aid, ms, "no-op", reason, EXIT_NOW_ISO)
        assert result["status"] == "recorded", (name, result)
        fields = exit_fields(state_path)
        assert len(fields) == 1, name
        assert fields[0]["detail"] == reason, name
        if name == "empty-queue":
            repeat = mfo.record_carrier_exit_note(
                state_path, aid, ms, "no-op", reason, EXIT_NOW_ISO)
            assert repeat["status"] == "unchanged", repeat
            assert len(exit_fields(state_path)) == 1, name


def test_carrier_exit_note_scheduled_at_exact_source_or_null(tmp_path):
    """[class: REPOSITORY_TEST] A scheduled exit renders the exact source
    timestamp (here the recorded children[] entry's fire instant, whose
    epoch-ms form equals the fire ledger row's scheduled_at); a
    non-scheduled session renders null, never a guessed stamp."""
    recorded = child_entry("child-src", note_stamps(1)[0])
    recorded["automation_id"] = "automation-recorded"
    recorded["fire_at"] = "2026-11-06T03:00:00+00:00"
    assert mfo._parse_ts_ms(recorded["fire_at"]) == EXIT_PINNED_FIRE_MS
    state_path = write_fixture(tmp_path, children=[recorded])
    mfo.record_carrier_exit_note(
        state_path, recorded["automation_id"], EXIT_PINNED_FIRE_MS,
        "landed", EXIT_LAND_DETAIL, EXIT_NOW_ISO)
    fields = exit_fields(state_path)
    assert len(fields) == 1
    assert fields[0]["automation_id"] == "automation-recorded"
    assert fields[0]["scheduled_at"] == str(EXIT_PINNED_FIRE_MS)

    unsched = write_fixture(tmp_path / "unsched")
    mfo.record_carrier_exit_note(
        unsched, None, None, "landed", "in-session product landed",
        EXIT_NOW_ISO)
    fields = exit_fields(unsched)
    assert len(fields) == 1
    assert fields[0]["automation_id"] == "null"
    assert fields[0]["scheduled_at"] == "null"


def test_ledger_provenance_note_uses_recorded_pair(tmp_path):
    """[class: REPOSITORY_TEST] Session-context identifiers and times
    disagree with the recorded (automation_id, scheduled_at) pair: the
    writer receives the pair derived from the fixture's recorded
    children[] entry (the sanctioned source path), the note carries
    that recorded pair, the session-context values appear nowhere in
    the produced state, and null rides only the unscheduled session's
    note."""
    context_id = "automation-from-session-context"
    context_ms = EXIT_PINNED_FIRE_MS + 12345
    recorded = child_entry("child-prov", note_stamps(1)[0])
    recorded["automation_id"] = "automation-ledger-row"
    recorded["fire_at"] = "2026-11-06T03:00:00+00:00"
    assert mfo._parse_ts_ms(recorded["fire_at"]) == EXIT_PINNED_FIRE_MS
    # The session-context pair is deliberately never handed to the
    # writer: the recorded pair derives from the children[] entry per
    # the ledger-derived attribution duty.
    state_path = write_fixture(tmp_path, children=[recorded])
    mfo.record_carrier_exit_note(
        state_path, recorded["automation_id"],
        mfo._parse_ts_ms(recorded["fire_at"]), "landed",
        EXIT_LAND_DETAIL, EXIT_NOW_ISO)
    fields = exit_fields(state_path)
    assert len(fields) == 1
    assert fields[0]["automation_id"] == recorded["automation_id"]
    assert fields[0]["scheduled_at"] == str(EXIT_PINNED_FIRE_MS)
    assert fields[0]["scheduled_at"] != "null"
    whole = state_path.read_text(encoding="utf-8")
    # Test-premise guards, not a production property: the writer receives
    # the recorded pair, so a session-context value can only appear in the
    # produced state through a future edit of this test wiring the
    # literals into the call.
    assert context_id not in whole, whole
    assert str(context_ms) not in whole, whole

    unsched = write_fixture(tmp_path / "unsched")
    mfo.record_carrier_exit_note(
        unsched, None, None, "no-op", EXIT_NOOP_REASON, EXIT_NOW_ISO)
    fields = exit_fields(unsched)
    assert len(fields) == 1
    assert fields[0]["scheduled_at"] == "null"


def test_mutation_trace_entry_note_preserves_retry_tokens(tmp_path):
    """[class: REPOSITORY_TEST] Entry-recorded mutation: the finalized
    child note carries mutation_session=<id> beside the preserved
    fire_lineage and retry_origin tokens, with the phase token dropped."""
    origin_key = "automation-origin@%d" % EXIT_PINNED_FIRE_MS
    permit = child_entry("child-permit", note_stamps(1)[0])
    permit["target"] = MUTATION_TARGET
    permit["note"] = mfo.permit_note_text(
        "runtime-alpha", "sess-child", EXIT_NOW_ISO, "before-create",
        "2026-11-06T03:00:00+00:00", "retry", retry_origin=origin_key)
    state_path = write_fixture(tmp_path, children=[permit])
    result = mfo.finalize_child_success(
        state_path, MUTATION_TARGET, "automation-new",
        EXIT_PINNED_FIRE_MS + 3_600_000, "2026-11-06T04:00:00+00:00",
        now_iso=EXIT_NOW_ISO, mutation_session="sess-mutator-42")
    assert result["status"] == "finalized", result
    entry = json.loads(state_path.read_text(encoding="utf-8"))["children"][0]
    assert "mutation_session=sess-mutator-42" in entry["note"], entry["note"]
    assert "fire_lineage=retry" in entry["note"], entry["note"]
    assert "retry_origin=%s" % origin_key in entry["note"], entry["note"]
    assert "phase=" not in entry["note"], entry["note"]


def test_turn_side_mutation_names_session_in_decision_reason(tmp_path):
    """[class: REPOSITORY_TEST] Turn-side mutation: the mutating session
    rides the turn's decision_reason through the module's targeted
    decision_reason write mode, never a new record class."""
    state_path = write_fixture(tmp_path)

    def mutate(state):
        mfo._record_lane_reason(
            state, "execute",
            "paused stale record: mutation_session=sess-turn-7")
        return {"status": "recorded", "reason": "turn-mutation-attributed"}

    outcome = mfo._targeted_state_edit(state_path, mutate,
                                       operation="turn-mutation")
    assert outcome["status"] == "recorded", outcome
    decisions = json.loads(
        state_path.read_text(encoding="utf-8"))["decision_reason"]
    assert "sess-turn-7" in decisions["execution"], decisions


def test_writer_append_prunes_newest_30_and_state_verifies(tmp_path):
    """[class: REPOSITORY_TEST] The carries' causal tie end to end: a
    success finalize appending the 31st proven-safe carrier-retry-arm
    marker prunes to the newest 30 (oldest evicted) and the produced state
    passes this verifier's cap check (exit 0), so writer-produced state
    never permanently trips the new cap check."""
    origin_ms = EXIT_PINNED_FIRE_MS - 60_000
    now_ms = EXIT_PINNED_FIRE_MS + 25 * 60 * 60 * 1000
    safe_markers = [
        {"at": s, "note": mfo.retry_marker_text(
            "automation-old-%d" % i, EXIT_PINNED_FIRE_MS - (30 - i) * 60_000,
            "armed", carrier=None, carrier_scheduled_at=None,
            payload_path=None)}
        for i, s in enumerate(note_stamps(30))]
    permit = child_entry("child-permit", note_stamps(1)[0])
    permit["target"] = MUTATION_TARGET
    permit["note"] = mfo.permit_note_text(
        "runtime-alpha", "sess-child", EXIT_NOW_ISO, "before-create",
        mfo.iso_from_epoch_ms(origin_ms), "retry",
        retry_origin="automation-origin@%d" % origin_ms)
    state_path = write_fixture(tmp_path, notes=safe_markers, children=[permit])
    result = mfo.finalize_child_success(
        state_path, MUTATION_TARGET, "automation-new",
        EXIT_PINNED_FIRE_MS + 3_600_000, "2026-11-06T04:00:00+00:00",
        now_iso=EXIT_NOW_ISO, now_ms=now_ms)
    assert result["status"] == "finalized", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    armed = [n["note"] for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)]
    assert len(armed) == 30, len(armed)
    assert any("automation_id=automation-origin|" in text for text in armed)
    assert not any("automation_id=automation-old-0|" in text
                   for text in armed), "oldest marker not evicted"
    assert any("automation_id=automation-old-29|" in text for text in armed)
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_writer_null_scheduled_exits_prune_by_at_and_verify(tmp_path):
    """[class: REPOSITORY_TEST] The null-scheduled retention axis end to
    end: 30 null-scheduled exit notes plus one new stamped note prunes the
    oldest-by-at null note (the new note survives) and the produced state
    passes this verifier's cap check (exit 0)."""
    old_notes = [{"at": "2026-10-01T00:%02d:00+00:00" % i,
                  "note": mfo.carrier_exit_note_text(
                      "automation-null-%d" % i, None, "no-op",
                      "unscheduled exit %d" % i)}
                 for i in range(30)]
    state_path = write_fixture(tmp_path, notes=old_notes)
    result = mfo.record_carrier_exit_note(
        state_path, "automation-new", EXIT_PINNED_FIRE_MS, "landed",
        EXIT_LAND_DETAIL, EXIT_NOW_ISO)
    assert result["status"] == "recorded", result
    assert result["reason"] == "exit-note-recorded-with-retention-prune"
    notes = [n["note"] for n in exit_notes(state_path)]
    assert len(notes) == 30, len(notes)
    assert any("automation_id=automation-new|" in text for text in notes)
    assert not any("automation_id=automation-null-0|" in text
                   for text in notes), "oldest-by-at null note not pruned"
    assert any("automation_id=automation-null-29|" in text for text in notes)
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


def test_unscheduled_closes_accumulate_and_resubmission_reuses(tmp_path):
    """[class: REPOSITORY_TEST] The closing writer's exact-note idempotency
    axis: two distinct unscheduled closes accumulate their own notes (the
    second close is never suppressed by the first one's key), and a
    verbatim resubmission (the drift-retry discipline's re-run) of one
    close reuses its note without duplicating it."""
    state_path = write_fixture(tmp_path)
    first = mfo.record_carrier_exit_note(
        state_path, None, None, "no-op", "quota pause before exhaustion",
        EXIT_NOW_ISO)
    assert first["status"] == "recorded", first
    second = mfo.record_carrier_exit_note(
        state_path, None, None, "no-op", EXIT_NOOP_REASON, EXIT_NOW_ISO)
    assert second["status"] == "recorded", second
    fields = exit_fields(state_path)
    assert len(fields) == 2, fields
    assert [f["detail"] for f in fields] == [
        "quota pause before exhaustion", EXIT_NOOP_REASON]
    repeat = mfo.record_carrier_exit_note(
        state_path, None, None, "no-op", "quota pause before exhaustion",
        EXIT_NOW_ISO)
    assert repeat["status"] == "unchanged", repeat
    assert repeat["note"] == first["note"]
    assert len(exit_fields(state_path)) == 2


def test_writer_null_key_closes_prune_by_at_and_verify(tmp_path):
    """[class: REPOSITORY_TEST] The null-key unscheduled closes end to end:
    distinct closes accumulate (30 unscheduled closes pre-seeded), so one
    new unscheduled close prunes the oldest-by-at close (the new close
    survives) and the produced state passes this verifier's cap check
    (exit 0)."""
    old_notes = [{"at": "2026-10-01T00:%02d:00+00:00" % i,
                  "note": mfo.carrier_exit_note_text(
                      None, None, "no-op", "unscheduled close %d" % i)}
                 for i in range(30)]
    state_path = write_fixture(tmp_path, notes=old_notes)
    result = mfo.record_carrier_exit_note(
        state_path, None, None, "landed", EXIT_LAND_DETAIL, EXIT_NOW_ISO)
    assert result["status"] == "recorded", result
    assert result["reason"] == "exit-note-recorded-with-retention-prune"
    notes = [n["note"] for n in exit_notes(state_path)]
    assert len(notes) == 30, len(notes)
    assert any(text.endswith("detail=%s" % EXIT_LAND_DETAIL)
               for text in notes), "newest close not kept"
    assert not any(text.endswith("detail=unscheduled close 0")
                   for text in notes), "oldest-by-at close not pruned"
    assert any(text.endswith("detail=unscheduled close 29")
               for text in notes)
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 0, combined(proc)
    assert final_outcome(proc) == "OUTCOME: pass"


# --------------------------------------------------------------------------- #
# Ceiling-boundary turn-note class (the indefinite-operation dispatch
# continuation plan Task 1; scripts/scheduler_state_verify.py constants).
# --------------------------------------------------------------------------- #
def test_ceiling_boundary_turn_note_without_disposition_fails(tmp_path):
    """[class: REPOSITORY_TEST] A turn_note carrying the ceiling-boundary
    marker and naming neither a verified handoff nor an operator-park
    record is a finding: the boundary walk ran unverified."""
    state_path = write_fixture(
        tmp_path,
        extra={"turn_note": "ceiling-boundary turn served compactly; both lanes noop"},
    )
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 1
    assert "ceiling-boundary turn note names neither" in proc.stdout
    assert "OUTCOME: fail" in proc.stdout


def test_ceiling_boundary_turn_note_with_verified_handoff_passes(tmp_path):
    """[class: REPOSITORY_TEST] A compliant ceiling-boundary turn note
    naming a verified handoff (the rebind-handoff token) is no finding."""
    state_path = write_fixture(
        tmp_path,
        extra={"turn_note": "ceiling-boundary boundary; verified handoff "
                            "rebind-handoff|from=old|to=new|at=2026-12-09T12:00:00Z"},
    )
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 0
    assert "OUTCOME: pass" in proc.stdout


def test_ceiling_boundary_turn_note_with_operator_park_passes(tmp_path):
    """[class: REPOSITORY_TEST] A compliant ceiling-boundary turn note
    naming the operator-park route is no finding."""
    state_path = write_fixture(
        tmp_path,
        extra={"turn_note": "ceiling-boundary boundary; loop-exit:operator-park "
                            "pending_rearm park stands"},
    )
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 0
    assert "OUTCOME: pass" in proc.stdout


def test_liveness_telemetry_note_never_enters_ceiling_boundary_class(tmp_path):
    """[class: REPOSITORY_TEST] The survey's carrier-liveness telemetry
    notes carry the compact-served marker and are a different arm's
    records: a state whose turn_note carries no ceiling-boundary marker
    stays clean no matter what the notes[] telemetry says."""
    state_path = write_fixture(
        tmp_path,
        notes=[{"at": iso_z(datetime.now(timezone.utc)),
                "note": "carrier-liveness|status=compact-served-ceiling-boundary|fire=1104z"}],
    )
    proc = run_verifier(state_path, tmp_path)
    assert proc.returncode == 0
    assert "OUTCOME: pass" in proc.stdout
