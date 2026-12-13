"""Mixed-host source selection: a shared maintenance invocation with no
adapter-selected store opens no SQLite database, even when a ZCode store
exists under the home directory or the ZCODE_DATA_BASE_DIR override.

Plan 2026-12-13-runtime-specific-locators-in-shared-maintenance, Task 1
item 3, Task 2 items 4 and 5. Every case builds a valid ZCode-shaped ledger
in a fixture home, then counts every ``sqlite3.connect`` call. Shared entry
points must count zero opens; the ZCode adapter (``--runtime zcode``) must
open only the adapter-selected ledger.
"""
from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import execute_plan_runtime as epr
import maintenance_fire_outcomes as mfo
import test_maintenance_fire_outcomes as tmf
import test_strand_liveness as tsl

WORKSPACE = "/fixtures/repo"
AUTO_ID = "automation-1111"
FIRE_MS = 1793934000000
NOW_EPOCH = 1_800_000_000
REPO_ROOT = Path(__file__).resolve().parents[1]
FRICTION_SCRIPT = REPO_ROOT / "agents" / "skills" / "maintenance" / "scripts" / "friction_audit_quant.py"


def _make_ledger(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE automations (
            automation_id TEXT PRIMARY KEY, workspace_key TEXT, prompt TEXT
        );
        CREATE TABLE automation_runs (
            run_id TEXT PRIMARY KEY, automation_id TEXT, session_id TEXT,
            created_at INTEGER, scheduled_at INTEGER, outcome TEXT,
            updated_at INTEGER, workspace_key TEXT, attempts INTEGER,
            dispatch_status TEXT
        );
        CREATE TABLE tasks (task_id TEXT PRIMARY KEY, status TEXT);
        """
    )
    conn.execute(
        "INSERT INTO automations VALUES (?, ?, ?)", (AUTO_ID, WORKSPACE, "p")
    )
    conn.execute(
        "INSERT INTO automation_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        ("run-1", AUTO_ID, "sess-1", FIRE_MS, FIRE_MS, "failed", FIRE_MS,
         WORKSPACE, 1, "failed"),
    )
    conn.commit()
    conn.close()
    return path


@pytest.fixture
def mixed_host(tmp_path, monkeypatch):
    """A fixture home holding a ZCode ledger, an env-override ledger, and a
    connect counter. Returns (home_ledger, env_ledger, opened_uris)."""
    home = tmp_path / "home"
    home_ledger = _make_ledger(home / ".zcode" / "v2" / "tasks-index.sqlite")
    env_ledger = _make_ledger(tmp_path / "envbase" / "v2" / "tasks-index.sqlite")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ZCODE_DATA_BASE_DIR", str(tmp_path / "envbase"))
    opened: list[str] = []
    real_connect = sqlite3.connect

    def counting_connect(target, *args, **kwargs):
        opened.append(str(target))
        return real_connect(target, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", counting_connect)
    return home_ledger, env_ledger, opened


def _read_args(runtime_first: list[str]) -> list[str]:
    return runtime_first + [
        "read-outcome", "--workspace-key", WORKSPACE,
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
    ]


def test_shared_read_outcome_opens_no_store_on_mixed_host(mixed_host, capsys):
    # no --runtime: neither the home ledger nor the env override is read
    _home_ledger, _env_ledger, opened = mixed_host
    mfo.main(_read_args([]))
    assert opened == []


def test_zcode_runtime_reads_home_ledger_not_env_override_when_unset(
        tmp_path, monkeypatch, mixed_host, capsys):
    home_ledger, env_ledger, opened = mixed_host
    monkeypatch.delenv("ZCODE_DATA_BASE_DIR", raising=False)
    mfo.main(_read_args(["--runtime", "zcode"]))
    assert any(str(home_ledger.resolve()) in uri for uri in opened)
    assert not any(str(env_ledger.resolve()) in uri for uri in opened)


def test_zcode_runtime_reads_env_override_when_set(mixed_host, capsys):
    home_ledger, env_ledger, opened = mixed_host
    mfo.main(_read_args(["--runtime", "zcode"]))
    assert any(str(env_ledger.resolve()) in uri for uri in opened)
    assert not any(str(home_ledger.resolve()) in uri for uri in opened)


def test_zcode_child_outcome_cli_opens_only_selected_ledger(mixed_host, tmp_path, capsys):
    home_ledger, env_ledger, opened = mixed_host
    # a second, already failed row with no trusted event forces the cleanup
    # pass to consult the adapter-selected ledger; the selected row itself is
    # pending at cleanup time and takes its terminal update from the CLI
    legacy = tmf.child_row("docs/history/plans/plan-c.md", automation_id=AUTO_ID,
                           fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                           outcome="failed", outcome_checked_at=None)
    legacy.pop("runtime_id", None)
    state_path = tmf.sched_state(tmp_path, children=[
        tmf.child_row(tmf.TARGET_A, automation_id=AUTO_ID, fire_at=tmf.FIRE_ISO,
                      created_at=tmf.NOW_ISO, outcome="pending",
                      progress_mark="p1"), legacy],
        name="zcode-child-outcome.json")
    selector = {"target": tmf.TARGET_A, "automation_id": AUTO_ID,
                "fire_at": tmf.FIRE_ISO, "created_at": tmf.NOW_ISO}
    expected = {"outcome": "pending", "outcome_checked_at": None,
                "progress_mark": "p1"}
    update = {"outcome": "failed", "outcome_reason": "gate-refusal",
              "task_index_terminal_ms": FIRE_MS + 60_000}
    mfo.main(["--runtime", "zcode", "record-child-outcome",
              "--state", str(state_path),
              "--selector-json", json.dumps(selector),
              "--expected-json", json.dumps(expected),
              "--update-json", json.dumps(update),
              "--now-ms", str(FIRE_MS + 90_000)])
    # the fixture sets ZCODE_DATA_BASE_DIR, so the adapter selects the env
    # ledger; the only store that may open is that selected ledger
    assert any(str(env_ledger.resolve()) in uri for uri in opened)
    assert not any(str(home_ledger.resolve()) in uri for uri in opened)
    assert json.loads(state_path.read_text(encoding="utf-8"))["children"][0]["outcome"] == "failed"


def test_child_outcome_without_ledger_commits_and_retains_unstamped_failed_row(
        tmp_path, mixed_host):
    _home_ledger, _env_ledger, opened = mixed_host
    exact = tmf.child_row(tmf.TARGET_A, automation_id=AUTO_ID,
                          fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                          outcome="pending", progress_mark="p1")
    unrelated_failed = tmf.child_row(tmf.TARGET_B, automation_id="automation-2222",
                                     fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                                     outcome="failed", outcome_checked_at=None)
    state_path = tmf.sched_state(tmp_path, children=[exact, unrelated_failed],
                                 name="mixed-host-child-outcome.json")
    selector = {key: exact[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {key: exact[key] for key in
                ("outcome", "outcome_checked_at", "progress_mark")}
    update = {"outcome": "failed", "outcome_reason": "gate-refusal",
              "task_index_terminal_ms": FIRE_MS + 60_000}
    result = mfo.record_child_outcome(state_path, selector, expected, update,
                                      now_ms=FIRE_MS + 90_000)
    assert result["status"] == "recorded", result
    assert opened == []
    children = json.loads(state_path.read_text(encoding="utf-8"))["children"]
    assert children[0]["outcome"] == "failed"
    assert any(item["target"] == tmf.TARGET_B and
               item["outcome_checked_at"] is None for item in children)


def test_carrier_liveness_without_db_path_opens_no_store(tmp_path, mixed_host):
    _home_ledger, _env_ledger, opened = mixed_host
    repo = tmp_path / "repo"
    (repo / ".ai-playbook").mkdir(parents=True)
    state = repo / ".ai-playbook" / "scheduler-state.json"
    state.write_text(
        json.dumps({"next_turn_at": "2026-11-06T03:00:00+00:00",
                    "parent_automation_id": AUTO_ID, "children": [],
                    "notes": []}),
        encoding="utf-8",
    )
    result = epr._carrier_liveness_operation(
        {"now_epoch": NOW_EPOCH, "state_path": str(state)}, repo)
    assert opened == []
    assert result.get("verdict") != "missed-fire"


def test_strand_liveness_without_session_store_opens_no_store(tmp_path, mixed_host):
    _home_ledger, _env_ledger, opened = mixed_host
    repo = tmp_path / "repo"
    (repo / ".ai-playbook").mkdir(parents=True)
    state = repo / ".ai-playbook" / "scheduler-state.json"
    state.write_text(json.dumps({"children": [], "notes": []}), encoding="utf-8")
    epr._strand_liveness_operation(
        {"now_epoch": NOW_EPOCH, "state_path": str(state)}, repo)
    assert opened == []


def test_friction_audit_without_adapter_inputs_reads_no_source(tmp_path):
    # no --db and no --logs-dir: the script reads no session or log source
    home = tmp_path / "home"
    (home / ".zcode").mkdir(parents=True)
    env = dict(os.environ, HOME=str(home))
    env.pop("ZCODE_DATA_BASE_DIR", None)
    out_dir = tmp_path / "audit"
    proc = subprocess.run(
        [sys.executable, str(FRICTION_SCRIPT), "--out-dir", str(out_dir),
         "--since", "2026-12-01", "--cadence-days", "1"],
        cwd=str(REPO_ROOT), env=env, capture_output=True, text=True,
        timeout=120, check=False)
    assert proc.returncode == 0, proc.stderr + proc.stdout
    counts = json.loads((out_dir / "counts.json").read_text(encoding="utf-8"))
    warnings = " ".join(counts.get("warnings", []))
    assert "no session source" in warnings
    assert "no log source" in warnings
    assert not any(home.rglob("*.sqlite"))


def test_claim_level_strand_verdict_survives_missing_stores(tmp_path, mixed_host):
    # the local claim-level evaluation reads git and the state file only, so
    # an absent task index and session store leave its verdict intact
    _home_ledger, _env_ledger, opened = mixed_host
    fixture = tsl.StrandFixture(tmp_path)
    tsl.make_git_repo_with_exec_branches(
        fixture.repo_root, ["exec/unclaimed-plan-t1"])
    fixture.write_state([])
    payload = fixture.payload_with(db_path=None, session_db_path=None)
    opened.clear()  # the fixture's own store setup is not the operation
    verdict = epr._strand_liveness_operation(payload, fixture.repo_root)
    assert opened == []
    rows = [row for row in verdict.get("strands", [])
            if row.get("target") == "unclaimed-plan"]
    assert len(rows) == 1
    assert rows[0]["verdict"] == "unattributed"
    assert not any(row.get("verdict") == "stranded"
                   for row in verdict.get("strands", []))


def test_friction_audit_absent_database_warns_and_creates_nothing(tmp_path):
    # an explicit database path that does not exist is a source warning, not
    # a created file; the run exits 0
    logs = tmp_path / "logs"
    logs.mkdir()
    absent_db = tmp_path / "absent" / "db.sqlite"
    out_dir = tmp_path / "audit"
    proc = subprocess.run(
        [sys.executable, str(FRICTION_SCRIPT), "--db", str(absent_db),
         "--logs-dir", str(logs), "--out-dir", str(out_dir),
         "--since", "2026-12-01", "--cadence-days", "1"],
        cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        check=False)
    assert proc.returncode == 0, proc.stderr + proc.stdout
    assert not absent_db.exists()
    counts = json.loads((out_dir / "counts.json").read_text(encoding="utf-8"))
    assert "db not found" in " ".join(counts.get("warnings", []))


def test_ledger_stamp_reaches_only_same_runtime_row(tmp_path, mixed_host):
    # equal automation key and fire time on three rows, all present before
    # one cleanup pass: same-runtime (zcode), foreign (codex), and legacy (no
    # runtime_id, written before runtime tagging). The same-runtime and legacy
    # rows may take the ledger's terminal stamp; the foreign row must stay
    # retained and unstamped.
    home_ledger, _env_ledger, _opened = mixed_host
    same = tmf.child_row(tmf.TARGET_A, automation_id="automation-1111",
                         fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                         outcome="failed", outcome_checked_at=None)
    same["runtime_id"] = "zcode"
    foreign = tmf.child_row(tmf.TARGET_B, automation_id="automation-1111",
                            fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                            outcome="failed", outcome_checked_at=None)
    foreign["runtime_id"] = "codex"
    legacy = tmf.child_row("docs/history/plans/plan-c.md",
                           automation_id="automation-1111",
                           fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                           outcome="failed", outcome_checked_at=None)
    legacy.pop("runtime_id", None)
    state_path = tmf.sched_state(tmp_path, children=[same, foreign, legacy],
                                 name="retention.json")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    mfo._cleanup_child_rows(state, tmf.FIRE_MS + 90000, db_path=home_ledger)
    stamped = {row["target"]: row["outcome_checked_at"] for row in state["children"]}
    assert stamped[tmf.TARGET_A] is not None
    assert stamped[tmf.TARGET_B] is None
    assert stamped["docs/history/plans/plan-c.md"] is not None


def test_zcode_cli_stamps_only_same_runtime_row_with_equal_keys(mixed_host, tmp_path, capsys):
    # the ZCode child-outcome CLI runs the same cleanup pass over equal-key
    # rows: the same-runtime row takes its own terminal update, the legacy row
    # takes the ledger stamp, and the explicitly foreign row stays unstamped.
    _home_ledger, _env_ledger, _opened = mixed_host
    same = tmf.child_row(tmf.TARGET_A, automation_id=AUTO_ID,
                         fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                         outcome="pending", progress_mark="p1")
    same["runtime_id"] = "zcode"
    foreign = tmf.child_row(tmf.TARGET_B, automation_id=AUTO_ID,
                            fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                            outcome="failed", outcome_checked_at=None)
    foreign["runtime_id"] = "codex"
    legacy = tmf.child_row("docs/history/plans/plan-c.md",
                           automation_id=AUTO_ID,
                           fire_at=tmf.FIRE_ISO, created_at=tmf.NOW_ISO,
                           outcome="failed", outcome_checked_at=None)
    legacy.pop("runtime_id", None)
    state_path = tmf.sched_state(tmp_path, children=[same, foreign, legacy],
                                 name="zcode-equal-keys.json")
    selector = {"target": tmf.TARGET_A, "automation_id": AUTO_ID,
                "fire_at": tmf.FIRE_ISO, "created_at": tmf.NOW_ISO}
    expected = {"outcome": "pending", "outcome_checked_at": None,
                "progress_mark": "p1"}
    update = {"outcome": "failed", "outcome_reason": "gate-refusal",
              "task_index_terminal_ms": FIRE_MS + 60_000}
    mfo.main(["--runtime", "zcode", "record-child-outcome",
              "--state", str(state_path),
              "--selector-json", json.dumps(selector),
              "--expected-json", json.dumps(expected),
              "--update-json", json.dumps(update),
              "--now-ms", str(FIRE_MS + 90_000)])
    rows = {row["target"]: row
            for row in json.loads(state_path.read_text(encoding="utf-8"))["children"]}
    assert rows[tmf.TARGET_A]["outcome"] == "failed"
    assert rows[tmf.TARGET_A]["outcome_checked_at"] is not None
    assert rows[tmf.TARGET_B]["outcome_checked_at"] is None
    assert rows["docs/history/plans/plan-c.md"]["outcome_checked_at"] is not None
