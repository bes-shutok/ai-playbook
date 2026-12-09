#!/usr/bin/env python3
"""Short, process-visible lock for scheduler-state read/modify/replace writes.

The lock file is stable and must not be deleted: flock ownership is attached
to its open file description. Metadata is diagnostic; the kernel lock decides
whether the state file is held. A process exit releases the lock even if the
metadata still says ``held``.

Use the helper only as a context manager; a bare call never holds the lock::

    with scheduler_state_write_lock(state_path, operation="turn") as lock_path:
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["children"] = mutate(state["children"])
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=state_path.parent, delete=False
        ) as tmp:
            tmp.write(json.dumps(state, indent=2) + "\\n")
            tmp_path = Path(tmp.name)
        os.replace(tmp_path, state_path)

Discarding the manager without entering it is reported loudly: a deletion
guard raises an instructive RuntimeError naming this
reread-mutate-atomic-replace with-block idiom. CPython surfaces that raise
through sys.unraisablehook as an unraisable-exception report on stderr at
collection time: it cannot abort the already-returned call, it does not
change the exit status, and any write performed outside the with-block
still runs unlocked. Treat state-writer stderr as non-optional reading,
especially under stderr-suppressing launchers.
"""

from __future__ import annotations

import errno
import fcntl
import json
import math
import os
import stat
import time
from collections.abc import Iterable
from contextlib import AbstractContextManager, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from types import TracebackType


DEFAULT_LOCK_TIMEOUT_SECONDS = 2.0
LOCK_FILENAME = "scheduler-state.lock"


class StateWriteValidationError(ValueError):
    """Raised when a write-introduced children entry misses required keys.

    The refusal happens before the caller's atomic replace, so the state
    file bytes stay unchanged; the reason names the write-introduced
    entry's index and every missing key so the writer can record that
    reason as its park reason.
    """

    def __init__(self, entry_index: int, missing_keys: Iterable[str]):
        self.entry_index = entry_index
        self.missing_keys = list(missing_keys)
        super().__init__(
            "write-introduced children entry at index {} missing required keys: {}".format(
                entry_index, ", ".join(self.missing_keys)
            )
        )


def validate_children_required_keys(introduced_entries: Iterable[object]) -> None:
    """Refuse a write whose introduced children entries miss required keys.

    Examines only the entries the caller passes as write-introduced;
    baseline-carried entries in the replacement are never gating input
    (the baseline-adjudication rule, state-file.md). Dict-shaped entries
    must carry every key in CHILDREN_REQUIRED_KEYS; additive members and
    non-dict entries are tolerated.
    """
    # lazy import: module load stays decoupled from verifier health; only
    # children-composing writers pay the verifier dependency.
    from scheduler_state_verify import SchedulerStateVerify

    for index, entry in enumerate(introduced_entries):
        if not isinstance(entry, dict):
            continue
        missing = [
            key for key in SchedulerStateVerify.CHILDREN_REQUIRED_KEYS if key not in entry
        ]
        if missing:
            raise StateWriteValidationError(index, missing)


class StateWriteLockTimeout(TimeoutError):
    """Raised when another state writer keeps the lock past the short bound."""

    def __init__(self, lock_path: Path, timeout: float, owner: dict | None):
        self.lock_path = lock_path
        self.timeout = timeout
        self.owner = owner
        detail = ""
        if owner:
            detail = "; last recorded metadata pid={} operation={} since={}".format(
                owner.get("pid", "unknown"),
                owner.get("operation", "unknown"),
                owner.get("started_at", "unknown"),
            )
        super().__init__(
            "scheduler state lock timed out after {:.3f}s at {}{}".format(
                timeout, lock_path, detail
            )
        )


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _read_metadata(lock_path: Path) -> dict | None:
    try:
        value = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _write_metadata(fd: int, metadata: dict) -> None:
    payload = (json.dumps(metadata, sort_keys=True) + "\n").encode("utf-8")
    os.ftruncate(fd, 0)
    os.lseek(fd, 0, os.SEEK_SET)
    view = memoryview(payload)
    while view:
        written = os.write(fd, view)
        view = view[written:]


class _EnteredContextManager:
    """Report loudly when the wrapped manager is discarded without entry.

    The bare-call misuse ``scheduler_state_write_lock(STATE, operation=...)``
    without a ``with`` block builds the manager and runs nothing: the
    generator behind ``@contextmanager`` only starts at ``__enter__``, so the
    lock is never acquired and the caller's write never happens while the
    call looks completed. Deletion of an un-entered wrapper raises the
    instructive error below, which surfaces as an unraisable-exception report
    on stderr at collection time: the report cannot abort the
    already-returned call or change its exit status, and writes made outside
    the with-block still run unlocked.
    """

    def __init__(self, inner: AbstractContextManager[Path]) -> None:
        self._inner = inner
        self._entered = False

    def __enter__(self) -> Path:
        self._entered = True
        return self._inner.__enter__()

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None:
        return self._inner.__exit__(exc_type, exc_value, traceback)

    def __del__(self) -> None:
        if not self._entered:
            raise RuntimeError(
                "scheduler_state_write_lock was called without a with-block: "
                "the lock was never held, and any write made outside the "
                "with-block runs unlocked; this report does not stop "
                "execution. Keep the reread-mutate-atomic-replace body "
                "inside 'with scheduler_state_write_lock(state_path, "
                "operation=...) as lock_path:'"
            )


def scheduler_state_write_lock(
    state_path: str | os.PathLike[str],
    *,
    operation: str,
    timeout: float = DEFAULT_LOCK_TIMEOUT_SECONDS,
) -> AbstractContextManager[Path]:
    """Hold the scheduler-state lock across the final reread and atomic write.

    Keep the protected body to the state reread, mutation, and replacement.
    Long surveys, model work, and scheduling calls must happen outside it.
    On timeout, raise without permitting the caller to write.

    The helper is a context manager, not a plain writer function; see the
    module docstring for the with-block idiom every caller must follow and
    for the unraisable bare-call report the wrapper surfaces when the
    manager is discarded un-entered.
    """
    return _EnteredContextManager(
        _scheduler_state_write_lock(state_path, operation=operation, timeout=timeout)
    )


@contextmanager
def _scheduler_state_write_lock(
    state_path: str | os.PathLike[str],
    *,
    operation: str,
    timeout: float = DEFAULT_LOCK_TIMEOUT_SECONDS,
):
    """Acquire the lock, yield the lock path, release in the finally block."""
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not math.isfinite(timeout)
        or timeout < 0
        or timeout > DEFAULT_LOCK_TIMEOUT_SECONDS
    ):
        raise ValueError("timeout must be finite and between 0 and 2 seconds")
    state_path = Path(state_path).expanduser()
    state_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = state_path.parent / LOCK_FILENAME
    fd = os.open(
        lock_path,
        os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW,
        0o600,
    )
    acquired = False
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise OSError(errno.EPERM, "scheduler state lock is not a regular file", lock_path)
        if info.st_uid != os.geteuid() or info.st_nlink != 1:
            raise OSError(errno.EPERM, "scheduler state lock has unsafe ownership or links", lock_path)
        os.fchmod(fd, 0o600)
        deadline = time.monotonic() + timeout
        first_attempt = True
        while True:
            if not first_attempt and time.monotonic() >= deadline:
                raise StateWriteLockTimeout(
                    lock_path, timeout, _read_metadata(lock_path)
                )
            first_attempt = False
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
                if time.monotonic() >= deadline:
                    owner = _read_metadata(lock_path)
                    fcntl.flock(fd, fcntl.LOCK_UN)
                    acquired = False
                    raise StateWriteLockTimeout(lock_path, timeout, owner)
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN):
                    raise
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise StateWriteLockTimeout(
                        lock_path, timeout, _read_metadata(lock_path)
                    )
                time.sleep(min(0.025, remaining))

        started_at = _utc_now()
        _write_metadata(
            fd,
            {
                "status": "held",
                "pid": os.getpid(),
                "operation": operation,
                "started_at": started_at,
            },
        )
        yield lock_path
    finally:
        if acquired:
            try:
                _write_metadata(
                    fd,
                    {
                        "status": "released",
                        "pid": os.getpid(),
                        "operation": operation,
                        "started_at": started_at,
                        "released_at": _utc_now(),
                    },
                )
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
