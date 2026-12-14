#!/usr/bin/env python3
"""Task 6 tests for the Claude Code adapter of the session digest reader.

Covers the mtime-first file filter and the any-record-in-window listing
rule, child runs counted and never listed (isSidechain records and the
subagents subfolder), asks, commands, tool failures, and the last
assistant text outcome, the per-line and head-and-tail caps at their
exact boundary values, the bounded-retention tracemalloc witnesses, the
fail-open arms, the adapter's installation in the digest registry, and
one digest run that assembles all three adapters into a single day
folder.

All fixtures are invented Claude Code-shaped transcript files built under
temporary directories; no real session text is used.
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
PROJECT_DIR = "/proj/demo"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def iso(moment):
    """A UTC moment in the Z-suffixed transcript timestamp form."""
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_text(moment):
    """The canonical UTC ISO string a record's start and end carry."""
    return sd.format_utc(moment)


def ms(moment):
    """A UTC moment as epoch milliseconds, the ZCode store's time unit."""
    return int((moment - EPOCH) // timedelta(milliseconds=1))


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


def claude_line_of_exact_size(session_id, marker, target_bytes):
    """A user-record transcript line whose UTF-8 form is exactly target bytes."""
    template = {
        "type": "user",
        "sessionId": session_id,
        "timestamp": iso(INSIDE),
        "cwd": PROJECT_DIR,
        "isSidechain": False,
        "message": {"role": "user", "content": marker},
    }
    base = json.dumps(template, separators=(",", ":"))
    pad = target_bytes - len(base.encode("utf-8"))
    assert pad >= 0, "marker longer than the target size"
    # Multibyte padding: a chars-measuring ceiling miscounts this line.
    padded = dict(template)
    padded["message"] = {"role": "user", "content": marker + "€" * (pad // 3) + "p" * (pad % 3)}
    data = json.dumps(padded, separators=(",", ":"), ensure_ascii=False)
    assert len(data.encode("utf-8")) == target_bytes
    return data


# The bounded-retention witness fixture sizes, mirroring the ZCode
# giant-witness pattern: two tracemalloc runs through the digest entry
# point, each asserting its traced peak, never relying on the memory
# guard as the discriminator (python_guidelines 21). The giant transcript
# (whole-session uncut messages) discriminates the chain accumulation
# regression; the thin transcript (very many timestamp-only records, no
# message text) discriminates the O(1) moments regression on its own.
# Measured at exactly these sizes with fixtures only: the fixed reader
# peaks at 3.7 MiB on the giant transcript and 0.3 MiB on the thin one,
# the chain-reverted reader peaks at 96.6 MiB traced, and the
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


def giant_transcript_line(index):
    """One giant transcript line: a user ask every fifth, assistant between."""
    moment = INSIDE + timedelta(seconds=index)
    text = giant_text(index)
    if index % 5 == 0:
        return json.dumps({
            "type": "user", "sessionId": "cc-giant", "timestamp": iso(moment),
            "cwd": PROJECT_DIR, "isSidechain": False,
            "message": {"role": "user", "content": text},
        }, separators=(",", ":"))
    return json.dumps({
        "type": "assistant", "sessionId": "cc-giant", "timestamp": iso(moment),
        "cwd": PROJECT_DIR, "isSidechain": False,
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }, separators=(",", ":"))


def thin_note_line(index):
    """One timestamp-only note line: a kind the adapter only timestamps."""
    stamp = f"2026-11-25T08:00:00.{index:06d}Z"
    return json.dumps({"timestamp": stamp, "type": "note"}, separators=(",", ":"))


def thin_ask_line():
    """The one user ask that names the thin transcript's session."""
    return json.dumps({
        "type": "user", "sessionId": "cc-thin", "timestamp": iso(INSIDE),
        "cwd": PROJECT_DIR, "isSidechain": False,
        "message": {"role": "user", "content": "thin fixture ask"},
    }, separators=(",", ":"))


def write_witness_transcript(case, name, first_lines, body_line, count):
    """Stream a witness transcript to disk, one rendered line at a time.

    The fixture is never held in memory as a whole: each body line is
    rendered, written, and dropped, so the traced window sees the reader
    alone (the ZCode giant-witness streaming discipline).
    """
    folder = case.store / "proj-giant"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for line in first_lines:
            handle.write(line + "\n")
        for index in range(1, count + 1):
            handle.write(body_line(index) + "\n")
    stamp = INSIDE.timestamp()
    os.utime(path, (stamp, stamp))
    return path


class TranscriptBuilder:
    """Collects the invented JSON lines of one transcript file and writes it."""

    def __init__(self, session_id, cwd=PROJECT_DIR, sidechain=False):
        self.session_id = session_id
        self.cwd = cwd
        self.sidechain = sidechain
        self.lines = []

    def _record(self, timestamp, message):
        return {
            "type": message["role"],
            "sessionId": self.session_id,
            "timestamp": timestamp,
            "cwd": self.cwd,
            "isSidechain": self.sidechain,
            "message": message,
        }

    def user_ask(self, timestamp, text):
        self.lines.append(self._record(timestamp, {"role": "user", "content": text}))
        return self

    def user_record_without_content(self, timestamp):
        self.lines.append(self._record(timestamp, {"role": "user"}))
        return self

    def tool_result(self, timestamp, tool_use_id, is_error, content):
        item = {"type": "tool_result", "tool_use_id": tool_use_id, "is_error": is_error}
        if content is not None:
            item["content"] = content
        self.lines.append(self._record(timestamp, {"role": "user", "content": [item]}))
        return self

    def user_content_items(self, timestamp, items):
        """A user record whose message.content is a list of content items."""
        self.lines.append(self._record(timestamp, {"role": "user", "content": items}))
        return self

    def assistant_text(self, timestamp, text):
        self.lines.append(self._record(
            timestamp, {"role": "assistant", "content": [{"type": "text", "text": text}]}))
        return self

    def assistant_thinking(self, timestamp, thought):
        self.lines.append(self._record(
            timestamp, {"role": "assistant", "content": [{"type": "thinking", "thinking": thought}]}))
        return self

    def bash_tool_use(self, timestamp, command, tool_use_id="toolu-1"):
        self.lines.append(self._record(timestamp, {"role": "assistant", "content": [
            {"type": "tool_use", "id": tool_use_id, "name": "Bash", "input": {"command": command}},
        ]}))
        return self

    def raw_line(self, text):
        """A pre-rendered line, written verbatim (for exact-size and bad lines)."""
        self.lines.append(text)
        return self

    def with_uuid(self, uuid):
        """Attach a record uuid to the last built line (copied history)."""
        self.lines[-1]["uuid"] = uuid
        return self

    def write(self, case, name, project="proj-demo", mtime=INSIDE, subagents=False):
        folder = case.store / project / ("subagents" if subagents else "")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{name}.jsonl"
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


# A minimal ZCode-shaped store for the three-store assembly run only.
ZCODE_SCHEMA = """
CREATE TABLE IF NOT EXISTS session (
    id TEXT PRIMARY KEY,
    parent_id TEXT,
    task_type TEXT,
    directory TEXT,
    title TEXT,
    time_created INTEGER,
    time_updated INTEGER,
    last_outcome TEXT
);
CREATE TABLE IF NOT EXISTS message (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    time_created INTEGER,
    data TEXT
);
CREATE TABLE IF NOT EXISTS part (
    id INTEGER PRIMARY KEY,
    message_id INTEGER,
    session_id TEXT,
    time_created INTEGER,
    sequence INTEGER,
    data TEXT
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


def add_zcode_session(store_path, sid, mid, pid, created, updated, ask_time, text):
    """One invented top-level ZCode session: one user message, one text part."""
    conn = sqlite3.connect(store_path)
    try:
        conn.executescript(ZCODE_SCHEMA)
        conn.execute(
            "INSERT INTO session (id, parent_id, task_type, directory, title,"
            " time_created, time_updated, last_outcome) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, None, "interactive", "/proj/zcode", "fixture title",
             ms(created), ms(updated), None),
        )
        conn.execute(
            "INSERT INTO message (id, session_id, time_created, data) VALUES (?, ?, ?, ?)",
            (mid, sid, ms(ask_time), json.dumps({"role": "user"}, separators=(",", ":"))),
        )
        conn.execute(
            "INSERT INTO part (id, message_id, session_id, time_created, sequence, data)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (pid, mid, sid, ms(ask_time), 1,
             json.dumps({"type": "text", "text": text}, separators=(",", ":"))),
        )
        conn.commit()
    finally:
        conn.close()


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


class ClaudeFixtureCase(unittest.TestCase):
    """A fresh temporary directory and a fresh projects folder per test."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="session-rem-t6-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # Pop the ambient GIT_DIR family so every main() run's git probes
        # cannot bind to an ambient repository; each popped name is restored
        # on teardown (r2 testing F1).
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)
        self.store = self.tmp / "claude-projects"
        self.store.mkdir()

    def read(self, path=None, start=WINDOW_START, end=WINDOW_END):
        return sd.read_claude_code(path if path is not None else self.store, start, end)

    def digest_argv(self, **flags):
        argv = [
            "digest",
            "--start", flags.pop("start", WINDOW_TEXT[0]),
            "--end", flags.pop("end", WINDOW_TEXT[1]),
            "--facts", str(self.tmp / "missing-facts.md"),
            "--out-root", str(flags.pop("out_root", self.tmp / "out")),
            "--zcode-db", str(flags.pop("zcode_db", self.tmp / "zcode-missing")),
            "--codex-dir", str(flags.pop("codex_dir", self.tmp / "codex-missing")),
            "--claude-dir", str(flags.pop("claude_dir", self.store)),
        ]
        return argv

    def digest_text(self):
        day = self.tmp / "out" / "session-rem" / "2026-11-25T180000Z"
        return (day / "digest.md").read_text(encoding="utf-8")


class WindowTests(ClaudeFixtureCase):
    """The mtime-first file filter and the any-record window rule."""

    def test_files_modified_since_start_read_and_listed_in_start_order(self):
        TranscriptBuilder("cc-late").user_ask("2026-11-25T09:00:00Z", "late fixture ask"
                                              ).write(self, "cc-late", project="proj-late")
        TranscriptBuilder("cc-early").user_ask("2026-11-25T08:00:00Z", "early fixture ask"
                                               ).assistant_text("2026-11-25T08:05:00Z", "early fixture reply"
                                                                ).write(self, "cc-early", project="proj-early")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-early", "cc-late"])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        # cwd on the records is the project directory of the common record.
        self.assertEqual(records[0].project_dir, PROJECT_DIR)
        self.assertEqual(records[0].start, utc_text(datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)))
        self.assertEqual(records[0].end, utc_text(datetime(2026, 11, 25, 8, 5, tzinfo=timezone.utc)))

    def test_file_modified_before_window_start_never_read(self):
        # The file carries in-window-looking content but an mtime before the
        # window start; skipped stays 0 because no line of it is ever parsed.
        builder = TranscriptBuilder("cc-old")
        builder.user_ask(iso(INSIDE), "ask inside an old file")
        builder.raw_line("this is not json at all")
        builder.write(self, "cc-old", mtime=BEFORE_WINDOW)
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)

    def test_file_modified_exactly_at_window_start_is_read(self):
        TranscriptBuilder("cc-touched").user_ask(iso(INSIDE), "ask in a file touched at the start"
                                                  ).write(self, "cc-touched", mtime=WINDOW_START)
        records, _, skipped, oversize, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-touched"])
        self.assertEqual(skipped, 0)

    def test_equal_start_sessions_return_in_session_id_order(self):
        TranscriptBuilder("cc-tie-two").user_ask(iso(INSIDE), "tie two fixture ask").write(self, "cc-tie-two")
        TranscriptBuilder("cc-tie-one").user_ask(iso(INSIDE), "tie one fixture ask").write(self, "cc-tie-one")
        records, _, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-tie-one", "cc-tie-two"])

    def test_session_listed_when_any_record_timestamp_inside_window(self):
        # First record before the window, a later record inside it: listed,
        # and the record's span carries the pre-window time.
        TranscriptBuilder("cc-spanning").user_ask("2026-11-23T20:00:00Z", "spanning fixture ask"
                                                  ).assistant_text(iso(INSIDE), "spanning fixture reply"
                                                                   ).write(self, "cc-spanning")
        # Every record before the start, but the file touched inside the
        # window: read, and not listed.
        TranscriptBuilder("cc-before").user_ask("2026-11-23T10:00:00Z", "before fixture ask"
                                                ).assistant_text("2026-11-23T11:00:00Z", "before fixture reply"
                                                                 ).write(self, "cc-before")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-spanning"])
        self.assertEqual(records[0].start, utc_text(datetime(2026, 11, 23, 20, 0, tzinfo=timezone.utc)))
        self.assertEqual(records[0].end, utc_text(INSIDE))
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)

    def test_session_listed_with_ancillary_records_without_usable_timestamps(self):
        ancillary_time = datetime(2026, 11, 23, 11, 0, tzinfo=timezone.utc)
        builder = TranscriptBuilder("cc-ancillary")
        builder.user_ask(iso(INSIDE), "fixture ask")
        builder.lines.extend([
            {"type": "other", "sessionId": "cc-ancillary"},
            {"type": "other", "sessionId": "cc-ancillary", "timestamp": "not-a-timestamp"},
            {"type": "other", "sessionId": "cc-ancillary", "timestamp": iso(ancillary_time)},
        ])
        builder.write(self, "cc-ancillary")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-ancillary"])
        self.assertEqual(records[0].start, utc_text(ancillary_time))
        self.assertEqual(records[0].end, utc_text(INSIDE))
        self.assertEqual((child_runs, skipped, oversize), (0, 0, 0))

    def test_usable_ancillary_timestamp_can_place_session_in_window(self):
        builder = TranscriptBuilder("cc-ancillary-window")
        builder.user_ask(iso(BEFORE_WINDOW), "fixture ask")
        builder.lines.append({
            "type": "other", "sessionId": "cc-ancillary-window", "timestamp": iso(INSIDE),
        })
        builder.write(self, "cc-ancillary-window")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-ancillary-window"])
        self.assertEqual(records[0].start, utc_text(BEFORE_WINDOW))
        self.assertEqual(records[0].end, utc_text(INSIDE))
        self.assertEqual((child_runs, skipped, oversize), (0, 0, 0))

    def test_ancillary_only_transcript_without_usable_timestamp_is_skipped(self):
        TranscriptBuilder("cc-no-time").raw_line(json.dumps({
            "type": "other", "sessionId": "cc-no-time", "cwd": PROJECT_DIR,
        })).raw_line(json.dumps({
            "type": "other", "sessionId": "cc-no-time", "timestamp": "not-a-timestamp",
        })).write(self, "cc-no-time")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual((child_runs, skipped, oversize), (0, 1, 0))

    def test_required_records_without_usable_timestamps_skip_sessions(self):
        user_missing = TranscriptBuilder("cc-user-missing")
        user_missing.user_ask(iso(INSIDE), "fixture ask")
        del user_missing.lines[0]["timestamp"]
        user_missing.write(self, "user-missing")
        assistant_malformed = TranscriptBuilder("cc-assistant-malformed")
        assistant_malformed.user_ask(iso(INSIDE), "fixture ask")
        assistant_malformed.assistant_text("not-a-timestamp", "fixture reply")
        assistant_malformed.write(self, "assistant-malformed")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual((child_runs, skipped, oversize), (0, 2, 0))

    def test_window_is_half_open_at_start_and_end(self):
        TranscriptBuilder("cc-at-start").user_ask(iso(WINDOW_START), "at-start fixture ask"
                                                  ).write(self, "cc-at-start")
        TranscriptBuilder("cc-at-end").user_ask(iso(WINDOW_END), "at-end fixture ask"
                                                ).write(self, "cc-at-end")
        records, _, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-at-start"])


class ExclusionTests(ClaudeFixtureCase):
    """Only top-level sessions are listed; child runs are counted."""

    def test_sidechain_transcript_and_subagents_file_counted_never_listed(self):
        TranscriptBuilder("cc-top").user_ask(iso(INSIDE), "top fixture ask").write(self, "cc-top")
        # A project-folder transcript whose records carry isSidechain true.
        side = TranscriptBuilder("cc-top", sidechain=True).user_ask(iso(INSIDE), "sidechain fixture ask")
        side.write(self, "cc-side")
        # A subagents subfolder file whose records carry isSidechain false:
        # the folder alone marks the child run.
        TranscriptBuilder("cc-top").user_ask(iso(INSIDE), "subagent fixture ask"
                                             ).write(self, "cc-sub", subagents=True)
        records, child_runs, skipped, oversize, not_readable = self.read()
        by_id = {record.session_id: record for record in records}
        self.assertEqual(set(by_id), {"cc-side", "cc-sub", "cc-top"})
        self.assertEqual(by_id["cc-side"].parent_id, "cc-top")
        self.assertEqual(by_id["cc-sub"].parent_id, "cc-top")
        self.assertEqual(child_runs, 2)
        self.assertEqual(skipped, 0)
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "claude-code: 1 sessions listed, 2 child runs counted")

    def test_child_runs_counted_only_when_their_session_is_in_window(self):
        TranscriptBuilder("cc-live-top").user_ask(iso(INSIDE), "live top fixture ask"
                                                  ).write(self, "cc-live-top")
        # A sidechain transcript read (mtime inside the window) whose records
        # all fall before the window start: never counted.
        TranscriptBuilder("cc-old-child", sidechain=True).user_ask("2026-11-23T10:00:00Z", "old child fixture ask"
                                                                     ).write(self, "cc-old-child")
        records, child_runs, _, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-live-top"])
        self.assertEqual(child_runs, 0)

    def test_child_oversize_record_is_skipped_without_losing_short_card(self):
        child = TranscriptBuilder("cc-parent", sidechain=True)
        oversized = {
            "type": "user", "sessionId": "cc-parent", "timestamp": iso(INSIDE),
            "cwd": PROJECT_DIR, "isSidechain": True,
            "message": {"role": "user", "content": "x" * (sd.RECORD_CEILING_BYTES + 100)},
        }
        child.raw_line(json.dumps(oversized, separators=(",", ":")))
        child.user_ask(iso(INSIDE + timedelta(seconds=1)), "kept child ask")
        child.assistant_text(iso(INSIDE + timedelta(seconds=2)), "kept child ending")
        child.write(self, "cc-child")
        records, child_runs, skipped, oversize, _ = self.read()
        record = next(item for item in records if item.session_id == "cc-child")
        self.assertEqual((child_runs, skipped, oversize), (1, 0, 1))
        self.assertEqual(record.parent_id, "cc-parent")
        self.assertEqual(record.asks, ["kept child ask"])


class ExtractionTests(ClaudeFixtureCase):
    """Asks, commands, tool failures, and the last assistant text."""

    def test_asks_commands_failures_and_last_assistant_text_from_records(self):
        builder = TranscriptBuilder("cc-flow")
        builder.user_ask("2026-11-25T08:01:00Z", "fixture ask one")
        builder.assistant_text("2026-11-25T08:02:00Z", "fixture reply one")
        builder.bash_tool_use("2026-11-25T08:03:00Z", "fixture command one", tool_use_id="toolu-one")
        builder.tool_result("2026-11-25T08:04:00Z", "toolu-one", is_error=True,
                            content="fixture error text")
        builder.tool_result("2026-11-25T08:05:00Z", "toolu-two", is_error=False,
                            content="fixture ok text")
        builder.assistant_thinking("2026-11-25T08:06:00Z", "fixture thought")
        builder.assistant_text("2026-11-25T08:07:00Z", "final fixture reply")
        builder.write(self, "cc-flow")
        records, _, _, _, _ = self.read()
        record = records[0]
        self.assertEqual(record.agent, "claude-code")
        self.assertEqual(record.session_id, "cc-flow")
        self.assertEqual(record.project_dir, PROJECT_DIR)
        self.assertIsNone(record.parent_id)
        self.assertEqual(record.asks, ["fixture ask one"])
        self.assertEqual(record.turn_count, 1)
        self.assertEqual(record.commands, ["fixture command one"])
        self.assertEqual(record.tool_failures, ["toolu-one: fixture error text"])
        self.assertEqual(record.last_outcome, "final fixture reply")
        self.assertEqual(
            record.head_text,
            ["fixture ask one", "fixture reply one", "final fixture reply"],
        )
        self.assertNotIn("fixture thought", record.head_text)
        self.assertEqual(record.tail_text, [])

    def test_tool_result_user_records_contribute_no_ask_or_turn(self):
        builder = TranscriptBuilder("cc-tools")
        builder.tool_result("2026-11-25T08:01:00Z", "toolu-one", is_error=False, content="fixture ok text")
        builder.assistant_text("2026-11-25T08:02:00Z", "fixture reply one")
        builder.tool_result("2026-11-25T08:03:00Z", "toolu-two", is_error=False, content="fixture ok text two")
        builder.write(self, "cc-tools")
        records, _, _, _, _ = self.read()
        record = records[0]
        self.assertEqual(record.asks, [])
        self.assertEqual(record.turn_count, 0)
        self.assertEqual(record.head_text, ["fixture reply one"])

    def test_session_without_assistant_text_has_no_outcome(self):
        TranscriptBuilder("cc-truncated").user_ask(iso(INSIDE), "truncated fixture ask"
                                                   ).write(self, "cc-truncated")
        records, _, _, _, _ = self.read()
        self.assertIsNone(records[0].last_outcome)

    def test_error_tool_result_without_content_renders_the_fallback(self):
        builder = TranscriptBuilder("cc-fallback")
        builder.user_ask("2026-11-25T08:01:00Z", "fixture ask one")
        builder.bash_tool_use("2026-11-25T08:02:00Z", "fixture command one", tool_use_id="toolu-one")
        builder.tool_result("2026-11-25T08:03:00Z", "toolu-one", is_error=True, content=None)
        builder.write(self, "cc-fallback")
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].tool_failures, ["toolu-one: error"])


class UserContentListTests(ClaudeFixtureCase):
    """User records whose message.content is a list of content items.

    Text items join into one ask (the ZCode adapter's join idiom); a
    text-only list whose text items all carry empty text lands the
    session on the shape-skip line, never silence; degenerate lists (an
    empty list, or a list of only unknown-typed items) keep today's
    silent listing.
    """

    def test_text_only_list_items_join_into_one_ask_with_a_turn(self):
        builder = TranscriptBuilder("cc-joined")
        builder.user_content_items("2026-11-25T08:01:00Z", [
            {"type": "text", "text": "fixture ask part one "},
            {"type": "text", "text": "fixture ask part two"},
        ])
        builder.assistant_text("2026-11-25T08:02:00Z", "fixture reply one")
        builder.write(self, "cc-joined")
        records, _, skipped, oversize, _ = self.read()
        record = records[0]
        self.assertEqual(record.asks, ["fixture ask part one fixture ask part two"])
        self.assertEqual(record.turn_count, 1)
        self.assertEqual(skipped, 0)
        self.assertIn("fixture ask part one fixture ask part two", record.head_text)

    def test_text_only_list_of_empty_texts_lands_on_the_shape_skip_line(self):
        builder = TranscriptBuilder("cc-empty-texts")
        builder.user_content_items(iso(INSIDE), [
            {"type": "text", "text": ""},
            {"type": "text", "text": ""},
        ])
        builder.write(self, "cc-empty-texts")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(records, [])
        self.assertEqual((child_runs, skipped, oversize), (0, 1, 0))
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(
            outcome.line(),
            "claude-code: 1 sessions skipped on unrecognized shape",
        )

    def test_empty_content_list_and_unknown_only_list_stay_silently_listed(self):
        empty_list = TranscriptBuilder("cc-empty-list")
        empty_list.user_content_items("2026-11-25T08:01:00Z", [])
        empty_list.assistant_text("2026-11-25T08:02:00Z", "empty list fixture reply")
        empty_list.write(self, "cc-empty-list")
        unknown_only = TranscriptBuilder("cc-unknown-only")
        unknown_only.user_content_items("2026-11-25T08:03:00Z", [
            {"type": "image", "source": {"type": "base64", "data": "fixture-bytes"}},
        ])
        unknown_only.assistant_text("2026-11-25T08:04:00Z", "unknown only fixture reply")
        unknown_only.write(self, "cc-unknown-only")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(
            [record.session_id for record in records],
            ["cc-empty-list", "cc-unknown-only"],
        )
        for record in records:
            self.assertEqual(record.asks, [])
            self.assertEqual(record.turn_count, 0)
        self.assertEqual((child_runs, skipped, oversize), (0, 0, 0))

    def test_mixed_text_and_tool_result_items_join_the_ask_and_collect_failures(self):
        builder = TranscriptBuilder("cc-mixed-items")
        builder.user_content_items("2026-11-25T08:01:00Z", [
            {"type": "text", "text": "mixed "},
            {"type": "text", "text": "fixture ask"},
            {"type": "tool_result", "tool_use_id": "toolu-x", "is_error": True,
             "content": "mixed fixture error"},
            {"type": "tool_result", "tool_use_id": "toolu-ok", "is_error": False,
             "content": "mixed fixture ok"},
        ])
        builder.assistant_text("2026-11-25T08:02:00Z", "mixed fixture reply")
        builder.write(self, "cc-mixed-items")
        records, _, skipped, oversize, _ = self.read()
        record = records[0]
        self.assertEqual(record.asks, ["mixed fixture ask"])
        self.assertEqual(record.turn_count, 1)
        self.assertEqual(record.tool_failures, ["toolu-x: mixed fixture error"])
        self.assertEqual(skipped, 0)

    def test_tool_result_items_beside_other_item_types_keep_todays_behavior(self):
        # Safety witness: tool_result items beside unknown-typed items keep
        # today's behavior: no ask, failures collected, unknown types
        # ignored, no crash.
        builder = TranscriptBuilder("cc-tools-beside")
        builder.user_content_items("2026-11-25T08:01:00Z", [
            {"type": "tool_result", "tool_use_id": "toolu-err", "is_error": True,
             "content": "witness fixture error"},
            {"type": "image", "source": {"type": "base64", "data": "fixture-bytes"}},
            {"type": "tool_result", "tool_use_id": "toolu-ok", "is_error": False,
             "content": "witness fixture ok"},
        ])
        builder.assistant_text("2026-11-25T08:02:00Z", "witness fixture reply")
        builder.write(self, "cc-tools-beside")
        records, child_runs, skipped, oversize, not_readable = self.read()
        record = records[0]
        self.assertEqual(record.session_id, "cc-tools-beside")
        self.assertEqual(record.asks, [])
        self.assertEqual(record.turn_count, 0)
        self.assertEqual(record.tool_failures, ["toolu-err: witness fixture error"])
        self.assertEqual((child_runs, skipped, oversize), (0, 0, 0))

    def test_empty_texts_beside_a_tool_result_keep_the_turn_without_an_ask(self):
        builder = TranscriptBuilder("cc-empty-texts-mixed")
        builder.user_content_items("2026-11-25T08:01:00Z", [
            {"type": "text", "text": ""},
            {"type": "tool_result", "tool_use_id": "t1", "is_error": False,
             "content": "empty texts mixed fixture ok"},
        ])
        builder.assistant_text("2026-11-25T08:02:00Z", "empty texts mixed fixture reply")
        builder.write(self, "cc-empty-texts-mixed")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((records[0].asks, records[0].turn_count, child_runs, skipped, oversize),
                         ([], 1, 0, 0, 0))

    def test_partially_empty_text_only_list_joins_the_non_empty_items(self):
        builder = TranscriptBuilder("cc-partial-empty")
        builder.user_content_items("2026-11-25T08:01:00Z", [
            {"type": "text", "text": ""},
            {"type": "text", "text": "partial fixture ask"},
        ])
        builder.assistant_text("2026-11-25T08:02:00Z", "partial fixture reply")
        builder.write(self, "cc-partial-empty")
        records, _, skipped, oversize, _ = self.read()
        self.assertEqual((records[0].asks, records[0].turn_count, skipped),
                         (["partial fixture ask"], 1, 0))


class CapsBoundaryTests(ClaudeFixtureCase):
    """The per-line ceiling and the head-and-tail caps at their boundaries."""

    def test_line_ceiling_boundary_65536_reads_65537_skips_and_counts(self):
        builder = TranscriptBuilder("cc-capped")
        builder.raw_line(claude_line_of_exact_size("cc-capped", "ok-line-marker", 65536))
        builder.raw_line(claude_line_of_exact_size("cc-capped", "big-line-marker", 65537))
        builder.write(self, "cc-capped")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(oversize, 1)
        chain = "".join(records[0].head_text + records[0].tail_text)
        self.assertIn("ok-line-marker", chain)
        self.assertNotIn("big-line-marker", chain)

    def test_oversize_line_reports_the_size_phrase_not_the_shape_phrase(self):
        builder = TranscriptBuilder("cc-sized")
        builder.user_ask(iso(INSIDE), "sized fixture ask")
        builder.raw_line(claude_line_of_exact_size("cc-sized", "big-line-marker", 65537))
        builder.write(self, "cc-sized")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize), (1, 0, 0, 1))
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "claude-code: 1 sessions listed, 1 records skipped on size")
        self.assertNotIn("unrecognized shape", outcome.line())
        self.assertEqual(outcome.as_coverage()["oversize"], 1)

    def test_oversize_line_then_shape_error_counts_both_skips(self):
        # A shape error later in the same transcript keeps the session's
        # already-counted oversize lines: one skipped session, one skipped
        # oversize line, and the coverage line carries both phrases
        # (r2 testing F2).
        builder = TranscriptBuilder("cc-mixed")
        builder.raw_line(claude_line_of_exact_size("cc-mixed", "big-line-marker", 65537))
        builder.raw_line("this is not json at all")
        builder.write(self, "cc-mixed")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs), (0, 0))
        self.assertEqual((skipped, oversize), (1, 1))
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertIn("1 records skipped on size", outcome.line())
        self.assertIn("1 sessions skipped on unrecognized shape", outcome.line())

    def test_forty_five_messages_keep_first_twenty_and_last_twenty(self):
        builder = TranscriptBuilder("cc-forty-five")
        for index in range(1, 46):
            builder.user_ask(f"2026-11-25T08:{index:02d}:00Z", f"message-{index:02d}")
        builder.write(self, "cc-forty-five")
        records, _, _, _, _ = self.read()
        record = records[0]
        self.assertEqual(record.head_text, [f"message-{index:02d}" for index in range(1, 21)])
        self.assertEqual(record.tail_text, [f"message-{index:02d}" for index in range(26, 46)])
        middle = [f"message-{index:02d}" for index in range(21, 26)]
        for marker in middle:
            self.assertNotIn(marker, record.head_text + record.tail_text)

    def test_message_of_2001_characters_keeps_2000(self):
        TranscriptBuilder("cc-long").user_ask(iso(INSIDE), "z" * 2001).write(self, "cc-long")
        records, _, _, _, _ = self.read()
        self.assertEqual(records[0].head_text, ["z" * 2000])


class FailOpenTests(ClaudeFixtureCase):
    """Missing, changed, and non-JSON stores are coverage lines, exit 0."""

    def test_missing_folder_reports_store_missing_line_and_exit_zero(self):
        missing = self.tmp / "claude-absent"
        outcome = sd.read_store("claude-code", missing, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"claude-code: store missing at {missing}")
        rc, _, _ = run_main(self.digest_argv(claude_dir=missing))
        self.assertEqual(rc, 0)
        self.assertIn(f"claude-code: store missing at {missing}", self.digest_text())

    def test_unrecognized_shapes_counted_with_exit_zero(self):
        TranscriptBuilder("cc-good").user_ask(iso(INSIDE), "good fixture ask").write(self, "cc-good")
        # A valid ask record, then a line that is not JSON.
        TranscriptBuilder("cc-badline").user_ask(iso(INSIDE), "doomed fixture ask"
                                                 ).raw_line("this is not json at all").write(self, "cc-badline")
        # A user record without message.content.
        TranscriptBuilder("cc-nocontent").user_ask(iso(INSIDE), "also doomed fixture ask"
                                                   ).user_record_without_content("2026-11-25T08:02:00Z"
                                                                                 ).write(self, "cc-nocontent")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-good"])
        self.assertEqual(child_runs, 0)
        self.assertEqual(skipped, 2)
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(
            outcome.line(),
            "claude-code: 1 sessions listed, 2 sessions skipped on unrecognized shape",
        )
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertIn(
            "claude-code: 1 sessions listed, 2 sessions skipped on unrecognized shape",
            self.digest_text(),
        )

    def test_assistant_record_with_non_list_content_skips_the_session(self):
        # A shape arm beyond the plan-named representatives: an assistant
        # record whose message.content is not a list skips its session.
        line = json.dumps({
            "type": "assistant", "sessionId": "cc-badassistant",
            "timestamp": "2026-11-25T08:01:00Z", "cwd": PROJECT_DIR, "isSidechain": False,
            "message": {"content": "a plain string"},
        }, separators=(",", ":"))
        TranscriptBuilder("cc-badassistant").raw_line(line).write(self, "cc-badassistant")
        records, _, skipped, oversize, _ = self.read()
        self.assertEqual(records, [])
        self.assertEqual(skipped, 1)

    def test_unreadable_transcript_counts_one_not_readable_and_other_stores_still_listed(self):
        # A permission-locked transcript is an environmental failure: one
        # not-readable session, never the shape phrase, never a crash.
        locked = TranscriptBuilder("cc-locked").user_ask(iso(INSIDE), "locked fixture ask"
                                                         ).write(self, "cc-locked")
        os.chmod(locked, 0o000)
        self.addCleanup(os.chmod, locked, 0o644)  # let the temp cleanup unlink it
        zcode_db = self.tmp / "zcode-fixture.sqlite"
        add_zcode_session(
            zcode_db, "zc-fix", 1, 1,
            datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 8, 5, tzinfo=timezone.utc),
            "zcode fixture ask",
        )
        codex_dir = self.tmp / "codex-fixture"
        write_codex_rollout(codex_dir, "cx-fix")
        rc, _, _ = run_main(self.digest_argv(zcode_db=zcode_db, codex_dir=codex_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed",
                "codex: 1 sessions listed",
                "claude-code: 1 sessions not readable",
            ],
        )

    def test_dangling_symlink_entry_counts_one_not_readable_and_other_stores_still_listed(self):
        # An entry matching the transcript glob whose own stat fails (a
        # dangling symlink) is one not-readable session, exit 0, and the
        # other stores are still listed (the codex pin's claude twin).
        folder = self.store / "proj-dangling"
        folder.mkdir()
        os.symlink(self.tmp / "no-such-target.jsonl", folder / "cc-dangling.jsonl")
        zcode_db = self.tmp / "zcode-fixture.sqlite"
        add_zcode_session(
            zcode_db, "zc-fix", 1, 1,
            datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 8, 5, tzinfo=timezone.utc),
            "zcode fixture ask",
        )
        codex_dir = self.tmp / "codex-fixture"
        write_codex_rollout(codex_dir, "cx-fix")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped, oversize, not_readable),
                         (0, 0, 0, 0, 1))
        rc, _, _ = run_main(self.digest_argv(zcode_db=zcode_db, codex_dir=codex_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed",
                "codex: 1 sessions listed",
                "claude-code: 1 sessions not readable",
            ],
        )

    def test_oversize_lines_survive_an_environmental_failure(self):
        # The not-readable catch preserves the oversize box exactly as the
        # shape catch does: lines counted before the environmental failure
        # ends the entry still report on the size phrase. A real locked
        # entry cannot guarantee oversize lines were counted first, so the
        # failure point is simulated after one counted line.
        builder = TranscriptBuilder("cc-env-oversize")
        builder.user_ask(iso(INSIDE), "environmental fixture ask")
        builder.raw_line(claude_line_of_exact_size("cc-env-oversize", "big-line-marker", 65537))
        builder.write(self, "cc-env-oversize")

        def lines_with_oversize_then_locked_entry(path, start, end, oversize_box):
            oversize_box[0] += 1
            raise PermissionError("simulated locked entry")

        with mock.patch.object(sd, "_claude_session_record", lines_with_oversize_then_locked_entry):
            outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                    WINDOW_START, WINDOW_END)
            records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, skipped), (0, 0, 0))
        self.assertEqual((oversize, not_readable), (1, 1))
        self.assertIn("1 records skipped on size", outcome.line())
        self.assertIn("1 sessions not readable", outcome.line())
        self.assertNotIn("unrecognized shape", outcome.line())

    def test_regular_file_store_reports_store_unreadable_and_other_stores_still_listed(self):
        # The store path exists but is the wrong kind: a plain
        # (non-directory) file at --claude-dir is a store-unreadable
        # coverage line, never a silent empty window (the codex twin's
        # claude counterpart; r2 testing F2).
        plain = self.tmp / "claude-plain-file"
        plain.write_text("a file, not a projects folder\n", encoding="utf-8")
        zcode_db = self.tmp / "zcode-fixture.sqlite"
        add_zcode_session(
            zcode_db, "zc-fix", 1, 1,
            datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 8, 30, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 8, 5, tzinfo=timezone.utc),
            "zcode fixture ask",
        )
        codex_dir = self.tmp / "codex-fixture"
        write_codex_rollout(codex_dir, "cx-fix")
        outcome = sd.read_store("claude-code", plain, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"claude-code: store unreadable at {plain}")
        self.assertEqual(outcome.as_coverage()["status"], "unreadable")
        rc, _, _ = run_main(self.digest_argv(claude_dir=plain, zcode_db=zcode_db, codex_dir=codex_dir))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                "zcode: 1 sessions listed",
                "codex: 1 sessions listed",
                f"claude-code: store unreadable at {plain}",
            ],
        )

    def test_transcript_record_that_is_not_an_object_skips_the_session(self):
        # A line that parses as JSON but is not an object is an
        # unrecognized shape: one skipped session, never a crash.
        TranscriptBuilder("cc-nonobject").user_ask(iso(INSIDE), "doomed fixture ask"
                                                   ).raw_line("[1, 2]").write(self, "cc-nonobject")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "claude-code: 1 sessions skipped on unrecognized shape")

    def test_user_text_item_without_text_skips_the_session(self):
        # A user record whose content list holds a text item with no text
        # string is an unrecognized shape: one skipped session, never a
        # crash.
        builder = TranscriptBuilder("cc-user-notext")
        builder.user_content_items(iso(INSIDE), [{"type": "text", "text": 42}])
        builder.write(self, "cc-user-notext")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "claude-code: 1 sessions skipped on unrecognized shape")

    def test_assistant_text_item_without_text_skips_the_session(self):
        # An assistant record whose content list holds a text item with no
        # text string is an unrecognized shape: one skipped session, never
        # a crash.
        line = json.dumps({
            "type": "assistant", "sessionId": "cc-assistant-notext",
            "timestamp": iso(INSIDE), "cwd": PROJECT_DIR, "isSidechain": False,
            "message": {"role": "assistant", "content": [{"type": "text"}]},
        }, separators=(",", ":"))
        TranscriptBuilder("cc-assistant-notext").raw_line(line).write(self, "cc-assistant-notext")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "claude-code: 1 sessions skipped on unrecognized shape")

    def test_bash_tool_use_without_a_command_skips_the_session(self):
        # A Bash tool_use item carrying no command string is an
        # unrecognized shape: one skipped session, never a crash.
        line = json.dumps({
            "type": "assistant", "sessionId": "cc-bash-nocmd",
            "timestamp": iso(INSIDE), "cwd": PROJECT_DIR, "isSidechain": False,
            "message": {"role": "assistant", "content": [{"type": "tool_use", "name": "Bash"}]},
        }, separators=(",", ":"))
        TranscriptBuilder("cc-bash-nocmd").raw_line(line).write(self, "cc-bash-nocmd")
        records, child_runs, skipped, oversize, not_readable = self.read()
        self.assertEqual((len(records), child_runs, oversize, not_readable), (0, 0, 0, 0))
        self.assertEqual(skipped, 1)
        outcome = sd.read_store("claude-code", self.store, sd.read_claude_code,
                                WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), "claude-code: 1 sessions skipped on unrecognized shape")


class BoundedRetentionWitnessTests(ClaudeFixtureCase):
    """Tracemalloc peak witnesses for the bounded Claude Code reader.

    Mirrors the ZCode giant-witness pattern: the digest run is in-process
    under tracemalloc and the traced peak itself is the discriminator,
    never the memory guard (python_guidelines 21). Between them the two
    runs pin both halves of the boundedness property the running-extremes
    fix landed: the chain trims while it accumulates, and the timestamp
    extremes stay two scalars however many records a transcript carries.
    """

    def test_giant_transcript_peaks_under_the_chain_bound(self):
        # The chain accumulation regression: a whole-session list of uncut
        # 48,000 character messages peaks at 96.6 MiB traced at this size,
        # while the fixed reader cuts on arrival and stays about 13x under
        # the bound. The exact cap_messages windows still
        # hold on the giant chain.
        write_witness_transcript(self, "cc-giant", [], giant_transcript_line,
                                 GIANT_MESSAGES)
        tracemalloc.start()
        try:
            rc, _, _ = run_main(self.digest_argv())
            traced_peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(rc, 0)
        self.assertLess(traced_peak, GIANT_PEAK_BOUND)
        self.assertIn("claude-code: 1 sessions listed", self.digest_text())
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

    def test_many_record_transcript_peaks_under_the_moments_bound(self):
        # The O(1) moments regression: an unbounded moments list (the
        # pre-running-extremes shape) peaks at 5.5 MiB traced at 100,000
        # timestamp-only records, while the fixed running extremes keep
        # one scalar pair. The thin records carry no message text, so this
        # witness discriminates the moments shape alone.
        write_witness_transcript(self, "cc-thin", [thin_ask_line()],
                                 thin_note_line, THIN_RECORDS)
        tracemalloc.start()
        try:
            rc, _, _ = run_main(self.digest_argv())
            traced_peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(rc, 0)
        self.assertLess(traced_peak, THIN_PEAK_BOUND)
        self.assertIn("claude-code: 1 sessions listed", self.digest_text())


class AdapterRegistryTests(ClaudeFixtureCase):
    """The digest command reads the Claude Code store through the adapter."""

    def test_digest_uses_the_claude_code_adapter_and_not_the_others(self):
        TranscriptBuilder("cc-top").user_ask(iso(INSIDE), "top fixture ask").write(self, "cc-top")
        TranscriptBuilder("cc-top", sidechain=True).user_ask(iso(INSIDE), "child fixture ask"
                                                               ).write(self, "cc-child")
        self.assertIs(sd.ADAPTERS["claude-code"], sd.read_claude_code)
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.digest_text()),
            [
                f"zcode: store missing at {self.tmp / 'zcode-missing'}",
                f"codex: store missing at {self.tmp / 'codex-missing'}",
                "claude-code: 1 sessions listed, 1 child runs counted",
            ],
        )
        self.assertIn("cc-top", self.digest_text())
        self.assertIn("cc-child", self.digest_text())


class ThreeStoreAssemblyTests(ClaudeFixtureCase):
    """One digest run assembles all three adapters into one day folder."""

    def test_digest_assembles_the_three_adapters_in_one_run(self):
        tmp = self.tmp
        # ZCode: one healthy session starting at 09:00.
        zcode_store = tmp / "zcode.sqlite"
        add_zcode_session(
            zcode_store, "zc-mid", 1, 1,
            datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 9, 30, tzinfo=timezone.utc),
            datetime(2026, 11, 25, 9, 5, tzinfo=timezone.utc),
            "zcode assembly fixture ask",
        )
        # Codex: the store path is missing -> a store-missing coverage line.
        codex_missing = tmp / "codex-missing"
        # Claude Code: two healthy sessions (08:00 and 10:00) around the
        # ZCode one, plus one transcript of unrecognized shape.
        claude_store = self.store
        TranscriptBuilder("cc-early").user_ask("2026-11-25T08:00:00Z", "early assembly ask"
                                               ).write(self, "cc-early", project="proj-early")
        TranscriptBuilder("cc-late").user_ask("2026-11-25T10:00:00Z", "late assembly ask"
                                              ).write(self, "cc-late", project="proj-late")
        TranscriptBuilder("cc-bad").user_ask(iso(INSIDE), "doomed assembly ask"
                                             ).raw_line("this is not json at all").write(self, "cc-bad")
        argv = [
            "digest",
            "--start", WINDOW_TEXT[0],
            "--end", WINDOW_TEXT[1],
            "--facts", str(tmp / "missing-facts.md"),
            "--out-root", str(tmp / "out"),
            "--zcode-db", str(zcode_store),
            "--codex-dir", str(codex_missing),
            "--claude-dir", str(claude_store),
        ]
        rc, _, _ = run_main(argv)
        self.assertEqual(rc, 0)
        day = tmp / "out" / "session-rem" / "2026-11-25T180000Z"
        for name in ("digest.md", "records.jsonl", "coverage.json"):
            self.assertTrue((day / name).is_file(), name)
        text = (day / "digest.md").read_text(encoding="utf-8")
        self.assertEqual(
            coverage_lines(text),
            [
                "zcode: 1 sessions listed",
                f"codex: store missing at {codex_missing}",
                "claude-code: 2 sessions listed, 1 sessions skipped on unrecognized shape",
            ],
        )
        # One start-time order across the agents: the Claude Code cards
        # bracket the ZCode card.
        early = text.index("### claude-code cc-early")
        mid = text.index("### zcode zc-mid")
        late = text.index("### claude-code cc-late")
        self.assertLess(early, mid)
        self.assertLess(mid, late)
        agents = [json.loads(line)["agent"]
                  for line in (day / "records.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(agents, ["claude-code", "zcode", "claude-code"])


class MergeTests(ClaudeFixtureCase):
    """Transcript files that share a session ID merge into one record; so
    do files whose records share record identity across session IDs."""

    SID = "cc-merged"

    def shared_history(self, failures=63, git_status=0):
        builder = TranscriptBuilder(self.SID)
        builder.user_ask("2026-11-25T08:00:00Z", "shared ask")
        for index in range(failures):
            builder.tool_result("2026-11-25T08:01:00Z", f"toolu-sh{index}", True, f"shared boom {index}")
        for _ in range(git_status):
            builder.bash_tool_use("2026-11-25T08:02:00Z", "git status")
        return builder

    def trio(self):
        extras = {"a": (12, "09:00:00", "ending a"), "b": (10, "10:00:00", "ending b"),
                  "c": (10, "11:00:00", "ending c")}
        for name, (count, stamp, text) in extras.items():
            builder = self.shared_history()
            for index in range(count):
                builder.tool_result("2026-11-25T08:30:00Z", f"toolu-{name}{index}", True, f"own boom {name}{index}")
            builder.assistant_text(f"2026-11-25T{stamp}Z", text)
            builder.write(self, f"file-{name}")

    def test_three_files_with_one_session_id_list_one_record(self):
        self.trio()
        records, _, skipped, _, _ = self.read()
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped, 0)
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        text = self.digest_text()
        self.assertIn("## Sessions (1 listed)", text)
        self.assertEqual(text.count(f"- 2026-11-25T08:00:00+00:00 claude-code {self.SID}"), 1)

    def test_shared_failures_count_once(self):
        self.trio()
        record = self.read()[0][0]
        self.assertEqual(len(record.tool_failures), 95)
        self.assertEqual(len(set(record.tool_failures)), 95)
        signals = sd.friction_signals([record])
        self.assertEqual(sum(count for _, _, count, _ in signals), 95)

    def test_similar_independent_failures_stay_separate(self):
        builder = TranscriptBuilder(self.SID)
        builder.user_ask("2026-11-25T08:00:00Z", "ask")
        builder.tool_result("2026-11-25T08:01:00Z", "toolu-1", True, "same error")
        builder.tool_result("2026-11-25T08:02:00Z", "toolu-2", True, "same error")
        builder.write(self, "file-one")
        self.shared_history(failures=0).write(self, "file-two")
        record = self.read()[0][0]
        self.assertEqual(record.tool_failures, ["toolu-1: same error", "toolu-2: same error"])

    def test_repeated_commands_and_endings_kept(self):
        for name, extra, stamp, text in (("a", 0, "09:00:00", "end a"), ("b", 0, "10:00:00", "end b"),
                                         ("c", 1, "11:00:00", "end c")):
            builder = self.shared_history(failures=0, git_status=2)
            for _ in range(extra):
                builder.bash_tool_use("2026-11-25T08:03:00Z", "git status")
            builder.assistant_text(f"2026-11-25T{stamp}Z", text)
            builder.write(self, f"file-{name}")
        record = self.read()[0][0]
        self.assertEqual(record.commands, ["git status"] * 3)
        self.assertEqual(record.last_outcome, "end c")
        self.assertEqual(record.end, "2026-11-25T11:00:00+00:00")
        self.assertEqual(record.earlier_endings,
                         ["2026-11-25T09:00:00+00:00: end a", "2026-11-25T10:00:00+00:00: end b"])
        card = "\n".join(sd.render_card(record))
        self.assertIn("earlier endings:\n- 2026-11-25T09:00:00+00:00: end a", card)

    def test_fork_takes_larger_per_file_count_not_sum(self):
        for name in ("a", "b"):
            builder = self.shared_history(failures=0, git_status=1)
            builder.bash_tool_use("2026-11-25T08:03:00Z", "git status")
            builder.write(self, f"file-{name}")
        self.assertEqual(self.read()[0][0].commands, ["git status"] * 2)

    def test_equal_starts_walk_in_path_order_and_latest_end_ties_to_later_path(self):
        first = self.shared_history(failures=0)
        first.assistant_text("2026-11-25T09:00:00Z", "from a")
        first.bash_tool_use("2026-11-25T08:05:00Z", "cmd-a")
        first.write(self, "file-a")
        second = self.shared_history(failures=0)
        second.assistant_text("2026-11-25T09:00:00Z", "from b")
        second.bash_tool_use("2026-11-25T08:05:00Z", "cmd-b")
        second.write(self, "file-b")
        record = self.read()[0][0]
        self.assertEqual(record.commands, ["cmd-a", "cmd-b"])
        self.assertEqual(record.last_outcome, "from b")
        self.assertEqual(record.earlier_endings, ["2026-11-25T09:00:00+00:00: from a"])

    def test_scalar_and_text_fields_follow_the_merge_rules(self):
        early = TranscriptBuilder(self.SID, cwd="")
        early.user_ask("2026-11-25T08:00:00Z", "early ask").assistant_text("2026-11-25T08:10:00Z", "early end")
        early.write(self, "file-early")
        late = TranscriptBuilder(self.SID, cwd="/proj/late")
        late.user_ask("2026-11-25T08:00:00Z", "early ask").user_ask("2026-11-25T08:20:00Z", "late ask")
        late.user_ask("2026-11-25T08:30:00Z", "later ask").assistant_text("2026-11-25T09:00:00Z", "late end")
        late.write(self, "file-late")
        record = self.read()[0][0]
        self.assertEqual(record.project_dir, "/proj/late")
        self.assertEqual(record.turn_count, 3)
        self.assertEqual(record.asks, ["early ask", "late ask", "later ask"])
        self.assertIn("early end", record.head_text)
        self.assertNotIn("late end", record.head_text)
        self.assertEqual(record.earlier_endings, ["2026-11-25T08:10:00+00:00: early end"])

    def test_same_end_and_outcome_give_no_earlier_ending(self):
        for name in ("a", "b"):
            self.shared_history(failures=0).assistant_text("2026-11-25T09:00:00Z", "same").write(self, f"file-{name}")
        self.assertEqual(self.read()[0][0].earlier_endings, [])

    def test_one_file_session_is_unchanged(self):
        TranscriptBuilder("cc-solo").user_ask(iso(INSIDE), "solo ask").assistant_text(
            "2026-11-25T08:05:00Z", "solo reply").write(self, "cc-solo")
        record = self.read()[0][0]
        self.assertEqual(record.earlier_endings, [])
        self.assertEqual(list(record.to_json_dict()), list(sd.RECORD_KEYS))
        self.assertNotIn("earlier endings", "\n".join(sd.render_card(record)))

    def test_saved_records_stay_readable_by_distill(self):
        self.trio()
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        day = self.tmp / "out" / "session-rem" / "2026-11-25T180000Z"
        line = json.loads((day / "records.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(len(line["earlier_endings"]), 2)
        self.assertEqual(list(line)[:len(sd.RECORD_KEYS)], list(sd.RECORD_KEYS))
        read = sd._read_day_records(day)
        self.assertEqual([item["session_id"] for item in read], [self.SID])

    def test_codex_and_zcode_records_carry_no_earlier_endings_key(self):
        self.assertNotIn("earlier_endings", sd.SessionRecord(agent="codex", session_id="x").to_json_dict())
        self.assertNotIn("earlier_endings", sd.SessionRecord(agent="zcode", session_id="y").to_json_dict())

    def linked_pair(self):
        """The witnessed shape: two files with different first-record
        session IDs whose copied history shares record uuids and one
        failing tool_use_id; the copy carries the shared records under its
        own session ID and ends later than the original."""
        original = TranscriptBuilder("cc-orig")
        original.user_ask("2026-11-25T06:00:00Z", "original early ask").with_uuid("uuid-0")
        original.user_ask("2026-11-25T07:30:00Z", "shared ask").with_uuid("uuid-1")
        original.bash_tool_use("2026-11-25T07:40:00Z", "git status", tool_use_id="toolu-shared")
        original.tool_result("2026-11-25T07:45:00Z", "toolu-shared", True, "shared boom").with_uuid("uuid-2")
        original.assistant_text("2026-11-25T08:00:00Z", "original ending").with_uuid("uuid-3")
        original.write(self, "file-original")
        copy = TranscriptBuilder("cc-copy")
        copy.user_ask("2026-11-25T07:30:00Z", "shared ask").with_uuid("uuid-1")
        copy.bash_tool_use("2026-11-25T07:40:00Z", "git status", tool_use_id="toolu-shared")
        copy.tool_result("2026-11-25T07:45:00Z", "toolu-shared", True, "shared boom").with_uuid("uuid-2")
        copy.assistant_text("2026-11-25T09:00:00Z", "copy ending").with_uuid("uuid-4")
        copy.write(self, "file-copy")

    def test_files_sharing_record_identity_merge_across_session_ids(self):
        self.linked_pair()
        records, _, skipped, _, _ = self.read()
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped, 0)
        record = records[0]
        self.assertEqual(record.session_id, "cc-orig")  # earliest-start file's
        self.assertEqual(record.tool_failures, ["toolu-shared: shared boom"])
        signals = sd.friction_signals([record])
        self.assertEqual(sum(count for _, _, count, _ in signals), 1)
        self.assertEqual(record.last_outcome, "copy ending")
        self.assertEqual(record.end, "2026-11-25T09:00:00+00:00")
        self.assertEqual(record.earlier_endings,
                         ["2026-11-25T08:00:00+00:00: original ending"])
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        text = self.digest_text()
        self.assertIn("## Sessions (1 listed)", text)
        self.assertNotIn("uuid-1", text)
        day = self.tmp / "out" / "session-rem" / "2026-11-25T180000Z"
        saved = json.loads((day / "records.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertNotIn("record_identity", saved)
        self.assertNotIn("uuid-1", json.dumps(saved))

    def test_child_names_later_merged_parent_id_and_renders_under_it(self):
        self.linked_pair()
        TranscriptBuilder("cc-continued", sidechain=True).user_ask(
            iso(INSIDE), "continued worker ask").write(self, "child-of-continued")
        records, _, _, _, _ = self.read()
        parent = next(item for item in records if item.parent_id is None)
        child = next(item for item in records if item.parent_id is not None)
        self.assertEqual(parent.source_session_ids, {"cc-orig", "cc-copy"})
        self.assertEqual(child.parent_id, "cc-continued")
        rc, _, _ = run_main(self.digest_argv())
        self.assertEqual(rc, 0)
        text = self.digest_text()
        self.assertLess(text.index("### claude-code cc-orig"), text.index("### claude-code child-of-continued"))

    def test_identity_link_is_transitive_across_three_files(self):
        first = TranscriptBuilder("cc-link-a")
        first.user_ask("2026-11-25T07:00:00Z", "a ask").with_uuid("uuid-m1")
        first.assistant_text("2026-11-25T08:00:00Z", "ending a")
        first.write(self, "file-a")
        bridge = TranscriptBuilder("cc-link-b")
        bridge.user_ask("2026-11-25T07:30:00Z", "bridge ask").with_uuid("uuid-m1")
        bridge.assistant_text("2026-11-25T08:30:00Z", "ending b").with_uuid("uuid-m2")
        bridge.write(self, "file-b")
        third = TranscriptBuilder("cc-link-c")
        third.user_ask("2026-11-25T09:00:00Z", "c ask").with_uuid("uuid-m2")
        third.assistant_text("2026-11-25T09:30:00Z", "ending c")
        third.write(self, "file-c")
        records, _, skipped, _, _ = self.read()
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped, 0)
        self.assertEqual(records[0].session_id, "cc-link-a")

    def test_disjoint_identity_keeps_two_sessions(self):
        one = TranscriptBuilder("cc-one")
        one.user_ask("2026-11-25T08:00:00Z", "one ask").with_uuid("uuid-p1")
        one.tool_result("2026-11-25T08:10:00Z", "toolu-one", True, "boom one").with_uuid("uuid-p2")
        one.assistant_text("2026-11-25T08:30:00Z", "ending one").with_uuid("uuid-p3")
        one.write(self, "file-one")
        two = TranscriptBuilder("cc-two")
        two.user_ask("2026-11-25T08:00:00Z", "two ask").with_uuid("uuid-q1")
        two.tool_result("2026-11-25T08:10:00Z", "toolu-two", True, "boom two").with_uuid("uuid-q2")
        two.assistant_text("2026-11-25T08:30:00Z", "ending two").with_uuid("uuid-q3")
        two.write(self, "file-two")
        records, _, skipped, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-one", "cc-two"])
        self.assertEqual(skipped, 0)

    def test_identity_free_files_keep_todays_merge_behavior_and_bytes(self):
        early = TranscriptBuilder("cc-noid")
        early.user_ask("2026-11-25T08:00:00Z", "early ask"
                       ).assistant_text("2026-11-25T08:10:00Z", "early end")
        early.write(self, "file-noid-early")
        late = TranscriptBuilder("cc-noid")
        late.user_ask("2026-11-25T08:20:00Z", "late ask"
                      ).assistant_text("2026-11-25T09:00:00Z", "late end")
        late.write(self, "file-noid-late")
        solo = TranscriptBuilder("cc-noid-solo")
        solo.user_ask("2026-11-25T08:00:00Z", "solo ask")
        solo.write(self, "file-noid-solo")
        records, _, skipped, _, _ = self.read()
        self.assertEqual(skipped, 0)
        self.assertEqual([record.session_id for record in records], ["cc-noid", "cc-noid-solo"])
        self.assertEqual(records[0].to_json_dict(), {
            "agent": "claude-code",
            "session_id": "cc-noid",
            "parent_id": None,
            "project_dir": PROJECT_DIR,
            "start": "2026-11-25T08:00:00+00:00",
            "end": "2026-11-25T09:00:00+00:00",
            "asks": ["early ask", "late ask"],
            "last_outcome": "late end",
            "tool_failures": [],
            "turn_count": 1,
            "commands": [],
            "head_text": ["early ask", "early end"],
            "tail_text": [],
            "earlier_endings": ["2026-11-25T08:10:00+00:00: early end"],
        })
        self.assertEqual(list(records[1].to_json_dict()), list(sd.RECORD_KEYS))

    def test_merged_record_json_carries_no_identity_key(self):
        self.linked_pair()
        solo = TranscriptBuilder("cc-solo-ident")
        solo.user_ask(iso(INSIDE), "solo ask").with_uuid("uuid-s1")
        solo.write(self, "cc-solo-ident")
        records, _, _, _, _ = self.read()
        merged_data = records[0].to_json_dict()
        self.assertEqual(list(merged_data)[:len(sd.RECORD_KEYS)], list(sd.RECORD_KEYS))
        self.assertEqual(set(merged_data), set(sd.RECORD_KEYS) | {"earlier_endings"})
        self.assertEqual(set(records[1].to_json_dict()), set(sd.RECORD_KEYS))

    def test_same_session_id_files_sharing_identity_stay_one_record(self):
        first = TranscriptBuilder("cc-same")
        first.user_ask("2026-11-25T08:00:00Z", "first ask").with_uuid("uuid-same-1")
        first.assistant_text("2026-11-25T08:10:00Z", "first end")
        first.write(self, "file-same-a")
        second = TranscriptBuilder("cc-same")
        second.user_ask("2026-11-25T08:20:00Z", "second ask").with_uuid("uuid-same-1")
        second.assistant_text("2026-11-25T09:00:00Z", "second end")
        second.write(self, "file-same-b")
        records, _, skipped, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-same"])
        self.assertEqual(skipped, 0)

    def test_shared_tool_call_id_alone_links_two_session_ids(self):
        one = TranscriptBuilder("cc-tool-one")
        one.user_ask("2026-11-25T08:00:00Z", "one ask")
        one.tool_result("2026-11-25T08:10:00Z", "toolu-only", True, "boom")
        one.assistant_text("2026-11-25T08:30:00Z", "end one")
        one.write(self, "file-tool-a")
        two = TranscriptBuilder("cc-tool-two")
        two.tool_result("2026-11-25T08:10:00Z", "toolu-only", True, "boom")
        two.assistant_text("2026-11-25T08:40:00Z", "end two")
        two.write(self, "file-tool-b")
        records, _, skipped, _, _ = self.read()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].tool_failures, ["toolu-only: boom"])
        self.assertEqual(skipped, 0)

    def test_shared_uuid_on_out_of_window_records_still_links(self):
        original = TranscriptBuilder("cc-old-orig")
        original.user_ask("2026-11-23T10:00:00Z", "old shared ask").with_uuid("uuid-old-shared")
        original.user_ask("2026-11-25T08:00:00Z", "original new ask")
        original.assistant_text("2026-11-25T08:30:00Z", "orig end")
        original.write(self, "file-old-orig")
        copy = TranscriptBuilder("cc-old-copy")
        copy.user_ask("2026-11-23T10:01:00Z", "old shared ask").with_uuid("uuid-old-shared")
        copy.user_ask("2026-11-25T09:00:00Z", "copy new ask")
        copy.assistant_text("2026-11-25T09:30:00Z", "copy end")
        copy.write(self, "file-old-copy")
        records, _, skipped, _, _ = self.read()
        self.assertEqual(skipped, 0)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].session_id, "cc-old-orig")

    def test_error_result_without_tool_use_id_keeps_failure_text(self):
        builder = TranscriptBuilder("cc-noid-tool")
        builder.user_content_items(iso(INSIDE), [{"type": "tool_result", "is_error": True}])
        builder.assistant_text("2026-11-25T08:30:00Z", "end")
        builder.write(self, "file-noid-tool")
        records, _, skipped, _, _ = self.read()
        self.assertEqual(skipped, 0)
        self.assertEqual(records[0].tool_failures, ["None: error"])

    def test_cross_project_shared_identity_links(self):
        one = TranscriptBuilder("cc-proj-one")
        one.user_ask("2026-11-25T08:00:00Z", "one ask").with_uuid("uuid-cross-1")
        one.write(self, "file-cross-one", project="proj-a")
        two = TranscriptBuilder("cc-proj-two")
        two.user_ask("2026-11-25T08:10:00Z", "two ask").with_uuid("uuid-cross-1")
        two.write(self, "file-cross-two", project="proj-b")
        records, _, skipped, _, _ = self.read()
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped, 0)

    def test_oversize_lines_contribute_no_identity(self):
        oversized = {"type": "user", "sessionId": "cc-big", "timestamp": "2026-11-25T08:00:00Z",
                     "uuid": "uuid-over", "message": {"role": "user", "content": "x" * 100000}}
        one = TranscriptBuilder("cc-big-one")
        one.raw_line(json.dumps(oversized))
        one.user_ask(iso(INSIDE), "ask one").with_uuid("uuid-small-one")
        one.write(self, "file-big-one")
        two = TranscriptBuilder("cc-big-two")
        two.raw_line(json.dumps(oversized))
        two.user_ask(iso(INSIDE), "ask two").with_uuid("uuid-small-two")
        two.write(self, "file-big-two")
        records, _, skipped, oversize, _ = self.read()
        self.assertEqual(len(records), 2)
        self.assertEqual(oversize, 2)

    def test_blank_identity_values_never_link(self):
        one = TranscriptBuilder("cc-blank-one")
        one.user_ask("2026-11-25T08:00:00Z", "one ask").with_uuid("")
        one.user_content_items("2026-11-25T08:10:00Z", [{"type": "tool_result", "tool_use_id": "", "is_error": True}])
        one.write(self, "file-blank-one")
        two = TranscriptBuilder("cc-blank-two")
        two.user_ask("2026-11-25T08:00:00Z", "two ask").with_uuid("")
        two.user_content_items("2026-11-25T08:10:00Z", [{"type": "tool_result", "tool_use_id": "", "is_error": True}])
        two.write(self, "file-blank-two")
        records, _, skipped, _, _ = self.read()
        self.assertEqual([record.session_id for record in records], ["cc-blank-one", "cc-blank-two"])
        self.assertEqual(skipped, 0)


if __name__ == "__main__":
    unittest.main()
