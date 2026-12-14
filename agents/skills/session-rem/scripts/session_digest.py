#!/usr/bin/env python3
"""Session digest reader for the session-rem skill.

Reads every agent's session store through per-store adapters, filters a
pinned window, and writes one day folder with three files: digest.md (the
reading surface), records.jsonl (one common session record per line), and
coverage.json (the coverage lines as data).

Contracts this module owns:

- Exit codes: 0 for a completed run (also with missing stores, skipped
  sessions, or an empty window), 1 for a genuine defect (an unexpected
  failure, an unwritable output root, or a refused output root), 2 for bad
  arguments.
- The output root is refused (exit 1, before any write) when it lies inside
  a git repository whose rules do not ignore it; outside any repository the
  write proceeds. The test is git's own: git check-ignore, asked about a
  file path under the day folder so directory-only ignore rules behave as
  git behaves toward the files the run actually writes.
- The day-folder and monthly-report files are written by replace (a temp
  file plus os.replace), never in place; a failed run leaves no partial
  folder, and a failed rerun restores the previous files byte-identical.
- Stores are opened read-only by the adapters. A missing store, an
  unreadable store, a store with no sessions in the window, and records
  of unrecognized shape are coverage lines, never errors. Dropped
  sessions split across truthful phrases: `N sessions skipped on
  unrecognized shape` for record-shape drift, `N sessions not readable`
  for environmental failures (a permission-locked or vanished entry, a
  stat failure, a directory where a file is expected, a per-session
  locked store), and `store unreadable at <path>` when a whole store
  cannot be read, including a ZCode store whose session-table SELECT
  fails. An environmental failure never makes the run fatal.
- Caps: a per-record ceiling of 64 KB (a larger record is skipped and
  counted, never cut) and head-and-tail caps of at most 20 first and 20
  last messages per session, each cut to 2,000 characters. The message
  chain trims while it accumulates (the cap_messages bytes, computed by
  BoundedChain), and the ZCode transcript rows stream, so one giant
  session of many records cannot make peak memory scale with the
  session (asks, commands, and failures stay proportional to session
  activity by the output contract); a single giant record still
  materializes whole (str plus its encoded bytes) before its ceiling
  check, and a message's many small parts join into one string before
  the per-message cut; the ZCode record documents both residuals.

All three store adapters and the monthly distill pass are installed.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import shlex
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import tomllib
import uuid
from collections import deque
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Sequence

# caps
RECORD_CEILING_BYTES = 64 * 1024
HEAD_MESSAGES = 20
TAIL_MESSAGES = 20
MESSAGE_CHARS = 2000
HEAD_TAIL_TOTAL = HEAD_MESSAGES + TAIL_MESSAGES

AGENT_ORDER = ("zcode", "codex", "claude-code")

DEFAULT_ZCODE_STORE = Path.home() / ".zcode" / "cli" / "db" / "db.sqlite"
DEFAULT_CODEX_DIR = Path.home() / ".codex" / "sessions"
DEFAULT_CLAUDE_DIR = Path.home() / ".claude" / "projects"

# per store: the flag name on the parser, the facts key, the built-in default
STORE_SPECS = {
    "zcode": {"flag": "zcode_db", "facts_key": "session_store_path", "default": DEFAULT_ZCODE_STORE},
    "codex": {"flag": "codex_dir", "facts_key": "codex_sessions_dir", "default": DEFAULT_CODEX_DIR},
    "claude-code": {"flag": "claude_dir", "facts_key": "claude_projects_dir", "default": DEFAULT_CLAUDE_DIR},
}

DEFAULT_OUT_ROOT = Path(".ai-playbook") / "metrics"  # anchored at the repository root
OUT_ROOT_FACTS_KEY = "metrics_dir"
FACTS_RELATIVE = Path(".ai-playbook") / "facts.md"
DIGEST_DIR_NAME = "session-rem"
DIGEST_LOCK_NAME = "digest.lock"
PROFILES_DIR_NAME = "profiles"

# The adapter callable per store: (path, start, end) -> (records,
# child_runs, skipped, oversize, not_readable). All three adapters
# install themselves below; a None value means no adapter is installed
# and the store reports "adapter not installed".
ADAPTERS: dict[str, Callable | None] = {"zcode": None, "codex": None, "claude-code": None}


class UsageError(Exception):
    """Bad arguments; the exit contract maps this to exit 2."""


class DigestError(Exception):
    """A genuine defect; the exit contract maps this to exit 1."""


# ---------------------------------------------------------------------------
# caps


def cut_message(text: str) -> str:
    """Cut one message to the per-message character cap."""
    if len(text) <= MESSAGE_CHARS:
        return text
    return text[:MESSAGE_CHARS]


def cap_messages(messages: Sequence[str]) -> tuple[list[str], list[str], int]:
    """Apply the head-and-tail caps to a session's messages.

    Returns (head, tail, dropped): at most the first 20 and the last 20
    messages, each cut to 2,000 characters. A session of 40 messages or
    fewer comes back as the head list alone, so a card prints every message
    once; a longer session drops its middle messages, and dropped counts
    them. This function stays the byte-contract owner: BoundedChain below
    computes exactly these bytes while a chain grows.
    """
    texts = [cut_message(message) for message in messages]
    if len(texts) <= HEAD_TAIL_TOTAL:
        return texts, [], 0
    dropped = len(texts) - HEAD_TAIL_TOTAL
    return texts[:HEAD_MESSAGES], texts[-TAIL_MESSAGES:], dropped


class BoundedChain:
    """Accumulates one session's message chain under the head-and-tail caps.

    The byte contract stays with cap_messages: append() cuts each message
    on arrival and keeps at most the first 40 cut texts plus a rolling
    last-20 window, and cap() returns exactly what cap_messages returns
    for the same messages in the same order. Because the trimming happens
    while the chain grows, peak retained text stays bounded by the caps
    instead of scaling with the session.
    """

    def __init__(self):
        self._head: list = []
        self._tail: deque = deque(maxlen=TAIL_MESSAGES)
        self._count = 0

    def append(self, text: str) -> None:
        """One uncut message text: cut on arrival, windowed in place."""
        self._count += 1
        cut = cut_message(text)
        self._tail.append(cut)
        if self._count <= HEAD_TAIL_TOTAL:
            self._head.append(cut)
        elif self._count == HEAD_TAIL_TOTAL + 1:
            del self._head[HEAD_MESSAGES:]  # freeze the head at the first 20

    def cap(self) -> tuple[list, list, int]:
        """The cap_messages tuple for the messages appended so far."""
        if self._count <= HEAD_TAIL_TOTAL:
            return list(self._head), [], 0
        return list(self._head), list(self._tail), self._count - HEAD_TAIL_TOTAL


def over_record_ceiling(size_bytes: int) -> bool:
    """A record of exactly the ceiling still reads; one byte more is skipped."""
    return size_bytes > RECORD_CEILING_BYTES


# ---------------------------------------------------------------------------
# timestamps


def parse_timestamp(text: str) -> datetime:
    """Parse an ISO 8601 timestamp; a missing zone reads as UTC."""
    raw = text.strip()
    if raw.endswith(("Z", "z")):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        raise UsageError(f"not an ISO 8601 timestamp: {text!r}") from None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def format_utc(moment: datetime) -> str:
    """Canonical UTC ISO string; record start and end use this shape."""
    return moment.astimezone(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# common session record


# Persisted common session record keys, in the Terms order. A merged Claude
# Code record adds the optional key earlier_endings after them (to_json_dict).
RECORD_KEYS = (
    "agent",
    "session_id",
    "parent_id",
    "project_dir",
    "start",
    "end",
    "asks",
    "last_outcome",
    "tool_failures",
    "turn_count",
    "commands",
    "head_text",
    "tail_text",
)


@dataclass
class SessionRecord:
    """One session in the common shape, whatever store it came from.

    start and end are UTC ISO 8601 strings. asks, commands, tool_failures,
    head_text, and tail_text are JSON-ready lists; the adapter capped the
    message lists through the accumulation cap (the cap_messages bytes,
    computed during growth) and skipped whole records over the per-record
    ceiling before building this record. earlier_endings is set only by the
    Claude Code merge; to_json_dict adds its key only when the list is not empty.
    record_identity is the Claude Code scan's internal per-file record
    identity, held only for the merge pass; to_json_dict never emits it.
    """

    agent: str
    session_id: str
    parent_id: str | None = None
    project_dir: str | None = None
    start: str = ""
    end: str = ""
    asks: list = field(default_factory=list)
    last_outcome: str | None = None
    tool_failures: list = field(default_factory=list)
    turn_count: int = 0
    commands: list = field(default_factory=list)
    head_text: list = field(default_factory=list)
    tail_text: list = field(default_factory=list)
    codex_failure_classes: list[str] = field(default_factory=list)  # aligned with tool_failures
    # Endings of merged Claude Code transcript files other than the latest one.
    earlier_endings: list = field(default_factory=list)
    # Per-file record identity the Claude Code scan collects to link copied
    # history (the records' uuids and the tool_result tool call ids); internal
    # to the reader pass, never serialized, printed, or persisted.
    record_identity: set = field(default_factory=set)
    # Claude session IDs absorbed by a continuation merge; internal only.
    source_session_ids: set = field(default_factory=set)
    sources: list[str] = field(default_factory=list)

    def to_json_dict(self) -> dict:
        data = {key: getattr(self, key) for key in RECORD_KEYS}
        if self.earlier_endings:
            data["earlier_endings"] = self.earlier_endings
        if self.sources:
            data["sources"] = self.sources
        return data


@dataclass
class StoreOutcome:
    """What one store contributed: its records and its coverage facts.

    oversize counts records skipped for being over the per-record ceiling,
    kept apart from skipped, which counts sessions dropped for an
    unrecognized shape, and from not_readable, which counts sessions
    dropped to environmental failures (a permission-locked or vanished
    entry, a stat failure, a directory where a file is expected, a
    per-session locked store); the three phrases never fold into one line
    word.
    """

    agent: str
    path: Path
    records: list = field(default_factory=list)
    listed: int = 0
    child_runs: int = 0
    skipped: int = 0
    oversize: int = 0
    not_readable: int = 0
    missing: bool = False
    unreadable: bool = False
    no_adapter: bool = False
    degraded: list = field(default_factory=list)
    window_start: datetime | None = None

    def line(self) -> str:
        if self.no_adapter:
            return f"{self.agent}: adapter not installed"
        if self.missing:
            return f"{self.agent}: store missing at {self.path}"
        if self.unreadable:
            return f"{self.agent}: store unreadable at {self.path}"
        parts = []
        if self.listed:
            parts.append(f"{self.listed} sessions listed")
        elif not self.skipped and not self.oversize and not self.not_readable:
            parts.append("0 sessions in window")
        if self.child_runs:
            parts.append(f"{self.child_runs} child runs counted")
        if self.oversize:
            parts.append(f"{self.oversize} records skipped on size")
        if self.skipped:
            parts.append(f"{self.skipped} sessions skipped on unrecognized shape")
        if self.not_readable:
            parts.append(f"{self.not_readable} sessions not readable")
        parts.extend(self.degraded)
        return f"{self.agent}: " + ", ".join(parts)

    def as_coverage(self) -> dict:
        if self.missing:
            status = "missing"
        elif self.no_adapter:
            status = "no_adapter"
        elif self.unreadable:
            status = "unreadable"
        else:
            status = "ok"
        return {
            "agent": self.agent,
            "path": str(self.path),
            "status": status,
            "listed": self.listed,
            "child_runs": self.child_runs,
            "skipped": self.skipped,
            "not_readable": self.not_readable,
            "oversize": self.oversize,
            "line": self.line(),
        }


class _StoreUnreadable(Exception):
    """A whole store could not be opened: a corrupt database file, a store
    path that is not the kind its adapter expects (a file where a folder
    is expected), or a folder or file the process cannot read. The
    adapters raise it and read_store turns it into the store's own
    coverage line."""


def read_store(agent: str, path: Path, reader, start: datetime, end: datetime,
               notes: list | None = None) -> StoreOutcome:
    """Read one store through its adapter, never failing for absent data.

    reader is the adapter callable (path, start, end) -> (records,
    child_runs, skipped, oversize, not_readable); None means no adapter is
    installed for the store. An adapter that raises _StoreUnreadable
    becomes the store's "store unreadable" coverage line; any other
    adapter failure is a genuine defect and propagates.
    """
    if reader is None:
        return StoreOutcome(agent=agent, path=path, no_adapter=True)
    if not path.exists():
        return StoreOutcome(agent=agent, path=path, missing=True)
    kwargs = {"notes": notes} if notes is not None else {}
    try:
        records, child_runs, skipped, oversize, not_readable = reader(path, start, end, **kwargs)
    except _StoreUnreadable:
        return StoreOutcome(agent=agent, path=path, unreadable=True)
    return StoreOutcome(
        agent=agent,
        path=path,
        records=list(records),
        listed=sum(record.parent_id is None for record in records),
        child_runs=int(child_runs),
        skipped=int(skipped),
        oversize=int(oversize),
        not_readable=int(not_readable),
        degraded=list(notes) if notes else [],
    )


def _scan_files(root: Path, pattern: str) -> list[Path]:
    """List matching files recursively, preserving whole-store scan failures."""
    root = Path(root)
    if not root.is_dir():
        raise _StoreUnreadable(f"not a directory: {root}")
    found = []
    try:
        pending = [root]
        while pending:
            directory = pending.pop()
            with os.scandir(directory) as entries:
                for entry in entries:
                    matches = Path(entry.name).match(pattern)
                    try:
                        is_directory = entry.is_dir(follow_symlinks=False)
                        is_file = entry.is_file(follow_symlinks=False)
                    except OSError:
                        if matches:
                            # The name is listable but its metadata is not;
                            # let the adapter count this one entry unreadable.
                            found.append(Path(entry.path))
                            continue
                        raise _StoreUnreadable(f"cannot inspect entries in {directory}") from None
                    if matches and (is_file or entry.is_symlink() or is_directory):
                        # Keep suspicious matching entries for the adapter's
                        # per-session unreadable accounting (including dangling
                        # links and directories where a transcript file belongs).
                        found.append(Path(entry.path))
                    if is_directory:
                        pending.append(Path(entry.path))
    except OSError:
        raise _StoreUnreadable(f"cannot scan {root}") from None
    return sorted(found)


# ---------------------------------------------------------------------------
# ZCode adapter (one SQLite database)


class _ZcodeShapeError(Exception):
    """A ZCode record no longer matches the shape the adapter expects."""


# The part kinds the ZCode store carries; anything else is a shape change.
ZCODE_PART_TYPES = frozenset(
    {"tool", "text", "reasoning", "step-start", "step-finish", "timeline", "compaction"}
)


def _epoch_ms(moment: datetime) -> int:
    """A UTC moment as epoch milliseconds, the ZCode store's time unit."""
    return int((moment - datetime(1970, 1, 1, tzinfo=timezone.utc)) // timedelta(milliseconds=1))


def _ms_to_utc(value: int) -> str:
    """Epoch milliseconds back to the canonical UTC ISO string."""
    return format_utc(datetime.fromtimestamp(value / 1000, tz=timezone.utc))


def _open_zcode_readonly(path: Path) -> sqlite3.Connection:
    """Open the store read-only through a SQLite URI.

    mode=ro, never immutable=1: a live store may carry a write-ahead log,
    and immutable=1 would hide it.
    """
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


_TOOL_RATE_LIMIT_RE = re.compile(r"^\[(1302|1308)\]\[(.*?)\](?:\[[^\]]*\])?$")


def _collapse_digit_runs(text: str) -> str:
    return re.sub(r"[0-9]+", "<n>", text)


def _classify_tool_message(message: str) -> str:
    """The friction normalizer contract, local: recognized Agent rate-limit
    bracketed forms keep their provider code and digit-collapsed description
    (request id dropped); the caller's substring and code arms layer above."""
    collapsed = " ".join(str(message).split()).lower()
    match = _TOOL_RATE_LIMIT_RE.match(collapsed)
    if match:
        code, description = match.group(1), match.group(2)
        return f"[{code}][{_collapse_digit_runs(description)}]"
    return _collapse_digit_runs(collapsed)


def _classify_tool_row(tool, cancelled_by_user, error_type, error_code, error_message):
    """One tool_usage error row -> the bounded recognized class."""
    if cancelled_by_user == 1 or error_type == "tool_cancelled":
        return "cancelled"
    if error_message:
        bracketed = _TOOL_RATE_LIMIT_RE.match(" ".join(str(error_message).split()).lower())
        if bracketed:
            return _classify_tool_message(error_message)
        lowered = " ".join(str(error_message).split()).lower()
        if "modified since read" in lowered:
            return "stale-read"
        if "has not been read" in lowered or "not been read yet" in lowered:
            return "not-read"
        if ("string to replace not found" in lowered or "multiple matches found" in lowered
                or "matches of the string to replace" in lowered):
            return "replace-no-match"
    if error_code is not None and str(error_code) in ("1302", "1308"):
        return f"[{error_code}][provider-limit]"
    return "unknown"


def _zcode_record(conn, sid, directory, created, updated, last_outcome, oversize_box, tool_rows=()):
    """One session's common record from its transcript rows.

    Streams the session's transcript: the message rows iterate one row at
    a time over a database cursor, and each message's parts arrive through
    one bounded per-message SELECT named by the session and message
    identifiers (each read names the session identifier; no whole-session
    rows list, no whole-session parts dictionary), so peak memory stops
    scaling with the session's row or part set for the many-small-record
    class. The single-giant-record residual stands: a record is measured
    against the per-record ceiling only after it exists twice (the cursor
    materializes the full text as str and the ceiling check encodes a
    second full-sized bytes copy), so one record near the store's length
    cap can pass the memory guard's ceiling before the verdict. One
    residual stands beside it: a message's text parts join into one
    string before the per-message cut, so a session whose many small
    parts all attach to one message peaks near twice that message's
    total text.
    The per-message part SELECT is a point lookup only where the store
    indexes part(message_id); on a store indexed by session_id only,
    read cost grows with messages times parts. The observed live store
    carries part_message_id_id_idx, so the shipped daily pass keeps its
    point lookup. oversize_box[0] counts the parts whose serialized form
    is over the per-record ceiling, a count that survives a later shape
    error in the same session. Streaming scopes the reads: parts of
    messages after the first raise, and part rows with no message row,
    are never read and never count. Raises _ZcodeShapeError when any
    record of the session does not match.
    """
    asks: list = []
    failures: list = []
    for (tool_name, cancelled, error_type, error_code, error_message) in tool_rows:
        failures.append(
            f"{tool_name}: {_classify_tool_row(tool_name, cancelled, error_type, error_code, error_message)}"
        )
    turn_count = 0
    chain = BoundedChain()
    message_rows = conn.execute(
        "SELECT id, time_created, data FROM message WHERE session_id = ?"
        " ORDER BY time_created, id",
        (sid,),
    )
    for message_id, _time, message_data in message_rows:
        if not isinstance(message_data, str):
            raise _ZcodeShapeError(f"message data is not text in session {sid}")
        try:
            message = json.loads(message_data)
        except ValueError:
            raise _ZcodeShapeError(f"message data is not JSON in session {sid}") from None
        role = message.get("role") if isinstance(message, dict) else None
        if role not in ("user", "assistant"):
            raise _ZcodeShapeError(f"message role unrecognized in session {sid}")
        pieces: list = []
        part_rows = conn.execute(
            "SELECT time_created, data FROM part WHERE session_id = ? AND message_id = ?"
            " ORDER BY time_created, id",
            (sid, message_id),
        )
        for _part_time, part_data in part_rows:
            if not isinstance(part_data, str):
                raise _ZcodeShapeError(f"part data is not text in session {sid}")
            if over_record_ceiling(len(part_data.encode("utf-8"))):
                oversize_box[0] += 1
                continue
            try:
                part = json.loads(part_data)
            except ValueError:
                raise _ZcodeShapeError(f"part data is not JSON in session {sid}") from None
            if not isinstance(part, dict) or "type" not in part:
                raise _ZcodeShapeError(f"part shape unrecognized in session {sid}")
            kind = part["type"]
            if kind == "text":
                text = part.get("text")
                if not isinstance(text, str):
                    raise _ZcodeShapeError(f"text part without text in session {sid}")
                pieces.append(text)
            elif kind == "tool":
                tool = part.get("tool")
                state = part.get("state")
                status = state.get("status") if isinstance(state, dict) else None
                if not isinstance(tool, str) or not isinstance(status, str):
                    raise _ZcodeShapeError(f"tool part without tool or status in session {sid}")
                # failure evidence surfaces solely through tool_usage now
            elif kind in ZCODE_PART_TYPES:
                pass  # reasoning, step, and bookkeeping parts carry no message text
            else:
                raise _ZcodeShapeError(f"part type {kind!r} unrecognized in session {sid}")
        text = "".join(pieces)
        if role == "user":
            if message.get("synthetic"):
                continue  # a synthetic user message is bookkeeping, not an ask
            turn_count += 1
            if text:
                asks.append(cut_message(text))
        if text:
            chain.append(text)
    head, tail, _ = chain.cap()
    record = SessionRecord(
        agent="zcode",
        session_id=str(sid),
        parent_id=None,
        project_dir=directory,
        start=_ms_to_utc(created),
        end=_ms_to_utc(updated),
        asks=asks,
        last_outcome=last_outcome,
        tool_failures=failures,
        turn_count=turn_count,
        commands=[],
        head_text=head,
        tail_text=tail,
    )
    return record


def read_zcode(path: Path, start: datetime, end: datetime, notes: list | None = None) -> tuple[list, int, int, int, int]:
    """ZCode store adapter: (path, start, end) -> (records, child_runs,
    skipped, oversize, not_readable).

    The store is one SQLite database opened read-only. A session is listed
    when its [time_created, time_updated] span meets the window; a child
    run (a parent_id, or the subagent_child task type) is counted and its
    transcript is read for its short card. Every transcript read names a session
    identifier, so no session outside the selection has a row read. The
    per-session reads stream: message rows iterate over a cursor and each
    message's parts arrive through one bounded per-message SELECT, and the
    message chain trims as it accumulates, so one giant session of many
    small records cannot make peak memory scale with the session's rows
    or parts (a single giant record still materializes whole before its
    ceiling check, and a message's many small parts join into one string
    before the per-message cut; see the module contract). A session
    whose records no longer match the shape is skipped and counted, never
    fatal. A session the store would not serve (a
    per-session sqlite3.OperationalError, such as a locked store) is
    counted as not readable, never fatal, and its already-counted oversize
    parts survive. The windowed session SELECT failing raises
    _StoreUnreadable so the whole store degrades to its store-unreadable
    line. A whole-store open failure (a file that is not a database, or a
    store file the process cannot read) raises _StoreUnreadable.
    """
    records: list = []
    child_runs = 0
    skipped = 0
    oversize = 0
    not_readable = 0
    try:
        conn = _open_zcode_readonly(path)
    except (sqlite3.DatabaseError, OSError):
        raise _StoreUnreadable(f"cannot open {path}") from None
    try:
        try:
            sessions = conn.execute(
                "SELECT id, parent_id, task_type, directory, time_created, time_updated,"
                " last_outcome FROM session"
                " WHERE time_created < ? AND time_updated >= ?"
                " ORDER BY time_created, id",
                (_epoch_ms(end), _epoch_ms(start)),
            ).fetchall()
        except sqlite3.OperationalError:
            # The session table itself cannot be read (a locked store, a
            # lost column): the whole store degrades to its
            # store-unreadable line, never a silent empty window.
            raise _StoreUnreadable(f"cannot read the session table in {path}") from None
        except sqlite3.DatabaseError:
            # a file that is not a database announces itself at the first read
            raise _StoreUnreadable(f"cannot open {path}") from None
        for sid, parent_id, task_type, directory, created, updated, last_outcome in sessions:
            is_child = parent_id is not None or task_type == "subagent_child"
            if is_child:
                child_runs += 1
            if task_type == "subagent_child" and parent_id is None:
                skipped += 1
                continue
            oversize_box = [0]
            try:
                tool_rows = []
                try:
                    tool_rows = conn.execute(
                        "SELECT tool_name, cancelled_by_user, error_type, error_code,"
                        " error_message FROM tool_usage"
                        " WHERE session_id = ? AND status = 'error' ORDER BY started_at, id",
                        (sid,),
                    ).fetchall()
                except sqlite3.OperationalError as exc:
                    if notes is not None and not any("tool_usage" in n for n in notes):
                        notes.append(
                            f"tool_usage unavailable ({exc}); failure evidence degraded"
                        )
                record = _zcode_record(
                    conn, sid, directory, created, updated, last_outcome, oversize_box,
                    tool_rows,
                )
                if is_child and parent_id is not None:
                    record.parent_id = str(parent_id)
            except sqlite3.OperationalError:
                # the store would not serve this session's reads: one
                # not-readable session, its oversize parts still count
                not_readable += 1
                oversize += oversize_box[0]
                continue
            except _ZcodeShapeError:
                # the session is skipped on shape, but its oversize parts still count
                skipped += 1
                oversize += oversize_box[0]
                continue
            oversize += oversize_box[0]
            records.append(record)
    finally:
        conn.close()
    return records, child_runs, skipped, oversize, not_readable


ADAPTERS["zcode"] = read_zcode


# ---------------------------------------------------------------------------
# Codex adapter (one JSON-lines rollout file per session, under dated folders)


class _CodexShapeError(Exception):
    """A Codex rollout record no longer matches the shape the adapter expects."""


# The rollout file name pattern under the sessions folder's YYYY/MM/DD pages.
CODEX_ROLLOUT_GLOB = "rollout-*.jsonl"


def _parse_iso_utc(text):
    """An ISO 8601 timestamp as a UTC moment, or None.

    Shared by the two file-store adapters. A trailing Z and fractional
    seconds both parse; anything else returns None and the caller treats
    the record as an unrecognized shape.
    """
    raw = text.strip()
    if raw.endswith(("Z", "z")):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _codex_content_text(item, path_name):
    """The text of one message item's content list of text items."""
    content = item.get("content")
    if not isinstance(content, list):
        raise _CodexShapeError(f"message item without a content list in {path_name}")
    pieces = []
    for piece in content:
        text = piece.get("text") if isinstance(piece, dict) else None
        if not isinstance(text, str):
            raise _CodexShapeError(f"content item without text in {path_name}")
        pieces.append(text)
    return "".join(pieces)


def _codex_session_record(path, start, end, oversize_box):
    """Stream a rollout, keeping a bounded message chain.

    Count oversized lines without parsing them. Shape errors skip the
    session and preserve the count in oversize_box[0].
    Return (record, in_window), where any timestamp in [start, end) qualifies.
    """
    path_name = path.name
    chain = BoundedChain()
    asks: list = []
    commands: list = []
    failures: list = []
    failure_classes: list[str] = []
    first_moment = None
    last_moment = None
    in_window = False
    outcome = None
    turn_count = 0
    session_id = None
    project_dir = None
    parent_thread_id = None
    first = True
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.rstrip("\r\n")  # newline characters only, never text
            if over_record_ceiling(len(line.encode("utf-8"))):
                oversize_box[0] += 1
                continue
            try:
                record = json.loads(line)
            except ValueError:
                raise _CodexShapeError(f"rollout line is not JSON in {path_name}") from None
            if not isinstance(record, dict):
                raise _CodexShapeError(f"rollout record is not an object in {path_name}")
            kind, stamp = record.get("type"), record.get("timestamp")
            moment = _parse_iso_utc(stamp) if isinstance(stamp, str) else None
            if moment is None and kind in ("session_meta", "event_msg"):
                raise _CodexShapeError(f"rollout record without a usable timestamp in {path_name}")
            if moment is not None:
                if first_moment is None or moment < first_moment:
                    first_moment = moment
                if last_moment is None or moment > last_moment:
                    last_moment = moment
                if start <= moment < end:
                    in_window = True
            payload = record.get("payload")
            if first:
                first = False
                if kind != "session_meta" or not isinstance(payload, dict):
                    raise _CodexShapeError(f"first record is not session_meta in {path_name}")
                session_id = payload.get("id")
                if not isinstance(session_id, str) or not session_id:
                    raise _CodexShapeError(f"session_meta without an id in {path_name}")
                project_dir = payload.get("cwd")
                parent_thread_id = payload.get("parent_thread_id")
                continue
            if kind != "event_msg":
                continue  # other record kinds carry no ask, command, or message text
            if not isinstance(payload, dict):
                raise _CodexShapeError(f"event_msg without a payload object in {path_name}")
            event_type = payload.get("type")
            if event_type == "item_completed":
                item = payload.get("item")
                if not isinstance(item, dict):
                    raise _CodexShapeError(f"item_completed without an item in {path_name}")
                item_type = item.get("type")
                if item_type == "UserMessage":
                    text = _codex_content_text(item, path_name)
                    turn_count += 1
                    if text:
                        asks.append(cut_message(text))
                        chain.append(text)
                elif item_type == "AgentMessage":
                    text = _codex_content_text(item, path_name)
                    if text:
                        chain.append(text)
                elif item_type == "CommandExecution":
                    command = item.get("command")
                    list_command = isinstance(command, list)
                    if list_command and command and all(
                        isinstance(arg, str) for arg in command
                    ):
                        if any(re.search(r"[\r\n\ud800-\udfff]", arg) for arg in command):
                            command = json.dumps(command, ensure_ascii=True)
                        else:
                            command = shlex.join(command)
                    if not isinstance(command, str) or not command:
                        raise _CodexShapeError(f"CommandExecution without a command in {path_name}")
                    commands.append(command)
                    if item.get("status") == "failed":
                        code = item.get("exit_code")
                        if list_command and type(code) is not int:
                            code = None
                        failure_classes.append(f"exit {code}" if type(code) is int else "failed")
                        failures.append(
                            f"{command}: exit {code}" if code is not None else f"{command}: failed"
                        )
                # any other item kind carries no ask, command, or message text
            elif event_type == "task_complete":
                message = payload.get("last_agent_message")
                if isinstance(message, str):
                    outcome = message  # the last task_complete wins
    if session_id is None:
        raise _CodexShapeError(f"no session_meta in {path_name}")  # an empty file
    head, tail, _ = chain.cap()
    record = SessionRecord(
        agent="codex",
        session_id=session_id,
        parent_id=parent_thread_id,
        project_dir=project_dir,
        start=format_utc(first_moment),
        end=format_utc(last_moment),
        asks=asks,
        last_outcome=outcome,
        tool_failures=failures,
        turn_count=turn_count,
        commands=commands,
        head_text=head,
        tail_text=tail,
        codex_failure_classes=failure_classes,
    )
    return record, in_window


def read_codex(path: Path, start: datetime, end: datetime, notes: list | None = None) -> tuple[list, int, int, int, int]:
    """Return records, child_runs, skipped, oversize, and not_readable.

    The store holds one rollout per session in dated subfolders. Files
    modified before the window start are never read. A session is listed
    when any record timestamp is in the window. Count child runs (non-null
    parent_thread_id) separately. Count shape errors and unreadable files
    separately, with any oversized lines already found. An out-of-window
    file contributes neither a listed session nor oversize lines. A store
    path that is not a folder or cannot be scanned raises _StoreUnreadable.
    An optional notes list receives one message per skipped session,
    naming the rollout file and the first mismatching field, record
    kind, or unparseable line; each note rides the store's coverage line.
    """
    records: list = []
    child_runs = 0
    skipped = 0
    oversize = 0
    not_readable = 0
    rollouts = _scan_files(Path(path), CODEX_ROLLOUT_GLOB)
    for rollout in rollouts:
        oversize_box = [0]
        try:
            modified = datetime.fromtimestamp(rollout.stat().st_mtime, tz=timezone.utc)
        except OSError:
            not_readable += 1  # an entry whose own stat fails is one not-readable session
            continue
        if modified < start:
            continue  # modified before the window start: not read at all
        try:
            record, in_window = _codex_session_record(rollout, start, end, oversize_box)
        except _CodexShapeError as exc:
            # the session is skipped on shape, but its oversize lines still count
            if notes is not None:
                notes.append(str(exc))
            skipped += 1
            oversize += oversize_box[0]
            continue
        except OSError:
            # the environment ended the entry: one not-readable session,
            # its oversize lines still count
            not_readable += 1
            oversize += oversize_box[0]
            continue
        if not in_window:
            continue  # an out-of-window file contributes neither listed nor oversize
        oversize += oversize_box[0]
        if record.parent_id is not None:
            child_runs += 1
        records.append(record)
    records.sort(key=lambda record: (record.start, record.session_id))
    return records, child_runs, skipped, oversize, not_readable


ADAPTERS["codex"] = read_codex


# ---------------------------------------------------------------------------
# Claude Code adapter (JSON-lines transcript files, one or more per session, under a folder per project)


class _ClaudeShapeError(Exception):
    """A Claude Code transcript record no longer matches the shape the adapter expects."""


# Every transcript file under the store root: <project>/<file>.jsonl,
# with child-run transcripts also under <project>/subagents/. A copied
# history file can carry a fresh first-record session ID; files whose
# records share record identity merge across session IDs (the Claude
# Code store's own part: only this adapter collects identity).
CLAUDE_TRANSCRIPT_GLOB = "*.jsonl"


def _claude_content_items(message, path_name):
    """The message.content list of one assistant record.

    Anything but a list raises _ClaudeShapeError: an assistant record
    without a content list is an unrecognized shape.
    """
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, list):
        raise _ClaudeShapeError(f"assistant message.content is not a list in {path_name}")
    return content


def _claude_session_record(path, start, end, oversize_box):
    """One transcript file's common record.

    Reads the file line by line, never whole, and the message chain trims
    as it accumulates (BoundedChain), so the retained chain text stops
    scaling with the session. A line over the per-record
    ceiling is skipped and counted into oversize_box[0], never parsed; a
    line that is not JSON, a required record without a usable timestamp, a
    user record without message.content, a user record whose text-only
    content list carries no ask, a user text item without text, and an
    assistant content list holding
    a text item without text or a Bash tool_use without a command all
    raise _ClaudeShapeError, which skips the whole session while the
    oversize lines already counted survive in the box.

    Returns (record, in_window, sidechain); in_window says whether any
    record of the transcript carries a timestamp inside [start, end);
    sidechain says the transcript belongs to a child run: any record
    carrying isSidechain true, or a file under a subagents subfolder.
    The record's record_identity collects the uuid of every record that
    carries one and the tool_use_id of every tool_result item, so files
    sharing copied history link in the merge; it is never serialized.
    """
    path_name = path.name
    chain = BoundedChain()
    asks: list = []
    commands: list = []
    failures: list = []
    identity: set = set()
    first_moment = None
    last_moment = None
    in_window = False
    outcome = None
    turn_count = 0
    session_id = None
    project_dir = None
    sidechain = path.parent.name == "subagents"
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.rstrip("\r\n")  # newline characters only, never text
            if over_record_ceiling(len(line.encode("utf-8"))):
                oversize_box[0] += 1
                continue
            try:
                record = json.loads(line)
            except ValueError:
                raise _ClaudeShapeError(f"transcript line is not JSON in {path_name}") from None
            if not isinstance(record, dict):
                raise _ClaudeShapeError(f"transcript record is not an object in {path_name}")
            record_uuid = record.get("uuid")
            if isinstance(record_uuid, str) and record_uuid:
                identity.add(record_uuid)
            if record.get("isSidechain") is True:
                sidechain = True
            kind, stamp = record.get("type"), record.get("timestamp")
            moment = _parse_iso_utc(stamp) if isinstance(stamp, str) else None
            if moment is None and kind in ("user", "assistant"):
                raise _ClaudeShapeError(f"transcript record without a usable timestamp in {path_name}")
            if moment is not None:
                if first_moment is None or moment < first_moment:
                    first_moment = moment
                if last_moment is None or moment > last_moment:
                    last_moment = moment
                if start <= moment < end:
                    in_window = True
            if session_id is None:
                candidate = record.get("sessionId")
                if isinstance(candidate, str) and candidate:
                    session_id = candidate
            if project_dir is None and isinstance(record.get("cwd"), str):
                project_dir = record["cwd"]
            if kind == "user":
                # A user record's content is the ask string itself, or a
                # list whose text items join into one ask (the ZCode
                # adapter's join idiom) while tool_result items collect
                # their failures; a text-only list whose text items all
                # carry empty text is an unrecognized shape.
                message = record.get("message")
                content = message.get("content") if isinstance(message, dict) else None
                if isinstance(content, str):
                    turn_count += 1
                    if content:
                        asks.append(cut_message(content))
                        chain.append(content)
                elif isinstance(content, list):
                    pieces: list = []
                    has_text_item = False
                    has_tool_result = False
                    for item in content:
                        if not isinstance(item, dict):
                            continue  # an unknown item shape carries nothing
                        item_type = item.get("type")
                        if item_type == "tool_result":
                            has_tool_result = True
                            tool_use_id = item.get("tool_use_id")
                            if isinstance(tool_use_id, str) and tool_use_id:
                                identity.add(tool_use_id)
                            if item.get("is_error") is True:
                                detail = item.get("content")
                                detail_text = detail if isinstance(detail, str) and detail else "error"
                                failures.append(f"{tool_use_id}: {detail_text}")
                        elif item_type == "text":
                            has_text_item = True
                            text = item.get("text")
                            if not isinstance(text, str):
                                raise _ClaudeShapeError(f"text item without text in {path_name}")
                            pieces.append(text)
                    joined = "".join(pieces)
                    if has_text_item and not has_tool_result and not joined:
                        raise _ClaudeShapeError(
                            f"user record text items carry no ask in {path_name}"
                        )
                    if has_text_item:
                        turn_count += 1
                        if joined:
                            asks.append(cut_message(joined))
                            chain.append(joined)
                else:
                    raise _ClaudeShapeError(f"user record without message.content in {path_name}")
            elif kind == "assistant":
                for item in _claude_content_items(record.get("message"), path_name):
                    if not isinstance(item, dict):
                        continue
                    item_type = item.get("type")
                    if item_type == "text":
                        text = item.get("text")
                        if not isinstance(text, str):
                            raise _ClaudeShapeError(f"text item without text in {path_name}")
                        if text:
                            chain.append(text)
                            outcome = text  # the last assistant text wins
                    elif item_type == "tool_use" and item.get("name") == "Bash":
                        tool_input = item.get("input")
                        command = tool_input.get("command") if isinstance(tool_input, dict) else None
                        if not isinstance(command, str) or not command:
                            raise _ClaudeShapeError(f"Bash tool_use without a command in {path_name}")
                        commands.append(command)
                    # thinking and any other item kind carry no message text
            # any other record kind contributes its timestamp only
    if session_id is None or first_moment is None:
        raise _ClaudeShapeError(f"no sessionId or usable timestamp in {path_name}")
    head, tail, _ = chain.cap()
    record = SessionRecord(
        agent="claude-code",
        session_id=path.stem if sidechain else session_id,
        parent_id=session_id if sidechain else None,
        project_dir=project_dir,
        start=format_utc(first_moment),
        end=format_utc(last_moment),
        asks=asks,
        last_outcome=outcome,
        tool_failures=failures,
        turn_count=turn_count,
        commands=commands,
        head_text=head,
        tail_text=tail,
        record_identity=identity,
        source_session_ids={session_id},
    )
    return record, in_window, sidechain


def _ordered_union(lists):
    """Values in order of first appearance, keyed by value and occurrence number.

    A value that repeats at equal counts in several lists counts once at
    that count; the merged count is the largest per-list count, never the sum.
    """
    seen: set = set()
    merged: list = []
    for values in lists:
        counts: dict = {}
        for value in values:
            counts[value] = counts.get(value, 0) + 1
            key = (value, counts[value])
            if key not in seen:
                seen.add(key)
                merged.append(value)
    return merged


def _merge_claude_group(group):
    """One merged record for the (record, path) pairs of one session ID,
    or of one identity-linked group of session IDs: a copied history file
    can carry a fresh first-record session ID, and files sharing record
    identity merge through this same group merge."""
    if len(group) == 1:
        return group[0][0]
    walk = sorted(group, key=lambda pair: (pair[0].start, str(pair[1])))
    records = [pair[0] for pair in walk]
    latest = max(walk, key=lambda pair: (pair[0].end, str(pair[1])))[0]
    first = records[0]

    def ending(record):
        return f"{record.end}: {cut_message(record.last_outcome) if record.last_outcome else '(none)'}"

    latest_text = ending(latest)
    earlier = sorted({(r.end, ending(r)) for r in records if ending(r) != latest_text})
    return SessionRecord(
        agent="claude-code",
        session_id=first.session_id,
        parent_id=None,
        project_dir=next((r.project_dir for r in records if r.project_dir), None),
        start=first.start,
        end=max(r.end for r in records),
        asks=_ordered_union(r.asks for r in records),
        last_outcome=latest.last_outcome,
        tool_failures=_ordered_union(r.tool_failures for r in records),
        turn_count=max(r.turn_count for r in records),
        commands=_ordered_union(r.commands for r in records),
        head_text=first.head_text,
        tail_text=latest.tail_text,
        earlier_endings=[text for _, text in earlier],
        source_session_ids={sid for record in records for sid in (record.source_session_ids or {record.session_id})},
    )


def _merge_claude_sessions(pairs):
    """Group (record, path) pairs by session ID, link the groups whose
    files share record identity (a copied history file can carry a fresh
    first-record session ID; the link is transitive), and merge each
    linked group as one."""
    groups: dict = {}
    for pair in pairs:
        groups.setdefault(pair[0].session_id, []).append(pair)
    keys = list(groups)
    parent = list(range(len(keys)))

    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    # A shared record uuid or tool call id links the first holder's group
    # with this group; records with no collected identity never link.
    seen: dict = {}
    for index, key in enumerate(keys):
        for record, _path in groups[key]:
            for id_ in record.record_identity:
                holder = seen.get(id_)
                if holder is None:
                    seen[id_] = index
                else:
                    parent[find(index)] = find(holder)
    linked: dict = {}
    for index, key in enumerate(keys):
        linked.setdefault(keys[find(index)], []).extend(groups[key])
    return [_merge_claude_group(group) for group in linked.values()]


def read_claude_code(path: Path, start: datetime, end: datetime) -> tuple[list, int, int, int, int]:
    """Claude Code store adapter: (path, start, end) -> (records,
    child_runs, skipped, oversize, not_readable).

    The store is a folder tree with one folder per project holding
    JSON-lines transcript files; a resumed or forked session writes a new
    file that copies the earlier records, so the files of one session ID
    merge into one record (earlier endings kept on it); the copy can also
    carry a fresh first-record session ID, so files whose records share
    record identity (the records' uuid and the tool_result tool_use_id,
    collected during the scan) merge into one record across session IDs;
    that identity stays internal to the reader pass and is never
    serialized. Files are filtered by
    modification time first: a file modified before the window start is
    never read. Among the files read, a session is listed when any of its
    records carries a timestamp inside the window; a child run (records
    carrying isSidechain true, or a transcript under a subagents
    subfolder) is counted, never listed. A transcript whose records no
    longer match the shape is skipped and counted; a transcript the
    environment does not let the adapter read (a permission-locked file, a
    vanished entry whose own stat fails, a directory where a transcript
    file is expected) is counted as not readable; both are never fatal,
    and the oversize lines already counted survive. An out-of-window file
    contributes neither a listed session nor oversize lines. A store path
    that is not a folder, or a folder that cannot be scanned, raises
    _StoreUnreadable.
    """
    pairs: list = []
    child_records: list = []
    child_runs = 0
    skipped = 0
    oversize = 0
    not_readable = 0
    transcripts = _scan_files(Path(path), CLAUDE_TRANSCRIPT_GLOB)
    for transcript in transcripts:
        oversize_box = [0]
        try:
            modified = datetime.fromtimestamp(transcript.stat().st_mtime, tz=timezone.utc)
        except OSError:
            not_readable += 1  # an entry whose own stat fails is one not-readable session
            continue
        if modified < start:
            continue  # modified before the window start: not read at all
        try:
            record, in_window, sidechain = _claude_session_record(transcript, start, end, oversize_box)
        except _ClaudeShapeError:
            # the session is skipped on shape, but its oversize lines still count
            skipped += 1
            oversize += oversize_box[0]
            continue
        except OSError:
            # the environment ended the entry: one not-readable session,
            # its oversize lines still count
            not_readable += 1
            oversize += oversize_box[0]
            continue
        if not in_window:
            continue  # an out-of-window file contributes neither listed nor oversize
        oversize += oversize_box[0]
        if sidechain:
            child_runs += 1
            child_records.append(record)
            continue
        pairs.append((record, transcript))
    records = _merge_claude_sessions(pairs) + child_records
    records.sort(key=lambda record: (record.start, record.session_id))
    return records, child_runs, skipped, oversize, not_readable


ADAPTERS["claude-code"] = read_claude_code


# ---------------------------------------------------------------------------
# facts document and location order


def load_facts(facts_path) -> dict:
    """Parse the opening TOML fence of the gitignored facts document.

    A missing or unreadable file resolves to no facts. A malformed TOML
    block is a genuine configuration defect and raises.
    """
    if facts_path is None:
        return {}
    try:
        text = Path(facts_path).read_text(encoding="utf-8")
    except OSError:
        return {}
    match = re.search(r"```toml\s*\n(.*?)```", text, re.DOTALL)
    if not match:
        return {}
    return tomllib.loads(match.group(1))


def find_repo_root(cwd=None):
    """The repository root of the given directory, or None outside a repo."""
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(cwd) if cwd is not None else None,
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    if completed.returncode != 0:
        return None
    out = completed.stdout.decode("utf-8", errors="replace").strip()
    return Path(out) if out else None


def resolve_facts_path(override, repo_root=None):
    """--facts wins, then the repository facts document, then none."""
    if override:
        return Path(override).expanduser()
    if repo_root is not None:
        candidate = Path(repo_root) / FACTS_RELATIVE
        if candidate.is_file():
            return candidate
    return None


def resolve_location(override, from_facts, default: Path) -> Path:
    """The one resolution rule everywhere: override, facts key, then default."""
    if override:
        return Path(override).expanduser()
    if from_facts:
        return Path(str(from_facts)).expanduser()
    return Path(default).expanduser()


def resolve_store_paths(args, facts: dict) -> dict:
    """Resolve each of the three store paths in the fixed order."""
    resolved = {}
    for agent, spec in STORE_SPECS.items():
        override = getattr(args, spec["flag"], None)
        resolved[agent] = resolve_location(override, facts.get(spec["facts_key"]), spec["default"])
    return resolved


def resolve_out_root(args, facts: dict, repo_root=None) -> Path:
    """--out-root, then the metrics_dir facts key, then the default root.

    A relative root is anchored at the primary checkout when known, else at
    the working directory. Absolute roots are returned unchanged.
    """
    root = resolve_location(getattr(args, "out_root", None), facts.get(OUT_ROOT_FACTS_KEY), DEFAULT_OUT_ROOT)
    if root.is_absolute():
        return root
    anchor = Path.cwd()
    if repo_root is not None:
        try:
            listing = subprocess.run(
                ["git", "worktree", "list", "--porcelain"],
                cwd=str(repo_root), capture_output=True, check=False,
            )
            if listing.returncode == 0:
                first = next((line[9:] for line in listing.stdout.decode("utf-8", errors="replace").splitlines()
                              if line.startswith("worktree ")), None)
                if first:
                    anchor = Path(first)
        except OSError:
            pass
    root = anchor / root
    return root


# ---------------------------------------------------------------------------
# output-root refusal (tracked tree)


def window_stem(window_end: datetime) -> str:
    """The day folder name for a window: its end's UTC instant, YYYY-MM-DDTHHMMSSZ."""
    return window_end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")


def ensure_output_root_allowed(
    out_root: Path,
    window_end: datetime,
    probe_parts: Sequence[str] | None = None,
) -> None:
    """Refuse an output root inside a git repository that does not ignore it.

    The check runs before the first write and raises DigestError naming the
    path when the tree's rules would track what the run writes. The probe
    names the file the run will actually write (the window-stem day folder's
    digest.md, the session-rem watermark, or monthly/<today>/candidates.md
    for distill), so path- or date-specific ignore rules judge the real path.
    Outside any repository the write proceeds.
    """
    target = Path(out_root).expanduser().resolve()
    if probe_parts is None:
        probe = target / DIGEST_DIR_NAME / window_stem(window_end) / "digest.md"
    else:
        probe = target.joinpath(DIGEST_DIR_NAME, *probe_parts)
    try:
        probe = probe.resolve()
    except (OSError, RuntimeError) as exc:
        raise DigestError(f"cannot resolve output path {probe}: {exc}") from None
    try:
        probe.relative_to(target)
    except ValueError:
        raise DigestError(f"refusing output path outside the output root: {probe}") from None
    existing = probe
    while not existing.is_dir() and existing != existing.parent:
        existing = existing.parent
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(existing),
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise DigestError(f"cannot test the output root {target}: {exc}") from None
    if top.returncode != 0:
        return  # outside any repository: proceed
    toplevel = top.stdout.decode("utf-8", errors="replace").strip()
    if not toplevel:
        return
    try:
        check = subprocess.run(
            ["git", "check-ignore", "--", str(probe)],
            cwd=toplevel,
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise DigestError(f"cannot test the output root {target}: {exc}") from None
    if check.returncode == 0:
        return  # ignored by the repository's own rules: proceed
    if check.returncode == 1:
        raise DigestError(f"refusing output root inside a tracked tree: {target}")
    reason = check.stderr.decode("utf-8", errors="replace").strip()
    raise DigestError(f"git check-ignore failed for {target}: {reason}")


@contextmanager
def _digest_output_lock(out_root: Path, check_time: datetime):
    """Serialize session-rem operations that read or write shared output.

    The stable lock file lives beside the watermark. Its path is checked
    before the parent directory or lock file is created. A successful flock
    stays held until the caller finishes. Contention and acquisition errors
    fail before stores or digest state are touched.
    """
    root = Path(out_root).expanduser().resolve()
    ensure_output_root_allowed(root, check_time, probe_parts=(DIGEST_LOCK_NAME,))
    lock_path = root / DIGEST_DIR_NAME / DIGEST_LOCK_NAME
    if lock_path.is_symlink():
        raise DigestError(f"digest lock path must not be a symlink: {lock_path}")
    lock_file = None
    try:
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock_file = lock_path.open("a+", encoding="utf-8")
    except OSError as exc:
        raise DigestError(f"digest lock unavailable at {lock_path}: {exc}") from exc
    try:
        try:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise DigestError(f"digest lock is held by another writer: {lock_path}") from exc
        except OSError as exc:
            raise DigestError(f"digest lock unavailable at {lock_path}: {exc}") from exc
        yield
    finally:
        if lock_file is not None:
            try:
                lock_file.close()
            except OSError as exc:
                print(f"warning: could not close digest lock {lock_path}: {exc}", file=sys.stderr)


# ---------------------------------------------------------------------------
# rendering


def sorted_records(outcomes) -> list:
    """All records in roster order: start time, then agent, then session id.

    Adapters write start in the format_utc shape, so the string order is the
    time order.
    """
    records = [record for outcome in outcomes for record in outcome.records]
    return sorted(records, key=lambda record: (record.start, record.agent, record.session_id))


def _section(lines: list, title: str, items) -> None:
    lines.append("")
    lines.append(f"{title}:")
    if items:
        lines.extend(f"- {item}" for item in items)
    else:
        lines.append("- (none)")


def render_card(record: SessionRecord) -> list:
    lines = [f"### {record.agent} {record.session_id}", ""]
    if record.sources:
        lines.extend([f"- sources: {', '.join(record.sources)}", ""])
    lines.append(f"- project: {record.project_dir or '(none)'}")
    if record.parent_id is not None:
        lines.append(f"- parent: {record.parent_id}")
        lines.append(f"- span: {record.start} .. {record.end}")
        lines.append(f"- outcome: {record.last_outcome or '(none)'}")
        _section(lines, "first ask", record.asks[:1])
        _section(lines, "tool failures", record.tool_failures)
        lines.append("")
        return lines
    lines.append(f"- span: {record.start} .. {record.end}")
    lines.append(f"- turns: {record.turn_count}")
    lines.append(f"- outcome: {record.last_outcome or '(none)'}")
    _section(lines, "asks", record.asks)
    _section(lines, "tool failures", record.tool_failures)
    _section(lines, "commands", record.commands)
    if record.earlier_endings:
        _section(lines, "earlier endings", record.earlier_endings)
    if record.head_text:
        lines.append("")
        lines.append(f"head ({len(record.head_text)} messages):")
        lines.extend(f"- {text}" for text in record.head_text)
    if record.tail_text:
        lines.append("")
        lines.append(f"tail ({len(record.tail_text)} messages):")
        lines.extend(f"- {text}" for text in record.tail_text)
    lines.append("")
    return lines


def render_digest_md(day_date: str, start_text: str, end_text: str, outcomes, held=None, gaps=(), *, records=None) -> str:
    """The reading surface: coverage lines first, then roster and cards."""
    all_records = sorted_records(outcomes) if records is None else records
    roster = [record for record in all_records if record.parent_id is None]
    children_by_parent: dict[tuple[str, str], list[SessionRecord]] = {}
    for child in all_records:
        if child.parent_id is not None:
            children_by_parent.setdefault((child.agent, child.parent_id), []).append(child)
    lines = ["# Session digest", ""]
    lines.append(f"- day: {day_date}")
    lines.append(f"- window: {start_text} .. {end_text}")
    if held:
        lines.append(f"- held: {held}")
    for gap in gaps:
        lines.append(f"- gap: {gap}")
    lines.append("")
    lines.append("## Coverage")
    lines.append("")
    for gap in gaps:
        lines.append(f"gap: {gap}")
    for outcome in outcomes:
        prefix = f"{outcome.path} | " if records is not None else ""
        lines.append(prefix + outcome.line())
    lines.append("")
    lines.append(f"## Sessions ({len(roster)} listed)")
    lines.append("")
    if not roster:
        lines.append("No sessions in the window.")
        lines.append("")
    for record in roster:
        lines.append(f"- {record.start} {record.agent} {record.session_id}")
    signals = friction_signals(roster)
    if signals:
        lines.append("")
        lines.append("## Friction signals")
        lines.append("")
        for tool, cls, count, sessions in signals:
            lines.append(f"- {tool}: {cls} x{count} (sessions: {', '.join(sessions)})")
    for record in roster:
        lines.extend(render_card(record))
        parent_ids = record.source_session_ids or {record.session_id}
        for parent_id in sorted(parent_ids):
            for child in children_by_parent.pop((record.agent, parent_id), []):
                lines.extend(render_card(child))
    for orphan_children in children_by_parent.values():
        for child in orphan_children:
            lines.extend(render_card(child))
    return "\n".join(lines) + "\n"


def friction_signals(roster):
    """Classed failures per tool with class counts and distinct session keys.

    The summary carries only tool, class, count, and session keys: raw error
    text and paths never enter this section."""
    tally: dict = {}
    for record in roster:
        for index, line in enumerate(record.tool_failures):
            if record.agent == "codex":
                tool = "Codex command"
                cls = record.codex_failure_classes[index] if record.codex_failure_classes else "failed"
            else:
                tool, _sep, cls = line.partition(": ")
            if not cls:
                continue
            entry = tally.setdefault((tool, cls), {"count": 0, "sessions": set()})
            entry["count"] += 1
            entry["sessions"].add(record.session_id)
    return [
        (tool, cls, entry["count"], sorted(entry["sessions"]))
        for (tool, cls), entry in sorted(tally.items())
    ]


def render_records_jsonl(outcomes, *, records=None) -> str:
    """One common session record per line, in roster order."""
    lines = [
        json.dumps(record.to_json_dict(), ensure_ascii=False)
        for record in (sorted_records(outcomes) if records is None else records)
    ]
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def render_coverage_json(outcomes, start=None, end=None) -> str:
    """The coverage lines as data, one entry per store."""
    entries = [outcome.as_coverage() for outcome in outcomes]
    if start is not None and end is not None:
        for outcome, entry in zip(outcomes, entries):
            entry["window_start"] = format_utc(outcome.window_start or start)
            entry["window_end"] = format_utc(end)
    return json.dumps(
        entries,
        indent=2,
        ensure_ascii=False,
    ) + "\n"


# ---------------------------------------------------------------------------
# the day folder


def _replace_files(folder: Path, payloads: dict, *, private=False) -> None:
    """Write the named payloads into folder by replace, never in place.

    Each payload is written to a hidden temp sibling and swapped in with
    os.replace; an existing final is first renamed to a hidden `.prev`
    sibling. On a failure the prevs are renamed back, so the previous
    files survive byte-identical, and this run's temps and brand-new
    finals are removed; the folder is removed again when this call created
    it. A failed run therefore leaves no partial folder, and a failed
    rerun leaves the previous state intact. On success the `.prev`
    siblings are deleted.
    """
    existed = folder.is_dir()
    temps: list[tuple[Path, Path]] = []
    prevs: list[tuple[Path, Path]] = []
    fresh: list[Path] = []  # finals that had no previous file before this run
    try:
        folder.mkdir(parents=True, exist_ok=True, mode=0o700 if private else 0o777)
        if private and existed:
            folder.chmod(0o700)
        for name, payload in payloads.items():
            temp = folder / f".{name}.tmp"
            with open(temp, "w", encoding="utf-8") as handle:
                temps.append((temp, folder / name))
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
        for temp, final in temps:
            prev = folder / f".{final.name}.prev"
            if final.exists():
                os.replace(final, prev)
                prevs.append((prev, final))
            else:
                fresh.append(final)
            os.replace(temp, final)
    except BaseException:
        for temp, _ in temps:
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass
        for prev, _final in prevs:
            try:
                os.replace(prev, _final)  # the previous bytes go back in place
            except OSError:
                pass
        for final in fresh:
            try:
                final.unlink(missing_ok=True)
            except OSError:
                pass
        if not existed:
            try:
                folder.rmdir()
            except OSError:
                pass
        raise
    for prev, _ in prevs:
        try:
            prev.unlink(missing_ok=True)
        except OSError:
            pass


def write_day_folder(out_root: Path, folder_name: str, payloads: dict) -> Path:
    """Write the three files into <out_root>/session-rem/<folder_name>/, each by replace.

    folder_name is the window stem run_digest passes. Files are replaced,
    never written in place.

    Callers pass fully rendered payloads; _replace_files owns the rollback
    contract, so a failed run leaves no partial day folder and a failed
    rerun leaves the previous three files byte-identical.
    """
    day_dir = Path(out_root) / DIGEST_DIR_NAME / folder_name
    _replace_files(day_dir, payloads)
    return day_dir


def run_digest(
    out_root: Path,
    start: datetime,
    end: datetime,
    outcomes: Sequence[StoreOutcome],
    start_text: str | None = None,
    end_text: str | None = None,
    held: str | None = None,
    gaps: Sequence[str] = (),
) -> Path:
    """Render and write the day folder for the window; return its path.

    The day folder is <output root>/session-rem/<window stem>/ with
    digest.md, records.jsonl, and coverage.json. The window stem is the
    window end's UTC instant as YYYY-MM-DDTHHMMSSZ, so windows with distinct
    end times never share a folder, and a rerun of the same window replaces
    only its own three files. The digest header keeps the readable UTC date.
    """
    start_text = start_text if start_text is not None else format_utc(start)
    end_text = end_text if end_text is not None else format_utc(end)
    day_date = end.astimezone(timezone.utc).date().isoformat()
    stem = window_stem(end)
    payloads = {
        "digest.md": render_digest_md(day_date, start_text, end_text, outcomes, held=held, gaps=gaps),
        "records.jsonl": render_records_jsonl(outcomes),
        "coverage.json": render_coverage_json(outcomes, start, end),
    }
    folder = write_day_folder(Path(out_root), stem, payloads)
    marker = folder / "consolidated"
    if marker.exists():
        try:
            marker.unlink()
        except OSError as exc:
            raise DigestError(f"cannot remove consolidated marker from {folder}: {exc}") from None
    return folder


def _profile_records(outcomes: Sequence[StoreOutcome]) -> list[SessionRecord]:
    """Choose the latest copy and retain all source paths and parent aliases."""
    chosen: dict[tuple[str, str], SessionRecord] = {}
    paths: dict[tuple[str, str], set[str]] = {}
    parents = {}
    aliases: dict[tuple[str, str], set[str]] = {}
    for outcome in outcomes:
        for record in outcome.records:
            key = (record.agent, record.session_id)
            paths.setdefault(key, set()).add(str(outcome.path))
            aliases.setdefault(key, set()).update(record.source_session_ids or {record.session_id})
            if record.parent_id is not None:
                parents.setdefault(key, record.parent_id)
            previous = chosen.get(key)
            if previous is None or record.end > previous.end:
                chosen[key] = record
    records = [
        replace(record, sources=sorted(paths[key]), source_session_ids=aliases[key],
                parent_id=record.parent_id or parents.get(key))
        for key, record in chosen.items()
    ]
    return sorted(records, key=lambda record: (record.start, record.agent, record.session_id))


def _sync_directory(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish_profiles(
    out_root: Path, start: datetime, end: datetime,
    outcomes: Sequence[StoreOutcome], held: str | None, gaps: Sequence[str],
    *, manual: bool = False,
) -> Path:
    """Publish a complete private directory while the caller holds the lock."""
    publication_id = f"{window_stem(end)}-{uuid.uuid4().hex}"
    namespace = "manual" if manual else PROFILES_DIR_NAME
    root = Path(out_root) / DIGEST_DIR_NAME / namespace
    folder = root / publication_id
    temporary = root / f".{publication_id}.pending"
    names = ("digest.md", "records.jsonl", "coverage.json")
    for name in (*names, "summary.md", "consolidated"):
        ensure_output_root_allowed(out_root, end, (namespace, folder.name, name))
    for name in names:
        ensure_output_root_allowed(out_root, end, (namespace, temporary.name, name))
    records = _profile_records(outcomes)
    payloads = {
        "digest.md": render_digest_md(
            end.date().isoformat(), format_utc(start), format_utc(end),
            outcomes, held=held, gaps=gaps, records=records,
        ),
        "records.jsonl": render_records_jsonl(outcomes, records=records),
        "coverage.json": render_coverage_json(outcomes, start, end),
    }
    root.mkdir(parents=True, exist_ok=True)
    temporary.mkdir(mode=0o700)
    try:
        for name, payload in payloads.items():
            with (temporary / name).open("x", encoding="utf-8") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
        _sync_directory(temporary)
        temporary.rename(folder)
        _sync_directory(root)
        _sync_directory(root.parent)
    except BaseException:
        shutil.rmtree(temporary, ignore_errors=True)
        raise
    return folder


# ---------------------------------------------------------------------------
# monthly distill pass (reads saved day folders only, never raw stores)


DISTILL_WINDOW_DAYS = 30
EVIDENCE_MIN_SESSIONS = 3
EVIDENCE_MIN_DAYS = 2
MAX_SOURCE_QUOTES = 3
SAME_ASK_MIN_CHARS = 40
COMMAND_SEQUENCE_LENGTH = 3
CORRECTION_FOLLOWING_WORDS = 3
COMMAND_PLACEHOLDER = "<arg>"
MONTHLY_DIR_NAME = "monthly"
NON_DAY_FOLDERS = frozenset({MONTHLY_DIR_NAME, "friction-audit"})
CANDIDATE_CLASS_ORDER = {
    "same-ask": 0,
    "command-sequence": 1,
    "correction": 2,
}
CORRECTION_SINGLE_MARKERS = frozenset(
    {"no", "dont", "never", "not", "instead", "stop", "wait", "wrong", "why"}
)

_DAY_FOLDER_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:T(\d{6})Z)?$")
_INTRA_APOSTROPHE_RE = re.compile(r"(?<=\w)['\u2019](?=\w)")
_ALNUM_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)


class _DayFolderError(Exception):
    """One saved day folder inside the distill window could not be read."""


@dataclass(frozen=True)
class _Occurrence:
    """One matched ask, command sequence, or correction in a saved record."""

    day: str
    agent: str
    session_id: str
    quote: str


@dataclass(frozen=True)
class DistillCandidate:
    """One repeated pattern that met the monthly evidence bar."""

    candidate_class: str
    pattern: str
    count: int
    distinct_sessions: int
    distinct_days: int
    agents: tuple[str, ...]
    quotes: tuple[_Occurrence, ...]


def _utc_today() -> date:
    """Today's UTC calendar date."""
    return datetime.now(timezone.utc).date()


def _parse_day_folder_date(name: str) -> date | None:
    """Parse a legacy YYYY-MM-DD or timestamped YYYY-MM-DDTHHMMSSZ folder name
    into its calendar date, or None for any other name."""
    match = _DAY_FOLDER_RE.match(name) if name not in NON_DAY_FOLDERS else None
    if match is None:
        return None
    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def _day_folder_sort_key(name: str) -> tuple[date, str] | None:
    """Sort key for day folders: (date, HHMMSS); a legacy folder sorts below
    any same-date timestamped folder. None for names that are not day folders."""
    folder_date = _parse_day_folder_date(name)
    if folder_date is None:
        return None
    match = _DAY_FOLDER_RE.match(name)
    return (folder_date, match.group(2) or "")


def _saved_window(entry: Path) -> tuple[datetime | None, datetime | None]:
    """Read a saved folder's bounds; legacy folders expose only their end key."""
    try:
        payload = json.loads((entry / "coverage.json").read_text(encoding="utf-8"))
        if isinstance(payload, list) and payload:
            start_text, end_text = payload[0].get("window_start"), payload[0].get("window_end")
            start = _parse_iso_utc(start_text) if isinstance(start_text, str) else None
            end = _parse_iso_utc(end_text) if isinstance(end_text, str) else None
            if start is not None and end is not None:
                return start, end
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    folder_date = _parse_day_folder_date(entry.name)
    if folder_date is None:
        return None, None
    key = _day_folder_sort_key(entry.name)
    if key and key[1]:
        end = datetime.strptime(entry.name, "%Y-%m-%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    else:
        end = datetime.combine(folder_date, datetime.min.time(), tzinfo=timezone.utc)
    return None, end


def _windows_overlap(left, right) -> bool:
    if left[0] is None or left[1] is None or right[0] is None or right[1] is None:
        return True
    return left[0] < right[1] and right[0] < left[1]


def _best_non_overlapping_folders(folders: list[Path]) -> list[Path]:
    """Keep the largest non-overlapping set; prefer later ends on ties.

    Legacy folders have no start bound and therefore conflict with every
    timestamped folder. They compete as single-folder sets against the maximum
    set of bounded windows; later folder ends break equal-cardinality ties.
    """
    bounded = []
    unbounded = []
    for folder in folders:
        bounds = _saved_window(folder)
        (bounded if bounds[0] is not None and bounds[1] is not None else unbounded).append(
            (folder, bounds)
        )

    ordered = sorted(bounded, key=lambda item: (
        item[1][1], item[1][0], _day_folder_sort_key(item[0].name)
    ))
    # Dynamic programming over intervals sorted by end. The score first
    # maximizes the number of retained folders, then prefers later ends and
    # folder keys when two schedules retain the same number.
    best: list[tuple[Path, ...]] = [()]
    for index, (folder, bounds) in enumerate(ordered):
        compatible = 0
        for prior_index in range(index - 1, -1, -1):
            if not _windows_overlap(bounds, ordered[prior_index][1]):
                compatible = prior_index + 1
                break
        include = best[compatible] + (folder,)
        exclude = best[index]

        def score(selection):
            ranked = sorted((
                _saved_window(item)[1], _day_folder_sort_key(item.name)
            ) for item in selection)
            return len(selection), tuple(ranked)

        best.append(max((include, exclude), key=score))
    bounded_best = list(best[-1])

    def score(selection):
        ranked = sorted((
            _saved_window(item)[1], _day_folder_sort_key(item.name)
        ) for item in selection)
        return len(selection), tuple(ranked)

    candidates = [bounded_best, *([item[0]] for item in unbounded)]
    return max(candidates, key=score)


def normalize_text(text: str) -> str:
    """Lowercase text and collapse to space-separated letters and digits."""
    collapsed = _INTRA_APOSTROPHE_RE.sub("", text.lower())
    return " ".join(_ALNUM_WORD_RE.findall(collapsed))


def normalize_command(command: str) -> str:
    """Normalize one command, replacing digit- or slash-bearing tokens."""
    parts: list[str] = []
    for token in command.lower().split():
        if "/" in token or any(ch.isdigit() for ch in token):
            parts.append(COMMAND_PLACEHOLDER)
        else:
            cleaned = normalize_text(token)
            if cleaned:
                parts.append(cleaned)
    return " ".join(parts)


def correction_key(ask: str) -> str | None:
    """Return marker plus next three words when ask opens with a correction marker."""
    words = normalize_text(ask).split()
    if len(words) >= 2 and words[0] == "do" and words[1] == "not":
        marker = "do not"
        rest = words[2:]
    elif words and words[0] in CORRECTION_SINGLE_MARKERS:
        marker = words[0]
        rest = words[1:]
    else:
        return None
    if len(rest) < CORRECTION_FOLLOWING_WORDS:
        return None
    return " ".join([marker, *rest[:CORRECTION_FOLLOWING_WORDS]])


def _single_line_quote(text: str) -> str:
    """Keep a source quote on one report line without altering normal single lines."""
    return " ".join(text.splitlines()).strip()


def _read_day_records(day_entry: Path) -> list[dict]:
    """Read one saved day folder's records.jsonl line by line.

    Raises _DayFolderError when the folder or its records.jsonl is missing,
    unreadable, non-UTF-8, non-JSON, or carries malformed required fields.
    An empty records.jsonl (from an empty-window digest) is valid and
    returns an empty list.
    """
    if not day_entry.is_dir():
        raise _DayFolderError(f"not a directory: {day_entry.name}")
    records_path = day_entry / "records.jsonl"
    if not records_path.is_file():
        raise _DayFolderError(f"missing records.jsonl in {day_entry.name}")
    records: list[dict] = []
    try:
        with open(records_path, "r", encoding="utf-8") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except ValueError:
                    raise _DayFolderError(f"invalid JSON in {day_entry.name}") from None
                if not isinstance(item, dict):
                    raise _DayFolderError(f"non-object record in {day_entry.name}")
                agent = item.get("agent")
                session_id = item.get("session_id")
                if not isinstance(agent, str) or not agent:
                    raise _DayFolderError(f"missing agent in {day_entry.name}")
                if not isinstance(session_id, str) or not session_id:
                    raise _DayFolderError(f"missing session_id in {day_entry.name}")
                if "asks" in item:
                    asks = item["asks"]
                    if not isinstance(asks, list) or not all(isinstance(a, str) for a in asks):
                        raise _DayFolderError(f"malformed asks in {day_entry.name}")
                else:
                    asks = []
                if "commands" in item:
                    commands = item["commands"]
                    if not isinstance(commands, list) or not all(isinstance(c, str) for c in commands):
                        raise _DayFolderError(f"malformed commands in {day_entry.name}")
                else:
                    commands = []
                records.append({
                    "agent": agent,
                    "session_id": session_id,
                    "parent_id": item.get("parent_id"),
                    "start": item.get("start"),
                    "asks": asks,
                    "commands": commands,
                })
    except (OSError, UnicodeDecodeError) as exc:
        raise _DayFolderError(f"cannot read {day_entry.name}: {exc}") from None
    return records


def _collect_distill_candidates(
    day_records: list[tuple[str, list[dict]]], *, distinct_hits: bool = False,
) -> list[DistillCandidate]:
    """Compute the three mechanical candidate classes and apply the evidence bar."""
    buckets: dict[tuple[str, str], list[_Occurrence]] = {}

    def record_hit(
        candidate_class: str,
        pattern: str,
        day: str,
        agent: str,
        session_id: str,
        quote: str,
    ) -> None:
        buckets.setdefault((candidate_class, pattern), []).append(
            _Occurrence(day=day, agent=agent, session_id=session_id, quote=_single_line_quote(quote))
        )

    for day, records in day_records:
        for record in records:
            if record.get("parent_id") is not None:
                continue
            record_day = day
            start_text = record.get("start")
            if isinstance(start_text, str) and len(start_text) >= 10:
                try:
                    record_day = date.fromisoformat(start_text[:10]).isoformat()
                except ValueError:
                    pass
            agent = record["agent"]
            session_id = record["session_id"]
            for ask in record["asks"]:
                norm_ask = normalize_text(ask)
                if len(norm_ask) >= SAME_ASK_MIN_CHARS:
                    record_hit("same-ask", norm_ask, record_day, agent, session_id, ask)
                corr = correction_key(ask)
                if corr is not None:
                    record_hit("correction", corr, record_day, agent, session_id, ask)

            raw_commands = record["commands"]
            if len(raw_commands) >= COMMAND_SEQUENCE_LENGTH:
                norm_commands = [normalize_command(cmd) for cmd in raw_commands]
                for idx in range(len(norm_commands) - COMMAND_SEQUENCE_LENGTH + 1):
                    window_norm = norm_commands[idx : idx + COMMAND_SEQUENCE_LENGTH]
                    if all(window_norm):
                        pattern = " ; ".join(window_norm)
                        quote = " ; ".join(raw_commands[idx : idx + COMMAND_SEQUENCE_LENGTH])
                        record_hit("command-sequence", pattern, record_day, agent, session_id, quote)

    candidates: list[DistillCandidate] = []
    for (candidate_class, pattern), hits in buckets.items():
        if distinct_hits:
            unique_hits: dict[tuple[str, str], _Occurrence] = {}
            for hit in sorted(hits, key=lambda hit: hit.day):
                unique_hits.setdefault((hit.agent, hit.session_id), hit)
            hits = list(unique_hits.values())
        distinct_sessions = len({(hit.agent, hit.session_id) for hit in hits})
        distinct_days = len({hit.day for hit in hits})
        if distinct_sessions < EVIDENCE_MIN_SESSIONS or distinct_days < EVIDENCE_MIN_DAYS:
            continue
        agents = tuple(sorted({hit.agent for hit in hits}))
        ordered_hits = sorted(hits, key=lambda hit: (hit.day, hit.agent, hit.session_id))
        quotes: list[_Occurrence] = []
        seen_sessions: set[tuple[str, str]] = set()
        for hit in ordered_hits:
            session_key = (hit.agent, hit.session_id)
            if session_key in seen_sessions:
                continue
            seen_sessions.add(session_key)
            quotes.append(hit)
            if len(quotes) >= MAX_SOURCE_QUOTES:
                break
        candidates.append(
            DistillCandidate(
                candidate_class=candidate_class,
                pattern=pattern,
                count=len(hits),
                distinct_sessions=distinct_sessions,
                distinct_days=distinct_days,
                agents=agents,
                quotes=tuple(quotes),
            )
        )

    candidates.sort(
        key=lambda cand: (
            -cand.distinct_sessions,
            -cand.distinct_days,
            -cand.count,
            CANDIDATE_CLASS_ORDER.get(cand.candidate_class, 99),
            cand.pattern,
        )
    )
    return candidates


def render_candidates_md(
    report_date: date,
    window_start: date,
    days_covered: int,
    unreadable_days: Sequence[str],
    candidates: Sequence[DistillCandidate],
    superseded_days: Sequence[str] = (),
) -> str:
    """Render the monthly candidates report.

    The days covered line names unreadable day folders and, separately, folders
    skipped because a later folder exists for the same date; the superseded
    wording is omitted when none are superseded.
    """
    covered_line = f"- days covered: {days_covered} of {DISTILL_WINDOW_DAYS}"
    notes = []
    if unreadable_days:
        notes.append(f"unreadable day folders skipped: {', '.join(unreadable_days)}")
    if superseded_days:
        notes.append(
            "overlapping day folders omitted from the largest non-overlapping set: "
            f"{', '.join(superseded_days)}"
        )
    if notes:
        covered_line += f" ({'; '.join(notes)})"
    lines = [
        "# Monthly distill candidates",
        "",
        f"- date: {report_date.isoformat()}",
        f"- window: {window_start.isoformat()} .. {report_date.isoformat()}",
        covered_line,
        "",
        "## Candidates",
        "",
    ]
    if not candidates:
        lines.append("no candidates")
        return "\n".join(lines) + "\n"

    for index, cand in enumerate(candidates, start=1):
        lines.append(f"### {index}. {cand.candidate_class}")
        lines.append("")
        lines.append(f"- class: {cand.candidate_class}")
        lines.append(f"- count: {cand.count}")
        lines.append(f"- distinct sessions: {cand.distinct_sessions}")
        lines.append(f"- distinct days: {cand.distinct_days}")
        lines.append(f"- agents: {', '.join(cand.agents)}")
        lines.append("- quotes:")
        for quote in cand.quotes:
            lines.append(f"  - [{quote.day} | {quote.agent} | {quote.session_id}] {quote.quote}")
        lines.append("")
    return "\n".join(lines) + "\n"


def write_monthly_report(out_root: Path, report_date: str, payload: str, *, private=False) -> Path:
    """Write <out_root>/session-rem/monthly/<report_date>/candidates.md by replace.

    _replace_files owns the rollback contract, so a failed run leaves no
    partial monthly folder and a failed rerun restores the previous report.
    """
    monthly_dir = Path(out_root) / DIGEST_DIR_NAME / MONTHLY_DIR_NAME / report_date
    _replace_files(monthly_dir, {"candidates.md": payload}, private=private)
    return monthly_dir / "candidates.md"


def run_distill(out_root: Path, today: date | None = None) -> Path:
    """Read saved daily records and write a candidates report under the output lock.

    Reads only day folders dated within [today - 29 days, today] (30 calendar
    days), never raw stores. Include all profile publications for the UTC day
    before each exclusive end instant. For legacy reports select non-overlapping
    windows, preferring later window ends and folder keys when set sizes tie.
    Legacy folders without a start bound conflict with every folder and compete
    as single-folder sets. Returns the path to the written candidates.md file.
    """
    report_date = today if today is not None else _utc_today()
    check_time = datetime(report_date.year, report_date.month, report_date.day, tzinfo=timezone.utc)
    with _digest_output_lock(out_root, check_time):
        return _run_distill_locked(out_root, report_date)


def _run_distill_locked(out_root: Path, report_date: date) -> Path:
    """Scan day folders and write the monthly report while holding the lock."""
    window_start = report_date - timedelta(days=DISTILL_WINDOW_DAYS - 1)
    root = Path(out_root) / DIGEST_DIR_NAME
    day_records: list[tuple[str, list[dict]]] = []
    unreadable_days: list[str] = []
    superseded_days: list[str] = []

    if root.is_dir():
        by_date: dict[date, list[Path]] = {}
        for entry in root.iterdir():
            folder_date = _parse_day_folder_date(entry.name)
            if folder_date is None or not (window_start <= folder_date <= report_date):
                continue
            by_date.setdefault(folder_date, []).append(entry)
        for folder_date in sorted(by_date):
            ordered = sorted(by_date[folder_date], key=lambda entry: _day_folder_sort_key(entry.name))
            selected = _best_non_overlapping_folders(ordered)
            for candidate in ordered:
                if candidate in selected:
                    continue
                winners = [item for item in selected if _windows_overlap(
                    _saved_window(candidate), _saved_window(item)
                )]
                if winners:
                    superseded_days.append(candidate.name)
            for folder in sorted(selected, key=lambda item: _day_folder_sort_key(item.name)):
                try:
                    records = _read_day_records(folder)
                except _DayFolderError:
                    unreadable_days.append(folder.name)
                    continue
                day_records.append((folder.name, records))
        unreadable_days.sort()
        superseded_days.sort()

    profile_root = root / PROFILES_DIR_NAME
    profile_days = set()
    legacy_count = len(day_records)
    profiles_found = False
    if profile_root.is_dir():
        for folder in sorted(profile_root.iterdir()):
            stem, _, suffix = folder.name.rpartition("-")
            if not re.fullmatch(r"[a-f0-9]{32}", suffix):
                continue
            folder_date = _parse_day_folder_date(stem)
            if folder_date and stem.endswith("T000000Z"):
                folder_date -= timedelta(days=1)
            if folder_date is None or not (window_start <= folder_date <= report_date):
                continue
            profiles_found = True
            try:
                records = _read_day_records(folder)
            except _DayFolderError:
                unreadable_days.append(str(folder.relative_to(root)))
                continue
            profile_days.add(folder_date)
            day_records.append((folder_date.isoformat(), records))
    if profiles_found:
        check_time = datetime(report_date.year, report_date.month, report_date.day, tzinfo=timezone.utc)
        for name in ("candidates.md", "proposals.md"):
            ensure_output_root_allowed(out_root, check_time, (MONTHLY_DIR_NAME, report_date.isoformat(), name))

    candidates = _collect_distill_candidates(day_records, distinct_hits=profiles_found)
    covered_record_days = set(profile_days)
    for folder_name, records in day_records[:legacy_count]:
        fallback_day = _parse_day_folder_date(folder_name)
        if not records and fallback_day:
            covered_record_days.add(fallback_day)
        for record in records:
            start_text = record.get("start")
            try:
                record_day = date.fromisoformat(start_text[:10]) if isinstance(start_text, str) else None
            except ValueError:
                record_day = None
            day = record_day or fallback_day
            if day and window_start <= day <= report_date:
                covered_record_days.add(day)
    payload = render_candidates_md(
        report_date=report_date,
        window_start=window_start,
        days_covered=len(covered_record_days),
        unreadable_days=unreadable_days,
        candidates=candidates,
        superseded_days=superseded_days,
    )
    return write_monthly_report(Path(out_root), report_date.isoformat(), payload, private=profiles_found)


# ---------------------------------------------------------------------------
# commands

WATERMARK_NAME = "watermark.json"
WATERMARK_HOLD_LIMIT = 2
MAX_WINDOWS_PER_RUN = 3
MAX_WINDOW = timedelta(hours=24)
CATCH_UP_LIMIT = timedelta(days=14)


def _utc_now() -> datetime:
    """Return the default-run clock at the day-folder stem's precision."""
    return _second_precision(datetime.now(timezone.utc))


def _second_precision(moment: datetime) -> datetime:
    """Drop fractional seconds so default boundaries match their folder keys."""
    return moment.replace(microsecond=0)


def _read_watermark(path: Path, now: datetime):
    try:
        raw = path.read_text(encoding="utf-8")
        payload = json.loads(raw)
        if not isinstance(payload, dict) or "covered_until" not in payload:
            raise ValueError("missing covered_until")
        covered = payload["covered_until"]
        if not isinstance(covered, str):
            raise ValueError("covered_until must be a timestamp string")
        covered_until = parse_timestamp(covered)
        held_runs = payload.get("held_runs", 0)
        if type(held_runs) is not int or not 0 <= held_runs <= WATERMARK_HOLD_LIMIT:
            raise ValueError("held_runs must be a whole number from 0 to 2")
        if covered_until > now:
            raise ValueError("covered_until is later than now")
        return covered_until, held_runs
    except Exception as exc:
        raise DigestError(f"invalid watermark {path}: {exc}") from None


def _write_watermark(path: Path, covered_until: datetime, held_runs: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"covered_until": format_utc(covered_until), "held_runs": held_runs}, indent=2) + "\n"
    temp = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False) as handle:
            temp = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    except OSError as exc:
        if temp is not None:
            temp.unlink(missing_ok=True)
        raise DigestError(f"cannot write watermark {path}: {exc}") from None


def _window_hours(facts) -> float:
    value = facts.get("session_rem_window_hours", 24)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return 24
    return float(value)


def _windows(start: datetime, end: datetime) -> list[tuple[datetime, datetime]]:
    windows = []
    cursor = start
    while cursor < end and len(windows) < MAX_WINDOWS_PER_RUN:
        window_end = min(cursor + MAX_WINDOW, end)
        windows.append((cursor, window_end))
        cursor = window_end
    if windows and cursor < end and end - cursor < timedelta(hours=1):
        windows[-1] = (windows[-1][0], end)
    elif len(windows) > 1 and windows[-1][1] - windows[-1][0] < timedelta(hours=1):
        windows[-2] = (windows[-2][0], windows[-1][1])
        windows.pop()
    return windows


def _failure_names(outcomes) -> list[str]:
    return [outcome.line() for outcome in outcomes if outcome.unreadable]


def _read_window(store_paths, start, end):
    outcomes = []
    for agent in AGENT_ORDER:
        notes: list | None = [] if agent in ("zcode", "codex") else None
        outcomes.append(read_store(agent, store_paths[agent], ADAPTERS.get(agent), start, end, notes))
    return outcomes


def _run_since_last_run(args, facts, out_root, now):
    watermark = out_root / DIGEST_DIR_NAME / WATERMARK_NAME
    if watermark.exists():
        start, held_runs = _read_watermark(watermark, now)
    else:
        start = now - timedelta(hours=_window_hours(facts))
        held_runs = 0
    gap_prefix = None
    if now - start > CATCH_UP_LIMIT:
        bounded = now - CATCH_UP_LIMIT
        gap_prefix = f"{format_utc(start)} .. {format_utc(bounded)} not read (catch-up limit 14 days)"
        start = bounded
        held_runs = 0
    windows = _windows(start, now)
    if not windows:
        return
    # Refuse before any write if the watermark or a day path is tracked.
    ensure_output_root_allowed(out_root, now, probe_parts=(WATERMARK_NAME,))
    for _window_start, window_end in windows:
        ensure_output_root_allowed(out_root, window_end)
    store_paths = resolve_store_paths(args, facts)
    current_held = held_runs
    for index, (window_start, window_end) in enumerate(windows):
        outcomes = _read_window(store_paths, window_start, window_end)
        failures = _failure_names(outcomes)
        gaps = [gap_prefix] if gap_prefix and index == 0 else []
        held = None
        advance = window_end
        next_held = 0
        if failures:
            failure_text = "; ".join(failures)
            if current_held < WATERMARK_HOLD_LIMIT:
                held = f"{format_utc(window_start)} .. {format_utc(window_end)}; {failure_text}"
                advance = window_start
                next_held = current_held + 1
            else:
                gap = f"{format_utc(window_start)} .. {format_utc(window_end)} not read after hold limit; {failure_text}"
                gaps.append(gap)
                # Put the named gap in coverage as well as the header.
        try:
            folder = run_digest(out_root, window_start, window_end, outcomes, held=held, gaps=gaps)
        except Exception as exc:
            raise DigestError(f"failed writing window {format_utc(window_start)} .. {format_utc(window_end)}: {exc}") from None
        _write_watermark(watermark, advance, next_held)
        print(f"wrote: {folder}")
        if held:
            return
        current_held = 0


PROFILE_PROGRESS_NAME = "profile-progress.json"
PROFILE_BACKFILL = timedelta(days=30)
PROFILE_STORES = {"codex": (".codex", "sessions"), "claude-code": (".claude", "projects")}


def _is_home_profile_store(path: Path, home: Path, base: str, child: str) -> bool:
    return (
        path.name == child
        and path.parent.parent == home
        and (path.parent.name == base or path.parent.name.startswith(f"{base}-"))
    )


def _implicit_profile_path(path: Path, home: Path, base: str, child: str) -> Path | None:
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError):
        return None
    return resolved if _is_home_profile_store(resolved, home, base, child) else None


def _profile_sources(args, facts, previous=()):
    home = Path.home().resolve()
    sources = []
    for agent, primary in resolve_store_paths(args, facts).items():
        spec = STORE_SPECS[agent]
        if agent not in PROFILE_STORES or getattr(args, spec["flag"], None):
            sources.append((agent, primary.resolve()))
            continue
        base, child = PROFILE_STORES[agent]
        configured = facts.get(spec["facts_key"])
        paths = {Path(str(configured)).expanduser().resolve()} if configured else set()
        standard = _implicit_profile_path(Path(spec["default"]), home, base, child)
        if standard is not None:
            paths.add(standard)
        for profile in sorted(home.glob(f"{base}-*")):
            path = _implicit_profile_path(profile / child, home, base, child)
            if path is None:
                continue
            try:
                exists = path.exists()
            except NotADirectoryError:
                exists = False
            except PermissionError:
                exists = True  # Let the adapter report unreadable coverage.
            if exists:
                paths.add(path)
        for old_agent, old_path in previous:
            if old_agent == agent and _implicit_profile_path(old_path, home, base, child) == old_path:
                paths.add(old_path)
        sources.extend((agent, path) for path in sorted(paths))
    return sources


def _load_profile_progress(path: Path, now: datetime) -> dict:
    try:
        if path.is_symlink():
            raise ValueError("progress file must not be a symlink")
        try:
            raw = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {}
        payload = json.loads(raw)
        if not isinstance(payload, dict) or not isinstance(payload.get("sources"), list):
            raise ValueError("missing sources list")
        progress = {}
        for entry in payload["sources"]:
            agent = entry["agent"]
            source = Path(entry["path"])
            covered_until = parse_timestamp(entry["covered_until"])
            held_runs = entry["held_runs"]
            key = (agent, source)
            if agent not in AGENT_ORDER or not source.is_absolute() or ".." in source.parts:
                raise ValueError("invalid source")
            if key in progress or covered_until > now:
                raise ValueError("duplicate source or future covered_until")
            if type(held_runs) is not int or not 0 <= held_runs <= WATERMARK_HOLD_LIMIT:
                raise ValueError("held_runs must be a whole number from 0 to 2")
            progress[key] = (covered_until, held_runs)
        return progress
    except (OSError, ValueError, TypeError, KeyError, AttributeError, UsageError) as exc:
        raise DigestError(f"invalid profile progress {path}: {exc}") from None


def _save_profile_progress(path: Path, progress: dict) -> None:
    payload = {
        "sources": [
            {"agent": agent, "path": str(source), "covered_until": format_utc(covered), "held_runs": holds}
            for (agent, source), (covered, holds) in sorted(progress.items())
        ]
    }
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False
        ) as handle:
            temp = Path(handle.name)
            json.dump(payload, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    except OSError as exc:
        if temp is not None:
            temp.unlink(missing_ok=True)
        raise DigestError(f"cannot write profile progress {path}: {exc}") from None


def _read_profile_source(source, start, end):
    agent, path = source
    notes = [] if agent in ("zcode", "codex") else None
    try:
        outcome = read_store(agent, path, ADAPTERS.get(agent), start, end, notes)
    except PermissionError:
        outcome = StoreOutcome(agent=agent, path=path, unreadable=True)
    outcome.window_start = start
    return outcome


def _run_profile_catch_up(args, facts, out_root, now):
    progress_path = out_root / DIGEST_DIR_NAME / PROFILE_PROGRESS_NAME
    ensure_output_root_allowed(out_root, now, probe_parts=(PROFILE_PROGRESS_NAME,))
    progress = _load_profile_progress(progress_path, now)
    limit = now - PROFILE_BACKFILL
    sources = _profile_sources(args, facts, progress)
    due = {source: max(progress.get(source, (limit, 0))[0], limit) for source in sources}
    for _ in range(PROFILE_BACKFILL.days + 1):
        start = min(due.values(), default=now)
        if start >= now:
            break
        midnight = start.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        end = min(midnight, now)
        outcomes = []
        held = []
        gaps = []
        for source in sources:
            cursor = due.get(source, now)
            if cursor >= end:
                continue
            previous, holds = progress.get(source, (limit, 0))
            outcome = _read_profile_source(source, cursor, end)
            outcomes.append(outcome)
            span = f"{format_utc(cursor)} .. {format_utc(end)}"
            source_name = f"{source[0]} at {source[1]}"
            if previous < limit:
                gaps.append(f"{format_utc(previous)} .. {format_utc(limit)} not read for {source_name} (catch-up limit 30 days)")
            if outcome.missing:
                progress.setdefault(source, (previous, holds))
                del due[source]
                continue
            if outcome.unreadable or outcome.no_adapter:
                if holds < WATERMARK_HOLD_LIMIT:
                    held.append(f"{span} for {outcome.line()}")
                    progress[source] = (previous, holds + 1)
                else:
                    gaps.append(f"{span} not read after hold limit for {outcome.line()}")
                    progress[source] = (end, 0)
                del due[source]
            else:
                progress[source] = (end, 0)
                due[source] = end
        folder = publish_profiles(out_root, start, end, outcomes, "\n".join(held) or None, gaps)
        _save_profile_progress(progress_path, progress)
        print(f"wrote: {folder}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="session_digest",
        description="Digest saved sessions into day folders.",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    digest = commands.add_parser("digest", help="write digest day folders")
    digest.add_argument("--start", help="window start, ISO 8601 (a missing zone reads as UTC)")
    digest.add_argument("--end", help="window end, ISO 8601 (a missing zone reads as UTC)")
    digest.add_argument("--since-last-run", action="store_true", help="read from the saved watermark through now")
    digest.add_argument("--profiles", action="store_true", help="include local agent profiles and use per-source progress")
    digest.add_argument("--facts", help="facts document path (default: the repository facts document)")
    digest.add_argument("--out-root", help="output root (default: the metrics_dir facts key, then .ai-playbook/metrics)")
    digest.add_argument("--zcode-db", help="ZCode store (default: the session_store_path facts key, then the built-in default)")
    digest.add_argument("--codex-dir", help="Codex sessions directory (default: the codex_sessions_dir facts key, then the built-in default)")
    digest.add_argument("--claude-dir", help="Claude Code projects directory (default: the claude_projects_dir facts key, then the built-in default)")

    distill = commands.add_parser("distill", help="write monthly repeated-work candidates from saved day folders")
    distill.add_argument("--facts", help="facts document path (default: the repository facts document)")
    distill.add_argument("--out-root", help="output root (default: the metrics_dir facts key, then .ai-playbook/metrics)")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "distill":
        try:
            repo_root = find_repo_root(Path.cwd())
            facts = load_facts(resolve_facts_path(args.facts, repo_root))
            out_root = resolve_out_root(args, facts, repo_root)
            today = _utc_today()
            ensure_output_root_allowed(
                out_root,
                datetime(today.year, today.month, today.day, tzinfo=timezone.utc),
                probe_parts=(MONTHLY_DIR_NAME, today.isoformat(), "candidates.md"),
            )
            run_distill(out_root, today=today)
            return 0
        except Exception as exc:  # the exit contract: any unexpected failure exits 1
            print(f"error: {exc}", file=sys.stderr)
            return 1
    if args.since_last_run and (args.start is not None or args.end is not None):
        parser.error("--since-last-run cannot be combined with --start or --end")
    if args.since_last_run:
        try:
            repo_root = find_repo_root(Path.cwd())
            facts = load_facts(resolve_facts_path(args.facts, repo_root))
            out_root = resolve_out_root(args, facts, repo_root)
            now = _utc_now()
            if not args.profiles:
                ensure_output_root_allowed(out_root, now, probe_parts=(WATERMARK_NAME,))
            with _digest_output_lock(out_root, now):
                if args.profiles:
                    _run_profile_catch_up(args, facts, out_root, now)
                else:
                    _run_since_last_run(args, facts, out_root, now)
            return 0
        except Exception as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
    if args.start is None or args.end is None:
        parser.error("digest requires both --start and --end unless --since-last-run is used")
    try:
        start = parse_timestamp(args.start)
        end = parse_timestamp(args.end)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not start < end:
        print("error: --start must be before --end", file=sys.stderr)
        return 2
    try:
        repo_root = find_repo_root(Path.cwd())
        facts = load_facts(resolve_facts_path(args.facts, repo_root))
        out_root = resolve_out_root(args, facts, repo_root)
        if not args.profiles:
            ensure_output_root_allowed(out_root, end)
        with _digest_output_lock(out_root, end):
            if args.profiles:
                outcomes = [_read_profile_source(source, start, end) for source in _profile_sources(args, facts)]
                folder = publish_profiles(out_root, start, end, outcomes, None, (), manual=True)
                print(f"wrote: {folder}")
                return 0
            store_paths = resolve_store_paths(args, facts)
            outcomes = []
            for agent in AGENT_ORDER:
                # The zcode adapter's tool_usage degradation note and the codex
                # adapter's unrecognized-shape skip note flow to the coverage line;
                # the claude-code adapter takes no notes channel.
                notes: list | None = [] if agent in ("zcode", "codex") else None
                outcomes.append(
                    read_store(agent, store_paths[agent], ADAPTERS.get(agent), start, end, notes)
                )
            run_digest(out_root, start, end, outcomes, start_text=args.start, end_text=args.end)
        return 0
    except Exception as exc:  # the exit contract: any unexpected failure exits 1
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
