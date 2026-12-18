"""Focused contract tests for the bounded required-suite runner."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parent.parent
RUNNER = REPO_ROOT / "scripts" / "run_required_test_suite.py"


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class RequiredTestSuiteRunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="required-suite-runner-")
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        (self.repo / "scripts").mkdir(parents=True)
        self.report = Path(self.tmp.name) / "report.json"

    def write_suite(self, name: str, source: str) -> Path:
        path = self.repo / "scripts" / name
        path.write_text(source, encoding="utf-8")
        return path

    def run_runner(self, *args: str, env: dict[str, str] | None = None,
        # load-margin floors: sized for fleet-concurrent landing runs, not a quiet host
                   timeout: float = 45) -> subprocess.CompletedProcess:
        child_env = dict(os.environ)
        child_env["AI_PLAYBOOK_TEST_VENV"] = str(Path(sys.executable).parent)
        child_env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + child_env.get("PATH", "")
        child_env.pop("PYTHONHOME", None)
        child_env.pop("PYTHONPATH", None)
        child_env.pop("AI_PLAYBOOK_REQUIRED_SUITE_REGISTRATION_DIR", None)
        child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
        child_env["AI_PLAYBOOK_TEST_SLOT_DIR"] = str(Path(self.tmp.name) / "slots")
        child_env["AI_PLAYBOOK_TEST_SLOTS"] = "1"
        if env:
            child_env.update(env)
        command = [
            sys.executable, str(RUNNER), "--repo-root", str(self.repo),
            "--json-report", str(self.report), "--suite-timeout", "30",
            "--per-script-timeout", "10", "--cleanup-grace", "2",
            *args,
        ]
        return subprocess.run(command, capture_output=True, text=True,
                              env=child_env, timeout=timeout)

    def read_report(self) -> dict:
        self.assertTrue(self.report.is_file(), "runner must write a complete report")
        return json.loads(self.report.read_text(encoding="utf-8"))

    def test_worker_env_allowlist_blocks_ambient_leak_end_to_end(self):
        dump_path = self.repo / "env-dump.json"
        suite_source = (
            "import json, os, unittest\n"
            "class TestEnvProbe(unittest.TestCase):\n"
            "    def test_env(self):\n"
            f"        with open({str(dump_path)!r}, 'w') as handle:\n"
            "            json.dump({key: str(value) for key, value in os.environ.items()}, handle)\n"
        )
        self.write_suite("test_env_probe_suite.py", suite_source)
        result = self.run_runner(
            env={"REQUIRED_SUITE_MARKED_VAR": "leak-probe", "AI_PLAYBOOK_MARKED_PASS": "through"},
        )
        report = self.read_report()
        suite_record = report["suites"][0]
        self.assertEqual(suite_record["outcome"], "passed", result.stdout + result.stderr)
        observed = json.loads(dump_path.read_text(encoding="utf-8"))
        self.assertNotIn("REQUIRED_SUITE_MARKED_VAR", observed)
        self.assertIn("AI_PLAYBOOK_MARKED_PASS", observed)
        self.assertIn("PATH", observed)
        self.assertIn("HOME", observed)
        self.assertIn("AI_PLAYBOOK_TEST_VENV", observed)

    def test_child_env_advertises_registration_dir_and_blocks_ambient(self):
        import run_required_test_suite as runner_module

        runner = runner_module.RequiredTestSuiteRunner(self.repo)
        token = runner_module._registration_dir_var.set("/tmp/required-suite-registration-probe")
        try:
            with patch.dict(os.environ, {"REQUIRED_SUITE_MARKED_VAR": "leak-probe"}):
                child = runner._child_env()
        finally:
            runner_module._registration_dir_var.reset(token)
        self.assertEqual(
            child.get(runner_module.REGISTRATION_DIR_ENV),
            "/tmp/required-suite-registration-probe",
        )
        self.assertNotIn("REQUIRED_SUITE_MARKED_VAR", child)
        self.assertIn("HOME", child)
        self.assertIn("PATH", child)

    def test_mise_required_task_pins_venv_and_uses_single_bounded_command(self):
        import tomllib

        config = tomllib.loads((REPO_ROOT / "mise.toml").read_text(encoding="utf-8"))
        task = config["tasks"]["test:required"]
        env = config["env"]
        test_venv_bin = "{{ env.HOME }}/.agents/venvs/ai-playbook-test/bin"

        self.assertEqual(env["AI_PLAYBOOK_TEST_VENV"], test_venv_bin)
        self.assertEqual(env["_"]["path"], [test_venv_bin])
        self.assertEqual(env["PYTHONHOME"], "")
        self.assertEqual(env["PYTHONPATH"], "")
        self.assertTrue(task["raw_args"])
        self.assertEqual(task["timeout"], "2150s")
        import run_required_test_suite as runner_module
        copy_and_cleanup_slack = 60.0
        needed = runner_module.SLOT_WAIT_MAX + runner_module.DEFAULT_SUITE_TIMEOUT + copy_and_cleanup_slack
        self.assertGreaterEqual(float(task["timeout"].rstrip("s")), needed,
                                "mise guard must cover the longest slot wait plus the run clock")
        self.assertIsInstance(task["run"], str, "mise task must run one command")
        self.assertIn("--workers 8", task["run"])
        self.assertIn("--per-script-timeout 60", task["run"])
        self.assertIn("--suite-timeout 270", task["run"])
        self.assertIn("--json-report", task["run"])

    # ---- machine-wide slot, per-run reports, load-flap exit code ----

    @property
    def slot_dir(self) -> Path:
        return Path(self.tmp.name) / "slots"

    def slot_env(self, **extra: str) -> dict[str, str]:
        child_env = dict(os.environ)
        child_env["AI_PLAYBOOK_TEST_VENV"] = str(Path(sys.executable).parent)
        child_env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + child_env.get("PATH", "")
        child_env.pop("PYTHONHOME", None)
        child_env.pop("PYTHONPATH", None)
        child_env.pop("AI_PLAYBOOK_REQUIRED_SUITE_REGISTRATION_DIR", None)
        child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
        child_env["AI_PLAYBOOK_TEST_SLOT_DIR"] = str(self.slot_dir)
        child_env["AI_PLAYBOOK_TEST_SLOTS"] = "1"
        child_env.update(extra)
        return child_env

    def raw_command(self, *args: str) -> list[str]:
        """Runner command without --json-report (per-run report mode)."""
        return [sys.executable, str(RUNNER), "--repo-root", str(self.repo), "--suite-timeout", "30",
                "--per-script-timeout", "10", "--cleanup-grace", "2", "--workers", "1", *args]

    def latest_copy(self) -> Path:
        return self.repo / "docs" / "tmp" / "test-suite-fast-feedback-runner-report.json"

    def start_holder(self, *, grandchild: bool = False):
        """Hold slot 0 from a separate process; returns (process, grandchild pid or None)."""
        self.slot_dir.mkdir(parents=True, exist_ok=True)
        code = (
            "import fcntl, os, subprocess, time\n"
            f"fd = os.open({str(self.slot_dir / 'slot-0.lock')!r}, os.O_CREAT | os.O_RDWR)\n"
            "fcntl.flock(fd, fcntl.LOCK_EX)\n"
            f"pid = subprocess.Popen(['sleep', '60']).pid if {grandchild!r} else 0\n"
            "print(pid, flush=True)\n"
            "time.sleep(60)\n"
        )
        holder = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True,
                                  start_new_session=True)
        self.addCleanup(holder.stdout.close)
        self.addCleanup(holder.wait)
        self.addCleanup(lambda: holder.poll() is None and holder.kill())
        self.addCleanup(self._kill_group, holder.pid)  # also reaps the grandchild if the pid read fails
        import select
        ready, _, _ = select.select([holder.stdout], [], [], 60)
        self.assertTrue(ready, "holder did not report its pid within 20 s")
        child_pid = int(holder.stdout.readline())
        if child_pid:
            self.addCleanup(lambda: _pid_alive(child_pid) and os.kill(child_pid, signal.SIGKILL))
        return holder, child_pid or None

    @staticmethod
    def _kill_group(pgid: int) -> None:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass

    def write_passing_suite(self) -> None:
        self.write_suite("test_ok_suite.py",
                         "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n")

    def run_raw(self, *args: str, timeout: float = 30, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(self.raw_command(*args), capture_output=True, text=True,
                              timeout=timeout, env=self.slot_env(**env))

    def test_gate_busy_exits_75_and_leaves_no_latest_copy(self):
        self.write_passing_suite()
        self.latest_copy().parent.mkdir(parents=True)
        self.latest_copy().write_text("old", encoding="utf-8")
        self.start_holder()
        result = self.run_raw(AI_PLAYBOOK_TEST_SLOT_WAIT="1", AI_PLAYBOOK_TEST_SLOT_POLL="0.1")
        self.assertEqual(result.returncode, 75, result.stdout + result.stderr)
        self.assertIn("waiting for test slot", result.stderr)
        self.assertIn("gate busy", result.stderr)
        self.assertFalse(self.latest_copy().exists())

    def test_mise_task_ends_with_gate_busy_not_a_mise_kill(self):
        import shutil

        mise = shutil.which("mise")
        if mise is None:
            self.skipTest("mise is not installed")
        self.start_holder()
        result = subprocess.run(
            [mise, "run", "test:required", "--", "--repo-root", str(self.repo)], cwd=REPO_ROOT, capture_output=True, text=True, timeout=60,
            env=self.slot_env(AI_PLAYBOOK_TEST_SLOT_WAIT="1", AI_PLAYBOOK_TEST_SLOT_POLL="0.1"))
        self.assertEqual(result.returncode, 75, result.stdout + result.stderr)
        self.assertIn("gate busy", result.stdout + result.stderr)

    def test_runner_error_leaves_no_latest_copy_and_malformed_settings_exit_2(self):
        self.latest_copy().parent.mkdir(parents=True)
        self.latest_copy().write_text("old", encoding="utf-8")
        result = self.run_raw("--test-id", "malformed-selector")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertFalse(self.latest_copy().exists())
        for name, value in (("AI_PLAYBOOK_TEST_SLOT_WAIT", "1801"), ("AI_PLAYBOOK_TEST_SLOT_WAIT", "abc"),
                            ("AI_PLAYBOOK_TEST_SLOTS", "0"), ("AI_PLAYBOOK_TEST_SLOTS", "x"),
                            ("AI_PLAYBOOK_TEST_SLOT_POLL", "0")):
            with self.subTest(name=name, value=value):
                result = self.run_raw(**{name: value})
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(name, result.stderr)
                self.assertFalse(self.latest_copy().exists())
        self.write_passing_suite()
        with self.subTest(edge="wait 1800 is accepted"):
            result = self.run_raw(AI_PLAYBOOK_TEST_SLOT_WAIT="1800")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_two_runners_run_one_after_the_other_with_own_reports(self):
        started = self.repo / "started.txt"
        release = self.repo / "release.txt"
        self.write_suite(
            "test_gate_order_suite.py",
            "import os, time, unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_wait(self):\n"
            f"        with open({str(started)!r}, 'a') as handle: handle.write('x\\n')\n"
            "        end = time.time() + 25\n"
            f"        while not os.path.exists({str(release)!r}) and time.time() < end: time.sleep(0.05)\n",
        )
        env = self.slot_env()
        wide = ["--per-script-timeout", "40", "--suite-timeout", "60"]  # load margin for the two-run dance
        first = subprocess.Popen(self.raw_command(*wide), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        self.addCleanup(lambda: first.poll() is None and first.kill())
        deadline = time.time() + 20
        while not started.exists() and time.time() < deadline:
            time.sleep(0.05)
        self.assertTrue(started.exists(), "first run must start its suite")
        second = subprocess.Popen(self.raw_command(*wide), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        self.addCleanup(lambda: second.poll() is None and second.kill())
        watchdog = threading.Timer(30, second.kill)
        watchdog.start()
        self.addCleanup(watchdog.cancel)
        self.assertEqual(second.stderr.readline().strip(), "waiting for test slot")
        # event order: the second run waits while the first still holds the slot.
        self.assertIsNone(first.poll())
        self.assertEqual(len(started.read_text().split()), 1)
        release.write_text("go", encoding="utf-8")
        first_out, first_err = first.communicate(timeout=30)
        second_out, second_err = second.communicate(timeout=30)
        self.assertEqual(first.returncode, 0, first_out + first_err)
        self.assertEqual(second.returncode, 0, second_out + second_err)
        first_report = Path(json.loads(first_out.strip().splitlines()[-1])["report"])
        second_report = Path(json.loads(second_out.strip().splitlines()[-1])["report"])
        self.assertTrue(first_report.is_file())
        self.assertTrue(second_report.is_file())
        self.assertNotEqual(first_report, second_report)
        self.assertEqual(self.latest_copy().read_text(encoding="utf-8"), second_report.read_text(encoding="utf-8"))
        second_data = json.loads(second_report.read_text(encoding="utf-8"))
        self.assertEqual(second_data["slot_index"], 0)
        self.assertGreater(second_data["slot_wait"], 0)

    def test_sigkilled_holder_with_live_grandchild_frees_the_slot(self):
        self.write_passing_suite()
        holder, grandchild = self.start_holder(grandchild=True)
        holder.kill()
        holder.wait()
        self.assertTrue(_pid_alive(grandchild), "the grandchild must outlive the holder")
        result = self.run_raw(AI_PLAYBOOK_TEST_SLOT_WAIT="5", AI_PLAYBOOK_TEST_SLOT_POLL="0.1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(_pid_alive(grandchild))

    def test_killed_runner_with_live_detached_child_frees_the_slot(self):
        sleeper_marker = Path(self.tmp.name) / "sleeper.pid"
        worker_marker = Path(self.tmp.name) / "worker.pid"
        leak_marker = Path(self.tmp.name) / "leaked-slot-fd"
        lock_path = self.slot_dir / "slot-0.lock"
        self.write_suite(
            "test_hold_suite.py",
            "import os, subprocess, time\nfrom pathlib import Path\n"
            "def _write(path, text):\n"
            "    tmp = path + '.tmp'\n"
            "    Path(tmp).write_text(text)\n"
            "    os.replace(tmp, path)\n"
            "def test_hold():\n"
            f"    lock = os.stat({str(lock_path)!r})\n"
            "    for fd in range(3, 256):\n"
            "        try:\n"
            "            info = os.fstat(fd)\n"
            "        except OSError:\n"
            "            continue\n"
            "        if (info.st_dev, info.st_ino) == (lock.st_dev, lock.st_ino):\n"
            f"            Path({str(leak_marker)!r}).write_text(str(fd))\n"
            "    child = subprocess.Popen(['sleep', '30'], start_new_session=True)\n"
            f"    _write({str(worker_marker)!r}, str(os.getpid()))\n"
            f"    _write({str(sleeper_marker)!r}, str(child.pid))\n"
            "    time.sleep(20)\n")

        def kill_recorded(marker: Path) -> None:
            try:
                pid = int(marker.read_text().strip())
            except (OSError, ValueError):
                return
            if pid > 1 and _pid_alive(pid):
                os.kill(pid, signal.SIGKILL)

        runner = subprocess.Popen(self.raw_command("--per-script-timeout", "40", "--suite-timeout", "60"),
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=self.slot_env(),
                                  start_new_session=True)
        self.addCleanup(runner.stderr.close)
        self.addCleanup(runner.stdout.close)
        self.addCleanup(runner.wait)
        self.addCleanup(self._kill_group, runner.pid)
        self.addCleanup(kill_recorded, worker_marker)
        self.addCleanup(kill_recorded, sleeper_marker)
        deadline = time.monotonic() + 25  # the whole test must fit the 60 s per-script cap
        while time.monotonic() < deadline and runner.poll() is None:
            if all(m.exists() and m.read_text().strip() for m in (sleeper_marker, worker_marker)):
                break
            time.sleep(.05)
        self.assertTrue(sleeper_marker.exists() and worker_marker.exists(),
                        "the suite must start before the runner is killed")
        sleeper = int(sleeper_marker.read_text().strip())
        runner.kill()
        runner.wait()
        self.assertTrue(_pid_alive(sleeper), "the detached child must outlive the runner")
        # The fd scan only guards a later pass_fds or set_inheritable change; the second run below is the witness.
        self.assertFalse(leak_marker.exists(), "the slot lock file must not be open in the suite worker")
        for path in self.repo.rglob("test_hold_suite.py"):
            path.unlink()
        self.write_passing_suite()
        result = self.run_raw(AI_PLAYBOOK_TEST_SLOT_WAIT="10", AI_PLAYBOOK_TEST_SLOT_POLL="0.1", timeout=25)
        self.assertEqual(result.returncode, 0, "a second run must get the slot: " + result.stdout + result.stderr)

    def test_held_flag_reaches_workers_and_skips_the_slot_wait(self):
        dump = self.repo / "held.txt"
        self.write_suite(
            "test_held_probe.py",
            "import os, unittest\nclass T(unittest.TestCase):\n    def test_env(self):\n"
            f"        open({str(dump)!r}, 'w').write(os.environ.get('AI_PLAYBOOK_TEST_SLOT_HELD', 'unset'))\n",
        )
        result = self.run_runner()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(dump.read_text(encoding="utf-8"), "1")
        self.start_holder()
        result = self.run_raw(AI_PLAYBOOK_TEST_SLOT_HELD="1", AI_PLAYBOOK_TEST_SLOT_WAIT="1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("waiting for test slot", result.stderr)

    def test_unusable_slot_dir_fails_open(self):
        self.write_passing_suite()
        blocker = Path(self.tmp.name) / "not-a-dir"
        blocker.write_text("file", encoding="utf-8")
        result = self.run_raw(AI_PLAYBOOK_TEST_SLOT_DIR=str(blocker / "slots"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("slot dir unavailable, running without a slot", result.stderr)
        self.assertIsNone(json.loads(self.latest_copy().read_text(encoding="utf-8"))["slot_index"])

    def test_old_reports_are_swept_and_recent_files_kept(self):
        self.write_passing_suite()
        reports = self.repo / "docs" / "tmp" / "test-reports"
        reports.mkdir(parents=True)
        old, recent, other = reports / "old.json", reports / "recent.json", reports / "notes.txt"
        for path in (old, recent, other):
            path.write_text("{}", encoding="utf-8")
        now = time.time()
        os.utime(old, (now - 8 * 86400, now - 8 * 86400))
        os.utime(recent, (now - 86400, now - 86400))
        os.utime(other, (now - 30 * 86400, now - 30 * 86400))
        result = self.run_raw()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(old.exists())
        self.assertTrue(recent.exists())
        self.assertTrue(other.exists())
        named = Path(json.loads(result.stdout.strip().splitlines()[-1])["report"])
        self.assertTrue(named.is_file())
        self.assertEqual(named.parent, reports.resolve())

    def test_exit_76_only_for_a_load_flap(self):
        import run_required_test_suite as runner_module

        flap = {"status": "timeout", "failures": 0, "errors": 0,
                "suites": [{"outcome": "passed"}, {"outcome": "timeout"}, {"outcome": "accounting_error"}]}
        self.assertTrue(runner_module._is_load_flap(flap))
        self.assertTrue(runner_module._is_load_flap({**flap, "status": "failed"}))
        self.assertFalse(runner_module._is_load_flap({**flap, "status": "cancelled"}))
        self.assertFalse(runner_module._is_load_flap({**flap, "inventory_drift": {}}))
        self.assertFalse(runner_module._is_load_flap({**flap, "inventory_error": "x"}))
        self.assertFalse(runner_module._is_load_flap({**flap, "failures": 1}))
        self.assertFalse(runner_module._is_load_flap({**flap, "errors": 1}))
        self.assertFalse(runner_module._is_load_flap({**flap, "suites": [{"outcome": "failed"}]}))
        self.assertFalse(runner_module._is_load_flap({**flap, "suites": [{"outcome": "inventory_drift"}]}))
        self.assertFalse(runner_module._is_load_flap({"status": "passed", "failures": 0, "errors": 0, "suites": []}))
        # Real timeout shape: queued suites come back "cancelled" when the run deadline fires.
        queued = {"status": "timeout", "failures": 0, "errors": 0, "cancellation_reason": "timeout",
                  "suites": [{"outcome": "timeout"}, {"outcome": "cancelled"}]}
        self.assertTrue(runner_module._is_load_flap(queued))
        self.assertFalse(runner_module._is_load_flap({**queued, "cancellation_reason": "signal"}))
        self.assertFalse(runner_module._is_load_flap({**queued, "status": "failed"}))

    def test_exit_code_1_for_a_failing_test(self):
        self.write_suite(
            "test_fail_suite.py",
            "import unittest\nclass T(unittest.TestCase):\n    def test_fail(self):\n        self.fail('x')\n")
        result = self.run_runner()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_child_env_always_carries_the_held_flag(self):
        import run_required_test_suite as runner_module

        runner = runner_module.RequiredTestSuiteRunner(self.repo)
        with patch.dict(os.environ, {"AI_PLAYBOOK_TEST_SLOT_HELD": ""}):
            self.assertEqual(runner._child_env()["AI_PLAYBOOK_TEST_SLOT_HELD"], "1")

    def test_matched_worker_campaign_uses_median_gain_range_and_resource_gates(self):
        import run_required_test_suite as runner_module

        runs = []
        times = {1: [100, 102, 101], 4: [70, 72, 71], 8: [65, 67, 66]}
        for round_number, order in enumerate(runner_module.MATCHED_WORKER_ORDERS, start=1):
            for workers in order:
                runs.append({
                    "round": round_number, "workers": workers,
                    "wall_seconds": times[workers][round_number - 1],
                    "sample_fingerprint": "same-sample",
                    "inventory_digest": "same-inventory",
                    "environment_fingerprint": "same-environment",
                    "resource_check_passed": True,
                })
        qualification = runner_module._campaign_qualification(runs)
        self.assertTrue(qualification["complete"])
        self.assertTrue(qualification["candidates"]["4"]["qualifies"])
        self.assertTrue(qualification["candidates"]["8"]["qualifies"])
        self.assertEqual(qualification["selected_workers"], 8)
        self.assertEqual(qualification["baseline"]["median_seconds"], 101)
        self.assertEqual(qualification["baseline"]["range_seconds"], 2)

        borderline = []
        times = {1: [100, 110, 105], 4: [95, 96, 97], 8: [90, 91, 92]}
        for round_number, order in enumerate(runner_module.MATCHED_WORKER_ORDERS, start=1):
            for workers in order:
                borderline.append({
                    "round": round_number, "workers": workers,
                    "wall_seconds": times[workers][round_number - 1],
                    "sample_fingerprint": "same-sample",
                    "inventory_digest": "same-inventory",
                    "environment_fingerprint": "same-environment",
                    "resource_check_passed": workers != 8,
                })
        qualification = runner_module._campaign_qualification(borderline)
        self.assertFalse(qualification["candidates"]["4"]["qualifies"])
        self.assertFalse(qualification["candidates"]["8"]["qualifies"])
        self.assertEqual(qualification["selected_workers"], 1)

        incomplete = runner_module._campaign_qualification(runs[:-1])
        self.assertFalse(incomplete["complete"])
        self.assertEqual(incomplete["selected_workers"], 1)

    def test_process_attribution_rejects_nonzero_ps_and_missing_snapshots(self):
        import run_required_test_suite as runner_module

        runner = runner_module.RequiredTestSuiteRunner(self.repo)
        for returncode, stderr in ((1, "ps unavailable"), (0, "")):
            with self.subTest(returncode=returncode):
                with patch(
                    "subprocess.run",
                    return_value=subprocess.CompletedProcess(
                        args=["ps"], returncode=returncode, stdout="", stderr=stderr,
                    ),
                ):
                    snapshot = runner._process_snapshot()
                self.assertTrue(snapshot["snapshot_error"])
                self.assertFalse(runner_module._process_attribution_passed({"samples": [snapshot]}))
        self.assertFalse(runner_module._process_attribution_passed({"samples": []}))

    def test_cleanup_snapshot_omission_checks_process_group_liveness(self):
        import run_required_test_suite as runner_module

        runner = runner_module.RequiredTestSuiteRunner(self.repo)
        empty_snapshot = subprocess.CompletedProcess(
            args=["ps"], returncode=0, stdout="", stderr="",
        )
        with patch("subprocess.run", return_value=empty_snapshot), patch(
            "os.killpg", side_effect=PermissionError("group exists but is not signalable"),
        ):
            live_groups, error = runner_module._live_process_groups({123}, timeout=0.2)

        self.assertEqual(live_groups, {123})
        self.assertIsNone(error)

    def test_process_reaping_assertion_ignores_permission_error_after_reaping(self):
        completed_snapshot = subprocess.CompletedProcess(
            args=["ps"], returncode=0, stdout="123 1 123 Z child\n", stderr="",
        )
        with patch("os.kill"), patch("subprocess.run", return_value=completed_snapshot), patch(
            "os.killpg", side_effect=PermissionError("process group is no longer signalable"),
        ):
            self.assert_process_group_reaped({"pid": 123, "pgid": 123})

    def test_matched_campaign_writes_relative_report_under_repo_root(self):
        import run_required_test_suite as runner_module

        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        report = self.repo / "reports" / "campaign.json"
        child_env = dict(os.environ)
        test_venv = str(Path(sys.executable).parent)
        child_env["AI_PLAYBOOK_TEST_VENV"] = test_venv
        child_env["PATH"] = test_venv + os.pathsep + child_env.get("PATH", "")
        child_env.pop("PYTHONHOME", None)
        child_env.pop("PYTHONPATH", None)
        with patch.object(
            runner_module, "_run_matched_campaign",
            return_value={"status": "pass", "selected_workers": 1,
                          "campaign_elapsed_seconds": 0.25},
        ):
            previous = Path.cwd()
            try:
                os.chdir(outside)
                child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
                child_env.update(AI_PLAYBOOK_TEST_SLOT_DIR=str(Path(self.tmp.name) / "slots"), AI_PLAYBOOK_TEST_SLOTS="1")
                with patch.dict(os.environ, child_env, clear=True):
                    result = runner_module.main([
                        "--repo-root", str(self.repo),
                        "--json-report", "reports/campaign.json",
                        "--matched-workers", "--suite", "scripts/test_alpha.py",
                        "--test-id", "scripts/test_alpha.py=scripts/test_alpha.py::test_one",
                    ])
            finally:
                os.chdir(previous)

        self.assertEqual(result, 0)
        self.assertTrue(report.is_file())
        self.assertFalse((outside / "reports" / "campaign.json").exists())
        self.assertEqual(json.loads(report.read_text())["status"], "pass")

    def test_matched_campaign_resolves_basename_suite_selectors(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        self.write_suite("test_alpha.py", "def test_one():\n    assert True\n")
        original_runner = runner_module.RequiredTestSuiteRunner
        constructor_calls = 0

        class ReachedCampaignRounds(Exception):
            pass

        def stop_after_sample_resolution(*args, **kwargs):
            nonlocal constructor_calls
            constructor_calls += 1
            if constructor_calls == 1:
                return original_runner(*args, **kwargs)
            raise ReachedCampaignRounds()

        args = SimpleNamespace(
            repo_root=str(self.repo), suite=["test_alpha.py"],
            per_script_timeout=10, suite_timeout=30, cleanup_grace=1,
            campaign_timeout=30, profile_witness=[],
            json_report="-",
        )
        with patch.object(
            runner_module, "RequiredTestSuiteRunner", side_effect=stop_after_sample_resolution,
        ):
            with self.assertRaises(ReachedCampaignRounds):
                runner_module._run_matched_campaign(
                    args, {"scripts/test_alpha.py": ["test_alpha.py::test_one"]},
                )

    def test_interrupted_ordinary_run_clears_seeded_report_before_work_begins(self):
        import run_required_test_suite as runner_module

        self.report.write_text('{"status": "stale-from-previous-run"}')
        neighbor = self.report.with_name("neighbor.json")
        neighbor.write_text("{}")

        def interrupted_schedule(selected, classifications):
            self.assertFalse(self.report.exists(),
                             "seeded report must be cleared before work begins")
            raise RuntimeError("interrupted before publication")

        child_env = {
            "AI_PLAYBOOK_TEST_VENV": str(Path(sys.executable).parent),
            "PATH": str(Path(sys.executable).parent) + os.pathsep +
                    os.environ.get("PATH", ""),
        }
        with patch.object(runner_module, "_safe_first_schedule", interrupted_schedule):
            child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
            child_env.update(AI_PLAYBOOK_TEST_SLOT_DIR=str(Path(self.tmp.name) / "slots"), AI_PLAYBOOK_TEST_SLOTS="1")
            with patch.dict(os.environ, child_env, clear=True):
                result = runner_module.main([
                    "--repo-root", str(self.repo), "--json-report", str(self.report),
                ])
        self.assertEqual(result, 2)
        self.assertFalse(self.report.exists(),
                         "seeded report must stay absent after interruption before publication")
        self.assertTrue(neighbor.is_file(), "a neighboring file must survive the clear")

    def test_interrupted_matched_campaign_clears_seeded_report_before_rounds(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        self.write_suite("test_alpha.py", "def test_one():\n    assert True\n")
        original_runner = runner_module.RequiredTestSuiteRunner
        constructor_calls = 0

        class ReachedCampaignRounds(Exception):
            pass

        def stop_at_round_construction(*args, **kwargs):
            nonlocal constructor_calls
            constructor_calls += 1
            if constructor_calls == 1:
                return original_runner(*args, **kwargs)
            raise ReachedCampaignRounds()

        seeded = self.repo / "reports" / "campaign.json"
        seeded.parent.mkdir(parents=True)
        seeded.write_text('{"status": "stale-from-previous-run"}')
        args = SimpleNamespace(
            repo_root=str(self.repo), suite=["test_alpha.py"],
            per_script_timeout=10, suite_timeout=30, cleanup_grace=1,
            campaign_timeout=30, profile_witness=[],
            json_report="reports/campaign.json",
        )
        child_env = {
            "AI_PLAYBOOK_TEST_VENV": str(Path(sys.executable).parent),
            "PATH": str(Path(sys.executable).parent) + os.pathsep +
                    os.environ.get("PATH", ""),
        }
        with patch.object(
            runner_module, "RequiredTestSuiteRunner", side_effect=stop_at_round_construction,
        ):
            child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
            child_env.update(AI_PLAYBOOK_TEST_SLOT_DIR=str(Path(self.tmp.name) / "slots"), AI_PLAYBOOK_TEST_SLOTS="1")
            with patch.dict(os.environ, child_env, clear=True):
                with self.assertRaises(ReachedCampaignRounds):
                    runner_module._run_matched_campaign(
                        args, {"scripts/test_alpha.py": ["test_alpha.py::test_one"]},
                    )
        self.assertFalse(seeded.exists(),
                         "matched campaign must clear the seeded report before its first round")
        self.assertEqual(constructor_calls, 2)

    def test_rejected_requests_preserve_seeded_report_and_start_no_suite(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        self.report.write_text('{"status": "stale-from-previous-run"}')
        result = self.run_runner("--cleanup-grace", "20")
        self.assertEqual(result.returncode, 2)
        self.assertIn("cleanup-grace must be positive", result.stderr)
        self.assertTrue(self.report.is_file(),
                        "a rejected ordinary request must preserve the seeded report")

        result = self.run_runner("--suite", "scripts/test_nonexistent.py")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not in the live inventory", result.stderr)
        self.assertTrue(self.report.is_file(),
                        "a selection-rejected ordinary request must preserve the seeded report")

        self.write_suite("test_alpha.py", "def test_one():\n    assert True\n")
        seeded = self.repo / "reports" / "campaign.json"
        seeded.parent.mkdir(parents=True)
        seeded.write_text('{"status": "stale-from-previous-run"}')
        args = SimpleNamespace(
            repo_root=str(self.repo), suite=["test_alpha.py"],
            per_script_timeout=10, suite_timeout=30, cleanup_grace=1,
            campaign_timeout=30, profile_witness=[str(self.tmp.name + "/missing-witness.json")],
            json_report="reports/campaign.json",
        )
        with self.assertRaises(ValueError):
            runner_module._run_matched_campaign(
                args, {"scripts/test_alpha.py": ["test_alpha.py::test_one"]},
            )
        self.assertTrue(seeded.is_file(),
                        "a rejected matched request must preserve the seeded report")

    def test_non_removable_report_destination_fails_before_work(self):
        self.report.parent.mkdir(parents=True, exist_ok=True)
        self.report.mkdir()
        result = self.run_runner()
        self.assertEqual(result.returncode, 2)
        self.assertIn("runner error", result.stderr)
        self.assertTrue(self.report.is_dir(), "a non-removable destination must survive")

    def test_clear_targets_publication_entry_relative_and_absolute(self):
        import run_required_test_suite as runner_module

        seeded = self.repo / "reports" / "r.json"
        seeded.parent.mkdir(parents=True)
        seeded.write_text('{"status": "stale-from-previous-run"}')

        def interrupted_schedule(selected, classifications):
            raise RuntimeError("interrupted before publication")

        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        child_env = {
            "AI_PLAYBOOK_TEST_VENV": str(Path(sys.executable).parent),
            "PATH": str(Path(sys.executable).parent) + os.pathsep +
                    os.environ.get("PATH", ""),
        }
        previous = Path.cwd()
        with patch.object(runner_module, "_safe_first_schedule", interrupted_schedule):
            try:
                os.chdir(outside)
                child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
                child_env.update(AI_PLAYBOOK_TEST_SLOT_DIR=str(Path(self.tmp.name) / "slots"), AI_PLAYBOOK_TEST_SLOTS="1")
                with patch.dict(os.environ, child_env, clear=True):
                    result = runner_module.main([
                        "--repo-root", str(self.repo), "--json-report", "reports/r.json",
                    ])
            finally:
                os.chdir(previous)
        self.assertEqual(result, 2)
        self.assertFalse(seeded.exists(),
                         "relative destination clears the same entry publication writes")
        self.assertFalse((outside / "reports" / "r.json").exists())

    def test_completed_run_publishes_fresh_report_over_stale_seed(self):
        self.write_suite("test_alpha.py", "def test_one():\n    assert True\n")
        self.report.write_text('{"status": "stale-from-previous-run"}')
        result = self.run_runner()
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = self.read_report()
        self.assertEqual(payload["status"], "passed")
        self.assertNotIn("stale", self.report.read_text())

    def test_clear_spares_neighbor_and_symlink_referent(self):
        import run_required_test_suite as runner_module

        base = Path(self.tmp.name) / "clearme"
        base.mkdir()
        referent = base / "referent.json"
        referent.write_text('{"real": true}')
        target = base / "report.json"
        target.symlink_to(referent)
        neighbor = base / "neighbor.json"
        neighbor.write_text("{}")
        runner_module._clear_stale_report(str(target), str(self.repo))
        self.assertFalse(target.exists(), "the destination symlink itself is removed")
        self.assertTrue(referent.is_file(), "unlinking the destination preserves its referent")
        self.assertTrue(neighbor.is_file(), "a neighboring file survives")
        runner_module._clear_stale_report(str(target), str(self.repo))

    def test_clear_ignores_stdout_and_none_destinations(self):
        import run_required_test_suite as runner_module

        sentinel = Path(self.tmp.name) / "sentinel.json"
        sentinel.write_text("{}")
        runner_module._clear_stale_report(None, str(self.repo))
        runner_module._clear_stale_report("-", str(self.repo))
        self.assertTrue(sentinel.is_file())

    def test_focused_selection_is_partial_and_full_inventory_is_rederived(self):
        self.write_suite("test_alpha.py", "def test_alpha():\n    assert True\n")
        self.write_suite("test_beta.py", "def test_beta():\n    assert True\n")

        focused = self.run_runner("--suite", "scripts/test_alpha.py", "--workers", "1")
        self.assertEqual(focused.returncode, 0, focused.stderr)
        report = self.read_report()
        self.assertTrue(report["partial"])
        self.assertEqual([x["source_suite"] for x in report["suites"]], ["scripts/test_alpha.py"])
        self.assertEqual(report["suites"][0]["collected"], 1)
        self.assertEqual(report["suites"][0]["executed"], 1)

        focused_id = self.run_runner(
            "--suite", "scripts/test_alpha.py", "--workers", "1",
            "--test-id", "scripts/test_alpha.py=scripts/test_alpha.py::test_alpha",
        )
        self.assertEqual(focused_id.returncode, 0, focused_id.stderr)
        report = self.read_report()
        self.assertTrue(report["partial"])
        self.assertEqual(report["suites"][0]["collected_ids"], ["scripts/test_alpha.py::test_alpha"])
        self.assertEqual(report["suites"][0]["executed_ids"], ["scripts/test_alpha.py::test_alpha"])

        self.write_suite("test_gamma.py", "def test_gamma():\n    assert True\n")
        full = self.run_runner("--workers", "1")
        self.assertEqual(full.returncode, 0, full.stderr)
        report = self.read_report()
        self.assertFalse(report["partial"])
        self.assertEqual(report["pilot_substitutions"], [])
        self.assertEqual(
            {x["source_suite"] for x in report["suites"]},
            {"scripts/test_alpha.py", "scripts/test_beta.py", "scripts/test_gamma.py"},
        )

    def test_class_only_suite_shards_whole_classes_and_accounts_each_id_once(self):
        self.write_suite(
            "test_classes.py",
            "import unittest\n"
            "class First(unittest.TestCase):\n"
            "    @classmethod\n    def setUpClass(cls): cls.fixture = True\n"
            "    def test_one(self): self.assertTrue(self.fixture)\n"
            "class Second(unittest.TestCase):\n"
            "    @classmethod\n    def setUpClass(cls): cls.fixture = True\n"
            "    def test_two(self): self.assertTrue(self.fixture)\n",
        )
        result = self.run_runner("--suite", "test_classes.py", "--workers", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["collected"], 2)
        self.assertEqual(suite["executed"], 2)
        ids = [test_id for shard in suite["shards"] for test_id in shard["test_ids"]]
        self.assertEqual(len(ids), 2)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(suite["shards"]), 2)
        self.assertTrue(all(shard["queue_wait"] >= 0 for shard in suite["shards"]))

    def test_load_tests_entrypoint_uses_unittest_protocol(self):
        import run_required_test_suite as runner_module

        self.write_suite(
            "support_cases.py",
            "import unittest\n"
            "class Selected(unittest.TestCase):\n"
            "    def test_selected(self): self.assertTrue(True)\n",
        )
        source = self.write_suite(
            "test_load_tests_entrypoint.py",
            "import unittest\n"
            "from support_cases import Selected\n"
            "def load_tests(loader, standard_tests, pattern):\n"
            "    return loader.loadTestsFromTestCase(Selected)\n",
        )

        self.assertEqual(runner_module._policy(source), "unittest")
        result = self.run_runner("--suite", source.name, "--workers", "1")

        self.assertEqual(result.returncode, 0, result.stderr)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["collected"], 1)
        self.assertEqual(suite["executed"], 1)
        self.assertEqual(suite["collected_ids"], ["support_cases.Selected.test_selected"])

    def test_safe_unittest_methods_are_grouped_by_class_on_full_run(self):
        self.write_suite(
            "test_methods.py",
            "import unittest\n"
            "import tempfile\n"
            "class TestMethods(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_one(self): self.assertTrue(self.tmp.name)\n"
            "    def test_two(self): self.assertTrue(self.tmp.name)\n",
        )
        result = self.run_runner("--suite", "test_methods.py", "--workers", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["collected"], 2)
        self.assertEqual(len(suite["shards"]), 1)
        self.assertEqual(suite["shards"][0]["shard_id"], "test_methods.TestMethods")
        self.assertEqual(len(suite["shards"][0]["test_ids"]), 2)

    def test_large_fixture_safe_unittest_methods_use_bounded_batches(self):
        methods = "".join(
            f"    def test_case_{index:02d}(self): self.assertTrue(self.tmp.name)\n"
            for index in range(23)
        )
        self.write_suite(
            "test_large_method_class.py",
            "import tempfile, unittest\n"
            "class TestMethods(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            + methods,
        )

        result = self.run_runner("--suite", "test_large_method_class.py", "--workers", "4")

        self.assertEqual(result.returncode, 0, result.stderr)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["executed"], 23)
        self.assertEqual(len(suite["shards"]), 4)
        self.assertEqual(sorted(len(shard["test_ids"]) for shard in suite["shards"]), [5, 6, 6, 6])
        self.assertTrue(all(shard["outcome"] == "passed" for shard in suite["shards"]))
        shard_ids = [test_id for shard in suite["shards"] for test_id in shard["test_ids"]]
        executed_ids = [test_id for shard in suite["shards"] for test_id in shard["executed_ids"]]
        self.assertEqual(len(shard_ids), len(set(shard_ids)))
        self.assertCountEqual(shard_ids, suite["collected_ids"])
        self.assertEqual(len(executed_ids), len(set(executed_ids)))
        self.assertCountEqual(executed_ids, suite["collected_ids"])

    def test_focused_safe_unittest_method_is_an_explicit_single_method_shard(self):
        self.write_suite(
            "test_methods.py",
            "import unittest\n"
            "import tempfile\n"
            "class TestMethods(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_one(self): self.assertTrue(self.tmp.name)\n"
            "    def test_two(self): self.assertTrue(self.tmp.name)\n",
        )
        result = self.run_runner(
            "--suite", "test_methods.py", "--workers", "4",
            "--test-id", "test_methods.py=test_methods.TestMethods.test_one",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        suite = self.read_report()["suites"][0]
        self.assertTrue(self.read_report()["partial"])
        self.assertEqual(suite["collected"], 1)
        self.assertEqual(suite["executed"], 1)
        self.assertEqual(
            suite["shards"][0]["shard_id"],
            "test_methods.TestMethods.test_one",
        )
        self.assertEqual(
            suite["shards"][0]["test_ids"],
            ["test_methods.TestMethods.test_one"],
        )

    def test_temporary_fixture_does_not_hide_writes_outside_its_unique_root(self):
        import run_required_test_suite as runner_module

        parent_write = (
            "        Path(self.tmp.name)" + chr(46) +
            "parent.joinpath('shared-marker').write_text('shared')\n"
        )
        absolute_write = (
            "        Path(" + repr(chr(47) + "tmp/shared-marker") +
            ").write_text('shared')\n"
        )
        source = self.write_suite(
            "test_fixture_scope.py",
            "import tempfile\n"
            "import unittest\n"
            "from pathlib import Path\n"
            "class TestFixtureScoped(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_write_inside_root(self):\n"
            "        Path(self.tmp.name, 'marker').write_text('private')\n"
            "class TestSharedParentWrite(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_write_outside_root(self):\n"
            + parent_write +
            "class TestFixedSharedPathWrite(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_write_outside_root(self):\n"
            + absolute_write,
        )
        module = runner_module._module_from_path(source)
        self.assertTrue(runner_module._class_method_shards_are_safe(module.TestFixtureScoped))
        self.assertFalse(runner_module._class_method_shards_are_safe(module.TestSharedParentWrite))
        self.assertFalse(runner_module._class_method_shards_are_safe(module.TestFixedSharedPathWrite))
        classification, _ = runner_module._scheduling_class(source)
        self.assertEqual(classification, "unknown-serial")

    def test_environment_backed_shared_write_is_not_isolated_by_a_temporary_fixture(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_env_fixture_scope.py",
            "import os\nimport tempfile\nimport unittest\nfrom pathlib import Path\n"
            "class TestSharedEnvironmentWrite(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_write_shared_path(self):\n"
            "        Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text('shared')\n",
        )
        module = runner_module._module_from_path(source)
        self.assertFalse(runner_module._class_method_shards_are_safe(module.TestSharedEnvironmentWrite))
        classification, _ = runner_module._scheduling_class(source)
        self.assertEqual(classification, "unknown-serial")

    def test_environment_path_alias_is_not_isolated_by_a_temporary_fixture(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_env_alias_fixture_scope.py",
            "import os\nimport tempfile\nimport unittest\nfrom pathlib import Path\n"
            "class TestSharedEnvironmentAliasWrite(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_write_shared_path(self):\n"
            "        shared = os.environ['AI_PLAYBOOK_SHARED_MARKER']\n"
            "        target = Path(shared)\n"
            "        target.write_text('shared')\n",
        )
        module = runner_module._module_from_path(source)
        self.assertFalse(runner_module._class_method_shards_are_safe(
            module.TestSharedEnvironmentAliasWrite
        ))
        classification, _ = runner_module._scheduling_class(source)
        self.assertEqual(classification, "unknown-serial")

    def test_class_method_env_aliases_are_scoped_per_fixture_and_test_function(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_function_scoped_env_alias.py",
            "import os, tempfile, unittest\nfrom pathlib import Path\n"
            "class TestPrivateEnvironmentTarget(unittest.TestCase):\n"
            "    def setUp(self):\n"
            "        self.tmp = tempfile.TemporaryDirectory()\n"
            "        env = dict(os.environ)\n"
            "        self.base_env = env\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            "    def test_write_private_path(self):\n"
            "        env = dict(self.base_env)\n"
            "        env['AI_PLAYBOOK_SHARED_MARKER'] = str(Path(self.tmp.name) / 'marker')\n"
            "        Path(env['AI_PLAYBOOK_SHARED_MARKER']).write_text('private')\n",
        )
        module = runner_module._module_from_path(source)

        self.assertTrue(runner_module._class_method_shards_are_safe(
            module.TestPrivateEnvironmentTarget
        ))
        classification, _ = runner_module._scheduling_class(source)
        self.assertEqual(classification, "unknown-serial")

    def test_pytest_env_write_isolated_by_function_scoped_fixture_is_parallel_safe(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_pytest_fixture_scope.py",
            "import os\nfrom pathlib import Path\nimport pytest\n"
            "@pytest.fixture\n"
            "def scoped_marker(tmp_path, monkeypatch):\n"
            "    marker = tmp_path / 'marker'\n"
            "    monkeypatch.setenv('AI_PLAYBOOK_SHARED_MARKER', str(marker))\n"
            "    return marker\n"
            "def test_write_scoped_environment_path(scoped_marker):\n"
            "    Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text('private')\n",
        )

        classification, _ = runner_module._scheduling_class(source)

        self.assertEqual(classification, "isolated-fixture")

    def test_pytest_env_write_with_unscoped_value_remains_serial(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_pytest_unscoped_env.py",
            "import os\nfrom pathlib import Path\n"
            "def test_write_inherited_environment_path(tmp_path):\n"
            "    Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text('shared')\n",
        )

        classification, _ = runner_module._scheduling_class(source)

        self.assertEqual(classification, "unknown-serial")

    def test_pytest_dynamic_fixture_scope_write_remains_serial(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_pytest_dynamic_fixture_scope.py",
            "import os\nfrom pathlib import Path\nimport pytest\n"
            "def choose_scope(*, fixture_name, config): return 'session'\n"
            "@pytest.fixture(scope=choose_scope)\n"
            "def shared_root(tmp_path_factory): return tmp_path_factory.mktemp('shared')\n"
            "def test_write_shared_root(shared_root):\n"
            "    Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text(str(shared_root))\n",
        )

        classification, _ = runner_module._scheduling_class(source)

        self.assertEqual(classification, "unknown-serial")

    def test_pytest_tmp_path_factory_shared_directory_remains_serial(self):
        import run_required_test_suite as runner_module

        source = self.write_suite(
            "test_pytest_shared_factory_path.py",
            "import pytest\nfrom pathlib import Path\n"
            "@pytest.fixture\n"
            "def shared_root(tmp_path_factory):\n"
            "    return tmp_path_factory.mktemp('shared', numbered=False)\n"
            "def test_write_shared_root(shared_root):\n"
            "    Path(shared_root / 'marker').write_text('shared')\n",
        )

        classification, _ = runner_module._scheduling_class(source)

        self.assertEqual(classification, "unknown-serial")

    def test_shard_exception_is_recorded_and_all_consumers_are_joined(self):
        import asyncio
        import run_required_test_suite as runner_module

        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=2)
        source = self.write_suite("test_shard_queue.py", "def test_placeholder(): pass\n")
        shards = [
            {"shard_id": f"shard-{index}", "test_ids": [f"case-{index}"]}
            for index in range(4)
        ]
        active = 0
        peak_active = 0

        async def run_shard(path, policy, shard, classification, evidence, deadline, queued_at):
            nonlocal active, peak_active
            active += 1
            peak_active = max(peak_active, active)
            try:
                await asyncio.sleep(0.01)
                if shard["shard_id"] == "shard-0":
                    raise RuntimeError("injected shard failure")
                return {"shard_id": shard["shard_id"], "outcome": "passed", "test_ids": shard["test_ids"]}
            finally:
                active -= 1

        runner._run_shard = run_shard
        results = asyncio.run(runner._run_shard_queue(
            source.resolve(), "unittest", shards, "unknown-serial", {},
            time.monotonic() + 5, 2,
        ))

        self.assertEqual(active, 0)
        self.assertLessEqual(peak_active, 2)
        self.assertEqual([result["shard_id"] for result in results], [f"shard-{index}" for index in range(4)])
        self.assertEqual(results[0]["outcome"], "error")
        self.assertEqual(results[0]["errors"], 1)
        self.assertEqual(results[0]["test_ids"], ["case-0"])
        self.assertTrue(all(result["outcome"] == "passed" for result in results[1:]))

    def test_process_waiting_for_worker_slot_does_not_launch_after_deadline(self):
        import asyncio
        import run_required_test_suite as runner_module

        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
        attempted_launches = []

        async def forbid_launch(*args, **kwargs):
            attempted_launches.append(True)
            raise AssertionError("deadline must be checked before process creation")

        async def exercise():
            await runner.semaphore.acquire()
            with patch.object(asyncio, "create_subprocess_exec", new=forbid_launch):
                process_task = asyncio.create_task(runner._run_process([], deadline=time.monotonic() + 0.05))
                await asyncio.sleep(0.08)
                runner.semaphore.release()
                return await process_task

        result = asyncio.run(exercise())

        self.assertEqual(result.outcome, "timeout")
        self.assertEqual(attempted_launches, [])

    def test_zero_exit_cannot_hide_incomplete_or_duplicate_shard_accounting(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        source = self.write_suite("test_accounting.py", "# synthetic shard source\n")
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
        expected = [
            "test_accounting.TestCase.test_one",
            "test_accounting.TestCase.test_two",
        ]
        shard = {"shard_id": "test_accounting.TestCase", "test_ids": expected}
        process = SimpleNamespace(
            outcome="completed", returncode=0, stdout="child exited zero\n", stderr="",
            started_at=1.0, ended_at=2.0,
        )
        complete = {
            "ok": True, "collected_ids": expected, "executed_ids": expected,
            "collected": 2, "executed": 2, "failures": 0, "errors": 0, "skipped": 0,
        }
        cases = {
            "duplicated execution ID": {
                **complete, "executed_ids": [expected[0], expected[0]],
            },
            "duplicated collected ID": {
                **complete, "collected_ids": [expected[0], expected[0]],
            },
            "missing counts": {
                key: value for key, value in complete.items()
                if key not in {"collected", "executed"}
            },
        }
        for name, worker in cases.items():
            with self.subTest(name=name):
                record = runner._shard_record(
                    source.resolve(), shard, "read-only", {}, 0.9, process, worker,
                )
                self.assertEqual(record["returncode"], 0)
                self.assertEqual(record["outcome"], "accounting_error")

    def test_load_flap_under_load_shape_admitted_and_protected_shapes_stay(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        source = self.write_suite("test_load_flap.py", "# synthetic shard source\n")
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
        expected = [
            "test_load_flap.TestCase.test_one",
            "test_load_flap.TestCase.test_two",
        ]
        shard = {"shard_id": "test_load_flap.TestCase", "test_ids": expected}
        process = SimpleNamespace(
            outcome="completed", returncode=0, stdout="", stderr="",
            started_at=1.0, ended_at=2.0,
        )
        complete = {
            "ok": True, "collected_ids": expected, "executed_ids": expected,
            "collected": 2, "executed": 2, "failures": 0, "errors": 0, "skipped": 0,
        }
        # Witnessed under-load shape: missing executed ids only, no drift.
        under_load = {**complete, "executed_ids": expected[:1], "executed": 1}
        record = runner._shard_record(
            source.resolve(), shard, "read-only", {}, 0.9, process, under_load,
        )
        self.assertEqual(record["outcome"], "load_flap")
        self.assertFalse(record["execution_exact"])
        self.assertTrue(runner_module.RequiredTestSuiteRunner._is_zero_failure_flap(record))

        not_admitted = {
            "foreign executed id": {
                **complete,
                "executed_ids": [expected[0], "test_load_flap.TestCase.test_foreign"],
            },
            "count drift": {**complete, "executed_ids": expected[:1], "executed": 2},
            "not-ok worker with empty executed ids": {
                "ok": False, "collected_ids": [], "executed_ids": [],
                "collected": 0, "executed": 0, "failures": 0, "errors": 0, "skipped": 0,
            },
        }
        for name, worker in not_admitted.items():
            with self.subTest(name=name):
                record = runner._shard_record(
                    source.resolve(), shard, "read-only", {}, 0.9, process, worker,
                )
                self.assertEqual(record["outcome"], "accounting_error")
                self.assertFalse(runner_module.RequiredTestSuiteRunner._is_zero_failure_flap(record))

    def test_shard_record_classifies_real_failures_before_accounting_checks(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        source = self.write_suite("test_shard_classifier.py", "# synthetic shard source\n")
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
        expected = [
            "test_shard_classifier.TestCase.test_one",
            "test_shard_classifier.TestCase.test_two",
        ]
        shard = {"shard_id": "test_shard_classifier.TestCase", "test_ids": expected}

        # Witnessed 2026-11-28 shape: exact counts, real failure, non-zero exit (ok=False).
        failing_process = SimpleNamespace(
            outcome="completed", returncode=1, stdout="", stderr="AssertionError\n",
            started_at=1.0, ended_at=2.0,
        )
        failing_worker = {
            "ok": False, "collected_ids": expected, "executed_ids": expected,
            "collected": 2, "executed": 2, "failures": 1, "errors": 0, "skipped": 0,
        }
        record = runner._shard_record(
            source.resolve(), shard, "read-only", {}, 0.9, failing_process, failing_worker,
        )
        self.assertEqual(record["outcome"], "failed")

        # Real error with non-zero exit also classifies failed.
        error_worker = {**failing_worker, "failures": 0, "errors": 1}
        error_record = runner._shard_record(
            source.resolve(), shard, "read-only", {}, 0.9, failing_process, error_worker,
        )
        self.assertEqual(error_record["outcome"], "failed")

        # Broken shards stay accounting_error: missing worker JSON.
        no_json_record = runner._shard_record(
            source.resolve(), shard, "read-only", {}, 0.9, failing_process, None,
        )
        self.assertEqual(no_json_record["outcome"], "accounting_error")
        # The witnessed under-load zero-failure subset (missing executed ids,
        # no drift) classifies load_flap and enters the retry path (table
        # extension below).
        load_flap_worker = {
            "ok": True, "collected_ids": expected, "executed_ids": expected[:1],
            "collected": 2, "executed": 1, "failures": 0, "errors": 0, "skipped": 0,
        }
        load_flap_record = runner._shard_record(
            source.resolve(), shard, "read-only", {}, 0.9,
            SimpleNamespace(outcome="completed", returncode=0, stdout="", stderr="", started_at=1.0, ended_at=2.0),
            load_flap_worker,
        )
        self.assertEqual(load_flap_record["outcome"], "load_flap")

        # Healthy baselines stay passed or skipped.
        ok_process = SimpleNamespace(
            outcome="completed", returncode=0, stdout="", stderr="",
            started_at=1.0, ended_at=2.0,
        )
        passed_worker = {
            "ok": True, "collected_ids": expected, "executed_ids": expected,
            "collected": 2, "executed": 2, "failures": 0, "errors": 0, "skipped": 0,
        }
        self.assertEqual(
            runner._shard_record(source.resolve(), shard, "read-only", {}, 0.9, ok_process, passed_worker)["outcome"],
            "passed",
        )
        skipped_worker = {**passed_worker, "skipped": 2}
        self.assertEqual(
            runner._shard_record(source.resolve(), shard, "read-only", {}, 0.9, ok_process, skipped_worker)["outcome"],
            "skipped",
        )

    def test_pytest_mixed_suite_reports_each_node_id_and_counts_failures_and_skips(self):
        self.write_suite(
            "test_mixed.py",
            "import unittest\nimport pytest\n"
            "class TestCase(unittest.TestCase):\n    def test_class_case(self): self.assertTrue(True)\n"
            "def test_function_case(): assert True\n"
            "def test_skipped_case(): pytest.skip('fixture skip')\n"
            "def test_failed_case(): assert False\n",
        )
        result = self.run_runner("--suite", "test_mixed.py", "--workers", "1")
        self.assertNotEqual(result.returncode, 0)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["collected"], 4)
        self.assertEqual(suite["executed"], 4)
        self.assertEqual(suite["skipped"], 1)
        self.assertEqual(suite["failures"], 1)
        self.assertEqual(suite["outcome"], "failed")
        ids = [test_id for shard in suite["shards"] for test_id in shard["test_ids"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(shard["source_suite"] == "scripts/test_mixed.py" for shard in suite["shards"]))

    def test_hostile_python_and_pytest_environment_is_pinned_to_configured_venv(self):
        witness = Path(self.tmp.name) / "environment.json"
        hostile = Path(self.tmp.name) / "hostile"
        fake_bin = hostile / "bin"
        fake_py = hostile / "pythonpath"
        fake_bin.mkdir(parents=True)
        fake_py.mkdir(parents=True)
        (fake_bin / "python3").write_text("#!/bin/sh\nexit 97\n", encoding="utf-8")
        (fake_bin / "python3").chmod(0o755)
        (fake_py / "pytest.py").write_text("raise RuntimeError('hostile pytest imported')\n", encoding="utf-8")
        (fake_py / "runner_helper.py").write_text("VALUE = 'hostile'\n", encoding="utf-8")
        (self.repo / "scripts" / "runner_helper.py").write_text("VALUE = 'configured-helper'\n", encoding="utf-8")
        self.write_suite(
            "test_environment.py",
            "import json, os, sys\nimport pytest\nimport runner_helper\nfrom pathlib import Path\n"
            "def test_environment():\n"
            "    Path(os.environ['AI_PLAYBOOK_RUNNER_WITNESS']).write_text(json.dumps({"
            "'executable': sys.executable, 'pytest': pytest.__file__, 'helper': runner_helper.__file__,"
            "'helper_value': runner_helper.VALUE, 'venv': os.environ['AI_PLAYBOOK_TEST_VENV'],"
            "'path': os.environ['PATH'], 'pythonpath': os.environ.get('PYTHONPATH'),"
            "'pythonhome': os.environ.get('PYTHONHOME')}))\n",
        )
        env = {
            "AI_PLAYBOOK_TEST_VENV": str(hostile / "no-such-venv"),
            "PATH": str(fake_bin),
            "PYTHONPATH": str(fake_py),
            "PYTHONHOME": str(hostile / "not-a-python-home"),
            "PYTEST_ADDOPTS": "-k no_such_case",
            "PYTEST_PLUGINS": "missing_hostile_plugin",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "0",
            "AI_PLAYBOOK_RUNNER_WITNESS": str(witness),
        }
        import run_required_test_suite
        runner = run_required_test_suite.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
            cleanup_grace=.1, focused_suites=["test_environment.py"], json_report=self.report,
        )
        with patch.dict(os.environ, env, clear=False):
            report = runner.run()
            runner.write_report(report)
        self.assertEqual(report["status"], "passed", report)
        observed = json.loads(witness.read_text(encoding="utf-8"))
        venv = Path(sys.executable).parent
        self.assertEqual(Path(observed["executable"]).parent, venv)
        self.assertEqual(Path(observed["venv"]), venv)
        self.assertTrue(Path(observed["pytest"]).resolve().is_relative_to(venv.parent.resolve()))
        self.assertEqual(observed["helper_value"], "configured-helper")
        self.assertTrue(Path(observed["helper"]).resolve().is_relative_to((self.repo / "scripts").resolve()))
        self.assertEqual(observed["path"].split(os.pathsep)[0], str(venv))
        self.assertIsNone(observed["pythonhome"])
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["executed"], 1, "pytest deselection must not produce a false green")

    def test_child_timeout_kills_a_term_ignoring_descendant_and_writes_failure_report(self):
        pidfile = Path(self.tmp.name) / "descendant.pid"
        self.write_suite(
            "test_timeout.py",
            "import json, os, signal, subprocess, sys, time\nfrom pathlib import Path\n"
            "def test_slow():\n"
            "    child = subprocess.Popen([sys.executable, '-c', "
            "'import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(300)'])\n"
            f"    Path({str(pidfile)!r}).write_text(json.dumps({{'pid': child.pid, 'pgid': os.getpgid(child.pid), 'worker_pgid': os.getpgrp()}}))\n"
            "    time.sleep(30)\n",
        )
        result = self.run_runner(
            "--suite", "test_timeout.py", "--workers", "1", "--per-script-timeout", "1",
            "--suite-timeout", "5", "--cleanup-grace", "0.1", "--timeout-context", "strict", timeout=8,
        )
        self.assertEqual(result.returncode, 76, "a zero-failure timeout is a load flap")
        report = self.read_report()
        suite = report["suites"][0]
        self.assertEqual(suite["outcome"], "timeout", suite)
        self.assertTrue(suite["report_complete"])
        self.assertIn("duration_evidence", report)
        self.assertEqual(len(report["duration_evidence"]), 1)
        evidence = report["duration_evidence"][0]
        self.assertEqual(evidence["source_suite"], "scripts/test_timeout.py")
        self.assertEqual(evidence["outcome"], "timeout")
        self.assertEqual(evidence["observed_duration"], suite["duration"])
        self.assertEqual(evidence["fixed_cap"], 1.0)
        self.assertEqual(evidence["ratio"], round(suite["duration"] / 1.0, 2))
        self.assertEqual(len(evidence["shards"]), 1)
        timed_shard = suite["shards"][0]
        self.assertEqual(timed_shard["outcome"], "timeout")
        self.assertGreater(timed_shard["duration"], 0.0)
        self.assertEqual(evidence["shards"][0]["outcome"], "timeout")
        self.assertEqual(evidence["shards"][0]["observed_duration"], timed_shard["duration"])
        self.assertEqual(evidence["shards"][0]["fixed_cap"], 1.0)
        self.assertEqual(evidence["shards"][0]["ratio"], round(timed_shard["duration"] / 1.0, 2))
        self.assertTrue(pidfile.exists())
        process_identity = json.loads(pidfile.read_text())
        pid = process_identity["pid"]
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            pass
        else:
            state = subprocess.run(["ps", "-o", "pid=,ppid=,pgid=,state=,command=", "-p", str(pid)], capture_output=True, text=True)
            try:
                fields = state.stdout.strip().split()
                self.assertTrue(not fields or fields[3].startswith("Z"),
                                f"descendant is still live: {state.stdout.strip()} identity={process_identity}")
            finally:
                try:
                    os.killpg(process_identity["pgid"], signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def test_routine_context_lets_a_slow_green_suite_pass_and_records_liveness(self):
        self.write_suite(
            "test_slow_green.py",
            "import time\n"
            "def test_slow_but_green(): time.sleep(2.5)\n",
        )
        result = self.run_runner(
            "--suite", "test_slow_green.py", "--workers", "1", "--per-script-timeout", "2",
            "--suite-timeout", "30", "--cleanup-grace", "0.1", timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["outcome"], "passed", suite)
        shard = suite["shards"][0]
        self.assertEqual(shard["outcome"], "passed")
        self.assertGreaterEqual(shard["duration"], 2.0, "the shard must survive past the strict wall")
        self.assertIn("liveness_file", shard, "the routine shard record must carry its liveness file path")

    def test_routine_health_silence_stops_a_wedged_shard_with_timeout_outcome(self):
        import run_required_test_suite as runner_module
        self.write_suite(
            "test_wedged.py",
            "import time\n"
            "def test_wedged(): time.sleep(30)\n",
        )
        runner = runner_module.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
            cleanup_grace=0.1, focused_suites=["test_wedged.py"], json_report=self.report,
        )
        with patch.object(runner_module, "HEALTH_SILENCE_SECONDS", 1.0):
            report = runner.run()
            runner.write_report(report)
        self.assertNotEqual(report["status"], "passed")
        self.assertTrue(report["report_complete"])
        suite = report["suites"][0]
        self.assertEqual(suite["outcome"], "timeout", suite)
        shard = suite["shards"][0]
        self.assertEqual(shard["outcome"], "timeout", shard)
        self.assertIn("health-silence", shard["output_tail"])
        self.assertIn("liveness_file", shard)

    def test_worker_heartbeat_appends_to_liveness_file_on_cadence(self):
        import run_required_test_suite as runner_module
        liveness = Path(self.tmp.name) / "liveness" / "shard.jsonl"
        heartbeat = runner_module._LivenessHeartbeat(str(liveness), cadence=0.05)
        heartbeat.start()
        try:
            self.assertTrue(liveness.exists(), "start must create the liveness file")
            time.sleep(0.2)
            lines = [line for line in liveness.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertGreaterEqual(len(lines), 2, "heartbeats must arrive on the cadence")
            records = [json.loads(line) for line in lines]
            self.assertTrue(all(record.get("kind") == "heartbeat" for record in records))
        finally:
            heartbeat.stop()
        heartbeat._thread.join(timeout=2)
        self.assertFalse(heartbeat._thread.is_alive())

    def test_zero_failure_flap_recovers_with_recorded_attempts_and_exact_accounting(self):
        import run_required_test_suite as runner_module
        self.write_suite("test_flap.py", "def test_flappy(): assert True\n")
        runner = runner_module.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
            cleanup_grace=0.1, retry_budget=5.0, retry_base_delay=0.05,
            focused_suites=["test_flap.py"], json_report=self.report,
        )
        # The collection result is fabricated, as in the sibling test, so no
        # collection child can flake under load.
        collection_marker = {
            "ok": True,
            "collection_exit": 0,
            "runner": "pytest",
            "test_ids": ["scripts/test_flap.py::test_flappy"],
            "groups": [{
                "shard_id": "scripts/test_flap.py::test_flappy",
                "test_ids": ["scripts/test_flap.py::test_flappy"],
            }],
        }

        async def fake_worker(mode, path, policy, deadline, *args, **kwargs):
            return runner_module._ProcessResult(
                "completed", 0,
                runner_module.MARKER + json.dumps(collection_marker, sort_keys=True, separators=(",", ":")),
                "", 0.0, 0.01, None,
            )

        calls = 0

        async def flaky_once(path, policy, shard, classification, evidence, source_deadline, queued_at):
            nonlocal calls
            calls += 1
            if calls == 1:
                return {
                    "shard_id": shard["shard_id"], "source_suite": "scripts/test_flap.py",
                    "scheduling_class": classification, "scheduling_evidence": evidence,
                    "source_sha256": None, "test_ids": list(shard["test_ids"]),
                    "collected_ids": list(shard["test_ids"]), "executed_ids": list(shard["test_ids"]),
                    "queued_at": queued_at, "started_at": queued_at, "ended_at": queued_at + 0.01,
                    "duration": 0.01, "queue_wait": 0.0, "collected": 1, "executed": 1,
                    "failures": 0, "errors": 0, "skipped": 0, "outcome": "accounting_error",
                    "returncode": 1, "collection_exact": True, "execution_exact": True,
                    "counts_exact": True, "stdout_sha256": "", "stderr_sha256": "", "output_tail": "",
                }
            return {
                "shard_id": shard["shard_id"], "source_suite": "scripts/test_flap.py",
                "scheduling_class": classification, "scheduling_evidence": evidence,
                "source_sha256": None, "test_ids": list(shard["test_ids"]),
                "collected_ids": list(shard["test_ids"]), "executed_ids": list(shard["test_ids"]),
                "queued_at": queued_at, "started_at": queued_at, "ended_at": queued_at + 0.01,
                "duration": 0.01, "queue_wait": 0.0, "collected": 1, "executed": 1,
                "failures": 0, "errors": 0, "skipped": 0, "outcome": "passed",
                "returncode": 0, "collection_exact": True, "execution_exact": True,
                "counts_exact": True, "stdout_sha256": "", "stderr_sha256": "", "output_tail": "",
            }

        with patch.object(runner, "_worker", side_effect=fake_worker), \
                patch.object(runner, "_run_shard_once", side_effect=flaky_once):
            report = runner.run()
        self.assertEqual(report["status"], "passed", report)
        suite = report["suites"][0]
        self.assertEqual(suite["outcome"], "passed")
        self.assertTrue(suite["accounting_exact"])
        self.assertEqual(len(suite["shards"]), 1, "shards list keeps one final record per shard")
        attempts = suite["shards"][0]["attempts"]
        self.assertEqual(len(attempts), 2)
        self.assertEqual(attempts[0], {"attempt": 1, "delay": 0.0, "outcome": "accounting_error"})
        self.assertEqual(attempts[1]["attempt"], 2)
        self.assertAlmostEqual(attempts[1]["delay"], 0.05)
        self.assertEqual(attempts[1]["outcome"], "passed")

    def test_collect_worker_cleanup_error_reaches_the_collection_error(self):
        import run_required_test_suite as runner_module
        self.write_suite("test_collect_marker.py", "def test_one(): assert True\n")
        cases = {
            "cleanup-only": ({"ok": False, "cleanup_error": "ps timed out"}, ["ps timed out"], "cleanup_error: ps timed out"),
            "error-only": ({"ok": False, "error": "boom"}, ["boom"], "boom"),
            "both": ({"ok": False, "error": "boom", "cleanup_error": "ps timed out"}, ["boom", "ps timed out"], "boom; cleanup_error: ps timed out"),
        }
        for name, (marker, reasons, exact) in cases.items():
            with self.subTest(name):
                runner = runner_module.RequiredTestSuiteRunner(
                    self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
                    cleanup_grace=0.1, focused_suites=["test_collect_marker.py"], json_report=self.report,
                )

                async def fake_worker(mode, path, policy, deadline, *args, _marker=marker, **kwargs):
                    return runner_module._ProcessResult(
                        "completed", 0,
                        runner_module.MARKER + json.dumps(_marker, sort_keys=True, separators=(",", ":")),
                        "", 0.0, 0.01, None,
                    )

                with patch.object(runner, "_worker", side_effect=fake_worker):
                    report = runner.run()
                suite = report["suites"][0]
                self.assertEqual(suite["outcome"], "collection_error", suite)
                for reason in reasons:
                    self.assertIn(reason, suite["collection_error"])
                if exact:
                    self.assertEqual(suite["collection_error"], exact)

    def test_unrecovered_load_flap_keeps_suite_red(self):
        import run_required_test_suite as runner_module
        self.write_suite(
            "test_load_flap_red.py",
            "import unittest\n"
            "class TestOne(unittest.TestCase):\n"
            "    def test_one(self): self.assertTrue(True)\n",
        )
        runner = runner_module.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=30, suite_timeout=90,
            cleanup_grace=0.1, retry_budget=0.0, retry_base_delay=0.05,
            focused_suites=["test_load_flap_red.py"], json_report=self.report,
        )
        # The shard record is fabricated; the real collection subprocess is
        # bypassed so the test cannot flake on collection under fleet load.
        collection_marker = {
            "ok": True,
            "test_ids": ["test_load_flap_red.TestOne.test_one"],
            "groups": [{
                "shard_id": "test_load_flap_red.TestOne",
                "test_ids": ["test_load_flap_red.TestOne.test_one"],
                "method_shardable": True,
            }],
        }

        async def fake_worker(mode, path, policy, deadline, *args, **kwargs):
            return runner_module._ProcessResult(
                "completed", 0,
                runner_module.MARKER + json.dumps(collection_marker, sort_keys=True, separators=(",", ":")),
                "", 0.0, 0.01, None,
            )

        async def always_load_flap(path, policy, shard, classification, evidence, source_deadline, queued_at):
            return {
                "shard_id": shard["shard_id"], "source_suite": "scripts/test_load_flap_red.py",
                "scheduling_class": classification, "scheduling_evidence": evidence,
                "source_sha256": None, "test_ids": list(shard["test_ids"]),
                "collected_ids": list(shard["test_ids"]), "executed_ids": [],
                "queued_at": queued_at, "started_at": queued_at, "ended_at": queued_at + 0.01,
                "duration": 0.01, "queue_wait": 0.0, "collected": 1, "executed": 0,
                "failures": 0, "errors": 0, "skipped": 0, "outcome": "load_flap",
                "returncode": 0, "collection_exact": True, "execution_exact": False,
                "counts_exact": False, "stdout_sha256": "", "stderr_sha256": "", "output_tail": "",
            }

        with patch.object(runner, "_worker", side_effect=fake_worker), \
                patch.object(runner, "_run_shard_once", side_effect=always_load_flap):
            report = runner.run()
        suite = report["suites"][0]
        self.assertEqual(suite["outcome"], "accounting_error")
        self.assertFalse(suite["accounting_exact"])
        self.assertEqual(suite["shards"][0]["outcome"], "load_flap")
        self.assertEqual(len(suite["shards"][0]["attempts"]), 1, "retry_budget=0 admits no retry")

    def test_flap_retry_scales_waits_respects_budget_and_skips_real_failures(self):
        import run_required_test_suite as runner_module
        self.write_suite("test_real_fail.py", "def test_broken(): assert False\n")
        fail_runner = runner_module.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
            cleanup_grace=0.1, retry_budget=5.0, retry_base_delay=0.05,
            focused_suites=["test_real_fail.py"], json_report=self.report,
        )
        fail_report = fail_runner.run()
        self.assertEqual(fail_report["suites"][0]["outcome"], "failed")
        self.assertEqual(len(fail_report["suites"][0]["shards"][0]["attempts"]), 1, "real failure must never retry")

        # Repeated zero-failure timeouts scale delays and stop when retry_budget expires.
        self.write_suite("test_always_flap.py", "def test_one(): assert True\n")
        budget_runner = runner_module.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
            cleanup_grace=0.1, retry_budget=0.22, retry_base_delay=0.05,
            retry_pre_pause=0.06,
            focused_suites=["test_always_flap.py"], json_report=self.report,
        )

        async def always_timeout(path, policy, shard, classification, evidence, source_deadline, queued_at):
            return {
                "shard_id": shard["shard_id"], "source_suite": "scripts/test_always_flap.py",
                "scheduling_class": classification, "scheduling_evidence": evidence,
                "source_sha256": None, "test_ids": list(shard["test_ids"]),
                "collected_ids": [], "executed_ids": [],
                "queued_at": queued_at, "started_at": queued_at, "ended_at": queued_at + 0.01,
                "duration": 0.01, "queue_wait": 0.0, "collected": 0, "executed": 0,
                "failures": 0, "errors": 0, "skipped": 0, "outcome": "timeout",
                "returncode": -15, "collection_exact": False, "execution_exact": False,
                "counts_exact": False, "stdout_sha256": "", "stderr_sha256": "", "output_tail": "",
            }

        with patch.object(budget_runner, "_run_shard_once", side_effect=always_timeout):
            budget_report = budget_runner.run()
        suite = budget_report["suites"][0]
        self.assertEqual(suite["outcome"], "timeout")
        attempts = suite["shards"][0]["attempts"]
        self.assertGreaterEqual(len(attempts), 2)
        self.assertAlmostEqual(attempts[1]["delay"], 0.06, msg="pre-rerun pause must apply before first rerun")
        if len(attempts) >= 3:
            self.assertGreater(attempts[2]["delay"], attempts[1]["delay"], "subsequent waits must scale up")

    def test_cancel_during_retry_wait_records_cancelled_shape_and_attempts(self):
        import asyncio
        import run_required_test_suite as runner_module
        self.write_suite("test_cancel_retry.py", "def test_one(): assert True\n")
        runner = runner_module.RequiredTestSuiteRunner(
            self.repo, workers=1, per_script_timeout=10, suite_timeout=30,
            cleanup_grace=0.1, retry_budget=5.0, retry_base_delay=2.0,
            focused_suites=["test_cancel_retry.py"], json_report=self.report,
        )

        async def timeout_then_cancel(path, policy, shard, classification, evidence, source_deadline, queued_at):
            async def trigger_cancel():
                await asyncio.sleep(0.05)
                runner.cancel_reason = "signal"
                runner.cancelled.set()
            asyncio.create_task(trigger_cancel())
            return {
                "shard_id": shard["shard_id"], "source_suite": "scripts/test_cancel_retry.py",
                "scheduling_class": classification, "scheduling_evidence": evidence,
                "source_sha256": None, "test_ids": list(shard["test_ids"]),
                "collected_ids": [], "executed_ids": [],
                "queued_at": queued_at, "started_at": queued_at, "ended_at": queued_at + 0.01,
                "duration": 0.01, "queue_wait": 0.0, "collected": 0, "executed": 0,
                "failures": 0, "errors": 0, "skipped": 0, "outcome": "timeout",
                "returncode": -15, "collection_exact": False, "execution_exact": False,
                "counts_exact": False, "stdout_sha256": "", "stderr_sha256": "", "output_tail": "",
            }

        with patch.object(runner, "_run_shard_once", side_effect=timeout_then_cancel):
            report = runner.run()
        self.assertNotEqual(report["status"], "passed")
        suite = report["suites"][0]
        self.assertEqual(suite["outcome"], "cancelled")
        shard = suite["shards"][0]
        self.assertEqual(shard["outcome"], "cancelled")
        self.assertEqual(shard["attempts"], [{"attempt": 1, "delay": 0.0, "outcome": "timeout"}])

    def test_inventory_drift_and_zero_collection_fail_closed(self):
        source = self.write_suite(
            "test_drift.py",
            "from pathlib import Path\n"
            "def test_changes_inventory():\n"
            "    Path(__file__).write_text('def test_after_drift(): pass\\n')\n",
        )
        result = self.run_runner("--suite", "test_drift.py", "--workers", "1")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotEqual(result.returncode, 76, "inventory drift is not a load flap")
        self.assertEqual(self.read_report()["suites"][0]["outcome"], "inventory_drift")

        source.write_text("# intentionally has no tests\n", encoding="utf-8")
        result = self.run_runner("--suite", "test_drift.py", "--workers", "1")
        self.assertNotEqual(result.returncode, 0)
        suite = self.read_report()["suites"][0]
        self.assertEqual(suite["collected"], 0)
        self.assertNotEqual(suite["outcome"], "passed")

    def test_unknown_suites_are_serial_and_queue_times_are_reported(self):
        active = Path(self.tmp.name) / "active"
        source = (
            "import os, time\nfrom pathlib import Path\n"
            "def test_shared_path():\n"
            "    marker = Path(os.environ['AI_PLAYBOOK_SHARED_MARKER'])\n"
            "    marker.mkdir()\n"
            "    time.sleep(.2)\n"
            "    marker.rmdir()\n"
        )
        self.write_suite("test_a.py", source)
        self.write_suite("test_b.py", source)
        result = self.run_runner(
            "--workers", "4", env={"AI_PLAYBOOK_SHARED_MARKER": str(active)}, timeout=45,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = self.read_report()
        self.assertEqual(len(report["suites"]), 2)
        for suite in report["suites"]:
            self.assertEqual(suite["scheduling_class"], "unknown-serial")
            self.assertGreaterEqual(suite["queue_wait"], 0)
            for shard in suite["shards"]:
                for field in ("queued_at", "started_at", "ended_at", "duration", "queue_wait", "collected", "executed", "outcome"):
                    self.assertIn(field, shard)

    def test_proven_safe_suite_runs_before_queued_unknown_serial_suite(self):
        marker = Path(self.tmp.name) / "unknown-started"
        self.write_suite(
            "test_a_unknown.py",
            "import time\nfrom pathlib import Path\n"
            f"def test_shared_path_write():\n    Path({str(marker)!r}).write_text('started')\n    time.sleep(.1)\n",
        )
        self.write_suite(
            "test_z_safe.py",
            "import time\n"
            "def test_read_only_work():\n    time.sleep(.2)\n",
        )

        result = self.run_runner("--workers", "4", timeout=45)

        self.assertEqual(result.returncode, 0, result.stderr)
        suites = {suite["source_suite"]: suite for suite in self.read_report()["suites"]}
        unknown = suites["scripts/test_a_unknown.py"]
        safe = suites["scripts/test_z_safe.py"]
        self.assertEqual(unknown["scheduling_class"], "unknown-serial")
        self.assertEqual(safe["scheduling_class"], "read-only")
        self.assertTrue(marker.is_file())
        self.assertLess(safe["started_at"], unknown["started_at"])
        self.assertLessEqual(safe["ended_at"], unknown["started_at"])

    def test_source_waiting_for_worker_slot_does_not_spend_its_script_budget(self):
        self.write_suite(
            "test_a_slow.py",
            "import time\n"
            "def test_slow(): time.sleep(2)\n",
        )
        self.write_suite(
            "test_b_fast.py",
            "def test_fast(): assert True\n",
        )

        result = self.run_runner(
            "--workers", "1", "--per-script-timeout", "1.0",
            "--suite-timeout", "5", "--cleanup-grace", "0.1", "--timeout-context", "strict", timeout=8,
        )

        self.assertNotEqual(result.returncode, 0, "the intentionally slow source must time out")
        suites = {suite["source_suite"]: suite for suite in self.read_report()["suites"]}
        self.assertEqual(suites["scripts/test_a_slow.py"]["outcome"], "timeout")
        self.assertEqual(suites["scripts/test_b_fast.py"]["outcome"], "passed")
        self.assertGreater(suites["scripts/test_b_fast.py"]["queue_wait"], 0.8)

    def test_unknown_suite_parallelizes_only_proven_independent_class_shards(self):
        marker = Path(self.tmp.name) / "unsafe-started"
        safe_methods = "".join(
            f"    def test_safe_{index:02d}(self): time.sleep(.2)\n"
            for index in range(7)
        )
        self.write_suite(
            "test_serial_batch.py",
            "import os, tempfile, time, unittest\nfrom pathlib import Path\n"
            "class TestAUnsafe(unittest.TestCase):\n"
            "    def test_shared_path_write(self):\n"
            "        Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text('unsafe')\n"
            "        time.sleep(.2)\n"
            "    def test_shared_path_write_again(self):\n"
            "        Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text('unsafe again')\n"
            "        time.sleep(.2)\n"
            "    def test_shared_path_write_last(self):\n"
            "        Path(os.environ['AI_PLAYBOOK_SHARED_MARKER']).write_text('unsafe last')\n"
            "        time.sleep(.2)\n"
            "class TestBSafe(unittest.TestCase):\n"
            "    def setUp(self): self.tmp = tempfile.TemporaryDirectory()\n"
            "    def tearDown(self): self.tmp.cleanup()\n"
            + safe_methods,
        )

        result = self.run_runner(
            "--suite", "test_serial_batch.py", "--workers", "4",
            env={"AI_PLAYBOOK_SHARED_MARKER": str(marker)}, timeout=45,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        report = self.read_report()
        suite = report["suites"][0]
        self.assertEqual(suite["scheduling_class"], "unknown-serial")
        shards = {shard["shard_id"]: shard for shard in suite["shards"]}
        unsafe = shards["test_serial_batch.TestAUnsafe"]
        safe = [shard for name, shard in shards.items()
                if name.startswith("unittest-method-batch-")]
        safe_ids = [test_id for shard in safe for test_id in shard["test_ids"]]
        self.assertEqual(len(unsafe["test_ids"]), 3, "unsafe methods must stay grouped")
        self.assertEqual(len(safe), 3, "safe methods should use one balanced batch per available worker")
        self.assertEqual(sorted(len(shard["test_ids"]) for shard in safe), [2, 2, 3])
        self.assertEqual(len(safe_ids), 7)
        self.assertEqual(len(safe_ids), len(set(safe_ids)))
        shard_ids = [test_id for shard in suite["shards"] for test_id in shard["test_ids"]]
        executed_ids = [test_id for shard in suite["shards"] for test_id in shard["executed_ids"]]
        self.assertEqual(len(shard_ids), len(set(shard_ids)))
        self.assertCountEqual(shard_ids, suite["collected_ids"])
        self.assertEqual(len(executed_ids), len(set(executed_ids)))
        self.assertCountEqual(executed_ids, suite["collected_ids"])
        self.assertLessEqual(report["max_active_children"], 4)
        self.assertTrue(marker.is_file())
        self.assertTrue(all(shard["outcome"] == "passed" for shard in shards.values()))
        self.assertTrue(any(
            shard["started_at"] < unsafe["ended_at"]
            and shard["ended_at"] > unsafe["started_at"]
            for shard in safe
        ), "a whole unsafe class may overlap proven-isolated class shards")

    def test_global_deadline_and_signal_cancellation_write_complete_partial_reports(self):
        marker = Path(self.tmp.name) / "started"
        pidfile = Path(self.tmp.name) / "signal-descendant.pid"
        self.write_suite(
            "test_slow.py",
            "import json, os, signal, subprocess, sys, time\nfrom pathlib import Path\n"
            "def test_slow():\n"
            "    child = subprocess.Popen([sys.executable, '-c', "
            "'import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(300)'])\n"
            f"    Path({str(pidfile)!r}).write_text(json.dumps({{'pid': child.pid, 'pgid': os.getpgid(child.pid)}}))\n"
            "    Path(os.environ['AI_PLAYBOOK_START_MARKER']).write_text('started')\n"
            "    time.sleep(20)\n",
        )
        result = self.run_runner(
            "--suite", "test_slow.py", "--workers", "1", "--per-script-timeout", "5",
            "--suite-timeout", "1", "--cleanup-grace", "0.1",
            env={"AI_PLAYBOOK_START_MARKER": str(marker)}, timeout=15,
        )
        report = self.read_report()
        self.assertTrue(report["report_complete"])
        self.assertIn(report["suites"][0]["outcome"], {"timeout", "cancelled"})
        if report["suites"][0]["outcome"] == "cancelled":  # a queued suite is cancelled by the deadline
            self.assertEqual(report.get("cancellation_reason"), "timeout")
        self.assertEqual(result.returncode, 76, result.stdout + result.stderr)  # real deadline shape is a load flap
        if pidfile.exists():  # a suite cancelled before it starts never writes the pid file
            self.assert_process_group_reaped(json.loads(pidfile.read_text()))

        self.report.unlink(missing_ok=True)
        marker.unlink(missing_ok=True)
        pidfile.unlink(missing_ok=True)
        waiting_marker = Path(self.tmp.name) / "waiting-suite-ran"
        self.write_suite(
            "test_waiting.py",
            "from pathlib import Path\n"
            "def test_never_started():\n"
            f"    Path({str(waiting_marker)!r}).write_text('ran')\n",
        )
        env = dict(os.environ)
        env["AI_PLAYBOOK_TEST_VENV"] = str(Path(sys.executable).parent)
        env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
        env.pop("AI_PLAYBOOK_REQUIRED_SUITE_REGISTRATION_DIR", None)
        env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
        env["AI_PLAYBOOK_TEST_SLOT_DIR"] = str(Path(self.tmp.name) / "slots")
        env["AI_PLAYBOOK_TEST_SLOTS"] = "1"
        env["AI_PLAYBOOK_START_MARKER"] = str(marker)
        for cancellation_signal in (signal.SIGTERM, signal.SIGINT):
            with self.subTest(signal=cancellation_signal.name):
                self.report.unlink(missing_ok=True)
                marker.unlink(missing_ok=True)
                pidfile.unlink(missing_ok=True)
                child = subprocess.Popen(
                    [sys.executable, str(RUNNER), "--repo-root", str(self.repo), "--json-report", str(self.report),
                     "--workers", "1", "--per-script-timeout", "10", "--suite-timeout", "15"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
                )
                deadline = time.monotonic() + 5
                while not marker.exists() and time.monotonic() < deadline and child.poll() is None:
                    time.sleep(.02)
                self.assertTrue(marker.exists(), "active suite should start before signal")
                child.send_signal(cancellation_signal)
                stdout, stderr = child.communicate(timeout=5)
                self.assertNotEqual(child.returncode, 0, (stdout, stderr))
                self.assertNotEqual(child.returncode, 76, "a signal cancel is not a load flap")
                report = self.read_report()
                self.assertTrue(report["partial"])
                self.assertTrue(report["report_complete"])
                suite_outcomes = {
                    Path(suite["source_suite"]).name: suite["outcome"]
                    for suite in report["suites"]
                }
                self.assertEqual(
                    suite_outcomes,
                    {"test_slow.py": "cancelled", "test_waiting.py": "cancelled"},
                )
                self.assertFalse(waiting_marker.exists(), "the queued suite must not run after cancellation")
                signal_child = json.loads(pidfile.read_text())
                self.assert_process_group_reaped(signal_child)

    def assert_process_group_reaped(self, process_identity):
        pid = process_identity["pid"]
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        state = subprocess.run(
            ["ps", "-o", "pid=,ppid=,pgid=,state=,command=", "-p", str(pid)],
            capture_output=True, text=True,
        )
        try:
            self.assertEqual(state.returncode, 0, f"ps failed: {state.stderr.strip()}")
            fields = state.stdout.strip().split()
            if fields:
                self.assertEqual(fields[0], str(pid), state.stdout.strip())
                self.assertTrue(fields[3].startswith("Z"),
                                f"descendant is still live: {state.stdout.strip()} identity={process_identity}")
            else:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    return
                self.fail(f"process snapshot omitted a live descendant: {process_identity}")
        finally:
            try:
                os.killpg(process_identity["pgid"], signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    def test_successful_child_exit_reaps_detached_descendant(self):
        pidfile = Path(self.tmp.name) / "successful-new-session-descendant.json"
        self.write_suite(
            "test_detached_success.py",
            "import json, os, subprocess, sys\nfrom pathlib import Path\n"
            "def test_ok():\n"
            "    child = subprocess.Popen([sys.executable, '-c', "
            "'import time; time.sleep(300)'], start_new_session=True, "
            "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
            f"    Path({str(pidfile)!r}).write_text(json.dumps("
            "{'pid': child.pid, 'pgid': os.getpgid(child.pid)}))\n",
        )
        result = self.run_runner(
            "--suite", "test_detached_success.py", "--workers", "1",
            "--per-script-timeout", "10", "--suite-timeout", "30",
            "--cleanup-grace", "1", timeout=45,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = self.read_report()
        self.assertEqual(report["suites"][0]["outcome"], "passed")
        self.assertTrue(pidfile.exists())
        self.assert_process_group_reaped(json.loads(pidfile.read_text()))

    def test_process_reaping_assertion_rejects_failed_ps_snapshot(self):
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            start_new_session=True,
        )
        identity = {"pid": child.pid, "pgid": os.getpgid(child.pid)}
        try:
            with patch("subprocess.run", return_value=subprocess.CompletedProcess(
                args=["ps"], returncode=1, stdout="", stderr="ps unavailable",
            )):
                with self.assertRaises(AssertionError):
                    self.assert_process_group_reaped(identity)
        finally:
            child.wait(timeout=2)

    def test_worker_cleanup_retries_a_transient_process_snapshot_failure(self):
        import run_required_test_suite as runner_module

        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            start_new_session=True,
        )
        original_snapshot = runner_module._worker_process_groups
        calls = 0

        def fail_once(root_pid, *, timeout):
            nonlocal calls
            calls += 1
            if calls == 1:
                return set(), "worker process-tree snapshot failed: transient"
            return original_snapshot(root_pid, timeout=timeout)

        try:
            with patch.object(runner_module, "_worker_process_groups", side_effect=fail_once):
                result = runner_module._cleanup_worker_descendants(1.0)
            self.assertIsNone(result)
            self.assertEqual(calls, 2)
            self.assertIsNotNone(
                child.poll(), "cleanup retry returned while the detached child was still running",
            )
        finally:
            if child.poll() is None:
                child.kill()
            child.wait(timeout=2)

    def slow_ps_run(self, *, slow_from_call: int, delay: float = 0.3):
        """Return a subprocess.run stand-in that slows only `ps` calls from `slow_from_call` on.

        A slow call raises TimeoutExpired when its timeout is shorter than the delay,
        so a runner that passes a tight timeout fails the way a saturated host does.
        The stand-in exposes `state`: `ps_calls` (all calls), `slowed` (calls that slept or
        timed out), and `timeouts` (each call's timeout argument).
        """
        real_run = subprocess.run
        state = {"ps_calls": 0, "slowed": 0, "timeouts": []}

        def run(args, *a, **kw):
            if args and args[0] == "ps":
                state["ps_calls"] += 1
                timeout = kw.get("timeout")
                state["timeouts"].append(timeout)
                if state["ps_calls"] >= slow_from_call:
                    state["slowed"] += 1
                    if timeout is not None and timeout < delay:
                        time.sleep(timeout)
                        raise subprocess.TimeoutExpired(args, timeout)
                    time.sleep(delay)
            return real_run(args, *a, **kw)

        run.state = state
        return run

    def spawn_term_ignoring_child(self) -> subprocess.Popen:
        ready = Path(self.tmp.name) / f"ready-{time.monotonic_ns()}"
        code = (
            "import pathlib, signal, time\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            f"pathlib.Path({str(ready)!r}).write_text('ready')\n"
            "time.sleep(60)\n"
        )
        child = subprocess.Popen([sys.executable, "-c", code], start_new_session=True)

        def reap():
            if child.poll() is None:
                child.kill()
            child.wait(timeout=2)

        self.addCleanup(reap)
        deadline = time.monotonic() + 10
        while not ready.exists():
            if time.monotonic() > deadline:
                self.fail("detached child never installed its SIGTERM handler")
            time.sleep(0.02)
        return child

    def test_worker_cleanup_snapshot_timeout_has_a_floor_that_grace_cannot_shrink(self):
        import run_required_test_suite as runner_module

        timeouts: list[float] = []

        def record(root_pid, *, timeout):
            timeouts.append(timeout)
            return set(), None

        with patch.object(runner_module, "_worker_process_groups", side_effect=record):
            self.assertIsNone(runner_module._cleanup_worker_descendants(0.1))
        self.assertGreaterEqual(
            timeouts[0], 2.55,
            "grace 0.1 gave the first process-tree snapshot a grace-derived timeout",
        )

    def test_worker_cleanup_snapshot_retry_has_the_same_floor(self):
        import run_required_test_suite as runner_module

        timeouts: list[float] = []

        def fail_once(root_pid, *, timeout):
            timeouts.append(timeout)
            if len(timeouts) == 1:
                return set(), "worker process-tree snapshot failed: transient"
            return set(), None

        with patch.object(runner_module, "_worker_process_groups", side_effect=fail_once):
            self.assertIsNone(runner_module._cleanup_worker_descendants(0.1))
        self.assertEqual(len(timeouts), 2)
        self.assertGreaterEqual(
            timeouts[1], 2.55,
            "grace 0.1 gave the snapshot retry a grace-derived timeout",
        )

    def test_worker_cleanup_passes_a_slow_snapshot_at_grace_0_1(self):
        import run_required_test_suite as runner_module

        slow = self.slow_ps_run(slow_from_call=1)
        with patch("subprocess.run", side_effect=slow):
            error = runner_module._cleanup_worker_descendants(0.1)
        self.assertGreaterEqual(slow.state["slowed"], 1, "the slow ps stand-in never slowed a call")
        self.assertIsNone(error, "a 0.3-second ps failed the snapshot at grace 0.1")

    def test_worker_cleanup_kills_a_term_ignoring_detached_group_when_verification_ps_is_slow(self):
        import run_required_test_suite as runner_module

        child = self.spawn_term_ignoring_child()
        slow = self.slow_ps_run(slow_from_call=1)
        with patch("subprocess.run", side_effect=slow), patch.object(
            runner_module, "_worker_process_groups", return_value=({child.pid}, None),
        ):
            error = runner_module._cleanup_worker_descendants(0.1)
        state = slow.state
        for index, timeout in enumerate(state["timeouts"]):
            self.assertGreaterEqual(
                timeout, 2.55,
                f"verification ps call {index} at grace 0.1 lost its floor: timeout {timeout}",
            )
        # The verification loop is skipped when the SIGTERM pass overruns its
        # 75 ms margin under load, so the pre-kill and post-kill listings are
        # the calls that always run.
        self.assertGreaterEqual(state["ps_calls"], 2, f"expected at least 2 verification ps calls, got {state['timeouts']}")
        self.assertIsNone(error, "a slow verification ps left a term-ignoring group unchecked")
        child.wait(timeout=5)
        self.assertEqual(child.returncode, -signal.SIGKILL)

    def test_worker_cleanup_returns_a_snapshot_error_within_eight_seconds_when_every_ps_times_out(self):
        import run_required_test_suite as runner_module

        real_run = subprocess.run

        def always_timeout(args, *a, **kw):
            if args and args[0] == "ps":
                time.sleep(kw.get("timeout") or 0)
                raise subprocess.TimeoutExpired(args, kw.get("timeout"))
            return real_run(args, *a, **kw)

        start = time.monotonic()
        with patch("subprocess.run", side_effect=always_timeout):
            error = runner_module._cleanup_worker_descendants(0.1)
        elapsed = time.monotonic() - start
        self.assertIsNotNone(error)
        self.assertIn("snapshot", error)
        self.assertLess(elapsed, 8.0)

    def test_worker_cleanup_normal_path_takes_one_snapshot_call_without_error(self):
        import run_required_test_suite as runner_module

        calls: list[float] = []

        def record(root_pid, *, timeout):
            calls.append(timeout)
            return set(), None

        with patch.object(runner_module, "_worker_process_groups", side_effect=record):
            self.assertIsNone(runner_module._cleanup_worker_descendants(0.1))
        self.assertEqual(len(calls), 1)

    def test_worker_exception_still_cleans_detached_child(self):
        import io
        from contextlib import redirect_stdout
        import run_required_test_suite as runner_module

        source = self.write_suite("test_worker_exception.py", "def test_one():\n    assert True\n")
        child = None

        def fail_after_starting_child(*_args):
            nonlocal child
            child = subprocess.Popen(
                [sys.executable, "-c", "import time; time.sleep(30)"],
                start_new_session=True,
            )
            raise RuntimeError("worker operation failed")

        output = io.StringIO()
        try:
            with patch.object(runner_module, "_run_unittest_shard", side_effect=fail_after_starting_child):
                with redirect_stdout(output):
                    result = runner_module._worker_main([
                        "--_worker", "run", "--_repo-root", str(self.repo),
                        "--_source", str(source), "--_policy", "unittest",
                        "--_shard", "test_one", "--_test-ids", "[]",
                        "--_cleanup-grace", "1",
                    ])
            self.assertEqual(result, 1)
            payload = json.loads(output.getvalue().removeprefix(runner_module.MARKER))
            self.assertEqual(payload["error"], "RuntimeError: worker operation failed")
            self.assertIsNotNone(child.poll(), "exception path left a detached child running")
        finally:
            if child is not None and child.poll() is None:
                child.kill()
                child.wait(timeout=2)

    def test_worker_exception_preserves_cleanup_error_in_result(self):
        import io
        from contextlib import redirect_stdout
        import run_required_test_suite as runner_module

        source = self.write_suite("test_worker_cleanup_error.py", "def test_one():\n    assert True\n")
        output = io.StringIO()
        with patch.object(runner_module, "_run_unittest_shard", side_effect=RuntimeError("worker failed")), patch.object(
            runner_module, "_cleanup_worker_descendants", return_value="cleanup failed",
        ), redirect_stdout(output):
            result = runner_module._worker_main([
                "--_worker", "run", "--_repo-root", str(self.repo),
                "--_source", str(source), "--_policy", "unittest",
                "--_shard", "test_one", "--_test-ids", "[]",
                "--_cleanup-grace", "1",
            ])

        payload = json.loads(output.getvalue().removeprefix(runner_module.MARKER))
        self.assertEqual(result, 1)
        self.assertEqual(payload["error"], "RuntimeError: worker failed")
        self.assertEqual(payload["cleanup_error"], "cleanup failed")

    def test_child_timeout_kills_a_term_ignoring_new_session_descendant(self):
        pidfile = Path(self.tmp.name) / "new-session-descendant.json"
        fake_bin = Path(self.tmp.name) / "fake-bin"
        fake_bin.mkdir()
        ps_marker = Path(self.tmp.name) / "ps-failure-attempts"
        fake_ps = fake_bin / "ps"
        fake_ps.write_text(
            "#!/bin/sh\n"
            "printf 'failed\\n' >> \"$PS_FAILURE_LOG\"\n"
            "exit 1\n",
            encoding="utf-8",
        )
        fake_ps.chmod(0o755)
        self.write_suite(
            "test_detached_timeout.py",
            "import json, os, signal, subprocess, sys, time\nfrom pathlib import Path\n"
            "def test_slow():\n"
            "    child = subprocess.Popen([sys.executable, '-c', "
            "'import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(300)'], "
            "start_new_session=True)\n"
            f"    Path({str(pidfile)!r}).write_text(json.dumps({{'pid': child.pid, 'pgid': os.getpgid(child.pid)}}))\n"
            "    time.sleep(30)\n",
        )
        result = self.run_runner(
            "--suite", "test_detached_timeout.py", "--workers", "1",
            "--per-script-timeout", "2", "--suite-timeout", "6",
            "--cleanup-grace", "1", "--timeout-context", "strict", timeout=10,
            env={
                "PATH": str(fake_bin) + os.pathsep + os.environ.get("PATH", ""),
                "PS_FAILURE_LOG": str(ps_marker),
            },
        )
        self.assertNotEqual(result.returncode, 0)
        report = self.read_report()
        self.assertTrue(report["report_complete"])
        suite = report["suites"][0]
        self.assertEqual(suite["outcome"], "timeout", suite)
        self.assertTrue(suite["report_complete"])
        self.assertTrue(pidfile.exists())
        self.assertTrue(ps_marker.exists(), "the PATH-selected process-tree snapshot should fail")
        # The stub fails persistently. The runner may move to its independent
        # system-path fallback early when the cleanup deadline is tight.
        self.assertNotIn("process-tree snapshot", suite["shards"][0]["output_tail"])
        self.assert_process_group_reaped(json.loads(pidfile.read_text()))

    # Spawn-time descendant registration canaries. Fixtures model the
    # reparented-grandchild shape witnessed in transcripts 1, 3, and 4 of
    # docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md:
    # the suite test spawns an intermediate that launches a detached
    # grandchild in its own session and exits, so the grandchild reparents to
    # the system initializer before any cleanup snapshot can attribute it
    # through the live parent chain. The registration variants call the
    # runner's spawn-time registration helper, which did not exist at Task 1
    # (the RED cause for the three canaries then); Task 2 landed it and the
    # canaries pass at HEAD.

    def _kill_group_defensively(self, pgid: int) -> None:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass

    def write_reparented_grandchild_fixture(self, *, register: bool, hold: bool) -> tuple[Path, Path]:
        """Write the transcript-1 fixture shape and return (payload, armed).

        The payload file carries the grandchild's pid, pgid, and the worker
        pid; it is written before registration so teardown can always contain
        the spawned process even when the registration call fails.
        """
        payload = Path(self.tmp.name) / "grandchild-identity.json"
        armed = Path(self.tmp.name) / "worker-armed.marker"
        identity_file = Path(self.tmp.name) / "intermediate-identity.json"
        intermediate = self.repo / "scripts" / "repro_intermediate.py"
        intermediate.write_text(
            "import json, os, subprocess, sys\n"
            "from pathlib import Path\n"
            "try:\n"
            "    grandchild = subprocess.Popen(\n"
            "        [sys.executable, '-c', 'import time; time.sleep(300)'],\n"
            "        start_new_session=True,\n"
            "        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,\n"
            "    )\n"
            "    Path(sys.argv[1]).write_text(json.dumps(\n"
            "        {'pid': grandchild.pid, 'pgid': os.getpgid(grandchild.pid)}))\n"
            "except BaseException:\n"
            "    grandchild.kill()\n"
            "    raise\n"
            "sys.exit(0)\n",
            encoding="utf-8",
        )
        self.write_suite(
            "test_reparented_registration.py",
            "import importlib.util, json, os, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "\n"
            f"INTERMEDIATE = {str(intermediate)!r}\n"
            f"IDENTITY_FILE = {str(identity_file)!r}\n"
            f"PAYLOAD_FILE = {str(payload)!r}\n"
            f"ARMED_FILE = {str(armed)!r}\n"
            f"RUNNER_SOURCE = {str(RUNNER)!r}\n"
            f"REGISTER = {register!r}\n"
            f"HOLD = {hold!r}\n"
            "\n"
            "\n"
            "def test_reparented_grandchild():\n"
            "    subprocess.run([sys.executable, INTERMEDIATE, IDENTITY_FILE],\n"
            "                   timeout=10, check=True)\n"
            "    identity = json.loads(Path(IDENTITY_FILE).read_text())\n"
            "    Path(PAYLOAD_FILE).write_text(json.dumps(\n"
            "        {'pid': identity['pid'], 'pgid': identity['pgid'],\n"
            "         'worker_pid': os.getpid()}))\n"
            "    ppid = subprocess.run(\n"
            "        ['ps', '-o', 'ppid=', '-p', str(identity['pid'])],\n"
            "        capture_output=True, text=True, timeout=5).stdout.strip()\n"
            "    assert ppid == '1', f'reparented grandchild expected; ppid={ppid!r}'\n"
            "    if REGISTER:\n"
            "        spec = importlib.util.spec_from_file_location(\n"
            "            'required_suite_runner_spawn_module', RUNNER_SOURCE)\n"
            "        module = importlib.util.module_from_spec(spec)\n"
            "        sys.modules[spec.name] = module\n"
            "        spec.loader.exec_module(module)\n"
            "        module.register_spawned_descendant(identity['pid'])\n"
            "    if HOLD:\n"
            "        Path(ARMED_FILE).write_text('armed')\n"
            "        time.sleep(20)\n",
        )
        return payload, armed

    def read_grandchild_payload(self, payload: Path) -> dict:
        deadline = time.monotonic() + 5
        while not payload.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(payload.exists(), "fixture must record the grandchild identity")
        identity = json.loads(payload.read_text(encoding="utf-8"))
        self.addCleanup(self._kill_group_defensively, identity["pgid"])
        return identity

    def popen_runner(self, *args: str) -> subprocess.Popen:
        child_env = dict(os.environ)
        child_env["AI_PLAYBOOK_TEST_VENV"] = str(Path(sys.executable).parent)
        child_env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + child_env.get("PATH", "")
        child_env.pop("PYTHONHOME", None)
        child_env.pop("PYTHONPATH", None)
        child_env.pop("AI_PLAYBOOK_REQUIRED_SUITE_REGISTRATION_DIR", None)
        child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
        child_env["AI_PLAYBOOK_TEST_SLOT_DIR"] = str(Path(self.tmp.name) / "slots")
        child_env["AI_PLAYBOOK_TEST_SLOTS"] = "1"
        command = [
            sys.executable, str(RUNNER), "--repo-root", str(self.repo),
            "--json-report", str(self.report), "--workers", "1",
            "--per-script-timeout", "10", "--suite-timeout", "30",
            "--cleanup-grace", "1", *args,
        ]
        return subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, env=child_env)

    def wait_for_worker_armed(self, child: subprocess.Popen, armed: Path) -> None:
        deadline = time.monotonic() + 30
        while not armed.exists() and child.poll() is None and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(
            armed.exists(),
            "worker never armed its registration marker; fixture timing, not containment",
        )

    def test_registered_grandchild_reaped_on_normal_completion(self):
        # Transcript 1: normal shard completion must terminate the registered
        # grandchild's process group and still report passed.
        payload, _armed = self.write_reparented_grandchild_fixture(register=True, hold=False)
        result = self.run_runner(
            "--suite", "test_reparented_registration.py", "--workers", "1",
            "--per-script-timeout", "10", "--suite-timeout", "30",
            "--cleanup-grace", "1", timeout=45,
        )
        identity = self.read_grandchild_payload(payload)
        report = self.read_report()
        suite = report["suites"][0]
        self.assertEqual(
            suite["outcome"], "passed",
            f"registered spawn must pass like the transcript-1 baseline; tail={suite['shards'][0]['output_tail']}",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_process_group_reaped(identity)

    def test_registered_grandchild_reaped_on_cancellation(self):
        # Transcript 3: cancellation arrives while the registered grandchild
        # is live; the coordinator's cancellation cleanup must terminate the
        # registered group.
        payload, armed = self.write_reparented_grandchild_fixture(register=True, hold=True)
        child = self.popen_runner("--suite", "test_reparented_registration.py")
        self.wait_for_worker_armed(child, armed)
        identity = self.read_grandchild_payload(payload)
        child.send_signal(signal.SIGTERM)
        stdout, stderr = child.communicate(timeout=20)
        report = self.read_report()
        suite = report["suites"][0]
        self.assertEqual(
            suite["outcome"], "cancelled",
            f"signal cancellation must cancel the suite; tail={suite['shards'][0]['output_tail']}",
        )
        self.assertNotEqual(child.returncode, 0, (stdout, stderr))
        self.assertTrue(report["report_complete"])
        self.assert_process_group_reaped(identity)

    def test_registered_grandchild_reaped_after_worker_sigkill(self):
        # Transcript 4: the worker is externally SIGKILLed after registering;
        # the coordinator's worker-exited cleanup must read the on-disk
        # registration file and terminate the registered group.
        payload, armed = self.write_reparented_grandchild_fixture(register=True, hold=True)
        child = self.popen_runner("--suite", "test_reparented_registration.py")
        self.wait_for_worker_armed(child, armed)
        identity = self.read_grandchild_payload(payload)
        try:
            os.kill(identity["worker_pid"], signal.SIGKILL)
        except ProcessLookupError:
            pass
        stdout, stderr = child.communicate(timeout=20)
        report = self.read_report()
        suite = report["suites"][0]
        self.assertEqual(
            suite["outcome"], "accounting_error",
            f"worker SIGKILL must surface accounting_error; tail={suite['shards'][0]['output_tail']}",
        )
        self.assertEqual(suite["shards"][0]["returncode"], -9)
        self.assertNotEqual(child.returncode, 0, (stdout, stderr))
        self.assertTrue(report["report_complete"])
        self.assert_process_group_reaped(identity)

    def test_unregistered_grandchild_stays_outside_the_kill_set(self):
        # Preservation pin for the bounded kill set: the identical fixture
        # without registration must leave the detached grandchild untouched
        # (today's witnessed behavior; registration must never grow the kill
        # set over unattributed processes).
        payload, _armed = self.write_reparented_grandchild_fixture(register=False, hold=False)
        result = self.run_runner(
            "--suite", "test_reparented_registration.py", "--workers", "1",
            "--per-script-timeout", "10", "--suite-timeout", "30",
            "--cleanup-grace", "1", timeout=45,
        )
        identity = self.read_grandchild_payload(payload)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = self.read_report()
        self.assertEqual(report["suites"][0]["outcome"], "passed")
        row = subprocess.run(
            ["ps", "-o", "pid=,ppid=,pgid=,state=", "-p", str(identity["pid"])],
            capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(row.returncode, 0, row.stderr)
        fields = row.stdout.split()
        self.assertTrue(
            fields, f"unregistered grandchild must stay live after the run: {row.stdout}",
        )
        self.assertEqual(fields[0], str(identity["pid"]), row.stdout)
        self.assertFalse(
            fields[3].startswith("Z"), f"unregistered grandchild must stay live: {row.stdout}",
        )

    def test_report_includes_warning_only_duration_evidence_for_executed_scripts(self):
        import run_required_test_suite as runner_module

        self.write_suite("test_alpha.py", "# fabricated alpha\n")
        self.write_suite("test_beta.py", "# fabricated beta\n")
        self.write_suite("test_gamma.py", "# fabricated gamma\n")
        self.write_suite("test_unstarted.py", "# fabricated unstarted\n")
        before_files = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if p.is_file())
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)

        fabricated = {
            "scripts/test_alpha.py": {
                "source_suite": "scripts/test_alpha.py",
                "started_at": 10.0,
                "ended_at": 25.0,
                "duration": 15.0,
                "collected": 2,
                "executed": 2,
                "failures": 0,
                "errors": 0,
                "skipped": 0,
                "outcome": "passed",
                "report_complete": True,
                "shards": [
                    {
                        "shard_id": "test_alpha.CaseA",
                        "started_at": 10.0,
                        "ended_at": 17.0,
                        "duration": 7.0,
                        "outcome": "passed",
                    },
                    {
                        "shard_id": "test_alpha.CaseB",
                        "started_at": 14.0,
                        "ended_at": 25.0,
                        "duration": 11.0,
                        "outcome": "passed",
                    },
                    {"shard_id": "test_alpha.CaseX", "started_at": None, "ended_at": 17.0, "duration": 0.0, "outcome": "cancelled"},
                ],
            },
            "scripts/test_gamma.py": {
                "source_suite": "scripts/test_gamma.py", "started_at": 10.0, "ended_at": 70.5,
                "duration": 60.5, "collected": 3, "executed": 0, "failures": 0, "errors": 0,
                "skipped": 0, "outcome": "timeout", "report_complete": True, "shards": [],
            },
            "scripts/test_beta.py": {
                "source_suite": "scripts/test_beta.py",
                "started_at": 10.0,
                "ended_at": 82.345,
                "duration": 72.345,
                "collected": 1,
                "executed": 1,
                "failures": 0,
                "errors": 0,
                "skipped": 0,
                "outcome": "passed",
                "report_complete": True,
                "shards": [
                    {
                        "shard_id": "test_beta.CaseA",
                        "started_at": 10.0,
                        "ended_at": 82.345,
                        "duration": 72.345,
                        "outcome": "passed",
                    },
                ],
            },
            "scripts/test_unstarted.py": {
                "source_suite": "scripts/test_unstarted.py",
                "started_at": None,
                "ended_at": 10.0,
                "duration": 0.0,
                "collected": 0,
                "executed": 0,
                "failures": 0,
                "errors": 0,
                "skipped": 0,
                "outcome": "cancelled",
                "report_complete": True,
                "shards": [],
            },
        }

        async def fake_run_suite(path, queued_at, metadata=None):
            rel = path.relative_to(runner.root).as_posix()
            return dict(fabricated[rel])

        with patch.object(runner, "_run_suite", side_effect=fake_run_suite):
            report = runner.run()

        self.assertIn("duration_evidence", report)
        evidence_list = report["duration_evidence"]
        self.assertEqual(len(evidence_list), 3)
        by_suite = {entry["source_suite"]: entry for entry in evidence_list}
        self.assertEqual(set(by_suite), {"scripts/test_alpha.py", "scripts/test_beta.py", "scripts/test_gamma.py"})

        # Multi-shard script entry uses the suite record duration (15.0),
        # not the sum (18.0) or maximum (11.0) of shard durations.
        alpha = by_suite["scripts/test_alpha.py"]
        self.assertEqual(alpha["outcome"], "passed")
        self.assertEqual(alpha["observed_duration"], 15.0)
        self.assertEqual(alpha["fixed_cap"], runner_module.DEFAULT_PER_SCRIPT_TIMEOUT)
        self.assertEqual(alpha["ratio"], 0.25)
        self.assertEqual(len(alpha["shards"]), 2)
        gamma = by_suite["scripts/test_gamma.py"]
        self.assertEqual(gamma["outcome"], "timeout")
        self.assertEqual(gamma["observed_duration"], 60.5)
        self.assertEqual(gamma["shards"], [])
        self.assertEqual(alpha["shards"][0]["observed_duration"], 7.0)
        self.assertEqual(alpha["shards"][0]["ratio"], round(7.0 / 60.0, 2))
        self.assertEqual(alpha["shards"][1]["observed_duration"], 11.0)
        self.assertEqual(alpha["shards"][1]["ratio"], round(11.0 / 60.0, 2))

        # Ratio above 1.0 is reported to two decimals without altering outcome.
        beta = by_suite["scripts/test_beta.py"]
        self.assertEqual(beta["outcome"], "passed")
        self.assertEqual(beta["observed_duration"], 72.345)
        self.assertEqual(beta["fixed_cap"], 60.0)
        self.assertEqual(beta["ratio"], 1.21)
        suite_by_name = {suite["source_suite"]: suite for suite in report["suites"]}
        self.assertEqual(suite_by_name["scripts/test_beta.py"]["outcome"], "passed")

        # Report-embedded only: no evidence cache file created in the repo.
        after_files = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if p.is_file())
        self.assertEqual(after_files, before_files)

    def test_zero_cap_constructor_reports_zero_ratios_without_error(self):
        import run_required_test_suite as runner_module

        self.write_suite("test_zero_cap.py", "# zero cap\n")
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1, per_script_timeout=0)
        fabricated = {"scripts/test_zero_cap.py": {
            "source_suite": "scripts/test_zero_cap.py", "started_at": 10.0, "ended_at": 15.0, "duration": 5.0,
            "collected": 1, "executed": 1, "failures": 0, "errors": 0, "skipped": 0,
            "outcome": "passed", "report_complete": True, "shards": []}}

        async def fake_run_suite(path, queued_at, metadata=None):
            return dict(fabricated[path.relative_to(runner.root).as_posix()])

        with patch.object(runner, "_run_suite", side_effect=fake_run_suite):
            report = runner.run()

        entry = report["duration_evidence"][0]
        self.assertEqual(entry["fixed_cap"], 0)
        self.assertEqual(entry["ratio"], 0.0)

    def test_timeout_shard_record_and_evidence_entry_carry_duration_evidence(self):
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        passing_source = self.write_suite("test_passing_duration.py", "# passing\n")
        timeout_source = self.write_suite("test_timeout_duration.py", "# timeout\n")
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)

        passing_shard_spec = {"shard_id": "test_passing_duration.Case", "test_ids": ["t1"]}
        timeout_shard_spec = {"shard_id": "test_timeout_duration.Case", "test_ids": ["t1"]}
        passing_proc = SimpleNamespace(
            outcome="completed", returncode=0, stdout="", stderr="",
            started_at=10.0, ended_at=14.25,
        )
        timeout_proc = SimpleNamespace(
            outcome="timeout", returncode=-9, stdout="", stderr="timed out\n",
            started_at=10.0, ended_at=71.25,
        )
        passing_worker = {
            "ok": True, "collected_ids": ["t1"], "executed_ids": ["t1"],
            "collected": 1, "executed": 1, "failures": 0, "errors": 0, "skipped": 0,
        }
        passing_shard = runner._shard_record(
            passing_source.resolve(), passing_shard_spec, "read-only", {}, 9.5, passing_proc, passing_worker,
        )
        timeout_shard = runner._shard_record(
            timeout_source.resolve(), timeout_shard_spec, "read-only", {}, 9.5, timeout_proc, None,
        )

        # Timed-out shard record carries the exact same duration fields as a passing shard.
        self.assertEqual(set(timeout_shard.keys()), set(passing_shard.keys()))
        self.assertEqual(passing_shard["outcome"], "passed")
        self.assertEqual(passing_shard["duration"], 4.25)
        self.assertEqual(timeout_shard["outcome"], "timeout")
        self.assertEqual(timeout_shard["duration"], 61.25)

        fabricated = {
            "scripts/test_passing_duration.py": {
                "source_suite": "scripts/test_passing_duration.py",
                "started_at": 10.0,
                "ended_at": 14.5,
                "duration": 4.5,
                "collected": 1,
                "executed": 1,
                "failures": 0,
                "errors": 0,
                "skipped": 0,
                "outcome": "passed",
                "report_complete": True,
                "shards": [passing_shard],
            },
            "scripts/test_timeout_duration.py": {
                "source_suite": "scripts/test_timeout_duration.py",
                "started_at": 10.0,
                "ended_at": 71.8,
                "duration": 61.8,
                "collected": 0,
                "executed": 0,
                "failures": 0,
                "errors": 0,
                "skipped": 0,
                "outcome": "timeout",
                "report_complete": True,
                "shards": [timeout_shard],
            },
        }

        async def fake_run_suite(path, queued_at, metadata=None):
            rel = path.relative_to(runner.root).as_posix()
            return dict(fabricated[rel])

        with patch.object(runner, "_run_suite", side_effect=fake_run_suite):
            report = runner.run()

        self.assertEqual(report["status"], "failed")
        self.assertIn("duration_evidence", report)
        by_suite = {entry["source_suite"]: entry for entry in report["duration_evidence"]}
        self.assertEqual(
            set(by_suite),
            {"scripts/test_passing_duration.py", "scripts/test_timeout_duration.py"},
        )
        passing_entry = by_suite["scripts/test_passing_duration.py"]
        timeout_entry = by_suite["scripts/test_timeout_duration.py"]
        self.assertEqual(set(timeout_entry.keys()), set(passing_entry.keys()))
        self.assertEqual(timeout_entry["outcome"], "timeout")
        self.assertEqual(timeout_entry["observed_duration"], 61.8)
        self.assertEqual(timeout_entry["fixed_cap"], 60.0)
        self.assertEqual(timeout_entry["ratio"], 1.03)
        self.assertEqual(len(timeout_entry["shards"]), 1)
        self.assertEqual(
            set(timeout_entry["shards"][0].keys()),
            set(passing_entry["shards"][0].keys()),
        )
        self.assertEqual(timeout_entry["shards"][0]["shard_id"], "test_timeout_duration.Case")
        self.assertEqual(timeout_entry["shards"][0]["outcome"], "timeout")
        self.assertEqual(timeout_entry["shards"][0]["observed_duration"], 61.25)
        self.assertEqual(timeout_entry["shards"][0]["fixed_cap"], 60.0)
        self.assertEqual(timeout_entry["shards"][0]["ratio"], 1.02)

    def test_outcome_classification_is_byte_identical_with_and_without_the_evidence_block(self):
        # Warning-only boundary pin: no classification path may consume the
        # evidence block to change an outcome, deadline, retry, or refusal.
        # Each classification layer runs over fabricated results whose only
        # difference is the block's presence; outcomes must stay byte-identical.
        import contextlib
        import copy
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        self.write_suite("test_alpha.py", "# fabricated alpha\n")
        self.write_suite("test_beta.py", "# fabricated beta\n")
        runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
        evidence_block = [{
            "source_suite": "scripts/test_alpha.py", "outcome": "passed",
            "observed_duration": 72.345, "fixed_cap": 60.0, "ratio": 1.21, "shards": [],
        }]

        # Shard classification over a fabricated process result.
        source = (self.repo / "scripts" / "test_alpha.py").resolve()
        shard_spec = {"shard_id": "test_alpha.Case", "test_ids": ["t1"]}
        completed = SimpleNamespace(
            outcome="completed", returncode=0, stdout="", stderr="",
            started_at=10.0, ended_at=14.25,
        )
        timed_out = SimpleNamespace(
            outcome="timeout", returncode=-9, stdout="", stderr="timed out\n",
            started_at=10.0, ended_at=71.25,
        )
        exact_worker = {
            "ok": True, "collected_ids": ["t1"], "executed_ids": ["t1"],
            "collected": 1, "executed": 1, "failures": 0, "errors": 0, "skipped": 0,
        }
        flaky_worker = dict(exact_worker, failures=1)
        shard_cases = [
            ("passed", completed, exact_worker),
            ("failed", completed, flaky_worker),
            ("accounting_error", completed, None),
            ("timeout", timed_out, None),
        ]
        for expected_outcome, process, worker in shard_cases:
            with self.subTest(shard_outcome=expected_outcome):
                plain = runner._shard_record(
                    source, dict(shard_spec), "read-only", {}, 9.5, process, worker,
                )
                decorated_spec = dict(shard_spec, duration_evidence=evidence_block)
                decorated = runner._shard_record(
                    source, decorated_spec, "read-only", {}, 9.5, process, worker,
                )
                self.assertEqual(plain["outcome"], expected_outcome)
                self.assertEqual(decorated, plain)
                self.assertEqual(
                    json.dumps(decorated, sort_keys=True), json.dumps(plain, sort_keys=True),
                )

        # Retry-gate classification over a fabricated record.
        flap_cases = [
            ("timeout", True, True),
            ("accounting_error", True, True),
            ("accounting_error", False, False),
            ("failed", False, False),
            ("passed", False, False),
        ]
        for outcome, counts_exact, expected_verdict in flap_cases:
            with self.subTest(flap_outcome=outcome, counts_exact=counts_exact):
                record = {
                    "failures": 0, "errors": 0, "outcome": outcome,
                    "collection_exact": True, "execution_exact": True,
                    "counts_exact": counts_exact,
                }
                self.assertEqual(runner._is_zero_failure_flap(record), expected_verdict)
                self.assertEqual(
                    runner._is_zero_failure_flap(dict(record, duration_evidence=evidence_block)),
                    expected_verdict,
                )

        # Run-level classification over fabricated suite results.
        suite_template = {
            "collected": 2, "executed": 2, "failures": 0, "errors": 0, "skipped": 0,
            "report_complete": True,
            "shards": [{"shard_id": "case", "started_at": 10.0, "ended_at": 17.0,
                        "duration": 7.0, "outcome": "passed"}],
        }
        scenarios = {
            "all-passed": ("passed", [
                dict(suite_template, source_suite="scripts/test_alpha.py",
                     outcome="passed", started_at=10.0, ended_at=25.0, duration=15.0),
                dict(suite_template, source_suite="scripts/test_beta.py",
                     outcome="passed", started_at=10.0, ended_at=20.0, duration=10.0),
            ]),
            "mixed-with-timeout": ("failed", [
                dict(suite_template, source_suite="scripts/test_alpha.py",
                     outcome="passed", started_at=10.0, ended_at=25.0, duration=15.0),
                dict(suite_template, source_suite="scripts/test_beta.py",
                     outcome="timeout", started_at=10.0, ended_at=70.5, duration=60.5),
            ]),
            # Every suite passes but the real record duration sits over the
            # default 60.0 cap, so the real builder emits a ratio above 1.0
            # into the report-level evidence. The run must stay green: a
            # status promotion or per-suite reclassification keyed on that
            # over-cap ratio must break the with/without equality below.
            "over-cap-all-passed": ("passed", [
                dict(suite_template, source_suite="scripts/test_alpha.py",
                     outcome="passed", started_at=10.0, ended_at=80.0, duration=70.0),
                dict(suite_template, source_suite="scripts/test_beta.py",
                     outcome="passed", started_at=10.0, ended_at=20.0, duration=10.0),
            ]),
        }
        projections = {}
        for scenario, (expected_status, suites) in scenarios.items():
            variants = {}
            for decoration in (False, True):
                run_runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
                prepared = [copy.deepcopy(suite) for suite in suites]
                if decoration:
                    for suite in prepared:
                        suite["duration_evidence"] = evidence_block
                self.assertEqual(
                    any("duration_evidence" in suite for suite in prepared), decoration,
                    "the two variants must differ exactly in the evidence block's presence",
                )
                by_source = {suite["source_suite"]: suite for suite in prepared}

                async def fake_run_suite(path, queued_at, metadata=None):
                    return copy.deepcopy(by_source[path.relative_to(run_runner.root).as_posix()])

                with patch.object(run_runner, "_run_suite", side_effect=fake_run_suite):
                    report = run_runner.run()
                self.assertEqual(report["status"], expected_status, (scenario, decoration))
                variants[decoration] = json.dumps({
                    "status": report["status"],
                    "outcomes": [suite["outcome"] for suite in report["suites"]],
                    "duration_evidence": report["duration_evidence"],
                }, sort_keys=True)
            projections[scenario] = variants
        for scenario, variants in projections.items():
            with self.subTest(run_scenario=scenario):
                self.assertEqual(variants[True], variants[False])

        # Report-level producer variation over the same fabricated results.
        # The "with" variant lets the real builder emit populated evidence
        # (an over-cap ratio in the over-cap-all-passed scenario); the
        # "without" variant strips the producer to [] and additionally
        # carries synthetic suite-level evidence keys, so every input a
        # classification path could consume differs between the variants.
        # Outcome projections excluding the evidence block itself must stay
        # byte-identical.
        producer_projections = {}
        for scenario, (expected_status, suites) in scenarios.items():
            outcome_variants = {}
            for strip_producer in (False, True):
                run_runner = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
                prepared = [copy.deepcopy(suite) for suite in suites]
                if strip_producer:
                    for suite in prepared:
                        suite["duration_evidence"] = evidence_block
                by_source = {suite["source_suite"]: suite for suite in prepared}

                async def fake_run_suite(path, queued_at, metadata=None):
                    return copy.deepcopy(by_source[path.relative_to(run_runner.root).as_posix()])

                with contextlib.ExitStack() as stack:
                    stack.enter_context(
                        patch.object(run_runner, "_run_suite", side_effect=fake_run_suite),
                    )
                    if strip_producer:
                        stack.enter_context(patch.object(
                            run_runner, "_build_script_cap_evidence", return_value=[],
                        ))
                    report = run_runner.run()
                self.assertEqual(report["status"], expected_status, (scenario, strip_producer))
                if strip_producer:
                    self.assertEqual(
                        report["duration_evidence"], [],
                        (scenario, "stripped producer must leave the block empty"),
                    )
                elif scenario == "over-cap-all-passed":
                    over_cap_entries = {
                        entry["source_suite"]: entry for entry in report["duration_evidence"]
                    }
                    self.assertEqual(
                        over_cap_entries["scripts/test_alpha.py"]["fixed_cap"], 60.0,
                        (scenario, "real producer must use the default cap"),
                    )
                    self.assertGreater(
                        over_cap_entries["scripts/test_alpha.py"]["ratio"], 1.0,
                        "the real producer must emit the over-cap ratio for this pin to bind",
                    )
                outcome_variants[strip_producer] = json.dumps({
                    "status": report["status"],
                    "suites": [{
                        "source_suite": suite["source_suite"],
                        "outcome": suite["outcome"],
                        "collected": suite["collected"], "executed": suite["executed"],
                        "failures": suite["failures"], "errors": suite["errors"],
                        "skipped": suite["skipped"],
                    } for suite in report["suites"]],
                }, sort_keys=True)
            producer_projections[scenario] = outcome_variants
        for scenario, outcome_variants in producer_projections.items():
            with self.subTest(run_producer_scenario=scenario):
                self.assertEqual(outcome_variants[True], outcome_variants[False])

    def test_campaign_resource_check_compares_duration_against_cap_ignoring_the_evidence_block(self):
        # Warning-only boundary pin: campaign mode's resource check keeps its
        # own rule. It must keep comparing suite duration against the
        # configured per-script cap whether or not the report or a suite
        # record carries the evidence block, so a flattering block can never
        # rescue an over-cap run.
        from types import SimpleNamespace
        import run_required_test_suite as runner_module

        self.write_suite("test_alpha.py", "def test_one():\n    assert True\n")
        probe = runner_module.RequiredTestSuiteRunner(self.repo, workers=1)
        inventory_digest = probe._inventory()[1]
        real_runner = runner_module.RequiredTestSuiteRunner
        # Each decorated round wears evidence engineered against every
        # evidence-derived rule at once. The over-cap round (duration 11.0)
        # wears a flattering block whose fields would pass any rule that
        # reads them: fixed_cap 20.0 swallows 11.0, observed_duration 5.0 is
        # under every cap, ratio 0.25 is under 1.0. The under-cap round
        # (duration 5.0) wears a condemning block whose fields would fail
        # any rule that reads them: fixed_cap 2.0 condemns 5.0,
        # observed_duration 15.0 is over, ratio 7.5 is far above 1.0, and
        # the outcome says timeout. A check that consumes any block field
        # flips at least one of the two verdict projections; the real rule
        # compares the record duration against the configured cap alone.
        flattering_block = [{
            "source_suite": "scripts/test_alpha.py", "outcome": "passed",
            "observed_duration": 5.0, "fixed_cap": 20.0, "ratio": 0.25, "shards": [],
        }]
        condemning_block = [{
            "source_suite": "scripts/test_alpha.py", "outcome": "timeout",
            "observed_duration": 15.0, "fixed_cap": 2.0, "ratio": 7.5, "shards": [],
        }]
        decoration_for_duration = {5.0: condemning_block, 11.0: flattering_block}

        def fabricated_report(duration, with_evidence):
            suite = {
                "source_suite": "scripts/test_alpha.py",
                "source_sha256": "fabricated",
                "scheduling_class": "read-only",
                "queue_wait": 0.0,
                "duration": duration,
                "collected_ids": ["test_alpha.py::test_one"],
                "executed_ids": ["test_alpha.py::test_one"],
                "outcome": "passed",
                "accounting_exact": True,
                "shards": [],
            }
            report = {
                "status": "passed",
                "duration": duration,
                "max_active_children": 1,
                "inventory_digest": inventory_digest,
                "suites": [suite],
                "process_context": {
                    "samples": [{"snapshot_error": False}],
                    "unassigned_test_controllers": [],
                },
            }
            if with_evidence:
                block = decoration_for_duration[duration]
                suite["duration_evidence"] = block
                report["duration_evidence"] = block
            return report

        current_report = {"value": None}
        constructions = {"count": 0, "per_script_timeouts": []}

        class StubRoundRunner:
            def __init__(self, report, **constructor_kwargs):
                self._report = report
                self._constructor_kwargs = constructor_kwargs

            def run(self):
                return self._report

        def construct(*args, **kwargs):
            constructions["count"] += 1
            constructions["per_script_timeouts"].append(kwargs.get("per_script_timeout"))
            if constructions["count"] == 1:
                return real_runner(*args, **kwargs)
            return StubRoundRunner(current_report["value"], **kwargs)

        def run_campaign(duration, with_evidence):
            current_report["value"] = fabricated_report(duration, with_evidence)
            constructions["count"] = 0
            args = SimpleNamespace(
                repo_root=str(self.repo), suite=["test_alpha.py"],
                per_script_timeout=10.0, suite_timeout=30, cleanup_grace=1,
                campaign_timeout=30, profile_witness=[], json_report="-",
            )
            with patch.object(runner_module, "RequiredTestSuiteRunner", side_effect=construct):
                return runner_module._run_matched_campaign(
                    args, {"scripts/test_alpha.py": ["test_alpha.py::test_one"]},
                )

        def verdict_projection(result):
            return json.dumps({
                "status": result["status"],
                "rounds": [{
                    key: round_record[key]
                    for key in (
                        "round", "workers", "status", "wall_seconds",
                        "max_active_children", "active_child_bound_passed",
                        "suite_accounting_passed", "process_attribution_passed",
                        "resource_check_passed",
                    )
                } for round_record in result["rounds"]],
                "qualification": result["qualification"],
            }, sort_keys=True)

        under_cap_plain = run_campaign(5.0, with_evidence=False)
        under_cap_decorated = run_campaign(5.0, with_evidence=True)
        over_cap_plain = run_campaign(11.0, with_evidence=False)
        over_cap_decorated = run_campaign(11.0, with_evidence=True)

        # The stub served every round: fabricated reports fed the check.
        self.assertEqual(len(under_cap_plain["rounds"]), 9)
        self.assertEqual(len(under_cap_decorated["rounds"]), 9)
        self.assertEqual(len(over_cap_plain["rounds"]), 1)
        self.assertEqual(len(over_cap_decorated["rounds"]), 1)
        self.assertTrue(all(r["wall_seconds"] == 5.0 for r in under_cap_plain["rounds"]))
        self.assertTrue(all(r["wall_seconds"] == 11.0 for r in over_cap_plain["rounds"]))

        # Verdicts are byte-identical with and without the evidence block.
        self.assertEqual(verdict_projection(under_cap_plain), verdict_projection(under_cap_decorated))
        self.assertEqual(verdict_projection(over_cap_plain), verdict_projection(over_cap_decorated))

        # The check still compares duration against the cap by its own rule.
        for result, label in ((under_cap_plain, "under-cap plain"),
                              (under_cap_decorated, "under-cap decorated")):
            self.assertTrue(all(r["resource_check_passed"] for r in result["rounds"]), label)
            self.assertEqual(result["status"], "pass", label)
        for result, label in ((over_cap_plain, "over-cap plain"),
                              (over_cap_decorated, "over-cap decorated")):
            self.assertFalse(any(r["suite_accounting_passed"] for r in result["rounds"]), label)
            self.assertFalse(any(r["resource_check_passed"] for r in result["rounds"]), label)
            self.assertEqual(result["status"], "incomplete", label)
            self.assertEqual(result["selected_workers"], 1, label)

        # Cap threading: every round-level runner construction receives the
        # configured per-script timeout unchanged, whatever the evidence
        # block carries; a cap relaxed or dropped in the per-round
        # construction must fail here.
        self.assertTrue(constructions["per_script_timeouts"])
        self.assertEqual(
            set(constructions["per_script_timeouts"]), {10.0},
            "every runner construction must thread args.per_script_timeout through unchanged",
        )


# Task 2 mechanism witnesses. The canaries above pin the end-to-end
# containment contract on the witnessed exit paths; the tests below pin the
# mechanism pieces directly: the public registration helper (one JSONL line
# per call, recorded no-op without the advertised directory, registration
# time sanity), the run-scoped registration directory lifecycle, the worker
# environment wiring, the worker-side and coordinator-side kill-set
# extension, and the registration-file reader's tolerance of torn lines and
# dead groups. No subprocess machinery is monkeypatched here: every spawn is
# real, and the containment assertions read the live process table.


class SpawnRegistrationMechanismTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="required-suite-registration-")
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        (self.repo / "scripts").mkdir(parents=True)
        self.report = Path(self.tmp.name) / "report.json"
        self.registration_dir = Path(self.tmp.name) / "registrations"
        self.registration_dir.mkdir()
        import run_required_test_suite as runner_module

        self.runner_module = runner_module
        # Landing-form isolation: an outer landing run advertises its own
        # registration directory into this worker's environ; pin it away at
        # class scope so every test here sees only the values it sets itself
        # (witnessed 2026-11-28: registration tests flaked under the runner
        # while green standalone at identical bytes).
        self.pin_environment_value(runner_module.REGISTRATION_DIR_ENV, None)

    def write_suite(self, name: str, source: str) -> Path:
        path = self.repo / "scripts" / name
        path.write_text(source, encoding="utf-8")
        return path

    def run_runner(self, *args: str, timeout: float = 45) -> subprocess.CompletedProcess:
        # load-margin floors: sized for fleet-concurrent landing runs, not a quiet host
        child_env = dict(os.environ)
        child_env["AI_PLAYBOOK_TEST_VENV"] = str(Path(sys.executable).parent)
        child_env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + child_env.get("PATH", "")
        child_env.pop("PYTHONHOME", None)
        child_env.pop("PYTHONPATH", None)
        child_env.pop("AI_PLAYBOOK_REQUIRED_SUITE_REGISTRATION_DIR", None)
        child_env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
        child_env["AI_PLAYBOOK_TEST_SLOT_DIR"] = str(Path(self.tmp.name) / "slots")
        child_env["AI_PLAYBOOK_TEST_SLOTS"] = "1"
        command = [
            sys.executable, str(RUNNER), "--repo-root", str(self.repo),
            "--json-report", str(self.report), "--suite-timeout", "30",
            "--per-script-timeout", "10", "--cleanup-grace", "2",
            *args,
        ]
        return subprocess.run(command, capture_output=True, text=True,
                              env=child_env, timeout=timeout)

    def read_report(self) -> dict:
        self.assertTrue(self.report.is_file(), "runner must write a complete report")
        return json.loads(self.report.read_text(encoding="utf-8"))

    def pin_environment_value(self, env_name: str, value: str | None) -> None:
        previous = os.environ.get(env_name)
        if value is None:
            os.environ.pop(env_name, None)
        else:
            os.environ[env_name] = value

        def restore():
            if previous is None:
                os.environ.pop(env_name, None)
            else:
                os.environ[env_name] = previous

        self.addCleanup(restore)

    def advertise_registration_directory(self) -> None:
        self.pin_environment_value(
            self.runner_module.REGISTRATION_DIR_ENV, str(self.registration_dir),
        )

    def kill_group_defensively(self, pgid: int) -> None:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass

    def spawn_reparented_grandchildren(self, count: int) -> list[int]:
        """Spawn detached grandchildren whose intermediate already exited.

        Each grandchild runs in its own session, so its pid doubles as its
        process group id, and it reparents to the system initializer before
        this helper returns, exactly the transcript-1 shape.
        """
        identity = Path(self.tmp.name) / "registration-grandchildren.json"
        intermediate = self.repo / "scripts" / "registration_intermediate.py"
        intermediate.write_text(
            "import json, subprocess, sys\n"
            "from pathlib import Path\n"
            "pids = []\n"
            "for _ in range(int(sys.argv[1])):\n"
            "    grandchild = subprocess.Popen(\n"
            "        [sys.executable, '-c', 'import time; time.sleep(300)'],\n"
            "        start_new_session=True,\n"
            "        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,\n"
            "    )\n"
            "    pids.append(grandchild.pid)\n"
            "Path(sys.argv[2]).write_text(json.dumps(pids))\n",
            encoding="utf-8",
        )
        subprocess.run(
            [sys.executable, str(intermediate), str(count), str(identity)],
            timeout=10, check=True, capture_output=True,
        )
        pids = [int(pid) for pid in json.loads(identity.read_text(encoding="utf-8"))]
        self.assertEqual(len(pids), count)
        deadline = time.monotonic() + 5
        for pid in pids:
            self.addCleanup(self.kill_group_defensively, pid)
            reparented = False
            while time.monotonic() < deadline:
                row = subprocess.run(
                    ["ps", "-o", "ppid=", "-p", str(pid)],
                    capture_output=True, text=True, timeout=5,
                )
                if row.stdout.strip() == "1":
                    reparented = True
                    break
                time.sleep(0.02)
            self.assertTrue(
                reparented, f"grandchild {pid} did not reparent to the system initializer",
            )
        return pids

    def assert_group_dead(self, pgid: int) -> None:
        deadline = time.monotonic() + 3
        while True:
            live, error = self.runner_module._live_process_groups({pgid}, timeout=0.2)
            self.assertIsNone(error)
            if not live:
                return
            self.assertLess(time.monotonic(), deadline, f"group {pgid} remains live: {live}")
            time.sleep(0.02)

    def assert_group_live(self, pgid: int) -> None:
        live, error = self.runner_module._live_process_groups({pgid}, timeout=0.2)
        self.assertIsNone(error)
        self.assertEqual(live, {pgid}, f"group {pgid} must stay outside the kill set")

    def test_registration_helper_appends_one_jsonl_line_per_call(self):
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True,
        )
        expected_group = os.getpgid(child.pid)
        self.addCleanup(self.kill_group_defensively, expected_group)
        self.advertise_registration_directory()
        registration_file = self.registration_dir / f"{os.getpid()}.jsonl"

        record = self.runner_module.register_spawned_descendant(child.pid)

        self.assertTrue(record["registered"], record)
        self.assertEqual(record["pid"], child.pid)
        self.assertEqual(record["pgid"], expected_group, "the helper must resolve the group itself")
        self.assertTrue(registration_file.is_file(), record)
        lines = registration_file.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1, lines)
        payload = json.loads(lines[0])
        self.assertEqual(payload["pid"], child.pid)
        self.assertEqual(payload["pgid"], expected_group)
        self.runner_module.register_spawned_descendant(child.pid)
        self.assertEqual(
            len(registration_file.read_text(encoding="utf-8").splitlines()), 2,
            "each call must append one JSONL line",
        )

    def test_registration_helper_is_a_recorded_noop_without_the_environment(self):
        record = self.runner_module.register_spawned_descendant(4194303)

        self.assertFalse(record["registered"], record)
        self.assertTrue(record.get("reason"), "the no-op must record why nothing was registered")
        self.assertEqual(list(self.registration_dir.iterdir()), [])

    def test_registration_helper_rejects_a_dead_pid(self):
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait(timeout=10)
        self.advertise_registration_directory()

        with self.assertRaises(ValueError):
            self.runner_module.register_spawned_descendant(gone.pid)
        self.assertEqual(list(self.registration_dir.iterdir()), [])

    def test_registration_helper_rejects_the_callers_own_process_group(self):
        attached = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"])

        def finish():
            if attached.poll() is None:
                attached.kill()
            attached.wait(timeout=5)

        self.addCleanup(finish)
        self.advertise_registration_directory()

        with self.assertRaises(ValueError):
            self.runner_module.register_spawned_descendant(attached.pid)
        self.assertEqual(list(self.registration_dir.iterdir()), [])

    def test_child_env_advertises_the_suites_registration_directory(self):
        runner = self.runner_module.RequiredTestSuiteRunner(self.repo)
        var = self.runner_module._registration_dir_var
        token = var.set(self.registration_dir)
        try:
            env = runner._child_env()
        finally:
            var.reset(token)

        self.assertEqual(
            env[self.runner_module.REGISTRATION_DIR_ENV], str(self.registration_dir),
            "a worker spawn must see this suite's registration directory through its environment",
        )
        self.assertNotIn(
            self.runner_module.REGISTRATION_DIR_ENV, runner._child_env(),
            "outside a suite the worker environment must not advertise a registration directory",
        )

    def test_registration_directory_is_created_at_bootstrap_and_removed_after_the_run(self):
        payload = Path(self.tmp.name) / "registration-probe.json"
        env_name = self.runner_module.REGISTRATION_DIR_ENV
        self.write_suite(
            "test_registration_probe.py",
            "import json, os\nfrom pathlib import Path\n"
            f"PAYLOAD = {str(payload)!r}\n"
            f"ENV_NAME = {env_name!r}\n"
            "def test_probe():\n"
            "    advertised = os.environ.get(ENV_NAME)\n"
            "    Path(PAYLOAD).write_text(json.dumps({\n"
            "        'dir': advertised,\n"
            "        'existed_during_run': bool(advertised) and os.path.isdir(advertised),\n"
            "    }))\n",
        )
        seen_dirs = []
        for _round in range(2):
            payload.unlink(missing_ok=True)
            result = self.run_runner(
                "--suite", "test_registration_probe.py", "--workers", "1",
                "--per-script-timeout", "5", "--suite-timeout", "30",
                "--cleanup-grace", "0.1", timeout=12,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = self.read_report()
            self.assertEqual(report["suites"][0]["outcome"], "passed", report["suites"][0])
            self.assertTrue(payload.exists(), "the probe suite must record its registration environment")
            probe = json.loads(payload.read_text(encoding="utf-8"))
            self.assertTrue(probe["dir"], "the worker environment must advertise a registration directory")
            self.assertTrue(
                probe["existed_during_run"],
                "the coordinator must create the registration directory at bootstrap",
            )
            self.assertFalse(
                Path(probe["dir"]).exists(),
                "the run-down finally must remove the registration directory",
            )
            seen_dirs.append(probe["dir"])
        self.assertNotEqual(
            seen_dirs[0], seen_dirs[1], "the registration directory must be unique per run",
        )

    def test_worker_cleanup_extends_the_kill_set_from_its_own_registration_file(self):
        registered, unregistered = self.spawn_reparented_grandchildren(2)
        self.advertise_registration_directory()
        record = self.runner_module.register_spawned_descendant(registered)
        self.assertTrue(record["registered"], record)

        cleanup_error = self.runner_module._cleanup_worker_descendants(1.0)

        self.assertIsNone(cleanup_error, cleanup_error)
        self.assert_group_dead(registered)
        self.assert_group_live(unregistered)

    def test_coordinator_cleanup_joins_registered_groups_on_both_cleanup_branches(self):
        import asyncio

        runner = self.runner_module.RequiredTestSuiteRunner(self.repo)
        var = self.runner_module._registration_dir_var

        async def scenario(capture_descendants: bool) -> tuple[int, int]:
            if capture_descendants:
                worker_command = "import time; time.sleep(30)"
            else:
                # The worker-exited branch shape: the worker has already
                # exited and its output capture completed before cleanup.
                worker_command = "pass"
            worker = await asyncio.create_subprocess_exec(
                sys.executable, "-c", worker_command,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                start_new_session=True,
            )
            self.addCleanup(self.kill_group_defensively, worker.pid)
            grandchild = self.spawn_reparented_grandchildren(1)[0]
            registration_file = self.registration_dir / f"{worker.pid}.jsonl"
            registration_file.write_text(
                json.dumps({"pid": grandchild, "pgid": os.getpgid(grandchild)}) + "\n",
                encoding="utf-8",
            )
            communicate = asyncio.create_task(worker.communicate())
            if not capture_descendants:
                await asyncio.wait_for(communicate, timeout=5)
            token = var.set(self.registration_dir)
            try:
                await runner._cleanup_process(
                    worker, communicate, grace=1.0, capture_descendants=capture_descendants,
                )
            finally:
                var.reset(token)
            return worker.pid, grandchild

        for capture_descendants in (False, True):
            with self.subTest(capture_descendants=capture_descendants):
                worker_pid, grandchild_pid = asyncio.run(scenario(capture_descendants))
                self.assert_group_dead(grandchild_pid)
                self.assertFalse(
                    self.runner_module.RequiredTestSuiteRunner._process_group_exists(worker_pid),
                    "the coordinator must still contain the cleaned worker's own group",
                )

    def test_cleanup_skips_torn_lines_and_dead_registered_groups_without_error(self):
        dead = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True,
        )
        dead_group = os.getpgid(dead.pid)
        dead.kill()
        dead.wait(timeout=10)
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            live, error = self.runner_module._live_process_groups({dead_group}, timeout=0.2)
            if error is None and not live:
                break
            time.sleep(0.02)
        else:
            self.fail(f"the killed group {dead_group} did not disappear")
        registration_file = self.registration_dir / f"{os.getpid()}.jsonl"
        registration_file.write_text(
            json.dumps({"pid": dead.pid, "pgid": dead_group}) + "\n"
            + '{"pid": 4194300, "pgi',
            encoding="utf-8",
        )

        groups = self.runner_module._read_registered_groups(registration_file)
        self.assertEqual(groups, {dead_group}, "the torn trailing line must be skipped")
        self.advertise_registration_directory()
        cleanup_error = self.runner_module._cleanup_worker_descendants(1.0)
        self.assertIsNone(cleanup_error, cleanup_error)


class LandSquashSchedulingTest(unittest.TestCase):
    """The landing helper's suite must stay split across workers, not one serial shard."""

    def test_land_squash_suite_is_split_across_workers(self):
        import run_required_test_suite as runner_module
        import test_land_squash

        source = REPO_ROOT / "scripts" / "test_land_squash.py"
        self.assertEqual(runner_module._policy(source), "unittest")
        self.assertEqual(runner_module._scheduling_class(source)[0], "isolated-fixture")
        self.assertTrue(runner_module._class_method_shards_are_safe(test_land_squash.LandSquashTest))
        collection = runner_module._unittest_collection(source)
        self.assertTrue(all(group["method_shardable"] for group in collection["groups"]))
        self.assertGreater(len(runner_module._source_shards(collection, "unittest")), 1)


class OwnLimitStopTest(unittest.TestCase):
    """The runner records own-limit stops and names them in the summary line."""

    HANG = "import time\ndef test_hang(): time.sleep(30)\n"
    PASS = "def test_ok(): assert True\n"
    FAIL = "def test_bad(): assert False\n"

    def setUp(self):
        import run_required_test_suite as runner_module
        self.runner_module = runner_module
        self.tmp = tempfile.TemporaryDirectory(prefix="required-suite-own-limit-")
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        (self.repo / "scripts").mkdir(parents=True)
        self.report = Path(self.tmp.name) / "report.json"

    def write_suite(self, name: str, source: str) -> None:
        (self.repo / "scripts" / name).write_text(source, encoding="utf-8")

    def run_in_process(self, *args: str, silence: float | None = None) -> tuple[int, dict]:
        """Run main() in this process (so the silence constant can be patched); return exit code and summary."""
        import contextlib
        import io
        argv = ["--repo-root", str(self.repo), "--json-report", str(self.report), "--workers", "1", *args]
        out = io.StringIO()
        with patch.dict(os.environ, {"AI_PLAYBOOK_TEST_SLOT_HELD": "1"}), contextlib.redirect_stdout(out):
            if silence is None:
                code = self.runner_module.main(argv)
            else:
                with patch.object(self.runner_module, "HEALTH_SILENCE_SECONDS", silence):
                    code = self.runner_module.main(argv)
        lines = [line for line in out.getvalue().splitlines() if line.strip()]
        return code, json.loads(lines[-1])

    # Helper unit tests

    def suite(self, source, outcome, *shards):
        return {"source_suite": source, "outcome": outcome,
                "shards": [{"outcome": o, "stop_cause": c} for o, c in shards]}

    def test_helper_lists_silence_and_wall_causes(self):
        helper = self.runner_module._timed_out_sources
        suites = [
            self.suite("scripts/test_a.py", "timeout", ("timeout", "silence")),
            self.suite("scripts/test_b.py", "timeout", ("passed", None), ("timeout", "wall")),
        ]
        self.assertEqual(helper(suites), ["scripts/test_a.py", "scripts/test_b.py"])

    def test_helper_skips_timeout_without_cause(self):
        helper = self.runner_module._timed_out_sources
        suites = [
            self.suite("scripts/test_a.py", "timeout", ("timeout", None)),
            self.suite("scripts/test_b.py", "timeout"),
        ]
        self.assertEqual(helper(suites), [])

    def test_helper_mixed_run_lists_only_the_cause_suite(self):
        helper = self.runner_module._timed_out_sources
        suites = [
            self.suite("scripts/test_a.py", "timeout", ("timeout", "silence")),
            self.suite("scripts/test_b.py", "accounting_error", ("accounting_error", None)),
            self.suite("scripts/test_c.py", "cancelled", ("cancelled", None)),
            self.suite("scripts/test_d.py", "timeout", ("timeout", None)),
        ]
        self.assertEqual(helper(suites), ["scripts/test_a.py"])

    def test_helper_skips_suite_whose_final_attempt_passed(self):
        helper = self.runner_module._timed_out_sources
        suites = [self.suite("scripts/test_a.py", "passed", ("passed", None))]
        self.assertEqual(helper(suites), [])

    def test_helper_sorts_and_deduplicates(self):
        helper = self.runner_module._timed_out_sources
        suites = [
            self.suite("scripts/test_z.py", "timeout", ("timeout", "silence"), ("timeout", "silence")),
            self.suite("scripts/test_a.py", "timeout", ("timeout", "wall")),
            self.suite("scripts/test_z.py", "timeout", ("timeout", "silence")),
        ]
        self.assertEqual(helper(suites), ["scripts/test_a.py", "scripts/test_z.py"])

    # Real runner runs

    def test_routine_silence_stop_is_listed_and_the_shard_carries_the_cause(self):
        self.write_suite("test_hang.py", self.HANG)
        code, summary = self.run_in_process(
            "--per-script-timeout", "10", "--suite-timeout", "30", "--cleanup-grace", "0.1", silence=1.0,
        )
        self.assertEqual(code, 76)
        self.assertEqual(summary["timed_out"], ["scripts/test_hang.py"])
        shard = json.loads(self.report.read_text(encoding="utf-8"))["suites"][0]["shards"][0]
        self.assertEqual(shard["stop_cause"], "silence")

    def test_strict_wall_stop_is_listed_and_the_shard_carries_the_cause(self):
        self.write_suite("test_hang.py", self.HANG)
        code, summary = self.run_in_process(
            "--timeout-context", "strict", "--per-script-timeout", "3",
            "--suite-timeout", "20", "--cleanup-grace", "0.1",
        )
        self.assertEqual(code, 76)
        self.assertEqual(summary["timed_out"], ["scripts/test_hang.py"])
        shard = json.loads(self.report.read_text(encoding="utf-8"))["suites"][0]["shards"][0]
        self.assertEqual(shard["stop_cause"], "wall")

    def test_run_deadline_cut_with_never_started_suites_lists_nothing(self):
        self.write_suite("test_a_hang.py", self.HANG)
        self.write_suite("test_b_never_started.py", self.PASS)
        code, summary = self.run_in_process(
            "--per-script-timeout", "10", "--suite-timeout", "3", "--cleanup-grace", "0.1",
        )
        self.assertEqual(code, 76)
        self.assertEqual(summary["timed_out"], [])
        shards = [shard for suite in json.loads(self.report.read_text(encoding="utf-8"))["suites"]
                  for shard in suite["shards"]]
        self.assertTrue(all(shard.get("stop_cause") is None for shard in shards), shards)

    # Passed and real-failure runs

    def test_passed_run_has_an_empty_list_and_unchanged_other_fields(self):
        self.write_suite("test_ok.py", self.PASS)
        code, summary = self.run_in_process(
            "--per-script-timeout", "10", "--suite-timeout", "30", "--cleanup-grace", "0.1",
        )
        self.assertEqual(code, 0)
        self.assertEqual(summary["timed_out"], [])
        self.assertEqual(set(summary), {"status", "report", "suite_count", "collected", "executed",
                                        "duration", "timed_out"})
        self.assertEqual((summary["status"], summary["suite_count"], summary["collected"], summary["executed"]),
                         ("passed", 1, 1, 1))

    def test_real_failure_plus_own_limit_timeout_keeps_the_field(self):
        self.write_suite("test_a_bad.py", self.FAIL)
        self.write_suite("test_b_hang.py", self.HANG)
        code, summary = self.run_in_process(
            "--timeout-context", "strict", "--per-script-timeout", "3",
            "--suite-timeout", "20", "--cleanup-grace", "0.1",
        )
        self.assertEqual(code, 1)
        self.assertEqual(summary["timed_out"], ["scripts/test_b_hang.py"])


if __name__ == "__main__":
    unittest.main()
