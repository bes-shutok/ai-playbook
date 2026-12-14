#!/usr/bin/env python3
"""Task 7 tests for the monthly distill command of the session digest reader.

Covers the 30-day window derived from day-folder dates, ignoring the
non-dated sibling folders (monthly and friction-audit), the three computed
candidate classes (same-ask, command-sequence, correction), the evidence
bar at its exact boundary (3 distinct sessions on 2 distinct days), the
monthly report layout including the no-candidates body and unreadable day
folder handling, atomic replace writes, and the distill CLI contract.

All fixtures are invented saved daily records written under temporary
directories; no real session text is used.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import session_digest as sd


TODAY = date(2026, 11, 28)


def run_main(argv):
    """Run main() with captured streams; an argparse SystemExit becomes a code."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = sd.main(list(argv))
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 1
    return rc, out.getvalue(), err.getvalue()


def make_saved_record(agent, session_id, *, asks=(), commands=(), start=None):
    """One saved common session record dict as records.jsonl stores it."""
    return {
        "agent": agent,
        "session_id": session_id,
        "parent_id": None,
        "project_dir": "/proj/demo",
        "start": start,
        "end": start,
        "asks": list(asks),
        "last_outcome": "done",
        "tool_failures": [],
        "turn_count": len(asks),
        "commands": list(commands),
        "head_text": list(asks),
        "tail_text": [],
    }


def write_day_records(out_root: Path, day: date | str, records) -> Path:
    """Create a saved day folder with records.jsonl under <out_root>/session-rem/<day>/."""
    day_name = day.isoformat() if isinstance(day, date) else str(day)
    day_dir = Path(out_root) / "session-rem" / day_name
    day_dir.mkdir(parents=True, exist_ok=True)
    for record in records:
        if record.get("start") is None:
            record["start"] = f"{day_name[:10]}T09:00:00+00:00"
    lines = [json.dumps(record, ensure_ascii=False) for record in records]
    payload = ("\n".join(lines) + "\n") if lines else ""
    (day_dir / "records.jsonl").write_text(payload, encoding="utf-8")
    return day_dir


def write_window(day_dir: Path, start: str, end: str) -> None:
    (day_dir / "coverage.json").write_text(json.dumps([
        {"window_start": start, "window_end": end},
    ]), encoding="utf-8")


def days_covered_line(report_text: str) -> str:
    """Extract the single days covered metadata line from candidates.md."""
    matches = [line for line in report_text.splitlines() if "days covered" in line]
    assert len(matches) == 1, f"expected one days covered line, got {matches!r}"
    return matches[0]


def candidates_body_lines(report_text: str) -> list[str]:
    """Non-blank lines under the ## Candidates heading."""
    lines = report_text.splitlines()
    start = lines.index("## Candidates") + 1
    return [line for line in lines[start:] if line.strip()]


class TempDirCase(unittest.TestCase):
    """A fresh temporary directory per test, outside any repository."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="session-rem-t7-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # Pop the ambient GIT_DIR family so every main() run's git probes
        # cannot bind to an ambient repository; each popped name is restored
        # on teardown (r2 testing F1).
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)

    def out_root(self) -> Path:
        return self.tmp / "out"

    def report_path(self, report_day: date = TODAY) -> Path:
        return self.out_root() / "session-rem" / "monthly" / report_day.isoformat() / "candidates.md"


class WindowAndFoldersTests(TempDirCase):
    """The 30-day window from day-folder dates and non-dated sibling exclusions."""

    def test_reads_only_last_30_days_from_40_day_spread_and_reports_days_covered(self):
        old_ask = "Verify the legacy archive checksum before rotating backups"
        in_ask = "Review the deployment checklist before tagging a release"

        # 40-day spread: outside-window days carry old_ask (enough to pass if read)
        # plus a corrupt day folder that must never be touched or named unreadable.
        write_day_records(self.out_root(), TODAY - timedelta(days=39), [
            make_saved_record("zcode", "old-1", asks=[old_ask]),
            make_saved_record("codex", "old-2", asks=[old_ask]),
        ])
        corrupt_old = self.out_root() / "session-rem" / (TODAY - timedelta(days=35)).isoformat()
        corrupt_old.mkdir(parents=True, exist_ok=True)
        (corrupt_old / "records.jsonl").write_text("{not valid json\n", encoding="utf-8")

        # Exact outer boundary: today - 30 is the 31st day back -> outside window.
        write_day_records(self.out_root(), TODAY - timedelta(days=30), [
            make_saved_record("claude-code", "old-3", asks=[old_ask]),
        ])

        # Future folder: after today -> outside window.
        write_day_records(self.out_root(), TODAY + timedelta(days=1), [
            make_saved_record("zcode", "future-1", asks=[old_ask]),
        ])

        # Exact inner boundaries: today - 29 (day 1 of 30) through today (day 30 of 30).
        write_day_records(self.out_root(), TODAY - timedelta(days=29), [
            make_saved_record("zcode", "in-1", asks=[in_ask]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=10), [
            make_saved_record("codex", "in-2", asks=[in_ask]),
        ])
        write_day_records(self.out_root(), TODAY, [
            make_saved_record("claude-code", "in-3", asks=[in_ask]),
        ])

        report = sd.run_distill(self.out_root(), today=TODAY)
        self.assertEqual(report, self.report_path(TODAY))
        text = report.read_text(encoding="utf-8")

        covered = days_covered_line(text)
        self.assertIn("3 of 30", covered)
        self.assertNotIn((TODAY - timedelta(days=35)).isoformat(), covered)
        self.assertNotIn("unreadable", covered)

        self.assertIn(in_ask, text)
        self.assertNotIn(old_ask, text)

    def test_ignores_monthly_and_friction_audit_sibling_folders(self):
        session_rem_dir = self.out_root() / "session-rem"
        # Populate both sibling folders with non-digest content and broken files.
        prior_monthly = session_rem_dir / "monthly" / "2026-10-28"
        prior_monthly.mkdir(parents=True, exist_ok=True)
        (prior_monthly / "candidates.md").write_text("no candidates\n", encoding="utf-8")
        (session_rem_dir / "monthly" / "records.jsonl").write_text("{broken\n", encoding="utf-8")

        friction_dir = session_rem_dir / "friction-audit"
        friction_dir.mkdir(parents=True, exist_ok=True)
        (friction_dir / "digest.md").write_text("# friction\n", encoding="utf-8")
        (friction_dir / "records.jsonl").write_text("{broken\n", encoding="utf-8")

        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "z-1", asks=["one short ask"]),
        ])

        report = sd.run_distill(self.out_root(), today=TODAY)
        text = report.read_text(encoding="utf-8")
        covered = days_covered_line(text)
        self.assertIn("1 of 30", covered)
        self.assertNotIn("monthly", covered)
        self.assertNotIn("friction-audit", covered)
        self.assertNotIn("unreadable", covered)
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_empty_records_day_folder_counts_as_covered(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [])
        report = sd.run_distill(self.out_root(), today=TODAY)
        text = report.read_text(encoding="utf-8")
        covered = days_covered_line(text)
        self.assertIn("1 of 30", covered)
        self.assertNotIn("unreadable", covered)
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_missing_session_rem_dir_succeeds_with_zero_days_covered(self):
        report = sd.run_distill(self.out_root(), today=TODAY)
        self.assertTrue(report.is_file())
        text = report.read_text(encoding="utf-8")
        self.assertIn("0 of 30", days_covered_line(text))
        self.assertEqual(candidates_body_lines(text), ["no candidates"])


class CandidateClassesTests(TempDirCase):
    """The three mechanically computed candidate classes and their normalizations."""

    def test_same_ask_class_matches_normalized_asks_at_least_40_chars(self):
        day_a = TODAY - timedelta(days=3)
        day_b = TODAY - timedelta(days=1)

        # Same ask with differing case, punctuation, and whitespace (>= 40 chars normalized).
        ask_v1 = "Check the staging deployment status before tagging release!"
        ask_v2 = "  check  the staging-deployment status, before tagging release? "
        ask_v3 = "CHECK THE STAGING DEPLOYMENT STATUS BEFORE TAGGING RELEASE."

        # Exact length boundary: 39 chars fails, 40 chars passes. The third
        # probe is raw 42 but normalized 39, so a raw-length implementation
        # that skips normalization fails here.
        ask_39 = "a" * 39
        ask_40 = "b" * 40
        ask_raw42_norm39 = "c" * 39 + "!!!"

        write_day_records(self.out_root(), day_a, [
            make_saved_record("zcode", "s-1", asks=[ask_v1, ask_39, ask_40, ask_raw42_norm39]),
            make_saved_record("codex", "s-2", asks=[ask_v2, ask_39, ask_40, ask_raw42_norm39]),
        ])
        write_day_records(self.out_root(), day_b, [
            make_saved_record("claude-code", "s-3", asks=[ask_v3, ask_39, ask_40, ask_raw42_norm39]),
        ])

        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("- class: same-ask", text)
        self.assertIn(ask_v1, text)
        self.assertIn(ask_40, text)
        self.assertNotIn(ask_39, text)
        self.assertNotIn(ask_raw42_norm39, text)

    def test_command_sequence_class_matches_three_consecutive_normalized_commands(self):
        day_a = TODAY - timedelta(days=4)
        day_b = TODAY - timedelta(days=2)

        # Repeated 3-command sequence with varying digits and slash-bearing paths.
        # Session 2 embeds it after a lead-in command.
        write_day_records(self.out_root(), day_a, [
            make_saved_record("codex", "c-1", commands=[
                "git fetch origin",
                "git checkout feature/alpha-12",
                "pytest tests/test_v1.py -q",
            ]),
            make_saved_record("claude-code", "cc-1", commands=[
                "git status",
                "git fetch origin",
                "git checkout bugfix/beta-99",
                "pytest src/unit/test_v2.py -q",
            ]),
        ])
        write_day_records(self.out_root(), day_b, [
            make_saved_record("codex", "c-2", commands=[
                "git fetch origin",
                "git checkout chore/gamma-3",
                "pytest pkg/test_v3.py -q",
            ]),
        ])

        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("- class: command-sequence", text)
        self.assertIn("- count: 3", text)
        self.assertIn("- distinct sessions: 3", text)
        self.assertIn("- distinct days: 2", text)
        self.assertIn("claude-code, codex", text)
        self.assertIn("git fetch origin", text)

    def test_command_sequence_requires_consecutive_ordered_commands(self):
        day_a = TODAY - timedelta(days=4)
        day_b = TODAY - timedelta(days=2)

        # Non-consecutive in session 2 and reordered in session 3 -> no candidate.
        write_day_records(self.out_root(), day_a, [
            make_saved_record("codex", "c-1", commands=["cmd alpha", "cmd beta", "cmd gamma"]),
            make_saved_record("codex", "c-2", commands=["cmd alpha", "cmd spacer", "cmd beta", "cmd gamma"]),
        ])
        write_day_records(self.out_root(), day_b, [
            make_saved_record("codex", "c-3", commands=["cmd alpha", "cmd gamma", "cmd beta"]),
        ])

        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_correction_class_matches_marker_plus_next_three_words(self):
        day_a = TODAY - timedelta(days=3)
        day_b = TODAY - timedelta(days=1)

        # All three share marker "dont" + next three words "edit the plan",
        # with different trailing words and apostrophe variation, and short (< 40 chars)
        # so only the correction class triggers (not same-ask).
        write_day_records(self.out_root(), day_a, [
            make_saved_record("zcode", "z-1", asks=["Don't edit the plan file here"]),
            make_saved_record("codex", "c-1", asks=["Dont edit the plan directly"]),
        ])
        write_day_records(self.out_root(), day_b, [
            make_saved_record("claude-code", "cc-1", asks=["don't edit the plan yet"]),
        ])

        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("- class: correction", text)
        self.assertNotIn("- class: same-ask", text)
        self.assertIn("- count: 3", text)
        self.assertIn("- distinct sessions: 3", text)
        self.assertIn("- distinct days: 2", text)
        self.assertIn("Don't edit the plan file here", text)

    def test_correction_markers_and_non_matching_shapes(self):
        # All ten markers produce a key when followed by at least three words.
        samples = {
            "no": "No, keep the old config file",
            "dont": "Don't push to the main branch",
            "do not": "Do not touch the lock file",
            "never": "Never run migrations without backup",
            "not": "Not that folder, use the worktree",
            "instead": "Instead of mocking, run real code",
            "stop": "Stop rewriting the whole index file",
            "wait": "Wait, verify the digest on disk",
            "wrong": "Wrong branch, switch back right now",
            "why": "Why did the runner skip tests?",
        }
        for marker, ask in samples.items():
            key = sd.correction_key(ask)
            self.assertIsNotNone(key, marker)
            self.assertTrue(key.startswith(marker + " "), f"{marker!r} -> {key!r}")

        # Negative cases: too few words after marker, prefix-only word, mid-sentence marker.
        self.assertIsNone(sd.correction_key("No, stop"))
        self.assertIsNone(sd.correction_key("Wait a second"))
        self.assertIsNone(sd.correction_key("Do not push"))
        self.assertIsNone(sd.correction_key("Nothing to change in this module"))
        self.assertIsNone(sd.correction_key("Stopped the background worker cleanly"))
        self.assertIsNone(sd.correction_key("Please never edit the plan file"))

    def test_all_three_classes_reported_together_in_one_run(self):
        day_a = TODAY - timedelta(days=5)
        day_b = TODAY - timedelta(days=2)
        ask = "Check the production error budget dashboard before merging changes"
        cmds_1 = ["git fetch origin", "git rebase origin/main-1", "pytest tests/t1.py"]
        cmds_2 = ["git fetch origin", "git rebase origin/main-2", "pytest tests/t2.py"]
        cmds_3 = ["git fetch origin", "git rebase origin/main-3", "pytest tests/t3.py"]

        write_day_records(self.out_root(), day_a, [
            make_saved_record("zcode", "z-1", asks=[ask, "Never force push the branch"], commands=cmds_1),
            make_saved_record("codex", "c-1", asks=[ask, "never force push the release"], commands=cmds_2),
        ])
        write_day_records(self.out_root(), day_b, [
            make_saved_record("claude-code", "cc-1", asks=[ask, "Never force push the tag"], commands=cmds_3),
        ])

        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("- class: same-ask", text)
        self.assertIn("- class: command-sequence", text)
        self.assertIn("- class: correction", text)


class EvidenceBarBoundaryTests(TempDirCase):
    """The evidence bar at its exact boundary: 3 distinct sessions on 2 distinct days."""

    ASK = "Generate the weekly status summary for all active milestones"

    def test_three_sessions_on_one_day_produces_no_candidate(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("zcode", "s-1", asks=[self.ASK]),
            make_saved_record("codex", "s-2", asks=[self.ASK]),
            make_saved_record("claude-code", "s-3", asks=[self.ASK]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_two_sessions_on_two_days_produces_no_candidate(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "s-1", asks=[self.ASK]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("codex", "s-2", asks=[self.ASK]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_two_sessions_on_one_day_produces_no_candidate(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("zcode", "s-1", asks=[self.ASK]),
            make_saved_record("codex", "s-2", asks=[self.ASK]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_three_sessions_on_two_days_produces_candidate(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "s-1", asks=[self.ASK]),
            make_saved_record("codex", "s-2", asks=[self.ASK]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("claude-code", "s-3", asks=[self.ASK]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("- class: same-ask", text)
        self.assertIn("- distinct sessions: 3", text)
        self.assertIn("- distinct days: 2", text)

    def test_same_session_across_multiple_days_counts_as_one_distinct_session(self):
        # One long-running session appearing in 3 day folders plus 1 other session
        # yields only 2 distinct sessions -> must not pass.
        write_day_records(self.out_root(), TODAY - timedelta(days=3), [
            make_saved_record("zcode", "s-long", asks=[self.ASK]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "s-long", asks=[self.ASK]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("zcode", "s-long", asks=[self.ASK]),
            make_saved_record("codex", "s-other", asks=[self.ASK]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_same_session_id_on_different_agents_counts_as_distinct_sessions(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "shared-id", asks=[self.ASK]),
            make_saved_record("codex", "shared-id", asks=[self.ASK]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("claude-code", "shared-id", asks=[self.ASK]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("- distinct sessions: 3", text)


class ChildAndWindowTests(TempDirCase):
    def test_repeated_child_prompts_are_excluded_but_top_level_control_remains(self):
        child_ask = "Repeat this worker prompt across several different days"
        top_ask = "Review the deployment checklist before tagging a release"
        for offset in range(1, 4):
            day = TODAY - timedelta(days=offset)
            child = make_saved_record("codex", f"child-{offset}", asks=[child_ask])
            child["parent_id"] = "parent"
            write_day_records(self.out_root(), day, [
                child,
                make_saved_record("codex", f"top-{offset}", asks=[top_ask]),
            ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertIn("review the deployment checklist before tagging a release", text.lower())
        self.assertNotIn("repeat this worker prompt", text.lower())


class LatestFolderPerDateTests(TempDirCase):
    """Monthly distill resolves same-date folders by saved window bounds."""

    ASK = "Prepare the canary rollout checklist and verify metrics alerts"

    def distill_text(self):
        return sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")

    def test_non_overlapping_timestamped_folders_same_date_are_both_read(self):
        day = TODAY - timedelta(days=3)
        other = TODAY - timedelta(days=2)
        early = f"{day.isoformat()}T060000Z"
        late = f"{day.isoformat()}T180000Z"
        write_day_records(self.out_root(), late, [
            make_saved_record(
                "claude-code", "late-1", asks=[self.ASK],
                start=f"{day.isoformat()}T17:00:00+00:00",
            ),
        ])
        write_day_records(self.out_root(), early, [
            make_saved_record("zcode", "early-1", asks=[self.ASK]),
            make_saved_record("codex", "early-2", asks=[self.ASK]),
        ])
        write_window(self.out_root() / "session-rem" / early,
                     f"{day.isoformat()}T00:00:00Z", f"{day.isoformat()}T12:00:00Z")
        write_window(self.out_root() / "session-rem" / late,
                     f"{day.isoformat()}T12:00:00Z", f"{day.isoformat()}T23:59:59Z")
        write_day_records(self.out_root(), other, [
            make_saved_record("zcode", "other-1", asks=[self.ASK]),
            make_saved_record("codex", "other-2", asks=[self.ASK]),
        ])
        text = self.distill_text()
        covered = days_covered_line(text)
        self.assertIn("2 of 30", covered)
        self.assertNotIn("superseded", covered)
        self.assertNotIn("unreadable", covered)
        self.assertNotIn("superseded by a later folder", covered)
        self.assertNotIn(late, covered)
        self.assertIn("early-1", text)
        self.assertIn("- count: 5", text)

    def test_overlapping_windows_keep_greater_end_then_folder_sort_tie(self):
        day = TODAY - timedelta(days=3)
        other = TODAY - timedelta(days=2)
        early = f"{day.isoformat()}T060000Z"
        late = f"{day.isoformat()}T180000Z"
        write_day_records(self.out_root(), early, [
            make_saved_record("zcode", "early-a", asks=[self.ASK]),
            make_saved_record("codex", "early-b", asks=[self.ASK]),
        ])
        write_window(self.out_root() / "session-rem" / early,
                     f"{day.isoformat()}T00:00:00Z", f"{day.isoformat()}T18:00:00Z")
        write_day_records(self.out_root(), late, [
            make_saved_record(
                "claude-code", "late", asks=[self.ASK],
                start=f"{day.isoformat()}T17:00:00+00:00",
            ),
        ])
        write_window(self.out_root() / "session-rem" / late,
                     f"{day.isoformat()}T16:00:00Z", f"{day.isoformat()}T18:00:00Z")
        write_day_records(self.out_root(), other, [
            make_saved_record("zcode", "other-a", asks=[self.ASK]),
            make_saved_record("codex", "other-b", asks=[self.ASK]),
        ])
        text = self.distill_text()
        self.assertIn("- count: 3", text)
        self.assertNotIn("early-a", text)
        self.assertIn("late", text)
        self.assertIn(
            f"overlapping day folders omitted from the largest non-overlapping set: {early}", text
        )

    def test_overlap_chain_keeps_two_non_overlapping_outer_windows(self):
        day = TODAY - timedelta(days=3)
        other = TODAY - timedelta(days=2)
        folders = (
            ("outer-early", f"{day.isoformat()}T000000Z", "00:00:00", "06:00:00", "03"),
            ("middle", f"{day.isoformat()}T050000Z", "05:00:00", "10:00:00", "07"),
            ("outer-late", f"{day.isoformat()}T090000Z", "09:00:00", "12:00:00", "11"),
        )
        for session_id, folder_name, start, end, record_hour in folders:
            folder = write_day_records(self.out_root(), folder_name, [
                make_saved_record(
                    "codex", session_id, asks=[self.ASK],
                    start=f"{day.isoformat()}T{record_hour}:00:00+00:00",
                ),
            ])
            write_window(
                folder,
                f"{day.isoformat()}T{start}Z",
                f"{day.isoformat()}T{end}Z",
            )
        write_day_records(self.out_root(), other, [
            make_saved_record("zcode", "other-a", asks=[self.ASK]),
            make_saved_record("codex", "other-b", asks=[self.ASK]),
        ])

        text = self.distill_text()

        self.assertIn("outer-early", text)
        self.assertIn("outer-late", text)
        self.assertNotIn("middle", text)
        self.assertIn(
            "overlapping day folders omitted from the largest non-overlapping set: "
            f"{day.isoformat()}T050000Z",
            days_covered_line(text),
        )
        self.assertIn("- count: 4", text)

    def test_late_legacy_folder_does_not_defeat_larger_bounded_set(self):
        day = TODAY - timedelta(days=3)
        other = TODAY - timedelta(days=2)
        early = f"{day.isoformat()}T060000Z"
        late = f"{day.isoformat()}T120000Z"
        legacy = f"{day.isoformat()}T230000Z"
        for folder_name, start, end, session_id, record_hour in (
            (early, "00:00:00", "06:00:00", "bounded-early", "03"),
            (late, "06:00:00", "12:00:00", "bounded-late", "09"),
        ):
            folder = write_day_records(self.out_root(), folder_name, [
                make_saved_record(
                    "codex", session_id, asks=[self.ASK],
                    start=f"{day.isoformat()}T{record_hour}:00:00+00:00",
                ),
            ])
            write_window(
                folder,
                f"{day.isoformat()}T{start}Z",
                f"{day.isoformat()}T{end}Z",
            )
        write_day_records(self.out_root(), legacy, [
            make_saved_record(
                "codex", "legacy-late", asks=[self.ASK],
                start=f"{day.isoformat()}T22:00:00+00:00",
            ),
        ])
        write_day_records(self.out_root(), other, [
            make_saved_record("zcode", "other-a", asks=[self.ASK]),
            make_saved_record("codex", "other-b", asks=[self.ASK]),
        ])

        text = self.distill_text()

        self.assertIn("bounded-early", text)
        self.assertIn("bounded-late", text)
        self.assertNotIn("legacy-late", text)
        self.assertIn(legacy, days_covered_line(text))
        self.assertIn("- count: 4", text)

    def test_days_covered_uses_record_start_date(self):
        record_day = TODAY - timedelta(days=4)
        for offset in (2, 3):
            record = make_saved_record("zcode", f"different-record-day-{offset}", asks=[self.ASK],
                                       start=f"{record_day.isoformat()}T09:00:00+00:00")
            write_day_records(self.out_root(), TODAY - timedelta(days=offset), [record])
        text = self.distill_text()
        self.assertEqual(days_covered_line(text), "- days covered: 1 of 30")

    def test_timestamped_beats_legacy_same_date(self):
        day = TODAY - timedelta(days=3)
        other = TODAY - timedelta(days=2)
        legacy = f"{day.isoformat()}T060000Z"
        write_day_records(self.out_root(), legacy, [
            make_saved_record(
                "zcode", "legacy-1", asks=[self.ASK],
                start=f"{day.isoformat()}T03:00:00+00:00",
            ),
            make_saved_record(
                "codex", "legacy-2", asks=[self.ASK],
                start=f"{day.isoformat()}T04:00:00+00:00",
            ),
        ])
        write_day_records(self.out_root(), f"{day.isoformat()}T120000Z", [
            make_saved_record(
                "claude-code", "new-1", asks=[self.ASK],
                start=f"{day.isoformat()}T12:00:00+00:00",
            ),
        ])
        write_window(self.out_root() / "session-rem" / f"{day.isoformat()}T120000Z",
                     f"{day.isoformat()}T10:00:00Z", f"{day.isoformat()}T18:00:00Z")
        write_day_records(self.out_root(), other, [
            make_saved_record("zcode", "other-1", asks=[self.ASK]),
            make_saved_record("codex", "other-2", asks=[self.ASK]),
        ])
        text = self.distill_text()
        covered = days_covered_line(text)
        self.assertIn("2 of 30", covered)
        self.assertIn(
            "overlapping day folders omitted from the largest non-overlapping set: "
            f"{day.isoformat()}", covered,
        )
        self.assertNotIn("unreadable", covered)
        self.assertNotIn("legacy-1", text)
        self.assertIn("- count: 3", text)

    def test_latest_unreadable_has_no_fallback_to_older_same_date(self):
        day = TODAY - timedelta(days=3)
        other = TODAY - timedelta(days=2)
        old = f"{day.isoformat()}T060000Z"
        bad = f"{day.isoformat()}T180000Z"
        write_day_records(self.out_root(), old, [
            make_saved_record("zcode", "old-1", asks=[self.ASK]),
            make_saved_record("codex", "old-2", asks=[self.ASK]),
        ])
        bad_dir = self.out_root() / "session-rem" / bad
        bad_dir.mkdir(parents=True)
        (bad_dir / "records.jsonl").write_text("{broken\n", encoding="utf-8")
        write_day_records(self.out_root(), other, [
            make_saved_record("zcode", "other-1", asks=[self.ASK]),
        ])
        text = self.distill_text()
        covered = days_covered_line(text)
        self.assertIn("1 of 30", covered)
        self.assertIn(f"unreadable day folders skipped: {bad}", covered)
        self.assertIn(
            "overlapping day folders omitted from the largest non-overlapping set: "
            f"{old}", covered,
        )
        self.assertNotIn("old-1", text)
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_legacy_only_corpus_output_is_unchanged(self):
        for offset, sid in ((3, "a"), (2, "b")):
            write_day_records(self.out_root(), TODAY - timedelta(days=offset), [
                make_saved_record("zcode", f"z-{sid}", asks=[self.ASK]),
                make_saved_record("codex", f"c-{sid}", asks=[self.ASK]),
            ])
        text = self.distill_text()
        self.assertEqual(days_covered_line(text), "- days covered: 2 of 30")
        self.assertNotIn("superseded", text)
        self.assertIn("- count: 4", text)
        self.assertIn("- distinct days: 2", text)


class ReportAndUnreadableTests(TempDirCase):
    """Report content, quote capping, no-candidates body, unreadable folders, atomic replace."""

    def test_report_lists_all_fields_and_caps_quotes_at_three(self):
        ask = "Audit the release notes against merged pull requests carefully"
        d1 = TODAY - timedelta(days=5)
        d2 = TODAY - timedelta(days=3)
        d3 = TODAY - timedelta(days=1)

        write_day_records(self.out_root(), d1, [
            make_saved_record("zcode", "z-1", asks=[ask, ask]),  # repeated twice in one session
        ])
        write_day_records(self.out_root(), d2, [
            make_saved_record("codex", "c-2", asks=[ask]),
            make_saved_record("zcode", "z-3", asks=[ask]),
        ])
        write_day_records(self.out_root(), d3, [
            make_saved_record("codex", "c-4", asks=[ask]),
        ])

        report = sd.run_distill(self.out_root(), today=TODAY)
        self.assertEqual(report, self.report_path(TODAY))
        text = report.read_text(encoding="utf-8")

        self.assertIn("- class: same-ask", text)
        self.assertIn("- count: 5", text)
        self.assertIn("- distinct sessions: 4", text)
        self.assertIn("- distinct days: 3", text)
        self.assertIn("- agents: codex, zcode", text)

        quote_lines = [line for line in text.splitlines() if line.startswith("  - [")]
        self.assertEqual(len(quote_lines), 3)
        # Each quote carries date, agent, session id, and source text.
        self.assertIn(d1.isoformat(), quote_lines[0])
        self.assertIn("zcode", quote_lines[0])
        self.assertIn("z-1", quote_lines[0])
        self.assertIn(ask, quote_lines[0])
        self.assertIn(d2.isoformat(), quote_lines[1])
        self.assertIn("codex", quote_lines[1])
        self.assertIn("c-2", quote_lines[1])
        self.assertIn(d2.isoformat(), quote_lines[2])
        self.assertIn("zcode", quote_lines[2])
        self.assertIn("z-3", quote_lines[2])

    def test_no_candidates_report_has_only_no_candidates_in_body(self):
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("zcode", "z-1", asks=["unique ask that never repeats anywhere else in logs"]),
        ])
        text = sd.run_distill(self.out_root(), today=TODAY).read_text(encoding="utf-8")
        self.assertEqual(candidates_body_lines(text), ["no candidates"])

    def test_unreadable_day_folders_skipped_and_named_in_days_covered_line(self):
        good_ask = "Prepare the canary rollout checklist and verify metrics alerts"
        d_good_1 = TODAY - timedelta(days=6)
        d_good_2 = TODAY - timedelta(days=5)
        d_missing_file = TODAY - timedelta(days=4)
        d_bad_json = TODAY - timedelta(days=3)
        d_null_asks = TODAY - timedelta(days=2)
        d_dir_as_file = TODAY - timedelta(days=1)

        write_day_records(self.out_root(), d_good_1, [
            make_saved_record("zcode", "z-1", asks=[good_ask]),
            make_saved_record("codex", "c-1", asks=[good_ask]),
        ])
        write_day_records(self.out_root(), d_good_2, [
            make_saved_record("claude-code", "cc-1", asks=[good_ask]),
        ])

        # 1. Day folder missing records.jsonl.
        (self.out_root() / "session-rem" / d_missing_file.isoformat()).mkdir(parents=True)

        # 2. Day folder with valid first record followed by corrupt JSON line
        #    (the whole folder must be discarded: its valid record reuses the
        #    good ask, so a salvage mutant inflates the candidate count to 4).
        bad_json_dir = self.out_root() / "session-rem" / d_bad_json.isoformat()
        bad_json_dir.mkdir(parents=True)
        (bad_json_dir / "records.jsonl").write_text(
            json.dumps(make_saved_record("zcode", "bad-1", asks=[good_ask])) + "\n{broken\n",
            encoding="utf-8",
        )

        # 3. Day folder with present-null asks (malformed record shape).
        null_asks_dir = self.out_root() / "session-rem" / d_null_asks.isoformat()
        null_asks_dir.mkdir(parents=True)
        bad_rec = make_saved_record("zcode", "null-1")
        bad_rec["asks"] = None
        (null_asks_dir / "records.jsonl").write_text(json.dumps(bad_rec) + "\n", encoding="utf-8")

        # 4. Day folder whose records.jsonl is a directory, not a regular file.
        dir_as_file_dir = self.out_root() / "session-rem" / d_dir_as_file.isoformat()
        (dir_as_file_dir / "records.jsonl").mkdir(parents=True)

        # 5. Day folder with invalid UTF-8 bytes in records.jsonl.
        d_bad_utf8 = TODAY - timedelta(days=7)
        bad_utf8_dir = self.out_root() / "session-rem" / d_bad_utf8.isoformat()
        bad_utf8_dir.mkdir(parents=True)
        (bad_utf8_dir / "records.jsonl").write_bytes(b"\xff\xfe\n")

        with mock.patch.object(sd, "_utc_today", return_value=TODAY):
            rc, _, err = run_main([
                "distill",
                "--facts", str(self.tmp / "missing-facts.md"),
                "--out-root", str(self.out_root()),
            ])
        self.assertEqual(rc, 0, err)

        text = self.report_path(TODAY).read_text(encoding="utf-8")
        covered = days_covered_line(text)
        self.assertIn("2 of 30", covered)
        for skipped_day in (d_bad_utf8, d_missing_file, d_bad_json, d_null_asks, d_dir_as_file):
            self.assertIn(skipped_day.isoformat(), covered)
        self.assertIn(good_ask, text)
        # The good candidate keeps its exact evidence-bar shape: a mutant that
        # salvages the corrupt folder's valid prefix inflates these to 4.
        self.assertIn("- count: 3", text)
        self.assertIn("- distinct sessions: 3", text)
        self.assertIn("- distinct days: 2", text)
        self.assertNotIn("bad-1", text)

    def test_report_written_by_atomic_replace_and_rerun_replaces(self):
        real_replace = os.replace
        seen = []

        def spy_replace(src, dst):
            seen.append(Path(dst).name)
            return real_replace(src, dst)

        with mock.patch.object(sd.os, "replace", spy_replace):
            first = sd.run_distill(self.out_root(), today=TODAY)
        self.assertEqual(seen, ["candidates.md"])
        self.assertEqual(candidates_body_lines(first.read_text(encoding="utf-8")), ["no candidates"])

        # Add qualifying data and rerun on the same day -> replaces the report cleanly.
        ask = "Verify the backup restore drill before closing the sprint"
        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "s-1", asks=[ask]),
            make_saved_record("codex", "s-2", asks=[ask]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("claude-code", "s-3", asks=[ask]),
        ])
        second = sd.run_distill(self.out_root(), today=TODAY)
        self.assertEqual(first, second)
        text = second.read_text(encoding="utf-8")
        self.assertIn(ask, text)
        self.assertNotIn("no candidates", text)


class DistillCliTests(TempDirCase):
    """CLI resolution, exit codes, and tracked-tree refusal for distill."""

    def test_cli_distill_writes_report_for_utc_today_and_exits_0(self):
        ask = "Compare staging and production environment variables before deploy"
        write_day_records(self.out_root(), TODAY - timedelta(days=2), [
            make_saved_record("zcode", "z-1", asks=[ask]),
            make_saved_record("codex", "c-1", asks=[ask]),
        ])
        write_day_records(self.out_root(), TODAY - timedelta(days=1), [
            make_saved_record("claude-code", "cc-1", asks=[ask]),
        ])

        with mock.patch.object(sd, "_utc_today", return_value=TODAY):
            rc, _, err = run_main([
                "distill",
                "--facts", str(self.tmp / "missing-facts.md"),
                "--out-root", str(self.out_root()),
            ])
        self.assertEqual(rc, 0, err)
        report = self.report_path(TODAY)
        self.assertTrue(report.is_file())
        self.assertIn(ask, report.read_text(encoding="utf-8"))

    def test_cli_distill_resolves_out_root_from_facts_key(self):
        facts_out = self.tmp / "from-facts"
        facts_file = self.tmp / "facts.md"
        facts_file.write_text(
            f"# facts\n\n```toml\nmetrics_dir = \"{facts_out.as_posix()}\"\n```\n",
            encoding="utf-8",
        )
        write_day_records(facts_out, TODAY - timedelta(days=1), [])

        with mock.patch.object(sd, "_utc_today", return_value=TODAY):
            rc, _, err = run_main(["distill", "--facts", str(facts_file)])
        self.assertEqual(rc, 0, err)
        report = facts_out / "session-rem" / "monthly" / TODAY.isoformat() / "candidates.md"
        self.assertTrue(report.is_file())
        self.assertIn("1 of 30", days_covered_line(report.read_text(encoding="utf-8")))

    def test_cli_distill_refuses_tracked_output_root_before_any_write(self):
        # Pop the GIT_DIR family so an ambient repository binding cannot
        # redirect the refusal's git probes; each popped name is restored on
        # teardown.
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CONFIG_COUNT"):
            saved = os.environ.pop(name, None)
            if saved is not None:
                self.addCleanup(os.environ.__setitem__, name, saved)
        repo = self.tmp / "repo"
        repo.mkdir()
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        git_env = {
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_SYSTEM": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        with mock.patch.dict(os.environ, git_env):
            init = subprocess.run(
                ["git", "-C", str(repo), "init", "-q"],
                capture_output=True, text=True, check=False, env=dict(os.environ),
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            tracked_out = repo / "out"
            with mock.patch.object(sd, "_utc_today", return_value=TODAY):
                rc, _, err = run_main([
                    "distill",
                    "--facts", str(self.tmp / "missing-facts.md"),
                    "--out-root", str(tracked_out),
                ])
            self.assertEqual(rc, 1)
            self.assertIn("refusing", err)
            self.assertIn(str(tracked_out.resolve()), err)
            self.assertFalse(tracked_out.exists())

            # Once ignored by git, distill proceeds and writes the monthly report.
            (repo / ".gitignore").write_text("out\n", encoding="utf-8")
            with mock.patch.object(sd, "_utc_today", return_value=TODAY):
                rc, _, err = run_main([
                    "distill",
                    "--facts", str(self.tmp / "missing-facts.md"),
                    "--out-root", str(tracked_out),
                ])
            self.assertEqual(rc, 0, err)
            self.assertTrue(
                (tracked_out / "session-rem" / "monthly" / TODAY.isoformat() / "candidates.md").is_file()
            )

    def test_cli_distill_unknown_flag_exits_2(self):
        rc, _, _ = run_main(["distill", "--unknown-flag"])
        self.assertEqual(rc, 2)

    def test_cli_distill_mid_write_failure_leaves_no_partial_report(self):
        def failing_replace(src, dst):
            raise OSError("disk full during replace")

        with mock.patch.object(sd, "_utc_today", return_value=TODAY), \
             mock.patch.object(sd.os, "replace", failing_replace):
            rc, _, err = run_main([
                "distill",
                "--facts", str(self.tmp / "missing-facts.md"),
                "--out-root", str(self.out_root()),
            ])
        self.assertEqual(rc, 1)
        self.assertIn("disk full", err)
        self.assertFalse((self.out_root() / "session-rem" / "monthly" / TODAY.isoformat()).exists())

    def test_cli_distill_never_reads_raw_stores(self):
        def fail_store_read(*args, **kwargs):
            raise AssertionError("distill must read saved day folders only, never raw stores")

        with mock.patch.object(sd, "_utc_today", return_value=TODAY), \
             mock.patch.object(sd, "read_store", fail_store_read):
            rc, _, err = run_main([
                "distill",
                "--facts", str(self.tmp / "missing-facts.md"),
                "--out-root", str(self.out_root()),
            ])
        self.assertEqual(rc, 0, err)
        self.assertTrue(self.report_path(TODAY).is_file())


class ProfilePublicationTests(TempDirCase):
    def publication(self, start, end, *outcomes):
        return sd.publish_profiles(
            self.out_root(), sd.parse_timestamp(start), sd.parse_timestamp(end),
            outcomes, None, (),
        )

    def test_published_roster_deduplicates_and_attributes_sources(self):
        day_start = "2026-12-10T00:00:00+00:00"
        day_end = "2026-12-11T00:00:00+00:00"
        left = sd.StoreOutcome("codex", Path("left"), [
            sd.SessionRecord("codex", "id", start=day_start, end=day_start),
        ], listed=1)
        right = sd.StoreOutcome("codex", Path("right"), [
            sd.SessionRecord("codex", "id", start=day_start, end=day_end),
            sd.SessionRecord("codex", "child", parent_id="id", start=day_start),
        ], listed=1)
        right.window_start = sd.parse_timestamp("2026-12-10T04:00:00+00:00")
        folder = self.publication(day_start, day_end, left, right)
        original = (folder / "records.jsonl").read_text()
        self.assertNotEqual(folder, self.publication(day_start, day_end, right))
        self.assertEqual((folder / "records.jsonl").read_text(), original)
        self.assertEqual(folder.stat().st_mode & 0o777, 0o700)
        records = {record["session_id"]: record for record in map(json.loads, original.splitlines())}
        self.assertEqual(set(records), {"id", "child"})
        self.assertEqual(records["id"]["end"], day_end)
        self.assertEqual(records["id"]["sources"], ["left", "right"])
        self.assertEqual(records["child"]["parent_id"], "id")
        coverage = json.loads((folder / "coverage.json").read_text())
        self.assertEqual([row["listed"] for row in coverage], [1, 1])
        self.assertEqual(coverage[1]["window_start"], "2026-12-10T04:00:00+00:00")

    def test_monthly_profile_write_failure_removes_new_folder(self):
        self.publication("2026-12-10T00:00:00Z", "2026-12-11T00:00:00Z")
        with mock.patch.object(sd.os, "fsync", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                sd.run_distill(self.out_root(), today=date(2026, 12, 12))
        self.assertFalse((self.out_root() / "session-rem/monthly/2026-12-12").exists())

    def test_profile_midnight_end_counts_the_preceding_day_only(self):
        self.publication("2026-11-16T00:00:00Z", "2026-11-17T00:00:00Z")
        report = sd.run_distill(self.out_root(), today=date(2026, 12, 16)).read_text()
        self.assertIn("days covered: 0 of 30", report)
        self.publication("2026-11-17T04:00:00Z", "2026-11-17T18:00:00Z")
        self.publication("2026-11-17T18:00:00Z", "2026-11-18T00:00:00Z")
        report = sd.run_distill(self.out_root(), today=date(2026, 12, 16)).read_text()
        self.assertIn("days covered: 1 of 30", report)

    def test_monthly_union_keeps_unique_sessions_and_counts_copy_once(self):
        ask = "Please collect the daily results and summarize the important points."
        start = "2026-12-10T00:00:00+00:00"
        end = "2026-12-11T00:00:00+00:00"
        legacy = write_day_records(self.out_root(), end[:10], [
            make_saved_record("codex", "shared", asks=[ask], start=start),
            make_saved_record("codex", "legacy-only", asks=[ask], start=start),
        ])
        write_window(legacy, start, end)
        self.publication("2026-12-10T12:00:00+00:00", end,
            sd.StoreOutcome("codex", Path("personal"), [
                sd.SessionRecord("codex", "shared", start=start, asks=[ask]),
                sd.SessionRecord("codex", "profile-only", start=end, asks=[ask]),
            ]))
        report = sd.run_distill(self.out_root(), today=date(2026, 12, 12)).read_text()
        self.assertIn("- count: 3", report)
        self.assertIn("- distinct sessions: 3", report)
        self.assertIn("legacy-only", report)
        self.assertIn("profile-only", report)

    def test_failed_publication_cleans_temporary_files(self):
        day_start = "2026-12-10T00:00:00+00:00"
        day_end = "2026-12-11T00:00:00+00:00"
        with mock.patch.object(Path, "rename", side_effect=OSError("rename failed")):
            with self.assertRaisesRegex(OSError, "rename failed"):
                self.publication(day_start, day_end)
        self.assertEqual(list((self.out_root() / "session-rem" / "profiles").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
