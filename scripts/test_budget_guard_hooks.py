#!/usr/bin/env python3
"""Hermetic tests for the budget-guard PreToolUse backstop hook.

Subprocess-invokes the thin shell adapters and the agent-agnostic core with
synthetic flag files in tmp directories. No network, no credentials.
"""

from __future__ import annotations

from pathlib import Path
import contextlib
from datetime import datetime, timedelta
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
HOOK_DIR = ROOT / "agents/hooks/budget-guard"
CORE = HOOK_DIR / "budget_guard_core.py"
ZCODE_SH = HOOK_DIR / "zcode.sh"
CODEX_SH = HOOK_DIR / "codex.sh"

sys.path.insert(0, str(HOOK_DIR))
import budget_guard_core  # noqa: E402

# The shared guard lock is defined by the hook core; the
# marker interleaving witness below proves the hook cleanup serializes on
# the same lock file the probe writer uses.

class guard_lock_helpers:  # the shared guard-lock helpers, as the hook core defines them
    budget_guard_lock = staticmethod(lambda flag: budget_guard_core._shared_guard_lock(Path(flag)))
    guard_lock_path = staticmethod(lambda flag: Path(flag).parent / budget_guard_core.GUARD_LOCK_NAME)

# Single source of truth for the shared fixture: the ISO string is derived
# from the same epoch, so the two can never drift apart or go stale.
RESET_EPOCH = int(time.time()) + 3600
RESET_ISO = datetime.fromtimestamp(RESET_EPOCH).astimezone().isoformat()

REASON = (
    "Provider quota window for runtime {runtime} ends at " + RESET_ISO + ". "
    "Do not start new tool work. Finish the current sub-agent step, land the "
    "pending done commit if any, record the budget pause, and schedule the "
    "resume."
)


def write_flag_content(runtime: str = "zcode",
                       reset_at_epoch: int = RESET_EPOCH,
                       reset_at_iso: str = RESET_ISO, plan: str | None = "my-plan",
                       armed_by: str | None = "probe") -> str:
    # Default armed_by=probe mirrors the probe-written fixture flag; None
    # omits the line entirely so the reason's unknown fallback stays pinned.
    lines = [
        "runtime={}".format(runtime),
        "reset_at_epoch={}".format(reset_at_epoch),
        "reset_at_iso={}".format(reset_at_iso),
    ]
    if plan:
        lines.append("plan={}".format(plan))
    if armed_by:
        lines.append("armed_by={}".format(armed_by))
    return "\n".join(lines) + "\n"


def write_flag(dir_path: Path, runtime: str = "zcode",
               reset_at_epoch: int = RESET_EPOCH,
               reset_at_iso: str = RESET_ISO, plan: str | None = "my-plan",
               name: str = "budget-guard.flag",
               armed_by: str | None = "probe") -> Path:
    path = dir_path / name
    path.write_text(
        write_flag_content(runtime, reset_at_epoch, reset_at_iso, plan, armed_by),
        encoding="utf-8",
    )
    return path


def suffix_reason(flag_path: Path, armed_by: str = "probe") -> str:
    # The exact-envelope tail: the reason now ends with the guard flag path
    # and armed-by attribution (Task 3, origin 1 gap 4).
    return " Budget guard flag: {} (armed by {}).".format(flag_path, armed_by)


def run_hook(script: Path, flag_path: Path,
             fired_path: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [str(script), "--flag-path", str(flag_path)]
    if fired_path is not None:
        cmd += ["--fired-path", str(fired_path)]
    # Hermeticity: the adapters forward extra args verbatim, so every test
    # invocation points the decision log into the fixture directory instead
    # of the canonical ~/.ai-playbook/runtime/hook-outcomes.log.
    cmd += ["--hook-outcomes-log", str(flag_path.parent / "hook-outcomes.log")]
    env = dict(os.environ)
    # The wrapper fast-path stats BUDGET_GUARD_FLAG before spawning python,
    # so every hermetic invocation pins the override to the fixture flag;
    # otherwise the wrapper would consult the host's real runtime flag path.
    env["BUDGET_GUARD_FLAG"] = str(flag_path)
    return subprocess.run(
        cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
        timeout=10, env=env,
    )


def sh_quote(path: Path) -> str:
    # Single-quote a path for embedding in the POSIX sh sentinel script.
    return "'" + str(path).replace("'", "'\\''") + "'"


class BudgetGuardHookTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def make_python3_shim(self) -> tuple[Path, Path, Path]:
        """PATH shim whose python3 sentinel records argv and invocation.

        Pure sh builtins only (printf and :), so the sentinel works with the
        shim dir prepended to PATH and no external command is spawned.
        """
        shim_bin = self.tmp / "shim-bin"
        shim_bin.mkdir()
        argv_record = self.tmp / "python3-argv.txt"
        invoked = self.tmp / "python3-invoked"
        script = (
            "#!/bin/sh\n"
            "printf '%s\\n' \"$@\" >> {argv}\n"
            ": > {invoked}\n"
            "exit 0\n"
        ).format(argv=sh_quote(argv_record), invoked=sh_quote(invoked))
        (shim_bin / "python3").write_text(script, encoding="utf-8")
        (shim_bin / "python3").chmod(0o755)
        return shim_bin, argv_record, invoked

    def run_wrapper_with_shim(self, script: Path, shim_bin: Path,
                              flag: Path) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env["PATH"] = str(shim_bin) + os.pathsep + env.get("PATH", "")
        env["BUDGET_GUARD_FLAG"] = str(flag)
        return subprocess.run(
            [str(script)], stdin=subprocess.DEVNULL, capture_output=True,
            text=True, timeout=10, env=env,
        )

    def test_wrapper_fast_path_absent_flag_no_python(self) -> None:
        # Shell stat fast-path: an absent flag file means the guard was never
        # armed, so the wrapper must exit 0 with empty stdout without
        # spawning python; the sentinel records any python3 invocation and
        # must stay unwritten, for both wrappers.
        shim_bin, _argv, invoked = self.make_python3_shim()
        absent = self.tmp / "absent-fast-path.flag"
        for wrapper in (ZCODE_SH, CODEX_SH):
            result = self.run_wrapper_with_shim(wrapper, shim_bin, absent)
            self.assertEqual(result.returncode, 0, wrapper.name)
            self.assertEqual(result.stdout, "", wrapper.name)
            self.assertFalse(invoked.exists(), wrapper.name)

    def test_wrapper_flag_present_execs_core(self) -> None:
        # A present flag (armed or expired) takes the unchanged core path:
        # the sentinel python3 is exec'd with the wrapper's runtime id
        # argument and the same flag path the fast-path stat'ed.
        shim_bin, argv, invoked = self.make_python3_shim()
        armed = self.tmp / "armed-fast-path.flag"
        armed.touch()
        for wrapper, runtime in ((ZCODE_SH, "zcode"), (CODEX_SH, "codex")):
            if invoked.exists():
                invoked.unlink()
            if argv.exists():
                argv.unlink()
            result = self.run_wrapper_with_shim(wrapper, shim_bin, armed)
            self.assertEqual(result.returncode, 0, wrapper.name)
            self.assertEqual(result.stdout, "", wrapper.name)
            self.assertTrue(invoked.exists(), wrapper.name)
            recorded = argv.read_text(encoding="utf-8").splitlines()
            self.assertIn("--runtime", recorded, wrapper.name)
            self.assertEqual(
                recorded[recorded.index("--runtime") + 1], runtime, wrapper.name,
            )
            self.assertIn("--flag-path", recorded, wrapper.name)
            self.assertEqual(
                recorded[recorded.index("--flag-path") + 1], str(armed),
                wrapper.name,
            )


    def test_flag_absent_passes(self) -> None:
        flag = self.tmp / "absent.flag"
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_zcode_block_shape_and_exit(self) -> None:
        flag = write_flag(self.tmp)
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        expected = json.dumps(
            {"decision": "block",
             "reason": REASON.format(runtime="zcode") + suffix_reason(flag)}
        )
        self.assertEqual(result.stdout, expected)
        self.assertEqual(result.returncode, 2)

    def test_codex_deny_shape(self) -> None:
        flag = write_flag(self.tmp, runtime="codex")
        fired = self.tmp / "budget-guard.fired"
        result = run_hook(CODEX_SH, flag, fired)
        expected = json.dumps(
            {"permissionDecision": "deny",
             "reason": REASON.format(runtime="codex") + suffix_reason(flag)}
        )
        self.assertEqual(result.stdout, expected)
        self.assertEqual(result.returncode, 0)
        # The codex path must write the fired marker on its block, too: the
        # deny-envelope decision table uses the marker to discriminate
        # "envelope rejected" from "hook never ran" (mirrors the zcode
        # witness in test_fired_marker_written_on_block).
        self.assertTrue(fired.exists())
        self.assertEqual(
            fired.read_text(encoding="utf-8").strip(), str(RESET_EPOCH)
        )

    def test_reason_names_armed_by_manual(self) -> None:
        # A manual drive writes armed_by=manual; the reason must attribute
        # the arming, not assume the probe.
        flag = write_flag(self.tmp, armed_by="manual")
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        expected = json.dumps(
            {"decision": "block",
             "reason": REASON.format(runtime="zcode") + suffix_reason(flag, "manual")}
        )
        self.assertEqual(result.stdout, expected)

    def test_reason_names_armed_by_unknown_when_line_missing(self) -> None:
        # A legacy flag with no armed_by line reads unknown.
        flag = write_flag(self.tmp, armed_by=None)
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        expected = json.dumps(
            {"decision": "block",
             "reason": REASON.format(runtime="zcode") + suffix_reason(flag, "unknown")}
        )
        self.assertEqual(result.stdout, expected)

    def test_flag_runtime_wins_over_adapter_runtime(self) -> None:
        # The flag's own runtime line is the forensic truth: a codex adapter
        # reading a flag armed by zcode must name zcode in the reason.
        flag = write_flag(self.tmp, runtime="zcode")
        result = run_hook(CODEX_SH, flag, self.tmp / "budget-guard.fired")
        self.assertIn(REASON.format(runtime="zcode") + suffix_reason(flag), result.stdout)
        self.assertEqual(result.returncode, 0)

    def test_non_integer_reset_epoch_fails_open(self) -> None:
        flag = write_flag(self.tmp, reset_at_epoch="not-a-number")  # type: ignore[arg-type]
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_garbage_flag_content_fails_open(self) -> None:
        flag = self.tmp / "budget-guard.flag"
        flag.write_text("total garbage, no key=value lines\n", encoding="utf-8")
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_flag_missing_required_keys_fails_open(self) -> None:
        flag = self.tmp / "budget-guard.flag"
        flag.write_text("runtime=zcode\nplan=x\n", encoding="utf-8")
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_fired_marker_single_intervention(self) -> None:
        flag = write_flag(self.tmp)
        fired = self.tmp / "budget-guard.fired"
        # Matching marker (same window epoch): suppress further blocks.
        fired.write_text(str(RESET_EPOCH) + "\n", encoding="utf-8")
        result = run_hook(ZCODE_SH, flag, fired)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_fired_marker_written_on_block(self) -> None:
        flag = write_flag(self.tmp)
        fired = self.tmp / "budget-guard.fired"
        result = run_hook(ZCODE_SH, flag, fired)
        self.assertEqual(result.returncode, 2)
        self.assertTrue(fired.exists())
        # The marker binds to the window: it records the flag's reset epoch.
        self.assertEqual(
            fired.read_text(encoding="utf-8").strip(), str(RESET_EPOCH)
        )

    def test_stale_fired_marker_still_blocks(self) -> None:
        # A marker left over from an older window must not suppress the new
        # window's single block: mismatched epoch → marker removed, block fires.
        flag = write_flag(self.tmp)
        fired = self.tmp / "budget-guard.fired"
        fired.write_text(str(RESET_EPOCH - 5 * 86400) + "\n", encoding="utf-8")
        result = run_hook(ZCODE_SH, flag, fired)
        self.assertEqual(result.returncode, 2)
        self.assertIn("block", result.stdout)
        self.assertEqual(
            fired.read_text(encoding="utf-8").strip(), str(RESET_EPOCH)
        )

    def test_fired_marker_write_failure_still_blocks(self) -> None:
        flag = write_flag(self.tmp)
        # A directory at the fired-marker path makes the marker write fail.
        fired = self.tmp / "budget-guard.fired"
        fired.mkdir()
        result = run_hook(ZCODE_SH, flag, fired)
        self.assertEqual(result.returncode, 2)
        self.assertIn("block", result.stdout)

    def test_expired_flag_ignored_and_removed(self) -> None:
        flag = write_flag(self.tmp, reset_at_epoch=int(time.time()) - 60)
        fired = self.tmp / "budget-guard.fired"
        fired.write_text(str(int(time.time()) - 60) + "\n", encoding="utf-8")
        result = run_hook(ZCODE_SH, flag, fired)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertFalse(flag.exists())
        self.assertFalse(fired.exists())

    def test_flag_read_error_fail_open(self) -> None:
        # A directory at the flag path makes the flag read fail: fail open.
        flag_dir = self.tmp / "not-a-file.flag"
        flag_dir.mkdir()
        result = run_hook(ZCODE_SH, flag_dir, self.tmp / "budget-guard.fired")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_hook_completes_within_host_timeout(self) -> None:
        flag = write_flag(self.tmp)
        start = time.monotonic()
        result = run_hook(ZCODE_SH, flag, self.tmp / "budget-guard.fired")
        elapsed = time.monotonic() - start
        # Plan budget: the hook must finish well inside the 5-10s host
        # timeout, so assert the tighter 5s bound here; the subprocess hard
        # timeout below stays at 10s as the last-resort backstop.
        self.assertLess(elapsed, 5)
        self.assertEqual(result.returncode, 2)
        # Static arm, scoped to import lines only: the module must not import
        # any network-rooted package. Checking bare words anywhere in the
        # source would false-positive on prose (for example a docstring that
        # merely mentions the word "socket").
        banned_roots = {"urllib", "socket", "http", "requests"}
        for line in CORE.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("import ") or stripped.startswith("from "):
                module = stripped.split(" ", 2)[1]
                root = module.lstrip(".").split(".")[0]
                self.assertNotIn(root, banned_roots, "network import: " + stripped)

    def test_expired_flag_replaced_by_probe_not_unlinked(self) -> None:
        # In-process witness for the expiry re-read guard: the first read
        # sees an expired window, but a concurrent probe has meanwhile
        # replaced the flag with a live one; the re-read sees the future
        # epoch and the hook must NOT unlink the flag (and must not block).
        flag = write_flag(self.tmp, reset_at_epoch=int(time.time()) - 60)
        fired = self.tmp / "budget-guard.fired"
        fired.write_text("fired\n", encoding="utf-8")
        future_content = write_flag_content(reset_at_epoch=int(time.time()) + 3600)
        expired_content = flag.read_text(encoding="utf-8")
        out = io.StringIO()
        with mock.patch.object(
            Path, "read_text", side_effect=[expired_content, future_content]
        ), contextlib.redirect_stdout(out):
            code = budget_guard_core.main(
                ["--runtime", "zcode", "--flag-path", str(flag), "--fired-path", str(fired),
                 "--hook-outcomes-log", str(self.tmp / "hook-outcomes.log")]
            )
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "")
        self.assertTrue(flag.exists())
        self.assertTrue(fired.exists())

    def test_guard_cleanup_does_not_remove_replaced_marker(self) -> None:
        # Shared guard-lock replacement interleaving on the fired marker: the
        # stale-marker cleanup re-checks the marker content while holding the
        # shared budget-guard.lock (the same lock the probe writer uses), so a marker re-written for the
        # current window between the cleanup's decision and its removal
        # survives and the hook still fires its single block for this window.
        flag = write_flag(self.tmp)
        fired = self.tmp / "budget-guard.fired"
        old_marker = str(RESET_EPOCH - 5 * 86400)
        fired.write_text(old_marker + "\n", encoding="utf-8")
        lock_path = guard_lock_helpers.guard_lock_path(flag)
        self.assertEqual(lock_path.name, "budget-guard.lock")
        self.assertEqual(lock_path.parent, flag.parent)
        out = io.StringIO()
        hook_outcome = {}

        with guard_lock_helpers.budget_guard_lock(flag) as held:
            self.assertTrue(held)
            started = threading.Event()

            def hook_run() -> None:
                started.set()
                with contextlib.redirect_stdout(out):
                    hook_outcome["code"] = budget_guard_core.main(
                        ["--runtime", "zcode", "--flag-path", str(flag), "--fired-path", str(fired),
                         "--hook-outcomes-log", str(self.tmp / "hook-outcomes.log")]
                    )

            cleaner = threading.Thread(target=hook_run)
            cleaner.start()
            # The `started` marker (r1 F29) proves the thread reached its
            # body before the blocked assertion, so scheduler starvation
            # cannot make the blocking-half witness vacuous.
            self.assertTrue(started.wait(5), "stale-marker cleanup witness never started")
            cleaner.join(0.5)
            # The hook decided to remove the stale marker and is blocked at
            # the shared-lock removal, not past it.
            self.assertTrue(cleaner.is_alive(), "stale-marker cleanup did not block on the shared guard lock")
            # The replacement interleaving: the current window's marker is
            # written while the cleanup waits (the block path's critical
            # section holds this same lock).
            fired.write_text(str(RESET_EPOCH) + "\n", encoding="utf-8")
        cleaner.join(5)
        self.assertFalse(cleaner.is_alive())
        # The locked re-check saw the current window's marker, skipped the
        # removal, and fell through to the single block for this window.
        self.assertEqual(hook_outcome["code"], budget_guard_core.EXIT_BLOCK_ZCODE)
        self.assertIn('"decision": "block"', out.getvalue())
        self.assertTrue(fired.exists())
        self.assertEqual(fired.read_text(encoding="utf-8").strip(), str(RESET_EPOCH))

    def test_decision_log_appends_blocks_and_daily_heartbeat(self) -> None:
        # Task 6: the rate-limited decision log. The core runs in-process
        # with the log path pointed into tmp and the day source frozen, so
        # the already-today heartbeat rate check and the appended lines are
        # deterministic.
        flag = write_flag(self.tmp)
        fired = self.tmp / "budget-guard.fired"
        log = self.tmp / "hook-outcomes.log"
        day = datetime.now().date()

        def invoke() -> tuple[int, str]:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = budget_guard_core.main(
                    ["--runtime", "zcode", "--flag-path", str(flag),
                     "--fired-path", str(fired),
                     "--hook-outcomes-log", str(log)]
                )
            return code, out.getvalue()

        def log_records() -> list[dict]:
            return [
                json.loads(line)
                for line in log.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

        # Same injected day: the first invocation blocks (the block line is
        # always appended), the second allows through the block's own fired
        # marker and logs the day's single allow heartbeat; a third same-day
        # allow appends no duplicate heartbeat.
        with mock.patch.object(budget_guard_core, "DATE_SOURCE", lambda: day):
            code, stdout = invoke()
            self.assertEqual(code, budget_guard_core.EXIT_BLOCK_ZCODE)
            self.assertIn('"decision": "block"', stdout)
            code, stdout = invoke()
            self.assertEqual(code, 0)
            self.assertEqual(stdout, "")
            code, stdout = invoke()
            self.assertEqual(code, 0)
            self.assertEqual(stdout, "")
        records = log_records()
        self.assertEqual(len(records), 2)
        block_line = records[0]
        self.assertEqual(block_line["event"], "block")
        self.assertEqual(block_line["decision"], "block")
        self.assertEqual(block_line["hook"], "zcode")
        self.assertIsInstance(block_line["ts"], str)
        self.assertIsInstance(block_line["duration_ms"], int)
        heartbeats = [r for r in records if r["event"] == "heartbeat"]
        self.assertEqual(len(heartbeats), 1)
        self.assertEqual(heartbeats[0]["decision"], "allow")
        self.assertEqual(heartbeats[0]["hook"], "zcode")

        # The injected day advancing: a second heartbeat line is appended.
        with mock.patch.object(
            budget_guard_core, "DATE_SOURCE", lambda: day + timedelta(days=1)
        ):
            code, stdout = invoke()
            self.assertEqual(code, 0)
            self.assertEqual(stdout, "")
        heartbeats = [r for r in log_records() if r["event"] == "heartbeat"]
        self.assertEqual(len(heartbeats), 2)

        # Fault injection at the decision path: the exception guard appends
        # the error line (failure kind, message text, fail-open exit code)
        # and the decision stays the fail-open allow with exit 0.
        def fault() -> None:
            raise RuntimeError("decision path exploded")

        fresh_flag = write_flag(self.tmp, name="fresh.flag")
        with mock.patch.object(budget_guard_core, "DATE_SOURCE", lambda: day), \
                mock.patch.object(
                    budget_guard_core, "DECISION_FAULT_SOURCE", fault
                ):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = budget_guard_core.main(
                    ["--runtime", "zcode", "--flag-path", str(fresh_flag),
                     "--fired-path", str(self.tmp / "fresh.fired"),
                     "--hook-outcomes-log", str(log)]
                )
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "")
        errors = [r for r in log_records() if r["event"] == "error"]
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["error_kind"], "RuntimeError")
        self.assertEqual(errors[0]["error_message"], "decision path exploded")
        self.assertEqual(errors[0]["exit_code"], 0)
        self.assertEqual(errors[0]["decision"], "allow")

        # The lock helper stubbed to refuse acquisition: decisions are
        # unchanged (the allow stays allow, the block still fires) and no
        # log line is appended.
        @contextlib.contextmanager
        def refusing_lock(*_args, **_kwargs):
            yield False

        refused_log = self.tmp / "refused-hook-outcomes.log"
        with mock.patch.object(budget_guard_core, "DATE_SOURCE", lambda: day), \
                mock.patch.object(
                    budget_guard_core, "_shared_guard_lock", refusing_lock
                ):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = budget_guard_core.main(
                    ["--runtime", "zcode",
                     "--flag-path", str(self.tmp / "absent.flag"),
                     "--fired-path", str(self.tmp / "refused.fired"),
                     "--hook-outcomes-log", str(refused_log)]
                )
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue(), "")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = budget_guard_core.main(
                    ["--runtime", "zcode", "--flag-path", str(flag),
                     "--fired-path", str(self.tmp / "refused2.fired"),
                     "--hook-outcomes-log", str(refused_log)]
                )
            self.assertEqual(code, budget_guard_core.EXIT_BLOCK_ZCODE)
            self.assertIn('"decision": "block"', out.getvalue())
        self.assertFalse(refused_log.exists())

    def _seed_filler_line(self, day, payload_chars: int = 256) -> str:
        # One synthetic non-heartbeat outcome line, bulked to a known size
        # with a payload field; still a parseable JSON record like the core
        # appends.
        return json.dumps({
            "ts": day.isoformat() + "T00:00:00+00:00",
            "hook": "zcode",
            "event": "block",
            "decision": "block",
            "payload": "x" * payload_chars,
        })

    def _seed_heartbeat_line(self, day) -> str:
        # A synthetic today-heartbeat record the core's rate check matches
        # (event=heartbeat, hook=<runtime>, ts starting with today).
        return json.dumps({
            "ts": day.isoformat() + "T01:00:00+00:00",
            "hook": "zcode",
            "event": "heartbeat",
            "decision": "allow",
        })

    def test_decision_log_rotation_caps_size(self) -> None:
        # Rotation cap: a pre-seeded ~300 KiB log (seeded via the suite's
        # --hook-outcomes-log temp override convention; never the live log)
        # is rewritten in place by the next append: one allow invocation
        # appends and leaves the file at or below _LOG_MAX_BYTES plus the
        # single appended line, with the newest line present in the
        # retained tail.
        log = self.tmp / "hook-outcomes.log"
        flag = self.tmp / "absent.flag"  # Absent flag: fail-open allow.
        day = datetime.now().date()
        filler = self._seed_filler_line(day)
        # 800 lines at ~380 bytes each is roughly 300 KiB: over the 256 KiB
        # rotate trigger (262144 bytes, the core's _LOG_MAX_BYTES). Literal
        # bounds here so the pre-implementation RED run fails on the size
        # assertions, not on a missing symbol. Precondition guard, so a
        # constant change cannot silently void the test.
        log.write_text("\n".join([filler] * 800) + "\n", encoding="utf-8")
        seed_size = log.stat().st_size
        self.assertGreater(seed_size, 262144)

        out = io.StringIO()
        with mock.patch.object(budget_guard_core, "DATE_SOURCE", lambda: day), \
                contextlib.redirect_stdout(out):
            code = budget_guard_core.main(
                ["--runtime", "zcode", "--flag-path", str(flag),
                 "--hook-outcomes-log", str(log)]
            )
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "")

        text = log.read_text(encoding="utf-8")
        final_line = text.splitlines()[-1]
        # At or below the cap (262144, the core's _LOG_MAX_BYTES) plus the
        # one appended line.
        self.assertLessEqual(
            log.stat().st_size,
            262144 + len(final_line.encode("utf-8")) + 1,
        )
        # The newest line (the heartbeat just appended) is present in the
        # retained tail: rotation kept the file's tail and appended after it.
        record = json.loads(final_line)
        self.assertEqual(record["event"], "heartbeat")
        self.assertEqual(record["decision"], "allow")
        self.assertEqual(record["hook"], "zcode")
        # Rotation keeps whole lines: every retained line still parses.
        for line in text.splitlines():
            json.loads(line)

    def test_rate_check_reads_tail_not_full_file(self) -> None:
        # Tail-read rate check: the allow path decides from the log's
        # trailing 64 KiB window, not the whole file. Half one: a trailing
        # window carrying today's heartbeat still rate-limits a same-day
        # allow (no second heartbeat). Half two: the post-rotation state (a
        # today-heartbeat pushed out of the trailing window by later lines)
        # lets the next allow append the heartbeat again.
        log = self.tmp / "hook-outcomes.log"
        flag = self.tmp / "absent.flag"  # Absent flag: fail-open allow.
        day = datetime.now().date()

        def allow() -> None:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = budget_guard_core.main(
                    ["--runtime", "zcode", "--flag-path", str(flag),
                     "--hook-outcomes-log", str(log)]
                )
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue(), "")

        def today_heartbeat_count() -> int:
            return sum(
                1
                for line in log.read_text(encoding="utf-8").splitlines()
                if (record := json.loads(line)).get("event") == "heartbeat"
                and record.get("ts", "")[:10] == day.isoformat()
            )

        # Half one: the trailing window carries today's heartbeat (it is the
        # last line), so the same-day allow appends no second heartbeat.
        filler = self._seed_filler_line(day)
        heartbeat = self._seed_heartbeat_line(day)
        log.write_text(filler + "\n" + heartbeat + "\n", encoding="utf-8")
        with mock.patch.object(budget_guard_core, "DATE_SOURCE", lambda: day):
            allow()
        self.assertEqual(today_heartbeat_count(), 1)
        self.assertEqual(len(log.read_text(encoding="utf-8").splitlines()), 2)

        # Half two: the log is in the post-rotation shape - a
        # today-heartbeat followed by enough later lines to push it out of
        # the trailing 64 KiB window (65536 bytes, the core's
        # _LOG_TAIL_BYTES) while staying under the 256 KiB rotate trigger,
        # so this half isolates the tail read from rotation. Literal bounds
        # here for the same RED-run reason as the rotation test above.
        bulk = self._seed_filler_line(day)
        log.write_text(
            heartbeat + "\n" + "\n".join([bulk] * 270) + "\n",
            encoding="utf-8",
        )
        self.assertGreater(log.stat().st_size, 65536)
        self.assertLess(log.stat().st_size, 262144)
        with mock.patch.object(budget_guard_core, "DATE_SOURCE", lambda: day):
            allow()
        # The tail carries no today-heartbeat, so the allow appends one.
        self.assertEqual(today_heartbeat_count(), 2)
        final = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual(final["event"], "heartbeat")

    def test_core_blocks_without_any_socket(self) -> None:
        # In-process network-abstinence arm: the core's full blocking path
        # (live flag, no fired marker) runs to a block decision while any
        # socket construction is denied; an attempted connection would raise
        # AssertionError and fail this test.
        flag = write_flag(self.tmp)
        fired = self.tmp / "budget-guard.fired"
        out = io.StringIO()
        with mock.patch.object(
            socket, "socket", side_effect=AssertionError("network disabled")
        ), contextlib.redirect_stdout(out):
            code = budget_guard_core.main(
                ["--runtime", "zcode", "--flag-path", str(flag), "--fired-path", str(fired),
                 "--hook-outcomes-log", str(self.tmp / "hook-outcomes.log")]
            )
        self.assertEqual(code, budget_guard_core.EXIT_BLOCK_ZCODE)
        self.assertIn('"decision": "block"', out.getvalue())


if __name__ == "__main__":
    unittest.main()
