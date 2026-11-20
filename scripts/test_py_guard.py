"""Memory guard wrapper selftest (scripts/py_guard.sh).

Pins the guard's contract end to end: exit-code pass-through, the kill-and-
record breach path (plus an orphan-marker assertion that the group is really
empty after the kill), the spawn-storm bound, the operator-ack cap-raise gate
(refusal without the flag or the ack file, grant with both, hard ceiling above
all acks), the advisory near-cap warning, parse-level refusals, and honest
reporting when the incident record itself cannot be written.
Run: python3 scripts/test_py_guard.py

Machinery admission: docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md
(operator-directed ad-hoc landing 2026-11-21; review 2027-02-21).
"""

import json
import os
import subprocess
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
