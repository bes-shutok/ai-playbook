#!/usr/bin/env python3
"""Task 5 tests for the Codex adapter of the session digest reader.

Covers the mtime-first file filter and the any-record-in-window listing
rule, child runs counted and never listed, asks, commands, tool failures,
and the last task_complete outcome, the per-line and head-and-tail caps at
their exact boundary values, the bounded-retention tracemalloc witnesses,
the fail-open arms, and the adapter's installation in the digest registry.

All fixtures are invented Codex-shaped rollout files built under temporary
directories; no real session text is used.
"""

from __future__ import annotations

import contextlib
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


WINDOW_START = datetime(2026, 11, 24, tzinfo=timezone.utc)
WINDOW_END = datetime(2026, 11, 25, 18, 0, tzinfo=timezone.utc)
WINDOW_TEXT = ("2026-11-24T00:00:00Z", "2026-11-25T18:00:00Z")

INSIDE = datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)
BEFORE_WINDOW = datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc)

# A minimal ZCode-shaped schema for the cross-store main() pins only.
ZCODE_FIXTURE_SCHEMA = """
CREATE TABLE session (
    id TEXT PRIMARY KEY, parent_id TEXT, task_type TEXT, directory TEXT,
    title TEXT, time_created INTEGER, time_updated INTEGER, last_outcome TEXT
);
CREATE TABLE message (
    id INTEGER PRIMARY KEY, session_id TEXT, time_created INTEGER, data TEXT
);
CREATE TABLE part (
    id INTEGER PRIMARY KEY, message_id INTEGER, session_id TEXT,
    time_created INTEGER, sequence INTEGER, data TEXT
);
CREATE TABLE IF NOT EXISTS tool_usage (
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


def write_zcode_session(db_path, sid):
    """A minimal invented ZCode store: one top-level session with one ask."""
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(ZCODE_FIXTURE_SCHEMA)
        created = int(datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc).timestamp() * 1000)
        conn.execute(
            "INSERT INTO session (id, parent_id, task_type, directory, title,"
            " time_created, time_updated, last_outcome) VALUES (?, NULL, 'interactive',"
            " '/proj/zcode', 'fixture title', ?, ?, NULL)",
            (sid, created, created + 60000),
        )
        conn.execute(
            "INSERT INTO message (id, session_id, time_created, data) VALUES (1, ?, ?, ?)",
            (sid, created, json.dumps({"role": "user"}, separators=(",", ":"))),
        )
        conn.execute(
            "INSERT INTO part (id, message_id, session_id, time_created, sequence, data)"
            " VALUES (1, 1, ?, ?, 1, ?)",
            (sid, created, json.dumps({"type": "text", "text": "zcode fixture ask"},
                                      separators=(",", ":"))),
        )
        conn.commit()
    finally:
        conn.close()


def write_claude_transcript(folder, project, session_id):
    """A minimal invented Claude Code transcript: one user ask record."""
    target = Path(folder) / project
    target.mkdir(parents=True, exist_ok=True)
    line = json.dumps({
        "type": "user", "sessionId": session_id, "timestamp": "2026-11-25T08:01:00Z",
        "cwd": "/proj/claude", "isSidechain": False,
        "message": {"role": "user", "content": "claude fixture ask"},
    }, separators=(",", ":"))
    path = target / f"{session_id}.jsonl"
    path.write_text(line + "\n", encoding="utf-8")
    return path


def iso(moment):
    """A UTC moment in the Z-suffixed rollout timestamp form."""
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_text(moment):
    """The canonical UTC ISO string a record's start and end carry."""
    return sd.format_utc(moment)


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


def user_message_event(timestamp, *pieces):
    """An item_completed event carrying a UserMessage with text items."""
    return {
        "timestamp": timestamp,
        "type": "event_msg",
        "payload": {
            "type": "item_completed",
            "item": {"type": "UserMessage", "content": [{"text": piece} for piece in pieces]},
        },
    }


def codex_line_of_exact_size(marker, target_bytes):
    """A rollout event line whose UTF-8 form is exactly target bytes."""
    base = json.dumps(user_message_event(iso(INSIDE), marker), separators=(",", ":"))
    pad = target_bytes - len(base.encode("utf-8"))
    assert pad >= 0, "marker longer than the target size"
    # Multibyte padding: a chars-measuring ceiling miscounts this line.
    data = json.dumps(
        user_message_event(iso(INSIDE), marker + "€" * (pad // 3) + "p" * (pad % 3)),
        separators=(",", ":"),
        ensure_ascii=False,
    )
    assert len(data.encode("utf-8")) == target_bytes
    return data


# The bounded-retention witness fixture sizes, mirroring the ZCode
# giant-witness pattern: two tracemalloc runs through the digest entry
# point, each asserting its traced peak, never relying on the memory
# guard as the discriminator (python_guidelines 21). The giant rollout
# (whole-session uncut messages) discriminates the chain accumulation
# regression; the thin rollout (very many timestamp-only records, no
# message text) discriminates the O(1) moments regression on its own.
# Measured at exactly these sizes with fixtures only: the fixed reader
# peaks at 3.5 MiB on the giant rollout and 0.3 MiB on the thin one, the
# chain-reverted reader peaks at 96.6 MiB traced, and the
# moments-reverted reader peaks at 5.5 MiB traced, so the 50 MiB and
# 2 MiB bounds hold with wide margins on both sides.
GIANT_MESSAGES = 2_000
GIANT_TEXT_CHARS = 48_000
GIANT_PEAK_BOUND = 50 * 1024 * 1024
THIN_RECORDS = 100_000
THIN_PEAK_BOUND = 2 * 1024 * 1024


def giant_text(index):
    """The giant message text at `index`, unique, padded, under the ceiling."""
    marker = f"m{index:05d}|"
    return marker + "p" * (GIANT_TEXT_CHARS - len(marker))


def giant_event_line(index):
    """One giant rollout event line: a user ask every fifth, agent between."""
    moment = INSIDE + timedelta(seconds=index)
    text = giant_text(index)
    if index % 5 == 0:
        return json.dumps(user_message_event(iso(moment), text), separators=(",", ":"))
    return json.dumps({
        "timestamp": iso(moment), "type": "event_msg",
        "payload": {"type": "item_completed",
                    "item": {"type": "AgentMessage", "content": [{"text": text}]}},
    }, separators=(",", ":"))


def thin_note_line(index):
    """One timestamp-only note line: a kind the adapter only timestamps."""
    stamp = f"2026-11-25T08:00:00.{index:06d}Z"
    return json.dumps({"timestamp": stamp, "type": "note"}, separators=(",", ":"))


def rollout_meta_line(session_id):
    """The one session_meta line every rollout file must start with."""
    return json.dumps({
        "timestamp": iso(INSIDE), "type": "session_meta",
        "payload": {"id": session_id, "cwd": "/proj/giant",
                    "timestamp": iso(INSIDE), "source": "fixture",
                    "parent_thread_id": None},
    }, separators=(",", ":"))


def write_witness_rollout(case, name, first_lines, body_line, count):
    """Stream a witness rollout to disk, one rendered line at a time.

    The fixture is never held in memory as a whole: each body line is
    rendered, written, and dropped, so the traced window sees the reader
    alone (the ZCode giant-witness streaming discipline).
    """
    folder = case.sessions / "2026" / "11" / "25"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"rollout-{name}.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for line in first_lines:
            handle.write(line + "\n")
        for index in range(1, count + 1):
            handle.write(body_line(index) + "\n")
    stamp = INSIDE.timestamp()
    os.utime(path, (stamp, stamp))
    return path


class RolloutBuilder:
    """Collects the invented JSON lines of one rollout file and writes it."""

    def __init__(self, session_id, cwd="/proj/demo", parent_thread_id=None,
                 meta_timestamp=None, with_meta=True):
        self.session_id = session_id
        meta_stamp = meta_timestamp if meta_timestamp is not None else iso(INSIDE)
        self.lines = []
        if with_meta:
            self.lines.append({
                "timestamp": meta_stamp,
                "type": "session_meta",
                "payload": {
                    "id": session_id,
                    "cwd": cwd,
                    "timestamp": meta_stamp,
                    "source": "fixture",
                    "parent_thread_id": parent_thread_id,
                },
            })

    def user_message(self, timestamp, *pieces):
        self.lines.append(user_message_event(timestamp, *pieces))
        return self

    def agent_message(self, timestamp, *pieces):
        self.lines.append({
            "timestamp": timestamp,
            "type": "event_msg",
            "payload": {
                "type": "item_completed",
                "item": {"type": "AgentMessage", "content": [{"text": piece} for piece in pieces]},
            },
        })
        return self

    def command(self, timestamp, command, exit_code, status):
        self.lines.append({
            "timestamp": timestamp,
            "type": "event_msg",
            "payload": {
                "type": "item_completed",
                "item": {
                    "type": "CommandExecution",
                    "command": command,
                    "exit_code": exit_code,
                    "status": status,
                },
            },
        })
        return self

    def task_complete(self, timestamp, message):
        self.lines.append({
            "timestamp": timestamp,
            "type": "event_msg",
            "payload": {"type": "task_complete", "last_agent_message": message},
        })
        return self

    def raw_line(self, text):
        """A pre-rendered line, written verbatim (for exact-size and bad lines)."""
        self.lines.append(text)
        return self

    def write(self, case, name, mtime=INSIDE, date_folder=("2026", "11", "25")):
        folder = case.sessions.joinpath(*date_folder)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"rollout-{name}.jsonl"
        with path.open("w", encoding="utf-8") as handle:
            for line in self.lines:
                if isinstance(line, str):
                    handle.write(line + "\n")
                else:
                    handle.write(json.dumps(line, separators=(",", ":")) + "\n")
        if mtime is not None:
            stamp = mtime.timestamp()
            os.utime(path, (stamp, stamp))
        return path


class CodexFixtureCase(unittest.TestCase):
    """A fresh temporary directory and a fresh sessions folder per test."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="session-rem-t5-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # Pop the ambient GIT_DIR family so every main() run's git probes
        # cannot bind to an ambient repository; each popped name is restored
        # on teardown (r2 testing F1).
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)
        self.sessions = self.tmp / "codex-sessions"
        self.sessions.mkdir()

    def read(self, path=None, start=WINDOW_START, end=WINDOW_END):
        return sd.read_codex(path if path is not None else self.sessions, start, end)

    def digest_argv(self, **flags):
        argv = [
            "digest",
            "--start", flags.pop("start", WINDOW_TEXT[0]),
            "--end", flags.pop("end", WINDOW_TEXT[1]),
            "--facts", str(self.tmp / "missing-facts.md"),
            "--out-root", str(flags.pop("out_root", self.tmp / "out")),
            "--zcode-db", str(flags.pop("zcode_db", self.tmp / "zcode-missing")),
            "--codex-dir", str(flags.pop("codex_dir", self.sessions)),
            "--claude-dir", str(flags.pop("claude_dir", self.tmp / "claude-missing")),
        ]
        return argv

    def digest_text(self):
        day = self.tmp / "out" / "session-rem" / "2026-11-25T180000Z"
        return (day / "digest.md").read_text(encoding="utf-8")


class WindowTests(CodexFixtureCase):
    """The mtime-first file filter and the any-record window rule."""

    def test_files_modified_since_start_read_and_listed_in_start_order(self):
        RolloutBuilder("sess-late", meta_timestamp=iso(datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc)),
                       ).user_message("2026-11-25T09:05:00Z", "late fixture ask").write(self, "late")
        RolloutBuilder("sess-early", meta_timestamp=iso(datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)),
                       ).user_message("2026-11-25T08:05:00Z", "early fixture ask").write(self, "early")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-early", "sess-late"])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(records[0].start, utc_text(datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)))
        self.assertEqual(records[0].end, utc_text(datetime(2026, 11, 25, 8, 5, tzinfo=timezone.utc)))

    def test_file_modified_before_window_start_never_read(self):
        # The file carries in-window-looking content but an mtime before the
        # window start; skipped stays 0 because no line of it is ever parsed.
        builder = RolloutBuilder("sess-old", meta_timestamp=iso(INSIDE))
        builder.user_message(iso(INSIDE), "ask inside an old file")
        builder.raw_line("this is not json at all")
        builder.write(self, "old", mtime=BEFORE_WINDOW)
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)

    def test_out_of_window_file_contributes_neither_listed_nor_oversize(self):
        # Every parsed record sits before the window start, so the file is
        # read (fresh mtime) but listed nothing; its oversize line counts
        # neither into skipped nor into oversize.
        builder = RolloutBuilder("sess-before", meta_timestamp="2026-11-23T10:00:00Z")
        builder.user_message("2026-11-23T11:00:00Z", "before fixture ask")
        builder.raw_line(codex_line_of_exact_size("big-line-marker", 65537))
        builder.write(self, "before-oversize")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((records, child_runs, skipped, oversize), ([], 0, 0, 0))

    def test_file_modified_exactly_at_window_start_is_read(self):
        builder = RolloutBuilder("sess-touched", meta_timestamp=iso(INSIDE))
        builder.user_message(iso(INSIDE), "ask in a file touched at the start")
        builder.write(self, "touched", mtime=WINDOW_START)
        records, _, skipped, oversize, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-touched"])
        self.assertEqual(skipped, 0)

    def test_session_listed_when_any_record_timestamp_inside_window(self):
        # Meta before the window, a later record inside it: listed, and the
        # record's start carries the pre-window meta time.
        RolloutBuilder("sess-spanning", meta_timestamp="2026-11-23T20:00:00Z",
                       ).user_message(iso(INSIDE), "spanning fixture ask").write(self, "spanning")
        # Every record before the start, but the file touched inside the
        # window: read, and not listed.
        RolloutBuilder("sess-before", meta_timestamp="2026-11-23T10:00:00Z",
                       ).user_message("2026-11-23T11:00:00Z", "before fixture ask").write(self, "before")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-spanning"])
        self.assertEqual(records[0].start, utc_text(datetime(2026, 11, 23, 20, 0, tzinfo=timezone.utc)))
        self.assertEqual(records[0].end, utc_text(INSIDE))
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)

    def test_session_listed_with_ancillary_records_without_usable_timestamps(self):
        ancillary_time = datetime(2026, 11, 23, 11, 0, tzinfo=timezone.utc)
        builder = RolloutBuilder("sess-ancillary")
        builder.user_message(iso(INSIDE), "fixture ask")
        builder.lines.extend([
            {"type": "other"},
            {"type": "other", "timestamp": "not-a-timestamp"},
            {"type": "other", "timestamp": iso(ancillary_time)},
        ])
        builder.write(self, "ancillary")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-ancillary"])
        self.assertEqual(records[0].start, utc_text(ancillary_time))
        self.assertEqual(records[0].end, utc_text(INSIDE))
        self.assertEqual((child_runs, skipped, oversize), (0, 0, 0))

    def test_usable_ancillary_timestamp_can_place_session_in_window(self):
        builder = RolloutBuilder("sess-ancillary-window", meta_timestamp=iso(BEFORE_WINDOW))
        builder.user_message(iso(BEFORE_WINDOW), "fixture ask")
        builder.lines.append({"type": "other", "timestamp": iso(INSIDE)})
        builder.write(self, "ancillary-window")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-ancillary-window"])
        self.assertEqual(records[0].start, utc_text(BEFORE_WINDOW))
        self.assertEqual(records[0].end, utc_text(INSIDE))
        self.assertEqual((child_runs, skipped, oversize), (0, 0, 0))

    def test_required_records_without_usable_timestamps_skip_sessions(self):
        meta_missing = RolloutBuilder("sess-meta-missing")
        del meta_missing.lines[0]["timestamp"]
        meta_missing.user_message(iso(INSIDE), "fixture ask")
        meta_missing.write(self, "meta-missing")
        event_malformed = RolloutBuilder("sess-event-malformed")
        event_malformed.user_message("not-a-timestamp", "fixture ask")
        event_malformed.write(self, "event-malformed")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual((child_runs, skipped, oversize), (0, 2, 0))

    def test_window_is_half_open_at_start_and_end(self):
        RolloutBuilder("sess-at-start", meta_timestamp=iso(WINDOW_START),
                       ).user_message(iso(WINDOW_START), "at-start fixture ask").write(self, "at-start")
        RolloutBuilder("sess-at-end", meta_timestamp=iso(WINDOW_END),
                       ).user_message(iso(WINDOW_END), "at-end fixture ask").write(self, "at-end")
        records, _, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-at-start"])


class ExclusionTests(CodexFixtureCase):
    """Child runs retain short-card source records."""

    def test_top_level_and_child_records_are_returned(self):
        RolloutBuilder("sess-top").user_message(iso(INSIDE), "top fixture ask").write(self, "top")
        RolloutBuilder("sess-child", parent_thread_id="sess-top",
                       ).user_message(iso(INSIDE), "child fixture ask").write(self, "child")
        RolloutBuilder("sess-child-two", parent_thread_id="sess-top",
                       ).user_message(iso(INSIDE), "second child fixture ask").write(self, "child-two")
        records, child_runs, skipped, oversize, not_readable = self.read()
        by_id = {record.session_id: record for record in records}
        self.assertEqual(set(by_id), {"sess-top", "sess-child", "sess-child-two"})
        self.assertEqual(by_id["sess-child"].parent_id, "sess-top")
        self.assertEqual(by_id["sess-child-two"].parent_id, "sess-top")
        self.assertEqual(child_runs, 2)
        self.assertEqual(skipped, 0)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions listed, 2 child runs counted")

    def test_child_runs_counted_only_when_their_session_is_in_window(self):
        RolloutBuilder("sess-live-top").user_message(iso(INSIDE), "live top fixture ask").write(self, "live-top")
        RolloutBuilder("sess-old-child", parent_thread_id="sess-live-top",
                       meta_timestamp="2026-11-23T10:00:00Z",
                       ).user_message("2026-11-23T11:00:00Z", "old child fixture ask").write(self, "old-child")
        records, child_runs, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-live-top"])
        self.assertEqual(child_runs, 0)


class ExtractionTests(CodexFixtureCase):
    """Asks, commands, tool failures, and the outcome from item events."""

    def test_asks_commands_failures_and_last_outcome_from_events(self):
        builder = RolloutBuilder("sess-flow")
        builder.user_message("2026-11-25T08:01:00Z", "fixture ask one")
        builder.agent_message("2026-11-25T08:02:00Z", "fixture agent text")
        builder.command("2026-11-25T08:03:00Z", "fixture command ok", 0, "completed")
        builder.command("2026-11-25T08:04:00Z", "fixture command bad", 3, "failed")
        builder.task_complete("2026-11-25T08:05:00Z", "interim outcome text")
        builder.task_complete("2026-11-25T08:06:00Z", "final outcome text")
        # Two content items in one UserMessage join into one ask text.
        builder.user_message("2026-11-25T08:07:00Z", "join piece one", "join piece two")
        builder.write(self, "flow")
        records, _, _, _, _ = self.read()
        record = records[0]
        self.assertEqual(record.agent, "codex")
        self.assertEqual(record.session_id, "sess-flow")
        self.assertEqual(record.project_dir, "/proj/demo")
        self.assertIsNone(record.parent_id)
        self.assertEqual(record.asks, ["fixture ask one", "join piece onejoin piece two"])
        self.assertEqual(record.turn_count, 2)
        self.assertEqual(record.commands, ["fixture command ok", "fixture command bad"])
        self.assertEqual(record.tool_failures, ["fixture command bad: exit 3"])
        self.assertEqual(record.last_outcome, "final outcome text")
        self.assertEqual(
            record.head_text,
            ["fixture ask one", "fixture agent text", "join piece onejoin piece two"],
        )
        self.assertEqual(record.tail_text, [])

    def test_session_without_task_complete_has_no_outcome(self):
        builder = RolloutBuilder("sess-truncated")
        builder.user_message(iso(INSIDE), "truncated fixture ask")
        builder.write(self, "truncated")
        records, _, _, _, _ = self.read()
        self.assertIsNone(records[0].last_outcome)

    def test_failed_command_without_exit_code_renders_failed(self):
        builder = RolloutBuilder("sess-nocode")
        builder.user_message("2026-11-25T08:01:00Z", "fixture ask one")
        builder.command("2026-11-25T08:02:00Z", "fixture command bad", None, "failed")
        builder.write(self, "nocode")
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].tool_failures, ["fixture command bad: failed"])

    def test_command_list_keeps_session_evidence_and_size_count(self):
        stamp = iso(INSIDE)
        builder = RolloutBuilder("sess-command-list")
        builder.user_message(stamp, "fixture ask")
        builder.command(stamp, ["display", "two words", ""], 3, "failed")
        builder.command(stamp, "  legacy command  ", 2, "failed")
        builder.command(stamp, ["x" * sd.RECORD_CEILING_BYTES], 4, "failed")
        builder.write(self, "command-list")

        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize, not_readable),
                         (1, 0, 0, 1, 0))
        record = records[0]
        self.assertEqual(record.asks, ["fixture ask"])
        self.assertEqual(record.head_text, ["fixture ask"])
        self.assertEqual(record.commands, ["display 'two words' ''", "  legacy command  "])
        self.assertEqual(record.tool_failures,
                         ["display 'two words' '': exit 3", "  legacy command  : exit 2"])

    def test_multiline_list_commands_render_as_one_line_in_both_sections(self):
        stamp = iso(INSIDE)
        commands = [["display", "first\nsecond"], ["display", "first\rsecond"]]
        builder = RolloutBuilder("sess-multiline")
        for args in commands:
            builder.command(stamp, args, 3, "failed")
        builder.write(self, "multiline")

        records, _, _, _, _ = self.read()
        self.assertEqual(len(records), 1)
        record = records[0]
        self.assertEqual([json.loads(command) for command in record.commands], commands)
        card = "\n".join(sd.render_card(record)).splitlines()
        for command in record.commands:
            self.assertIn(f"- {command}", card)
            self.assertIn(f"- {command}: exit 3", card)

    def test_command_list_with_a_lone_surrogate_renders_as_utf8(self):
        args = ["display", "synthetic \ud800"]
        RolloutBuilder("sess-surrogate").command(iso(INSIDE), args, 3, "failed").write(self, "surrogate")

        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        digest = sd.render_digest_md("2026-11-25", *WINDOW_TEXT, [outcome]).encode("utf-8")
        records = sd.render_records_jsonl([outcome]).encode("utf-8")
        display, = json.loads(records)["commands"]
        self.assertIn(display.encode("utf-8"), digest)
        self.assertEqual(json.loads(display), args)

    def test_malformed_list_exit_status_renders_generic_failure(self):
        stamp = iso(INSIDE)
        builder = RolloutBuilder("sess-malformed-exit")
        for code in ("unknown", "first\nsecond", "\ud800", None):
            builder.command(stamp, ["display"], code, "failed")
        builder.write(self, "malformed-exit")

        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        failures = ["display: failed"] * 4
        self.assertEqual(outcome.records[0].tool_failures, failures)
        digest = sd.render_digest_md("2026-11-25", *WINDOW_TEXT, [outcome]).encode("utf-8")
        self.assertEqual(digest.splitlines().count(b"- display: failed"), 4)
        saved = sd.render_records_jsonl([outcome]).encode("utf-8")
        self.assertEqual(json.loads(saved)["tool_failures"], failures)
        self.assertIn(b"- Codex command: failed x4 (sessions: sess-malformed-exit)", digest)

    def test_friction_summary_counts_failures_without_command_text(self):
        stamp = iso(INSIDE)
        builder = RolloutBuilder("sess-summary")
        builder.command(stamp, "display /fixture/input: detail", -3, "failed")
        builder.command(stamp, ["display", "/fixture/input: detail"], -3, "failed")
        builder.command(stamp, ["display", "/fixture/input: detail"], None, "failed")
        builder.command(stamp, "display /fixture/input: detail", "diagnostic: exit 7", "failed")
        builder.write(self, "summary")

        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        digest = sd.render_digest_md("2026-11-25", *WINDOW_TEXT, [outcome])
        summary, details = digest.split("### codex sess-summary", 1)
        self.assertIn("- Codex command: exit -3 x2 (sessions: sess-summary)", summary)
        self.assertIn("- Codex command: failed x2 (sessions: sess-summary)", summary)
        self.assertNotIn("exit 7", summary)
        self.assertNotIn("/fixture/input", summary)
        self.assertIn("display /fixture/input: detail: exit -3", details)
        self.assertIn("display '/fixture/input: detail': exit -3", details)
        self.assertIn("display /fixture/input: detail: exit diagnostic: exit 7", details)
        saved = json.loads(sd.render_records_jsonl([outcome]))
        self.assertEqual(tuple(saved), sd.RECORD_KEYS)
        self.assertEqual(sd.friction_signals([sd.SessionRecord(**saved)]),
                         [("Codex command", "failed", 4, ["sess-summary"])])


class CapsBoundaryTests(CodexFixtureCase):
    """The per-line ceiling and the head-and-tail caps at their boundaries."""

    def test_line_ceiling_boundary_65536_reads_65537_skips_and_counts(self):
        builder = RolloutBuilder("sess-capped")
        builder.raw_line(codex_line_of_exact_size("ok-line-marker", 65536))
        builder.raw_line(codex_line_of_exact_size("big-line-marker", 65537))
        builder.write(self, "capped")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(oversize, 1)
        chain = "".join(records[0].head_text + records[0].tail_text)
        self.assertIn("ok-line-marker", chain)
        self.assertNotIn("big-line-marker", chain)

    def test_oversize_line_reports_the_size_phrase_not_the_shape_phrase(self):
        builder = RolloutBuilder("sess-sized")
        builder.raw_line(codex_line_of_exact_size("big-line-marker", 65537))
        builder.write(self, "sized")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize), (1, 0, 0, 1))
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions listed, 1 records skipped on size")
        self.assertNotIn("unrecognized shape", outcome.line())
        self.assertEqual(outcome.as_coverage()["oversize"], 1)

    def test_oversize_line_then_shape_error_counts_both_skips(self):
        # A shape error later in the same rollout file keeps the session's
        # already-counted oversize lines: one skipped session, one skipped
        # oversize line, and the coverage line carries both phrases
        # (r2 testing F2).
        builder = RolloutBuilder("sess-mixed")
        builder.raw_line(codex_line_of_exact_size("big-line-marker", 65537))
        builder.raw_line("this is not json at all")
        builder.write(self, "mixed")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs), (0, 0))
        self.assertEqual((skipped, oversize), (1, 1))
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertIn("1 records skipped on size", outcome.line())
        self.assertIn("1 sessions skipped on unrecognized shape", outcome.line())

    def test_forty_five_messages_keep_first_twenty_and_last_twenty(self):
        builder = RolloutBuilder("sess-forty-five")
        for index in range(1, 46):
            builder.user_message(f"2026-11-25T08:{index:02d}:00Z", f"message-{index:02d}")
        builder.write(self, "forty-five")
        records, _, _, _, _ = self.read()
        record = records[0]
        self.assertEqual(record.head_text, [f"message-{index:02d}" for index in range(1, 21)])
        self.assertEqual(record.tail_text, [f"message-{index:02d}" for index in range(26, 46)])
        middle = [f"message-{index:02d}" for index in range(21, 26)]
        for marker in middle:
            self.assertNotIn(marker, record.head_text + record.tail_text)

    def test_message_of_2001_characters_keeps_2000(self):
        RolloutBuilder("sess-long").user_message(iso(INSIDE), "z" * 2001).write(self, "long")
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].head_text, ["z" * 2000])


class FailOpenTests(CodexFixtureCase):
    """Missing, changed, and non-JSON stores are coverage lines, exit 0."""

    def test_missing_folder_reports_store_missing_line_and_exit_zero(self):
        missing = self.tmp / "codex-absent"
        outcome = sd.read_store("codex", missing, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"codex: store missing at {missing}")
        rc, _, _ = run_main(self.digest_argv(codex_dir=missing))
        self.assertEqual(rc, 0)
        self.assertIn(f"codex: store missing at {missing}", self.digest_text())

    def test_unrecognized_shapes_counted_with_exit_zero(self):
        RolloutBuilder("sess-good").user_message(iso(INSIDE), "good fixture ask").write(self, "good")
        # A valid session_meta, then a line that is not JSON.
        RolloutBuilder("sess-badline").user_message(iso(INSIDE), "doomed fixture ask"
                                                      ).raw_line("this is not json at all").write(self, "badline")
        # A file whose first record is not session_meta.
        RolloutBuilder("sess-badfirst", with_meta=False,
                       ).user_message(iso(INSIDE), "also doomed fixture ask").write(self, "badfirst")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-good"])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 2)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(
            outcome.line(),
            "codex: 1 sessions listed, 2 sessions skipped on unrecognized shape",
        )
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertIn(
            "codex: 1 sessions listed, 2 sessions skipped on unrecognized shape",
            self.digest_text(),
        )

    def test_event_msg_with_non_dict_payload_skips_the_session(self):
        # Strictness alignment with the Claude adapter: a known event kind
        # whose payload is not an object is an unrecognized shape, never a
        # silent drop.
        RolloutBuilder("sess-good").user_message(iso(INSIDE), "good fixture ask").write(self, "good")
        builder = RolloutBuilder("sess-drift")
        builder.user_message(iso(INSIDE), "doomed fixture ask")
        builder.lines.append({
            "timestamp": iso(INSIDE), "type": "event_msg",
            "payload": "a plain string, not an object",
        })
        builder.write(self, "drift")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["sess-good"])
        self.assertEqual((child_runs, skipped, oversize), (0, 1, 0))

    def test_stray_directory_entry_counts_one_not_readable_and_other_stores_still_listed(self):
        # A directory where a rollout file is expected is an environmental
        # failure: one not-readable session, never the shape phrase.
        stray = self.sessions / "rollout-stray.jsonl"  # a directory, not a rollout file
        stray.mkdir()
        zcode_db = self.tmp / "zcode-fixture.sqlite"
        write_zcode_session(zcode_db, "zc-fix")
        claude_dir = self.tmp / "claude-fixture"
        write_claude_transcript(claude_dir, "proj-fix", "cc-fix")
        rc, _, _ = run_main(self.digest_argv(zcode_db=zcode_db, claude_dir=claude_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed",
                "codex: 1 sessions not readable",
                "claude-code: 1 sessions listed",
            ],
        )

    def test_regular_file_store_reports_store_unreadable_and_other_stores_still_listed(self):
        # The store path exists but is the wrong kind: a regular file at
        # --codex-dir is a store-unreadable coverage line, never a silent
        # empty window.
        plain = self.tmp / "codex-plain-file"
        plain.write_text("a file, not a sessions folder\n", encoding="utf-8")
        zcode_db = self.tmp / "zcode-fixture.sqlite"
        write_zcode_session(zcode_db, "zc-fix")
        claude_dir = self.tmp / "claude-fixture"
        write_claude_transcript(claude_dir, "proj-fix", "cc-fix")
        outcome = sd.read_store("codex", plain, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"codex: store unreadable at {plain}")
        self.assertEqual(outcome.as_coverage()["status"], "unreadable")
        rc, _, _ = run_main(self.digest_argv(codex_dir=plain, zcode_db=zcode_db, claude_dir=claude_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed",
                f"codex: store unreadable at {plain}",
                "claude-code: 1 sessions listed",
            ],
        )

    def test_dangling_symlink_entry_counts_one_not_readable_with_exit_zero(self):
        # An entry matching the rollout glob whose own stat fails (a
        # dangling symlink) is one not-readable session, exit 0, and the
        # other stores are still listed.
        day_folder = self.sessions / "2026" / "11" / "25"
        day_folder.mkdir(parents=True)
        os.symlink(self.tmp / "no-such-target.jsonl", day_folder / "rollout-dangling.jsonl")
        zcode_db = self.tmp / "zcode-fixture.sqlite"
        write_zcode_session(zcode_db, "zc-fix")
        claude_dir = self.tmp / "claude-fixture"
        write_claude_transcript(claude_dir, "proj-fix", "cc-fix")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize, not_readable),
                         (0, 0, 0, 0, 1))
        rc, _, _ = run_main(self.digest_argv(zcode_db=zcode_db, claude_dir=claude_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed",
                "codex: 1 sessions not readable",
                "claude-code: 1 sessions listed",
            ],
        )

    def test_oversize_lines_survive_an_environmental_failure(self):
        # The not-readable catch preserves the oversize box exactly as the
        # shape catch does: lines counted before the environmental failure
        # ends the entry still report on the size phrase. A real locked
        # entry cannot guarantee oversize lines were counted first, so the
        # failure point is simulated after one counted line.
        builder = RolloutBuilder("sess-env-oversize")
        builder.raw_line(codex_line_of_exact_size("big-line-marker", 65537))
        builder.write(self, "env-oversize")

        def lines_with_oversize_then_locked_entry(path, start, end, oversize_box):
            oversize_box[0] += 1
            raise PermissionError("simulated locked entry")

        with mock.patch.object(sd, "_codex_session_record", lines_with_oversize_then_locked_entry):
            outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
            records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped), (0, 0, 0))
        self.assertEqual((oversize, not_readable), (1, 1))
        self.assertIn("1 records skipped on size", outcome.line())
        self.assertIn("1 sessions not readable", outcome.line())
        self.assertNotIn("unrecognized shape", outcome.line())

    def test_message_item_without_a_content_list_skips_the_session(self):
        # A UserMessage item whose content is not a list is an
        # unrecognized shape: one skipped session, never a crash.
        builder = RolloutBuilder("sess-nocontent")
        builder.lines.append({"timestamp": iso(INSIDE), "type": "event_msg",
                              "payload": {"type": "item_completed",
                                          "item": {"type": "UserMessage"}}})
        builder.write(self, "nocontent")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")

    def test_content_item_without_text_skips_the_session(self):
        # A content piece carrying no text string is an unrecognized
        # shape: one skipped session, never a crash.
        builder = RolloutBuilder("sess-notextpiece")
        builder.lines.append({"timestamp": iso(INSIDE), "type": "event_msg",
                              "payload": {"type": "item_completed",
                                          "item": {"type": "UserMessage",
                                                   "content": [{"no_text": True}]}}})
        builder.write(self, "notextpiece")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")

    def test_rollout_record_that_is_not_an_object_skips_the_session(self):
        # A line that parses as JSON but is not an object is an
        # unrecognized shape: one skipped session, never a crash.
        RolloutBuilder("sess-nonobject").user_message(iso(INSIDE), "doomed fixture ask"
                                                      ).raw_line("[1, 2]").write(self, "nonobject")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")

    def test_session_meta_without_an_id_skips_the_session(self):
        # A session_meta payload without an id is an unrecognized shape:
        # one skipped session, never a crash.
        builder = RolloutBuilder("sess-noid")
        del builder.lines[0]["payload"]["id"]
        builder.write(self, "no-id")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")

    def test_item_completed_without_an_item_skips_the_session(self):
        # An item_completed event whose payload carries no item object is
        # an unrecognized shape: one skipped session, never a crash.
        builder = RolloutBuilder("sess-noitem")
        builder.lines.append({"timestamp": iso(INSIDE), "type": "event_msg",
                              "payload": {"type": "item_completed"}})
        builder.write(self, "noitem")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")

    def test_command_execution_without_a_command_skips_the_session(self):
        # A CommandExecution item carrying no command is an
        # unrecognized shape: one skipped session, never a crash.
        builder = RolloutBuilder("sess-nocmd")
        builder.lines.append({"timestamp": iso(INSIDE), "type": "event_msg",
                              "payload": {"type": "item_completed",
                                          "item": {"type": "CommandExecution"}}})
        builder.write(self, "nocmd")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")

    def test_malformed_commands_skip_their_sessions(self):
        for index, command in enumerate(("", [], ["display", 2], {"command": "display"})):
            name = f"malformed-command-{index}"
            RolloutBuilder(name).command(iso(INSIDE), command, 0, "completed").write(self, name)
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize, not_readable),
                         (0, 0, 4, 0, 0))

    def test_empty_rollout_file_skips_the_session(self):
        # A rollout file with no records at all has no session_meta: one
        # skipped session, never a crash.
        RolloutBuilder("sess-empty", with_meta=False).write(self, "empty")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "codex: 1 sessions skipped on unrecognized shape")


class CoverageNoteTests(CodexFixtureCase):
    """Notes ride the coverage line: the codex shape-skip note and the zcode degradation note."""

    def test_shape_skip_note_names_rollout_and_field(self):
        RolloutBuilder("sess-good").user_message(iso(INSIDE), "good fixture ask").write(self, "good")
        # A valid session_meta, then a line that is not JSON.
        RolloutBuilder("sess-badline").user_message(iso(INSIDE), "doomed fixture ask"
                                                    ).raw_line("this is not json at all").write(self, "badline")
        notes: list = []
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END, notes)
        self.assertEqual(len(notes), 1)
        self.assertIn("rollout-badline.jsonl", notes[0])
        self.assertIn("rollout line is not JSON", notes[0])
        line = outcome.line()
        self.assertIn(notes[0], line)
        # the note rides after the count phrase, never before it
        self.assertGreater(line.index(notes[0]),
                           line.index("1 sessions skipped on unrecognized shape"))
        self.assertEqual(outcome.skipped, 1)

    def test_notes_channel_empty_on_clean_store(self):
        RolloutBuilder("sess-alpha").user_message(iso(INSIDE), "first fixture ask").write(self, "alpha")
        RolloutBuilder("sess-beta").user_message(iso(INSIDE), "second fixture ask").write(self, "beta")
        notes: list = []
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END, notes)
        self.assertEqual(notes, [])
        self.assertIn("2 sessions listed", outcome.line())
        self.assertNotIn("not JSON", outcome.line())
        self.assertNotIn("skipped on unrecognized shape", outcome.line())

    def test_notes_none_default_keeps_line_bare(self):
        RolloutBuilder("sess-good").user_message(iso(INSIDE), "good fixture ask").write(self, "good")
        # The same shape-broken fixture as the note test above.
        RolloutBuilder("sess-badline").user_message(iso(INSIDE), "doomed fixture ask"
                                                    ).raw_line("this is not json at all").write(self, "badline")
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END)
        self.assertEqual(
            outcome.line(),
            "codex: 1 sessions listed, 1 sessions skipped on unrecognized shape",
        )

    def test_runner_digest_line_carries_the_note(self):
        RolloutBuilder("sess-good").user_message(iso(INSIDE), "good fixture ask").write(self, "good")
        # The same shape-broken fixture as the note test above.
        RolloutBuilder("sess-badline").user_message(iso(INSIDE), "doomed fixture ask"
                                                    ).raw_line("this is not json at all").write(self, "badline")
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertIn("rollout line is not JSON in rollout-badline.jsonl", self.digest_text())
        coverage = json.loads((self.tmp / "out" / "session-rem" / "2026-11-25T180000Z"
                               / "coverage.json").read_text(encoding="utf-8"))
        codex_entry = next(entry for entry in coverage if entry["agent"] == "codex")
        self.assertIn("rollout line is not JSON in rollout-badline.jsonl", codex_entry["line"])

    def test_multi_skip_notes_one_per_session_in_scan_order(self):
        # Store scan order sorts the rollout paths: badfirst sorts before
        # badline, so its note lands first.
        RolloutBuilder("sess-badline").user_message(iso(INSIDE), "doomed fixture ask"
                                                    ).raw_line("this is not json at all").write(self, "badline")
        RolloutBuilder("sess-badfirst", with_meta=False,
                       ).user_message(iso(INSIDE), "also doomed fixture ask").write(self, "badfirst")
        notes: list = []
        outcome = sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END, notes)
        self.assertEqual(len(notes), 2)
        self.assertIn("rollout-badfirst.jsonl", notes[0])
        self.assertIn("first record is not session_meta", notes[0])
        self.assertIn("rollout-badline.jsonl", notes[1])
        self.assertIn("rollout line is not JSON", notes[1])
        self.assertIn(notes[0], outcome.line())
        self.assertIn(notes[1], outcome.line())
        self.assertEqual(outcome.skipped, 2)

    def test_runner_keeps_zcode_degradation_note_on_the_line(self):
        zcode_db = self.tmp / "zc-degraded.sqlite"
        write_zcode_session(zcode_db, "zc-degraded")
        conn = sqlite3.connect(zcode_db)
        conn.execute("DROP TABLE tool_usage")  # a legacy store without the table
        conn.commit()
        conn.close()
        rc, _, _ = run_main(self.digest_argv(zcode_db=zcode_db))
        self.assertEqual(rc, 0)
        self.assertIn("tool_usage unavailable", self.digest_text())
        self.assertIn("failure evidence degraded", self.digest_text())

    def test_notes_stay_on_their_own_store_lines(self):
        # Both notes-armed stores produce notes in one runner run: each note
        # renders only on its own store's coverage line, so the per-store
        # freshness of the notes list in the runner loop is load-bearing; a
        # list shared across stores lands the zcode note on the codex line.
        zcode_db = self.tmp / "zc-degraded.sqlite"
        write_zcode_session(zcode_db, "zc-degraded")
        conn = sqlite3.connect(zcode_db)
        conn.execute("DROP TABLE tool_usage")  # a legacy store without the table
        conn.commit()
        conn.close()
        RolloutBuilder("sess-good").user_message(iso(INSIDE), "good ask").write(self, "good")
        RolloutBuilder("sess-bad").user_message(iso(INSIDE), "doomed ask"
                                                ).raw_line("this is not json at all").write(self, "bad")
        rc, _, _ = run_main(self.digest_argv(zcode_db=zcode_db))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed, tool_usage unavailable (no such table: tool_usage);"
                " failure evidence degraded",
                "codex: 1 sessions listed, 1 sessions skipped on unrecognized shape,"
                " rollout line is not JSON in rollout-bad.jsonl",
                f"claude-code: store missing at {self.tmp / 'claude-missing'}",
            ],
        )


class BoundedRetentionWitnessTests(CodexFixtureCase):
    """Tracemalloc peak witnesses for the bounded codex reader.

    Mirrors the ZCode giant-witness pattern: the digest run is in-process
    under tracemalloc and the traced peak itself is the discriminator,
    never the memory guard (python_guidelines 21). Between them the two
    runs pin both halves of the boundedness property the running-extremes
    fix landed: the chain trims while it accumulates, and the timestamp
    extremes stay two scalars however many records a session carries.
    """

    def test_giant_rollout_peaks_under_the_chain_bound(self):
        # The chain accumulation regression: a whole-session list of uncut
        # 48,000 character messages peaks at 96.6 MiB traced at this size,
        # while the fixed reader cuts on arrival and stays about 14x under
        # the bound. The exact cap_messages windows still
        # hold on the giant chain.
        write_witness_rollout(self, "giant", [rollout_meta_line("sess-giant")],
                              giant_event_line, GIANT_MESSAGES)
        tracemalloc.start()
        try:
            rc, _, _ = run_main(self.digest_argv())
            traced_peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(rc, 0)
        self.assertLess(traced_peak, GIANT_PEAK_BOUND)
        self.assertIn("codex: 1 sessions listed", self.digest_text())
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

    def test_many_record_rollout_peaks_under_the_moments_bound(self):
        # The O(1) moments regression: an unbounded moments list (the
        # pre-running-extremes shape) peaks at 5.5 MiB traced at 100,000
        # timestamp-only records, while the fixed running extremes keep
        # one scalar pair. The thin records carry no message text, so this
        # witness discriminates the moments shape alone.
        write_witness_rollout(self, "thin", [rollout_meta_line("sess-thin")],
                              thin_note_line, THIN_RECORDS)
        tracemalloc.start()
        try:
            rc, _, _ = run_main(self.digest_argv())
            traced_peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(rc, 0)
        self.assertLess(traced_peak, THIN_PEAK_BOUND)
        self.assertIn("codex: 1 sessions listed", self.digest_text())


class AdapterRegistryTests(CodexFixtureCase):
    """The digest command reads the Codex store through the adapter."""

    def test_digest_uses_the_codex_adapter_and_not_the_others(self):
        RolloutBuilder("sess-top").user_message(iso(INSIDE), "top fixture ask").write(self, "top")
        RolloutBuilder("sess-child", parent_thread_id="sess-top",
                       ).user_message(iso(INSIDE), "child fixture ask").write(self, "child")
        self.assertIs(sd.ADAPTERS["codex"], sd.read_codex)
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                f"zcode: store missing at {self.tmp / 'zcode-missing'}",
                "codex: 1 sessions listed, 1 child runs counted",
                # The Claude Code adapter is installed since Task 6; its
                # missing store now reports as a coverage line, never as
                # no-adapter.
                f"claude-code: store missing at {self.tmp / 'claude-missing'}",
            ],
        )
        self.assertIn("sess-top", self.digest_text())


if __name__ == "__main__":
    unittest.main()
