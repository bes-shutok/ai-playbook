"""Friction-audit source inputs for the ZCode adapter.

Plan 2026-12-13-runtime-specific-locators-in-shared-maintenance, Task 1
item 3. The script takes its store and log paths from the caller; the
adapter's precedence (explicit path, configured path, home path) is applied
by the caller and is not re-implemented here. These tests check that each
supplied source yields its own counts, and that an absent configured store
warns while the log histogram and log checkpoint still advance and the
store checkpoint stays unchanged.

Hermetic: fixtures live under pytest's tmp_path, the completion clock is the
host clock only through the audit's own completed_at field (no assertion
depends on it), and no host store or log is read.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agents" / "skills" / "maintenance" / "scripts"))

import friction_audit_quant as fa  # noqa: E402


def _ms(iso: str) -> int:
    return int(fa._parse_ts(iso).timestamp() * 1000)


def _make_store(path: Path, tool_count: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(
        "CREATE TABLE tool_usage (id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "session_id TEXT, tool_name TEXT, status TEXT, started_at INTEGER, "
        "error_code TEXT, error_message TEXT)"
    )
    con.execute(
        "CREATE TABLE session_input (id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "session_id TEXT, kind TEXT, payload TEXT, time_created INTEGER)"
    )
    con.executemany(
        "INSERT INTO tool_usage (tool_name, status, error_code, error_message, started_at) "
        "VALUES (?, ?, ?, ?, ?)",
        [("Bash", "ok", None, None, _ms(f"2026-09-20T{10 + i:02d}:00:00Z"))
         for i in range(tool_count)],
    )
    con.commit()
    con.close()
    return path


def _write_log(logs_dir: Path, day: str, events: list[str]) -> None:
    logs_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        json.dumps({"timestamp": f"{day}T10:00:{i:02d}Z", "level": "info",
                    "event": event, "module": "m", "message": "x"})
        for i, event in enumerate(events)
    ]
    (logs_dir / f"zcode-{day}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_each_supplied_store_yields_its_own_counts(tmp_path):
    seen = {}
    for label, count in (("default", 1), ("configured", 2), ("explicit", 3)):
        db = _make_store(tmp_path / label / "db.sqlite", count)
        counts = fa.run_audit(db=db, logs_dir=None, out_dir=tmp_path / label / "audit",
                              since="", cadence_days=7)
        seen[label] = counts["rows_processed"]["tool_usage"]
    assert seen == {"default": 1, "configured": 2, "explicit": 3}


def test_absent_configured_store_warns_and_logs_advance_store_checkpoint_kept(tmp_path):
    db = _make_store(tmp_path / "configured" / "db.sqlite", 2)
    logs = tmp_path / "logs"
    out = tmp_path / "audit"
    _write_log(logs, "2026-09-21", ["tool.call", "tool.call"])
    fa.run_audit(db=db, logs_dir=logs, out_dir=out, since="", cadence_days=7)
    before = json.loads((out / "state.json").read_text(encoding="utf-8"))["watermarks"]
    assert before["tool_usage"]["rows"] == 2

    db.unlink()  # the configured store is now absent
    _write_log(logs, "2026-09-22", ["tool.call", "tool.call",
                                    "session.event.persistence.flush"])
    counts = fa.run_audit(db=db, logs_dir=logs, out_dir=out, since="", cadence_days=7)

    assert any("db not found" in warning for warning in counts["warnings"])
    assert not db.exists()
    assert counts["rows_processed"]["log_files"] == 1
    assert counts["rows_processed"]["log_lines"] == 3
    assert counts["daily_events"] == {"2026-09-22": {"tool.call": 2}}

    after = json.loads((out / "state.json").read_text(encoding="utf-8"))["watermarks"]
    assert after["logs"]["last_file"] == "zcode-2026-09-22.jsonl"
    assert after["logs"]["rows"] == before["logs"]["rows"] + 3
    assert after["tool_usage"] == before["tool_usage"]


def test_cli_without_explicit_sources_reads_no_store_or_logs(tmp_path, capsys):
    # A ZCode-shaped store and logs exist under a home-like tree, but the
    # caller passes no --db or --logs-dir: the script must not infer them.
    home = tmp_path / "home"
    _make_store(home / ".zcode" / "cli" / "db" / "db.sqlite", 5)
    _write_log(home / ".zcode" / "cli" / "log", "2026-09-22", ["tool.call"])

    rc = fa.main(["--out-dir", str(tmp_path / "audit")])

    assert rc == 0
    printed = capsys.readouterr().out
    assert "tool_usage 0 rows" in printed
    assert "session_input 0 rows" in printed
    assert "0 log files" in printed
