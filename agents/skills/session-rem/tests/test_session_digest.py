#!/usr/bin/env python3
"""Task 3 tests for the session digest reader core (session-rem skill).

Covers the two commands and the exit contract, the day folder and its
replace semantics, the roster and card rendering under the head-and-tail
caps, coverage honesty including the no-adapter arm, the common session
record keys, the store and output-root location order, and the tracked-tree
output-root refusal.

All fixtures are invented and built under temporary directories; no real
session text is used. The refusal fixtures run real git with the host git
config disabled.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import sqlite3
import tempfile
import unittest
from argparse import Namespace
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import session_digest as sd


def run_main(argv):
    """Run main() with captured streams; an argparse SystemExit becomes a code."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = sd.main(list(argv))
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 1
    return rc, out.getvalue(), err.getvalue()


def utc_moment(*args):
    return datetime(*args, tzinfo=timezone.utc)


WINDOW_START = utc_moment(2026, 11, 24, 0, 0)
WINDOW_END = utc_moment(2026, 11, 25, 18, 0)
WINDOW_TEXT = ("2026-11-24T00:00:00Z", "2026-11-25T18:00:00Z")


def make_record(agent, session_id, start, **overrides):
    """A common session record with invented single-line content."""
    fields = dict(
        parent_id=None,
        project_dir="/proj/demo",
        end=start,
        asks=[],
        last_outcome=None,
        tool_failures=[],
        turn_count=0,
        commands=[],
        head_text=[],
        tail_text=[],
    )
    fields.update(overrides)
    return sd.SessionRecord(agent=agent, session_id=session_id, start=start, **fields)


def make_outcome(agent, records=(), child_runs=0, skipped=0, missing=False, no_adapter=False,
                 not_readable=0, path=None):
    """A store outcome as an adapter would have produced it."""
    return sd.StoreOutcome(
        agent=agent,
        path=path if path is not None else Path("/nonexistent") / agent,
        records=list(records),
        listed=len(records),
        child_runs=child_runs,
        skipped=skipped,
        not_readable=not_readable,
        missing=missing,
        no_adapter=no_adapter,
    )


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


class TempDirCase(unittest.TestCase):
    """A fresh temporary directory per test, outside any repository."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="session-rem-t3-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # Pop the ambient GIT_DIR family so every main() run's git probes
        # cannot bind to an ambient repository; each popped name is restored
        # on teardown (r2 testing F1).
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)

    def out_root(self):
        return self.tmp / "out"

    def base_argv(self, **flags):
        argv = [
            "digest",
            "--start", flags.pop("start", WINDOW_TEXT[0]),
            "--end", flags.pop("end", WINDOW_TEXT[1]),
            "--facts", str(flags.pop("facts", self.tmp / "missing-facts.md")),
            "--out-root", str(flags.pop("out_root", self.out_root())),
            "--zcode-db", str(flags.pop("zcode_db", self.tmp / "zcode.sqlite")),
            "--codex-dir", str(flags.pop("codex_dir", self.tmp / "codex")),
            "--claude-dir", str(flags.pop("claude_dir", self.tmp / "claude")),
        ]
        for name, value in flags.items():
            argv += ["--" + name.replace("_", "-"), str(value)]
        return argv

    def run_to_files(self, outcomes, out_root=None):
        """Write a day folder through run_digest and return its path."""
        return sd.run_digest(
            out_root if out_root is not None else self.out_root(),
            WINDOW_START, WINDOW_END, outcomes,
            start_text=WINDOW_TEXT[0], end_text=WINDOW_TEXT[1],
        )

    def read_digest(self, day_dir):
        return (day_dir / "digest.md").read_text(encoding="utf-8")


class ArgContractTests(TempDirCase):
    """The two commands and the exit contract of main()."""

    def test_digest_without_start_exits_2_and_writes_nothing(self):
        argv = ["digest", "--end", WINDOW_TEXT[1], "--out-root", str(self.out_root())]
        rc, _, err = run_main(argv)
        self.assertEqual(rc, 2)
        self.assertFalse((self.out_root() / "session-rem").exists())

    def test_digest_without_end_exits_2_and_writes_nothing(self):
        argv = ["digest", "--start", WINDOW_TEXT[0], "--out-root", str(self.out_root())]
        rc, _, err = run_main(argv)
        self.assertEqual(rc, 2)
        self.assertFalse((self.out_root() / "session-rem").exists())

    def test_end_equal_to_start_exits_2(self):
        rc, _, err = run_main(self.base_argv(start="2026-11-25T10:00:00Z", end="2026-11-25T10:00:00Z"))
        self.assertEqual(rc, 2)
        self.assertIn("before", err)
        self.assertFalse((self.out_root() / "session-rem").exists())

    def test_start_after_end_exits_2(self):
        rc, _, err = run_main(self.base_argv(start="2026-11-26T00:00:00Z", end="2026-11-25T00:00:00Z"))
        self.assertEqual(rc, 2)
        self.assertFalse((self.out_root() / "session-rem").exists())

    def test_non_iso_timestamp_exits_2(self):
        rc, _, err = run_main(self.base_argv(end="definitely-not-a-time"))
        self.assertEqual(rc, 2)
        self.assertIn("ISO 8601", err)
        self.assertFalse((self.out_root() / "session-rem").exists())

    def test_naive_timestamps_read_as_utc(self):
        rc, _, _ = run_main(self.base_argv(start="2026-11-24T10:00:00", end="2026-11-25T12:00:00"))
        self.assertEqual(rc, 0)
        self.assertTrue((self.out_root() / "session-rem" / "2026-11-25T120000Z" / "digest.md").is_file())

    def test_all_stores_missing_completes_with_exit_0(self):
        rc, _, _ = run_main(self.base_argv())
        self.assertEqual(rc, 0)
        self.assertTrue((self.out_root() / "session-rem" / "2026-11-25T180000Z" / "digest.md").is_file())

    def test_unexpected_failure_exits_1_with_reason(self):
        blocker = self.tmp / "not-a-dir"
        blocker.write_text("a file, not a directory\n", encoding="utf-8")
        rc, _, err = run_main(self.base_argv(out_root=blocker))
        self.assertEqual(rc, 1)
        self.assertIn("error:", err)
        self.assertTrue(err.strip().splitlines())

    def test_distill_completes_with_exit_0(self):
        # Task 7 replaced the Task 3 not-implemented stub with the monthly
        # distill pass; pin its real exit-0 contract against an empty root.
        rc, _, err = run_main([
            "distill",
            "--facts", str(self.tmp / "missing-facts.md"),
            "--out-root", str(self.out_root()),
        ])
        self.assertEqual(rc, 0, err)
        monthly = self.out_root() / "session-rem" / "monthly"
        reports = list(monthly.glob("*/candidates.md"))
        self.assertEqual(len(reports), 1)
        self.assertIn("no candidates", reports[0].read_text(encoding="utf-8"))

    def test_unknown_command_exits_2(self):
        rc, _, _ = run_main(["no-such-command"])
        self.assertEqual(rc, 2)


class DayFolderTests(TempDirCase):
    """The day folder location, its three files, and replace semantics."""

    def test_day_folder_holds_three_files_named_by_window_end_utc_date(self):
        # 2026-11-25T01:30:00+02:00 is 2026-11-24T23:30 UTC, so the day is the 24th.
        rc, _, _ = run_main(self.base_argv(end="2026-11-25T01:30:00+02:00"))
        self.assertEqual(rc, 0)
        day = self.out_root() / "session-rem" / "2026-11-24T233000Z"
        for name in ("digest.md", "records.jsonl", "coverage.json"):
            self.assertTrue((day / name).is_file(), name)

    def test_rerun_of_same_window_replaces_the_three_files(self):
        first = make_outcome("codex", records=[make_record("codex", "old-one", "2026-11-25T09:00:00Z")])
        day = self.run_to_files([first])
        self.assertIn("old-one", self.read_digest(day))
        second = make_outcome("codex", records=[make_record("codex", "new-one", "2026-11-25T10:00:00Z")])
        day_again = self.run_to_files([second])
        self.assertEqual(day, day_again)
        text = self.read_digest(day)
        self.assertNotIn("old-one", text)
        self.assertIn("new-one", text)
        jsonl = (day / "records.jsonl").read_text(encoding="utf-8")
        self.assertIn("new-one", jsonl)
        self.assertNotIn("old-one", jsonl)

    def test_same_date_distinct_end_times_leave_two_day_folders(self):
        first = make_outcome("codex", records=[make_record("codex", "first-one", "2026-11-25T09:00:00Z")])
        second = make_outcome("codex", records=[make_record("codex", "second-one", "2026-11-25T10:00:00Z")])
        day_a = sd.run_digest(
            self.out_root(), WINDOW_START, utc_moment(2026, 11, 25, 9, 30), [first],
            start_text=WINDOW_TEXT[0], end_text="2026-11-25T09:30:00Z",
        )
        before = (day_a / "digest.md").read_bytes()
        day_b = sd.run_digest(
            self.out_root(), WINDOW_START, utc_moment(2026, 11, 25, 18, 0), [second],
            start_text=WINDOW_TEXT[0], end_text="2026-11-25T18:00:00Z",
        )
        self.assertNotEqual(day_a, day_b)
        self.assertEqual(day_a.name, "2026-11-25T093000Z")
        self.assertEqual(day_b.name, "2026-11-25T180000Z")
        self.assertEqual((day_a / "digest.md").read_bytes(), before)
        self.assertIn("2026-11-25", self.read_digest(day_b))

    def test_rerun_replaces_exactly_its_own_folder_files(self):
        other = sd.run_digest(
            self.out_root(), WINDOW_START, utc_moment(2026, 11, 25, 9, 30),
            [make_outcome("codex", records=[make_record("codex", "other-one", "2026-11-25T09:00:00Z")])],
            start_text=WINDOW_TEXT[0], end_text="2026-11-25T09:30:00Z",
        )
        names = ("digest.md", "records.jsonl", "coverage.json")
        other_before = {n: (other / n).read_bytes() for n in names}
        old = make_outcome("codex", records=[make_record("codex", "old-one", "2026-11-25T09:00:00Z")])
        day = self.run_to_files([old])
        new = make_outcome("codex", records=[make_record("codex", "new-one", "2026-11-25T10:00:00Z")])
        day_again = self.run_to_files([new])
        self.assertEqual(day, day_again)
        self.assertEqual(day.name, "2026-11-25T180000Z")
        self.assertIn("new-one", (day / "records.jsonl").read_text(encoding="utf-8"))
        self.assertNotIn("old-one", (day / "records.jsonl").read_text(encoding="utf-8"))
        self.assertEqual({n: (other / n).read_bytes() for n in names}, other_before)

    def test_digest_records_the_window_as_given(self):
        day = self.run_to_files([])
        text = self.read_digest(day)
        self.assertIn(f"window: {WINDOW_TEXT[0]} .. {WINDOW_TEXT[1]}", text)

    def test_empty_window_digest_carries_the_empty_body_line(self):
        day = self.run_to_files([])
        self.assertIn("No sessions in the window.", self.read_digest(day))

    def test_mid_write_failure_leaves_no_day_folder(self):
        real_replace = os.replace
        calls = {"count": 0}

        def flaky_replace(src, dst):
            calls["count"] += 1
            if calls["count"] == 2:
                raise OSError("boom on the second replace")
            return real_replace(src, dst)

        with mock.patch.object(sd.os, "replace", flaky_replace):
            rc, _, err = run_main(self.base_argv())
        self.assertEqual(rc, 1)
        self.assertIn("boom", err)
        self.assertFalse((self.out_root() / "session-rem" / "2026-11-25T180000Z").exists())

    def test_files_are_written_by_replace_not_in_place(self):
        real_replace = os.replace
        seen = []
        records = [make_record("codex", "s-one", "2026-11-25T09:00:00Z")]

        def spy_replace(src, dst):
            name = Path(dst).name
            if not name.endswith(".prev"):  # the prev backup rename is not a final write
                seen.append(name)
            return real_replace(src, dst)

        with mock.patch.object(sd.os, "replace", spy_replace):
            day = self.run_to_files([make_outcome("codex", records=records)])
        self.assertEqual(seen, ["digest.md", "records.jsonl", "coverage.json"])
        for name in seen:
            self.assertTrue((day / name).is_file(), name)

    def test_failed_rerun_restores_previous_files_byte_identical(self):
        first = make_outcome("codex", records=[make_record("codex", "old-one", "2026-11-25T09:00:00Z")])
        day = self.run_to_files([first])
        names = ("digest.md", "records.jsonl", "coverage.json")
        before = {name: (day / name).read_bytes() for name in names}
        real_replace = os.replace
        calls = {"count": 0}

        def flaky_replace(src, dst):
            calls["count"] += 1
            if calls["count"] == 2:
                raise OSError("boom on the rerun's second replace")
            return real_replace(src, dst)

        second = make_outcome("codex", records=[make_record("codex", "new-one", "2026-11-25T10:00:00Z")])
        with mock.patch.object(sd.os, "replace", flaky_replace):
            with self.assertRaises(OSError):
                self.run_to_files([second])
        after = {name: (day / name).read_bytes() for name in names}
        self.assertEqual(after, before)
        self.assertIn("old-one", self.read_digest(day))
        self.assertNotIn("new-one", self.read_digest(day))
        self.assertEqual(
            [path.name for path in sorted(day.iterdir()) if path.name.startswith(".")],
            [],
        )


class RosterAndCardTests(TempDirCase):
    """Roster order, card content, and the head-and-tail caps in the digest."""

    def test_roster_orders_by_start_time_across_adapters(self):
        outcomes = [
            make_outcome("codex", records=[
                make_record("codex", "c-mid", "2026-11-25T09:00:00Z"),
                make_record("codex", "c-late", "2026-11-25T10:00:00Z"),
            ]),
            make_outcome("zcode", records=[
                make_record("zcode", "z-early", "2026-11-25T08:00:00Z"),
            ]),
        ]
        text = self.read_digest(self.run_to_files(outcomes))
        self.assertLess(text.index("z-early"), text.index("c-mid"))
        self.assertLess(text.index("c-mid"), text.index("c-late"))

    def test_roster_ties_break_by_agent_then_session_id(self):
        same_start = "2026-11-25T09:00:00Z"
        outcomes = [
            make_outcome("zcode", records=[make_record("zcode", "z-one", same_start)]),
            make_outcome("codex", records=[
                make_record("codex", "c-second", same_start),
                make_record("codex", "c-first", same_start),
            ]),
        ]
        text = self.read_digest(self.run_to_files(outcomes))
        self.assertLess(text.index("codex c-first"), text.index("codex c-second"))
        self.assertLess(text.index("codex c-second"), text.index("zcode z-one"))

    def test_card_carries_asks_tool_failures_and_head_tail(self):
        record = make_record(
            "codex", "s-one", "2026-11-25T09:00:00Z",
            asks=["ask-number-one"],
            tool_failures=["failure-entry-one"],
            commands=["command-one"],
            last_outcome="final-outcome-one",
            turn_count=7,
            head_text=["head-message-one"],
            tail_text=["tail-message-one"],
        )
        text = self.read_digest(self.run_to_files([make_outcome("codex", records=[record])]))
        for marker in (
            "ask-number-one", "failure-entry-one", "command-one",
            "final-outcome-one", "head-message-one", "tail-message-one",
        ):
            self.assertIn(marker, text)
        self.assertIn("turns: 7", text)

    def test_session_with_forty_messages_printed_once(self):
        messages = [f"m{index:02d}-text" for index in range(1, 41)]
        head, tail, dropped = sd.cap_messages(messages)
        record = make_record("codex", "s-forty", "2026-11-25T09:00:00Z", head_text=head, tail_text=tail)
        text = self.read_digest(self.run_to_files([make_outcome("codex", records=[record])]))
        self.assertEqual(dropped, 0)
        for marker in messages:
            self.assertEqual(text.count(marker), 1, marker)

    def test_forty_five_messages_keep_head_twenty_tail_twenty(self):
        messages = [f"m{index:02d}-text" for index in range(1, 46)]
        head, tail, dropped = sd.cap_messages(messages)
        self.assertEqual(dropped, 5)
        record = make_record("codex", "s-forty-five", "2026-11-25T09:00:00Z", head_text=head, tail_text=tail)
        text = self.read_digest(self.run_to_files([make_outcome("codex", records=[record])]))
        self.assertEqual(text.count("m01-text"), 1)
        self.assertEqual(text.count("m20-text"), 1)
        self.assertEqual(text.count("m26-text"), 1)
        self.assertEqual(text.count("m45-text"), 1)
        for dropped_marker in ("m21-text", "m22-text", "m23-text", "m24-text", "m25-text"):
            self.assertNotIn(dropped_marker, text)

    def test_long_message_cut_to_2000_characters(self):
        record = make_record(
            "codex", "s-long", "2026-11-25T09:00:00Z",
            head_text=sd.cap_messages(["x" * 2001])[0],
        )
        text = self.read_digest(self.run_to_files([make_outcome("codex", records=[record])]))
        self.assertIn("x" * 2000, text)
        self.assertNotIn("x" * 2001, text)


class FrictionSignalsTests(TempDirCase):
    """The day digest's friction signals section and its containment."""

    def test_section_lists_tool_class_count_and_sessions(self):
        outcomes = [
            make_outcome("zcode", records=[
                make_record("zcode", "s-one", "2026-11-25T08:00:00Z",
                            tool_failures=["Edit: stale-read", "Edit: unknown"]),
                make_record("zcode", "s-two", "2026-11-25T09:00:00Z",
                            tool_failures=["Edit: stale-read",
                                           "Bash: [1302][rate limit exceeded]"]),
            ]),
        ]
        text = self.read_digest(self.run_to_files(outcomes))
        self.assertIn("## Friction signals", text)
        self.assertIn("- Edit: stale-read x2 (sessions: s-one, s-two)", text)
        self.assertIn("- Edit: unknown x1 (sessions: s-one)", text)
        self.assertIn("- Bash: [1302][rate limit exceeded] x1 (sessions: s-two)", text)

    def test_section_absent_without_failures(self):
        outcomes = [make_outcome("zcode", records=[
            make_record("zcode", "s-one", "2026-11-25T08:00:00Z")])]
        text = self.read_digest(self.run_to_files(outcomes))
        self.assertNotIn("## Friction signals", text)

    def test_end_to_end_stale_read_card_and_section_carry_no_raw_text(self):
        store = self.tmp / "zcode.sqlite"
        conn = sqlite3.connect(store)
        conn.executescript(
            "CREATE TABLE session (id TEXT PRIMARY KEY, parent_id TEXT, task_type TEXT,"
            " directory TEXT, title TEXT, time_created INTEGER, time_updated INTEGER,"
            " last_outcome TEXT);"
            "CREATE TABLE message (id INTEGER PRIMARY KEY, session_id TEXT,"
            " time_created INTEGER, data TEXT);"
            "CREATE TABLE part (id INTEGER PRIMARY KEY, message_id INTEGER,"
            " session_id TEXT, time_created INTEGER, sequence INTEGER, data TEXT);"
            "CREATE TABLE tool_usage (id INTEGER PRIMARY KEY, session_id TEXT,"
            " tool_name TEXT, status TEXT, started_at INTEGER,"
            " cancelled_by_user INTEGER, error_type TEXT, error_code TEXT,"
            " error_message TEXT);"
        )
        day = datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc)
        conn.execute(
            "INSERT INTO session VALUES ('sess-e2e', NULL, 'user', '/proj', 't', ?, ?, NULL)",
            (int(day.timestamp() * 1000), int(day.timestamp() * 1000)),
        )
        conn.execute(
            "INSERT INTO tool_usage (session_id, tool_name, status, started_at,"
            " cancelled_by_user, error_type, error_code, error_message)"
            " VALUES ('sess-e2e', 'Edit', 'error', ?, 0, NULL, NULL,"
            " 'File /secret/path.py has been modified since read')",
            (int(day.timestamp() * 1000),),
        )
        conn.commit()
        conn.close()
        rc, _, _ = run_main(self.base_argv(zcode_db=store))
        self.assertEqual(rc, 0)
        text = self.read_digest(
            self.out_root() / "session-rem" / "2026-11-25T180000Z")
        self.assertIn("Edit: stale-read", text)
        self.assertIn("## Friction signals", text)
        self.assertNotIn("/secret/path.py", text)
        self.assertNotIn("has been modified since read", text)


class CapsUnitTests(unittest.TestCase):
    """The cap helpers at their exact boundary values."""

    def test_cap_messages_at_boundary_40_and_41(self):
        forty = [f"m{index:02d}" for index in range(1, 41)]
        head, tail, dropped = sd.cap_messages(forty)
        self.assertEqual(head, forty)
        self.assertEqual(tail, [])
        self.assertEqual(dropped, 0)

        forty_one = forty + ["m41"]
        head, tail, dropped = sd.cap_messages(forty_one)
        self.assertEqual(head, forty[:20])
        self.assertEqual(tail, forty_one[-20:])
        self.assertEqual(dropped, 1)
        self.assertEqual(len(head) + len(tail) + dropped, 41)

    def test_message_cut_at_2000_characters(self):
        head, _, _ = sd.cap_messages(["y" * 2000, "y" * 2001])
        self.assertEqual(head[0], "y" * 2000)
        self.assertEqual(head[1], "y" * 2000)
        self.assertNotEqual(head[1], "y" * 2001)

    def test_record_ceiling_boundary_65536_65537(self):
        self.assertEqual(sd.RECORD_CEILING_BYTES, 65536)
        self.assertFalse(sd.over_record_ceiling(65536))
        self.assertTrue(sd.over_record_ceiling(65537))


class CoverageTests(TempDirCase):
    """One coverage line per store, honest about every store state."""

    def test_missing_store_coverage_line(self):
        def fail_if_called(path, start, end):
            raise AssertionError("reader must not be called for a missing store")

        path = self.tmp / "absent-store"
        outcome = sd.read_store("zcode", path, fail_if_called, WINDOW_START, WINDOW_END)
        self.assertEqual(outcome.line(), f"zcode: store missing at {path}")

    def test_silent_store_coverage_line(self):
        store = self.tmp / "silent"
        store.mkdir()
        outcome = sd.read_store(
            "codex", store, lambda path, start, end: ([], 0, 0, 0, 0),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(outcome.line(), "codex: 0 sessions in window")

    def test_skipped_sessions_coverage_line(self):
        store = self.tmp / "skipping"
        store.mkdir()
        outcome = sd.read_store(
            "codex", store, lambda path, start, end: ([], 0, 3, 0, 0),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(outcome.line(), "codex: 3 sessions skipped on unrecognized shape")
        self.assertNotIn("0 sessions in window", outcome.line())

    def test_not_readable_sessions_coverage_line(self):
        # The third counter: sessions dropped to environmental failures
        # render their own phrase and carry their own coverage key, kept
        # apart from the shape-skip and oversize counters.
        store = self.tmp / "environmental"
        store.mkdir()
        outcome = sd.read_store(
            "codex", store, lambda path, start, end: ([], 0, 0, 0, 2),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(outcome.line(), "codex: 2 sessions not readable")
        self.assertNotIn("unrecognized shape", outcome.line())
        self.assertNotIn("records skipped on size", outcome.line())
        coverage = outcome.as_coverage()
        self.assertEqual(coverage["not_readable"], 2)
        self.assertEqual(coverage["skipped"], 0)
        self.assertEqual(coverage["oversize"], 0)
        self.assertEqual(coverage["status"], "ok")

    def test_not_readable_only_outcome_omits_the_zero_window_phrase(self):
        # A store outcome whose only drops are not-readable sessions
        # renders the not-readable phrase without the `0 sessions in
        # window` phrase, in the line and mirrored in as_coverage().
        store = self.tmp / "not-readable-only"
        store.mkdir()
        outcome = sd.read_store(
            "codex", store, lambda path, start, end: ([], 0, 0, 0, 1),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(outcome.line(), "codex: 1 sessions not readable")
        self.assertNotIn("0 sessions in window", outcome.line())
        coverage = outcome.as_coverage()
        self.assertEqual(coverage["listed"], 0)
        self.assertEqual(coverage["not_readable"], 1)
        self.assertEqual(coverage["line"], "codex: 1 sessions not readable")

    def test_not_readable_shape_and_size_phrases_render_together(self):
        store = self.tmp / "mixed-drops"
        store.mkdir()
        outcome = sd.read_store(
            "codex", store, lambda path, start, end: ([], 0, 2, 5, 1),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(
            outcome.line(),
            "codex: 5 records skipped on size, 2 sessions skipped on unrecognized shape,"
            " 1 sessions not readable",
        )
        coverage = outcome.as_coverage()
        self.assertEqual(coverage["oversize"], 5)
        self.assertEqual(coverage["skipped"], 2)
        self.assertEqual(coverage["not_readable"], 1)

    def test_oversize_and_shape_phrases_render_distinctly(self):
        store = self.tmp / "sized"
        store.mkdir()
        outcome = sd.read_store(
            "codex", store, lambda path, start, end: ([], 0, 2, 5, 0),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(
            outcome.line(),
            "codex: 5 records skipped on size, 2 sessions skipped on unrecognized shape",
        )
        coverage = outcome.as_coverage()
        self.assertEqual(coverage["oversize"], 5)
        self.assertEqual(coverage["skipped"], 2)

    def test_healthy_store_line_lists_sessions_and_child_runs(self):
        store = self.tmp / "healthy"
        store.mkdir()
        record = make_record("zcode", "z-one", "2026-11-25T09:00:00Z")
        outcome = sd.read_store(
            "zcode", store, lambda path, start, end: ([record], 4, 0, 0, 0),
            WINDOW_START, WINDOW_END,
        )
        self.assertEqual(outcome.line(), "zcode: 1 sessions listed, 4 child runs counted")

    def test_adapter_not_installed_lines_for_all_three_stores(self):
        for agent in sd.AGENT_ORDER:
            outcome = sd.read_store(agent, self.tmp / agent, None, WINDOW_START, WINDOW_END)
            self.assertEqual(outcome.line(), f"{agent}: adapter not installed")
        rc, _, _ = run_main(self.base_argv())
        self.assertEqual(rc, 0)
        digest_text = self.read_digest(self.out_root() / "session-rem" / "2026-11-25T180000Z")
        self.assertEqual(
            coverage_lines(digest_text),
            [
                # All three adapters are installed since Tasks 4, 5, and 6;
                # every missing store now reports as a coverage line, never
                # as no-adapter.
                f"zcode: store missing at {self.tmp / 'zcode.sqlite'}",
                f"codex: store missing at {self.tmp / 'codex'}",
                f"claude-code: store missing at {self.tmp / 'claude'}",
            ],
        )

    def test_coverage_lines_printed_first_in_digest(self):
        outcomes = [
            make_outcome("zcode", missing=True, path=self.tmp / "z"),
            make_outcome("codex", skipped=2, path=self.tmp / "c"),
            make_outcome("claude-code", records=[
                make_record("claude-code", "cc-one", "2026-11-25T09:00:00Z"),
            ], child_runs=1, path=self.tmp / "cc"),
        ]
        text = self.read_digest(self.run_to_files(outcomes))
        self.assertLess(text.index("## Coverage"), text.index("### claude-code cc-one"))
        self.assertEqual(
            coverage_lines(text),
            [
                f"zcode: store missing at {self.tmp / 'z'}",
                "codex: 2 sessions skipped on unrecognized shape",
                "claude-code: 1 sessions listed, 1 child runs counted",
            ],
        )

    def test_coverage_json_carries_the_lines(self):
        outcomes = [
            make_outcome("zcode", missing=True, path=self.tmp / "z"),
            make_outcome("codex", path=self.tmp / "c"),
            make_outcome("claude-code", records=[
                make_record("claude-code", "cc-one", "2026-11-25T09:00:00Z"),
            ], child_runs=2, path=self.tmp / "cc"),
        ]
        day = self.run_to_files(outcomes)
        entries = json.loads((day / "coverage.json").read_text(encoding="utf-8"))
        self.assertEqual([entry["line"] for entry in entries], coverage_lines(self.read_digest(day)))
        by_agent = {entry["agent"]: entry for entry in entries}
        self.assertEqual(by_agent["zcode"]["status"], "missing")
        self.assertEqual(by_agent["codex"]["listed"], 0)
        self.assertEqual(by_agent["claude-code"]["listed"], 1)
        self.assertEqual(by_agent["claude-code"]["child_runs"], 2)
        self.assertEqual(by_agent["claude-code"]["path"], str(self.tmp / "cc"))

    def test_mixed_store_arms_exit_cleanly(self):
        outcomes = [
            make_outcome("zcode", missing=True, path=self.tmp / "z"),
            make_outcome("codex", path=self.tmp / "c"),
            make_outcome("claude-code", skipped=1, path=self.tmp / "cc"),
        ]
        day = self.run_to_files(outcomes)
        text = self.read_digest(day)
        self.assertIn("store missing at", text)
        self.assertIn("0 sessions in window", text)
        self.assertIn("1 sessions skipped on unrecognized shape", text)

    def test_mixed_store_arms_through_main_exit_cleanly(self):
        # All four coverage arms in one live main() run: zcode missing,
        # codex silent, claude-code skipped and healthy together.
        (self.tmp / "empty-codex").mkdir()
        claude = self.tmp / "claude-mixed" / "proj"
        claude.mkdir(parents=True)
        ask = json.dumps({
            "type": "user", "sessionId": "cc-mixed", "timestamp": "2026-11-25T09:00:00Z",
            "cwd": "/proj/claude", "isSidechain": False,
            "message": {"role": "user", "content": "claude fixture ask"},
        }, separators=(",", ":"))
        (claude / "cc-mixed.jsonl").write_text(ask + "\n", encoding="utf-8")
        (claude / "cc-bad.jsonl").write_text("this is not json at all\n", encoding="utf-8")
        rc, _, _ = run_main(self.base_argv(codex_dir=self.tmp / "empty-codex", claude_dir=claude.parent))
        self.assertEqual(rc, 0)
        self.assertEqual(
            coverage_lines(self.read_digest(self.out_root() / "session-rem" / "2026-11-25T180000Z")),
            [
                f"zcode: store missing at {self.tmp / 'zcode.sqlite'}",
                "codex: 0 sessions in window",
                "claude-code: 1 sessions listed, 1 sessions skipped on unrecognized shape",
            ],
        )


class SessionRecordTests(TempDirCase):
    """The common session record in records.jsonl."""

    def test_record_json_line_carries_terms_keys(self):
        record = make_record("codex", "s-keys", "2026-11-25T09:00:00Z", asks=["one ask"])
        day = self.run_to_files([make_outcome("codex", records=[record])])
        lines = (day / "records.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        payload = json.loads(lines[0])
        self.assertEqual(list(payload.keys()), list(sd.RECORD_KEYS))
        self.assertEqual(payload["agent"], "codex")
        self.assertEqual(payload["session_id"], "s-keys")
        self.assertEqual(payload["asks"], ["one ask"])

    def test_record_keys_constant_matches_terms(self):
        self.assertEqual(
            sd.RECORD_KEYS,
            (
                "agent", "session_id", "parent_id", "project_dir", "start", "end",
                "asks", "last_outcome", "tool_failures", "turn_count", "commands",
                "head_text", "tail_text",
            ),
        )

    def test_records_follow_roster_order(self):
        outcomes = [
            make_outcome("zcode", records=[make_record("zcode", "z-later", "2026-11-25T10:00:00Z")]),
            make_outcome("codex", records=[make_record("codex", "c-earlier", "2026-11-25T08:00:00Z")]),
        ]
        day = self.run_to_files(outcomes)
        lines = (day / "records.jsonl").read_text(encoding="utf-8").splitlines()
        agents = [json.loads(line)["agent"] for line in lines]
        self.assertEqual(agents, ["codex", "zcode"])


class LocationOrderTests(TempDirCase):
    """Every location resolves as override, then facts key, then default."""

    def test_store_location_order_override_facts_default(self):
        facts = {
            "session_store_path": str(self.tmp / "facts-zcode"),
            "codex_sessions_dir": str(self.tmp / "facts-codex"),
            "claude_projects_dir": str(self.tmp / "facts-claude"),
        }
        with_override = sd.resolve_store_paths(Namespace(
            zcode_db=str(self.tmp / "override-zcode"),
            codex_dir=str(self.tmp / "override-codex"),
            claude_dir=str(self.tmp / "override-claude"),
        ), facts)
        self.assertEqual(with_override["zcode"], self.tmp / "override-zcode")
        self.assertEqual(with_override["codex"], self.tmp / "override-codex")
        self.assertEqual(with_override["claude-code"], self.tmp / "override-claude")

        from_facts = sd.resolve_store_paths(Namespace(
            zcode_db=None, codex_dir=None, claude_dir=None,
        ), facts)
        self.assertEqual(from_facts["zcode"], self.tmp / "facts-zcode")
        self.assertEqual(from_facts["codex"], self.tmp / "facts-codex")
        self.assertEqual(from_facts["claude-code"], self.tmp / "facts-claude")

        from_default = sd.resolve_store_paths(Namespace(
            zcode_db=None, codex_dir=None, claude_dir=None,
        ), {})
        self.assertEqual(from_default["zcode"], sd.DEFAULT_ZCODE_STORE)
        self.assertEqual(from_default["codex"], sd.DEFAULT_CODEX_DIR)
        self.assertEqual(from_default["claude-code"], sd.DEFAULT_CLAUDE_DIR)

    def test_default_store_paths_are_absolute(self):
        for default in (sd.DEFAULT_ZCODE_STORE, sd.DEFAULT_CODEX_DIR, sd.DEFAULT_CLAUDE_DIR):
            self.assertTrue(default.is_absolute(), str(default))

    def test_default_store_paths_equal_the_home_joined_plan_defaults(self):
        self.assertEqual(sd.DEFAULT_ZCODE_STORE, Path.home() / ".zcode" / "cli" / "db" / "db.sqlite")
        self.assertEqual(sd.DEFAULT_CODEX_DIR, Path.home() / ".codex" / "sessions")
        self.assertEqual(sd.DEFAULT_CLAUDE_DIR, Path.home() / ".claude" / "projects")

    def test_out_root_location_order_override_facts_default(self):
        ns = Namespace(out_root=str(self.tmp / "override-out"))
        self.assertEqual(
            sd.resolve_out_root(ns, {"metrics_dir": str(self.tmp / "facts-out")}, repo_root=self.tmp),
            self.tmp / "override-out",
        )
        self.assertEqual(
            sd.resolve_out_root(Namespace(out_root=None), {"metrics_dir": str(self.tmp / "facts-out")}, repo_root=self.tmp),
            self.tmp / "facts-out",
        )
        self.assertEqual(
            sd.resolve_out_root(Namespace(out_root=None), {}, repo_root=self.tmp),
            self.tmp / ".ai-playbook" / "metrics",
        )

    def test_facts_resolution_order_override_repo_root_none(self):
        self.assertEqual(sd.resolve_facts_path("override-facts.md", self.tmp), Path("override-facts.md"))
        (self.tmp / ".ai-playbook").mkdir()
        (self.tmp / ".ai-playbook" / "facts.md").write_text("x\n", encoding="utf-8")
        self.assertEqual(
            sd.resolve_facts_path(None, self.tmp),
            self.tmp / ".ai-playbook" / "facts.md",
        )
        self.assertIsNone(sd.resolve_facts_path(None, self.tmp / "empty"))
        self.assertIsNone(sd.resolve_facts_path(None, None))

    def test_load_facts_parses_opening_toml_fence(self):
        facts_file = self.tmp / "facts.md"
        facts_file.write_text(
            "# facts\n\n```toml\nmetrics_dir = \"/somewhere/out\"\nsession_rem_window_hours = 24\n```\n\nprose after the fence\n",
            encoding="utf-8",
        )
        facts = sd.load_facts(facts_file)
        self.assertEqual(facts["metrics_dir"], "/somewhere/out")
        self.assertEqual(facts["session_rem_window_hours"], 24)
        self.assertEqual(sd.load_facts(self.tmp / "absent-facts.md"), {})
        self.assertEqual(sd.load_facts(None), {})


class OutputRootRefusalTests(TempDirCase):
    """The tracked-tree safety witness, using git's own ignore test."""

    def setUp(self):
        super().setUp()
        # Pop the GIT_DIR family so an ambient repository binding cannot
        # redirect the reader's git probes; each popped name is restored on
        # teardown.
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        (self.repo / "keep.txt").write_text("x\n", encoding="utf-8")
        # Pin the ambient git config for the in-process main() too, so the
        # reader's own git probes see the same disabled config ours do.
        patcher = mock.patch.dict(
            os.environ,
            {
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_CONFIG_SYSTEM": "/dev/null",
                "GIT_CONFIG_NOSYSTEM": "1",
            },
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, *args):
        env = dict(os.environ)
        env["GIT_CONFIG_GLOBAL"] = "/dev/null"
        env["GIT_CONFIG_SYSTEM"] = "/dev/null"
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            capture_output=True, text=True, check=False, env=env,
        )

    def test_refuses_tracked_output_root_before_any_write(self):
        completed = self.git("init", "-q")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        rc, _, err = run_main(self.base_argv(out_root=self.repo / "out"))
        self.assertEqual(rc, 1)
        self.assertIn("refusing", err)
        self.assertIn(str((self.repo / "out").resolve()), err)
        self.assertFalse((self.repo / "out").exists())
        self.assertFalse(any(path.name.endswith(".tmp") for path in self.repo.rglob("*")))

    def test_ignored_output_root_proceeds(self):
        completed = self.git("init", "-q")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        (self.repo / ".gitignore").write_text("out\n", encoding="utf-8")
        rc, _, err = run_main(self.base_argv(out_root=self.repo / "out"))
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.repo / "out" / "session-rem" / "2026-11-25T180000Z" / "digest.md").is_file())

    def test_probe_judges_the_timestamped_digest_path(self):
        completed = self.git("init", "-q")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        # A rule matching only the legacy date-only folder must not admit the run.
        (self.repo / ".gitignore").write_text("out/session-rem/2026-11-25/\n", encoding="utf-8")
        rc, _, err = run_main(self.base_argv(out_root=self.repo / "out"))
        self.assertEqual(rc, 1)
        self.assertIn("refusing", err)
        # A rule matching the real timestamped folder admits it.
        (self.repo / ".gitignore").write_text("out/session-rem/2026-11-25T180000Z/\n", encoding="utf-8")
        rc, _, err = run_main(self.base_argv(out_root=self.repo / "out"))
        self.assertEqual(rc, 0, err)

    def test_output_root_outside_any_repository_proceeds(self):
        plain = self.tmp / "plain"
        rc, _, err = run_main(self.base_argv(out_root=plain))
        self.assertEqual(rc, 0, err)
        self.assertTrue((plain / "session-rem" / "2026-11-25T180000Z" / "digest.md").is_file())


if __name__ == "__main__":
    unittest.main()
