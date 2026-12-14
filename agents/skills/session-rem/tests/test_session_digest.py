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
import fcntl
import io
import json
import os
import shutil
import subprocess
import sys
import sqlite3
import tempfile
import threading
import unittest
from argparse import Namespace
from datetime import date, datetime, timezone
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
        listed=sum(record.parent_id is None for record in records),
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
        for name in (
            "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES",
            "GIT_INDEX_FILE", "GIT_CONFIG_COUNT",
        ):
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

    def test_child_cards_follow_parent_and_stay_out_of_roster_and_signals(self):
        parent = make_record("codex", "parent", "2026-11-25T09:00:00Z",
                             tool_failures=["tool: failed"], commands=["secret command"])
        child = make_record("codex", "child", "2026-11-25T09:01:00Z", parent_id="parent",
                            asks=["worker ask"], tool_failures=["child tool: failed"],
                            commands=["child command"], head_text=["child head"], tail_text=["child tail"],
                            last_outcome="child ending")
        outcome = make_outcome("codex", records=[parent, child], child_runs=1)
        text = self.read_digest(self.run_to_files([outcome]))
        self.assertIn("## Sessions (1 listed)", text)
        self.assertIn("child tool: failed", text)
        self.assertIn("first ask:", text)
        self.assertIn("worker ask", text)
        self.assertIn("child ending", text)
        self.assertNotIn("child command", text)
        self.assertNotIn("child head", text)
        self.assertNotIn("child tail", text)
        self.assertLess(text.index("### codex parent"), text.index("### codex child"))
        signals = text.split("## Friction signals", 1)[1].split("## ", 1)[0]
        self.assertNotIn("child tool", signals)

    def test_two_children_keep_coverage_roster_and_records_json_contract(self):
        parent = make_record("zcode", "parent", "2026-11-25T09:00:00Z")
        children = [make_record("zcode", f"child-{index}", f"2026-11-25T09:0{index}:00Z",
                                parent_id="parent", asks=[f"worker ask {index}"])
                    for index in (1, 2)]
        outcome = make_outcome("zcode", records=[parent, *children], child_runs=2)
        day = self.run_to_files([outcome])
        text = (day / "digest.md").read_text(encoding="utf-8")
        self.assertIn("zcode: 1 sessions listed, 2 child runs counted", text)
        self.assertIn("## Sessions (1 listed)", text)
        saved = [json.loads(line) for line in (day / "records.jsonl").read_text().splitlines()]
        self.assertEqual(len(saved), 3)
        self.assertEqual([item["parent_id"] for item in saved], [None, "parent", "parent"])

    def test_orphan_child_card_keeps_parent_id(self):
        child = make_record("codex", "orphan-child", "2026-11-25T09:00:00Z",
                            parent_id="outside-window-parent", asks=["orphan first ask"])
        text = self.read_digest(self.run_to_files([
            make_outcome("codex", records=[child], child_runs=1),
        ]))
        self.assertIn("## Sessions (0 listed)", text)
        self.assertIn("- parent: outside-window-parent", text)
        self.assertIn("orphan first ask", text)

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
            Path.cwd() / ".ai-playbook" / "metrics",
        )

    def test_relative_roots_anchor_to_primary_worktree_and_absolute_is_unchanged(self):
        primary = self.tmp / "primary"
        linked = self.tmp / "linked"
        self.tmp.mkdir(exist_ok=True)
        result = subprocess.CompletedProcess(args=[], returncode=0, stdout=f"worktree {primary}\nHEAD abc\n\nworktree {linked}\nHEAD def\n".encode(), stderr=b"")
        with mock.patch.object(sd.Path, "cwd", return_value=linked), mock.patch.object(sd.subprocess, "run", return_value=result):
            relative = sd.resolve_out_root(Namespace(out_root="relative-output"), {}, repo_root=linked)
            absolute = sd.resolve_out_root(Namespace(out_root=str(self.tmp / "absolute")), {}, repo_root=linked)
        self.assertEqual(relative, primary / "relative-output")
        self.assertEqual(absolute, self.tmp / "absolute")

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
        (self.repo / ".gitignore").write_text(
            "out/session-rem/2026-11-25T180000Z/\nout/session-rem/digest.lock\n",
            encoding="utf-8",
        )
        rc, _, err = run_main(self.base_argv(out_root=self.repo / "out"))
        self.assertEqual(rc, 0, err)

    def test_refuses_output_path_symlinked_outside_output_root(self):
        completed = self.git("init", "-q")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        external_root = self.tmp / "external"
        linked_day = external_root / "session-rem" / sd.window_stem(WINDOW_END)
        linked_day.parent.mkdir(parents=True)
        tracked_destination = self.repo / "captured"
        tracked_destination.mkdir()
        linked_day.symlink_to(tracked_destination, target_is_directory=True)

        with mock.patch.object(sd, "read_store", wraps=sd.read_store) as read_store:
            rc, _, err = run_main(self.base_argv(out_root=external_root))

        self.assertEqual(rc, 1, err)
        self.assertIn("outside the output root", err)
        self.assertEqual(list(tracked_destination.iterdir()), [])
        read_store.assert_not_called()

    def test_lock_path_is_checked_before_output_root_creation(self):
        completed = self.git("init", "-q")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        (self.repo / ".gitignore").write_text(
            "out/session-rem/2026-11-25T180000Z/\n", encoding="utf-8"
        )
        rc, _, err = run_main(self.base_argv(out_root=self.repo / "out"))
        self.assertEqual(rc, 1)
        self.assertIn("refusing", err)
        self.assertFalse((self.repo / "out").exists())

    def test_since_last_run_requires_the_watermark_path_to_be_ignored(self):
        completed = self.git("init", "-q")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        # Ignore the timestamped folders while leaving the sibling watermark visible.
        (self.repo / ".gitignore").write_text(
            "/out/session-rem/*/\n/out/session-rem/digest.lock\n", encoding="utf-8"
        )
        argv = [
            "digest", "--since-last-run", "--facts", str(self.tmp / "missing-facts.md"),
            "--out-root", str(self.repo / "out"), "--zcode-db", str(self.tmp / "zcode.sqlite"),
            "--codex-dir", str(self.tmp / "codex"), "--claude-dir", str(self.tmp / "claude"),
        ]
        rc, _, err = run_main(argv)
        self.assertEqual(rc, 1)
        self.assertIn("refusing", err)
        self.assertFalse((self.repo / "out" / "session-rem").exists())

    def test_output_root_outside_any_repository_proceeds(self):
        plain = self.tmp / "plain"
        rc, _, err = run_main(self.base_argv(out_root=plain))
        self.assertEqual(rc, 0, err)
        self.assertTrue((plain / "session-rem" / "2026-11-25T180000Z" / "digest.md").is_file())


class WatermarkTests(TempDirCase):
    """Default runs advance a bounded, atomic watermark across day folders."""

    def facts_path(self, text=""):
        path = self.tmp / "facts.md"
        path.write_text(f"```toml\n{text}\n```\n", encoding="utf-8")
        return path

    def default_argv(self, facts_text=""):
        return [
            "digest", "--since-last-run",
            "--facts", str(self.facts_path(facts_text)),
            "--out-root", str(self.out_root()),
            "--zcode-db", str(self.tmp / "zcode.sqlite"),
            "--codex-dir", str(self.tmp / "codex"),
            "--claude-dir", str(self.tmp / "claude"),
        ]

    def watermark_path(self):
        return self.out_root() / "session-rem" / "watermark.json"

    def write_watermark(self, covered_until, held_runs=0):
        path = self.watermark_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"covered_until": covered_until, "held_runs": held_runs}) + "\n", encoding="utf-8")
        return path

    def folders(self):
        root = self.out_root() / "session-rem"
        return sorted(path for path in root.iterdir() if path.is_dir() and "T" in path.name)

    def test_refuses_default_digest_when_digest_lock_is_held(self):
        now = utc_moment(2026, 12, 13, 9)
        watermark = self.write_watermark("2026-12-13T06:00:00+00:00")
        watermark_before = watermark.read_bytes()
        holder_entered = threading.Event()
        release_holder = threading.Event()
        holder_result = {}
        holder_ident = []
        real_run = sd._run_since_last_run

        def held_run(args, facts, out_root, check_time):
            if threading.get_ident() == holder_ident[0]:
                holder_entered.set()
                if not release_holder.wait(timeout=5):
                    raise TimeoutError("test did not release lock holder")
            return real_run(args, facts, out_root, check_time)

        def run_holder():
            holder_ident.append(threading.get_ident())
            holder_result["result"] = run_main(self.default_argv())

        with mock.patch.object(sd, "_utc_now", return_value=now):
            with mock.patch.object(sd, "_run_since_last_run", side_effect=held_run):
                    with (
                        mock.patch.object(sd, "read_store", wraps=sd.read_store) as read_store,
                        mock.patch.object(sd, "_read_watermark", wraps=sd._read_watermark) as read_watermark,
                    ):
                        holder = threading.Thread(target=run_holder)
                        holder.start()
                        self.assertTrue(holder_entered.wait(timeout=5))
                        rc, _, err = run_main(self.default_argv())
                        reads_before_holder_release = read_store.call_count
                        watermark_reads_before_holder_release = read_watermark.call_count
                        folders_before_holder_release = self.folders()
                        watermark_before_holder_release = watermark.read_bytes()
                        release_holder.set()
                        holder.join(timeout=5)
                        self.assertFalse(holder.is_alive())
                        self.assertEqual(rc, 1, err)
                        self.assertIn("digest lock", err)
                        self.assertEqual(folders_before_holder_release, [])
                        self.assertEqual(watermark_before_holder_release, watermark_before)
                        self.assertEqual(watermark_reads_before_holder_release, 0)
                        self.assertEqual(reads_before_holder_release, 0)
                        self.assertEqual(holder_result["result"][0], 0, holder_result)
                        self.assertIn("wrote: ", holder_result["result"][1])
                        self.assertEqual(read_store.call_count, 3)
                        self.assertEqual(read_watermark.call_count, 1)
        self.assertEqual([path.name for path in self.folders()], ["2026-12-13T090000Z"])
        self.assertTrue(self.watermark_path().is_file())

    def test_refuses_manual_digest_when_digest_lock_is_held(self):
        lock_path = self.out_root() / "session-rem" / "digest.lock"
        lock_path.parent.mkdir(parents=True)
        watermark = self.write_watermark("2026-11-25T12:00:00+00:00")
        before = watermark.read_bytes()
        contender_started = threading.Event()
        contender_result = {}

        def run_contender():
            contender_started.set()
            contender_result["result"] = run_main(self.base_argv())

        with lock_path.open("a+", encoding="utf-8") as holder:
            fcntl.flock(holder.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            contender = threading.Thread(target=run_contender)
            completed_while_held = False
            try:
                with mock.patch.object(sd, "read_store", wraps=sd.read_store) as read_store:
                    contender.start()
                    self.assertTrue(contender_started.wait(timeout=5))
                    contender.join(timeout=1)
                    completed_while_held = not contender.is_alive()
                    if completed_while_held:
                        self.assertEqual(self.folders(), [])
                        self.assertEqual(watermark.read_bytes(), before)
                        read_store.assert_not_called()
            finally:
                fcntl.flock(holder.fileno(), fcntl.LOCK_UN)
                if contender.ident is not None:
                    contender.join(timeout=5)
            self.assertFalse(contender.is_alive(), "manual contender did not finish after lock release")
            self.assertTrue(completed_while_held, "manual contender waited for the held lock")
        rc, _, err = contender_result["result"]
        self.assertEqual(rc, 1, err)
        self.assertIn("digest lock", err)
        rc, _, err = run_main(self.base_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual([path.name for path in self.folders()], ["2026-11-25T180000Z"])
        self.assertTrue((self.folders()[0] / "digest.md").is_file())
        self.assertEqual(watermark.read_bytes(), before)

    def test_refuses_symlinked_digest_lock_before_reading_state(self):
        now = utc_moment(2026, 12, 13, 9)
        watermark = self.write_watermark("2026-12-13T06:00:00+00:00")
        before = watermark.read_bytes()
        lock_path = watermark.parent / "digest.lock"
        lock_path.symlink_to(watermark)

        with mock.patch.object(sd, "_utc_now", return_value=now):
            with mock.patch.object(sd, "read_store", wraps=sd.read_store) as read_store:
                with mock.patch.object(sd, "_read_watermark", wraps=sd._read_watermark) as read_watermark:
                    rc, _, err = run_main(self.default_argv())

        self.assertEqual(rc, 1, err)
        self.assertIn("must not be a symlink", err)
        self.assertEqual(watermark.read_bytes(), before)
        self.assertEqual(self.folders(), [])
        read_store.assert_not_called()
        read_watermark.assert_not_called()

    def test_refuses_distill_before_reading_day_folders_when_digest_lock_is_held(self):
        now_date = date(2026, 12, 13)
        lock_path = self.out_root() / "session-rem" / "digest.lock"
        lock_path.parent.mkdir(parents=True)
        day_folder = lock_path.parent / "2026-12-13T090000Z"
        day_folder.mkdir()
        (day_folder / "records.jsonl").write_text("", encoding="utf-8")

        with lock_path.open("a+", encoding="utf-8") as holder:
            fcntl.flock(holder.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = {}
            completed = threading.Event()
            contender = None

            def run_distill():
                result["value"] = run_main([
                    "distill",
                    "--facts", str(self.facts_path()),
                    "--out-root", str(self.out_root()),
                ])
                completed.set()

            try:
                with mock.patch.object(sd, "_read_day_records") as read_day_records:
                    with mock.patch.object(sd, "write_monthly_report") as write_report:
                        with mock.patch.object(sd, "_utc_today", return_value=now_date):
                            contender = threading.Thread(target=run_distill, daemon=True)
                            contender.start()
                            completed_while_held = completed.wait(timeout=5)
            finally:
                fcntl.flock(holder.fileno(), fcntl.LOCK_UN)
                if contender is not None:
                    contender.join(timeout=5)

            self.assertIsNotNone(contender)
            self.assertFalse(contender.is_alive(), "distill contender did not terminate")
            self.assertTrue(completed_while_held, "distill did not refuse while the lock was held")
            rc, _, err = result["value"]
            self.assertEqual(rc, 1, err)
            self.assertIn("digest lock is held", err)
            read_day_records.assert_not_called()
            write_report.assert_not_called()
            self.assertFalse((lock_path.parent / "monthly").exists())

        with mock.patch.object(sd, "_utc_today", return_value=now_date):
            rc, _, err = run_main([
                "distill",
                "--facts", str(self.facts_path()),
                "--out-root", str(self.out_root()),
            ])
        self.assertEqual(rc, 0, err)
        self.assertTrue((lock_path.parent / "monthly" / now_date.isoformat() / "candidates.md").is_file())

    def test_refuses_digest_when_lock_acquisition_fails(self):
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            with mock.patch.object(sd.fcntl, "flock", side_effect=OSError("lock unavailable")):
                with mock.patch.object(sd, "read_store", wraps=sd.read_store) as read_store:
                    rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 1, err)
        self.assertIn("digest lock", err)
        self.assertEqual(self.folders(), [])
        self.assertFalse(self.watermark_path().exists())
        read_store.assert_not_called()

    def test_since_last_run_uses_watermark_and_current_time(self):
        self.write_watermark("2026-12-13T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, out, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual([path.name for path in self.folders()], ["2026-12-13T090000Z"])
        self.assertIn("wrote: ", out)
        coverage = json.loads((self.folders()[0] / "coverage.json").read_text(encoding="utf-8"))
        self.assertEqual(coverage[0]["window_start"], "2026-12-13T06:00:00+00:00")
        self.assertEqual(coverage[0]["window_end"], "2026-12-13T09:00:00+00:00")

    def test_default_runs_in_same_second_do_not_replace_a_day_folder(self):
        watermark = self.write_watermark("2026-12-13T06:00:00+00:00")
        times = [
            utc_moment(2026, 12, 13, 9, 0, 0, 100_000),
            utc_moment(2026, 12, 13, 9, 0, 0, 900_000),
            utc_moment(2026, 12, 13, 9, 0, 1, 100_000),
        ]
        with mock.patch.object(sd, "_utc_now", side_effect=lambda: sd._second_precision(times.pop(0))):
            first = run_main(self.default_argv())
            first_watermark = watermark.read_bytes()
            first_folders = self.folders()
            second = run_main(self.default_argv())
            second_watermark = watermark.read_bytes()
            second_folders = self.folders()
            third = run_main(self.default_argv())

        self.assertEqual(first[0], 0, first[2])
        self.assertIn("wrote: ", first[1])
        self.assertEqual([path.name for path in first_folders], ["2026-12-13T090000Z"])
        self.assertEqual(second[0], 0, second[2])
        self.assertNotIn("wrote: ", second[1])
        self.assertEqual(second_folders, first_folders)
        self.assertEqual(second_watermark, first_watermark)
        self.assertEqual(third[0], 0, third[2])
        self.assertIn("wrote: ", third[1])
        self.assertEqual(
            [path.name for path in self.folders()],
            ["2026-12-13T090000Z", "2026-12-13T090001Z"],
        )

    def test_since_last_run_rejects_manual_boundaries_with_usage_error(self):
        for boundary in ("--start", "--end"):
            with self.subTest(boundary=boundary):
                rc, _, err = run_main(self.default_argv() + [boundary, "2026-12-13T00:00:00Z"])
                self.assertEqual(rc, 2)
                self.assertIn("usage:", err)
                self.assertFalse((self.out_root() / "session-rem").exists())

    def test_three_day_backlog_caps_at_three_complete_windows(self):
        self.write_watermark("2026-12-10T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, out, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual(
            [path.name for path in self.folders()],
            ["2026-12-11T060000Z", "2026-12-12T060000Z", "2026-12-13T060000Z"],
        )
        self.assertEqual(out.count("wrote: "), 3)
        self.assertEqual(json.loads(self.watermark_path().read_text())["covered_until"], "2026-12-13T06:00:00+00:00")

    def test_remainder_under_one_hour_joins_the_previous_window(self):
        self.write_watermark("2026-12-12T08:30:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, out, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual([path.name for path in self.folders()], ["2026-12-13T090000Z"])
        text = (self.folders()[0] / "digest.md").read_text(encoding="utf-8")
        self.assertIn("window: 2026-12-12T08:30:00+00:00 .. 2026-12-13T09:00:00+00:00", text)

    def test_subhour_remainder_after_window_cap_joins_third_window(self):
        start = utc_moment(2026, 12, 1, 0)
        windows = sd._windows(start, start + sd.timedelta(hours=72, minutes=30))
        self.assertEqual(len(windows), 3)
        self.assertEqual(windows[-1], (start + sd.timedelta(hours=48), start + sd.timedelta(hours=72, minutes=30)))

    def test_first_run_uses_configured_hours_and_ignores_existing_day_folders(self):
        root = self.out_root() / "session-rem"
        old = root / "2026-12-12T090000Z"
        old.mkdir(parents=True)
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, _, err = run_main(self.default_argv("session_rem_window_hours = 48"))
        self.assertEqual(rc, 0, err)
        self.assertEqual([path.name for path in self.folders()], ["2026-12-12T090000Z", "2026-12-13T090000Z"])
        self.assertEqual(json.loads(self.watermark_path().read_text())["covered_until"], "2026-12-13T09:00:00+00:00")

    def test_first_run_falls_back_to_24_hours(self):
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        text = (self.folders()[0] / "digest.md").read_text(encoding="utf-8")
        self.assertIn("window: 2026-12-12T09:00:00+00:00 .. 2026-12-13T09:00:00+00:00", text)

    def test_catch_up_limit_adds_gap_line_and_exact_limit_does_not(self):
        now = utc_moment(2026, 12, 13, 9)
        self.write_watermark("2026-11-19T09:00:00+00:00")
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        text = (self.folders()[0] / "digest.md").read_text(encoding="utf-8")
        self.assertIn("gap: 2026-11-19T09:00:00+00:00 .. 2026-11-29T09:00:00+00:00", text)
        coverage = json.loads((self.folders()[0] / "coverage.json").read_text(encoding="utf-8"))
        self.assertEqual(coverage[0]["window_start"], "2026-11-29T09:00:00+00:00")

        shutil.rmtree(self.out_root() / "session-rem")
        self.write_watermark("2026-11-29T09:00:00+00:00")
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        text = (self.folders()[0] / "digest.md").read_text(encoding="utf-8")
        self.assertNotIn("gap:", text)
        coverage = json.loads((self.folders()[0] / "coverage.json").read_text(encoding="utf-8"))
        self.assertEqual(coverage[0]["window_start"], "2026-11-29T09:00:00+00:00")

    def test_invalid_watermark_is_rejected_without_writes_or_replacement(self):
        now = utc_moment(2026, 12, 13, 9)
        invalid = [
            "not json\n",
            '{"held_runs": 0}\n',
            '{"covered_until": "2026-12-12T09:00:00Z", "held_runs": true}\n',
            '{"covered_until": "2026-12-12T09:00:00Z", "held_runs": 3}\n',
            '{"covered_until": "2026-12-13T10:00:00Z", "held_runs": 0}\n',
        ]
        for original in invalid:
            with self.subTest(original=original):
                path = self.watermark_path()
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(original, encoding="utf-8")
                with mock.patch.object(sd, "_utc_now", return_value=now):
                    rc, _, err = run_main(self.default_argv())
                self.assertEqual(rc, 1)
                self.assertIn(str(path), err)
                self.assertEqual(path.read_text(encoding="utf-8"), original)
                self.assertEqual(self.folders(), [])
                shutil.rmtree(path.parent)

    def test_manual_run_never_reads_or_changes_watermark(self):
        path = self.write_watermark("2026-12-12T09:00:00+00:00", held_runs=1)
        before = path.read_bytes()
        argv = self.base_argv(start="2026-12-12T10:00:00Z", end="2026-12-12T11:00:00Z")
        rc, _, err = run_main(argv)
        self.assertEqual(rc, 0, err)
        self.assertEqual(path.read_bytes(), before)
        shutil.rmtree(self.out_root() / "session-rem")
        rc, _, err = run_main(argv)
        self.assertEqual(rc, 0, err)
        self.assertFalse(path.exists())

    def test_card_keeps_all_sixty_asks_and_cuts_each_to_two_thousand(self):
        record = make_record("codex", "many-asks", "2026-12-12T09:00:00Z", asks=[sd.cut_message("x" * (2000 + i)) for i in range(60)])
        rendered = "\n".join(sd.render_card(record))
        self.assertEqual(rendered.count("x" * 2000), 60)
        self.assertNotIn("x" * 2001, rendered)

    def test_second_window_store_failure_holds_and_does_not_read_third(self):
        self.write_watermark("2026-12-10T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        seen = []
        def fake_read(paths, start, end):
            seen.append((start, end))
            outcome = sd.StoreOutcome("codex", self.tmp / "codex", unreadable=True)
            if start == utc_moment(2026, 12, 11, 6):
                return [make_outcome("zcode"), outcome, make_outcome("claude-code")]
            return [make_outcome("zcode"), make_outcome("codex"), make_outcome("claude-code")]
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(sd, "_read_window", side_effect=fake_read):
            rc, out, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(seen), 2)
        self.assertEqual(len(self.folders()), 2)
        self.assertIn("held:", (self.folders()[-1] / "digest.md").read_text())
        self.assertEqual(json.loads(self.watermark_path().read_text()), {"covered_until": "2026-12-11T06:00:00+00:00", "held_runs": 1})

    def test_store_failure_hold_limit_then_gap_or_clear(self):
        now = utc_moment(2026, 12, 13, 9)
        self.write_watermark("2026-12-13T06:00:00+00:00", held_runs=0)
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(sd, "_read_window", side_effect=self._always_failure):
            for expected_held in (1, 2):
                rc, _, err = run_main(self.default_argv())
                self.assertEqual(rc, 0, err)
                self.assertEqual(json.loads(self.watermark_path().read_text())["held_runs"], expected_held)
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        final = json.loads(self.watermark_path().read_text())
        self.assertEqual(final["covered_until"], "2026-12-13T09:00:00+00:00")
        self.assertEqual(final["held_runs"], 0)
        self.assertIn("gap:", (self.folders()[-1] / "digest.md").read_text())

    def test_failure_cleared_on_second_run_advances_without_gap(self):
        self.write_watermark("2026-12-13T06:00:00+00:00", held_runs=1)
        now = utc_moment(2026, 12, 13, 9)
        count = [0]
        def fail_then_clear(paths, start, end):
            count[0] += 1
            codex = sd.StoreOutcome("codex", self.tmp / "codex", unreadable=True) if count[0] == 1 else make_outcome("codex")
            return [make_outcome("zcode"), codex, make_outcome("claude-code")]
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(sd, "_read_window", side_effect=fail_then_clear):
            first_rc, _, first_err = run_main(self.default_argv())
            second_rc, _, second_err = run_main(self.default_argv())
        self.assertEqual((first_rc, second_rc), (0, 0), first_err + second_err)
        self.assertEqual(json.loads(self.watermark_path().read_text()), {"covered_until": "2026-12-13T09:00:00+00:00", "held_runs": 0})
        self.assertNotIn("gap:", (self.folders()[0] / "digest.md").read_text())

    def test_one_unreadable_session_does_not_hold_watermark(self):
        self.write_watermark("2026-12-13T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        def one_entry_unreadable(paths, start, end):
            outcome = make_outcome("codex", not_readable=1)
            return [make_outcome("zcode"), outcome, make_outcome("claude-code")]
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(sd, "_read_window", side_effect=one_entry_unreadable):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(self.watermark_path().read_text())["covered_until"], "2026-12-13T09:00:00+00:00")
        self.assertEqual(json.loads(self.watermark_path().read_text())["held_runs"], 0)

    def _always_failure(self, paths, start, end):
        return [make_outcome("zcode"), sd.StoreOutcome("codex", self.tmp / "codex", unreadable=True), make_outcome("claude-code")]

    def test_absent_store_does_not_hold_watermark(self):
        self.write_watermark("2026-12-10T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        def fake_read(paths, start, end):
            return [make_outcome("zcode"), make_outcome("codex", missing=True), make_outcome("claude-code")]
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(sd, "_read_window", side_effect=fake_read):
            rc, out, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(self.folders()), 3)
        self.assertEqual(json.loads(self.watermark_path().read_text()), {"covered_until": "2026-12-13T06:00:00+00:00", "held_runs": 0})

    def test_third_window_write_failure_keeps_first_two_and_watermark(self):
        self.write_watermark("2026-12-10T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        original = sd.run_digest
        def fail_third(root, start, end, outcomes, **kwargs):
            if start == utc_moment(2026, 12, 12, 6):
                raise OSError("write failed")
            return original(root, start, end, outcomes, **kwargs)
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(sd, "run_digest", side_effect=fail_third):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 1)
        self.assertEqual(len(self.folders()), 2)
        self.assertEqual(json.loads(self.watermark_path().read_text())["covered_until"], "2026-12-12T06:00:00+00:00")

    def test_existing_unlistable_store_is_unreadable(self):
        root = self.tmp / "codex"
        root.mkdir()
        with mock.patch.object(sd.os, "scandir", side_effect=PermissionError("denied")):
            outcome = sd.read_store("codex", root, sd.read_codex, utc_moment(2026, 12, 12), utc_moment(2026, 12, 13))
        self.assertTrue(outcome.unreadable)
        self.assertIn("store unreadable", outcome.line())
        plain = self.tmp / "plain-file"
        plain.write_text("x")
        outcome = sd.read_store("claude-code", plain, sd.read_claude_code, utc_moment(2026, 12, 12), utc_moment(2026, 12, 13))
        self.assertTrue(outcome.unreadable)

    def test_uninspectable_nonmatching_entry_makes_store_unreadable(self):
        root = self.tmp / "codex"
        root.mkdir()

        class UninspectableEntry:
            name = "nested-data"
            path = str(root / name)

            def is_dir(self, follow_symlinks=False):
                raise PermissionError("metadata denied")

        class Entries:
            def __enter__(self):
                return iter([UninspectableEntry()])

            def __exit__(self, *_args):
                return False

        with mock.patch.object(sd.os, "scandir", return_value=Entries()):
            outcome = sd.read_store("codex", root, sd.read_codex, utc_moment(2026, 12, 12), utc_moment(2026, 12, 13))
        self.assertTrue(outcome.unreadable)
        self.assertIn("store unreadable", outcome.line())

    def test_linked_worktree_primary_root_is_refused_when_not_ignored(self):
        primary = self.tmp / "primary"
        linked = self.tmp / "linked"
        primary.mkdir()
        linked.mkdir()
        (primary / "tracked.txt").write_text("x")
        git_env = {
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_SYSTEM": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        with mock.patch.dict(os.environ, git_env):
            init = subprocess.run(["git", "init", "-q"], cwd=primary, capture_output=True)
        self.assertEqual(init.returncode, 0, init.stderr)
        original_run = subprocess.run
        def fake_git(command, *args, **kwargs):
            if command[:3] == ["git", "worktree", "list"]:
                return subprocess.CompletedProcess(command, 0, f"worktree {primary}\nHEAD abc\n\nworktree {linked}\nHEAD def\n".encode(), b"")
            return original_run(command, *args, **kwargs)
        argv = [
            "digest", "--since-last-run", "--facts", str(self.facts_path()), "--out-root", "metrics",
            "--zcode-db", str(self.tmp / "z"), "--codex-dir", str(self.tmp / "c"), "--claude-dir", str(self.tmp / "cc"),
        ]
        with mock.patch.dict(os.environ, git_env), \
             mock.patch.object(sd, "find_repo_root", return_value=linked), \
             mock.patch.object(sd.subprocess, "run", side_effect=fake_git), \
             mock.patch.object(sd, "_utc_now", return_value=utc_moment(2026, 12, 13, 9)):
            rc, _, err = run_main(argv)
        self.assertEqual(rc, 1)
        self.assertIn("refusing", err)
        self.assertIn(str(primary / "metrics"), err)
        self.assertFalse((primary / "metrics" / "session-rem").exists())

    def test_coverage_is_a_list_with_utc_window_bounds(self):
        self.write_watermark("2026-12-13T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        coverage = json.loads((self.folders()[0] / "coverage.json").read_text())
        self.assertIsInstance(coverage, list)
        self.assertTrue(all(entry["window_start"] == "2026-12-13T06:00:00+00:00" for entry in coverage))
        self.assertTrue(all(entry["window_end"] == "2026-12-13T09:00:00+00:00" for entry in coverage))

    def test_marker_removed_after_rewrite_and_marker_delete_failure_is_named(self):
        self.write_watermark("2026-12-13T06:00:00+00:00")
        now = utc_moment(2026, 12, 13, 9)
        folder = self.out_root() / "session-rem" / "2026-12-13T090000Z"
        folder.mkdir(parents=True)
        (folder / "consolidated").touch()
        with mock.patch.object(sd, "_utc_now", return_value=now):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 0, err)
        self.assertFalse((folder / "consolidated").exists())
        self.write_watermark("2026-12-13T06:00:00+00:00")
        (folder / "consolidated").touch()
        original_unlink = Path.unlink
        def fail_marker(path, *args, **kwargs):
            if path.name == "consolidated":
                raise OSError("marker locked")
            return original_unlink(path, *args, **kwargs)
        with mock.patch.object(sd, "_utc_now", return_value=now), mock.patch.object(Path, "unlink", fail_marker):
            rc, _, err = run_main(self.default_argv())
        self.assertEqual(rc, 1)
        self.assertIn(str(folder), err)
        self.assertTrue((folder / "consolidated").exists())

    def test_failed_replace_preserves_old_folder_and_consolidated_marker(self):
        folder = self.out_root() / "session-rem" / sd.window_stem(WINDOW_END)
        folder.mkdir(parents=True)
        old_payloads = {"digest.md": "old digest\n", "records.jsonl": "old records\n", "coverage.json": "[]\n"}
        for name, payload in old_payloads.items():
            (folder / name).write_text(payload)
        marker = folder / "consolidated"
        marker.write_text("")
        original_replace = os.replace
        failed = [False]
        def fail_new_digest(source, destination):
            if Path(destination) == folder / "digest.md" and str(source).endswith(".digest.md.tmp") and not failed[0]:
                failed[0] = True
                raise OSError("replace refused")
            return original_replace(source, destination)
        outcomes = [make_outcome(agent) for agent in sd.AGENT_ORDER]
        with mock.patch.object(sd.os, "replace", side_effect=fail_new_digest):
            with self.assertRaises(OSError):
                sd.run_digest(self.out_root(), WINDOW_START, WINDOW_END, outcomes)
        self.assertTrue(marker.exists())
        for name, payload in old_payloads.items():
            self.assertEqual((folder / name).read_text(), payload)


if __name__ == "__main__":
    unittest.main()
