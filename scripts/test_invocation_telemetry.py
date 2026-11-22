#!/usr/bin/env python3
"""Hermetic pytest suite for the fail-open invocation-telemetry library.

Plan: docs/history/plans/2026-10-14-script-runtime-cost-telemetry.md,
section "Task 1: the telemetry library and the two python self-timing
integrations". Every test below mirrors one plan checkbox
one-for-one and carries the plan's class tag in its docstring
(``[class: REPOSITORY_TEST]``).

Hermeticity contract (tmp fixture pattern):
- every fixture lives under pytest ``tmp_path``; the metrics home resolves
  inside the fixture (a facts file with ``metrics_dir`` under a fixture
  ``.ai-playbook/``), never the developer's real ``.ai-playbook/metrics``;
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import invocation_telemetry as itel

COSTS_NAME = "invocation-costs.jsonl"

FACTS_BODY = (
    "# fixture facts\n\n```toml\n"
    'plans_dir = "docs/history/plans/"\n'
    'reviews_dir = ".ai-playbook/reviews/"\n'
    'metrics_dir = ".ai-playbook/metrics/"\n'
    "```\n"
)
FACTS_BODY_NO_METRICS = (
    "# fixture facts\n\n```toml\n"
    'plans_dir = "docs/history/plans/"\n'
    'reviews_dir = ".ai-playbook/reviews/"\n'
    "```\n"
)


# --------------------------------------------------------------------------- #
# Fixture plumbing (tmp-only; nothing outside tmp_path is touched).
# --------------------------------------------------------------------------- #
def make_fixture(tmp_path: Path, *, with_metrics_key: bool = True) -> Path:
    """Fixture working directory whose facts file carries metrics_dir."""
    root = tmp_path / "fixture-repo"
    (root / ".ai-playbook").mkdir(parents=True)
    body = FACTS_BODY if with_metrics_key else FACTS_BODY_NO_METRICS
    (root / ".ai-playbook" / "facts.md").write_text(body, encoding="utf-8")
    return root


def read_cost_lines(home: Path) -> list[dict]:
    """Parsed JSON objects of the home's costs file; empty lines skipped."""
    costs = home / COSTS_NAME
    if not costs.is_file():
        return []
    return [
        json.loads(ln)
        for ln in costs.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]


# --------------------------------------------------------------------------- #
# Library unit tests (one per plan checkbox).
# --------------------------------------------------------------------------- #
def test_record_invocation_appends_line_creating_home(tmp_path):
    """record_invocation appends one line to invocation-costs.jsonl in the
    given home, creating the home on first write; the home parameter
    overrides resolution for tests; returns True on a writable home.
    [class: IMPLEMENTATION_REQUIRED -> REPOSITORY_TEST]"""
    home = tmp_path / "metrics-home"  # absent: the write creates it
    assert itel.record_invocation(
        "plan_readiness.py", "readiness-gate", 12.5, home=home
    ) is True
    assert home.is_dir()
    lines = read_cost_lines(home)
    assert len(lines) == 1
    assert lines[0]["script"] == "plan_readiness.py"


def test_facts_resolved_home_through_facts_paths_and_line_schema(
    tmp_path, monkeypatch
):
    """The metrics home resolves through scripts/facts_paths.py (the repo's
    single TOML-fence parser, start_dir-injected at the repo root) and the
    appended line carries the full schema: script basename, invocation_kind,
    wall_ms (number, at least 0), lane_class, worker, recorded_at (UTC
    ISO-8601). [class: IMPLEMENTATION_REQUIRED -> REPOSITORY_TEST]"""
    root = make_fixture(tmp_path)
    monkeypatch.chdir(root)
    assert itel.record_invocation(
        "plan_readiness.py", "readiness-gate", 1.0,
        lane_class="exec", worker=False,
    ) is True
    costs = root / ".ai-playbook" / "metrics" / COSTS_NAME
    assert costs.is_file(), "home not anchored at the fixture repo root"
    (line,) = read_cost_lines(root / ".ai-playbook" / "metrics")
    assert line["script"] == "plan_readiness.py"  # basename, never a path
    assert line["invocation_kind"] == "readiness-gate"
    assert isinstance(line["wall_ms"], (int, float)) and line["wall_ms"] >= 0
    assert line["lane_class"] == "exec"
    assert line["worker"] is False
    stamp = datetime.fromisoformat(line["recorded_at"])
    assert stamp.tzinfo is not None
    assert stamp.utcoffset().total_seconds() == 0  # UTC


def test_facts_nondefault_metrics_dir_is_parser_resolved(tmp_path, monkeypatch):
    """A facts metrics_dir DIFFERENT from the library default pins the
    parser-mediated resolution arm: the writer anchors at the key's value,
    not the .ai-playbook/metrics fallback, so a neutered TOML parser cannot
    pass this arm on the default key. [class: REPOSITORY_TEST]"""
    root = make_fixture(tmp_path)
    facts = root / ".ai-playbook" / "facts.md"
    facts.write_text(
        "# fixture facts\n\n```toml\n"
        'plans_dir = "docs/history/plans/"\n'
        'reviews_dir = ".ai-playbook/reviews/"\n'
        'metrics_dir = ".ai-playbook/custom-metrics/"\n'
        "```\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(root)
    assert itel.record_invocation("a.py", "k", 0.5) is True
    custom = root / ".ai-playbook" / "custom-metrics" / COSTS_NAME
    assert custom.is_file(), "home not anchored at the facts key's value"
    assert not (root / ".ai-playbook" / "metrics").exists() or not (
        root / ".ai-playbook" / "metrics" / COSTS_NAME
    ).exists(), "default fallback home must stay empty under a facts key"


def test_metrics_dir_default_applied_by_library(tmp_path, monkeypatch):
    """Facts without a metrics_dir key: the library applies the
    .ai-playbook/metrics default, anchored at the repo root.
    [class: IMPLEMENTATION_REQUIRED -> REPOSITORY_TEST]"""
    root = make_fixture(tmp_path, with_metrics_key=False)
    monkeypatch.chdir(root)
    assert itel.record_invocation("a.py", "k", 0.5) is True
    assert (root / ".ai-playbook" / "metrics" / COSTS_NAME).is_file()


def test_concurrent_appends_leave_every_line_parseable(tmp_path):
    """O_APPEND plus one write() per line (no read-modify-write, no temp
    rename): N concurrent record_invocation callers leave every appended
    line parseable. [class: IMPLEMENTATION_REQUIRED -> REPOSITORY_TEST]"""
    home = tmp_path / "metrics-home"
    threads_n, per_thread = 8, 5

    def hammer(worker_id: int) -> None:
        for i in range(per_thread):
            assert itel.record_invocation(
                f"s{worker_id}.py", "k", float(i), home=home
            ) is True

    threads = [
        threading.Thread(target=hammer, args=(w,))
        for w in range(threads_n)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    raw = (home / COSTS_NAME).read_text(encoding="utf-8")
    non_empty = [ln for ln in raw.splitlines() if ln.strip()]
    assert len(non_empty) == threads_n * per_thread
    parsed = [json.loads(ln) for ln in non_empty]  # every line parses
    assert len({p["script"] for p in parsed}) == threads_n


def test_null_lane_or_worker_carries_absence_note(tmp_path):
    """A null lane_class or worker carries a note field naming the absence
    reason, mirroring the landing-cost family's absence-note precedent; a
    fully populated line carries no note. [class: IMPLEMENTATION_REQUIRED
    -> REPOSITORY_TEST]"""
    home = tmp_path / "metrics-home"
    itel.record_invocation("a.py", "k", 1.0, home=home)  # both unknown
    itel.record_invocation(
        "a.py", "k", 1.0, lane_class="exec", home=home
    )  # worker unknown
    itel.record_invocation(
        "a.py", "k", 1.0, worker=True, home=home
    )  # lane unknown
    itel.record_invocation(
        "a.py", "k", 1.0, lane_class="authoring", worker=False, home=home
    )  # nothing unknown
    lines = read_cost_lines(home)
    assert len(lines) == 4
    assert lines[0]["lane_class"] is None and lines[0]["worker"] is None
    assert "lane_class" in lines[0]["note"] and "worker" in lines[0]["note"]
    assert lines[1]["worker"] is None
    assert "worker" in lines[1]["note"]
    assert "lane_class" not in lines[1]["note"]
    assert lines[2]["lane_class"] is None
    assert "lane_class" in lines[2]["note"]
    assert "worker" not in lines[2]["note"]
    assert "note" not in lines[3]


def test_unwritable_home_returns_false_without_raising(tmp_path):
    """Safety witness (fail-openness): an unwritable metrics home modeled as
    a target path under a regular file (immune to uid-0 permission-bit
    bypass) returns False without raising.
    [class: REPOSITORY_TEST]"""
    blocker = tmp_path / "blocker"
    blocker.write_text("regular file, not a directory\n", encoding="utf-8")
    assert itel.record_invocation(
        "a.py", "k", 1.0, home=blocker / "metrics"
    ) is False
    # The regular file's bytes are untouched (the writer never rewrites).
    assert blocker.read_text(encoding="utf-8") == (
        "regular file, not a directory\n"
    )


def test_torn_tail_line_separator_prefixed_in_same_write(tmp_path):
    """A truncated or corrupt trailing line lacking the trailing newline:
    the writer prefixes the separating newline into the same single write
    payload (last-byte check, no read-modify-write of the line bytes) and
    the file gains exactly one new schema-valid line after the corrupt
    bytes. [class: REPOSITORY_TEST]"""
    home = tmp_path / "metrics-home"
    home.mkdir()
    costs = home / COSTS_NAME
    corrupt = b'{"script": "torn.py", "wall_ms"'
    costs.write_bytes(corrupt)  # torn tail: no trailing newline
    assert itel.record_invocation("next.py", "k", 2.0, home=home) is True
    data = costs.read_bytes()
    assert data.startswith(corrupt), "corrupt bytes must stay untouched"
    assert data[len(corrupt):len(corrupt) + 1] == b"\n", (
        "the separating newline must be prefixed into the same write payload"
    )
    tail = data[len(corrupt) + 1:]
    assert tail.endswith(b"\n")
    lines = [
        json.loads(ln)
        for ln in tail.decode("utf-8").splitlines()
        if ln.strip()  # parseability witnesses skip empty lines
    ]
    assert len(lines) == 1
    assert lines[0]["script"] == "next.py"
    assert lines[0]["wall_ms"] >= 0


def test_start_stamp_fractional_epoch_two_stamps_differ():
    """The start stamp records sub-second-resolution values (fractional
    epoch) and two consecutive stamps differ.
    [class: REPOSITORY_TEST]"""
    first = itel.start_stamp()
    second = itel.start_stamp()
    assert isinstance(first, float) and isinstance(second, float)
    assert first % 1 != 0 and second % 1 != 0, "stamps must be fractional"
    assert second != first, "two consecutive stamps must differ"
