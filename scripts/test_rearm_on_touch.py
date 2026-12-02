#!/usr/bin/env python3
"""Hermetic pytest suite for the rearm-on-touch mechanical check (plan Task 3).

Plan: docs/history/plans/2026-09-20-harness-triage-paperkeeping-dismantling-wall-clock.md,
section "Task 3: Rearm-on-touch mechanical check". Every test below mirrors one
plan checkbox one-for-one and carries the plan's class tag in its docstring
(`[class: REPOSITORY_TEST]`).

Hermeticity contract:
- every fixture lives under pytest ``tmp_path``: the scheduler state file and
  the listing JSON are ordinary files and the repo root is a plain directory
  (no git repo needed: the check is file-driven);
- no network, no real ``~/.ai-playbook`` dependency, and no automation
  primitives: the script under test reads files and prints a verdict, so every
  timestamp is computed relative to real ``now`` (all horizons are hours, far
  beyond test runtime);
- classification tests run the script as a subprocess (black-box CLI contract:
  rc, stdout verdict, stderr loudness); the atomic-write test runs it
  in-process so the ``os.replace`` seam can be spied.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import rearm_on_touch  # noqa: E402  (in-process use for the atomic-write seam)

SCRIPT = SCRIPTS_DIR / "rearm_on_touch.py"

# Mirror of the recognition literals for fixture construction. The pinned
# source of record is agents/skills/maintenance/zcode.md ("Recurring
# automation recipe"); this suite only mirrors them into fixtures.
RECOGNITION_TITLE = "Maintenance scheduler turn"
RECOGNITION_OPENING = "You are the maintenance scheduler for the repository at"


# --------------------------------------------------------------------------- #
# Fixture plumbing.
# --------------------------------------------------------------------------- #
def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(value: str) -> datetime:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


def child_entry(fire_at: str | None, outcome: str = "pending",
                created_at: str | None = None, kind: str = "execute",
                target: str = "docs/history/plans/some-plan.md") -> dict:
    return {
        "automation_id": "child-1",
        "kind": kind,
        "target": target,
        "created_at": created_at or iso_z(datetime.now(timezone.utc) - timedelta(hours=2)),
        "requested_at": None,
        "fire_at": fire_at,
        "quota_status": "ok",
        "outcome": outcome,
        "outcome_checked_at": None,
        "progress_mark": None,
        "resume_count": 0,
        "outcome_reason": None,
        "dispatch_plan_sha": None,
    }


def listing_entry(repo_root: str, entry_id: str, enabled: bool = True,
                  title: str = RECOGNITION_TITLE, prompt: str | None = None) -> dict:
    if prompt is None:
        prompt = (
            RECOGNITION_OPENING + " " + repo_root
            + ". Run the maintenance skill scheduler turn end to end."
        )
    return {
        "automationId": entry_id,
        "title": title,
        "prompt": prompt,
        "enabled": enabled,
        "lifecycleStatus": "active" if enabled else "completed",
        "nextRunAt": iso_z(datetime.now(timezone.utc) + timedelta(minutes=90)),
        "runCount": 3,
        "recurring": True,
    }


def write_state(root: Path, drop_keys: tuple[str, ...] = (), **overrides) -> Path:
    """Write a full schema-4-shaped scheduler state file under the fixture root."""
    now = datetime.now(timezone.utc)
    state = {
        "schema": 4,
        "last_run_at": iso_z(now - timedelta(hours=1)),
        "parent_automation_id": "parent-live-1",
        "parent_absent_since": None,
        "pending_dispatch": None,
        "park_proposals": [],
        "rate_limited_events": [],
        "survey": {"open_backlog": 0, "open_plans": 0, "digest_intact_plans": 0},
        "decision": {"execution": "noop", "authoring": "noop"},
        "decision_reason": {"execution": "nothing dispatchable", "authoring": "nothing uncovered"},
        "pricing_cache": {
            "peak_window": "Mon-Fri 14:00-18:00 UTC+8",
            "multipliers": "0.4x off-peak, 1.2x peak",
            "last_verified": "2026-09-01",
            "source": "usage-revision notice",
        },
        "turn_error": None,
        "rearm_note": None,
        "children": [],
        "consecutive_failures": 0,
        "consecutive_turn_errors": 0,
        "alert": None,
    }
    state.update(overrides)
    for key in drop_keys:
        state.pop(key, None)
    path = root / ".ai-playbook" / "scheduler-state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return path


def run_check(repo_root: str, state_path: Path | None = None,
              listing: Path | None = None,
              cwd: Path | None = None) -> subprocess.CompletedProcess:
    args = [sys.executable, str(SCRIPT), "--repo-root", repo_root]
    if state_path is not None:
        args += ["--state-path", str(state_path)]
    if listing is not None:
        args += ["--listing-json", str(listing)]
    return subprocess.run(args, capture_output=True, text=True, timeout=120,
                          cwd=str(cwd) if cwd is not None else None)


def parse_verdict(proc: subprocess.CompletedProcess) -> dict:
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    assert lines, "no verdict on stdout: rc=%s stderr=%r" % (proc.returncode, proc.stderr)
    return json.loads(lines[0])


def with_field_value(raw: str, field: str, json_value: str) -> str:
    """Test-local surgical substitution of one top-level field's value."""
    pattern = re.compile(r'("%s"\s*:\s*)(null|"(?:[^"\\]|\\.)*")' % re.escape(field))
    out, count = pattern.subn(lambda m: m.group(1) + json_value, raw, count=1)
    assert count == 1, "field %s not found in fixture text" % field
    return out


# --------------------------------------------------------------------------- #
# The eleven plan checkboxes, one test per checkbox, in plan order.
# --------------------------------------------------------------------------- #
def test_class_parent_ok(tmp_path):
    """[class: REPOSITORY_TEST] Recorded live parent and null
    parent_absent_since: class parent-ok, no bookkeeping edits, rc 0."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id="parent-live-1",
                        parent_absent_since=None)
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    assert verdict["bookkeeping"] is None
    assert verdict["listing_used"] is False
    assert verdict["rearm_required"] is False
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"


def test_class_surrendered_live_child(tmp_path):
    """[class: REPOSITORY_TEST] Absent parent with a pending children[] entry
    whose fire_at is 1 hour past and no failed outcome: class
    surrendered-live-child and no re-arm decision."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    child = child_entry(fire_at=iso_z(now - timedelta(hours=1)), outcome="pending")
    state = write_state(tmp_path, parent_automation_id="parent-live-1",
                        parent_absent_since=iso_z(now - timedelta(minutes=30)),
                        children=[child])
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "surrendered-live-child"
    assert verdict["rearm_required"] is False
    assert verdict["bookkeeping"] is None
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"


def test_class_ghost_pending_does_not_suppress_darkness(tmp_path):
    """[class: REPOSITORY_TEST] Pending entry whose fire_at is 7 hours past
    with a failed outcome and parent_absent_since older than one cadence
    period (2 hours): class darkness-rearm-required."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    ghost = child_entry(fire_at=iso_z(now - timedelta(hours=7)), outcome="failed")
    write_state(tmp_path, parent_automation_id="parent-live-1",
                parent_absent_since=iso_z(now - timedelta(hours=3)),
                children=[ghost])

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "darkness-rearm-required"
    assert verdict["rearm_required"] is True
    assert verdict["bookkeeping"] is None


def test_pause_record_note_surfaced_beside_verdict(tmp_path):
    """[class: REPOSITORY_TEST] A notes[] entry carrying the structured
    `parent-paused-empty-queue|` prefix without a disposition suffix surfaces
    the deliberate-pause note beside the verdict (no new verdict class, the
    existing vocabulary unchanged); a dispositioned pause record and a plain
    absent parent surface no such note."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    pause_record_text = (
        "parent-paused-empty-queue|automation_id=parent-live-1|queue_depths=0,0"
    )
    paused = [{"at": iso_z(now - timedelta(hours=3)),
               "note": pause_record_text}]
    write_state(tmp_path, parent_automation_id="parent-live-1",
                parent_absent_since=iso_z(now - timedelta(hours=3)),
                notes=paused)

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "darkness-rearm-required"
    assert verdict["rearm_required"] is True
    assert any("parent-paused-empty-queue" in n for n in verdict["notes"])
    assert any("deliberate pause" in n for n in verdict["notes"])

    # A dispositioned pause record (the consuming re-arm recorded its suffix)
    # is consumed: no deliberate-pause note.
    dispositioned_dir = tmp_path / "dispositioned"
    dispositioned = [{"at": iso_z(now - timedelta(hours=3)),
                      "note": pause_record_text + "|disposition=deleted"}]
    write_state(dispositioned_dir, parent_automation_id="parent-live-1",
                parent_absent_since=iso_z(now - timedelta(hours=3)),
                notes=dispositioned)
    proc_done = run_check(str(dispositioned_dir))
    assert proc_done.returncode == 0
    verdict_done = parse_verdict(proc_done)
    assert verdict_done["class"] == "darkness-rearm-required"
    assert not any("parent-paused-empty-queue" in n for n in verdict_done["notes"])

    # A plain absent parent (no pause record): no note at all.
    plain_dir = tmp_path / "plain"
    write_state(plain_dir, parent_automation_id="parent-live-1",
                parent_absent_since=iso_z(now - timedelta(hours=3)))
    proc_plain = run_check(str(plain_dir))
    assert proc_plain.returncode == 0
    verdict_plain = parse_verdict(proc_plain)
    assert verdict_plain["class"] == "darkness-rearm-required"
    assert verdict_plain["notes"] == []


def test_class_fresh_absence_listing_required(tmp_path):
    """[class: REPOSITORY_TEST] Absent parent, no live pending child, and
    parent_absent_since younger than one cadence period: class
    listing-required with reason fresh-absence and no bookkeeping edits."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    state = write_state(tmp_path, parent_automation_id="parent-live-1",
                        parent_absent_since=iso_z(now - timedelta(minutes=30)),
                        children=[])
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "listing-required"
    assert verdict["reason"] == "fresh-absence"
    assert verdict["rearm_required"] is False
    assert verdict["bookkeeping"] is None
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"


@pytest.mark.parametrize("variant", ["null", "missing"])
def test_class_null_parent_id_listing_required(tmp_path, variant):
    """[class: REPOSITORY_TEST] Null or missing parent_automation_id and no
    live pending child: class listing-required with reason null-parent-id and
    no bookkeeping edits."""
    root = str(tmp_path)
    drop = ("parent_automation_id",) if variant == "missing" else ()
    state = write_state(tmp_path, drop_keys=drop,
                        parent_automation_id=None, children=[])
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "listing-required"
    assert verdict["reason"] == "null-parent-id"
    assert verdict["bookkeeping"] is None
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"


def test_class_stale_state_file(tmp_path):
    """[class: REPOSITORY_TEST] State file whose last write is older than one
    cadence period: class stale-state-listing-required (the staleness escape)
    and no bookkeeping edits."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id="parent-live-1",
                        parent_absent_since=None)
    past = time.time() - 3 * 3600
    os.utime(state, (past, past))
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "stale-state-listing-required"
    assert verdict["rearm_required"] is False
    assert verdict["bookkeeping"] is None
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"


def test_no_state_file_skipped_reason(tmp_path):
    """[class: REPOSITORY_TEST] No scheduler state file: the explicit
    skipped-reason no-scheduler-state-file, rc 0, and an inert verdict."""
    root = str(tmp_path)
    missing = tmp_path / "nowhere" / "scheduler-state.json"

    proc = run_check(root, state_path=missing)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "no-scheduler-state-file"
    assert verdict["reason"] == "no-scheduler-state-file"
    assert verdict["skipped"] is True
    assert verdict["bookkeeping"] is None
    assert not missing.exists(), "the check created the state file it did not find"
    # The skip is a classified verdict: the exit channel still passes and
    # the run ends with the final OUTCOME line.
    outcome_lines = [l for l in proc.stdout.splitlines() if l.startswith("OUTCOME:")]
    assert outcome_lines == ["OUTCOME: pass"]


def test_malformed_state_file_fails_loud(tmp_path):
    """[class: REPOSITORY_TEST] Unparseable JSON: tool error (exit 3, the
    malformed-state arm's contract home) and a loud error, never a silent
    pass; the verdict JSON stays the parseable payload with the final
    OUTCOME line following it."""
    root = str(tmp_path)
    state = write_state(tmp_path)
    state.write_text("{ this is not json", encoding="utf-8")
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)

    assert proc.returncode == 3
    verdict = parse_verdict(proc)
    assert verdict["class"] == "malformed"
    assert proc.stderr.strip(), "malformed state must fail loud on stderr"
    assert "not parseable JSON" in proc.stderr
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"
    outcome_lines = [l for l in proc.stdout.splitlines() if l.startswith("OUTCOME:")]
    assert outcome_lines == ["OUTCOME: tool_error"]
    assert proc.stdout.splitlines()[-1] == "OUTCOME: tool_error"


# --------------------------------------------------------------------------- #
# Outcome-contract arms (scripts/OUTCOME_CONTRACT.md): every classified
# verdict passes on the exit channel with a final OUTCOME line; the
# malformed-state and unexpected-exception arms are tool error (exit 3);
# argparse usage violations override to exit 3.
# --------------------------------------------------------------------------- #
def test_classified_verdict_outcome_pass(tmp_path):
    """[class: REPOSITORY_TEST] A classified verdict (parent-ok): rc 0 with
    the verdict JSON as the machine-readable payload and exactly one final
    `OUTCOME: pass` line after the human summary."""
    root = str(tmp_path)
    write_state(tmp_path, parent_automation_id="parent-live-1",
                parent_absent_since=None)

    proc = run_check(root)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    lines = [l for l in proc.stdout.splitlines() if l.strip()]
    assert lines[-1] == "OUTCOME: pass"
    assert sum(1 for l in lines if l.startswith("OUTCOME:")) == 1
    assert json.loads(lines[0])["check"] == "rearm-on-touch"


def test_unexpected_exception_is_tool_error(tmp_path):
    """[class: REPOSITORY_TEST] An unexpected internal failure (the state
    path resolves to a directory, so the read raises outside the malformed
    class): tool error exit 3 with the loud error and the final
    `OUTCOME: tool_error` line after the verdict JSON, never a silent
    pass and never rc 2."""
    root = str(tmp_path)
    state_dir = tmp_path / "state-is-a-directory"
    state_dir.mkdir()

    proc = run_check(root, state_path=state_dir)

    assert proc.returncode == 3
    verdict = parse_verdict(proc)
    assert verdict["class"] == "malformed"
    assert "unexpected" in proc.stderr
    lines = [l for l in proc.stdout.splitlines() if l.strip()]
    assert lines[-1] == "OUTCOME: tool_error"


def test_unknown_flag_usage_violation_is_tool_error():
    """[class: REPOSITORY_TEST] An unknown flag is a usage violation:
    tool error exit 3 (argparse's default exit 2 overridden), with the
    OUTCOME line on stderr beside the usage text. Bare invocation is the
    modeled skipped verdict at exit 0, not a usage shape."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--no-such-flag"],
        capture_output=True, text=True, timeout=120,
    )
    assert proc.returncode == 3
    assert "OUTCOME: tool_error" in proc.stderr


def test_listing_input_armed_again_bookkeeping(tmp_path):
    """[class: REPOSITORY_TEST] --listing-json whose parsed content shows an
    ENABLED recognition match (title match, prompt opening match, resolved
    repo root contained) and a set parent_absent_since: parent_absent_since
    cleared and rearm_note cleared in one atomic targeted edit with no other
    field touched."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    state = write_state(tmp_path, parent_automation_id="parent-live-1",
                        parent_absent_since=iso_z(now - timedelta(hours=3)),
                        rearm_note="re-arm refused: create refused twice")
    raw_before = state.read_text(encoding="utf-8")
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(
        json.dumps([listing_entry(root, "parent-live-1", enabled=True)]),
        encoding="utf-8",
    )

    proc = run_check(root, listing=listing_path)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    assert verdict["listing_used"] is True
    assert verdict["recognition_matches"] == 1
    raw_after = state.read_text(encoding="utf-8")
    after = json.loads(raw_after)
    assert after["parent_absent_since"] is None
    assert after["rearm_note"] is None
    assert after["parent_automation_id"] == "parent-live-1"
    # Byte-for-byte: exactly the two named field values moved, nothing else.
    expected = with_field_value(raw_before, "parent_absent_since", "null")
    expected = with_field_value(expected, "rearm_note", "null")
    assert raw_after == expected


def test_malformed_listing_is_tool_error(tmp_path):
    """[class: REPOSITORY_TEST] --listing-json whose content is unparseable:
    tool error (exit 3, the malformed arm's contract home) and a loud
    error, never a silent pass; the state file stays byte-identical and
    the verdict JSON stays the parseable payload with the final OUTCOME
    line following it."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id="parent-live-1",
                        parent_absent_since=None)
    raw_before = state.read_text(encoding="utf-8")
    listing_path = tmp_path / "listing.json"
    listing_path.write_text("{ this is not json", encoding="utf-8")

    proc = run_check(root, listing=listing_path)

    assert proc.returncode == 3
    verdict = parse_verdict(proc)
    assert verdict["class"] == "malformed"
    assert proc.stderr.strip(), "malformed listing must fail loud on stderr"
    assert "listing input is not parseable JSON" in proc.stderr
    assert state.read_text(encoding="utf-8") == raw_before, "state file was edited"
    outcome_lines = [l for l in proc.stdout.splitlines() if l.startswith("OUTCOME:")]
    assert outcome_lines == ["OUTCOME: tool_error"]
    assert proc.stdout.splitlines()[-1] == "OUTCOME: tool_error"


def test_listing_json_accepts_inline_literal(tmp_path):
    """[class: REPOSITORY_TEST] The witnessed inline-object invocation
    (plan 2026-11-13-machinery-cli-operand-self-description Task 2): an
    inline JSON object parses as a listing beside the path and stdin
    forms; the verdict reports the listing used."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id=None,
                        parent_absent_since=None)
    proc = run_check(root, state_path=state, listing='{"automations": []}')
    assert proc.returncode == 0, proc.stderr
    verdict = parse_verdict(proc)
    assert verdict["listing_used"] is True


def test_listing_json_inline_array_parses_like_file_array(tmp_path):
    """[class: REPOSITORY_TEST] A literal JSON array parses exactly like
    an array delivered by file (the consumer's bare-array acceptance)."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id=None,
                        parent_absent_since=None)
    inline = run_check(root, state_path=state, listing="[]")
    assert inline.returncode == 0, inline.stderr
    assert parse_verdict(inline)["listing_used"] is True


def test_listing_json_scalar_literal_takes_shape_refusal(tmp_path):
    """[class: REPOSITORY_TEST] A JSON scalar literal (parses but neither
    array nor object) takes the existing shape refusal naming
    array-or-object, even when a same-named readable file exists; the
    same file parses when passed as an absolute or ./-prefixed path
    (the disambiguation-order pin)."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id=None,
                        parent_absent_since=None)
    # The same-named readable file exists BEFORE the bare-name run, so the
    # bare run exercises the discriminating scenario: under the rejected
    # path-exists-first detection order this bare name would be read as a
    # file, so the shape refusal below kills that mutant.
    pathed = tmp_path / "123"
    pathed.write_text("[]", encoding="utf-8")
    bare = run_check(root, state_path=state, listing="123", cwd=tmp_path)
    assert bare.returncode == 3
    assert "neither an array nor an object" in bare.stderr
    via_abs = run_check(root, state_path=state, listing=str(pathed))
    assert via_abs.returncode == 0, via_abs.stderr
    via_dot = run_check(root, state_path=state, listing=str(tmp_path / "." / "123"))
    assert via_dot.returncode == 0, via_dot.stderr


def test_listing_json_unreadable_names_three_forms(tmp_path):
    """[class: REPOSITORY_TEST] Input that is neither JSON nor a readable
    path: the classified refusal (exit 3, OUTCOME: tool_error) whose
    reason names all three accepted forms; a path whose content is
    unparseable keeps the existing 'listing input is not parseable JSON'
    pin; the stdin form stays unchanged."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id=None,
                        parent_absent_since=None)
    bad = run_check(root, state_path=state,
                    listing=str(tmp_path / "no-such-file.json"))
    assert bad.returncode == 3
    assert bad.stdout.splitlines()[-1] == "OUTCOME: tool_error"
    for form in ("inline JSON object", "path to a listing file", "stdin"):
        assert form in bad.stderr, form
    raw_listing = tmp_path / "broken.json"
    raw_listing.write_text("{ not json", encoding="utf-8")
    unparseable = run_check(root, state_path=state, listing=str(raw_listing))
    assert unparseable.returncode == 3
    assert "listing input is not parseable JSON" in unparseable.stderr


def test_listing_json_stdin_form_unchanged(tmp_path):
    """[class: REPOSITORY_TEST] The '-' stdin form parses a listing exactly
    as before the inline-literal acceptance landed (regression pin beside
    the edited detection code; plan 2026-11-13-machinery-cli-operand-
    self-description Task 2)."""
    root = str(tmp_path)
    state = write_state(tmp_path, parent_automation_id=None,
                        parent_absent_since=None)
    args = [sys.executable, str(SCRIPT), "--repo-root", root,
            "--state-path", str(state), "--listing-json", "-"]
    proc = subprocess.run(args, input='{"automations": []}',
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    assert parse_verdict(proc)["listing_used"] is True


def test_listing_json_help_names_three_forms():
    """[class: IMPLEMENTATION_REQUIRED] The --listing-json help text names
    the three accepted forms."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"],
        capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0
    help_text = " ".join(proc.stdout.split())
    for form in ("inline automation listing JSON object", "path to a listing JSON file", "stdin"):
        assert form in help_text, form


def test_adoption_guards(tmp_path):
    """[class: REPOSITORY_TEST] A listing match whose id differs from the
    recorded one: no adoption when the recorded id is itself live-enabled;
    adoption (with the earliest parent_absent_since retention rule) when the
    recorded id is absent-or-disabled."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)

    # (a) recorded id live-enabled in the listing: no adoption.
    state = write_state(tmp_path, parent_automation_id="parent-A",
                        parent_absent_since=iso_z(now - timedelta(hours=1)),
                        rearm_note="refused once")
    listing_a = tmp_path / "listing-a.json"
    listing_a.write_text(json.dumps([
        listing_entry(root, "parent-A"),
        listing_entry(root, "parent-B"),
    ]), encoding="utf-8")
    proc = run_check(root, listing=listing_a)
    assert proc.returncode == 0
    after = json.loads(state.read_text(encoding="utf-8"))
    assert after["parent_automation_id"] == "parent-A", "adopted over a live parent"
    assert after["parent_absent_since"] is None
    assert after["rearm_note"] is None
    assert parse_verdict(proc)["class"] == "parent-ok"

    # (b) recorded id absent from the listing: adoption happens.
    state = write_state(tmp_path, parent_automation_id="parent-A",
                        parent_absent_since=iso_z(now - timedelta(hours=3)),
                        rearm_note="refused once")
    listing_b = tmp_path / "listing-b.json"
    listing_b.write_text(json.dumps([listing_entry(root, "parent-B")]),
                         encoding="utf-8")
    proc = run_check(root, listing=listing_b)
    assert proc.returncode == 0
    after = json.loads(state.read_text(encoding="utf-8"))
    assert after["parent_automation_id"] == "parent-B", "differing-id match not adopted"
    assert after["parent_absent_since"] is None
    assert after["rearm_note"] is None
    assert parse_verdict(proc)["class"] == "parent-ok"

    # (b2) recorded id present but disabled (lingered completed record):
    # treated as absent, so adoption still happens.
    state = write_state(tmp_path, parent_automation_id="parent-A",
                        parent_absent_since=iso_z(now - timedelta(hours=3)))
    listing_b2 = tmp_path / "listing-b2.json"
    listing_b2.write_text(json.dumps([
        listing_entry(root, "parent-A", enabled=False),
        listing_entry(root, "parent-B"),
    ]), encoding="utf-8")
    proc = run_check(root, listing=listing_b2)
    assert proc.returncode == 0
    after = json.loads(state.read_text(encoding="utf-8"))
    assert after["parent_automation_id"] == "parent-B", "disabled recorded id blocked adoption"

    # (c) earliest-value retention: an existing absence keeps the earlier
    # value and is never refreshed to a later observation's timestamp.
    earlier = iso_z(now - timedelta(hours=5))
    state = write_state(tmp_path, parent_automation_id="parent-A",
                        parent_absent_since=earlier)
    listing_c = tmp_path / "listing-c.json"
    listing_c.write_text(json.dumps([
        listing_entry(root, "foreign-1", enabled=True, title="Some other title",
                      prompt="an unrelated prompt"),
    ]), encoding="utf-8")
    proc = run_check(root, listing=listing_c)
    assert proc.returncode == 0
    after = json.loads(state.read_text(encoding="utf-8"))
    assert after["parent_absent_since"] == earlier, "earliest absence value was refreshed"
    verdict = parse_verdict(proc)
    assert verdict["class"] == "darkness-rearm-required"
    assert verdict["rearm_required"] is True

    # (d) first observation: a null field is set at the observation time.
    state = write_state(tmp_path, parent_automation_id="parent-A",
                        parent_absent_since=None)
    listing_d = tmp_path / "listing-d.json"
    listing_d.write_text(json.dumps([]), encoding="utf-8")
    before_observation = datetime.now(timezone.utc) - timedelta(seconds=5)
    proc = run_check(root, listing=listing_d)
    assert proc.returncode == 0
    after = json.loads(state.read_text(encoding="utf-8"))
    observed = parse_iso(after["parent_absent_since"])
    assert before_observation <= observed <= datetime.now(timezone.utc) + timedelta(seconds=5)
    verdict = parse_verdict(proc)
    assert verdict["class"] == "listing-required"
    assert verdict["reason"] == "fresh-absence"


def test_bookkeeping_edit_atomic_no_other_field(tmp_path, monkeypatch, capsys):
    """[class: REPOSITORY_TEST] Any bookkeeping scenario: the write goes
    through a temp file plus atomic replace, changing only the named fields,
    preserving all others byte-for-byte."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    state = write_state(tmp_path, parent_automation_id="parent-A",
                        parent_absent_since=iso_z(now - timedelta(minutes=30)),
                        rearm_note="refused once")
    raw_before = state.read_text(encoding="utf-8")
    parsed_before = json.loads(raw_before)
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(json.dumps([listing_entry(root, "parent-B")]),
                             encoding="utf-8")

    calls = []
    real_replace = os.replace

    def spy(src, dst):
        calls.append((os.fspath(src), os.fspath(dst)))
        return real_replace(src, dst)

    monkeypatch.setattr(os, "replace", spy)

    rc = rearm_on_touch.main([
        "--repo-root", root,
        "--state-path", str(state),
        "--listing-json", str(listing_path),
    ])

    assert rc == 0
    captured = capsys.readouterr()
    verdict = json.loads(captured.out.splitlines()[0])
    # Atomic replace: exactly one, into the state path, from a sibling temp
    # name that the replace itself consumed.
    assert len(calls) == 1, "bookkeeping must land through one os.replace"
    src, dst = calls[0]
    assert dst == str(state)
    assert src != dst
    assert os.path.dirname(src) == os.path.dirname(dst)
    assert not os.path.exists(src), "temp file survived the replace"
    assert sorted(p.name for p in state.parent.iterdir()) == sorted(
        [state.name, "scheduler-state.lock"]
    ), "unexpected state-write files"
    lock_metadata = json.loads(
        (state.parent / "scheduler-state.lock").read_text(encoding="utf-8")
    )
    assert lock_metadata["status"] == "released"
    assert lock_metadata["operation"] == "rearm-on-touch-listing-edit"
    # Only the named fields changed; every other line is byte-identical.
    raw_after = state.read_text(encoding="utf-8")
    expected = with_field_value(raw_before, "parent_automation_id", '"parent-B"')
    expected = with_field_value(expected, "parent_absent_since", "null")
    expected = with_field_value(expected, "rearm_note", "null")
    assert raw_after == expected
    parsed_after = json.loads(raw_after)
    for key, value in parsed_before.items():
        if key in ("parent_automation_id", "parent_absent_since", "rearm_note"):
            continue
        assert parsed_after[key] == value, "field %s moved unexpectedly" % key
    # The verdict reports the three applied edits.
    assert set(verdict["bookkeeping"]) == {
        "parent_automation_id", "parent_absent_since", "rearm_note"
    }
    assert verdict["class"] == "parent-ok"


def test_bookkeeping_lock_timeout_refuses_without_writing(tmp_path, monkeypatch):
    state = write_state(tmp_path, parent_automation_id="parent-A")
    before = state.read_bytes()

    def refuse(*args, **kwargs):
        raise rearm_on_touch.StateWriteLockTimeout(
            tmp_path / "scheduler-state.lock",
            2.0,
            {"pid": 4321, "operation": "peer-edit", "started_at": "now"},
        )

    monkeypatch.setattr(rearm_on_touch, "scheduler_state_write_lock", refuse)
    with pytest.raises(
        rearm_on_touch.RearmError,
        match="last-recorded metadata pid=4321, operation=peer-edit",
    ):
        rearm_on_touch.apply_bookkeeping(state, {"parent_automation_id": "parent-B"})
    assert state.read_bytes() == before


def test_listing_lock_timeout_refuses_without_writing(tmp_path, monkeypatch):
    state = write_state(tmp_path, parent_automation_id="parent-A")
    before = state.read_bytes()

    def refuse(*args, **kwargs):
        raise rearm_on_touch.StateWriteLockTimeout(
            tmp_path / "scheduler-state.lock",
            2.0,
            {"pid": 4321, "operation": "peer-edit", "started_at": "now"},
        )

    monkeypatch.setattr(rearm_on_touch, "scheduler_state_write_lock", refuse)
    with pytest.raises(
        rearm_on_touch.RearmError,
        match="last-recorded metadata pid=4321, operation=peer-edit",
    ):
        rearm_on_touch.classify_with_listing(
            {}, state, [], str(tmp_path), datetime.now(timezone.utc), False, []
        )
    assert state.read_bytes() == before


def test_pre_field_state_file_self_heals_structural_insert(tmp_path):
    """[class: REPOSITORY_TEST] The witnessed stale-state invocation shape
    (origin docs/history/backlog/2026-11-11-rearm-state-insert-forward-compat.md):
    a pre-field state file missing parent_absent_since no longer ends every
    observation in the same skip-with-report refusal. With --listing-json
    showing an ENABLED recognition match, the armed-again clear inserts the
    missing BOOKKEEPING_FIELDS key atomically in the tool's own
    read-modify-write loop, byte-preserving every other byte; a field outside
    the tool's own tuple still refuses a structural insert."""
    root = str(tmp_path)
    state = write_state(tmp_path, drop_keys=("parent_absent_since",))
    raw_before = state.read_text(encoding="utf-8")
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(
        json.dumps([listing_entry(root, "parent-live-1", enabled=True)]),
        encoding="utf-8",
    )

    proc = run_check(root, listing=listing_path)

    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    assert verdict["listing_used"] is True
    raw_after = state.read_text(encoding="utf-8")
    after = json.loads(raw_after)
    assert after["parent_absent_since"] is None
    assert after["parent_automation_id"] == "parent-live-1"
    assert after["rearm_note"] is None
    # Byte-for-byte elsewhere: the insert lands exactly before the closing
    # brace, no other byte of the file moves.
    idx = raw_before.rindex("}")
    expected = (raw_before[:idx]
                + ',\n  "parent_absent_since": null\n'
                + raw_before[idx:])
    assert raw_after == expected
    # The verdict reports the inserted edit alongside the armed-again clear.
    assert set(verdict["bookkeeping"]) >= {"parent_absent_since"}
    assert verdict["bookkeeping"]["parent_absent_since"]["to"] is None


def test_structural_insert_refusal_kept_outside_bookkeeping_fields(tmp_path):
    """[class: REPOSITORY_TEST] A missing field outside BOOKKEEPING_FIELDS
    still refuses a structural insert (fail-closed toward foreign schema
    drift, the guard the fix narrows rather than removes)."""
    state = write_state(tmp_path, drop_keys=("children",))
    with pytest.raises(rearm_on_touch.RearmError, match="refusing a structural insert"):
        rearm_on_touch.apply_bookkeeping(state, {"children": []})


def test_empty_object_state_file_refuses_insert(tmp_path):
    """[class: REPOSITORY_TEST] A memberless ({}) state file refuses the
    insert fail-closed instead of splicing invalid JSON (the splice grammar
    assumes an existing last member; the old unconditional refusal kept this
    shape loud too)."""
    state = write_state(tmp_path)
    state.write_text("{}\n", encoding="utf-8")
    with pytest.raises(rearm_on_touch.RearmError, match="empty JSON object"):
        rearm_on_touch.apply_bookkeeping(state, {"parent_absent_since": None})


def test_typed_drifted_own_field_keeps_loud_refusal(tmp_path):
    """[class: REPOSITORY_TEST] A tuple key present with a value the field
    pattern cannot match (typed drift, e.g. a hand-edited number) keeps the
    loud structural-insert refusal instead of degrading into a duplicate-key
    insert; genuinely missing keys are the only insert path."""
    state = write_state(tmp_path, parent_absent_since=123)
    with pytest.raises(rearm_on_touch.RearmError,
                       match="field pattern cannot"):
        rearm_on_touch.apply_bookkeeping(state, {"parent_absent_since": None})


def test_armed_again_retains_live_bound_rearm_note_until_cadence_expires(tmp_path):
    """[class: REPOSITORY_TEST] An armed-again listing retains a fresh
    reactivation-patch-unverified live bound matching token and parent id,
    then clears it once the two-hour cadence period expires."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    fresh_note = (
        "reactivation-patch-unverified|parent-live-1|%s\n"
        "patch returned not-reactivated record"
    ) % iso_z(now - timedelta(minutes=30))
    state = write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=iso_z(now - timedelta(hours=1)),
        rearm_note=fresh_note,
    )
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(
        json.dumps([listing_entry(root, "parent-live-1", enabled=True)]),
        encoding="utf-8",
    )

    proc = run_check(root, listing=listing_path)
    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    assert verdict["listing_used"] is True
    after = json.loads(state.read_text(encoding="utf-8"))
    assert after["parent_absent_since"] is None
    assert after["rearm_note"] == fresh_note
    assert "rearm_note" not in verdict["bookkeeping"]

    aged_note = (
        "reactivation-patch-unverified|parent-live-1|%s\n"
        "patch returned not-reactivated record"
    ) % iso_z(now - timedelta(hours=2, minutes=5))
    write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=aged_note,
    )
    proc_expired = run_check(root, listing=listing_path)
    assert proc_expired.returncode == 0
    verdict_expired = parse_verdict(proc_expired)
    assert verdict_expired["class"] == "parent-ok"
    after_expired = json.loads(state.read_text(encoding="utf-8"))
    assert after_expired["rearm_note"] is None
    assert verdict_expired["bookkeeping"]["rearm_note"]["to"] is None


@pytest.mark.parametrize(
    "case",
    ["unstructured", "aged-bound", "future-bound", "mismatched-token", "mismatched-parent-id"],
)
def test_armed_again_clears_unstructured_aged_and_nonmatching_rearm_notes(tmp_path, case):
    """[class: REPOSITORY_TEST] An armed-again listing clears unstructured
    notes, aged or future-dated bounds, and fresh bounds whose token or parent
    id does not match."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    fresh_ts = iso_z(now - timedelta(minutes=30))
    aged_ts = iso_z(now - timedelta(hours=3))
    future_ts = iso_z(now + timedelta(minutes=30))
    notes_by_case = {
        "unstructured": "re-arm refused: create refused twice",
        "aged-bound": "reactivation-patch-unverified|parent-live-1|%s" % aged_ts,
        "future-bound": "reactivation-patch-unverified|parent-live-1|%s" % future_ts,
        "mismatched-token": "unknown-defect-token|parent-live-1|%s" % fresh_ts,
        "mismatched-parent-id": "reactivation-patch-unverified|parent-other-9|%s" % fresh_ts,
    }
    state = write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=iso_z(now - timedelta(hours=1)),
        rearm_note=notes_by_case[case],
    )
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(
        json.dumps([listing_entry(root, "parent-live-1", enabled=True)]),
        encoding="utf-8",
    )

    proc = run_check(root, listing=listing_path)
    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    after = json.loads(state.read_text(encoding="utf-8"))
    assert after["rearm_note"] is None
    assert verdict["bookkeeping"]["rearm_note"]["to"] is None


def test_armed_again_retains_migration_arm_and_whitespace_live_bounds(tmp_path):
    """[class: REPOSITORY_TEST] Migration-arm -leg bounds targeting an enabled
    old-form repo-span record and whitespace-delimited live bounds with a
    trailing pipe are retained on an armed-again listing."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    fresh_ts = iso_z(now - timedelta(minutes=20))
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(
        json.dumps([
            listing_entry(root, "parent-live-1", enabled=True),
            listing_entry(root, "old-form-2", enabled=True, title="Legacy scheduler"),
        ]),
        encoding="utf-8",
    )

    migration_note = "refused-delete-leg|old-form-2|%s" % fresh_ts
    state = write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=migration_note,
    )
    proc = run_check(root, listing=listing_path)
    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    assert verdict["bookkeeping"] is None
    assert json.loads(state.read_text(encoding="utf-8"))["rearm_note"] == migration_note

    ws_note = "reactivation-patch-refused parent-live-1 %s reason a|b" % fresh_ts
    write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=ws_note,
    )
    proc_ws = run_check(root, listing=listing_path)
    assert proc_ws.returncode == 0
    assert json.loads(state.read_text(encoding="utf-8"))["rearm_note"] == ws_note


@pytest.mark.parametrize("token", ["parent-sync-refused", "parent-sync-unverified"])
def test_armed_again_parent_sync_live_bound_retention_expiry_and_mismatch(tmp_path, token):
    """[class: REPOSITORY_TEST] An armed-again listing retains fresh
    parent-sync-refused and parent-sync-unverified live bounds for the matching
    parent id inside CADENCE, and clears them past CADENCE or on id mismatch."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    listing_path = tmp_path / "listing.json"
    listing_path.write_text(
        json.dumps([listing_entry(root, "parent-live-1", enabled=True)]),
        encoding="utf-8",
    )

    fresh_note = "%s|parent-live-1|%s\nlive-parent CronUpdate bound" % (
        token, iso_z(now - timedelta(minutes=30))
    )
    state = write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=fresh_note,
    )
    proc_fresh = run_check(root, listing=listing_path)
    assert proc_fresh.returncode == 0
    verdict_fresh = parse_verdict(proc_fresh)
    assert verdict_fresh["class"] == "parent-ok"
    assert verdict_fresh["bookkeeping"] is None
    assert json.loads(state.read_text(encoding="utf-8"))["rearm_note"] == fresh_note

    aged_note = "%s|parent-live-1|%s" % (token, iso_z(now - timedelta(hours=2, minutes=5)))
    write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=aged_note,
    )
    proc_aged = run_check(root, listing=listing_path)
    assert proc_aged.returncode == 0
    verdict_aged = parse_verdict(proc_aged)
    assert verdict_aged["class"] == "parent-ok"
    assert verdict_aged["bookkeeping"]["rearm_note"]["to"] is None
    assert json.loads(state.read_text(encoding="utf-8"))["rearm_note"] is None

    mismatch_note = "%s|parent-other-9|%s" % (token, iso_z(now - timedelta(minutes=30)))
    write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=mismatch_note,
    )
    proc_mismatch = run_check(root, listing=listing_path)
    assert proc_mismatch.returncode == 0
    verdict_mismatch = parse_verdict(proc_mismatch)
    assert verdict_mismatch["class"] == "parent-ok"
    assert verdict_mismatch["bookkeeping"]["rearm_note"]["to"] is None
    assert json.loads(state.read_text(encoding="utf-8"))["rearm_note"] is None


@pytest.mark.parametrize(
    ("token", "bound_id", "age"),
    [
        ("parent-sync-refused", "parent-live-1", timedelta(minutes=30)),
        ("parent-sync-refused", "parent-live-1", timedelta(hours=2, minutes=30)),
        ("parent-sync-unverified", "parent-live-1", timedelta(minutes=30)),
        ("parent-sync-unverified", "parent-live-1", timedelta(hours=2, minutes=30)),
        ("refused-delete-leg", "old-form-2", timedelta(minutes=30)),
    ],
)
def test_state_first_live_bound_rearm_note_requires_listing_within_two_cadences(
    tmp_path, token, bound_id, age
):
    """[class: REPOSITORY_TEST] State-first returns listing-required with reason
    live-bound-rearm-note for valid non-empty-id LIVE_BOUND_TOKENS notes within
    2 * CADENCE, including differing-id migration bounds."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    note = "%s|%s|%s" % (token, bound_id, iso_z(now - age))
    state = write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=note,
    )
    raw_before = state.read_text(encoding="utf-8")

    proc = run_check(root)
    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "listing-required"
    assert verdict["reason"] == "live-bound-rearm-note"
    assert verdict["bookkeeping"] is None
    assert state.read_text(encoding="utf-8") == raw_before


@pytest.mark.parametrize(
    "case",
    ["past-two-cadences", "future-dated", "empty-id", "unknown-token", "unstructured"],
)
def test_state_first_ignores_aged_future_empty_id_unknown_and_unstructured_rearm_notes(
    tmp_path, case
):
    """[class: REPOSITORY_TEST] State-first returns parent-ok without spurious
    listing when rearm_note is past 2 * CADENCE, future-dated, missing its
    automation id, using an unknown token, or unstructured."""
    root = str(tmp_path)
    now = datetime.now(timezone.utc)
    notes_by_case = {
        "past-two-cadences": "parent-sync-refused|parent-live-1|%s" % iso_z(
            now - timedelta(hours=4, minutes=5)
        ),
        "future-dated": "parent-sync-unverified|parent-live-1|%s" % iso_z(
            now + timedelta(minutes=30)
        ),
        "empty-id": "parent-sync-refused||%s" % iso_z(now - timedelta(minutes=30)),
        "unknown-token": "unknown-defect-token|parent-live-1|%s" % iso_z(
            now - timedelta(minutes=30)
        ),
        "unstructured": "re-arm refused: create failed twice",
    }
    write_state(
        tmp_path,
        parent_automation_id="parent-live-1",
        parent_absent_since=None,
        rearm_note=notes_by_case[case],
    )

    proc = run_check(root)
    assert proc.returncode == 0
    verdict = parse_verdict(proc)
    assert verdict["class"] == "parent-ok"
    assert verdict["reason"] is None
    assert verdict["bookkeeping"] is None


