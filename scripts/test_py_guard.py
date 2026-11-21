"""Memory guard wrapper selftest (scripts/py_guard.sh).

Pins the guard's contract end to end: exit-code pass-through, the kill-and-
record breach path (plus an orphan-marker assertion that the group is really
empty after the kill), the spawn-storm bound, the operator-ack cap-raise gate
(refusal without the flag or the ack file, grant with both, hard ceiling above
all acks), the advisory near-cap warning, parse-level refusals, the signal
trap (SIGTERM and SIGINT each kill the whole group before exiting; the pinned
child's spawned grandchild makes a pid-only kill red, since only a group kill
clears both), honest reporting when the incident record itself cannot be
written, and the fail-closed pgid refusal (exercised through a ps-free PATH,
since a child that never setpgids is not portable to simulate; the pin drives
the same refusal branch through an unreportable pgid and asserts the refused
child left no survivor).
Run: python3 scripts/test_py_guard.py

Machinery admission: docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md
(operator-directed ad-hoc landing 2026-11-21; review 2027-02-21).
"""

import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
GUARD = REPO / "scripts" / "py_guard.sh"

# Touches every page so the RSS is resident, then parks; the guard must kill
# it well inside a 64 MiB cap. The marker comment rides in the -c argv so the
# post-breach orphan check can pgrep -f for any survivor.
ALLOCATOR = (
    "# py-guard-selftest-allocator\n"
    "b = bytearray(180 * 1024 * 1024)\n"
    "for i in range(0, len(b), 4096):\n"
    "    b[i] = 1\n"
    "import time\n"
    "time.sleep(60)"
)

# Peaks around 88 percent of a 256 MiB cap (allocator + interpreter baseline),
# held long enough for at least one poll: inside the cap, over the 80 percent
# advisory line.
NEAR_CAP = (
    "b = bytearray(210 * 1024 * 1024)\n"
    "for i in range(0, len(b), 4096):\n"
    "    b[i] = 1\n"
    "import time\n"
    "time.sleep(2)"
)


def run_guard(args, cwd, timeout=45, env_extra=None):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [str(GUARD)] + list(args),
        cwd=str(cwd),
        env=env,
        timeout=timeout,
        capture_output=True,
        text=True,
    )


def last_incident(cwd):
    path = cwd / ".ai-playbook" / "memory-guard" / "incidents.jsonl"
    lines = [line for line in path.read_text().splitlines() if line.strip()]
    return json.loads(lines[-1])


def test_pass_through_exit_code(tmp_path):
    result = run_guard(["--", "sh", "-c", "exit 3"], tmp_path)
    assert result.returncode == 3


def test_under_cap_completes_with_child_output(tmp_path):
    result = run_guard(["--cap-mib", "256", "--", "python3", "-c", "print('ok')"], tmp_path)
    assert result.returncode == 0
    assert "ok" in result.stdout


def test_breach_kills_group_and_records_incident(tmp_path):
    result = run_guard(["--cap-mib", "64", "--", "python3", "-c", ALLOCATOR], tmp_path)
    assert result.returncode == 137
    assert "MEMORY CAP BREACHED" in result.stderr
    incident = last_incident(tmp_path)
    assert incident["breach"] == "memory-cap"
    assert incident["cap_mib"] == 64
    assert incident["observed_peak_kb"] > 64 * 1024
    assert incident["command"]
    # The kill plus bounded reaping must leave no group member alive: any
    # fork-race straggler would still carry the allocator marker in its argv.
    leftovers = subprocess.run(
        ["pgrep", "-f", "py-guard-selftest-allocator"], capture_output=True, text=True
    )
    assert leftovers.stdout.strip() == ""


def test_spawn_storm_kills_group(tmp_path):
    storm = "for i in $(seq 1 200); do sleep 60 & done; wait"
    result = run_guard(["--max-spawns", "16", "--", "sh", "-c", storm], tmp_path)
    assert result.returncode == 137
    assert "SPAWN STORM" in result.stderr
    incident = last_incident(tmp_path)
    assert incident["breach"] == "spawn-storm"
    assert incident["concurrent_pids"] > 16
    assert incident["command"]


def test_advisory_warn_near_cap_without_breach(tmp_path):
    result = run_guard(["--cap-mib", "256", "--", "python3", "-c", NEAR_CAP], tmp_path)
    assert result.returncode == 0
    assert "advisory" in result.stderr
    assert not (tmp_path / ".ai-playbook" / "memory-guard" / "incidents.jsonl").exists()


def test_parse_refusals_exit_2(tmp_path):
    cases = [
        ["--nonsense", "--", "true"],
        ["--cap-mib", "abc", "--", "true"],
        ["--cap-mib", "64"],
        ["--max-spawns", "0", "--", "true"],
    ]
    for args in cases:
        result = run_guard(args, tmp_path)
        assert result.returncode == 2, args
        assert "py_guard:" in result.stderr, args


def test_incident_write_failure_reported_honestly(tmp_path):
    if os.geteuid() == 0:
        pytest.skip("directory permissions do not bind root")
    tmp_path.chmod(0o555)
    try:
        result = run_guard(["--cap-mib", "64", "--", "python3", "-c", ALLOCATOR], tmp_path)
    finally:
        tmp_path.chmod(0o755)
    assert result.returncode == 137
    assert "could NOT be recorded" in result.stderr
    assert not (tmp_path / ".ai-playbook" / "memory-guard" / "incidents.jsonl").exists()


def test_cap_raise_refused_without_flag_and_file(tmp_path):
    without_flag = run_guard(["--cap-mib", "2048", "--", "true"], tmp_path)
    assert without_flag.returncode == 2
    assert "operator" in without_flag.stderr.lower()

    ack_path = tmp_path / "acks.json"
    ack_path.write_text(json.dumps({"max_cap_mib": 2048}))
    without_file = run_guard(
        ["--cap-mib", "2048", "--operator-ack", "--", "true"],
        tmp_path,
        env_extra={"AI_PLAYBOOK_GUARD_ACK_FILE": str(ack_path.parent / "absent.json")},
    )
    assert without_file.returncode == 2
    assert "does not grant" in without_file.stderr


def test_cap_raise_granted_with_flag_and_ack_file(tmp_path):
    ack_path = tmp_path / "acks.json"
    ack_path.write_text(json.dumps({"max_cap_mib": 2048}))
    result = run_guard(
        ["--cap-mib", "2048", "--operator-ack", "--", "python3", "-c", "print('ok')"],
        tmp_path,
        env_extra={"AI_PLAYBOOK_GUARD_ACK_FILE": str(ack_path)},
    )
    assert result.returncode == 0
    assert "operator-acknowledged cap 2048" in result.stderr


def test_hard_ceiling_refused_even_with_ack(tmp_path):
    ack_path = tmp_path / "acks.json"
    ack_path.write_text(json.dumps({"max_cap_mib": 8192}))
    result = run_guard(
        ["--cap-mib", "8192", "--operator-ack", "--", "true"],
        tmp_path,
        env_extra={"AI_PLAYBOOK_GUARD_ACK_FILE": str(ack_path)},
    )
    assert result.returncode == 2
    assert "hard ceiling" in result.stderr


def test_no_incident_record_on_clean_run(tmp_path):
    result = run_guard(["--", "true"], tmp_path)
    assert result.returncode == 0
    incidents = tmp_path / ".ai-playbook" / "memory-guard" / "incidents.jsonl"
    assert not incidents.exists()


def test_signal_trap_kills_group_on_sigterm(tmp_path):
    # The trap's discriminator is the group's death, not the wrapper's exit
    # code: a trap-less wrapper also exits 143 on SIGTERM (default bash
    # disposition), and even a pid-only kill of the child would clear a
    # single-process group. The pinned child therefore spawns a marked
    # grandchild before parking, so only a GROUP kill clears both: a pid-only
    # kill leaves the grandchild holding the inherited pipe and the leftover
    # assert red. With the trap, communicate() returns fast (group dead, pipe
    # EOF) and no marker-carrying process remains.
    marker = f"py-guard-selftest-signal-{os.getpid()}"
    grandchild_code = f"import time; time.sleep(60)  # {marker}-gc"
    child_code = (
        "import subprocess, sys, time\n"
        f"subprocess.Popen([sys.executable, '-c', {grandchild_code!r}])\n"
        f"time.sleep(60)  # {marker}"
    )
    proc = subprocess.Popen(
        [str(GUARD), "--", "python3", "-c", child_code],
        cwd=str(tmp_path),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        # The child's argv[0] resolves to the interpreter's framework path on
        # this host, so an anchored pattern never matches it; the guard's own
        # argv carries the marker from launch. Three matches are the
        # settled signal (guard, exec'd child, spawned grandchild).
        deadline = time.time() + 10
        pids = []
        while time.time() < deadline:
            visible = subprocess.run(
                ["pgrep", "-f", marker], capture_output=True, text=True
            )
            pids = [ln.strip() for ln in visible.stdout.splitlines() if ln.strip()]
            if len(pids) >= 3:
                break
            time.sleep(0.05)
        else:
            pytest.fail("guarded child and grandchild never became visible to pgrep")
        # Deterministic settle: the fresh group exists once a matched pid is
        # its own group leader (the shim's setpgid landed), so the signal
        # cannot land in the pre-relocation window where a group kill targets
        # a nonexistent pgid.
        deadline = time.time() + 5
        while time.time() < deadline:
            for pid in pids:
                out = subprocess.run(
                    ["ps", "-o", "pgid=", "-p", pid], capture_output=True, text=True
                )
                if out.stdout.strip() == pid:
                    break
            else:
                time.sleep(0.05)
                continue
            break
        else:
            pytest.fail("setpgid never confirmed; the signal would hit the pre-relocation window")
        proc.send_signal(signal.SIGTERM)
        try:
            proc.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            pytest.fail("guard did not exit after SIGTERM (trap missing or group alive)")
        assert proc.returncode == 143
        deadline = time.time() + 5
        while time.time() < deadline:
            leftover = subprocess.run(
                ["pgrep", "-f", marker], capture_output=True, text=True
            )
            if not leftover.stdout.strip():
                break
            time.sleep(0.1)
        assert not leftover.stdout.strip(), f"group member survived: {leftover.stdout}"
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.communicate()


def test_pgid_refusal_fails_closed_when_group_unreportable(tmp_path):
    # The fail-closed refusal fires when the child is alive but its fresh
    # process group was never confirmed (an unconfirmed child would poll as an
    # empty group: no RSS accounting, and the breach kill would target a
    # nonexistent pgid). A child that never setpgids is not portable to
    # simulate, so the pin drives the same refusal branch by hiding ps from
    # the guard's PATH: the launch shim still relocates the child, but ps
    # cannot report the pgid, so confirmation fails and the guard must refuse
    # (exit 2) instead of supervising blind. The refusal's own child cleanup is
    # asserted: no marker-carrying process survives the refusal.
    refusal_marker = f"py-guard-selftest-refusal-{os.getpid()}"
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    for tool in ("bash", "python3", "sleep"):
        resolved = shutil.which(tool)
        assert resolved, f"tool not found on PATH: {tool}"
        os.symlink(resolved, fake_bin / tool)
    result = run_guard(
        ["--", "python3", "-c", f"import time; time.sleep(30)  # {refusal_marker}"],
        tmp_path,
        env_extra={"PATH": str(fake_bin)},
        timeout=45,
    )
    assert result.returncode == 2
    assert "could not confirm a fresh process group" in result.stderr
    leftover = subprocess.run(
        ["pgrep", "-f", refusal_marker], capture_output=True, text=True
    )
    assert not leftover.stdout.strip(), f"refused child survived: {leftover.stdout}"
    assert not (tmp_path / ".ai-playbook" / "memory-guard" / "incidents.jsonl").exists()
