#!/usr/bin/env python3
"""Task 4 tests for the ZCode adapter of the session digest reader.

Covers the top-level window selection with child runs counted and never
listed, the creation-time ordering of messages and parts against the
per-message sequence numbers, asks, outcome, and tool failures, the
per-record and head-and-tail caps at their exact boundary values, the
read-only and bounded-read safety witnesses, the fail-open arms, and the
adapter's installation in the digest registry.

All fixtures are invented ZCode-shaped SQLite stores built under temporary
directories; no real session text is used.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import tracemalloc
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import session_digest as sd


EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
WINDOW_START = datetime(2026, 11, 24, tzinfo=timezone.utc)
WINDOW_END = datetime(2026, 11, 25, 18, 0, tzinfo=timezone.utc)
WINDOW_TEXT = ("2026-11-24T00:00:00Z", "2026-11-25T18:00:00Z")

INSIDE = datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)


def ms(moment):
    """A UTC moment as epoch milliseconds, the ZCode store's time unit."""
    return int((moment - EPOCH) // timedelta(milliseconds=1))


def utc_text(value):
    """Epoch milliseconds back to the canonical UTC ISO string."""
    return sd.format_utc(datetime.fromtimestamp(value / 1000, tz=timezone.utc))


def run_main(argv):
    """Run main() with captured streams; an argparse SystemExit becomes a code."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = sd.main(list(argv))
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 1
    return rc, out.getvalue(), err.getvalue()


def coverage_lines(digest_text):
    """The coverage block of a rendered digest, in order, blanks dropped."""
    lines = digest_text.splitlines()
    start = lines.index("## Coverage") + 1
    picked = []
    while start < len(lines) and not lines[start].startswith("## "):
        if lines[start].strip():
            picked.append(lines[start])
        start += 1
    return picked


def write_codex_rollout(folder, session_id):
    """A minimal invented Codex rollout file: one meta record, one ask."""
    folder.mkdir(parents=True, exist_ok=True)
    meta = json.dumps({
        "timestamp": "2026-11-25T08:00:00Z", "type": "session_meta",
        "payload": {"id": session_id, "cwd": "/proj/codex", "timestamp": "2026-11-25T08:00:00Z",
                    "source": "fixture", "parent_thread_id": None},
    }, separators=(",", ":"))
    ask = json.dumps({
        "timestamp": "2026-11-25T08:01:00Z", "type": "event_msg",
        "payload": {"type": "item_completed", "item": {
            "type": "UserMessage", "content": [{"text": "codex fixture ask"}]}},
    }, separators=(",", ":"))
    path = folder / f"rollout-{session_id}.jsonl"
    path.write_text(meta + "\n" + ask + "\n", encoding="utf-8")
    return path


def write_claude_transcript(folder, project, session_id):
    """A minimal invented Claude Code transcript: one user ask record."""
    target = folder / project
    target.mkdir(parents=True, exist_ok=True)
    line = json.dumps({
        "type": "user", "sessionId": session_id, "timestamp": "2026-11-25T08:01:00Z",
        "cwd": "/proj/claude", "isSidechain": False,
        "message": {"role": "user", "content": "claude fixture ask"},
    }, separators=(",", ":"))
    path = target / f"{session_id}.jsonl"
    path.write_text(line + "\n", encoding="utf-8")
    return path


def text_json_of_exact_size(marker, target_bytes):
    """A text-part JSON payload whose UTF-8 form is exactly target bytes."""
    base = json.dumps({"type": "text", "text": marker}, separators=(",", ":"))
    pad = target_bytes - len(base.encode("utf-8"))
    assert pad >= 0, "marker longer than the target size"
    # Multibyte padding: a chars-measuring ceiling miscounts this record.
    data = json.dumps({"type": "text", "text": marker + "€" * (pad // 3) + "p" * (pad % 3)},
                      separators=(",", ":"), ensure_ascii=False)
    assert len(data.encode("utf-8")) == target_bytes
    return data


# The giant-session witness fixture size: measured so the unfixed reader
# (whole-session message rows, a whole-session parts dictionary, and the
# uncut chain) peaks over the memory guard's default 1 GiB ceiling at
# exactly this size (1192 MiB observed, the guard killing that run), which
# makes the bounded-read witness falsifiable.
GIANT_MESSAGES = 12_000
GIANT_TEXT_CHARS = 48_000


def giant_text(index):
    """The transcript text of giant message `index`, unique and padded."""
    marker = f"m{index:05d}|"
    return marker + "p" * (GIANT_TEXT_CHARS - len(marker))


def build_giant_store(path):
    """Stream the giant one-session store to disk; no chain held in RSS.

    Fixture-only build affordances: synchronous/journal PRAGMAs cut fsync
    churn, and an index on part(message_id) gives the per-message part
    SELECT a point lookup (without it, each of the 12,000 per-message
    queries would scan all 12,000 session parts). Row shapes and values
    are unchanged.
    """
    builder = StoreBuilder(path)
    builder.conn.execute("PRAGMA synchronous = OFF")
    builder.conn.execute("PRAGMA journal_mode = MEMORY")
    builder.conn.execute("CREATE INDEX part_message_idx ON part(message_id)")
    builder.session("sess-giant", INSIDE,
                    INSIDE + timedelta(seconds=GIANT_MESSAGES + 1),
                    directory="/proj/giant")
    for index in range(1, GIANT_MESSAGES + 1):
        moment = INSIDE + timedelta(seconds=index)
        role = "user" if index % 5 == 0 else "assistant"
        builder.message(index, "sess-giant", moment, role)
        builder.text_part(100_000 + index, index, "sess-giant", moment, 1,
                          giant_text(index))
    builder.close()
    return path


SCHEMA = """
CREATE TABLE session (
    id TEXT PRIMARY KEY,
    parent_id TEXT,
    task_type TEXT,
    directory TEXT,
    title TEXT,
    time_created INTEGER,
    time_updated INTEGER,
    last_outcome TEXT
);
CREATE TABLE message (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    time_created INTEGER,
    data TEXT
);
CREATE TABLE part (
    id INTEGER PRIMARY KEY,
    message_id INTEGER,
    session_id TEXT,
    time_created INTEGER,
    sequence INTEGER,
    data TEXT
);
CREATE INDEX message_session_idx ON message(session_id);
CREATE INDEX part_session_idx ON part(session_id);
CREATE TABLE tool_usage (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    tool_name TEXT,
    status TEXT,
    started_at INTEGER,
    cancelled_by_user INTEGER,
    error_type TEXT,
    error_code TEXT,
    error_message TEXT
);
"""

# The per-session environmental arm: the session table reads, but the
# transcript tables are gone, so every per-session transcript read raises
# sqlite3.OperationalError.
SESSION_TABLE_SCHEMA = """
CREATE TABLE session (
    id TEXT PRIMARY KEY,
    parent_id TEXT,
    task_type TEXT,
    directory TEXT,
    title TEXT,
    time_created INTEGER,
    time_updated INTEGER,
    last_outcome TEXT
);
"""

# The part table lost one expected column: the per-session part SELECT
# raises sqlite3.OperationalError, an environmental failure, not a shape
# error.
BROKEN_PART_SCHEMA = """
CREATE TABLE session (
    id TEXT PRIMARY KEY,
    parent_id TEXT,
    task_type TEXT,
    directory TEXT,
    title TEXT,
    time_created INTEGER,
    time_updated INTEGER,
    last_outcome TEXT
);
CREATE TABLE message (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    time_created INTEGER,
    data TEXT
);
CREATE TABLE part (
    id INTEGER PRIMARY KEY,
    message_id INTEGER,
    session_id TEXT,
    sequence INTEGER,
    data TEXT
);
"""

# The selection-failure arm: the session table itself lost one selected
# column, so the windowed SELECT cannot run at all.
BROKEN_SESSION_SCHEMA = """
CREATE TABLE session (
    id TEXT PRIMARY KEY,
    parent_id TEXT,
    task_type TEXT,
    directory TEXT,
    title TEXT,
    time_created INTEGER,
    last_outcome TEXT
);
CREATE TABLE message (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    time_created INTEGER,
    data TEXT
);
CREATE TABLE part (
    id INTEGER PRIMARY KEY,
    message_id INTEGER,
    session_id TEXT,
    time_created INTEGER,
    sequence INTEGER,
    data TEXT
);
"""


class StoreBuilder:
    """Writes invented rows into a ZCode-shaped store created by new_store()."""

    def __init__(self, path):
        self.path = path
        self.conn = sqlite3.connect(path)

    def close(self):
        self.conn.commit()
        self.conn.close()
        return self.path

    def session(self, sid, created, updated, parent_id=None, task_type="interactive",
                directory="/proj/demo", last_outcome=None):
        self.conn.execute(
            "INSERT INTO session (id, parent_id, task_type, directory, title,"
            " time_created, time_updated, last_outcome) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, parent_id, task_type, directory, "fixture title",
             ms(created), ms(updated), last_outcome),
        )
        return sid

    def message(self, mid, sid, time_created, role, synthetic=None):
        data = {"role": role}
        if synthetic is not None:
            data["synthetic"] = synthetic
        return self.raw_message(mid, sid, time_created, json.dumps(data, separators=(",", ":")))

    def raw_message(self, mid, sid, time_created, data_text):
        self.conn.execute(
            "INSERT INTO message (id, session_id, time_created, data) VALUES (?, ?, ?, ?)",
            (mid, sid, ms(time_created), data_text),
        )
        return mid

    def text_part(self, pid, mid, sid, time_created, sequence, text):
        payload = json.dumps({"type": "text", "text": text}, separators=(",", ":"))
        return self.raw_part(pid, mid, sid, time_created, sequence, payload)

    def tool_part(self, pid, mid, sid, time_created, sequence, tool, status):
        payload = json.dumps(
            {"type": "tool", "tool": tool, "state": {"status": status}},
            separators=(",", ":"),
        )
        return self.raw_part(pid, mid, sid, time_created, sequence, payload)

    def tool_row(self, sid, time_created, tool, status="error",
                  cancelled_by_user=0, error_type=None, error_code=None,
                  error_message=None):
        self.conn.execute(
            "INSERT INTO tool_usage (session_id, tool_name, status, started_at,"
            " cancelled_by_user, error_type, error_code, error_message)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, tool, status, int(time_created.timestamp() * 1000),
             cancelled_by_user, error_type, error_code, error_message),
        )

    def raw_part(self, pid, mid, sid, time_created, sequence, data_text):
        self.conn.execute(
            "INSERT INTO part (id, message_id, session_id, time_created, sequence, data)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (pid, mid, sid, ms(time_created), sequence, data_text),
        )
        return pid


class _RecordingConnection:
    """Thin proxy recording every SQL statement and its bound parameters."""

    def __init__(self, conn, log):
        self._conn = conn
        self._log = log

    def execute(self, sql, parameters=()):
        self._log.append((" ".join(str(sql).split()), tuple(parameters)))
        return self._conn.execute(sql, parameters)

    def close(self):
        return self._conn.close()


class ZcodeFixtureCase(unittest.TestCase):
    """A fresh temporary directory and a fresh fixture store per test."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="session-rem-t4-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # Pop the ambient GIT_DIR family so every main() run's git probes
        # cannot bind to an ambient repository; each popped name is restored
        # on teardown (r2 testing F1).
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)
        self.store = self.new_store("zcode.sqlite")

    def new_store(self, name, schema=SCHEMA):
        path = self.tmp / name
        conn = sqlite3.connect(path)
        conn.executescript(schema)
        conn.commit()
        conn.close()
        return path

    def read(self, path=None, start=WINDOW_START, end=WINDOW_END):
        return sd.read_zcode(path if path is not None else self.store, start, end)

    def digest_argv(self, **flags):
        argv = [
            "digest",
            "--start", flags.pop("start", WINDOW_TEXT[0]),
            "--end", flags.pop("end", WINDOW_TEXT[1]),
            "--facts", str(self.tmp / "missing-facts.md"),
            "--out-root", str(flags.pop("out_root", self.tmp / "out")),
            "--zcode-db", str(flags.pop("zcode_db", self.store)),
            "--codex-dir", str(flags.pop("codex_dir", self.tmp / "codex-missing")),
            "--claude-dir", str(flags.pop("claude_dir", self.tmp / "claude-missing")),
        ]
        return argv

    def digest_text(self):
        day = self.tmp / "out" / "session-rem" / "2026-11-25T180000Z"
        return (day / "digest.md").read_text(encoding="utf-8")


class TopLevelWindowTests(ZcodeFixtureCase):
    """Top-level and child records are both available for the digest."""

    def test_top_level_and_child_returned_in_start_order(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-child", datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 9, 30, tzinfo=timezone.utc),
                        parent_id="sess-early", task_type="subagent_child")
        builder.session("sess-child-two", datetime(2026, 11, 25, 9, 30, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 9, 45, tzinfo=timezone.utc),
                        parent_id="sess-early", task_type="subagent_child")
        mid = builder.message(3, "sess-child", datetime(2026, 11, 25, 9, 10, tzinfo=timezone.utc), "user")
        builder.text_part(30, mid, "sess-child", datetime(2026, 11, 25, 9, 10, tzinfo=timezone.utc), 0, "Check the deployment checklist")
        builder.session("sess-early", datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc))
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        by_id = {record.session_id: record for record in records}
        self.assertEqual(set(by_id), {"sess-child", "sess-child-two", "sess-early"})
        self.assertEqual(by_id["sess-child"].parent_id, "sess-early")
        self.assertEqual(by_id["sess-child"].asks, ["Check the deployment checklist"])
        self.assertEqual(by_id["sess-child-two"].parent_id, "sess-early")
        self.assertEqual(child_runs, 2)
        self.assertEqual(skipped, 0)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions listed, 2 child runs counted")

    def test_child_without_parent_is_skipped_instead_of_listed_as_top_level(self):
        builder = StoreBuilder(self.store)
        builder.session("orphan", INSIDE, INSIDE, task_type="subagent_child")
        builder.close()
        records, child_runs, skipped, _oversize, _not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual((child_runs, skipped), (1, 1))

    def test_session_created_before_window_updated_inside_is_listed(self):
        builder = StoreBuilder(self.store)
        created = builder.session("sess-spanning", datetime(2026, 11, 23, 20, 0, tzinfo=timezone.utc),
                                  datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], [created])
        self.assertEqual(records[0].start, utc_text(ms(datetime(2026, 11, 23, 20, 0, tzinfo=timezone.utc))))
        self.assertEqual(records[0].end, utc_text(ms(datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))))

    def test_session_created_at_or_after_window_end_is_not_listed(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-inside", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.session("sess-after", datetime(2026, 11, 25, 19, 0, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 20, 0, tzinfo=timezone.utc))
        builder.session("sess-at-end", WINDOW_END, datetime(2026, 11, 25, 19, 0, tzinfo=timezone.utc))
        builder.close()
        records, _, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-inside"])

    def test_session_updated_exactly_at_window_start_is_listed(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-at-start", datetime(2026, 11, 23, 20, 0, tzinfo=timezone.utc),
                        WINDOW_START)
        builder.close()
        records, _, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-at-start"])


class OrderingRuleTests(ZcodeFixtureCase):
    """The card's messages follow creation time, never the sequence numbers."""

    def test_messages_and_parts_ordered_by_creation_time_not_sequence(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 10, 0, tzinfo=timezone.utc))
        # Message rows inserted out of time order on purpose.
        builder.message(2, "sess-one", datetime(2026, 11, 25, 9, 50, tzinfo=timezone.utc), "assistant")
        builder.text_part(20, 2, "sess-one", datetime(2026, 11, 25, 9, 51, tzinfo=timezone.utc),
                          1, "second message text")
        builder.message(1, "sess-one", datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc), "assistant")
        # Parts numbered per message; their creation times run the other way.
        builder.text_part(11, 1, "sess-one", datetime(2026, 11, 25, 9, 1, tzinfo=timezone.utc),
                          2, "beta")
        builder.text_part(10, 1, "sess-one", datetime(2026, 11, 25, 9, 2, tzinfo=timezone.utc),
                          1, "alpha")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(records[0].head_text, ["betaalpha", "second message text"])
        self.assertEqual(records[0].tail_text, [])

    def test_equal_creation_time_parts_follow_the_row_tiebreak_never_sequence(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 10, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc), "assistant")
        # Equal creation times; sequence numbers run against the row order.
        builder.text_part(11, 1, "sess-one", datetime(2026, 11, 25, 9, 1, tzinfo=timezone.utc),
                          7, "row-two")
        builder.text_part(10, 1, "sess-one", datetime(2026, 11, 25, 9, 1, tzinfo=timezone.utc),
                          3, "row-one")
        builder.close()
        records, _, _, _, _ = self.read()
        # Same-message text parts join into one card line; the joined order
        # is what discriminates the row tiebreak from a sequence tiebreak.
        self.assertEqual(records[0].head_text, ["row-onerow-two"])


class AsksAndOutcomeTests(ZcodeFixtureCase):
    """Asks, outcome, and tool failures carried into the common record."""

    def test_synthetic_user_messages_excluded_from_asks_and_turn_count(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.text_part(11, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "real ask one")
        builder.message(2, "sess-one", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                        "user", synthetic=True)
        builder.text_part(12, 2, "sess-one", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                          1, "synthetic bookkeeping text")
        builder.message(3, "sess-one", datetime(2026, 11, 25, 8, 3, tzinfo=timezone.utc), "assistant")
        builder.text_part(13, 3, "sess-one", datetime(2026, 11, 25, 8, 3, tzinfo=timezone.utc),
                          1, "assistant reply text")
        builder.message(4, "sess-one", datetime(2026, 11, 25, 8, 4, tzinfo=timezone.utc), "user")
        builder.text_part(14, 4, "sess-one", datetime(2026, 11, 25, 8, 4, tzinfo=timezone.utc),
                          1, "real ask two")
        builder.close()
        records, _, skipped, oversize, _ = self.read()
        self.assertEqual(skipped, 0)
        record = records[0]
        self.assertEqual(record.asks, ["real ask one", "real ask two"])
        self.assertEqual(record.turn_count, 2)
        self.assertNotIn("synthetic bookkeeping text", record.head_text + record.tail_text)
        self.assertEqual(record.head_text, ["real ask one", "assistant reply text", "real ask two"])

    def test_last_outcome_carried_into_the_record(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc),
                        last_outcome="outcome: all gates green")
        builder.close()
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].last_outcome, "outcome: all gates green")

    def test_tool_usage_failures_surface_with_classes(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.tool_part(10, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "Bash", "completed")
        builder.tool_part(11, 1, "sess-one", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                          2, "Read", "running")
        builder.tool_row("sess-one", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                         "Edit", error_message="File has been modified since read")
        builder.tool_row("sess-one", datetime(2026, 11, 25, 8, 3, tzinfo=timezone.utc),
                         "Edit", cancelled_by_user=1)
        builder.close()
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].tool_failures,
                         ["Edit: stale-read", "Edit: cancelled"])

    def test_classification_branches(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        cases = [
            ("Edit", {"error_type": "tool_cancelled"}, "Edit: cancelled"),
            ("Bash", {"error_message": "[1302][Rate limit exceeded][req-abc-123]"},
             "Bash: [1302][rate limit exceeded]"),
            ("Bash", {"error_message": "[1308][try 3 of 5 quota][req-9]"},
             "Bash: [1308][try <n> of <n> quota]"),
            ("Read", {"error_message": "File has not been read yet"}, "Read: not-read"),
            ("Edit", {"error_message": "String to replace not found in file"},
             "Edit: replace-no-match"),
            ("Edit", {"error_message": "Found 2 matches of the string to replace"},
             "Edit: replace-no-match"),
            ("Bash", {"error_code": "1302"}, "Bash: [1302][provider-limit]"),
            ("Bash", {"error_code": 1308}, "Bash: [1308][provider-limit]"),
            ("Edit", {"error_message": "totally unusual free text"}, "Edit: unknown"),
        ]
        stamp = datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc)
        for i, (tool, kw, _expected) in enumerate(cases):
            builder.tool_row("sess-one",
                             stamp + timedelta(seconds=i), tool, **kw)
        builder.close()
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].tool_failures,
                         [expected for _t, _kw, expected in cases])

    def test_classed_failures_carry_no_raw_text_or_paths(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.tool_row("sess-one", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                         "Edit",
                         error_message="docs/demo/file.py modified since read at 12:01")
        builder.tool_row("sess-one", datetime(2026, 11, 25, 8, 3, tzinfo=timezone.utc),
                         "Edit", error_message="/tmp/x broken thing happened")
        builder.close()
        records, _, _, _, _ = self.read()
        joined = " ".join(records[0].tool_failures)
        self.assertNotIn("docs/demo", joined)
        self.assertNotIn("/tmp/x", joined)
        self.assertIn("Edit: stale-read", joined)
        self.assertIn("Edit: unknown", joined)

    def test_missing_tool_usage_table_degrades_coverage(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.tool_part(10, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "Edit", "error")
        builder.close()
        self.conn = sqlite3.connect(self.store)
        self.conn.execute("DROP TABLE tool_usage")
        self.conn.commit()
        self.conn.close()
        notes = []
        records, _, _, _, _ = sd.read_zcode(self.store, WINDOW_START, WINDOW_END, notes=notes)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].tool_failures, [])
        self.assertTrue(any("tool_usage" in n for n in notes))

    def test_missing_tool_usage_column_degrades_coverage(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.close()
        self.conn = sqlite3.connect(self.store)
        self.conn.execute("DROP TABLE IF EXISTS tool_usage")
        self.conn.execute("CREATE TABLE tool_usage (id INTEGER PRIMARY KEY,"
                          " session_id TEXT, tool_name TEXT, status TEXT,"
                          " started_at INTEGER, cancelled_by_user INTEGER)")
        self.conn.commit()
        self.conn.close()
        notes = []
        records, _, _, _, _ = sd.read_zcode(self.store, WINDOW_START, WINDOW_END, notes=notes)
        self.assertEqual(records[0].tool_failures, [])
        self.assertTrue(any("tool_usage" in n for n in notes))

    def test_parity_with_friction_normalizer(self):
        sibling = (Path(__file__).resolve().parents[2] / "maintenance" / "scripts" / "friction_audit_quant.py")
        if not sibling.exists():
            self.skipTest("friction_audit_quant.py sibling absent (standalone vendored run)")
        import importlib.util
        spec = importlib.util.spec_from_file_location("friction_audit_quant", sibling)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        corpus = [
            "[1302][Rate limit exceeded][req-abc-123]",
            "[1308][quota 5 used today][req-9]",
            "[1302][try 3 of 5][req-77]",
            "[1308][per 5 min window][req-x]",
        ]
        for message in corpus:
            self.assertEqual(
                sd._classify_tool_message(message),
                mod._message_class(message),
                message,
            )


class CapsBoundaryTests(ZcodeFixtureCase):
    """The per-record ceiling and the head-and-tail caps at their boundaries."""

    def test_part_ceiling_boundary_65536_reads_65537_skips_and_counts(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.raw_part(10, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, text_json_of_exact_size("ok-part-marker", 65536))
        builder.raw_part(11, 1, "sess-one", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                         2, text_json_of_exact_size("big-part-marker", 65537))
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(oversize, 1)
        record = records[0]
        chain = "".join(record.head_text + record.tail_text)
        self.assertIn("ok-part-marker", chain)
        self.assertNotIn("big-part-marker", chain)

    def test_forty_five_messages_keep_first_twenty_and_last_twenty(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc))
        for index in range(1, 46):
            moment = datetime(2026, 11, 25, 8, index, tzinfo=timezone.utc)
            builder.message(index, "sess-one", moment, "assistant")
            builder.text_part(100 + index, index, "sess-one", moment, 1, f"message-{index:02d}")
        builder.close()
        records, _, _, _, _ = self.read()
        record = records[0]
        self.assertEqual(record.head_text, [f"message-{index:02d}" for index in range(1, 21)])
        self.assertEqual(record.tail_text, [f"message-{index:02d}" for index in range(26, 46)])
        middle = [f"message-{index:02d}" for index in range(21, 26)]
        for marker in middle:
            self.assertNotIn(marker, record.head_text + record.tail_text)

    def test_message_of_2001_characters_keeps_2000(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.text_part(10, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "z" * 2001)
        builder.close()
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].head_text, ["z" * 2000])


class AccumulationCapTests(unittest.TestCase):
    """The shared accumulation helper returns the cap_messages bytes.

    BoundedChain is the accumulation cap all three adapters trim their
    chains through; cap_messages stays the byte-contract owner, so the
    helper's output must equal cap_messages' output for any input.
    """

    def test_matches_cap_messages_across_sizes_and_message_lengths(self):
        sizes = (0, 1, 2, 19, 20, 21, 39, 40, 41, 45, 63, 100, 137)
        for size in sizes:
            messages = [f"m{index:03d}-" + "x" * ((index * 173) % 2600)
                        for index in range(size)]
            chain = sd.BoundedChain()
            for message in messages:
                chain.append(message)
            self.assertEqual(chain.cap(), sd.cap_messages(messages), size)

    def test_head_freezes_and_tail_rolls_past_the_total(self):
        chain = sd.BoundedChain()
        for index in range(1, 61):
            chain.append(f"m{index:03d}")
        head, tail, dropped = chain.cap()
        self.assertEqual(head, [f"m{index:03d}" for index in range(1, 21)])
        self.assertEqual(tail, [f"m{index:03d}" for index in range(41, 61)])
        self.assertEqual(dropped, 20)
        # cap() is stable and non-consuming: a repeat call returns the bytes
        self.assertEqual(chain.cap(), (head, tail, dropped))


class SafetyWitnessTests(ZcodeFixtureCase):
    """The store is opened read-only and the reads are bounded and named."""

    def test_store_opened_read_only_and_left_unchanged(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.text_part(10, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "fixture transcript text")
        builder.close()
        sha_before = hashlib.sha256(self.store.read_bytes()).hexdigest()
        mtime_before = self.store.stat().st_mtime_ns
        listing_before = sorted(path.name for path in self.tmp.iterdir())
        recorded = {}
        real_connect = sd.sqlite3.connect

        def spy(database, *args, **kwargs):
            recorded["database"] = database
            recorded["kwargs"] = dict(kwargs)
            return real_connect(database, *args, **kwargs)

        with mock.patch.object(sd.sqlite3, "connect", spy):
            records, _, _, _, _ = self.read()
        self.assertEqual(len(records), 1)  # the run really read the store
        self.assertIs(recorded["kwargs"].get("uri"), True)
        database = recorded["database"]
        self.assertIsInstance(database, str)
        self.assertTrue(database.startswith("file:"), database)
        self.assertIn("mode=ro", database)
        self.assertNotIn("immutable=1", database)  # immutable reads stale WAL content
        self.assertEqual(hashlib.sha256(self.store.read_bytes()).hexdigest(), sha_before)
        self.assertEqual(self.store.stat().st_mtime_ns, mtime_before)
        self.assertEqual(sorted(path.name for path in self.tmp.iterdir()), listing_before)
        siblings = [path.name for path in self.tmp.iterdir()
                    if path.name.endswith(("-journal", "-wal", "-shm"))]
        self.assertEqual(siblings, [])

    def test_wal_mode_store_rows_are_read_and_the_store_file_is_never_written(self):
        """A WAL-mode store is read through the shipped open path without a
        write to the store db file.

        The empty-siblings witness above holds for rollback-journal stores
        only. A store whose journal_mode is WAL behaves differently on a
        mode=ro connection (probed on this host's sqlite 3.54.1 through
        _open_zcode_readonly): the first read creates the store's `-wal` and
        `-shm` siblings while the connection is open, and on this host they
        persist after it closes. The pin asserts the stable while-open
        observable (siblings exist while the shipped open holds the
        connection) and never pins their persistence after close, which is
        version-fragile; the store file's bytes and mtime are asserted
        unchanged across both the direct open and the adapter read. The
        fixture is a distinct file, so the rollback-journal witness above
        keeps asserting its own empty folder.
        """
        wal_store = self.tmp / "wal-store.sqlite"
        setup = sqlite3.connect(wal_store)
        self.assertEqual(setup.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
        setup.executescript(SCHEMA)
        setup.commit()
        setup.close()
        builder = StoreBuilder(wal_store)
        builder.session("sess-wal", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-wal", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.text_part(10, 1, "sess-wal", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "wal fixture ask")
        builder.close()  # a clean close checkpoints the wal away
        self.assertEqual(
            [path.name for path in self.tmp.iterdir()
             if path.name.endswith(("-journal", "-wal", "-shm"))],
            [],
        )
        sha_before = hashlib.sha256(wal_store.read_bytes()).hexdigest()
        mtime_before = wal_store.stat().st_mtime_ns

        # The shipped open path, held open: the first read creates siblings.
        conn = sd._open_zcode_readonly(wal_store)
        try:
            self.assertEqual(conn.execute("SELECT count(*) FROM session").fetchone()[0], 1)
            self.assertEqual(
                sorted(path.name for path in self.tmp.iterdir()
                       if path.name.startswith(wal_store.name + "-")),
                [wal_store.name + "-shm", wal_store.name + "-wal"],
            )
        finally:
            conn.close()

        # The adapter path reads the WAL-mode rows; the store file is untouched.
        records, child_runs, skipped, oversize, not_readable = self.read(path=wal_store)
        self.assertEqual([record.session_id for record in records], ["sess-wal"])
        self.assertEqual(records[0].asks, ["wal fixture ask"])
        self.assertEqual((child_runs, skipped, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(hashlib.sha256(wal_store.read_bytes()).hexdigest(), sha_before)
        self.assertEqual(wal_store.stat().st_mtime_ns, mtime_before)

    def test_out_of_window_session_transcript_never_read(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-in", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-in", datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc), "assistant")
        builder.text_part(1, 1, "sess-in", datetime(2026, 11, 25, 8, 31, tzinfo=timezone.utc),
                          1, "inside transcript text")
        builder.session("sess-out", datetime(2026, 11, 25, 19, 0, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 19, 30, tzinfo=timezone.utc))
        builder.message(2, "sess-out", datetime(2026, 11, 25, 19, 10, tzinfo=timezone.utc), "assistant")
        builder.text_part(2, 2, "sess-out", datetime(2026, 11, 25, 19, 11, tzinfo=timezone.utc),
                          1, "outside transcript marker")
        builder.close()
        log = []
        real_connect = sd.sqlite3.connect

        def spy(database, *args, **kwargs):
            return _RecordingConnection(real_connect(database, *args, **kwargs), log)

        with mock.patch.object(sd.sqlite3, "connect", spy):
            records, _, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-in"])
        transcript_reads = [(sql, params) for sql, params in log
                            if " FROM message" in sql or " FROM part" in sql]
        self.assertTrue(transcript_reads, "the in-window transcript must be read by session id")
        for sql, params in transcript_reads:
            # every transcript read names the session identifier first; a
            # part read also binds its message identifier (one bounded
            # query per message)
            self.assertEqual(params[0], "sess-in", (sql, params))
            if " FROM part" in sql:
                self.assertEqual(len(params), 2, (sql, params))
        for sql, params in log:
            self.assertNotIn("sess-out", sql)
            self.assertNotIn("sess-out", repr(params))

    def test_part_reads_are_one_bounded_query_per_message(self):
        # The streamed-rows clause: message rows iterate over a cursor and
        # each message's parts arrive through one bounded per-message
        # SELECT named by the session and message identifiers; no
        # whole-session part SELECT exists to build a parts dictionary.
        builder = StoreBuilder(self.store)
        builder.session("sess-three", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        for index in range(1, 4):
            moment = datetime(2026, 11, 25, 8, index, tzinfo=timezone.utc)
            builder.message(index, "sess-three", moment, "assistant")
            builder.text_part(100 + index, index, "sess-three", moment, 1, f"part-{index}")
        builder.close()
        log = []
        real_connect = sd.sqlite3.connect

        def spy(database, *args, **kwargs):
            return _RecordingConnection(real_connect(database, *args, **kwargs), log)

        with mock.patch.object(sd.sqlite3, "connect", spy):
            records, _, _, _, _ = self.read()
        self.assertEqual(len(records), 1)
        part_reads = [(sql, params) for sql, params in log if " FROM part" in sql]
        self.assertEqual(
            sorted(params for _sql, params in part_reads),
            sorted([("sess-three", index) for index in (1, 2, 3)]),
        )
        for sql, _params in part_reads:
            self.assertIn("message_id = ?", " ".join(sql.split()))
        message_reads = [(sql, params) for sql, params in log if " FROM message" in sql]
        self.assertEqual(len(message_reads), 1)
        self.assertEqual(message_reads[0][1], ("sess-three",))

    def test_giant_session_digest_completes_under_the_memory_ceiling(self):
        # Safety witness for the bounded per-session reads. The fixture is
        # sized so the unfixed reader's peak exceeds the memory guard's
        # default 1 GiB ceiling. Two measured guard runs at exactly this
        # size: a 1192 MiB peak, killed by the guard once; and a separate
        # ~1.17 GiB peak completed un-killed under the guard's one-second
        # poll (the poll-window caveat python_guidelines 21 records), so
        # the deterministic regression kill is the tracemalloc peak
        # assertion below, not the guard. The fixture is streamed to disk,
        # and the fixed digest run completes under the same ceiling with
        # the exact cap_messages windows on the giant chain.
        giant = build_giant_store(self.new_store("giant.sqlite"))
        tracemalloc.start()
        try:
            rc, _, _ = run_main(self.digest_argv(zcode_db=giant))
            traced_peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(rc, 0)
        self.assertLess(traced_peak, 200 * 1024 * 1024)
        text = self.digest_text()
        self.assertIn("zcode: 1 sessions listed", text)
        records = [json.loads(line) for line in (
            self.tmp / "out" / "session-rem" / "2026-11-25T180000Z" / "records.jsonl"
        ).read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(records), 1)
        record = records[0]
        self.assertEqual(record["turn_count"], GIANT_MESSAGES // 5)
        self.assertEqual(record["head_text"],
                         [giant_text(index)[:sd.MESSAGE_CHARS] for index in range(1, 21)])
        self.assertEqual(
            record["tail_text"],
            [giant_text(index)[:sd.MESSAGE_CHARS]
             for index in range(GIANT_MESSAGES - 19, GIANT_MESSAGES + 1)])
        for dropped_marker in (giant_text(21), giant_text(GIANT_MESSAGES - 21)):
            # both indexes are assistant messages: a user message's cut text
            # legitimately renders as an ask (asks stay activity-proportional
            # by the output contract), so only assistant chain entries mark
            # the dropped middle
            self.assertNotIn(dropped_marker[:2000], text)


class FailOpenTests(ZcodeFixtureCase):
    """Missing, changed, and non-JSON stores are coverage lines, exit 0."""

    def test_missing_store_reports_store_missing_line_and_exit_zero(self):
        missing = self.tmp / "absent.sqlite"
        outcome = sd.read_store("zcode", missing, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"zcode: store missing at {missing}")
        rc, _, _ = run_main(self.digest_argv(zcode_db=missing))
        self.assertEqual(rc, 0)
        self.assertIn(f"zcode: store missing at {missing}", self.digest_text())

    def test_missing_part_column_counts_sessions_not_readable_with_exit_zero(self):
        # The part table lost one expected column, so the per-message part
        # SELECT raises sqlite3.OperationalError: an environmental failure,
        # routed to the not-readable counter, never the shape phrase. Each
        # session carries one message so the bounded per-message part read
        # actually runs (a session with no transcript rows has no part read
        # to fail).
        broken = self.new_store("broken-part.sqlite", schema=BROKEN_PART_SCHEMA)
        builder = StoreBuilder(broken)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.session("sess-two", datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 9, 30, tzinfo=timezone.utc))
        builder.message(2, "sess-two", datetime(2026, 11, 25, 8, 31, tzinfo=timezone.utc), "user")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read(path=broken)
        self.assertEqual(records, [])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(not_readable, 2)
        outcome = sd.read_store("zcode", broken, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 2 sessions not readable")
        rc, _, _ = run_main(self.digest_argv(zcode_db=broken))
        self.assertEqual(rc, 0)
        self.assertIn("zcode: 2 sessions not readable", self.digest_text())

    def test_per_session_operational_error_counts_the_session_not_readable(self):
        # A store whose session table reads but whose transcript tables are
        # gone raises sqlite3.OperationalError inside the per-session
        # reads: one not-readable session, never the shape phrase, never a
        # crash.
        sessions_only = self.new_store("sessions-only.sqlite", schema=SESSION_TABLE_SCHEMA)
        conn = sqlite3.connect(sessions_only)
        conn.execute(
            "INSERT INTO session (id, parent_id, task_type, directory, title,"
            " time_created, time_updated, last_outcome)"
            " VALUES ('sess-nomsg', NULL, 'interactive', '/proj/demo', 'fixture title', ?, ?, NULL)",
            (ms(INSIDE), ms(datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))),
        )
        conn.commit()
        conn.close()
        records, child_runs, skipped, oversize, not_readable = self.read(path=sessions_only)
        self.assertEqual((records, child_runs, skipped, oversize), ([], 0, 0, 0))
        self.assertEqual(not_readable, 1)
        outcome = sd.read_store("zcode", sessions_only, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions not readable")
        rc, _, _ = run_main(self.digest_argv(zcode_db=sessions_only))
        self.assertEqual(rc, 0)
        self.assertIn("zcode: 1 sessions not readable", self.digest_text())

    def test_session_table_selection_failure_reports_store_unreadable(self):
        """The windowed session SELECT failing degrades the whole store.

        The count-fallback sub-arm is removed: the store renders its
        store-unreadable line, never a silent `0 sessions in window` and
        never a shape-skip count.
        """
        broken = self.new_store("broken-session.sqlite", schema=BROKEN_SESSION_SCHEMA)
        conn = sqlite3.connect(broken)
        row = "INSERT INTO session (id, parent_id, task_type, directory, title," \
            " time_created, last_outcome) VALUES (?, NULL, 'interactive', '/proj/demo'," \
            " 'fixture title', ?, NULL)"
        conn.execute(row, ("sess-inside", ms(INSIDE)))
        conn.execute(row, ("sess-after-window", ms(datetime(2026, 11, 25, 19, 0, tzinfo=timezone.utc))))
        conn.commit()
        conn.close()
        outcome = sd.read_store("zcode", broken, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"zcode: store unreadable at {broken}")
        self.assertEqual(outcome.as_coverage()["status"], "unreadable")
        rc, _, _ = run_main(self.digest_argv(zcode_db=broken))
        self.assertEqual(rc, 0)
        self.assertIn(f"zcode: store unreadable at {broken}", self.digest_text())

    def test_locked_store_reports_store_unreadable_line(self):
        """Safety witness: a store held under BEGIN EXCLUSIVE degrades.

        The digest completes exit 0 and the store's line reads
        `store unreadable at <path>`, never silence. The lock is real (a
        second connection holding BEGIN EXCLUSIVE over a first write); only
        the adapter connections' busy wait is shortened so the run does not
        stall for the default five-second timeout.
        """
        builder = StoreBuilder(self.store)
        builder.session("sess-locked", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-locked", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.text_part(10, 1, "sess-locked", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "locked fixture ask")
        builder.close()
        locker = sqlite3.connect(self.store, isolation_level=None)
        locker.execute("BEGIN EXCLUSIVE")
        # One write inside the transaction pins the exclusive lock on the
        # store file; the rollback in the cleanup restores the bytes.
        locker.execute("CREATE TABLE lock_witness (id INTEGER)")
        # Cleanups run last registered first: rollback while the
        # connection is open, then close.
        self.addCleanup(locker.close)
        self.addCleanup(locker.rollback)
        real_connect = sqlite3.connect

        def fast_connect(database, *args, **kwargs):
            kwargs.setdefault("timeout", 0.25)
            return real_connect(database, *args, **kwargs)

        with mock.patch.object(sd.sqlite3, "connect", fast_connect):
            outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"zcode: store unreadable at {self.store}")
        self.assertEqual(outcome.as_coverage()["status"], "unreadable")
        with mock.patch.object(sd.sqlite3, "connect", fast_connect):
            rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertIn(f"zcode: store unreadable at {self.store}", self.digest_text())

    def test_oversize_parts_survive_an_environmental_failure(self):
        # The not-readable catch preserves the oversize box exactly as the
        # shape catch does: parts counted before the environmental failure
        # ends the session still report on the size phrase. A real locked
        # store cannot guarantee oversize parts were counted first, so the
        # failure point is simulated after one counted part.
        builder = StoreBuilder(self.store)
        builder.session("sess-env", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-env", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.text_part(10, 1, "sess-env", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "environmental fixture ask")
        builder.close()

        def record_with_oversize_then_locked_store(conn, sid, directory, created,
                                                   updated, last_outcome, oversize_box,
                                                   tool_rows=()):
            oversize_box[0] += 1
            raise sqlite3.OperationalError("database is locked")

        with mock.patch.object(sd, "_zcode_record", record_with_oversize_then_locked_store):
            outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
            records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped), (0, 0, 0))
        self.assertEqual((oversize, not_readable), (1, 1))
        self.assertIn("1 records skipped on size", outcome.line())
        self.assertIn("1 sessions not readable", outcome.line())
        self.assertNotIn("unrecognized shape", outcome.line())

    def test_oversize_part_reports_the_size_phrase_not_the_shape_phrase(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-one", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.raw_part(10, 1, "sess-one", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, text_json_of_exact_size("big-part-marker", 65537))
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize), (1, 0, 0, 1))
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions listed, 1 records skipped on size")
        self.assertNotIn("unrecognized shape", outcome.line())
        coverage = outcome.as_coverage()
        self.assertEqual(coverage["skipped"], 0)
        self.assertEqual(coverage["oversize"], 1)

    def test_oversize_part_then_shape_error_counts_both_skips(self):
        # A shape error later in the same session keeps its already-counted
        # oversize parts: one skipped session, one skipped oversize part,
        # and the coverage line carries both phrases (r2 testing F2).
        builder = StoreBuilder(self.store)
        builder.session("sess-mixed", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-mixed", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.raw_part(10, 1, "sess-mixed", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, text_json_of_exact_size("big-part-marker", 65537))
        builder.raw_message(2, "sess-mixed", datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc),
                            "this is not json at all")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs), (0, 0))
        self.assertEqual((skipped, oversize), (1, 1))
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertIn("1 records skipped on size", outcome.line())
        self.assertIn("1 sessions skipped on unrecognized shape", outcome.line())

    def test_oversize_part_after_the_shape_error_is_never_read(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-late", INSIDE, INSIDE + timedelta(seconds=3))
        builder.message(1, "sess-late", INSIDE + timedelta(seconds=1), "user")
        builder.raw_part(10, 1, "sess-late", INSIDE + timedelta(seconds=1), 1,
                         "this is not json at all")
        builder.message(2, "sess-late", INSIDE + timedelta(seconds=2), "assistant")
        builder.raw_part(11, 2, "sess-late", INSIDE + timedelta(seconds=2), 1,
                         text_json_of_exact_size("late-big-marker", 65537))
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs), (0, 0))
        self.assertEqual((skipped, oversize), (1, 0))

    def test_text_file_store_reports_store_unreadable_and_other_stores_still_listed(self):
        corrupt = self.tmp / "not-a-db.sqlite"
        corrupt.write_text("this is a plain text file, not a database\n" * 4, encoding="utf-8")
        codex_dir = self.tmp / "codex-fixture"
        write_codex_rollout(codex_dir, "cx-fix")
        claude_dir = self.tmp / "claude-fixture"
        write_claude_transcript(claude_dir, "proj-fix", "cc-fix")
        outcome = sd.read_store("zcode", corrupt, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"zcode: store unreadable at {corrupt}")
        self.assertEqual(outcome.as_coverage()["status"], "unreadable")
        rc, _, _ = run_main(self.digest_argv(zcode_db=corrupt, codex_dir=codex_dir, claude_dir=claude_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                f"zcode: store unreadable at {corrupt}",
                "codex: 1 sessions listed",
                "claude-code: 1 sessions listed",
            ],
        )

    def test_non_json_record_skips_that_session_with_exit_zero(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-good", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-good", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "assistant")
        builder.text_part(10, 1, "sess-good", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "fixture transcript text")
        builder.session("sess-bad", datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 9, 30, tzinfo=timezone.utc))
        builder.raw_message(2, "sess-bad", datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc),
                            "this is not json at all")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-good"])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(
            outcome.line(),
            "zcode: 1 sessions listed, 1 sessions skipped on unrecognized shape",
        )
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertIn(
            "zcode: 1 sessions listed, 1 sessions skipped on unrecognized shape",
            self.digest_text(),
        )

    def test_message_data_not_text_skips_that_session(self):
        # A message row whose data is a BLOB (never text) is an
        # unrecognized shape: one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-blob", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.raw_message(1, "sess-blob", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                            b"\x00\x01")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")

    def test_message_role_unrecognized_skips_that_session(self):
        # A message whose role is neither user nor assistant is an
        # unrecognized shape: one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-role", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.raw_message(1, "sess-role", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                            '{"role": "system"}')
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")

    def test_part_data_not_text_skips_that_session(self):
        # A part row whose data is a BLOB (never text) is an unrecognized
        # shape: one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-partblob", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-partblob", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.raw_part(10, 1, "sess-partblob", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, b"\x00\x01")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")

    def test_part_shape_unrecognized_skips_that_session(self):
        # A part whose data parses but is not an object with a type is an
        # unrecognized shape: one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-partshape", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-partshape", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.raw_part(10, 1, "sess-partshape", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, "[1, 2]")
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")

    def test_text_part_without_text_skips_that_session(self):
        # A text part carrying no text string is an unrecognized shape:
        # one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-notextpart", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-notextpart", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.raw_part(10, 1, "sess-notextpart", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, '{"type": "text"}')
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")

    def test_tool_part_without_tool_or_status_skips_that_session(self):
        # A tool part carrying neither a tool name nor a status string is
        # an unrecognized shape: one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-toolpart", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-toolpart", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.raw_part(10, 1, "sess-toolpart", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, '{"type": "tool"}')
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")

    def test_part_type_unrecognized_skips_that_session(self):
        # A part whose type is outside the store's part kinds is an
        # unrecognized shape: one skipped session, never a crash.
        builder = StoreBuilder(self.store)
        builder.session("sess-partkind", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-partkind", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.raw_part(10, 1, "sess-partkind", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                         1, '{"type": "screenshot"}')
        builder.close()
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("zcode", self.store, sd.read_zcode, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "zcode: 1 sessions skipped on unrecognized shape")


class AdapterRegistryTests(ZcodeFixtureCase):
    """The digest command reads the ZCode store through the adapter."""

    def test_digest_uses_the_zcode_adapter_and_not_the_others(self):
        builder = StoreBuilder(self.store)
        builder.session("sess-child", datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, 8, 40, tzinfo=timezone.utc),
                        parent_id="sess-top", task_type="subagent_child")
        builder.session("sess-top", INSIDE, datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc))
        builder.message(1, "sess-top", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc), "user")
        builder.text_part(10, 1, "sess-top", datetime(2026, 11, 25, 8, 1, tzinfo=timezone.utc),
                          1, "fixture ask text")
        builder.close()
        self.assertIs(sd.ADAPTERS["zcode"], sd.read_zcode)
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed, 1 child runs counted",
                # The Codex adapter is installed since Task 5; its missing
                # store now reports as a coverage line, never as no-adapter.
                f"codex: store missing at {self.tmp / 'codex-missing'}",
                # The Claude Code adapter is installed since Task 6; its
                # missing store now reports as a coverage line, never as
                # no-adapter.
                f"claude-code: store missing at {self.tmp / 'claude-missing'}",
            ],
        )
        self.assertIn("sess-top", self.digest_text())


if __name__ == "__main__":
    unittest.main()
