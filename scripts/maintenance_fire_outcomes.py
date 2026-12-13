#!/usr/bin/env python3
"""Read-only ZCode task-index fire-outcome adapter and bounded state-note helper.

Warning-only post-fire verification arm for the maintenance skill (plan
docs/history/plans/2026-11-05-automation-fire-time-failure-verification.md,
Task 1; origin incident
docs/history/backlog/2026-11-05-automation-fire-time-failure-verification.md).

Machinery admission: warning-only through review date 2026-12-05; promotion
requires a true catch and a pre-registered registry-removal row. This module
never adds a pre-fire lookup, a retry, a dispatch-blocking condition, or a
new scheduler-state schema field: the only writes it performs are bounded
edits to the existing ``notes[]`` array of the scheduler state file and
append-first one-line entries in the persistent memory index, both through
explicit paths the caller passes.

The SQLite reads are read-only (``mode=ro`` URI); the database is resolved
from ``ZCODE_DATA_BASE_DIR`` falling back to ``~/.zcode/v2/tasks-index.sqlite``
when no explicit path is passed, and every helper accepts explicit database
and state paths so fixtures never touch live surfaces. The multi-run
workspace reader raises :class:`SourceUnavailable` when the store is
missing or unreadable, so the re-derivation and overlaps reports carry a
visible unknown entry instead of an indistinguishable empty list; a
present store with no retained rows still reads empty.

Task 1 (plan docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md;
incident stack docs/history/backlog/2026-12-03-zero-turn-fired-carrier-silent-death-no-successor.md
plus docs/history/backlog/2026-12-03-carrier-exit-records-unreliable-or-absent.md)
adds the arming-leg machinery: the ``carrier-retry-arm|`` marker and
``carrier-exit|`` note grammars, the per-target ``children[].note`` create
permit, the runtime-local capacity reservation, the census lineage witness
over the unique fire-time child-note snapshot, interrupted-create recovery,
retention saturation, the parked-retry in-session discharge claim, and the
zero-turn exit observer. Every function is bounded, keyed, and fail-closed:
unknown evidence never writes.

The read path cross-checks every executed terminal row against the
runtime session store at the terminal-evidence boundary (plan
docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
Task 1): the linked session's ``last_outcome`` must corroborate the
ledger outcome (``succeeded`` matches ``completed``, ``failed`` matches
``error``) or the read demotes to a named unknown
(``session-store-contradiction``, ``session-store-unavailable``,
``session-store-missing-session``, ``session-store-reuse-ambiguous``);
a dispatch-terminal row skips the consult because its payload never
ran. The consult opens the session store read-only beside the ledger,
resolves the store from an explicit argument over the
``~/.zcode/cli/db/db.sqlite`` home fallback, closes every connection on
every path, and carries only structured members (ids, counts, outcome
tokens) in its reasons, never raw payloads or error text (the
``db-error`` arm alone carries ``detail``, the sqlite error text). The
census member set rides the same cross-check per member (Task 2): a
member the
read path would consult demotes to the consult's named unknown reason
instead of counting eligible, while the census's own unknown arms keep
precedence.

Error classes come only from the structured ``lastError.attribution``
fields (``exceptionKind``, ``reason``, ``retryable``) of the linked task
row, plus the structured ``dispatch_status``/``attempts`` columns for
dispatch-terminal rows (a final ``failed_to_dispatch`` or ``skipped``
verdict whose payload never ran, classified by
:func:`dispatch_terminal_class`); raw ``message``/``detail``/request
id/payload values and the raw error column are never returned or persisted.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from scheduler_state_lock import (
    StateWriteLockTimeout,
    StateWriteValidationError,
    scheduler_state_write_lock,
    validate_children_required_keys,
)

NOTE_PREFIX = "one-shot-fire-outcome|"
CORRECTION_PREFIX = "fire-outcome-correction|"
TERMINAL_OUTCOMES = frozenset({"succeeded", "failed"})
# Dispatch-terminal verdicts (plan
# docs/history/plans/2026-11-18-fire-outcome-dispatch-failure-skip-blind-spot.md):
# final per-fire dispatch verdicts whose payload never ran (outcome empty).
# This mapping is the single owner of the dispatch vocabulary; every
# classing path reads it through dispatch_terminal_class and never carries
# its own dispatch literal.
DISPATCH_CLASS_TOKENS = {
    "failed_to_dispatch": "dispatch-failed",
    "skipped": "asleep-skip",
}
CORRECTION_STATUSES = ("pending", "done", "ambiguous")
RETENTION_CAP = 30
UNKNOWN = "unknown"
# The outcome-data members the idempotency decision compares: everything
# the runtime observation determines. The writer-managed ``correction``
# status is deliberately absent, so re-recording identical outcome data
# after this module flipped a note to done or ambiguous is idempotent
# reuse, never a conflict.
OUTCOME_DATA_FIELDS = ("automation_id", "scheduled_at", "outcome",
                       "session_id", "error", "retryable")

REQUIRED_RUN_COLUMNS = frozenset(
    {
        "run_id",
        "automation_id",
        "workspace_key",
        "scheduled_at",
        "dispatch_status",
        "outcome",
        "attempts",
        "session_id",
        "created_at",
        "updated_at",
    }
)
REQUIRED_TASK_COLUMNS = frozenset({"workspace_key", "task_id", "meta_json"})
REQUIRED_AUTOMATION_COLUMNS = frozenset({"automation_id", "workspace_key", "prompt"})
# The automations columns the census predicate reads. The recurring column
# appeared on no recorded schema surface before the 2026-11-14 read-only
# probe receipt (plan
# docs/history/plans/2026-11-14-post-fire-verification-arm-zero-executions.md
# Assumptions), so the census query references only probed columns; the
# execution-time re-probe receipt lives in census_members' docstring and
# the run's task log.
REQUIRED_CENSUS_AUTOMATION_COLUMNS = frozenset(
    {"automation_id", "workspace_key", "recurring"}
)

# The session-store surfaces the terminal-evidence cross-check reads (plan
# docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
# Terms; probed read-only 2026-11-20): the session table carries the
# per-session terminal state and the message table is the
# content-bearing-record probe surface keyed by session_id.
_SESSIONS_TABLE = "session"
_MESSAGES_TABLE = "message"
REQUIRED_SESSION_TABLE_COLUMNS = frozenset({"id", "last_outcome"})
REQUIRED_MESSAGE_TABLE_COLUMNS = frozenset({"session_id"})
# Corroboration map: the ledger outcome token to the session-store
# last_outcome token that confirms it; any other store value contradicts
# and demotes, never silently corroborates.
SESSION_OUTCOME_CORROBORATION = {"succeeded": "completed", "failed": "error"}

# The only lastError.attribution members the adapter may extract. Everything
# else in the task row (message, detail, request ids, provider payload) is
# structurally unreachable from the return values below.
ATTRIBUTION_ALLOWLIST = ("exceptionKind", "reason", "retryable")

_RUNS_TABLE = "automation_runs"
_TASKS_TABLE = "tasks"
_AUTOMATIONS_TABLE = "automations"

DEFAULT_WINDOW_MS = 24 * 60 * 60 * 1000
IN_SESSION_LANE_WINDOW_MS = 6 * 60 * 60 * 1000

_ISO_TS_RE = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})"
_ARMED_LINE_RE = re.compile(
    r"^(?:-\s+)?scheduler armed one-shot (?P<automation_id>[A-Za-z0-9._-]+)"
    r"(?: fires at (?P<scheduled_at>%s))?(?P<rest>.*)$" % _ISO_TS_RE
)
_PAUSED_LINE_RE = re.compile(
    r"^(?:-\s+)?(?P<automation_id>automation-[A-Za-z0-9._-]+)\s+PAUSED"
    r"(?:\s+at\s+(?P<scheduled_at>%s))?(?P<rest>.*)$" % _ISO_TS_RE
)
_INFLIGHT_LINE_RE = re.compile(
    r"^(?:-\s+)?(?P<automation_id>automation-[A-Za-z0-9._-]+)\s+"
    r"(?:FIRED\s+\d{4}-\d{2}-\d{2}\s+)?IN FLIGHT"
    r"(?:\s+at\s+(?P<scheduled_at>%s))?(?P<rest>.*)$" % _ISO_TS_RE
)
_TARGET_PLAN_RE = re.compile(
    r"(?:^|[\s(|])(?:plan|target)=(?P<target>[^\s)|,]+)"
)
_RESUME_CARRIER_RE = re.compile(
    r"(?:^|[\s(|])resume(?: via)?\s+(?P<resume_id>automation-[A-Za-z0-9._-]+)"
    r"(?:@(?P<resume_at>%s|\d+))?" % _ISO_TS_RE
)
_SCHED_MS_RE = re.compile(r"(?:^|[\s(|])scheduled_at=(?P<scheduled_at_ms>\d+)")


def _now_ms():
    return int(datetime.now(tz=timezone.utc).timestamp() * 1000)


def _parse_ts_ms(token):
    if token is None:
        return None
    if isinstance(token, int):
        return token
    if not isinstance(token, str):
        return None
    if token.isdigit():
        return int(token)
    try:
        dt = datetime.fromisoformat(token.replace("Z", "+00:00"))
        return int(dt.timestamp() * 1000)
    except ValueError:
        return None


def parse_liveness_record(line):
    """Exact, anchored recognition of supported armed, paused, and in-flight
    memory-index liveness records. Returns a structured dict or None."""
    if not isinstance(line, str):
        return None
    stripped = line.strip()
    if not stripped or stripped.startswith(CORRECTION_PREFIX) \
            or stripped.startswith(NOTE_PREFIX):
        return None
    kind = None
    match = _ARMED_LINE_RE.match(stripped)
    if match:
        kind = "armed"
    else:
        match = _PAUSED_LINE_RE.match(stripped)
        if match:
            kind = "paused"
        else:
            match = _INFLIGHT_LINE_RE.match(stripped)
            if match:
                kind = "in_flight"
    if match is None:
        return None
    rest = match.group("rest") or ""
    scheduled_at = _parse_ts_ms(match.group("scheduled_at"))
    if scheduled_at is None:
        ms_match = _SCHED_MS_RE.search(rest)
        if ms_match:
            scheduled_at = int(ms_match.group("scheduled_at_ms"))
    target_plan = None
    target_match = _TARGET_PLAN_RE.search(rest)
    if target_match:
        raw_target = target_match.group("target")
        if raw_target.endswith(".md"):
            target_plan = Path(raw_target).name
    resume_id = None
    resume_at = None
    if kind == "paused":
        res_match = _RESUME_CARRIER_RE.search(rest)
        if res_match:
            resume_id = res_match.group("resume_id")
            resume_at = _parse_ts_ms(res_match.group("resume_at"))
    return {
        "kind": kind,
        "automation_id": match.group("automation_id"),
        "scheduled_at": scheduled_at,
        "target_plan": target_plan,
        "resume_id": resume_id,
        "resume_at": resume_at,
    }


def _classify_target_plan(plans_root, target_plan):
    if plans_root is None:
        return "plans-root-absent"
    root = Path(plans_root)
    if not root.is_dir():
        return "plans-root-unreadable"
    try:
        list(root.iterdir())
    except OSError:
        return "plans-root-unreadable"
    if (root / target_plan).is_file():
        return "open"
    if (root / "completed" / target_plan).is_file():
        return "completed"
    if (root / "deferred" / target_plan).is_file():
        return "deferred"
    if (root / "rejected" / target_plan).is_file():
        return "rejected"
    return "absent"


# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------


def resolve_db_path(explicit=None, env=None, home=None):
    """Resolve the task-index database path from caller-supplied input
    only: the explicit argument, then an ``env`` base directory the caller
    passes. The environment is never read here; the ZCode adapter's
    variable is read by ``zcode_default_paths`` alone. With neither, return
    ``None`` (no ledger selected): no home directory is inferred, and the
    readers treat ``None`` as the unknown case."""
    if explicit:
        return Path(expand_path(explicit, home=home))
    if env:
        return Path(env) / "v2" / "tasks-index.sqlite"
    return None


# The runtime whose task-index ledger the cleanup may read. A row stamped by
# another runtime, or a legacy row with no runtime identity, never takes this
# ledger's terminal evidence: equal automation keys do not prove shared lineage.
LEDGER_RUNTIME_ID = "zcode"


def zcode_default_paths(home=None, env=None):
    """ZCode adapter defaults, selected only when a caller passes
    ``--runtime zcode``: the task-index ledger (``ZCODE_DATA_BASE_DIR``
    override, else the home path) and the session store (home path).
    Returns ``(ledger_path, session_store_path)``."""
    if env is None:
        env = os.environ.get("ZCODE_DATA_BASE_DIR")
    home_dir = Path(home) if home is not None else Path(os.path.expanduser("~"))
    if env:
        ledger = Path(env) / "v2" / "tasks-index.sqlite"
    else:
        ledger = home_dir / ".zcode" / "v2" / "tasks-index.sqlite"
    return ledger, home_dir / ".zcode" / "cli" / "db" / "db.sqlite"


def expand_path(value, home=None):
    """Expand a leading ~ against the given (or real) home, so tests can
    redirect the fallback away from the live home."""
    if home is not None and value == "~":
        return str(home)
    return os.path.expanduser(value)


def resolve_session_db_path(explicit=None, home=None):
    """Resolve the session-store database path from the explicit,
    adapter-selected argument only. Without one, return ``None``: no home
    default is inferred, and the consult treats ``None`` as unknown.
    Existence is the consult's unknown case, not the resolver's."""
    if explicit:
        return Path(expand_path(explicit, home=home))
    return None


# ---------------------------------------------------------------------------
# Read-only SQLite access
# ---------------------------------------------------------------------------


def _connect_ro(db_path):
    if db_path is None:
        raise FileNotFoundError("no adapter-selected store")
    path = Path(db_path)
    if not path.is_file():
        raise FileNotFoundError(str(path))
    # percent-encode the path so URI metacharacters (?, #, %) in a
    # fixture path cannot split or rewrite the URI and silently lose
    # mode=ro; clean paths pass through unchanged
    uri = "file:%s?mode=ro" % quote(path.resolve().as_posix(), safe="/")
    return sqlite3.connect(uri, uri=True)


def _table_columns(conn, table):
    cur = conn.execute("PRAGMA table_info(%s)" % table)
    columns = {row[1] for row in cur.fetchall()}
    return columns or None  # a missing table has no columns


def _unknown(reason, **extra):
    result = {"status": "unknown", "reason": reason}
    result.update(extra)
    return result


def dispatch_terminal_class(dispatch_status, attempts):
    """Map a final dispatch verdict to its terminal non-success class, or
    None when the verdict is not dispatch-terminal. The compound error
    value mirrors the existing exceptionKind/reason slash form; a null
    attempts value renders ``attempts=unknown``. Only the structured
    columns feed the value: the row's raw error message is never read."""
    token = DISPATCH_CLASS_TOKENS.get(dispatch_status)
    if token is None:
        return None
    attempts_token = UNKNOWN if attempts is None else str(int(attempts))
    return {
        "outcome": "failed",
        "error_class": "%s/attempts=%s" % (token, attempts_token),
    }


class SourceUnavailable(Exception):
    """Raised by :func:`read_workspace_runs` when the task-index source is
    unavailable (missing database file, sqlite error, missing table, or
    missing required columns). The multi-run readers must never fold this
    condition into an indistinguishable empty list: the re-derivation and
    overlaps paths catch it and report a workspace-level unknown entry
    instead, per the plan invariant that an unavailable source reports
    unknown and infers no outcome. A present store with no retained rows
    still reads empty (that is the aged-out case, not unavailability)."""

    def __init__(self, reason, **extra):
        super().__init__(reason)
        self.reason = reason
        self.extra = dict(extra)

    def unknown_payload(self):
        payload = {"status": UNKNOWN, "reason": self.reason}
        payload.update(self.extra)
        return payload


def consult_session_store(ledger_db_path, session_db_path, session_id,
                          ledger_outcome):
    """The terminal-evidence cross-check (plan
    docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
    Task 1): consult the linked session's ``last_outcome`` in the session
    store and return ``None`` when it corroborates the ledger outcome
    through :data:`SESSION_OUTCOME_CORROBORATION`, so the caller keeps
    today's terminal shape; any other outcome demotes to a named unknown.

    Demotions, each carrying the observed ledger outcome as the
    non-outcome ``observed_outcome`` member and only structured members
    (ids, counts, outcome tokens), never raw payloads or error text
    (the ``db-error`` arm alone carries ``detail``, the sqlite error
    text): a null ledger session id or an id absent from the store yields
    ``session-store-missing-session`` naming the absent side; a missing
    file or schema-divergent store yields ``session-store-unavailable``
    reusing the missing-table and missing-columns shapes with the
    offending table named, while an unreadable or corrupt store yields
    the pre-existing ``db-error`` reason carrying ``detail``; a session
    joined to more than one retained ledger run row yields
    ``session-store-reuse-ambiguous`` naming both run ids and their
    ledger outcomes; a store token outside the corroboration map yields
    ``session-store-contradiction`` carrying the store token and the
    session's message count.

    Read-only over both stores; every connection closes on every path."""
    if not session_id:
        return _unknown("session-store-missing-session", absent_side="ledger",
                        session_id=None, observed_outcome=ledger_outcome)
    try:
        conn = _connect_ro(session_db_path)
    except FileNotFoundError:
        return _unknown("session-store-unavailable",
                        path=str(session_db_path),
                        observed_outcome=ledger_outcome)
    except sqlite3.Error as exc:
        return _unknown("db-error", detail=str(exc),
                        observed_outcome=ledger_outcome)
    store_outcome = None
    message_count = None
    try:
        try:
            columns = _table_columns(conn, _SESSIONS_TABLE)
            if columns is None:
                return _unknown("session-store-unavailable",
                                table=_SESSIONS_TABLE,
                                observed_outcome=ledger_outcome)
            if not REQUIRED_SESSION_TABLE_COLUMNS.issubset(columns):
                return _unknown(
                    "session-store-unavailable", table=_SESSIONS_TABLE,
                    missing=sorted(REQUIRED_SESSION_TABLE_COLUMNS - columns),
                    observed_outcome=ledger_outcome)
            message_columns = _table_columns(conn, _MESSAGES_TABLE)
            if message_columns is None:
                return _unknown("session-store-unavailable",
                                table=_MESSAGES_TABLE,
                                observed_outcome=ledger_outcome)
            if not REQUIRED_MESSAGE_TABLE_COLUMNS.issubset(message_columns):
                return _unknown(
                    "session-store-unavailable", table=_MESSAGES_TABLE,
                    missing=sorted(REQUIRED_MESSAGE_TABLE_COLUMNS
                                   - message_columns),
                    observed_outcome=ledger_outcome)
            row = conn.execute(
                "SELECT last_outcome FROM %s WHERE id = ?" % _SESSIONS_TABLE,
                (session_id,)).fetchone()
            if row is None:
                return _unknown("session-store-missing-session",
                                absent_side="store", session_id=session_id,
                                observed_outcome=ledger_outcome)
            store_outcome = row[0]
            message_count = int(conn.execute(
                "SELECT COUNT(*) FROM %s WHERE session_id = ?"
                % _MESSAGES_TABLE, (session_id,)).fetchone()[0])
        except sqlite3.Error as exc:
            return _unknown("db-error", detail=str(exc),
                            observed_outcome=ledger_outcome)
    finally:
        conn.close()
    # per-run attribution: the store's last_outcome is one value for the
    # whole session, so a session joined to multiple retained run rows is
    # reuse-ambiguous by construction, before any corroboration decision
    try:
        ledger_conn = _connect_ro(ledger_db_path)
    except FileNotFoundError:
        return _unknown("missing-database", path=str(ledger_db_path),
                        observed_outcome=ledger_outcome)
    except sqlite3.Error as exc:
        return _unknown("db-error", detail=str(exc),
                        observed_outcome=ledger_outcome)
    try:
        try:
            joined = ledger_conn.execute(
                "SELECT run_id, outcome FROM %s WHERE session_id = ?"
                % _RUNS_TABLE, (session_id,)).fetchall()
        except sqlite3.Error as exc:
            return _unknown("db-error", detail=str(exc),
                            observed_outcome=ledger_outcome)
    finally:
        ledger_conn.close()
    if len(joined) > 1:
        return _unknown("session-store-reuse-ambiguous",
                        session_id=session_id,
                        matched_run_ids=sorted(row[0] for row in joined),
                        ledger_outcomes={row[0]: row[1] for row in joined},
                        observed_outcome=ledger_outcome)
    # map-membership guard: an unmapped ledger outcome must never fall
    # into a None == None equality with an unmapped store value and read
    # as corroboration
    if ledger_outcome in SESSION_OUTCOME_CORROBORATION and \
            store_outcome == SESSION_OUTCOME_CORROBORATION[ledger_outcome]:
        return None
    return _unknown("session-store-contradiction", session_id=session_id,
                    observed_outcome=ledger_outcome,
                    store_last_outcome=store_outcome,
                    message_count=message_count)


def read_fire_outcome(db_path, automation_id, scheduled_at_ms, workspace_key,
                      session_db=None):
    """Read one terminal fire outcome keyed by automation id, fire time, and
    workspace key. Require exactly one terminal row at the expected
    ``scheduled_at``; missing database/schema or absent, ambiguous, or
    nonterminal rows yield unknown. A final ``failed_to_dispatch`` or
    ``skipped`` dispatch verdict reads terminal failed through
    :func:`dispatch_terminal_class` even with an empty outcome, and the
    session-attribution branch runs only for genuinely executed failed
    rows. Read-only over the whole database.

    Every executed terminal row (any row
    :func:`dispatch_terminal_class` does not classify dispatch-terminal)
    is cross-checked against the session store at the terminal-evidence
    boundary before the terminal fact is returned: the store path
    resolves from the explicit ``session_db`` argument over the
    ``~/.zcode/cli/db/db.sqlite`` home fallback, and a store value that
    does not corroborate the ledger outcome demotes the read to a named
    unknown through :func:`consult_session_store`."""
    try:
        conn = _connect_ro(db_path)
    except FileNotFoundError:
        return _unknown("missing-database")
    except sqlite3.Error as exc:
        return _unknown("db-error", detail=str(exc))
    try:
        try:
            columns = _table_columns(conn, _RUNS_TABLE)
        except sqlite3.Error as exc:
            return _unknown("db-error", detail=str(exc))
        if columns is None:
            return _unknown("missing-table", table=_RUNS_TABLE)
        if not REQUIRED_RUN_COLUMNS.issubset(columns):
            missing = sorted(REQUIRED_RUN_COLUMNS - columns)
            return _unknown("missing-columns", table=_RUNS_TABLE, missing=missing)
        cur = conn.execute(
            "SELECT run_id, outcome, session_id, dispatch_status, attempts,"
            " updated_at"
            " FROM %s WHERE automation_id = ? AND workspace_key = ?"
            " AND scheduled_at = ?" % _RUNS_TABLE,
            (automation_id, workspace_key, int(scheduled_at_ms)),
        )
        rows = cur.fetchall()
    finally:
        conn.close()
    if not rows:
        return _unknown("missing-event")
    if len(rows) > 1:
        return _unknown("ambiguous", matched_run_ids=[r[0] for r in rows])
    run_id, outcome, session_id, dispatch_status, attempts, updated_at = rows[0]
    dispatch_class = dispatch_terminal_class(dispatch_status, attempts)
    if dispatch_class is not None:
        # a final dispatch verdict is terminal non-success evidence on its
        # own: no session attribution is consulted for a row whose payload
        # never ran
        return {
            "status": "terminal",
            "reason": "ok",
            "outcome": dispatch_class["outcome"],
            "run_id": run_id,
            "automation_id": automation_id,
            "scheduled_at": int(scheduled_at_ms),
            "workspace_key": workspace_key,
            "session_id": session_id or UNKNOWN,
            "updated_at": updated_at,
            "error_class": dispatch_class["error_class"],
            "retryable": None,
        }
    if outcome not in TERMINAL_OUTCOMES:
        return _unknown(
            "nonterminal",
            observed_outcome=outcome,
            dispatch_status=dispatch_status,
            run_id=run_id,
        )
    # terminal-evidence boundary: the session-store cross-check runs before
    # any consumer acts on the terminal fact; a dispatch-terminal row never
    # reaches this point (its payload never ran, so no consult), and a
    # demotion here carries no top-level outcome field
    demotion = consult_session_store(db_path,
                                     resolve_session_db_path(session_db),
                                     session_id, outcome)
    if demotion is not None:
        return demotion
    result = {
        "status": "terminal",
        "reason": "ok",
        "outcome": outcome,
        "run_id": run_id,
        "automation_id": automation_id,
        "scheduled_at": int(scheduled_at_ms),
        "workspace_key": workspace_key,
        "session_id": session_id or UNKNOWN,
        "updated_at": updated_at,
        "error_class": UNKNOWN,
        "retryable": None,
    }
    if outcome == "failed" and session_id:
        attribution = read_error_class(db_path, workspace_key, session_id)
        result["error_class"] = attribution["error_class"]
        result["retryable"] = attribution["retryable"]
    return result


def read_error_class(db_path, workspace_key, session_id):
    """Extract the structured error class of the task row linked by
    workspace key and session id. Only the allowlisted attribution members
    are extracted; an absent field is stored as unknown. Never surfaces a
    raw message, detail, request id, or provider payload."""
    result = {"error_class": UNKNOWN, "retryable": None}
    try:
        conn = _connect_ro(db_path)
    except (FileNotFoundError, sqlite3.Error):
        return result
    try:
        try:
            columns = _table_columns(conn, _TASKS_TABLE)
        except sqlite3.Error:
            return result
        if columns is None or not REQUIRED_TASK_COLUMNS.issubset(columns):
            return result
        cur = conn.execute(
            "SELECT meta_json FROM %s WHERE workspace_key = ? AND task_id = ?"
            % _TASKS_TABLE,
            (workspace_key, session_id),
        )
        row = cur.fetchone()
    finally:
        conn.close()
    if not row or not row[0]:
        return result
    try:
        meta = json.loads(row[0])
    except (ValueError, TypeError):
        return result
    if not isinstance(meta, dict):
        return result
    last_error = meta.get("lastError")
    if not isinstance(last_error, dict):
        return result
    attribution = last_error.get("attribution")
    if not isinstance(attribution, dict):
        return result
    exception_kind = attribution.get("exceptionKind")
    reason = attribution.get("reason")
    if isinstance(exception_kind, str) and exception_kind.strip() \
            and isinstance(reason, str) and reason.strip():
        result["error_class"] = "%s/%s" % (exception_kind, reason)
    retryable = attribution.get("retryable")
    if isinstance(retryable, bool):
        result["retryable"] = retryable
    return result


# ---------------------------------------------------------------------------
# Overlap candidates (post-fire, report-only)
# ---------------------------------------------------------------------------


def read_workspace_runs(db_path, workspace_key, since_ms):
    """Read recent run rows in the workspace (including recurring carriers)
    with their automation prompt when the automation record is still
    present. Missing prompts are absent fields, never guesses. Read-only.

    Raises :class:`SourceUnavailable` when the store is unavailable
    (missing database, db error, missing table, or missing required
    columns), so the re-derivation and overlaps paths can report the
    condition instead of an indistinguishable empty list; a present store
    with no retained rows still returns ``[]``."""
    try:
        conn = _connect_ro(db_path)
    except FileNotFoundError as exc:
        raise SourceUnavailable("missing-database", path=str(db_path)) from exc
    except sqlite3.Error as exc:
        raise SourceUnavailable("db-error", detail=str(exc)) from exc
    try:
        try:
            runs = []
            prompts = {}
            columns = _table_columns(conn, _RUNS_TABLE)
            if columns is None:
                raise SourceUnavailable("missing-table", table=_RUNS_TABLE)
            if not REQUIRED_RUN_COLUMNS.issubset(columns):
                raise SourceUnavailable(
                    "missing-columns",
                    table=_RUNS_TABLE,
                    missing=sorted(REQUIRED_RUN_COLUMNS - columns),
                )
            auto_columns = _table_columns(conn, _AUTOMATIONS_TABLE)
            if auto_columns is not None and REQUIRED_AUTOMATION_COLUMNS.issubset(auto_columns):
                cur = conn.execute(
                    "SELECT automation_id, prompt FROM %s WHERE workspace_key = ?"
                    % _AUTOMATIONS_TABLE,
                    (workspace_key,),
                )
                prompts = {row[0]: row[1] for row in cur.fetchall()}
            cur = conn.execute(
                "SELECT run_id, automation_id, scheduled_at, outcome, session_id,"
                " dispatch_status, attempts, updated_at FROM %s"
                " WHERE workspace_key = ? AND scheduled_at >= ?"
                " ORDER BY scheduled_at ASC, run_id ASC" % _RUNS_TABLE,
                (workspace_key, int(since_ms)),
            )
            for row in cur.fetchall():
                run_id, automation_id, scheduled_at, outcome, session_id, \
                    dispatch_status, attempts, updated_at = row
                runs.append(
                    {
                        "run_id": run_id,
                        "automation_id": automation_id,
                        "scheduled_at": scheduled_at,
                        "outcome": outcome,
                        "session_id": session_id,
                        "dispatch_status": dispatch_status,
                        "attempts": attempts,
                        "updated_at": updated_at,
                        "prompt": prompts.get(automation_id),
                    }
                )
            return runs
        except sqlite3.Error as exc:
            raise SourceUnavailable("db-error", detail=str(exc)) from exc
    finally:
        conn.close()


def normalize_prompt(prompt):
    if not isinstance(prompt, str) or not prompt.strip():
        return None
    return " ".join(prompt.split())


def find_overlaps(runs):
    """Compare terminal-run intervals (``scheduled_at`` through terminal
    ``updated_at``) pairwise and report overlapping intervals as candidates
    with both run ids. A dispatch-terminal row (a final dispatch verdict
    classified through :func:`dispatch_terminal_class`) is terminal
    evidence too, so its interval is retained even with an empty outcome.
    Compare normalized prompts only when both are available, else report
    ``mandate_match: "unknown"``. Timing alone never claims a duplicate
    mandate, and nothing here prevents, cancels, or reschedules a
    carrier."""
    intervals = []
    for index, run in enumerate(runs):
        dispatch_class = dispatch_terminal_class(run.get("dispatch_status"),
                                                 run.get("attempts"))
        if run.get("outcome") not in TERMINAL_OUTCOMES \
                and dispatch_class is None:
            continue
        start = run.get("scheduled_at")
        end = run.get("updated_at")
        if not isinstance(start, int) or not isinstance(end, int) or end <= start:
            continue
        intervals.append((index, start, end))
    candidates = []
    for i in range(len(intervals)):
        for j in range(i + 1, len(intervals)):
            index_i, start_i, end_i = intervals[i]
            index_j, start_j, end_j = intervals[j]
            # Half-open [start, end) intervals: touching intervals are
            # back-to-back, not overlapping.
            if not (start_i < end_j and start_j < end_i):
                continue
            run_i = runs[index_i]
            run_j = runs[index_j]
            prompt_i = normalize_prompt(run_i.get("prompt"))
            prompt_j = normalize_prompt(run_j.get("prompt"))
            if prompt_i is not None and prompt_j is not None:
                mandate_match = prompt_i == prompt_j
            else:
                mandate_match = UNKNOWN
            candidates.append(
                {
                    "run_ids": [run_i["run_id"], run_j["run_id"]],
                    "automation_ids": [run_i["automation_id"], run_j["automation_id"]],
                    "intervals": [
                        {"run_id": run_i["run_id"], "start": start_i, "end": end_i},
                        {"run_id": run_j["run_id"], "start": start_j, "end": end_j},
                    ],
                    "mandate_match": mandate_match,
                }
            )
    return candidates


# ---------------------------------------------------------------------------
# Census enumeration (the post-fire verification arm's survey-side member
# census; read-only over the store, report-only, writes nothing)
# ---------------------------------------------------------------------------


def _census_unknown(reason, workspace_key, since_ms, now_ms, **extra):
    """The census verdict for an unavailable source: a visible unknown
    with an empty member set and an unknown unwired signal, never an
    indistinguishable empty report."""
    verdict = {
        "status": UNKNOWN,
        "reason": reason,
        "workspace_key": workspace_key,
        "since_ms": since_ms,
        "now_ms": now_ms,
        "members": [],
        "eligible_count": 0,
        "unwired": UNKNOWN,
        "unwired_reason": "census-source-unavailable",
        "trace_state_status": "unknown",
        "trace_index_status": "unknown",
    }
    verdict.update(extra)
    return verdict


def _trace_state_surface(state_path):
    """Read the scheduler state's outcome-note keys and children entries.
    Returns ``(status, keys, children)`` with status ``ok``, ``unsupplied``,
    ``absent``, or ``unreadable``. A supplied path whose file does not
    exist is absent, and an unreadable surface never reads as empty, so
    the unwired signal degrades to unknown instead of a false no-traces."""
    if state_path is None:
        return "unsupplied", set(), []
    path = Path(state_path)
    if not path.is_file():
        return "absent", set(), []
    try:
        _, state = _load_state(path)
    except (OSError, ValueError):
        return "unreadable", set(), []
    keys = set()
    for entry in state.get("notes") or []:
        key = outcome_note_key(entry.get("note") if isinstance(entry, dict) else None)
        if key is not None:
            keys.add(key)
    children = state.get("children") \
        if isinstance(state.get("children"), list) else []
    return "ok", keys, children


def _trace_index_surface(index_path):
    """Read the memory index lines for correction-key matching. Same
    surface-status vocabulary as :func:`_trace_state_surface`; the index
    reader's empty-file behavior is never reachable for a supplied path,
    because a missing file is absent."""
    if index_path is None:
        return "unsupplied", []
    path = Path(index_path)
    if not path.is_file():
        return "absent", []
    try:
        raw = path.read_bytes()
    except OSError:
        return "unreadable", []
    return "ok", _split_lines(raw)


def _evaluate_resume_carrier(db_path, session_store_path, retained_by_id,
                             resume_id, resume_at):
    """Check whether a paused record's explicitly named resume carrier has
    one corroborated terminal event. Returns (True, None) on stale proof or
    (False, reason) otherwise."""
    rows = [r for r in retained_by_id.get(resume_id, [])
            if isinstance(r[2], int)]
    if resume_at is not None:
        rows = [r for r in rows if int(r[2]) == int(resume_at)]
    if not rows:
        return False, "resume-missing-event"
    if len(rows) > 1:
        return False, "resume-ambiguous"
    _, _, _, outcome, session_id, dispatch_status, attempts, _ = rows[0]
    dclass = dispatch_terminal_class(dispatch_status, attempts)
    if outcome not in TERMINAL_OUTCOMES and dclass is None:
        return False, "resume-nonterminal"
    if outcome in TERMINAL_OUTCOMES and dclass is None:
        demotion = consult_session_store(db_path, session_store_path,
                                         session_id, outcome)
        if demotion is not None:
            return False, demotion["reason"]
    return True, None


def census_members(db_path, workspace_key, since_ms=None, now_ms=None,
                   state_path=None, index_path=None, session_db=None,
                   plans_root=None):
    """Enumerate the post-fire verification arm's member set from the
    task-index fire ledger, runs-driven: each retained ``automation_runs``
    row at ``scheduled_at`` inside the lookback window enumerates a
    candidate member keyed ``(automation_id, scheduled_at)``, left-joined
    to its automations record where present.

    Classification: a record present with ``recurring = 1`` never becomes
    a member at all (the census predicate reads ``recurring = 0`` only);
    a run outcome that is neither terminal nor a dispatch-terminal verdict
    (classified through :func:`dispatch_terminal_class`), or an aged-out
    record (no joined automations row), lists its member in the unknown
    class; only a record present with ``recurring = 0`` and a terminal
    outcome or a dispatch-terminal verdict counts eligible. An aged-out
    terminal member stays processable through the arm's existing writes
    (they read only the run rows); its record-derived ``recurring`` field
    is reported unknown and it never counts eligible.

    Each member the read path would consult (an executed terminal row that
    is not dispatch-terminal) rides the session-store cross-check through
    ``session_db`` (Task 2 of the 2026-11-20 cross-check plan): a store
    value that does not corroborate the ledger outcome demotes the member
    to the consult's named unknown reason instead of eligible; the
    census's own unknown arms (``ambiguous``, ``aged-out``,
    ``nonterminal``) keep precedence, so an already-unknown member reports
    no consult result. The store path resolves from the explicit
    ``session_db`` argument over the ``~/.zcode/cli/db/db.sqlite`` home
    fallback, read-only like every other surface read here.

    The unwired signal is report-only arm health: true when eligible
    members exist and zero traces (``one-shot-fire-outcome|`` notes or
    ``fire-outcome-correction|`` entries) exist for any member, false when
    a trace exists for at least one member, unknown when no eligible
    member remains or an optional trace surface was not supplied, is
    absent, or is unreadable. Unsupplied, absent, and unreadable surfaces
    never produce a false unwired.

    The lookback window defaults to 24 hours (``now - DEFAULT_WINDOW_MS``
    through ``now``, so consecutive survey turns overlap the passed-fire
    horizon); an explicit ``since_ms`` overrides the lower bound and
    ``now_ms`` pins the clock for fixtures.

    Read-only over the store (``mode=ro`` URI). A missing store file,
    table, required column, or any sqlite error yields a status-unknown
    verdict (the sibling unavailable-source shape) and never raises.

    Schema receipt: referenced columns are exactly the execution-time
    probed ones (2026-11-19 read-only ``PRAGMA table_info`` probe of the
    live ``~/.zcode/v2/tasks-index.sqlite``, extending the 2026-11-14
    authoring probe, plus the ``attempts`` column witnessed by the
    2026-11-18 read-only ledger probe recorded in plan
    docs/history/plans/2026-11-18-fire-outcome-dispatch-failure-skip-blind-spot.md):
    automation_runs ``run_id``, ``automation_id``,
    ``workspace_key``, ``scheduled_at``, ``outcome``, ``session_id``,
    ``dispatch_status``, ``attempts``; automations ``automation_id``,
    ``workspace_key``, ``recurring``."""
    if now_ms is None:
        now_ms = int(datetime.now(tz=timezone.utc).timestamp() * 1000)
    now_ms = int(now_ms)
    since_ms = now_ms - DEFAULT_WINDOW_MS if since_ms is None else int(since_ms)
    try:
        conn = _connect_ro(db_path)
    except FileNotFoundError as exc:
        return _census_unknown("missing-database", workspace_key, since_ms,
                               now_ms, path=str(db_path))
    except sqlite3.Error as exc:
        return _census_unknown("db-error", workspace_key, since_ms, now_ms,
                               detail=str(exc))
    try:
        try:
            columns = _table_columns(conn, _RUNS_TABLE)
            if columns is None:
                return _census_unknown("missing-table", workspace_key,
                                       since_ms, now_ms, table=_RUNS_TABLE)
            if not REQUIRED_RUN_COLUMNS.issubset(columns):
                return _census_unknown(
                    "missing-columns", workspace_key, since_ms, now_ms,
                    table=_RUNS_TABLE,
                    missing=sorted(REQUIRED_RUN_COLUMNS - columns))
            auto_columns = _table_columns(conn, _AUTOMATIONS_TABLE)
            if auto_columns is None:
                return _census_unknown("missing-table", workspace_key,
                                       since_ms, now_ms,
                                       table=_AUTOMATIONS_TABLE)
            if not REQUIRED_CENSUS_AUTOMATION_COLUMNS.issubset(auto_columns):
                return _census_unknown(
                    "missing-columns", workspace_key, since_ms, now_ms,
                    table=_AUTOMATIONS_TABLE,
                    missing=sorted(REQUIRED_CENSUS_AUTOMATION_COLUMNS
                                   - auto_columns))
            prompt_map = {}
            if REQUIRED_AUTOMATION_COLUMNS.issubset(auto_columns):
                prompt_rows = conn.execute(
                    "SELECT automation_id, prompt FROM %s"
                    " WHERE workspace_key = ?" % _AUTOMATIONS_TABLE,
                    (workspace_key,)).fetchall()
                prompt_map = {row[0]: row[1] for row in prompt_rows}
            cur = conn.execute(
                "SELECT r.run_id, r.automation_id, r.scheduled_at, r.outcome,"
                " r.session_id, r.dispatch_status, r.attempts, a.recurring"
                " FROM %s r LEFT JOIN %s a"
                " ON a.automation_id = r.automation_id"
                " AND a.workspace_key = r.workspace_key"
                " WHERE r.workspace_key = ? AND r.scheduled_at >= ?"
                " AND r.scheduled_at <= ?"
                " ORDER BY r.scheduled_at ASC, r.run_id ASC"
                % (_RUNS_TABLE, _AUTOMATIONS_TABLE),
                (workspace_key, since_ms, now_ms),
            )
            rows = cur.fetchall()
            retained_rows = conn.execute(
                "SELECT r.run_id, r.automation_id, r.scheduled_at, r.outcome,"
                " r.session_id, r.dispatch_status, r.attempts, a.recurring"
                " FROM %s r LEFT JOIN %s a"
                " ON a.automation_id = r.automation_id"
                " AND a.workspace_key = r.workspace_key"
                " WHERE r.workspace_key = ?"
                " ORDER BY r.scheduled_at ASC, r.run_id ASC"
                % (_RUNS_TABLE, _AUTOMATIONS_TABLE),
                (workspace_key,),
            ).fetchall()
        except sqlite3.Error as exc:
            return _census_unknown("db-error", workspace_key, since_ms,
                                   now_ms, detail=str(exc))
    finally:
        conn.close()

    state_status, state_note_keys, state_children = _trace_state_surface(state_path)
    index_status, index_lines = _trace_index_surface(index_path)
    session_store_path = resolve_session_db_path(session_db)
    grouped = {}
    for (run_id, automation_id, scheduled_at, outcome, session_id,
         dispatch_status, attempts, recurring) in rows:
        if not isinstance(scheduled_at, int):
            # a NULL or non-integer scheduled_at never keys a member: the
            # windowed query already excludes SQL NULLs, this guard keeps a
            # drifted row from raising out of the census
            continue
        key = (automation_id, int(scheduled_at))
        grouped.setdefault(key, []).append(
            (run_id, outcome, session_id, dispatch_status, attempts,
             recurring))
    members = []
    for (automation_id, scheduled_at) in sorted(grouped):
        entries = grouped[(automation_id, scheduled_at)]
        recurring = entries[0][5]
        record_present = recurring is not None
        if record_present and recurring != 0:
            # the census predicate reads recurring = 0 only: a recurring
            # record never becomes a member at all
            continue
        run_id, outcome, session_id, dispatch_status, attempts, _ = \
            entries[0]
        if len(entries) > 1:
            unknown_reason = "ambiguous"
        elif not record_present:
            unknown_reason = "aged-out"
        elif outcome not in TERMINAL_OUTCOMES and \
                dispatch_terminal_class(dispatch_status, attempts) is None:
            unknown_reason = "nonterminal"
        else:
            unknown_reason = None
        if unknown_reason is None and outcome in TERMINAL_OUTCOMES \
                and dispatch_terminal_class(dispatch_status, attempts) is None:
            # terminal-evidence boundary at the census surface (plan
            # docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
            # Task 2): the member rides the same cross-check as the read
            # path; the census's own unknown arms above keep precedence,
            # and a dispatch-terminal verdict (its payload never ran)
            # never consults
            demotion = consult_session_store(db_path, session_store_path,
                                             session_id, outcome)
            if demotion is not None:
                unknown_reason = demotion["reason"]
        if state_status == "ok":
            note_state = ("present"
                          if (automation_id, str(scheduled_at)) in state_note_keys
                          else "absent")
        else:
            note_state = UNKNOWN
        if index_status == "ok":
            bodies = {line for line in index_lines
                      if line.startswith(_correction_key(automation_id,
                                                          scheduled_at))}
            if len(bodies) > 1:
                correction_state = "ambiguous"
            else:
                correction_state = "present" if bodies else "absent"
        else:
            correction_state = UNKNOWN
        member = {
            "automation_id": automation_id,
            "scheduled_at": scheduled_at,
            "outcome": outcome,
            "session_id": session_id or UNKNOWN,
            "run_id": run_id,
            "dispatch_status": dispatch_status,
            "record_present": record_present,
            "recurring": recurring if record_present else UNKNOWN,
            "eligible": unknown_reason is None,
            "class": "eligible" if unknown_reason is None else "unknown",
            "unknown_reason": unknown_reason,
            "note_state": note_state,
            "correction_state": correction_state,
        }
        if state_status == "ok":
            member.update(_member_lineage_fields(
                state_children, automation_id, scheduled_at,
                prompt_map.get(automation_id), record_present))
        else:
            member.update({"lineage": UNKNOWN,
                           "lineage_reason": "trace-surface-%s" % state_status,
                           "lineage_retry_origin": None,
                           "prompt_consistent": None})
        if len(entries) > 1:
            member["matched_run_ids"] = sorted(entry[0] for entry in entries)
        members.append(member)

    # Reconcile target-linked memory-index liveness records against retained
    # workspace events and plans_root (plan
    # docs/history/plans/2026-11-30-carrier-fire-failure-silent-gap.md Task 1)
    if index_status == "ok":
        seen_keys = {(m["automation_id"], m["scheduled_at"]) for m in members}
        retained_by_id = {}
        for r in retained_rows:
            if not isinstance(r[2], int):
                # a NULL or non-integer scheduled_at row is excluded from
                # candidate and resume matching instead of raising
                continue
            retained_by_id.setdefault(r[1], []).append(r)
        for line in index_lines:
            rec = parse_liveness_record(line)
            if rec is None:
                continue
            if rec["target_plan"] is None and rec["resume_id"] is None:
                continue
            aid = rec["automation_id"]
            explicit_ts = rec["scheduled_at"]
            cand_rows = retained_by_id.get(aid, [])
            if explicit_ts is not None:
                matched_rows = [r for r in cand_rows
                                if int(r[2]) == int(explicit_ts)]
                resolved_ts = int(explicit_ts)
            else:
                matched_rows = cand_rows
                resolved_ts = (int(matched_rows[0][2])
                               if len(matched_rows) == 1 else None)
            if (aid, resolved_ts) in seen_keys:
                continue
            seen_keys.add((aid, resolved_ts))

            # Evaluate stale evidence: target plan or paused resume carrier
            stale_ok = False
            stale_reason = None
            if rec["target_plan"] is not None:
                p_status = _classify_target_plan(plans_root, rec["target_plan"])
                if p_status in ("completed", "absent"):
                    stale_ok = True
                elif p_status in ("plans-root-absent", "plans-root-unreadable"):
                    stale_reason = p_status
                else:
                    stale_reason = "target-plan-%s" % p_status
            if not stale_ok and rec["kind"] == "paused" and rec["resume_id"]:
                res_ok, res_reason = _evaluate_resume_carrier(
                    db_path, session_store_path, retained_by_id,
                    rec["resume_id"], rec["resume_at"])
                if res_ok:
                    stale_ok = True
                    stale_reason = None
                else:
                    stale_reason = res_reason

            # Evaluate candidate's own ledger event
            if not matched_rows:
                unknown_reason = "missing-event"
                run_id = None
                outcome = None
                session_id = None
                dispatch_status = None
                record_present = False
                recurring = UNKNOWN
            elif len(matched_rows) > 1:
                unknown_reason = "ambiguous"
                run_id = matched_rows[0][0]
                outcome = matched_rows[0][3]
                session_id = matched_rows[0][4]
                dispatch_status = matched_rows[0][5]
                record_present = matched_rows[0][7] is not None
                recurring = matched_rows[0][7] if record_present else UNKNOWN
            else:
                (run_id, _, resolved_ts, outcome, session_id,
                 dispatch_status, attempts, recurring_val) = matched_rows[0]
                resolved_ts = int(resolved_ts)
                record_present = recurring_val is not None
                recurring = recurring_val if record_present else UNKNOWN
                dclass = dispatch_terminal_class(dispatch_status, attempts)
                if not stale_ok:
                    unknown_reason = stale_reason or "stale-evidence-absent"
                elif not record_present:
                    unknown_reason = "aged-out"
                elif outcome not in TERMINAL_OUTCOMES and dclass is None:
                    unknown_reason = "nonterminal"
                else:
                    unknown_reason = None
                    if outcome in TERMINAL_OUTCOMES and dclass is None:
                        demotion = consult_session_store(
                            db_path, session_store_path, session_id, outcome)
                        if demotion is not None:
                            unknown_reason = demotion["reason"]

            if state_status == "ok" and resolved_ts is not None:
                note_state = ("present"
                              if (aid, str(resolved_ts)) in state_note_keys
                              else "absent")
            else:
                note_state = UNKNOWN
            if resolved_ts is not None:
                bodies = {l for l in index_lines
                          if l.startswith(_correction_key(aid, resolved_ts))}
                if len(bodies) > 1:
                    correction_state = "ambiguous"
                else:
                    correction_state = "present" if bodies else "absent"
            else:
                correction_state = UNKNOWN
            member = {
                "automation_id": aid,
                "scheduled_at": resolved_ts,
                "outcome": outcome,
                "session_id": session_id or UNKNOWN,
                "run_id": run_id,
                "dispatch_status": dispatch_status,
                "record_present": record_present,
                "recurring": recurring,
                "eligible": unknown_reason is None,
                "class": "eligible" if unknown_reason is None else "unknown",
                "unknown_reason": unknown_reason,
                "note_state": note_state,
                "correction_state": correction_state,
            }
            if state_status == "ok":
                member.update(_member_lineage_fields(
                    state_children, aid, resolved_ts,
                    prompt_map.get(aid), record_present))
            else:
                member.update({"lineage": UNKNOWN,
                               "lineage_reason":
                                   "trace-surface-%s" % state_status,
                               "lineage_retry_origin": None,
                               "prompt_consistent": None})
            if len(matched_rows) > 1:
                member["matched_run_ids"] = sorted(r[0] for r in matched_rows)
            members.append(member)

    members.sort(key=lambda member: (
        member["scheduled_at"] if member["scheduled_at"] is not None else -1,
        member["automation_id"],
    ))
    eligible_count = sum(1 for member in members if member["eligible"])
    if eligible_count == 0:
        unwired, unwired_reason = UNKNOWN, "no-eligible-member"
    else:
        unwired, unwired_reason = True, "no-traces"
        for bad_status in ("unsupplied", "absent", "unreadable"):
            if state_status == bad_status or index_status == bad_status:
                unwired, unwired_reason = UNKNOWN, \
                    "trace-surface-%s" % bad_status
                break
        else:
            for member in members:
                if member["note_state"] == "present" or \
                        member["correction_state"] in ("present", "ambiguous"):
                    unwired, unwired_reason = False, "traces-present"
                    break
    return {
        "status": "ok",
        "reason": "ok",
        "workspace_key": workspace_key,
        "since_ms": since_ms,
        "now_ms": now_ms,
        "members": members,
        "eligible_count": eligible_count,
        "unwired": unwired,
        "unwired_reason": unwired_reason,
        "trace_state_status": state_status,
        "trace_index_status": index_status,
    }


# ---------------------------------------------------------------------------
# Outcome notes (the existing scheduler-state notes[] shape)
# ---------------------------------------------------------------------------


def _format_outcome_note(result, correction="pending"):
    parts = [
        NOTE_PREFIX.rstrip("|"),
        "automation_id=%s" % result["automation_id"],
        "scheduled_at=%s" % result["scheduled_at"],
        "outcome=%s" % result.get("outcome"),
        "session_id=%s" % (result.get("session_id") or UNKNOWN),
        "error=%s" % (result.get("error_class") or UNKNOWN),
        "retryable=%s" % _bool_token(result.get("retryable")),
        "correction=%s" % correction,
    ]
    return "|".join(parts)


def outcome_note_text(result, correction="pending"):
    """The fixed-shape outcome note. The ``(automation_id, scheduled_at)``
    key fields and the ``correction`` status are stable; no ``type`` field
    is ever added."""
    if correction not in CORRECTION_STATUSES:
        raise ValueError("correction status must be one of %s" % (CORRECTION_STATUSES,))
    outcome = result.get("outcome")
    if outcome not in TERMINAL_OUTCOMES:
        raise ValueError("outcome note requires an explicit terminal outcome")
    return _format_outcome_note(result, correction=correction)


def _bool_token(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    return UNKNOWN


def _outcome_data_fields(note_text):
    """The outcome-data field dict of an outcome note: the fixed data
    fields only, the writer-managed ``correction`` status excluded so the
    idempotency decision compares what the runtime observed, never a
    status this module itself flips."""
    fields = parse_outcome_note(note_text)
    if fields is None:
        return None
    return {name: fields.get(name) for name in OUTCOME_DATA_FIELDS}


def parse_outcome_note(note_text):
    """Parse an outcome note into its field dict, or None when the text is
    not an outcome note. Unknown fields are tolerated for forward
    compatibility; the key fields must parse."""
    if not isinstance(note_text, str) or not note_text.startswith(NOTE_PREFIX):
        return None
    fields = {}
    for chunk in note_text.split("|"):
        if not chunk or "=" not in chunk:
            continue
        key, _, value = chunk.partition("=")
        fields[key] = value
    if "automation_id" not in fields or "scheduled_at" not in fields:
        return None
    return fields


def outcome_note_key(note_text):
    fields = parse_outcome_note(note_text)
    if fields is None:
        return None
    return (fields["automation_id"], fields["scheduled_at"])


def _load_state(state_path):
    raw = Path(state_path).read_bytes()
    return raw, json.loads(raw.decode("utf-8"))


def _atomic_write(path, payload_bytes):
    directory = os.path.dirname(os.path.abspath(str(path))) or "."
    fd, tmp_path = tempfile.mkstemp(prefix=".fire-outcome-", dir=directory)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload_bytes)
        os.replace(tmp_path, str(path))
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _targeted_notes_edit(state_path, mutate):
    """One targeted notes[] edit under the shared state-write lock: acquire,
    read, decide, re-read immediately before replace, and retry once on drift.
    On lock timeout, report unknown without writing.

    ``mutate(state_dict) -> (new_notes, outcome_dict) | None`` returns the
    new notes array and the outcome to report, or None when the decision is
    a no-op under the freshly read state (idempotent reuse, conflicting
    data, absent target).
    """
    try:
        with scheduler_state_write_lock(
            state_path, operation="fire-outcome-notes"
        ):
            for _attempt in (0, 1):
                raw, state = _load_state(state_path)
                decision = mutate(state)
                if decision is None:
                    return None
                new_notes, outcome = decision
                fresh_raw, _ = _load_state(state_path)
                if fresh_raw != raw:
                    continue  # retry against fresh bytes while still locked
                payload = json.dumps(state, ensure_ascii=False, indent=2) + "\n"
                _atomic_write(state_path, payload.encode("utf-8"))
                return outcome
    except StateWriteLockTimeout as exc:
        return {
            "status": "unknown",
            "reason": "state-write-lock-timeout",
            "wait_seconds": exc.timeout,
            "last_recorded_lock_metadata": exc.owner,
        }
    return {
        "status": "unknown",
        "reason": "state-drift-unresolved",
        "note": "second drift recorded as a loss; no write performed",
    }


def _record_note_text(state_path, note_text, now_iso):
    key = outcome_note_key(note_text)
    candidate_data = _outcome_data_fields(note_text)

    def mutate(state):
        notes = state.get("notes")
        if not isinstance(notes, list):
            notes = []
            state["notes"] = notes
        for existing in notes:
            note_value = existing.get("note") if isinstance(existing, dict) else None
            if outcome_note_key(note_value) == key:
                return None  # same-key note present; conflict decided below on data fields
        notes.append({"at": now_iso, "note": note_text})
        pruned = _apply_retention(notes)
        reason = "recorded"
        if pruned:
            reason = "recorded-with-retention-prune"
        return (notes, {"status": "recorded", "reason": reason,
                        "note": note_text, "pruned": pruned})

    outcome = _targeted_notes_edit(state_path, mutate)
    if outcome is None:
        existing = _find_note(state_path, key)
        if existing is None:
            return {"status": "unknown", "reason": "outcome-note-absent-after-noop"}
        if _outcome_data_fields(existing) == candidate_data:
            return {"status": "unchanged", "reason": "identical-note-reused",
                    "note": existing}
        return {"status": "unknown", "reason": "conflicting-outcome-data",
                "note": existing}
    return outcome


def record_outcome_note(state_path, result, now_iso):
    """Record one outcome note in the scheduler state's existing notes[]
    array, idempotent by the exact ``(automation_id, scheduled_at)`` key:
    an identical outcome-data note is reused unchanged, conflicting outcome
    data is reported unknown with no write, and retention keeps at most the
    newest 30 outcome notes by ``scheduled_at`` regardless of correction
    status, pruning only same-prefix older notes and preserving unrelated
    notes. A non-terminal result is unknown and writes nothing. The
    idempotency decision compares the outcome-data fields only; the
    writer-managed ``correction`` status is excluded, so re-recording
    identical outcome data after this module flipped the note to done or
    ambiguous is idempotent reuse, never a conflict."""
    if result.get("outcome") not in TERMINAL_OUTCOMES:
        return {"status": "unknown", "reason": "non-terminal-outcome-no-write",
                "observed_outcome": result.get("outcome")}
    note_text = outcome_note_text(result, correction="pending")
    return _record_note_text(state_path, note_text, now_iso)


def _apply_retention(notes):
    """Keep at most the newest 30 outcome notes by ``scheduled_at``
    regardless of correction status; prune only same-prefix older notes and
    preserve unrelated notes. Returns the pruned note texts."""
    outcome_entries = []
    for index, entry in enumerate(notes):
        key = outcome_note_key(entry.get("note") if isinstance(entry, dict) else None)
        if key is None:
            continue
        try:
            scheduled_at = int(key[1])
        except (TypeError, ValueError):
            scheduled_at = None
        outcome_entries.append((index, scheduled_at, entry))
    pruned = []
    if len(outcome_entries) <= RETENTION_CAP:
        return pruned
    # newest first by scheduled_at; unparseable keys sort oldest
    ordered = sorted(
        outcome_entries,
        key=lambda item: (-(item[1] if item[1] is not None else float("-inf"))),
    )
    keep_indices = {item[0] for item in ordered[:RETENTION_CAP]}
    outcome_indices = {item[0] for item in outcome_entries}
    kept = []
    for index, entry in enumerate(notes):
        if index not in outcome_indices or index in keep_indices:
            kept.append(entry)
        else:
            pruned.append(entry.get("note"))
    notes[:] = kept
    return pruned


def _find_note(state_path, key):
    try:
        _, state = _load_state(state_path)
    except (OSError, ValueError):
        return None
    for existing in state.get("notes") or []:
        note_value = existing.get("note") if isinstance(existing, dict) else None
        if outcome_note_key(note_value) == key:
            return note_value
    return None


def update_correction_status(state_path, automation_id, scheduled_at_ms,
                             new_status, now_iso=None):
    """Flip one outcome note's ``correction`` status (pending -> done once
    the memory index confirms the correction, or -> ambiguous on a
    conflicting entry) as one targeted notes[] edit under the same
    drift-retry rule. Never touches unrelated notes."""
    if new_status not in CORRECTION_STATUSES:
        raise ValueError("correction status must be one of %s" % (CORRECTION_STATUSES,))
    key = (str(automation_id), str(int(scheduled_at_ms)))

    def mutate(state):
        notes = state.get("notes")
        if not isinstance(notes, list):
            return None
        for entry in notes:
            note_value = entry.get("note") if isinstance(entry, dict) else None
            if outcome_note_key(note_value) == key:
                fields = parse_outcome_note(note_value)
                fields["correction"] = new_status
                updated = "|".join(
                    [NOTE_PREFIX.rstrip("|")]
                    + ["%s=%s" % (k, v) for k, v in fields.items()]
                )
                if updated == note_value:
                    return None
                if now_iso is not None and isinstance(entry, dict):
                    entry["at"] = now_iso
                entry["note"] = updated
                return (notes, {"status": "updated", "reason":
                                "correction-%s" % new_status, "note": updated})
        return None

    outcome = _targeted_notes_edit(state_path, mutate)
    if outcome is None:
        existing = _find_note(state_path, key)
        if existing is None:
            return {"status": "unknown", "reason": "outcome-note-absent"}
        return {"status": "unchanged", "reason": "status-already-%s" % new_status,
                "note": existing}
    return outcome


# ---------------------------------------------------------------------------
# Memory correction (append-first keyed supersession entry)
# ---------------------------------------------------------------------------


def correction_line_text(result):
    """The keyed correction line: exact key
    ``(automation_id, scheduled_at)``, explicit
    ``supersedes=<automation_id>@<scheduled_at>`` identity, one line, in
    the append-first one-line entry shape the memory index uses."""
    parts = [
        CORRECTION_PREFIX.rstrip("|"),
        "automation_id=%s" % result["automation_id"],
        "scheduled_at=%s" % result["scheduled_at"],
        "outcome=%s" % result.get("outcome"),
        "supersedes=%s@%s" % (result["automation_id"], result["scheduled_at"]),
        "session_id=%s" % (result.get("session_id") or UNKNOWN),
        "error=%s" % (result.get("error_class") or UNKNOWN),
        "retryable=%s" % _bool_token(result.get("retryable")),
    ]
    return "|".join(parts)


def _correction_key(automation_id, scheduled_at_ms):
    return "%sautomation_id=%s|scheduled_at=%s" % (
        CORRECTION_PREFIX, automation_id, int(scheduled_at_ms))


def _decide_from_lines(lines, automation_id, scheduled_at_ms,
                       expected_line=None, armed_check=True):
    """One append-first decision against the given index lines: absent,
    complete, ambiguous, blocked (armed target not uniquely identified),
    or None when absent-and-unique (appendable). The armed-target check is
    an append-side precondition only; a plain exact-key read skips it. With
    an ``expected_line``, a single existing body that differs from it is a
    conflict (ambiguous), never a coalescible match."""
    key = _correction_key(automation_id, scheduled_at_ms)
    matched = [line for line in lines if line.startswith(key)]
    if matched:
        bodies = {line for line in matched if line.startswith(CORRECTION_PREFIX)}
        if len(bodies) > 1 or (expected_line is not None
                               and bodies != {expected_line}):
            return {"status": "ambiguous", "reason": "conflicting-entries-present",
                    "matched": sorted(bodies)}
        return {"status": "complete", "reason": "identical-entry-present",
                "line": matched[0]}
    if not armed_check:
        return None  # plain read: absent, no armed-target precondition
    armed = _armed_matches(lines, automation_id)
    if len(armed) != 1:
        return {"status": "blocked",
                "reason": "armed-target-not-uniquely-identified",
                "armed_matches": armed}
    return None  # absent and uniquely identified: appendable


def _index_lines(index_path):
    path = Path(index_path)
    if not path.is_file():
        return []
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def read_correction(index_path, automation_id, scheduled_at_ms,
                    expected_line=None):
    """Read the exact correction key from the index: absent, complete (an
    identical entry), or ambiguous (conflicting entries). With an
    ``expected_line``, a single existing body that differs from it is
    ambiguous too, so a caller that derived the expected body can gate a
    done-flip on a real body match instead of any same-key hit."""
    decision = _decide_from_lines(_index_lines(index_path), automation_id,
                                  scheduled_at_ms, expected_line=expected_line,
                                  armed_check=False)
    if decision is None:
        return {"status": "absent", "matched": []}
    if decision["status"] == "complete":
        return {"status": "complete", "matched": [decision["line"]]}
    return {"status": decision["status"], "matched": decision.get("matched", [])}


def find_armed_target(index_path, automation_id, scheduled_at_ms):
    """Locate the armed memory line naming this carrier. A line matches
    when it names the automation id and is neither the correction entry
    nor an outcome-record surface. Zero or multiple matches are not a
    uniquely identified target."""
    armed = _armed_matches(_index_lines(index_path), automation_id)
    return {"unique": len(armed) == 1, "count": len(armed), "matched": armed}


def _armed_matches(lines, automation_id):
    return [
        line
        for line in lines
        if automation_id in line
        and not line.startswith(CORRECTION_PREFIX)
        and not line.startswith(NOTE_PREFIX)
    ]


def _append_correction_result(index_path, result):
    for _attempt in (0, 1):
        before = _read_bytes(index_path)
        candidate_line = correction_line_text(result)
        decision = _decide_from_lines(
            _split_lines(before), result["automation_id"],
            int(result["scheduled_at"]), expected_line=candidate_line)
        if decision is not None:
            return decision
        line = candidate_line
        if _read_bytes(index_path) != before:
            continue  # drifted between decision and write: retry once
        payload = before + (b"" if not before or before.endswith(b"\n") else b"\n") \
            + line.encode("utf-8") + b"\n"
        _atomic_write(index_path, payload)
        return {"status": "appended", "reason": "correction-appended", "line": line}
    return {"status": "unknown", "reason": "index-drift-unresolved",
            "note": "second drift recorded as a loss; no append performed"}


def append_correction(index_path, result):
    """Append the keyed correction entry, append-first: read the exact key
    first (identical entry is complete, conflicting entries are ambiguous,
    absent may append only when the armed target is uniquely identified);
    re-read before the append and let a drift retry coalesce with a peer's
    identical correction or report a conflict as ambiguous. The armed
    memory line is never rewritten. A non-terminal result is unknown and
    appends nothing."""
    if result.get("outcome") not in TERMINAL_OUTCOMES:
        return {"status": "unknown", "reason": "non-terminal-outcome-no-write",
                "observed_outcome": result.get("outcome")}
    return _append_correction_result(index_path, result)


def record_dropped_disposition(db_path, index_path, state_path, automation_id,
                               scheduled_at_ms, workspace_key, now_ms=None,
                               now_iso=None, session_db=None):
    """Bounded dropped-disposition writer for an explicitly recognized armed
    one-shot memory-index record whose fire time has passed, whose adapter
    read reports ``missing-event`` against a present/readable task-index
    store, and whose fire time lies within the workspace's retained horizon."""
    sched_ms = int(scheduled_at_ms)
    current_ms = _now_ms() if now_ms is None else int(now_ms)
    if sched_ms >= current_ms:
        return _unknown("future-fire-time", automation_id=automation_id,
                        scheduled_at=sched_ms)
    lines = _index_lines(index_path)
    armed_targets = _armed_matches(lines, automation_id)
    if len(armed_targets) != 1:
        return _unknown("dropped-source-not-unique",
                        automation_id=automation_id,
                        scheduled_at=sched_ms)
    parsed = parse_liveness_record(armed_targets[0])
    if parsed is None or parsed["kind"] != "armed" \
            or parsed["scheduled_at"] != sched_ms \
            or parsed["automation_id"] != automation_id:
        # the exact automation_id comparison refuses a substring prefix
        # match (automation-x inside automation-x.automation-y): the armed
        # source must name exactly this carrier
        return _unknown("dropped-source-not-armed-oneshot",
                        automation_id=automation_id,
                        scheduled_at=sched_ms)
    read_res = read_fire_outcome(db_path, automation_id, sched_ms,
                                 workspace_key, session_db=session_db)
    if read_res.get("status") != UNKNOWN or \
            read_res.get("reason") != "missing-event":
        return _unknown("not-missing-event", observed=read_res)
    try:
        conn = _connect_ro(db_path)
    except FileNotFoundError:
        return _unknown("missing-database")
    except sqlite3.Error as exc:
        return _unknown("db-error", detail=str(exc))
    try:
        try:
            auto_cols = _table_columns(conn, _AUTOMATIONS_TABLE)
            if auto_cols is not None and \
                    REQUIRED_CENSUS_AUTOMATION_COLUMNS.issubset(auto_cols):
                row = conn.execute(
                    "SELECT recurring FROM %s WHERE automation_id = ?"
                    " AND workspace_key = ?" % _AUTOMATIONS_TABLE,
                    (automation_id, workspace_key),
                ).fetchone()
                if row is not None and row[0] != 0:
                    return _unknown("recurring-carrier-no-dropped",
                                    automation_id=automation_id,
                                    scheduled_at=sched_ms)
            min_row = conn.execute(
                "SELECT MIN(scheduled_at) FROM %s WHERE workspace_key = ?"
                % _RUNS_TABLE,
                (workspace_key,),
            ).fetchone()
            min_sched = min_row[0] if min_row else None
        except sqlite3.Error as exc:
            return _unknown("db-error", detail=str(exc))
    finally:
        conn.close()
    if min_sched is None or sched_ms < int(min_sched):
        return _unknown("aged-out-beyond-retention-horizon",
                        automation_id=automation_id,
                        scheduled_at=sched_ms)
    dropped_result = {
        "automation_id": automation_id,
        "scheduled_at": sched_ms,
        "outcome": "dropped",
        "session_id": UNKNOWN,
        "error_class": "absent-row/within-retention",
        "retryable": None,
    }
    candidate_line = correction_line_text(dropped_result)
    existing_corr = read_correction(index_path, automation_id, sched_ms,
                                    expected_line=candidate_line)
    if existing_corr["status"] == "ambiguous":
        return _unknown("conflicting-entries-present",
                        matched=existing_corr.get("matched", []))
    stamp = now_iso or iso_from_epoch_ms(current_ms)
    note_text = _format_outcome_note(dropped_result, correction="pending")
    note_res = _record_note_text(state_path, note_text, stamp)
    if note_res.get("status") not in ("recorded", "unchanged"):
        return note_res
    corr_res = _append_correction_result(index_path, dropped_result)
    if corr_res.get("status") not in ("appended", "complete"):
        return _unknown(corr_res.get("reason", "correction-failed"),
                        detail=corr_res)
    confirmed = read_correction(index_path, automation_id, sched_ms,
                                expected_line=candidate_line)
    if confirmed["status"] == "complete":
        update_correction_status(state_path, automation_id, sched_ms, "done")
    return {
        "status": "recorded" if corr_res["status"] == "appended" else "complete",
        "outcome": "dropped",
        "automation_id": automation_id,
        "scheduled_at": sched_ms,
        "note_status": note_res.get("status"),
        "correction_status": corr_res.get("status"),
    }


def _read_bytes(index_path):
    path = Path(index_path)
    return path.read_bytes() if path.is_file() else b""


def _split_lines(raw):
    return raw.decode("utf-8", errors="replace").splitlines()


def rederive_missing_corrections(db_path, index_path, workspace_key,
                                 automation_id=None, state_path=None,
                                 since_ms=None, session_db=None):
    """Re-derive missing corrections from terminal runtime rows still
    retained for the workspace (a dispatch-terminal row counts terminal
    through :func:`dispatch_terminal_class`): for each terminal row's exact
    key, read the index; an absent correction retries the append (coalescing
    with a peer's identical entry), a conflicting body is reported
    ambiguous, and a confirmed correction marks the outcome note resolved
    (correction=done) only after the index confirms the exact derived body:
    a single same-key entry whose body differs from the derived body is
    ambiguous, keeps the note pending, and writes nothing to the index.
    Aged-out state notes are re-derived
    from the retained runtime rows; a run row aged out or a source
    unavailable yields unknown and infers nothing. An unavailable source
    (missing database, db error, missing table, or missing required
    columns) is reported as one workspace-level unknown entry instead of an
    indistinguishable empty report; a present store with no retained rows
    still reports empty (the aged-out case). Each executed terminal row's
    read rides the session-store cross-check through ``session_db`` (the
    explicit session-store path over the home fallback), so a contradicted
    row is reported unknown instead of corrected."""
    report = []
    if since_ms is None:
        since_ms = 0
    try:
        runs = read_workspace_runs(db_path, workspace_key, since_ms)
    except SourceUnavailable as exc:
        # the unavailable source must stay visible: one workspace-level
        # unknown entry instead of an empty report that reads as "no runs
        # retained"; no outcome is inferred and nothing is written
        report.append(exc.unknown_payload())
        return report
    for run in runs:
        if automation_id is not None and run["automation_id"] != automation_id:
            continue
        dispatch_class = dispatch_terminal_class(run.get("dispatch_status"),
                                                 run.get("attempts"))
        if run["outcome"] not in TERMINAL_OUTCOMES and dispatch_class is None:
            report.append({"automation_id": run["automation_id"],
                           "scheduled_at": run["scheduled_at"],
                           "status": "unknown", "reason": "nonterminal"})
            continue
        result = read_fire_outcome(db_path, run["automation_id"],
                                   run["scheduled_at"], workspace_key,
                                   session_db=session_db)
        if result.get("status") != "terminal":
            report.append({"automation_id": run["automation_id"],
                           "scheduled_at": run["scheduled_at"],
                           "status": "unknown", "reason": result.get("reason")})
            continue
        append_outcome = append_correction(index_path, result)
        entry = {"automation_id": run["automation_id"],
                 "scheduled_at": run["scheduled_at"],
                 "status": append_outcome.get("status"),
                 "reason": append_outcome.get("reason")}
        # mark the note resolved only after the index confirms the exact
        # derived body: any single same-key line is not enough, a
        # conflicting body keeps the note pending and is reported
        # ambiguous, and nothing is written to the index
        confirmed = read_correction(index_path, run["automation_id"],
                                    run["scheduled_at"],
                                    expected_line=correction_line_text(result))
        if confirmed["status"] == "complete" and state_path is not None:
            marked = update_correction_status(
                state_path, run["automation_id"], run["scheduled_at"], "done")
            entry["note_status"] = marked.get("status")
            entry["note_reason"] = marked.get("reason")
        elif confirmed["status"] == "ambiguous":
            entry["index_status"] = "ambiguous"
        report.append(entry)
    return report


# ---------------------------------------------------------------------------
# Task 1 arming leg: note grammars, the per-target child-create permit, the
# runtime-local capacity reservation, the census lineage witness,
# interrupted-create recovery, retention saturation, the parked-retry
# in-session discharge claim, and the zero-turn exit observer. The survey
# arm owns the prose workflow; every function here is keyed and fail-closed
# so unknown evidence never writes.
# ---------------------------------------------------------------------------

CARRIER_RETRY_ARM_PREFIX = "carrier-retry-arm|"
CARRIER_EXIT_PREFIX = "carrier-exit|"
PERMIT_NOTE_PREFIX = "child-create-in-progress|"
PERMIT_PHASES = ("before-create", "create-submitted")
FIRE_LINEAGE_VALUES = ("ordinary", "retry")
MARKER_RETENTION_CAP = 30
RUNTIME_LOCAL_CAP = 3
LIVE_OUTCOMES = ("pending", "progress", "in_progress")
CARRIER_EXIT_OUTCOMES = ("landed", "no-op")
EXIT_NOTE_DEDUP_AXES = ("exact-note", "key")


def retry_origin_token(automation_id, scheduled_at_ms):
    """The compact origin key carried in permit notes and returned by the
    lineage witness: ``<automation_id>@<epoch ms>`` (the
    ``supersedes=`` precedent), never a prompt body."""
    return "%s@%s" % (automation_id, int(scheduled_at_ms))


def parse_retry_origin_token(token):
    """Parse ``<automation_id>@<epoch ms>`` or None; any other shape is
    malformed and never guesses."""
    if not isinstance(token, str) or "@" not in token:
        return None
    automation_id, _, ms_text = token.rpartition("@")
    if not automation_id or not ms_text.isdigit():
        return None
    return (automation_id, int(ms_text))


def permit_note_text(claim_runtime, claim_session, claim_started_at, phase,
                     expected_fire_at, fire_lineage, retry_origin=None):
    """The optional ``children[].note`` permit token string:
    ``child-create-in-progress|claim_runtime=|claim_session=|"
    ``claim_started_at=|phase=|expected_fire_at=|fire_lineage=`` plus
    ``retry_origin=`` only for a retry. ``retry_origin`` is required for
    and forbidden to ordinary lineage; unknown phase or lineage values are
    construction errors, never notes."""
    if phase not in PERMIT_PHASES:
        raise ValueError("phase must be one of %s" % (PERMIT_PHASES,))
    if fire_lineage not in FIRE_LINEAGE_VALUES:
        raise ValueError(
            "fire_lineage must be one of %s" % (FIRE_LINEAGE_VALUES,))
    if fire_lineage == "retry":
        if parse_retry_origin_token(retry_origin or "") is None:
            raise ValueError("a retry permit requires a parseable retry_origin")
    elif retry_origin:
        raise ValueError("an ordinary permit never carries a retry_origin")
    parts = [
        PERMIT_NOTE_PREFIX.rstrip("|"),
        "claim_runtime=%s" % claim_runtime,
        "claim_session=%s" % claim_session,
        "claim_started_at=%s" % claim_started_at,
        "phase=%s" % phase,
        "expected_fire_at=%s" % expected_fire_at,
        "fire_lineage=%s" % fire_lineage,
    ]
    if fire_lineage == "retry":
        parts.append("retry_origin=%s" % retry_origin)
    return "|".join(parts)


_NOTE_TOKEN_RE = re.compile(
    r"(?:^|[|\s])(?P<key>fire_lineage|retry_origin)=(?P<value>[^\s|]+)")


def _scan_note_tokens(text, names):
    """Scan a note or prompt for the named ``key=value`` lineage tokens,
    keeping every occurrence so duplicate tokens are detectable
    downstream. The scan works over pipe-delimited note grammars and over
    free text alike."""
    values = {}
    if not isinstance(text, str):
        return values
    for match in _NOTE_TOKEN_RE.finditer(text):
        key = match.group("key")
        if key in names:
            values.setdefault(key, []).append(match.group("value"))
    return values


def parse_permit_note(note_text):
    """Parse a permit note or None. Every required token must appear
    exactly once with a valid phase and lineage value; ``retry_origin``
    must parse and rides only a retry permit."""
    if not isinstance(note_text, str) or \
            not note_text.startswith(PERMIT_NOTE_PREFIX):
        return None
    required = ("claim_runtime", "claim_session", "claim_started_at",
                "phase", "expected_fire_at", "fire_lineage")
    fields = {}
    for chunk in note_text.split("|"):
        if not chunk or "=" not in chunk:
            continue
        key, _, value = chunk.partition("=")
        if key in fields and (key in required or key == "retry_origin"):
            return None  # a duplicate token is malformed, never guessed
        fields[key] = value
    if any(not fields.get(key) for key in required):
        return None
    if fields["phase"] not in PERMIT_PHASES:
        return None
    if fields["fire_lineage"] not in FIRE_LINEAGE_VALUES:
        return None
    permit = {key: fields[key] for key in required}
    permit["retry_origin"] = None
    if "retry_origin" in fields:
        if fields["fire_lineage"] != "retry" or \
                parse_retry_origin_token(fields["retry_origin"]) is None:
            return None
        permit["retry_origin"] = fields["retry_origin"]
    return permit


def retry_marker_text(automation_id, scheduled_at_ms, disposition,
                      carrier=None, carrier_scheduled_at=None,
                      payload_path=None):
    """The ``carrier-retry-arm|`` arming marker text. Null members render
    as ``null``, a None ``scheduled_at`` included, so a
    missing origin stays visibly invalid to the retention guard."""
    if disposition not in ("armed", "parked"):
        raise ValueError("disposition must be armed or parked")
    parts = [
        CARRIER_RETRY_ARM_PREFIX.rstrip("|"),
        "automation_id=%s" % automation_id,
        "scheduled_at=%s" % (int(scheduled_at_ms) if scheduled_at_ms is not None
                             else "null"),
        "disposition=%s" % disposition,
        "carrier=%s" % (carrier if carrier else "null"),
        "carrier_scheduled_at=%s" % (int(carrier_scheduled_at)
                                     if carrier_scheduled_at is not None
                                     else "null"),
        "payload_path=%s" % (payload_path if payload_path else "null"),
    ]
    return "|".join(parts)


def parse_retry_marker(note_text):
    """Parse a ``carrier-retry-arm|`` marker or None. ``null`` members
    parse as None; an invalid ``scheduled_at`` parses as None so the
    retention guard reads the marker as protected, never as prunable."""
    if not isinstance(note_text, str) or \
            not note_text.startswith(CARRIER_RETRY_ARM_PREFIX):
        return None
    fields = {}
    for chunk in note_text.split("|"):
        if not chunk or "=" not in chunk:
            continue
        key, _, value = chunk.partition("=")
        fields[key] = value
    if not fields.get("automation_id") or not fields.get("disposition"):
        return None
    if fields["disposition"] not in ("armed", "parked"):
        return None
    carrier = fields.get("carrier")
    carrier = carrier if carrier not in (None, "", "null") else None
    carrier_raw = fields.get("carrier_scheduled_at")
    carrier_sched = None
    if carrier_raw not in (None, "", "null"):
        try:
            carrier_sched = int(carrier_raw)
        except (TypeError, ValueError):
            carrier_sched = None
    payload = fields.get("payload_path")
    payload = payload if payload not in (None, "", "null") else None
    return {
        "automation_id": fields["automation_id"],
        "scheduled_at": _parse_ts_ms(fields.get("scheduled_at")),
        "disposition": fields["disposition"],
        "carrier": carrier,
        "carrier_scheduled_at": carrier_sched,
        "payload_path": payload,
    }


def carrier_exit_note_text(automation_id, scheduled_at_ms, outcome, detail):
    """The ``carrier-exit|`` note text; ``scheduled_at`` is epoch ms or the
    literal ``null`` for an unscheduled session."""
    if outcome not in CARRIER_EXIT_OUTCOMES:
        raise ValueError("outcome must be one of %s" % (CARRIER_EXIT_OUTCOMES,))
    parts = [
        CARRIER_EXIT_PREFIX.rstrip("|"),
        "automation_id=%s" % (automation_id if automation_id is not None
                              else "null"),
        "scheduled_at=%s" % (int(scheduled_at_ms)
                             if scheduled_at_ms is not None else "null"),
        "outcome=%s" % outcome,
        "detail=%s" % detail,
    ]
    return "|".join(parts)


def parse_carrier_exit_note(note_text):
    """Parse a ``carrier-exit|`` note or None; the key members must be
    present for the note to be the keyed record."""
    if not isinstance(note_text, str) or \
            not note_text.startswith(CARRIER_EXIT_PREFIX):
        return None
    fields = {}
    for chunk in note_text.split("|"):
        if not chunk or "=" not in chunk:
            continue
        key, _, value = chunk.partition("=")
        fields[key] = value
    if not fields.get("automation_id") or not fields.get("scheduled_at") \
            or not fields.get("outcome"):
        return None
    return fields


def carrier_exit_note_key(note_text):
    fields = parse_carrier_exit_note(note_text)
    if fields is None:
        return None
    return (fields["automation_id"], fields["scheduled_at"])


def _identity_token(value):
    return value if isinstance(value, str) and value.strip() else None


def _entry_base_target(target):
    """The target a children[] entry or park names, stripped of the
    ``(idle)`` and ``(in-session)`` record markers (the legacy
    ``(authoring, in-session)`` spelling included)."""
    text = (target or "").strip()
    for marker in (" (in-session)", " (idle)", " (authoring, in-session)"):
        if text.endswith(marker):
            text = text[: -len(marker)].strip()
    return text


def unresolved_permit_for_target(children, target):
    """The unresolved permit row (phase before-create or create-submitted)
    naming the target, or None. The permit row is the sole source of that
    target's in-flight owner and phase."""
    for entry in children or []:
        if not isinstance(entry, dict):
            continue
        if _entry_base_target(entry.get("target") or "") != target:
            continue
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        if permit and permit.get("phase") in PERMIT_PHASES:
            return entry
    return None


def lineage_tokens(text):
    """Read the fire-time lineage tokens from any note or prompt text.
    Returns ``{"state": "absent"}`` when neither token appears,
    ``{"state": "malformed", "reason": ...}`` on duplicate or invalid
    tokens, and ``{"state": "ok", "fire_lineage": ..., "retry_origin":
    (id, ms)|None}`` otherwise. A bare ``retry_origin`` reads as retry
    lineage; an ``ordinary`` snapshot carrying an origin is malformed."""
    values = _scan_note_tokens(text, ("fire_lineage", "retry_origin"))
    fire_lineage = values.get("fire_lineage", [])
    retry_origin = values.get("retry_origin", [])
    if not fire_lineage and not retry_origin:
        return {"state": "absent"}
    if len(fire_lineage) > 1 or len(retry_origin) > 1:
        return {"state": "malformed", "reason": "duplicate-lineage-token"}
    origin = None
    if retry_origin:
        origin = parse_retry_origin_token(retry_origin[0])
        if origin is None:
            return {"state": "malformed", "reason": "malformed-retry-origin"}
    if fire_lineage and fire_lineage[0] not in FIRE_LINEAGE_VALUES:
        return {"state": "malformed", "reason": "invalid-fire-lineage"}
    if fire_lineage and fire_lineage[0] == "ordinary":
        if origin is not None:
            return {"state": "malformed",
                    "reason": "ordinary-with-retry-origin"}
        return {"state": "ok", "fire_lineage": "ordinary", "retry_origin": None}
    return {"state": "ok", "fire_lineage": "retry", "retry_origin": origin}


def lineage_from_children(children, automation_id, scheduled_at_ms):
    """Join the fire-ledger key to the unique scheduler-state child entry
    by ``(automation_id, fire_at)`` and read its immutable fire-time
    note snapshot. Missing or duplicate child proof, a missing note, and
    malformed, duplicate, or stale tokens are unknown and never guess."""
    matches = []
    for entry in children or []:
        if not isinstance(entry, dict):
            continue
        if entry.get("automation_id") != automation_id:
            continue
        fire_ms = _parse_ts_ms(entry.get("fire_at"))
        if fire_ms is None or int(fire_ms) != int(scheduled_at_ms):
            continue
        matches.append(entry)
    if not matches:
        return {"state": "unknown", "reason": "missing-child-proof"}
    if len(matches) > 1:
        return {"state": "unknown", "reason": "duplicate-child-proof"}
    note = matches[0].get("note")
    if not isinstance(note, str) or not note.strip():
        return {"state": "unknown", "reason": "missing-lineage-snapshot"}
    tokens = lineage_tokens(note)
    if tokens["state"] == "absent":
        return {"state": "unknown", "reason": "missing-lineage-snapshot"}
    if tokens["state"] == "malformed":
        return {"state": "unknown", "reason": tokens["reason"]}
    origin = tokens.get("retry_origin")
    if tokens["fire_lineage"] == "retry":
        if origin is not None:
            span = int(scheduled_at_ms) - int(origin[1])
            if origin[1] > int(scheduled_at_ms) or span > DEFAULT_WINDOW_MS:
                return {"state": "unknown", "reason": "stale-origin",
                        "fire_lineage": "retry",
                        "retry_origin": {"automation_id": origin[0],
                                         "scheduled_at": origin[1]}}
            return {"state": "keyed", "reason": "ok", "fire_lineage": "retry",
                    "retry_origin": {"automation_id": origin[0],
                                     "scheduled_at": origin[1]}}
        return {"state": "unknown", "reason": "missing-retry-origin"}
    return {"state": "ordinary", "reason": "ok", "fire_lineage": "ordinary",
            "retry_origin": None}


def prompt_lineage_agreement(prompt, fire_lineage, retry_origin=None,
                             strict=False):
    """Compare an available current prompt with the immutable child-note
    fire-time snapshot. Returns ``("unavailable", ...)`` for a missing or
    empty prompt, ``("conflict", reason)`` when any lineage token
    disagrees, and ``("agree", reason)`` otherwise. Under ``strict``
    (the repair path) a retry snapshot additionally requires the exact
    origin key in the prompt; the witness path treats the snapshot as
    governing when the prompt carries no lineage tokens."""
    if not isinstance(prompt, str) or not prompt.strip():
        return ("unavailable", "prompt-unavailable")
    tokens = lineage_tokens(prompt)
    if tokens["state"] == "absent":
        if strict and fire_lineage == "retry":
            return ("conflict", "prompt-missing-retry-origin")
        return ("agree", "no-lineage-tokens")
    if tokens["state"] == "malformed":
        return ("conflict", tokens.get("reason", "prompt-malformed"))
    prompt_lineage = tokens.get("fire_lineage")
    prompt_origin = tokens.get("retry_origin")
    if prompt_lineage is not None and prompt_lineage != fire_lineage:
        return ("conflict", "prompt-lineage-mismatch")
    if fire_lineage == "retry":
        if strict and prompt_origin is None:
            return ("conflict", "prompt-missing-retry-origin")
        if prompt_origin is not None and retry_origin is not None \
                and tuple(prompt_origin) != tuple(retry_origin):
            return ("conflict", "prompt-retry-origin-mismatch")
    elif prompt_origin is not None:
        return ("conflict", "prompt-carries-retry-origin")
    return ("agree", "prompt-lineage-agrees")


def _read_automation_prompt(db_path, workspace_key, automation_id):
    """The current automation prompt, or None when the record is absent,
    the schema lacks the column, or the read fails; None is an absent
    field, never an empty agreement."""
    try:
        conn = _connect_ro(db_path)
    except (FileNotFoundError, sqlite3.Error):
        return None
    try:
        try:
            columns = _table_columns(conn, _AUTOMATIONS_TABLE)
            if columns is None or \
                    not REQUIRED_AUTOMATION_COLUMNS.issubset(columns):
                return None
            row = conn.execute(
                "SELECT prompt FROM %s WHERE automation_id = ?"
                " AND workspace_key = ?" % _AUTOMATIONS_TABLE,
                (automation_id, workspace_key)).fetchone()
        except sqlite3.Error:
            return None
    finally:
        conn.close()
    if not row or not isinstance(row[0], str) or not row[0].strip():
        return None
    return row[0]


def classify_fire_lineage(db_path, state_path, automation_id, scheduled_at_ms,
                          workspace_key, session_db=None):
    """The census lineage witness: join the terminal fire-ledger row to the
    unique scheduler-state child entry by ``(automation_id, scheduled_at)``
    and classify ``ordinary``, ``keyed`` (with its parsed ``retry_origin``),
    or unknown. The child note is the fire-time snapshot; a current prompt,
    when available, is only a consistency check and a conflicting prompt
    demotes. The returned payload carries structured members only and never
    a prompt body. Duplicate run rows for the key, a nonterminal row, and
    every session-store demotion pass through as the row read's unknown."""
    row = read_fire_outcome(db_path, automation_id, scheduled_at_ms,
                            workspace_key, session_db=session_db)
    if row.get("status") != "terminal":
        return row
    try:
        _, state = _load_state(state_path)
    except (OSError, ValueError):
        return _unknown("state-unreadable", automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    children = state.get("children") if isinstance(state, dict) else None
    snapshot = lineage_from_children(
        children if isinstance(children, list) else [],
        automation_id, scheduled_at_ms)
    if snapshot["state"] == "unknown":
        return _unknown(snapshot["reason"], automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    prompt = _read_automation_prompt(db_path, workspace_key, automation_id)
    agree, _reason = prompt_lineage_agreement(
        prompt, snapshot["fire_lineage"], snapshot.get("retry_origin"))
    if agree == "conflict":
        return _unknown("prompt-conflict", automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    return {
        "status": "terminal",
        "reason": "ok",
        "lineage": snapshot["state"],
        "retry_origin": snapshot.get("retry_origin"),
        "automation_id": automation_id,
        "scheduled_at": int(scheduled_at_ms),
        "workspace_key": workspace_key,
        "run_id": row.get("run_id"),
        "outcome": row.get("outcome"),
        "session_id": row.get("session_id"),
        "prompt_consistent": True if agree == "agree" else None,
    }


def _member_lineage_fields(state_children, automation_id, scheduled_at_ms,
                           prompt=None, record_present=False):
    """The per-member lineage lens the census verdict reports beside each
    member: report-only classification from the unique child-note snapshot,
    with the prompt used only as a consistency check and never returned."""
    snapshot = lineage_from_children(state_children, automation_id,
                                     scheduled_at_ms)
    fields = {
        "lineage": UNKNOWN,
        "lineage_reason": snapshot.get("reason"),
        "lineage_retry_origin": None,
        "prompt_consistent": None,
    }
    if snapshot["state"] == "keyed":
        fields["lineage"] = "keyed"
        origin = snapshot.get("retry_origin") or {}
        fields["lineage_retry_origin"] = retry_origin_token(
            origin.get("automation_id"), origin.get("scheduled_at"))
    elif snapshot["state"] == "ordinary":
        fields["lineage"] = "ordinary"
    if snapshot["state"] in ("ordinary", "keyed") and record_present:
        agree, _reason = prompt_lineage_agreement(
            prompt, snapshot["fire_lineage"], snapshot.get("retry_origin"))
        fields["prompt_consistent"] = True if agree == "agree" else (
            False if agree == "conflict" else None)
    return fields


def _targeted_state_edit(state_path, mutate, operation="fire-outcome-state",
                         now_ms=None, precondition=None, db_path=None):
    """The targeted-edit worker for Task 1's keyed state writes: acquire
    the shared state-write lock, read, let ``mutate(state)`` decide and
    mutate in place, apply child lifecycle cleanup before the mutation,
    re-read immediately before replace, and retry once on drift. ``mutate``
    returns an outcome dict; a truthy ``no_write`` key records a
    decision-only outcome (a failed recheck, idempotent reuse) and performs
    no write. An optional precondition can reject stale/missing keyed writes
    before cleanup and preserve their selected row through the mutation.
    Lock timeout and unresolved drift report unknown without writing."""
    try:
        with scheduler_state_write_lock(state_path, operation=operation):
            for _attempt in (0, 1):
                raw, state = _load_state(state_path)
                preserve_entry = None
                if precondition is not None:
                    precondition_result = precondition(state)
                    if precondition_result is not None:
                        decision, preserve_entry = precondition_result
                        if decision is not None:
                            return decision
                cleanup = _cleanup_child_rows(
                    state, _now_ms() if now_ms is None else int(now_ms),
                    preserve_entry=preserve_entry, db_path=db_path)
                decision = mutate(state)
                if decision.get("no_write"):
                    return decision
                if operation == "child-append":
                    decision.setdefault("pruned_targets", [])
                    if cleanup["released"]:
                        decision["released_targets"] = cleanup["released"]
                fresh_raw, _ = _load_state(state_path)
                if fresh_raw != raw:
                    continue  # retry against fresh bytes while still locked
                payload = json.dumps(state, ensure_ascii=False, indent=2) + "\n"
                _atomic_write(state_path, payload.encode("utf-8"))
                return decision
    except StateWriteLockTimeout as exc:
        return {
            "status": UNKNOWN,
            "reason": "state-write-lock-timeout",
            "wait_seconds": exc.timeout,
            "last_recorded_lock_metadata": exc.owner,
        }
    except StateWriteValidationError as exc:
        # a composing write introduced an incomplete children entry: the
        # write was refused before the atomic replace, so the state file
        # bytes are unchanged; consumers classify by the reason token
        return {
            "status": UNKNOWN,
            "reason": "children-shape-refused: " + ", ".join(exc.missing_keys),
        }
    return {
        "status": UNKNOWN,
        "reason": "state-drift-unresolved",
        "note": "second drift recorded as a loss; no write performed",
    }


def _child_entry_protected(entry, lineage_keys=None):
    """Return whether the row has no terminal disposition yet or is an
    unresolved create permit/claimant. Time-window readers are evaluated by
    :func:`_cleanup_child_rows` against the whole state."""
    if not isinstance(entry, dict):
        return True
    note = entry.get("note")
    if isinstance(note, str):
        permit = parse_permit_note(note)
        if permit and permit.get("phase") in PERMIT_PHASES:
            return True
    if entry.get("outcome") in LIVE_OUTCOMES:
        return True
    if entry.get("outcome") not in TERMINAL_OUTCOMES:
        return True
    if lineage_keys and isinstance(note, str):
        tokens = lineage_tokens(note)
        if tokens.get("state") == "ok" and \
                tokens.get("fire_lineage") == "retry" and \
                tokens.get("retry_origin") in lineage_keys:
            return True
    return False


def _unresolved_marker_keys(notes):
    """The keys of every ``carrier-retry-arm|`` marker whose retry payload
    is still recorded (armed or parked; a finalized marker has null
    ``payload_path`` and its key no longer protects claimant rows), for
    the trim paths' claimant-row preservation (added 2026-12-05, the
    retry-claim-execution-recovery plan)."""
    keys = set()
    for note_entry in notes or []:
        marker = parse_retry_marker(
            note_entry.get("note") if isinstance(note_entry, dict)
            else None)
        if marker is not None and marker.get("payload_path"):
            keys.add((marker.get("automation_id"),
                      marker.get("scheduled_at")))
    return keys


def _task_index_terminal_event_ms(entry, db_path=None):
    """Read the unique matching terminal task-index event time, or return
    ``None`` when the store, row, terminal state, or timestamp is unknown.
    ``db_path`` is the caller's adapter-selected ledger; an absent one is
    no evidence (no home fallback). Child rows lack a workspace key, so
    ambiguous cross-workspace matches fail closed."""
    automation_id = entry.get("automation_id")
    scheduled_at = _parse_ts_ms(entry.get("fire_at"))
    if not automation_id or db_path is None:
        return None
    try:
        conn = _connect_ro(Path(db_path))
    except (OSError, sqlite3.Error):
        return None
    try:
        columns = _table_columns(conn, _RUNS_TABLE)
        if columns is None or not REQUIRED_RUN_COLUMNS.issubset(columns):
            return None
        query = (
            "SELECT outcome, dispatch_status, attempts, updated_at, created_at"
            " FROM %s WHERE automation_id = ?" % _RUNS_TABLE)
        params = (automation_id,)
        if scheduled_at is not None:
            query += " AND scheduled_at = ?"
            params += (int(scheduled_at),)
        rows = conn.execute(query, params).fetchall()
    except sqlite3.Error:
        return None
    finally:
        conn.close()
    if len(rows) != 1:
        return None
    outcome, dispatch_status, attempts, updated_at, created_at = rows[0]
    if outcome not in TERMINAL_OUTCOMES:
        try:
            dispatch_event = dispatch_terminal_class(dispatch_status, attempts)
        except (TypeError, ValueError, OverflowError):
            return None
        if dispatch_event is None:
            return None
    updated_ms = _task_index_stamp_ms(updated_at)
    return updated_ms if updated_ms is not None else \
        _task_index_stamp_ms(created_at)


def _task_index_stamp_ms(value):
    """Parse the task-index epoch or ISO timestamp, accepting numeric REAL
    timestamps without changing the state-file ISO parser."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        try:
            return int(value)
        except (OverflowError, ValueError):
            return None
    return _parse_ts_ms(value)


def _retry_reader_needs_row(entry, children, now_ms):
    """Whether the exact retry reader can still select this failed row."""
    if not isinstance(entry, dict) or entry.get("outcome") != "failed":
        return False
    fire_ms = _parse_ts_ms(entry.get("fire_at"))
    if fire_ms is None or not within_own_slot(fire_ms, now_ms):
        return False
    snapshot = lineage_from_children(children, entry.get("automation_id"),
                                     fire_ms)
    return snapshot.get("state") == "ordinary"


def _cleanup_child_rows(state, now_ms, preserve_entry=None, db_path=None):
    """Apply lifecycle retention in-place while the caller holds the state
    write lock. Rows without terminal outcomes, unresolved permits, and
    unresolved claimant lineage remain. Failed scheduled rows remain for
    the retry reader's own-slot window or the task-index liveness reader's
    24-hour terminal-event window. When that event is readable but the row
    lacks a local anchor, stamp it at max(now, event time); an unreadable or
    nonterminal event keeps the row for a later mutation. In-session rows
    use the six-hour in-session lane horizon and never invent task-index
    evidence."""
    children = state.get("children")
    if not isinstance(children, list):
        return {"released": []}
    lineage_keys = _unresolved_marker_keys(state.get("notes") or [])
    retained = []
    released = []

    def ledger_event_ms(entry):
        # Rows without runtime_id predate runtime tagging (commit 80cc535db);
        # the ZCode runtime was the only writer then, so they stay eligible.
        if entry.get("runtime_id") not in (None, LEDGER_RUNTIME_ID):
            return None
        return _task_index_terminal_event_ms(entry, db_path)

    for entry in children:
        if entry is preserve_entry:
            retained.append(entry)
            continue
        if _child_entry_protected(entry, lineage_keys=lineage_keys):
            retained.append(entry)
            continue
        if not isinstance(entry, dict):
            retained.append(entry)
            continue
        fire_ms = _parse_ts_ms(entry.get("fire_at"))
        has_task_index_identity = bool(entry.get("automation_id") and
                                        fire_ms is not None)
        checked_ms = _parse_ts_ms(entry.get("outcome_checked_at"))
        if entry.get("outcome") == "failed" and \
                entry.get("automation_id") and fire_ms is None:
            # An unparseable fire time cannot satisfy retry lineage. Resolve
            # terminal evidence by automation id only when that lookup is
            # unique; unknown or ambiguous evidence remains fail-closed.
            if checked_ms is None:
                event_ms = ledger_event_ms(entry)
                if event_ms is None:
                    retained.append(entry)
                    continue
                checked_ms = max(int(now_ms), event_ms)
                entry["outcome_checked_at"] = iso_from_epoch_ms(checked_ms)
            if now_ms <= checked_ms + DEFAULT_WINDOW_MS:
                retained.append(entry)
            else:
                released.append(entry.get("target"))
            continue
        if entry.get("outcome") == "failed" and has_task_index_identity:
            if checked_ms is None:
                event_ms = ledger_event_ms(entry)
                if event_ms is None:
                    retained.append(entry)
                    continue
                checked_ms = max(int(now_ms), event_ms)
                entry["outcome_checked_at"] = iso_from_epoch_ms(checked_ms)
            if now_ms <= checked_ms + DEFAULT_WINDOW_MS or \
                    _retry_reader_needs_row(entry, children, now_ms):
                retained.append(entry)
                continue
        elif not entry.get("automation_id"):
            if _parse_ts_ms(entry.get("outcome_checked_at")) is None:
                entry["outcome_checked_at"] = iso_from_epoch_ms(now_ms)
            created_ms = _parse_ts_ms(entry.get("created_at"))
            if created_ms is None or \
                    now_ms <= created_ms + IN_SESSION_LANE_WINDOW_MS:
                retained.append(entry)
                continue
        # Successful scheduled rows have no failure-attribution or retry
        # reader; expired failed scheduled rows also reach this release arm.
        released.append(entry.get("target"))
    state["children"] = retained
    return {"released": released}


def append_child_row(state_path, entry, now_ms=None, db_path=None):
    """Append one child row through the shared lock-bound lifecycle cleanup.
    There is no retained-row count limit or count-driven append deferral."""
    def mutate(state):
        children = state.get("children")
        if not isinstance(children, list):
            children = []
            state["children"] = children
        validate_children_required_keys([entry])
        children.append(entry)
        return {"status": "appended", "reason": "child-row-recorded",
                "target": entry.get("target")}
    return _targeted_state_edit(state_path, mutate, operation="child-append",
                                now_ms=now_ms, db_path=db_path)


def runtime_local_capacity(children, live_worker_rows, deciding_runtime,
                           cap=RUNTIME_LOCAL_CAP):
    """The deciding runtime's live-worker count plus every unresolved
    same-runtime permit, each counted once. Active workers come from the
    runtime listing rows and the live pending children[] rows (permit rows
    excluded, they count through their own permit); a fully identified
    (runtime_id, session_id) pair deduplicates across both sources and lets
    a permit represented by its matching live row count once inside that
    row's slot. A permit is excluded from the local count only when its
    ``claim_runtime`` and ``claim_session`` exactly match a row's identity;
    missing, null, malformed, or conflicting identity stays unknown/shared
    and counts conservatively against the deciding runtime."""
    slots = 0
    unknown_identities = 0
    represented = set()

    def worker_identity(row):
        if not isinstance(row, dict):
            return (None, None)
        return (_identity_token(row.get("runtime_id")),
                _identity_token(row.get("session_id")))

    for row in live_worker_rows or []:
        rid, sid = worker_identity(row)
        if rid is None or sid is None:
            slots += 1
            unknown_identities += 1
            continue
        if (rid, sid) in represented:
            continue
        represented.add((rid, sid))
        if rid == deciding_runtime:
            slots += 1
    for entry in children or []:
        if not isinstance(entry, dict):
            continue
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        if permit and permit.get("phase") in PERMIT_PHASES:
            continue  # a permit counts through its own claim below
        if entry.get("outcome") not in LIVE_OUTCOMES:
            continue  # terminal rows occupy no live capacity slot
        rid, sid = worker_identity(entry)
        if rid is None or sid is None:
            slots += 1
            unknown_identities += 1
            continue
        if (rid, sid) in represented:
            continue
        represented.add((rid, sid))
        if rid == deciding_runtime:
            slots += 1
    permits_local = 0
    for entry in children or []:
        if not isinstance(entry, dict):
            continue
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        if not permit or permit.get("phase") not in PERMIT_PHASES:
            continue
        claim_rid = _identity_token(permit.get("claim_runtime"))
        claim_sid = _identity_token(permit.get("claim_session"))
        if claim_rid is not None and claim_sid is not None \
                and (claim_rid, claim_sid) in represented:
            if claim_rid == deciding_runtime:
                permits_local += 1
            continue  # already represented by its matching live row: once
        if claim_rid == deciding_runtime:
            slots += 1
            permits_local += 1
        else:
            # another-runtime tag without exact corroborating row identity
            # is unknown/shared and counts conservatively
            slots += 1
            permits_local += 1
    return {
        "status": "ok",
        "count": slots,
        "cap": cap,
        "admits": slots < cap,
        "unresolved_permits_considered": permits_local,
        "unknown_identities": unknown_identities,
    }


def _new_permit_child_entry(target, kind, note, stamp,
                            dispatch_plan_sha=None):
    return {
        "automation_id": None,
        "kind": kind,
        "target": target,
        "created_at": stamp,
        "requested_at": None,
        "fire_at": None,
        "quota_status": "ok",
        "outcome": "pending",
        "outcome_checked_at": None,
        "progress_mark": None,
        "resume_count": 0,
        "outcome_reason": None,
        "dispatch_plan_sha": dispatch_plan_sha,
        "quota_signal": None,
        "worktree": None,
        "note": note,
    }


def acquire_child_create_permit(state_path, target, kind, claim_runtime,
                                claim_session, expected_fire_at, fire_lineage,
                                retry_origin=None, now_iso=None,
                                live_worker_rows=None, cap=RUNTIME_LOCAL_CAP,
                                same_target_park="preserve",
                                dispatch_plan_sha=None, now_ms=None,
                                db_path=None):
    """One per-target child-create permit acquisition under
    ``scheduler_state_write_lock``: recheck target collisions, the
    same-target park, retry-origin state, the absence of an unresolved
    permit for the target, and the active runtime's cap of three (each
    same-runtime unresolved permit counting once, other-runtime permits
    excluded only on exact corroborated identity), then append the
    standard child row with ``outcome=pending`` and the permit note while
    ``fire_at`` and the automation id stay null. Distinct eligible targets
    proceed under their own permits. ``same_target_park="prevent"`` is the
    initial retry claim's reading (an active same-target park prevents the
    claim); ``"preserve"`` is ordinary Step 5 dispatch reading an existing
    retained park. Unverifiable identity creates nothing."""
    if fire_lineage not in FIRE_LINEAGE_VALUES:
        return _unknown("invalid-fire-lineage", target=target)
    if fire_lineage == "retry" and \
            parse_retry_origin_token(retry_origin or "") is None:
        return _unknown("retry-origin-required", target=target)
    if fire_lineage == "ordinary" and retry_origin:
        return _unknown("ordinary-forbids-retry-origin", target=target)
    if not _identity_token(claim_runtime) or not _identity_token(claim_session):
        return _unknown("identity-unavailable", target=target)
    stamp = now_iso or iso_from_epoch_ms(_now_ms())
    current_ms = _now_ms() if now_ms is None else int(now_ms)
    note = permit_note_text(claim_runtime, claim_session, stamp,
                            "before-create", expected_fire_at, fire_lineage,
                            retry_origin=retry_origin)
    origin_key = parse_retry_origin_token(retry_origin) \
        if fire_lineage == "retry" else None

    def mutate(state):
        children = state.get("children")
        if not isinstance(children, list):
            children = []
            state["children"] = children
        park = state.get("pending_dispatch")
        park_names_target = isinstance(park, dict) and \
            _entry_base_target(park.get("target") or "") == target
        # target collisions: an active same-target child (the target's own
        # unresolved permit row is not a collision with itself)
        for entry in children:
            if not isinstance(entry, dict) or \
                    _entry_base_target(entry.get("target") or "") != target \
                    or entry.get("outcome") not in LIVE_OUTCOMES:
                continue
            entry_note = entry.get("note")
            entry_permit = parse_permit_note(entry_note) \
                if isinstance(entry_note, str) else None
            if entry_permit and entry_permit.get("phase") in PERMIT_PHASES:
                continue
            return {"status": UNKNOWN,
                    "reason": "same-target-child-in-flight",
                    "target": target, "no_write": True}
        # a same-target park
        if park_names_target and same_target_park == "prevent":
            return {"status": UNKNOWN, "reason": "same-target-park-prevents-claim",
                    "target": target, "no_write": True}
        # retry-origin state: a permit reserving the key or a decided marker
        if origin_key is not None:
            for entry in children:
                entry_note = entry.get("note")
                permit = parse_permit_note(entry_note) \
                    if isinstance(entry_note, str) else None
                if permit and permit.get("phase") in PERMIT_PHASES and \
                        parse_retry_origin_token(
                            permit.get("retry_origin") or "") == origin_key:
                    return {"status": UNKNOWN,
                            "reason": "retry-key-reserved-by-permit",
                            "target": target, "no_write": True}
            for existing in state.get("notes") or []:
                marker = parse_retry_marker(
                    existing.get("note") if isinstance(existing, dict) else None)
                if marker and (marker.get("automation_id"),
                               marker.get("scheduled_at")) == origin_key:
                    return {"status": UNKNOWN,
                            "reason": "retry-key-already-decided",
                            "target": target, "no_write": True}
            block = marker_retention_block(state.get("notes") or [],
                                           current_ms)
            if block is not None:
                return {"status": "held", "reason": "marker-retention-saturated",
                        "target": target, "no_write": True}
        # absence of an unresolved permit for the target
        if unresolved_permit_for_target(children, target) is not None:
            return {"status": UNKNOWN, "reason": "same-target-permit-unresolved",
                    "target": target, "no_write": True}
        # the active runtime's cap of three under the permit lock
        capacity = runtime_local_capacity(children, live_worker_rows,
                                          claim_runtime, cap=cap)
        if not capacity["admits"]:
            return {"status": UNKNOWN, "reason": "runtime-local-capacity-full",
                    "target": target, "capacity": capacity, "no_write": True}
        entry = _new_permit_child_entry(target, kind, note, stamp,
                                        dispatch_plan_sha=dispatch_plan_sha)
        validate_children_required_keys([entry])
        children.append(entry)
        return {"status": "recorded", "reason": "permit-recorded",
                "target": target, "expected_fire_at": expected_fire_at,
                "note": note}
    return _targeted_state_edit(state_path, mutate,
                                operation="child-create-permit",
                                now_ms=current_ms, db_path=db_path)


def _replace_note_token(note_text, key, value):
    chunks = [
        "%s=%s" % (key, value)
        if "=" in chunk and chunk.partition("=")[0] == key else chunk
        for chunk in note_text.split("|")
    ]
    return "|".join(chunks)


def _strip_note_token(note_text, key):
    return "|".join(
        chunk for chunk in note_text.split("|")
        if not ("=" in chunk and chunk.partition("=")[0] == key))


def mark_permit_submitted(state_path, target, db_path=None):
    """Atomically move the target's permit ``phase=before-create`` to
    ``phase=create-submitted`` under the lock, preserving every other
    token. This runs immediately before the external create call, which
    itself stays outside the lock. A permit already submitted is refused
    (its submission is uncertain; a second create is never issued)."""
    def mutate(state):
        children = state.get("children") or []
        entry = unresolved_permit_for_target(children, target)
        if entry is None:
            return {"status": UNKNOWN, "reason": "permit-absent",
                    "target": target, "no_write": True}
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        if permit is None:
            return {"status": UNKNOWN, "reason": "permit-note-unparseable",
                    "target": target, "no_write": True}
        if permit["phase"] == "create-submitted":
            return {"status": UNKNOWN, "reason": "permit-already-submitted",
                    "target": target, "no_write": True}
        entry["note"] = _replace_note_token(note, "phase", "create-submitted")
        return {"status": "recorded", "reason": "phase-create-submitted",
                "target": target}
    return _targeted_state_edit(state_path, mutate,
                                operation="permit-submitted", db_path=db_path)


def _find_origin_marker(state, origin_token):
    """The first notes[] entry carrying a ``carrier-retry-arm|`` marker for
    the origin key, or None."""
    origin = parse_retry_origin_token(origin_token)
    if origin is None:
        return None
    for entry in state.get("notes") or []:
        marker = parse_retry_marker(
            entry.get("note") if isinstance(entry, dict) else None)
        if marker and (marker.get("automation_id"),
                       marker.get("scheduled_at")) == origin:
            return entry
    return None


def _finalize_marker_for_origin(state, origin_token, carrier_id,
                                carrier_scheduled_at_ms, stamp=None,
                                now_ms=None):
    """Create-or-update the origin key's ``carrier-retry-arm|`` marker to
    the finalized ``armed`` record: an existing null-carrier marker is
    updated in place, a missing marker is appended with the origin key
    preserved and the payload path consumed. The caller owns the
    retention-saturation hold for the append; the append itself prunes to
    the newest 30 through the shared prefix retention, its victims already
    proven safe by that hold, so a success finalize cannot land over-cap
    marker state the verifier would flag."""
    origin = parse_retry_origin_token(origin_token)
    if origin is None:
        return
    existing = _find_origin_marker(state, origin_token)
    if existing is not None:
        marker = parse_retry_marker(existing.get("note"))
        if marker is not None and marker.get("carrier") is None:
            existing["note"] = retry_marker_text(
                origin[0], origin[1], "armed", carrier=carrier_id,
                carrier_scheduled_at=int(carrier_scheduled_at_ms),
                payload_path=None)
        return
    notes = state.get("notes")
    if not isinstance(notes, list):
        notes = []
        state["notes"] = notes
    notes.append({"at": stamp or iso_from_epoch_ms(_now_ms()),
                  "note": retry_marker_text(
                      origin[0], origin[1], "armed", carrier=carrier_id,
                      carrier_scheduled_at=int(carrier_scheduled_at_ms),
                      payload_path=None)})
    prune_ms = _now_ms() if now_ms is None else int(now_ms)
    _apply_prefix_retention(
        notes, CARRIER_RETRY_ARM_PREFIX, cap=MARKER_RETENTION_CAP,
        stamp_of=_marker_stamp,
        protect=lambda entry: _marker_protected(_entry_note(entry), prune_ms))


def finalize_child_success(state_path, target, automation_id, scheduled_at_ms,
                           fire_at_iso, now_iso=None, mutation_session=None,
                           now_ms=None, db_path=None):
    """Verified success: update the permit row with the returned automation
    id and the exact schedule, drop the phase token (the row stops being an
    unresolved permit), write mutation attribution beside the preserved
    fire-lineage tokens, create-or-update the origin key's retry marker to
    the finalized ``armed`` record (carrier and exact verified schedule
    recorded, payload path consumed), and clear ``pending_dispatch`` only
    when it still names the dispatched target. A marker retention hold
    stops the whole edit before any write. The caller consumes any paired
    payload copy only after this edit survives."""
    stamp = now_iso or iso_from_epoch_ms(_now_ms())
    current_ms = _now_ms() if now_ms is None else int(now_ms)

    def mutate(state):
        children = state.get("children") or []
        entry = unresolved_permit_for_target(children, target)
        if entry is None:
            return {"status": UNKNOWN, "reason": "permit-absent",
                    "target": target, "no_write": True}
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        if permit is None:
            return {"status": UNKNOWN, "reason": "permit-note-unparseable",
                    "target": target, "no_write": True}
        if permit.get("retry_origin") and \
                _find_origin_marker(state, permit["retry_origin"]) is None:
            candidate_origin = parse_retry_origin_token(
                permit["retry_origin"])
            block = marker_retention_block(
                state.get("notes") or [], current_ms,
                candidate_stamp=candidate_origin[1]
                if candidate_origin is not None else None)
            if block is not None:
                return {"status": "held",
                        "reason": "marker-retention-saturated",
                        "victims": block.get("victims"),
                        "target": target, "no_write": True}
        entry["automation_id"] = automation_id
        entry["fire_at"] = fire_at_iso
        new_note = _strip_note_token(note, "phase")
        if mutation_session:
            new_note = _replace_note_token(new_note, "mutation_session",
                                           mutation_session) \
                if "mutation_session=" in new_note \
                else (new_note + "|mutation_session=%s" % mutation_session
                      if new_note else "mutation_session=%s" % mutation_session)
        if new_note:
            entry["note"] = new_note
        else:
            entry.pop("note", None)
        if permit.get("retry_origin"):
            _finalize_marker_for_origin(state, permit["retry_origin"],
                                        automation_id, scheduled_at_ms,
                                        stamp=stamp, now_ms=current_ms)
        park = state.get("pending_dispatch")
        if isinstance(park, dict) and \
                _entry_base_target(park.get("target") or "") == target:
            state["pending_dispatch"] = None
        return {"status": "finalized", "reason": "child-success-recorded",
                "target": target, "automation_id": automation_id,
                "scheduled_at": int(scheduled_at_ms)}
    return _targeted_state_edit(state_path, mutate,
                                operation="child-success",
                                now_ms=current_ms, db_path=db_path)


def _record_lane_reason(state, kind, reason):
    decisions = state.get("decision_reason")
    if not isinstance(decisions, dict):
        decisions = {"execution": "", "authoring": ""}
    lane = "execution" if kind == "execute" else "authoring"
    decisions[lane] = reason
    state["decision_reason"] = decisions


def finalize_child_refusal(state_path, target, kind, reason, now_iso=None,
                           fire_lineage=None, retry_origin=None,
                           paired_payload_path=None, popped_from_queue=False,
                           now_ms=None, db_path=None):
    """A confirmed refusal: remove the permit and apply the park rules.
    For a refused retry, write ``disposition=parked`` with the exact
    retry-origin payload in the origin-keyed pair, and touch
    ``pending_dispatch`` only when the singleton field is empty or already
    names the target, never replacing an unrelated park. For a fresh
    ordinary target, park only when ``pending_dispatch`` is empty; a
    foreign park is preserved byte-for-byte, a popped execution target
    returns to ``execution_queue``, an authoring target stays in the
    backlog, and the refusal records the exact ``decision_reason``. For an
    existing ``pending_dispatch`` target the exact park and payload are
    retained. The marker-saturation guard holds before the park write and
    reports ``marker-retention-saturated`` for re-evaluation next survey."""
    stamp = now_iso or iso_from_epoch_ms(_now_ms())
    current_ms = _now_ms() if now_ms is None else int(now_ms)
    origin = parse_retry_origin_token(retry_origin or "") \
        if fire_lineage == "retry" else None
    if fire_lineage == "retry" and origin is None:
        return _unknown("retry-origin-required", target=target)

    def mutate(state):
        children = state.get("children") or []
        entry = unresolved_permit_for_target(children, target)
        if entry is not None:
            children.remove(entry)
        park = state.get("pending_dispatch")
        park_names_target = isinstance(park, dict) and \
            _entry_base_target(park.get("target") or "") == target
        if fire_lineage == "retry":
            block = marker_retention_block(state.get("notes") or [],
                                           current_ms,
                                           candidate_stamp=origin[1])
            if block is not None:
                _record_lane_reason(state, kind, reason)
                return {"status": "held",
                        "reason": "marker-retention-saturated",
                        "victims": block.get("victims"), "target": target,
                        "permit_removed": True}
            marker_text = retry_marker_text(
                origin[0], origin[1], "parked", carrier=None,
                carrier_scheduled_at=None, payload_path=paired_payload_path)
            replaced = False
            for existing in state.get("notes") or []:
                marker = parse_retry_marker(
                    existing.get("note") if isinstance(existing, dict) else None)
                if marker and origin is not None and \
                        (marker.get("automation_id"),
                         marker.get("scheduled_at")) == origin:
                    existing["note"] = marker_text
                    replaced = True
            if not replaced:
                notes = state.get("notes")
                if not isinstance(notes, list):
                    notes = []
                    state["notes"] = notes
                notes.append({"at": stamp, "note": marker_text})
                _apply_prefix_retention(
                    notes, CARRIER_RETRY_ARM_PREFIX,
                    cap=MARKER_RETENTION_CAP, stamp_of=_marker_stamp,
                    protect=lambda entry: _marker_protected(
                        _entry_note(entry), current_ms))
            if park is None:
                state["pending_dispatch"] = {
                    "kind": kind, "target": target,
                    "payload_slug": "execute", "decided_at": stamp}
            _record_lane_reason(state, kind, reason)
            return {"status": "parked", "reason": "retry-parked",
                    "target": target, "payload_path": paired_payload_path}
        # ordinary park rules
        if park_names_target:
            _record_lane_reason(state, kind, reason)
            return {"status": "park-retained",
                    "reason": "existing-park-retained", "target": target}
        if park is None:
            state["pending_dispatch"] = {
                "kind": kind, "target": target, "payload_slug": "execute",
                "decided_at": stamp}
            _record_lane_reason(state, kind, reason)
            return {"status": "parked", "reason": "target-parked",
                    "target": target}
        if popped_from_queue and kind == "execute":
            queue = state.get("execution_queue")
            if not isinstance(queue, list):
                queue = []
            if target not in queue:
                queue.insert(0, target)
            state["execution_queue"] = queue
        _record_lane_reason(state, kind, reason)
        return {"status": "queued", "reason": "foreign-park-preserved",
                "target": target}
    return _targeted_state_edit(state_path, mutate,
                                operation="child-refusal",
                                now_ms=current_ms, db_path=db_path)


def _entry_note(entry):
    """The note text of a notes[] entry (an object or a legacy plain
    string); None for any other shape."""
    if isinstance(entry, dict):
        return entry.get("note")
    if isinstance(entry, str):
        return entry
    return None


def _marker_stamp(entry):
    marker = parse_retry_marker(_entry_note(entry))
    if marker is None:
        return None
    return marker.get("scheduled_at")


def _marker_protected(note_text, now_ms):
    """The newest-30 protection predicate for a ``carrier-retry-arm|``
    victim: a missing or invalid origin ``scheduled_at``, an origin fire
    still inside its 24-hour slot, a non-null ``carrier`` whose
    ``carrier_scheduled_at`` is missing, invalid, or in-slot, or a retry
    payload (parked or armed) still required for resolution. An
    unparseable same-prefix note is conservative and protected."""
    marker = parse_retry_marker(note_text)
    if marker is None:
        return True
    scheduled = marker.get("scheduled_at")
    if scheduled is None:
        return True
    if now_ms - int(scheduled) <= DEFAULT_WINDOW_MS:
        return True
    if marker.get("carrier") is not None:
        carrier_sched = marker.get("carrier_scheduled_at")
        if carrier_sched is None or \
                now_ms - int(carrier_sched) <= DEFAULT_WINDOW_MS:
            return True
    if marker.get("payload_path"):
        # parked or armed: the paired copy stays required until the
        # completion record resolves the intent (added 2026-12-05, the
        # retry-claim-execution-recovery plan)
        return True
    return False


def _exit_note_stamp(entry):
    """The retention stamp for a ``carrier-exit|`` note: its
    ``scheduled_at=<epoch-ms-or-null>`` member; a null-scheduled note
    orders by its entry ``at`` member (the write timestamp, ISO or epoch
    ms) so accumulated unscheduled exits prune by age instead of freezing
    the cap. None only when neither member parses: a genuinely unparseable
    stamp stays protected, never pruned."""
    fields = parse_carrier_exit_note(_entry_note(entry))
    if fields is None:
        return None
    raw = fields.get("scheduled_at")
    if raw is not None and raw != "null":
        try:
            return int(raw)
        except (TypeError, ValueError):
            pass
    at = entry.get("at") if isinstance(entry, dict) else None
    if isinstance(at, str):
        return _parse_ts_ms(at)
    if isinstance(at, int):
        return at
    return None


def _prefix_order_key(stamp_of):
    """The shared same-prefix prune ordering: newest stamp first, a
    stampless entry at the kept head. One ordering source serves the
    executor's prune and every hold's plan built from it, so a plan
    mirrors the prune it predicts exactly."""
    def order_key(item):
        stamp = stamp_of(item[1]) if stamp_of is not None else None
        if stamp is None:
            return float("-inf")
        return -int(stamp)
    return order_key


def _prefix_entries(notes, prefix):
    """The (index, entry) pairs whose note text carries the prefix."""
    entries = []
    for index, entry in enumerate(notes):
        text = _entry_note(entry)
        if isinstance(text, str) and text.startswith(prefix):
            entries.append((index, entry))
    return entries


def _apply_prefix_retention(notes, prefix, cap=MARKER_RETENTION_CAP,
                            stamp_of=None, protect=None):
    """Keep at most the newest ``cap`` same-prefix notes, pruning only the
    proven-safe older victims (``protect``) and never touching unrelated
    notes. Returns the pruned note texts. ``stamp_of`` and ``protect``
    receive the notes[] entry (an object or a legacy plain string), never
    just the text, so an entry-level member such as ``at`` can stamp a
    record whose keyed member is null. An unstamped entry sorts to the
    kept head and survives only while ``protect`` holds it there."""
    entries = _prefix_entries(notes, prefix)
    if len(entries) <= cap:
        return []
    ordered = sorted(entries, key=_prefix_order_key(stamp_of))
    pruned = []
    drop_indices = set()
    for index, entry in ordered[cap:]:
        if protect is not None and protect(entry):
            continue
        drop_indices.add(index)
        pruned.append(_entry_note(entry))
    if drop_indices:
        notes[:] = [entry for index, entry in enumerate(notes)
                    if index not in drop_indices]
    return pruned


def marker_retention_block(notes, now_ms, cap=MARKER_RETENTION_CAP,
                           candidate_stamp=None):
    """The pre-write saturation guard: when appending one more
    ``carrier-retry-arm|`` marker would prune the newest-30 set and any
    victim is protected, return the hold (``marker-retention-saturated``
    with the victims) so the caller stops before coverage marking, claim
    transfer, create, or park; None means the prune is proven safe.
    ``candidate_stamp`` (the origin stamp of the marker the caller is
    about to append) makes the hold candidate-aware: the cap+1 prune is
    planned including that candidate under the executor's own ordering
    (``_prefix_order_key``), and the hold also fires when the candidate
    falls into its own prune slice (a stale stamp would land inside it
    and self-prune the decision marker or leave over-cap state the
    verifier flags)."""
    entries = _prefix_entries(notes, CARRIER_RETRY_ARM_PREFIX)
    if len(entries) + 1 <= cap:
        return None
    # victims sort: a stampless marker rides the victim tail
    # (protected -> hold fires) even though the executor would keep it
    # at its head; NOT _prefix_order_key
    ordered = sorted(
        entries,
        key=lambda item: -(_marker_stamp(item[1])
                           if _marker_stamp(item[1]) is not None
                           else float("-inf")))
    victim_count = len(entries) + 1 - cap
    victims = ordered[-victim_count:]
    protected = [_entry_note(entry) for _index, entry in victims
                 if _marker_protected(_entry_note(entry), now_ms)]
    if protected:
        return {"reason": "marker-retention-saturated",
                "victims": [_entry_note(entry) for _index, entry in victims]}
    if candidate_stamp is not None:
        # the exit-note hold's plan-slice mirror: plan the cap+1 prune
        # including the candidate under the executor's ordering; the
        # synthetic candidate rides its index (no real entry carries
        # len(notes))
        order = _prefix_order_key(_marker_stamp)
        candidate_index = len(notes)
        candidate_key = -int(candidate_stamp)

        def plan_key(item):
            return candidate_key if item[0] == candidate_index \
                else order(item)

        planned_slice = sorted(entries + [(candidate_index, None)],
                               key=plan_key)[cap:]
        if any(index == candidate_index
               for index, _entry in planned_slice):
            return {"reason": "marker-retention-saturated",
                    "victims": [_entry_note(entry)
                                for _index, entry in planned_slice
                                if _index != candidate_index]}
    return None


def evaluate_owner_status(provider_result, claim_session):
    """The owner-status contract over the existing ``session_status.py``
    provider response: only an exact echoed id with status ``terminal``
    reads inactive; ``live`` holds; every other status, a malformed
    response, and a response-id mismatch read unknown and hold. A missing
    provider is unknown, never death."""
    if provider_result is None:
        return {"owner": "unknown", "reason": "provider-unavailable"}
    if not isinstance(provider_result, dict):
        return {"owner": "unknown", "reason": "provider-response-malformed"}
    echoed = provider_result.get("session_id")
    status = provider_result.get("status")
    if echoed != claim_session:
        return {"owner": "unknown", "reason": "response-id-mismatch"}
    if status == "terminal":
        return {"owner": "inactive", "reason": "exact-echo-terminal"}
    if status == "live":
        return {"owner": "active", "reason": "owner-live"}
    return {"owner": "unknown", "reason": "owner-status-%s" % status}


def _count_run_rows(db_path, workspace_key, scheduled_at_ms,
                    automation_id=None):
    """The census join's row count at one exact ``(automation_id,)

    scheduled_at)`` key (any carrier when ``automation_id`` is None), or
    None when the store is unavailable. Read-only."""
    try:
        conn = _connect_ro(db_path)
    except (FileNotFoundError, sqlite3.Error):
        return None
    try:
        try:
            columns = _table_columns(conn, _RUNS_TABLE)
            if columns is None or not REQUIRED_RUN_COLUMNS.issubset(columns):
                return None
            if automation_id is None:
                row = conn.execute(
                    "SELECT COUNT(*) FROM %s WHERE workspace_key = ?"
                    " AND scheduled_at = ?" % _RUNS_TABLE,
                    (workspace_key, int(scheduled_at_ms))).fetchone()
            else:
                row = conn.execute(
                    "SELECT COUNT(*) FROM %s WHERE workspace_key = ?"
                    " AND scheduled_at = ? AND automation_id = ?"
                    % _RUNS_TABLE,
                    (workspace_key, int(scheduled_at_ms),
                     automation_id)).fetchone()
        except sqlite3.Error:
            return None
    finally:
        conn.close()
    return int(row[0]) if row else None


def repair_child_automation_id(state_path, target, expected_fire_at_ms,
                               listing_rows, db_path=None, workspace_key=None,
                               require_census=False, now_ms=None):
    """Lost-finalization recovery: one unique live listing record joining
    the target, the exact ``expected_fire_at``, and visible prompt
    agreement with the immutable child-note fire-time lineage repairs the
    provisional child row (null automation id, the ``phase`` token dropped
    so the row stops being an unresolved permit) and create-or-updates the
    origin key's retry marker to the finalized ``armed`` record, without a
    second create. After the fire the exact census row must join on
    ``(automation_id, scheduled_at)`` too. A missing, mismatched,
    unavailable-prompt, ambiguous join, or a marker retention hold stays
    unknown or held and never edits."""
    if listing_rows is None:
        return _unknown("listing-unavailable", target=target)
    try:
        _, state = _load_state(state_path)
    except (OSError, ValueError):
        return _unknown("state-unreadable", target=target)
    children = state.get("children") if isinstance(state, dict) else None
    children = children if isinstance(children, list) else []
    provisional = None
    for entry in children:
        if not isinstance(entry, dict) or entry.get("automation_id") is not None:
            continue
        if _entry_base_target(entry.get("target") or "") != target:
            continue
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        expected = permit.get("expected_fire_at") if permit else None
        expected_ms = _parse_ts_ms(expected)
        if expected_ms is None or int(expected_ms) != int(expected_fire_at_ms):
            continue
        if provisional is not None:
            return _unknown("ambiguous-provisional-child", target=target)
        provisional = entry
    if provisional is None:
        return _unknown("no-provisional-child", target=target)
    note = provisional.get("note")
    tokens = lineage_tokens(note)
    snapshot_lineage = tokens.get("fire_lineage") if tokens["state"] == "ok" \
        else None
    snapshot_origin = tokens.get("retry_origin") if tokens["state"] == "ok" \
        else None
    saw_fire = False
    saw_target_mismatch = False
    saw_prompt_unavailable = False
    saw_prompt_conflict = False
    matches = []
    for row in listing_rows:
        if not isinstance(row, dict):
            continue
        scheduled = row.get("scheduled_at")
        if scheduled is None or int(scheduled) != int(expected_fire_at_ms):
            continue
        saw_fire = True
        if row.get("target") != target:
            saw_target_mismatch = True
            continue
        agree, _reason = prompt_lineage_agreement(
            row.get("prompt"), snapshot_lineage, snapshot_origin, strict=True)
        if agree == "unavailable":
            saw_prompt_unavailable = True
            continue
        if agree != "agree":
            saw_prompt_conflict = True
            continue
        matches.append(row)
    if len(matches) > 1:
        return _unknown("ambiguous-listing-match", target=target,
                        matched_ids=sorted(row.get("automation_id") or ""
                                           for row in matches))
    if not matches:
        if not saw_fire:
            reason = "no-listing-match"
        elif saw_target_mismatch:
            reason = "mismatched-target"
        elif saw_prompt_unavailable:
            reason = "unavailable-prompt"
        elif saw_prompt_conflict:
            reason = "mismatched-prompt"
        else:
            reason = "no-listing-match"
        return _unknown(reason, target=target)
    matched = matches[0]
    matched_id = matched.get("automation_id")
    if not matched_id:
        return _unknown("listing-row-missing-id", target=target)
    if require_census:
        if db_path is None:
            return _unknown("census-unavailable", target=target)
        census_count = _count_run_rows(db_path, workspace_key,
                                       int(expected_fire_at_ms), matched_id)
        if census_count is None:
            return _unknown("census-unavailable", target=target)
        if census_count == 0:
            return _unknown("census-row-missing", target=target,
                            automation_id=matched_id)
        if census_count > 1:
            return _unknown("census-row-ambiguous", target=target,
                            automation_id=matched_id)
    fire_iso = iso_from_epoch_ms(int(expected_fire_at_ms))
    current_ms = _now_ms() if now_ms is None else int(now_ms)
    origin_token = None
    if snapshot_origin is not None:
        origin_token = retry_origin_token(snapshot_origin[0], snapshot_origin[1])

    def mutate(state):
        children = state.get("children") or []
        entry = None
        for candidate in children:
            if not isinstance(candidate, dict) or \
                    candidate.get("automation_id") is not None:
                continue
            if _entry_base_target(candidate.get("target") or "") != target:
                continue
            entry_note = candidate.get("note")
            permit = parse_permit_note(entry_note) \
                if isinstance(entry_note, str) else None
            expected_ms = _parse_ts_ms(permit.get("expected_fire_at")) \
                if permit else None
            if expected_ms is not None and \
                    int(expected_ms) == int(expected_fire_at_ms):
                entry = candidate
                break
        if entry is None:
            return {"status": UNKNOWN, "reason": "no-provisional-child",
                    "target": target, "no_write": True}
        entry["automation_id"] = matched_id
        if not entry.get("fire_at"):
            entry["fire_at"] = fire_iso
        note = entry.get("note")
        if isinstance(note, str):
            new_note = _strip_note_token(note, "phase")
            if new_note:
                entry["note"] = new_note
            else:
                entry.pop("note", None)
        if origin_token is not None:
            if _find_origin_marker(state, origin_token) is None:
                block = marker_retention_block(
                    state.get("notes") or [], current_ms,
                    candidate_stamp=snapshot_origin[1])
                if block is not None:
                    return {"status": "held",
                            "reason": "marker-retention-saturated",
                            "target": target, "no_write": True}
            _finalize_marker_for_origin(state, origin_token, matched_id,
                                        int(expected_fire_at_ms),
                                        now_ms=current_ms)
        return {"status": "repaired",
                "reason": "listing-join-repaired-row",
                "target": target, "automation_id": matched_id,
                "scheduled_at": int(expected_fire_at_ms)}
    return _targeted_state_edit(state_path, mutate,
                                operation="repair-child-row",
                                now_ms=now_ms, db_path=db_path)


def transfer_before_create_permit(state_path, target, expected_fire_at_ms,
                                  listing_rows, db_path=None,
                                  workspace_key=None, provider_available=True,
                                  provider_result=None, operator_evidence=None,
                                  new_claim_runtime=None, new_claim_session=None,
                                  now_iso=None):
    """Transfer a ``before-create`` permit after a complete healthy no-match
    listing and census read and the exact owner-status evidence: the
    configured provider echoing the exact claim-session id with
    ``terminal``, or, only when no provider is available, explicit operator
    terminal evidence for that exact session from the runtime session view
    (recorded in the outcome for ``decision_reason``). A ``create-submitted``
    permit, any active or unknown owner, and any match or unhealthy read
    hold the permit and create nothing."""
    try:
        _, state = _load_state(state_path)
    except (OSError, ValueError):
        return _unknown("state-unreadable", target=target)
    children = state.get("children") if isinstance(state, dict) else None
    children = children if isinstance(children, list) else []
    entry = unresolved_permit_for_target(children, target)
    if entry is None:
        return _unknown("permit-absent", target=target)
    permit = parse_permit_note(entry.get("note")) \
        if isinstance(entry.get("note"), str) else None
    if permit is None:
        return _unknown("permit-note-unparseable", target=target)
    if permit.get("phase") != "before-create":
        return _unknown("permit-not-before-create", target=target,
                        phase=permit.get("phase"))
    expected_ms = _parse_ts_ms(permit.get("expected_fire_at"))
    if expected_ms is None or int(expected_ms) != int(expected_fire_at_ms):
        return _unknown("expected-fire-mismatch", target=target)
    claim_session = permit.get("claim_session")
    operator_line = None
    if provider_available:
        verdict = evaluate_owner_status(provider_result, claim_session)
        if verdict["owner"] == "active":
            return _unknown("owner-active-hold", target=target,
                            detail=verdict["reason"])
        if verdict["owner"] != "inactive":
            return _unknown(verdict["reason"], target=target)
    else:
        if not isinstance(operator_evidence, dict) \
                or operator_evidence.get("status") != "terminal" \
                or operator_evidence.get("session_id") != claim_session:
            return _unknown("claim-owner-unknown", target=target,
                            claim_session=claim_session)
        operator_line = "operator-evidence session_id=%s status=terminal" \
            % claim_session
    if listing_rows is None:
        return _unknown("listing-unavailable", target=target)
    for row in listing_rows:
        if isinstance(row, dict) and row.get("scheduled_at") is not None \
                and int(row["scheduled_at"]) == int(expected_fire_at_ms):
            return _unknown("listing-match-present", target=target)
    if db_path is None:
        return _unknown("census-unavailable", target=target)
    census_count = _count_run_rows(db_path, workspace_key,
                                   int(expected_fire_at_ms))
    if census_count is None:
        return _unknown("census-unavailable", target=target)
    if census_count:
        return _unknown("census-match-present", target=target)
    if not _identity_token(new_claim_runtime) or \
            not _identity_token(new_claim_session):
        return _unknown("identity-unavailable", target=target)
    stamp = now_iso or iso_from_epoch_ms(_now_ms())

    def mutate(state):
        children = state.get("children") or []
        entry = unresolved_permit_for_target(children, target)
        if entry is None:
            return {"status": UNKNOWN, "reason": "permit-absent",
                    "target": target, "no_write": True}
        note = entry.get("note")
        permit = parse_permit_note(note) if isinstance(note, str) else None
        if permit is None or permit.get("phase") != "before-create":
            return {"status": UNKNOWN, "reason": "permit-not-before-create",
                    "target": target, "no_write": True}
        # the claim-identity CAS: the evidence above was gathered against
        # the pre-lock claim identity; a concurrent transfer that changed
        # it before this locked mutate makes this transfer's evidence stale
        if permit.get("claim_session") != claim_session:
            return {"status": UNKNOWN, "reason": "claim-identity-changed",
                    "target": target, "no_write": True}
        note = _replace_note_token(note, "claim_runtime", new_claim_runtime)
        note = _replace_note_token(note, "claim_session", new_claim_session)
        note = _replace_note_token(note, "claim_started_at", stamp)
        entry["note"] = note
        return {"status": "transferred",
                "reason": "before-create-permit-transferred",
                "target": target, "operator_evidence": operator_line}
    return _targeted_state_edit(state_path, mutate, operation="claim-transfer",
                                db_path=db_path)


def within_own_slot(scheduled_at_ms, now_ms, window_ms=DEFAULT_WINDOW_MS):
    """The own-slot predicate: the fire's ``scheduled_at`` within the last
    24 hours of the observing turn (an unparseable time never sits in
    slot)."""
    try:
        scheduled = int(scheduled_at_ms)
        observed = int(now_ms)
    except (TypeError, ValueError):
        return False
    return 0 <= observed - scheduled <= window_ms


def derive_retry_candidates(state, members, now_ms, member_targets=None):
    """The survey-side mechanical core of Step 1's arming leg: given the
    census members and the freshly read state, nominate at most one retry
    candidate per turn, oldest scheduled fire first. Only a terminal failed
    member inside its own 24-hour slot with ``ordinary`` fire-time lineage,
    no existing keyed marker, and no permit reserving the key nominates;
    keyed, unknown, and snapshot-less rows never nominate. An arm that
    already fired or parked for the key is the already-decided record and
    is reported and skipped; a failed row whose carrier id matches a
    marker's successor id, or whose lineage is ``keyed`` with a
    ``retry_origin``, is the generational stop and parks the lineage for
    the operator instead of arming a second generation."""
    children = state.get("children") if isinstance(state, dict) else None
    children = children if isinstance(children, list) else []
    notes = state.get("notes") if isinstance(state, dict) else None
    notes = notes if isinstance(notes, list) else []
    markers = []
    for entry in notes:
        marker = parse_retry_marker(
            entry.get("note") if isinstance(entry, dict) else None)
        if marker:
            markers.append(marker)
    stopped_carriers = {marker.get("carrier") for marker in markers
                        if marker.get("carrier")}
    member_targets = member_targets or {}
    reports = []
    selected = None
    ordered = sorted(
        members,
        key=lambda member: (member.get("scheduled_at")
                            if member.get("scheduled_at") is not None else -1,
                            member.get("automation_id") or ""))
    for member in ordered:
        base = {"automation_id": member.get("automation_id"),
                "scheduled_at": member.get("scheduled_at")}
        if member.get("outcome") != "failed" or not member.get("eligible"):
            reports.append(dict(base, decision="not-arming",
                                reason="not-terminal-failed-or-unknown"))
            continue
        if not within_own_slot(member.get("scheduled_at"), now_ms):
            reports.append(dict(base, decision="not-arming",
                                reason="outside-own-slot"))
            continue
        if member.get("automation_id") in stopped_carriers:
            reports.append(dict(base, decision="generation-stop",
                                reason="successor-failure-recorded",
                                decision_reason="generation-stop:"
                                                "successor-failed"))
            continue
        snapshot = lineage_from_children(children, member.get("automation_id"),
                                         member.get("scheduled_at"))
        if snapshot["state"] == "keyed":
            reports.append(dict(base, decision="generation-stop",
                                reason="keyed-lineage-no-second-generation",
                                retry_origin=snapshot.get("retry_origin"),
                                decision_reason="generation-stop:keyed-lineage"))
            continue
        if snapshot["state"] != "ordinary":
            reports.append(dict(base, decision="not-arming",
                                reason=snapshot["reason"],
                                decision_reason="unknown-lineage-no-write"))
            continue
        existing = [marker for marker in markers
                    if marker.get("automation_id") == member.get("automation_id")
                    and marker.get("scheduled_at") == member.get("scheduled_at")]
        if existing:
            reports.append(dict(base, decision="already-decided",
                                reason="marker-%s" % existing[0].get("disposition")))
            continue
        reserved = False
        origin_key = (member.get("automation_id"), member.get("scheduled_at"))
        for entry in children:
            note = entry.get("note")
            permit = parse_permit_note(note) if isinstance(note, str) else None
            if permit and permit.get("phase") in PERMIT_PHASES and \
                    parse_retry_origin_token(
                        permit.get("retry_origin") or "") == origin_key:
                reserved = True
                break
        if reserved:
            reports.append(dict(base, decision="reserved-by-permit",
                                reason="retry-key-reserved"))
            continue
        target = member_targets.get(member.get("automation_id"))
        if target is not None:
            held_reason = None
            for entry in children:
                if not isinstance(entry, dict) or \
                        _entry_base_target(entry.get("target") or "") != target \
                        or entry.get("outcome") not in LIVE_OUTCOMES:
                    continue
                entry_note = entry.get("note")
                entry_permit = parse_permit_note(entry_note) \
                    if isinstance(entry_note, str) else None
                if entry_permit and entry_permit.get("phase") in PERMIT_PHASES:
                    continue
                held_reason = "same-target-child-in-flight"
                break
            park = state.get("pending_dispatch")
            if held_reason is None and isinstance(park, dict) and \
                    _entry_base_target(park.get("target") or "") == target:
                held_reason = "same-target-park-prevents-claim"
            if held_reason is not None:
                reports.append(dict(base, decision="held", reason=held_reason))
                continue
        if selected is None:
            selected = dict(base, decision="candidate",
                            reason="oldest-eligible")
            reports.append(dict(base, decision="candidate",
                                reason="oldest-eligible"))
        else:
            reports.append(dict(base, decision="report-only",
                                reason="one-retry-action-per-turn"))
    return {"selected": selected, "reports": reports}


def _find_marker(state, key, absent_reason):
    """The one retry marker for ``key`` in the state notes as
    ``(entry, marker, error)``; ``absent_reason`` is the error when none."""
    found = None
    for entry in state.get("notes") or []:
        marker = parse_retry_marker(
            entry.get("note") if isinstance(entry, dict) else None)
        if marker and (marker.get("automation_id"),
                       marker.get("scheduled_at")) == key:
            if found is not None:
                return None, None, "duplicate-retry-marker"
            found = (entry, marker)
    if found is None:
        return None, None, absent_reason
    return found[0], found[1], None


def _contained_payload(payload_root, payload_path):
    """The resolved payload file when the token stays under the resolved
    payload root, else None (an unresolvable token is out of root)."""
    try:
        root = Path(payload_root).resolve()
        path = (root / payload_path).resolve()
    except (OSError, ValueError):
        return None
    return path if path.is_relative_to(root) else None


def claim_parked_retry_discharge(state_path, automation_id, scheduled_at_ms,
                                 deciding_runtime, deciding_session,
                                 target=None, live_worker_rows=None,
                                 cap=RUNTIME_LOCAL_CAP, now_iso=None,
                                 payload_root=None, db_path=None):
    """The parked-retry in-session discharge claim: verify the exact paired
    payload, then inside one locked targeted edit reread runtime-local live
    workers and unresolved permits (unknown identities conservative),
    reverify the parked marker and the same-target collision state, append
    the ``(in-session)`` children[] entry only when a slot remains, and
    update the keyed marker to ``disposition=armed`` with null carrier and
    schedule time, keeping its recorded payload path. The claim retains the
    marker, the paired copy, and a matching ``pending_dispatch`` through
    the claimant run and clears nothing (added 2026-12-05, plan
    docs/history/plans/2026-12-04-retry-claim-execution-recovery.md), so an
    interruption after the claim and before target work leaves the intent
    discoverable; the claimant resolves the intent at its completion record
    through ``finalize_parked_retry_discharge``. A full cap, a changed
    marker, or a collision retains the marker and payload unchanged; parked
    discharge never calls clocked create."""
    if not _identity_token(deciding_runtime) or \
            not _identity_token(deciding_session):
        return _unknown("identity-unavailable")
    key = (automation_id, int(scheduled_at_ms))
    stamp = now_iso or iso_from_epoch_ms(_now_ms())

    try:
        _, state = _load_state(state_path)
    except (OSError, ValueError):
        return _unknown("state-unreadable")
    _entry, marker, error = _find_marker(
        state, key, "parked-marker-absent")
    if error is not None:
        return _unknown(error, automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    if marker.get("disposition") != "parked":
        return {"status": "held", "reason": "marker-not-parked",
                "automation_id": automation_id,
                "scheduled_at": int(scheduled_at_ms)}
    payload_path = marker.get("payload_path")
    if not payload_path:
        return _unknown("payload-pair-missing", automation_id=automation_id)
    if payload_root is not None:
        payload_file = _contained_payload(payload_root, payload_path)
        if payload_file is None or not payload_file.is_file():
            return _unknown("payload-pair-missing",
                            payload_path=payload_path)

    def mutate(state):
        children = state.get("children")
        if not isinstance(children, list):
            children = []
            state["children"] = children
        marker_entry, marker, error = _find_marker(
            state, key, "parked-marker-absent")
        if error is not None:
            return {"status": UNKNOWN, "reason": error, "no_write": True}
        if marker.get("disposition") != "parked":
            return {"status": "held", "reason": "marker-not-parked",
                    "no_write": True}
        if marker.get("payload_path") != payload_path:
            return {"status": "held", "reason": "payload-pair-changed",
                    "no_write": True}
        if target is not None:
            if unresolved_permit_for_target(children, target) is not None:
                return {"status": "held",
                        "reason": "same-target-permit-unresolved",
                        "no_write": True}
            for entry in children:
                if not isinstance(entry, dict) or \
                        _entry_base_target(entry.get("target") or "") != target \
                        or entry.get("outcome") not in LIVE_OUTCOMES:
                    continue
                entry_note = entry.get("note")
                entry_permit = parse_permit_note(entry_note) \
                    if isinstance(entry_note, str) else None
                if entry_permit and entry_permit.get("phase") in PERMIT_PHASES:
                    continue
                return {"status": "held",
                        "reason": "same-target-child-in-flight",
                        "no_write": True}
        capacity = runtime_local_capacity(children, live_worker_rows,
                                          deciding_runtime, cap=cap)
        if not capacity["admits"]:
            return {"status": "held", "reason": "runtime-local-capacity-full",
                    "capacity": capacity, "no_write": True}
        entry = {
            "automation_id": None,
            "kind": "execute",
            "target": "%s (in-session)" % target
            if target is not None else "(in-session)",
            "created_at": stamp,
            "requested_at": None,
            "fire_at": None,
            "quota_status": "ok",
            "outcome": "pending",
            "outcome_checked_at": None,
            "progress_mark": None,
            "resume_count": 0,
            "outcome_reason": None,
            "dispatch_plan_sha": None,
            "quota_signal": None,
            # the claimant join key: the lineage snapshot binding this row
            # to the discharged intent (added 2026-12-05, the
            # retry-claim-execution-recovery plan)
            "note": "fire_lineage=retry|retry_origin=%s@%s"
                    % (automation_id, scheduled_at_ms),
            "worktree": None,
            "runtime_id": deciding_runtime,
            "session_id": deciding_session,
        }
        validate_children_required_keys([entry])
        children.append(entry)
        marker_entry["note"] = retry_marker_text(
            automation_id, int(scheduled_at_ms), "armed", carrier=None,
            carrier_scheduled_at=None, payload_path=payload_path)
        # retention through the claimant run: a matching pending_dispatch
        # stays set and the paired copy stays on disk until the completion
        # record finalizes the intent
        return {"status": "claimed", "reason": "in-session-claim-recorded",
                "target": target, "payload_path": payload_path}
    outcome = _targeted_state_edit(
        state_path, mutate, operation="parked-retry-discharge", db_path=db_path,
        now_ms=_parse_ts_ms(stamp))
    return outcome


def finalize_parked_retry_discharge(state_path, automation_id,
                                    scheduled_at_ms, target=None,
                                    payload_root=None, now_ms=None,
                                    db_path=None):
    """The claimant's completion-time finalization of a parked-retry
    discharge claim (added 2026-12-05, plan
    docs/history/plans/2026-12-04-retry-claim-execution-recovery.md):
    inside one locked targeted edit, clear ``pending_dispatch`` only when
    it still names the discharged target and null the armed marker's
    payload path; the paired copy is removed only after that state edit
    survives, and completed work is never replayed. A missing marker or a
    marker that is not ``armed`` is held without writes."""

    key = (automation_id, int(scheduled_at_ms))

    try:
        _, state = _load_state(state_path)
    except (OSError, ValueError):
        return _unknown("state-unreadable")
    _entry, marker, error = _find_marker(state, key, "retry-marker-absent")
    if error is not None:
        return _unknown(error, automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    if marker.get("disposition") != "armed":
        return {"status": "held", "reason": "marker-not-armed",
                "automation_id": automation_id,
                "scheduled_at": int(scheduled_at_ms)}
    payload_path = marker.get("payload_path")

    def mutate(state):
        marker_entry, marker, error = _find_marker(
            state, key, "retry-marker-absent")
        if error is not None:
            return {"status": UNKNOWN, "reason": error, "no_write": True}
        if marker.get("disposition") != "armed":
            return {"status": "held", "reason": "marker-not-armed",
                    "no_write": True}
        if marker.get("payload_path") != payload_path:
            return {"status": "held", "reason": "payload-pair-changed",
                    "no_write": True}
        marker_entry["note"] = retry_marker_text(
            automation_id, int(scheduled_at_ms), "armed", carrier=None,
            carrier_scheduled_at=None, payload_path=None)
        park = state.get("pending_dispatch")
        cleared = False
        if target is not None and isinstance(park, dict) and \
                _entry_base_target(park.get("target") or "") == target:
            state["pending_dispatch"] = None
            cleared = True
        return {"status": "finalized",
                "reason": "completion-record-resolution",
                "target": target, "park_cleared": cleared}

    outcome = _targeted_state_edit(
        state_path, mutate, operation="parked-retry-finalization",
        now_ms=now_ms, db_path=db_path)
    if outcome.get("status") == "finalized" and payload_path and \
            payload_root is not None:
        # consume-after-survival: the paired copy is removed only after the
        # state edit has survived
        payload_file = _contained_payload(payload_root, payload_path)
        if payload_file is not None and payload_file.is_file():
            try:
                payload_file.unlink()
            except OSError:
                outcome["payload_removal"] = "failed"
    return outcome


def _session_message_count(session_db_path, session_id):
    """The linked session's content-bearing record count from the session
    store, or None when the store is missing, divergent, or unreadable
    (None is unknown, never zero)."""
    try:
        conn = _connect_ro(session_db_path)
    except (FileNotFoundError, sqlite3.Error):
        return None
    try:
        try:
            columns = _table_columns(conn, _MESSAGES_TABLE)
            if columns is None or \
                    not REQUIRED_MESSAGE_TABLE_COLUMNS.issubset(columns):
                return None
            row = conn.execute(
                "SELECT COUNT(*) FROM %s WHERE session_id = ?"
                % _MESSAGES_TABLE, (session_id,)).fetchone()
        except sqlite3.Error:
            return None
    finally:
        conn.close()
    return int(row[0]) if row else None


def record_carrier_exit_note(state_path, automation_id, scheduled_at_ms,
                             outcome, detail, now_iso, dedup="exact-note",
                             db_path=None):
    """Record one ``carrier-exit|`` note in the existing notes[] array
    under the dedup axis its writer class owns. The closing report's axis
    (the default ``exact-note``) reuses only a byte-identical note, so a
    repeat of the same close (a drift-retry resubmission or a re-run
    writing the same close) never duplicates it while any distinct close
    (other key members, outcome, or detail) records and accumulates its
    own note; the survey observer's axis (``key``) reuses any existing
    note with the same ``(automation_id, scheduled_at)`` key (its own
    earlier note or a matching closeout note), so a repeated survey never
    duplicates one. A null key member renders ``null``. Retention keeps
    the newest 30 same-prefix notes, pruning only same-prefix victims and
    preserving unrelated notes; a hold-before-write guard plans the
    cap+1 prune first, and when the new note would fall into its own
    prune slice (a saturated stampless legacy head) the close is held as
    ``exit-note-retention-saturated`` with no write instead of being
    appended and silently self-pruned."""
    if dedup not in EXIT_NOTE_DEDUP_AXES:
        raise ValueError("dedup must be one of %s" % (EXIT_NOTE_DEDUP_AXES,))
    note_text = carrier_exit_note_text(automation_id, scheduled_at_ms,
                                       outcome, detail)
    key = (str(automation_id) if automation_id is not None else "null",
           str(int(scheduled_at_ms)) if scheduled_at_ms is not None else "null")

    def mutate(state):
        notes = state.get("notes")
        if not isinstance(notes, list):
            notes = []
            state["notes"] = notes
        for existing in notes:
            text = _entry_note(existing)
            if not isinstance(text, str):
                continue
            hit = (carrier_exit_note_key(text) == key if dedup == "key"
                   else text == note_text)
            if hit:
                return {"status": "unchanged", "reason": "exit-note-reused",
                        "note": text, "no_write": True}
        # hold-before-write: plan the cap+1 prune including this note;
        # when the plan would slice the just-appended note itself, hold
        # the close for re-evaluation (the marker class's saturation guard
        # mirrored for the exit-note writer); the plan shares the
        # executor's own ordering source
        entries = _prefix_entries(notes, CARRIER_EXIT_PREFIX)
        if len(entries) + 1 > MARKER_RETENTION_CAP:
            candidate = {"at": now_iso, "note": note_text}
            ordered = sorted(entries + [(len(notes), candidate)],
                             key=_prefix_order_key(_exit_note_stamp))
            if any(index == len(notes)
                   for index, _entry in ordered[MARKER_RETENTION_CAP:]):
                return {"status": "held",
                        "reason": "exit-note-retention-saturated",
                        "no_write": True}
        notes.append({"at": now_iso, "note": note_text})
        pruned = _apply_prefix_retention(
            notes, CARRIER_EXIT_PREFIX, cap=MARKER_RETENTION_CAP,
            stamp_of=_exit_note_stamp,
            protect=lambda entry: _exit_note_stamp(entry) is None)
        reason = "exit-note-recorded"
        if pruned:
            reason = "exit-note-recorded-with-retention-prune"
        return {"status": "recorded", "reason": reason, "note": note_text,
                "pruned": pruned}
    return _targeted_state_edit(state_path, mutate,
                                operation="carrier-exit-note", db_path=db_path)


def observe_zero_turn_exit(db_path, session_db, state_path, automation_id,
                           scheduled_at_ms, workspace_key, now_iso=None):
    """The zero-turn exit observer: a terminal zero-turn failure (the
    linked session's content-bearing record count is exactly zero) with no
    matching ``carrier-exit|`` note writes one keyed no-op note; an
    existing note with the same ``(automation_id, scheduled_at)`` key (the
    observer's own earlier note or a matching closeout note) is reused
    unchanged, so a repeated survey never duplicates one. The zero-turn
    carve-out: a corroboration demotion whose observed ledger outcome is
    ``failed`` and whose payload message count is exactly zero (the
    canonical silent-death shape, the store's ``last_outcome`` token never
    written) is the observer's positive zero-turn evidence. An unreadable
    store, a missing session, nonzero records, and a non-terminal-failed
    row are unknown or classified no-op-adjacent and write nothing."""
    row = read_fire_outcome(db_path, automation_id, scheduled_at_ms,
                            workspace_key, session_db=session_db)
    demoted_zero_turn = (
        row.get("reason") == "session-store-contradiction"
        and row.get("observed_outcome") == "failed"
        and row.get("message_count") == 0
        and row.get("store_last_outcome") in (None, ""))
    if (row.get("status") != "terminal" or row.get("outcome") != "failed") \
            and not demoted_zero_turn:
        return _unknown("not-terminal-failed",
                        observed=row.get("outcome") or row.get("reason"),
                        automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    session_id = row.get("session_id")
    if not session_id or session_id == UNKNOWN:
        return _unknown("session-store-missing-session",
                        automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    count = 0 if demoted_zero_turn else \
        _session_message_count(resolve_session_db_path(session_db),
                               session_id)
    if count is None:
        return _unknown("session-store-unavailable",
                        automation_id=automation_id,
                        scheduled_at=int(scheduled_at_ms))
    if count > 0:
        return {"status": "not-zero-turn",
                "reason": "content-bearing-records-present",
                "message_count": count,
                "automation_id": automation_id,
                "scheduled_at": int(scheduled_at_ms)}
    stamp = now_iso or iso_from_epoch_ms(_now_ms())
    return record_carrier_exit_note(
        state_path, automation_id, int(scheduled_at_ms), "no-op",
        "zero-turn carrier death observed by survey", stamp, dedup="key",
        db_path=db_path)


# ---------------------------------------------------------------------------
# ISO stamps
# ---------------------------------------------------------------------------


def iso_from_epoch_ms(epoch_ms):
    return datetime.fromtimestamp(int(epoch_ms) / 1000, tz=timezone.utc).isoformat()


def record_child_outcome(state_path, selector, expected, update, now_ms=None,
                         db_path=None):
    """Compare-and-set one exact child row and apply its outcome update and
    lifecycle cleanup in the same lock-protected state mutation."""
    selector_keys = ("target", "automation_id", "fire_at", "created_at")
    expected_keys = ("outcome", "outcome_checked_at", "progress_mark")
    if not isinstance(selector, dict) or any(
            key not in selector for key in selector_keys):
        return _unknown("selector-invalid", no_write=True)
    if not isinstance(expected, dict) or any(
            key not in expected for key in expected_keys):
        return _unknown("expected-invalid", no_write=True)
    if not isinstance(update, dict) or "outcome" not in update:
        return _unknown("update-invalid", no_write=True)
    if update["outcome"] not in TERMINAL_OUTCOMES | set(LIVE_OUTCOMES):
        return _unknown("update-invalid", no_write=True)
    terminal_event_ms = update.get("task_index_terminal_ms")
    if terminal_event_ms is not None:
        try:
            terminal_event_ms = int(terminal_event_ms)
        except (TypeError, ValueError):
            return _unknown("update-invalid", no_write=True)
    allowed = {"outcome", "outcome_reason", "progress_mark", "resume_count",
               "dispatch_plan_sha", "quota_signal", "runtime_id", "session_id",
               "worktree"}
    extra = set(update) - allowed - {"task_index_terminal_ms"}
    if extra:
        return _unknown("update-invalid", fields=sorted(extra), no_write=True)
    current_ms = _now_ms() if now_ms is None else int(now_ms)

    def precondition(state):
        children = state.get("children")
        matches = [entry for entry in children or []
                   if isinstance(entry, dict) and all(
                       entry.get(key) == selector[key]
                       for key in selector_keys)]
        if not matches:
            return ({"status": UNKNOWN, "reason": "child-row-missing",
                     "no_write": True}, None)
        if len(matches) != 1:
            return ({"status": UNKNOWN, "reason": "child-row-ambiguous",
                     "no_write": True}, None)
        entry = matches[0]
        if any(entry.get(key) != expected[key] for key in expected_keys):
            return ({"status": UNKNOWN, "reason": "child-row-stale",
                     "no_write": True}, None)
        return None, entry

    def mutate(state):
        children = state.get("children")
        if not isinstance(children, list):
            children = []
            state["children"] = children
        matches = [entry for entry in children
                   if isinstance(entry, dict) and all(
                       entry.get(key) == selector[key]
                       for key in selector_keys)]
        if not matches:
            return {"status": UNKNOWN, "reason": "child-row-missing",
                    "no_write": True}
        if len(matches) != 1:
            return {"status": UNKNOWN, "reason": "child-row-ambiguous",
                    "no_write": True}
        entry = matches[0]
        if any(entry.get(key) != expected[key] for key in expected_keys):
            return {"status": UNKNOWN, "reason": "child-row-stale",
                    "no_write": True}
        for key, value in update.items():
            if key != "task_index_terminal_ms":
                entry[key] = value
        outcome = update.get("outcome")
        if outcome in TERMINAL_OUTCOMES:
            if terminal_event_ms is not None:
                entry["outcome_checked_at"] = iso_from_epoch_ms(
                    max(current_ms, terminal_event_ms))
            elif not entry.get("automation_id"):
                entry["outcome_checked_at"] = iso_from_epoch_ms(current_ms)
            else:
                # A refusal can be recorded before its task-index run turns
                # terminal. The next outcome check supplies the event time.
                entry["outcome_checked_at"] = None
        else:
            # Progress checks retain the field's established last-check
            # meaning, independently of terminal retention.
            entry["outcome_checked_at"] = iso_from_epoch_ms(current_ms)
        return {"status": "recorded", "reason": "child-outcome-recorded",
                "target": entry.get("target"),
                "automation_id": entry.get("automation_id")}

    return _targeted_state_edit(state_path, mutate,
                                operation="record-child-outcome",
                                now_ms=current_ms,
                                db_path=db_path,
                                precondition=precondition)


# ---------------------------------------------------------------------------
# CLI (explicit paths; the survey arm invokes these mechanically)
# ---------------------------------------------------------------------------


def _add_common(parser):
    parser.add_argument("--db", default=None,
                        help="explicit task-index database path (default: "
                             "ZCODE_DATA_BASE_DIR then ~/.zcode/v2/tasks-index.sqlite)")
    parser.add_argument("--workspace-key", required=True)


def _add_session_db(parser):
    parser.add_argument("--session-db", default=None,
                        help="explicit session-store database path (default: "
                             "~/.zcode/cli/db/db.sqlite)")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runtime", choices=["zcode"], default=None,
                        help="the active runtime adapter (pass before the "
                             "subcommand); zcode selects the ZCode ledger and "
                             "session-store defaults, none selects no store")
    sub = parser.add_subparsers(dest="command", required=True)

    p_read = sub.add_parser("read-outcome", help="read one terminal fire outcome")
    _add_common(p_read)
    _add_session_db(p_read)
    p_read.add_argument("--automation-id", required=True)
    p_read.add_argument("--scheduled-at", type=int, required=True, help="epoch ms")

    p_overlaps = sub.add_parser("overlaps", help="report overlap candidates")
    _add_common(p_overlaps)
    p_overlaps.add_argument("--since-ms", type=int, default=None,
                            help="lower bound for recent runs (default: now-24h)")

    p_record = sub.add_parser("record-outcome",
                              help="read the outcome and record one state note")
    _add_common(p_record)
    _add_session_db(p_record)
    p_record.add_argument("--automation-id", required=True)
    p_record.add_argument("--scheduled-at", type=int, required=True, help="epoch ms")
    p_record.add_argument("--state", required=True,
                          help="explicit scheduler-state path (required; never defaulted)")
    p_record.add_argument("--at", default=None, help="ISO 8601 stamp for the note")

    p_child_outcome = sub.add_parser(
        "record-child-outcome",
        help="compare-and-set one child ledger outcome row")
    p_child_outcome.add_argument("--state", required=True,
                                 help="explicit scheduler-state path")
    p_child_outcome.add_argument("--selector-json", required=True,
                                 help="exact four-field child-row selector")
    p_child_outcome.add_argument("--expected-json", required=True,
                                 help="expected outcome fields")
    p_child_outcome.add_argument("--update-json", required=True,
                                 help="outcome fields to write")
    p_child_outcome.add_argument("--now-ms", type=int, default=None,
                                 help="inject fixed mutation time")

    p_correction = sub.add_parser("append-correction",
                                  help="append the keyed memory correction")
    _add_common(p_correction)
    _add_session_db(p_correction)
    p_correction.add_argument("--automation-id", required=True)
    p_correction.add_argument("--scheduled-at", type=int, required=True, help="epoch ms")
    p_correction.add_argument("--index", required=True,
                              help="explicit memory-index path (required; never defaulted)")
    p_correction.add_argument("--state", default=None,
                              help="explicit scheduler-state path (required for bounded dropped branch)")

    p_rederive = sub.add_parser("rederive-corrections",
                                help="re-derive missing corrections from retained rows")
    _add_common(p_rederive)
    _add_session_db(p_rederive)
    p_rederive.add_argument("--index", required=True)
    p_rederive.add_argument("--state", default=None)
    p_rederive.add_argument("--since-ms", type=int, default=0)

    p_census = sub.add_parser(
        "census", help="enumerate the post-fire verification arm's member set")
    _add_common(p_census)
    p_census.add_argument("--since-ms", type=int, default=None,
                          help="lookback window lower bound, epoch ms"
                               " (default: now-24h)")
    p_census.add_argument("--state", default=None,
                          help="explicit scheduler-state trace surface"
                               " (optional; never defaulted)")
    p_census.add_argument("--index", default=None,
                          help="explicit memory-index trace surface"
                               " (optional; never defaulted)")
    p_census.add_argument("--plans-root", default=None,
                          help="resolved plans directory from project facts"
                               " (optional; never defaulted)")
    _add_session_db(p_census)

    args = parser.parse_args(argv)
    # stores come from explicit flags, then the runtime adapter's defaults;
    # a shared invocation (no --runtime) selects no store and reads none
    zcode_ledger, zcode_session = (
        zcode_default_paths() if args.runtime == "zcode" else (None, None))
    db_path = resolve_db_path(getattr(args, "db", None)) or zcode_ledger
    # the commands that read terminal outcomes cross-check the session
    # store; resolution is pure path math, so carrying it for every
    # subcommand touches nothing
    session_db = resolve_session_db_path(getattr(args, "session_db", None)) or zcode_session

    if args.command == "read-outcome":
        result = read_fire_outcome(db_path, args.automation_id, args.scheduled_at,
                                   args.workspace_key, session_db=session_db)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0

    if args.command == "overlaps":
        since = args.since_ms
        if since is None:
            since = int(datetime.now(tz=timezone.utc).timestamp() * 1000) - DEFAULT_WINDOW_MS
        try:
            runs = read_workspace_runs(db_path, args.workspace_key, since)
        except SourceUnavailable as exc:
            # report the unavailable source as a visible unknown entry
            # instead of an empty candidate list
            print(json.dumps([exc.unknown_payload()], indent=2, sort_keys=True))
            return 0
        print(json.dumps(find_overlaps(runs), indent=2, sort_keys=True))
        return 0

    if args.command == "record-outcome":
        result = read_fire_outcome(db_path, args.automation_id, args.scheduled_at,
                                   args.workspace_key, session_db=session_db)
        if result.get("status") != "terminal":
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1
        stamp = args.at or iso_from_epoch_ms(
            datetime.now(tz=timezone.utc).timestamp() * 1000)
        recorded = record_outcome_note(args.state, result, stamp)
        recorded["outcome_read"] = result
        print(json.dumps(recorded, indent=2, sort_keys=True))
        return 0

    if args.command == "record-child-outcome":
        try:
            selector = json.loads(args.selector_json)
            expected = json.loads(args.expected_json)
            update = json.loads(args.update_json)
        except json.JSONDecodeError as exc:
            result = _unknown("json-invalid", detail=str(exc))
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1
        # the adapter-selected ledger arrives through --db or --runtime zcode;
        # absent both, the lifecycle cleanup reads no ledger evidence
        result = record_child_outcome(
            args.state, selector, expected, update, now_ms=args.now_ms,
            db_path=(Path(args.db).expanduser() if getattr(args, "db", None)
                     else zcode_ledger))
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result.get("status") == "recorded" else 1

    if args.command == "append-correction":
        result = read_fire_outcome(db_path, args.automation_id, args.scheduled_at,
                                   args.workspace_key, session_db=session_db)
        if result.get("status") == "terminal":
            appended = append_correction(args.index, result)
            print(json.dumps(appended, indent=2, sort_keys=True))
            return 0
        if result.get("status") == UNKNOWN \
                and result.get("reason") == "missing-event" \
                and args.state:
            dropped = record_dropped_disposition(
                db_path, args.index, args.state,
                args.automation_id, args.scheduled_at, args.workspace_key,
                session_db=session_db,
            )
            print(json.dumps(dropped, indent=2, sort_keys=True))
            return 0 if dropped.get("status") in ("recorded", "complete", "appended") else 1
        print(json.dumps(result, indent=2, sort_keys=True))
        return 1

    if args.command == "rederive-corrections":
        report = rederive_missing_corrections(
            db_path, args.index, args.workspace_key,
            state_path=args.state, since_ms=args.since_ms,
            session_db=session_db)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0

    if args.command == "census":
        # warning-only: every classified census verdict exits 0
        verdict = census_members(db_path, args.workspace_key,
                                 since_ms=args.since_ms,
                                 state_path=args.state,
                                 index_path=args.index,
                                 session_db=session_db,
                                 plans_root=args.plans_root)
        print(json.dumps(verdict, indent=2, sort_keys=True))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
