"""Executable script checks for maintenance D-17 quota, rearm, and hygiene guards."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import quota_window_probe
import rearm_on_touch


class MaintenanceD17GuardCompositionTest(unittest.TestCase):
    """Compose real quota and rearm verdicts as D-17 inputs."""

    def test_quota_headroom_and_wall_verdicts_feed_the_d17_loop(self) -> None:
        now = 1_000
        headroom = quota_window_probe.make_limit(
            "primary", 40.0, now + 150 * 60, now=now
        )
        quota_wall = quota_window_probe.make_limit(
            "primary", 100.0, now + 150 * 60, now=now
        )

        headroom_verdict, headroom_reasons = quota_window_probe.evaluate_pause(
            [headroom], "primary"
        )
        self.assertEqual((headroom_verdict, headroom_reasons), ("continue", []))
        pause, reasons = quota_window_probe.evaluate_pause([quota_wall], "primary")
        self.assertEqual(pause, "pause")
        self.assertTrue(any("used_percent" in reason for reason in reasons), reasons)

    def test_quota_core_forbids_host_reads_writes_and_transports(self) -> None:
        now = 1_000
        fixture = quota_window_probe.make_limit(
            "primary", 40.0, now + 150 * 60, now=now
        )
        floor_continue = quota_window_probe.make_limit(
            "primary", 96.0, now + 150 * 60, now=now
        )
        forbidden = AssertionError("pure evaluate_pause crossed a host-touching surface")
        with ExitStack() as stack:
            for name in (
                "run_probe", "probe_zcode", "probe_codex", "load_api_key",
                "urllib_transport", "_codex_app_server_request",
                "write_flag_if_paused", "_shared_guard_lock",
            ):
                stack.enter_context(mock.patch.object(quota_window_probe, name, side_effect=forbidden))
            for name in ("open",):
                stack.enter_context(mock.patch("builtins." + name, side_effect=forbidden))
            for method in ("read_text", "write_text", "mkdir", "unlink"):
                stack.enter_context(mock.patch.object(Path, method, side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.os, "replace", side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.fcntl, "flock", side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.urllib.request, "urlopen", side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.subprocess, "Popen", side_effect=forbidden))
            decision, reasons = quota_window_probe.evaluate_pause([fixture], "primary")
            floor_decision, floor_reasons = quota_window_probe.evaluate_pause([floor_continue], "primary")

        self.assertEqual(decision, "continue")
        self.assertEqual(reasons, [])
        self.assertEqual(floor_decision, "continue")
        self.assertTrue(any("start floor met" in r for r in floor_reasons), floor_reasons)

    def test_hygiene_scan_reports_no_hit_for_this_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            patterns_path = Path(tmpdir) / "public-hygiene.patterns"
            patterns_path.write_text(
                "/" + "Users/" + "|/home/[a-zA-Z0-9._-]+/\n"
                + r"Co-[Aa]uthored-[Bb]y:\s+.+<[^>]+@[^>]+>" + "\n",
                encoding="utf-8",
            )
            executable_dirs = [
                str(Path(path).parent)
                for path in (shutil.which("git"), shutil.which("rg"))
                if path
            ]
            environment = {
                "HOME": tmpdir,
                "LC_ALL": "C",
                "PATH": os.pathsep.join(dict.fromkeys([*executable_dirs, *os.defpath.split(os.pathsep)])),
                "PUBLIC_HYGIENE_PATTERNS_FILE": str(patterns_path),
                "PUBLIC_HYGIENE_REPO_ROOT": str(ROOT),
            }
            command = [shutil.which("bash") or "/bin/bash", "scripts/scan-public-hygiene.sh", "--files", "scripts/test_maintenance_d17_continuation_scenarios.py"]
            result = subprocess.run(command, cwd=ROOT, env=environment, text=True, capture_output=True, check=False)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("OUTCOME: pass", output)
        self.assertNotIn("PUBLIC_HYGIENE_REPORT: path=scripts/test_maintenance_d17_continuation_scenarios.py", output)
        self.assertNotIn("note: skipped excluded path:", output)
        self.assertNotIn("HIT:", output)

    def assert_rearm_parent_ok_fixture_is_loop_liveness_input(self, tmp_path) -> None:
        repo_root = tmp_path / "fixture-repository"
        repo_root.mkdir()
        state_path = tmp_path / "scheduler-state.fixture.json"
        listing_path = tmp_path / "automation-listing.fixture.json"
        state = {
            "parent_automation_id": "fixture-parent-enabled",
            "parent_absent_since": None,
            "children": [],
            "rearm_note": None,
        }
        state_path.write_text(json.dumps(state) + "\n", encoding="utf-8")
        listing = [{
            "automationId": "fixture-parent-enabled",
            "title": rearm_on_touch.RECOGNITION_TITLE,
            "prompt": rearm_on_touch.RECOGNITION_PROMPT_OPENING + " " + str(repo_root),
            "enabled": True,
            "lifecycleStatus": "active",
        }]
        listing_path.write_text(json.dumps(listing) + "\n", encoding="utf-8")

        stdout, stderr = io.StringIO(), io.StringIO()
        args = [
            "--repo-root", str(repo_root),
            "--state-path", str(state_path),
            "--listing-json", str(listing_path),
        ]
        with mock.patch.dict(os.environ, {}, clear=True), redirect_stdout(stdout), redirect_stderr(stderr), mock.patch.object(
            rearm_on_touch.subprocess, "run", side_effect=AssertionError("explicit fixture root must avoid git lookup")
        ):
            result = rearm_on_touch.main(args)

        output_lines = stdout.getvalue().splitlines()
        verdict = json.loads(output_lines[0])
        self.assertEqual(output_lines[-1], "OUTCOME: pass")
        self.assertEqual(result, 0)
        self.assertEqual(verdict["class"], "parent-ok")
        self.assertTrue(verdict["listing_used"])
        self.assertEqual(verdict["recognition_matches"], 1)
        self.assertFalse(verdict["rearm_required"])
        self.assertEqual(json.loads(state_path.read_text(encoding="utf-8")), state)


def test_rearm_parent_ok_fixture_is_loop_liveness_input(tmp_path) -> None:
    MaintenanceD17GuardCompositionTest().assert_rearm_parent_ok_fixture_is_loop_liveness_input(tmp_path)


if __name__ == "__main__":
    unittest.main()
