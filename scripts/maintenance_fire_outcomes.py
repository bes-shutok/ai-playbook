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

from scheduler_state_lock import StateWriteLockTimeout, scheduler_state_write_lock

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
    """Resolve the task-index database path: explicit, then
    ``ZCODE_DATA_BASE_DIR``/v2/tasks-index.sqlite, then the home fallback.
    Existence is the reader's unknown case, not the resolver's."""
    if explicit:
        return Path(expand_path(explicit, home=home))
    base = env if env is not None else os.environ.get("ZCODE_DATA_BASE_DIR")
    if base:
        return Path(base) / "v2" / "tasks-index.sqlite"
    home_dir = Path(expand_path("~", home=home))
    return home_dir / ".zcode" / "v2" / "tasks-index.sqlite"


def expand_path(value, home=None):
    """Expand a leading ~ against the given (or real) home, so tests can
    redirect the fallback away from the live home."""
    if home is not None and value == "~":
        return str(home)
    return os.path.expanduser(value)


def resolve_session_db_path(explicit=None, home=None):
    """Resolve the session-store database path: the explicit argument,
    then the home fallback ``~/.zcode/cli/db/db.sqlite`` (the
    session_store_path contract's home default). Existence is the
    consult's unknown case, not the resolver's."""
    if explicit:
        return Path(expand_path(explicit, home=home))
    home_dir = Path(expand_path("~", home=home))
    return home_dir / ".zcode" / "cli" / "db" / "db.sqlite"


# ---------------------------------------------------------------------------
# Read-only SQLite access
# ---------------------------------------------------------------------------


def _connect_ro(db_path):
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
    """Read the scheduler state's outcome-note keys. Returns
    ``(status, keys)`` with status ``ok``, ``unsupplied``, ``absent``, or
    ``unreadable``. A supplied path whose file does not exist is absent,
    and an unreadable surface never reads as empty, so the unwired signal
    degrades to unknown instead of a false no-traces."""
    if state_path is None:
        return "unsupplied", set()
    path = Path(state_path)
    if not path.is_file():
        return "absent", set()
    try:
        _, state = _load_state(path)
    except (OSError, ValueError):
        return "unreadable", set()
    keys = set()
    for entry in state.get("notes") or []:
        key = outcome_note_key(entry.get("note") if isinstance(entry, dict) else None)
        if key is not None:
            keys.add(key)
    return "ok", keys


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

    state_status, state_note_keys = _trace_state_surface(state_path)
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
# ISO stamps
# ---------------------------------------------------------------------------


def iso_from_epoch_ms(epoch_ms):
    return datetime.fromtimestamp(int(epoch_ms) / 1000, tz=timezone.utc).isoformat()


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
    db_path = resolve_db_path(args.db)
    # the commands that read terminal outcomes cross-check the session
    # store; resolution is pure path math, so carrying it for every
    # subcommand touches nothing
    session_db = resolve_session_db_path(getattr(args, "session_db", None))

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
