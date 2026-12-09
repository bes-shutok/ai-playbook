"""Tests for the short scheduler-state write lock."""

import gc
import json
import errno
import os
import subprocess
import sys
import weakref
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scheduler_state_lock as lock_module  # noqa: E402
from scheduler_state_lock import (  # noqa: E402
    StateWriteLockTimeout,
    StateWriteValidationError,
    scheduler_state_write_lock,
    validate_children_required_keys,
)


def test_lock_records_owner_while_held_and_release_afterward(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    lock_path = tmp_path / "scheduler-state.lock"

    with scheduler_state_write_lock(state_path, operation="test-update"):
        metadata = json.loads(lock_path.read_text(encoding="utf-8"))
        assert metadata["status"] == "held"
        assert metadata["pid"] == os.getpid()
        assert metadata["operation"] == "test-update"
        assert metadata["started_at"]

    metadata = json.loads(lock_path.read_text(encoding="utf-8"))
    assert metadata["status"] == "released"
    assert metadata["operation"] == "test-update"
    assert metadata["released_at"]


def test_symlink_lock_path_is_refused_without_changing_target(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    target = tmp_path / "unrelated.txt"
    target.write_bytes(b"keep this file intact\n")
    target.chmod(0o640)
    before_bytes = target.read_bytes()
    before_mode = target.stat().st_mode & 0o777
    (tmp_path / "scheduler-state.lock").symlink_to(target)

    with pytest.raises(OSError):
        with scheduler_state_write_lock(state_path, operation="symlink-test"):
            pytest.fail("unsafe lock path was accepted")

    assert target.read_bytes() == before_bytes
    assert target.stat().st_mode & 0o777 == before_mode


def test_second_process_times_out_with_current_owner_details(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    script_dir = Path(__file__).resolve().parent
    child_code = (
        "from scheduler_state_lock import scheduler_state_write_lock, "
        "StateWriteLockTimeout; import sys; "
        "p=sys.argv[1]; "
        "\ntry:\n"
        " with scheduler_state_write_lock(p, operation='child', timeout=0.05):\n"
        "  raise SystemExit('unexpected acquisition')\n"
        "except StateWriteLockTimeout as exc:\n"
        " print(str(exc))\n"
    )

    with scheduler_state_write_lock(state_path, operation="parent"):
        result = subprocess.run(
            [sys.executable, "-c", child_code, str(state_path)],
            cwd=script_dir.parent,
            env={**os.environ, "PYTHONPATH": str(script_dir)},
            capture_output=True,
            text=True,
            check=False,
        )

    assert result.returncode == 0, result.stderr
    assert "timed out after 0.050s" in result.stdout
    assert "operation=parent" in result.stdout
    assert "since=" in result.stdout


def test_retry_after_deadline_does_not_acquire_newly_released_lock(tmp_path, monkeypatch):
    state_path = tmp_path / "scheduler-state.json"
    clock = {"now": 10.0}
    calls = {"flock": 0}

    def flock(_fd, _operation):
        calls["flock"] += 1
        if calls["flock"] == 1:
            raise OSError(errno.EAGAIN, "busy")

    def sleep(duration):
        clock["now"] += duration + 0.1

    monkeypatch.setattr(lock_module.fcntl, "flock", flock)
    monkeypatch.setattr(lock_module.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(lock_module.time, "sleep", sleep)

    with pytest.raises(StateWriteLockTimeout):
        with scheduler_state_write_lock(
            state_path, operation="late-wake", timeout=0.05
        ):
            pytest.fail("retry acquired after its deadline")

    assert calls["flock"] == 1


def test_successful_acquisition_after_deadline_does_not_enter_body(tmp_path, monkeypatch):
    state_path = tmp_path / "scheduler-state.json"
    clock = {"now": 10.0}
    calls = []

    def flock(_fd, operation):
        calls.append(operation)
        if operation == lock_module.fcntl.LOCK_EX | lock_module.fcntl.LOCK_NB:
            clock["now"] = 10.1

    monkeypatch.setattr(lock_module.fcntl, "flock", flock)
    monkeypatch.setattr(lock_module.time, "monotonic", lambda: clock["now"])

    with pytest.raises(StateWriteLockTimeout):
        with scheduler_state_write_lock(
            state_path, operation="late-success", timeout=0.05
        ):
            pytest.fail("context body was entered after the deadline")

    assert calls == [
        lock_module.fcntl.LOCK_EX | lock_module.fcntl.LOCK_NB,
        lock_module.fcntl.LOCK_UN,
    ]
    assert (tmp_path / "scheduler-state.lock").read_bytes() == b""


def test_process_exit_releases_lock_even_with_stale_owner_metadata(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    script_dir = Path(__file__).resolve().parent
    child_code = (
        "import os, sys; from scheduler_state_lock import "
        "scheduler_state_write_lock; "
        "lock=scheduler_state_write_lock(sys.argv[1], operation='crash-holder'); "
        "lock.__enter__(); os._exit(0)"
    )
    subprocess.run(
        [sys.executable, "-c", child_code, str(state_path)],
        cwd=script_dir.parent,
        env={**os.environ, "PYTHONPATH": str(script_dir)},
        check=True,
    )

    stale = json.loads(
        (tmp_path / "scheduler-state.lock").read_text(encoding="utf-8")
    )
    assert stale["status"] == "held"
    assert stale["operation"] == "crash-holder"

    with scheduler_state_write_lock(state_path, operation="recovered"):
        current = json.loads(
            (tmp_path / "scheduler-state.lock").read_text(encoding="utf-8")
        )
        assert current["status"] == "held"
        assert current["operation"] == "recovered"


def test_locked_read_modify_replace_preserves_both_parallel_updates(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    state_path.write_text('{"items": []}\n', encoding="utf-8")
    script_dir = Path(__file__).resolve().parent
    child_code = """\
import json, os, sys, time
from pathlib import Path
from scheduler_state_lock import scheduler_state_write_lock
p = Path(sys.argv[1])
item = sys.argv[2]
with scheduler_state_write_lock(p, operation='parallel-test'):
    state = json.loads(p.read_text())
    time.sleep(0.05)
    state['items'].append(item)
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(state))
    os.replace(tmp, p)
"""
    processes = [
        subprocess.Popen(
            [sys.executable, "-c", child_code, str(state_path), item],
            cwd=script_dir.parent,
            env={**os.environ, "PYTHONPATH": str(script_dir)},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for item in ("scheduler", "child")
    ]
    results = [process.communicate(timeout=5) + (process.returncode,) for process in processes]

    assert all(returncode == 0 for _, stderr, returncode in results), results
    assert sorted(json.loads(state_path.read_text(encoding="utf-8"))["items"]) == [
        "child",
        "scheduler",
    ]


@pytest.mark.parametrize("timeout", [-1, float("nan"), float("inf"), 2.0001])
def test_invalid_timeout_is_rejected_before_creating_lock_parent(tmp_path, timeout):
    state_path = tmp_path / "not-created" / "scheduler-state.json"
    with pytest.raises(ValueError):
        with scheduler_state_write_lock(
            state_path, operation="invalid", timeout=timeout
        ):
            pass
    assert not state_path.parent.exists()


def test_bare_call_discarded_without_with_block_raises_instructive_error(
    tmp_path, monkeypatch
):
    captured = []

    def capture_hook(unraisable):
        captured.append(unraisable.exc_value)

    # Pre-flush stale cyclic garbage so only this test's wrapper is
    # finalized inside the capture window.
    gc.collect()
    monkeypatch.setattr(sys, "unraisablehook", capture_hook)
    state_path = tmp_path / "not-created" / "scheduler-state.json"

    # The bare call returns the manager; discarding it un-entered is the
    # witnessed silent no-op the deletion guard must turn loud.
    scheduler_state_write_lock(state_path, operation="bare-call-refusal")
    gc.collect()

    refusals = [
        exc
        for exc in captured
        if isinstance(exc, RuntimeError)
        and "scheduler_state_write_lock was called without a with-block"
        in str(exc)
    ]
    assert len(refusals) == 1, captured
    assert "reread-mutate-atomic-replace" in str(refusals[0])
    # The bare call held nothing: the generator never ran, so no lock parent
    # mkdir and no lock file creation happened.
    assert not state_path.parent.exists()


def test_entered_wrapper_discard_does_not_raise(tmp_path, monkeypatch):
    captured = []

    def capture_hook(unraisable):
        captured.append(unraisable.exc_value)

    gc.collect()
    monkeypatch.setattr(sys, "unraisablehook", capture_hook)
    state_path = tmp_path / "scheduler-state.json"

    manager = scheduler_state_write_lock(state_path, operation="entered-discard")
    manager_ref = weakref.ref(manager)
    with manager:
        pass
    # Drop the local binding so the wrapper is finalized inside the capture
    # window; without this the __del__ probe runs after the assertion.
    del manager
    gc.collect()

    assert manager_ref() is None
    assert captured == []


def test_failed_enter_discard_does_not_raise_bare_call_error(tmp_path, monkeypatch):
    captured = []

    def capture_hook(unraisable):
        captured.append(unraisable.exc_value)

    gc.collect()
    monkeypatch.setattr(sys, "unraisablehook", capture_hook)
    state_path = tmp_path / "scheduler-state.json"

    # A legitimate enter-time failure (validation, timeout) must stay free of
    # a spurious bare-call report: the entered flag is set before the inner
    # __enter__ raises.
    with pytest.raises(ValueError, match="timeout must be finite"):
        with scheduler_state_write_lock(
            state_path, operation="bad-timeout", timeout=-1
        ):
            pass
    gc.collect()

    bare_call_reports = [
        exc
        for exc in captured
        if isinstance(exc, RuntimeError) and "without a with-block" in str(exc)
    ]
    assert bare_call_reports == []


def test_body_exception_propagates_and_releases_lock(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    lock_path = tmp_path / "scheduler-state.lock"

    with pytest.raises(ValueError, match="mutation failed"):
        with scheduler_state_write_lock(state_path, operation="body-error"):
            raise ValueError("mutation failed")

    metadata = json.loads(lock_path.read_text(encoding="utf-8"))
    assert metadata["status"] == "released"
    assert metadata["operation"] == "body-error"

    # The released lock is re-acquirable after a failed body.
    with scheduler_state_write_lock(state_path, operation="after-error", timeout=0.05):
        pass


def test_with_block_regression_holds_releases_and_yields_lock_path(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    lock_path = tmp_path / "scheduler-state.lock"

    with scheduler_state_write_lock(
        state_path, operation="wrapper-regression"
    ) as yielded:
        assert yielded == lock_path
        metadata = json.loads(lock_path.read_text(encoding="utf-8"))
        assert metadata["status"] == "held"
        assert metadata["operation"] == "wrapper-regression"

    metadata = json.loads(lock_path.read_text(encoding="utf-8"))
    assert metadata["status"] == "released"
    assert metadata["operation"] == "wrapper-regression"


# ---------------------------------------------------------------------------
# Task 1 pins: boundary validation of write-introduced children entries.
# The lock module refuses a write whose write-introduced children entries
# miss required keys; baseline-carried entries are never gating input.
# ---------------------------------------------------------------------------


def _complete_entry(**overrides):
    """A children entry carrying all required keys plus additive members."""
    entry = {
        "automation_id": "automation-test",
        "kind": "execute",
        "target": "docs/history/plans/example.md",
        "created_at": "2026-12-09T08:00:00Z",
        "requested_at": "2026-12-09T08:00:00Z",
        "fire_at": "2026-12-09T09:00:00Z",
        "quota_status": "continue",
        "outcome": "pending",
        "outcome_checked_at": None,
        "progress_mark": None,
        "resume_count": 0,
        "outcome_reason": None,
        "dispatch_plan_sha": "0" * 64,
        "quota_signal": "primary:ok",
        "worktree": "/tmp/example-worktree",
    }
    entry.update(overrides)
    return entry


def test_validate_children_required_keys_complete_write_passthrough():
    introduced = [
        _complete_entry(runtime_id="zcode", session_id="sess-x", note="carry"),
        _complete_entry(automation_id="automation-test-2"),
    ]
    assert validate_children_required_keys(introduced) is None


def test_validate_children_required_keys_refusal_keeps_state_bytes_identical(
    tmp_path,
):
    state_path = tmp_path / "scheduler-state.json"
    state_path.write_text('{"children": []}\n', encoding="utf-8")
    before_bytes = state_path.read_bytes()
    incomplete = _complete_entry()
    del incomplete["requested_at"]
    del incomplete["quota_status"]
    del incomplete["resume_count"]

    with pytest.raises(StateWriteValidationError):
        with scheduler_state_write_lock(state_path, operation="boundary-refusal"):
            introduced = [incomplete]
            # The validation call raises before the caller's atomic replace,
            # so the with-block body never reaches its write.
            validate_children_required_keys(introduced)
            pytest.fail("incomplete write-introduced entry was accepted")

    assert state_path.read_bytes() == before_bytes


def test_validate_children_required_keys_carried_entry_never_gates(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    carried = _complete_entry()
    del carried["requested_at"]
    del carried["quota_status"]
    del carried["resume_count"]
    state_path.write_text(
        json.dumps({"children": [carried]}) + "\n", encoding="utf-8"
    )
    introduced = [_complete_entry(automation_id="automation-test-2")]

    with scheduler_state_write_lock(state_path, operation="carried-entry-witness"):
        state = json.loads(state_path.read_text(encoding="utf-8"))
        # Only the write-introduced entries are passed; the carried entry
        # (baseline drift) is never gating input.
        validate_children_required_keys(introduced)
        state["children"] = state["children"] + introduced
        tmp = state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, state_path)

    landed = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(landed["children"]) == 2
    assert "requested_at" not in landed["children"][0]
    assert landed["children"][1]["automation_id"] == "automation-test-2"


def test_park_write_after_refusal_lands_normally(tmp_path):
    state_path = tmp_path / "scheduler-state.json"
    state_path.write_text('{"children": []}\n', encoding="utf-8")
    incomplete = _complete_entry()
    del incomplete["fire_at"]

    with pytest.raises(StateWriteValidationError):
        with scheduler_state_write_lock(state_path, operation="refused-then-park"):
            validate_children_required_keys([incomplete])

    # The writer's park write introduces no children entry and lands normally.
    with scheduler_state_write_lock(state_path, operation="park-write"):
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["pending_dispatch"] = {
            "kind": "execute",
            "reason": "children-shape-refused",
        }
        tmp = state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, state_path)

    landed = json.loads(state_path.read_text(encoding="utf-8"))
    assert landed["pending_dispatch"]["reason"] == "children-shape-refused"
    assert landed["children"] == []


def test_validation_error_names_entry_index_and_every_missing_key():
    first = _complete_entry()
    second = _complete_entry(automation_id="automation-test-2")
    del second["requested_at"]
    del second["quota_status"]
    del second["resume_count"]

    with pytest.raises(StateWriteValidationError) as excinfo:
        validate_children_required_keys([first, second])

    message = str(excinfo.value)
    assert "index 1" in message
    for key in ("requested_at", "quota_status", "resume_count"):
        assert key in message


def test_extra_members_and_non_dict_entries_are_tolerated():
    extra = _complete_entry(
        runtime_id="zcode", session_id="sess-x", note="n", custom_field=7
    )
    assert validate_children_required_keys([extra]) is None
    # Only dict-shaped entries missing required keys refuse; non-dict
    # introduced entries stay tolerated (the report-only verifier owns them).
    assert validate_children_required_keys(
        ["legacy-string-entry", None, 42]
    ) is None
