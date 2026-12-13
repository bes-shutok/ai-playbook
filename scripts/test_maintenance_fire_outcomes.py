#!/usr/bin/env python3
"""Selftest for maintenance_fire_outcomes.py (warning-only post-fire
verification arm; plan
docs/history/plans/2026-11-05-automation-fire-time-failure-verification.md
Task 1).

Every fixture is hermetic: the task-index SQLite database, the scheduler
state file, and the memory index are temporary paths injected explicitly
into every helper and CLI call; fixed UTC epochs are pinned; no helper is
ever invoked without an explicit path, and a suite-level guard asserts the
live scheduler state and the live memory-index surfaces keep their
import-time stat fingerprints (size, mtime, inode, with -wal/-shm
siblings) across the whole suite.

Covered: terminal success and failure recording, duplicate observation,
nonterminal and missing-event unknowns (no state or memory write), absent
error detail (error=unknown), recurring-carrier overlap with both run ids,
missing prompt (mandate_match unknown), the newest-30 retention cap pruning
only same-prefix older notes, append-first keyed supersession with the
armed line preserved, failed-append recovery through re-derivation,
concurrent identical observation coalescing on both the state and the index
drift retry, conflicting outcomes (state unknown, index ambiguous), missing
database/table/columns unknowns, sensitive raw-field omission, the
read-only connection contract, the path resolver precedence, the CLI
entry points, unavailable-source visibility on the re-derivation and
overlaps paths (a workspace-level unknown entry instead of an
indistinguishable empty list, the aged-out empty read unchanged),
the re-derivation done
flip gated on the exact derived correction body (a single conflicting
body keeps the note pending with the index unchanged, a matching body
flips done), and outcome-data-only idempotency that reuses a note after
a correction-status flip while a differing outcome datum still conflicts.

The dispatch cells (plan
docs/history/plans/2026-11-18-fire-outcome-dispatch-failure-skip-blind-spot.md
Task 1) cover the failed_to_dispatch and skipped classes reading terminal
failed through their dispatch-failed and asleep-skip tokens with the
compound attempts value, the claimed negative boundary, dispatch precedence
over session attribution, the attempts schema gate over the generalized
drop helper, record and correction end to end, raw-message containment,
and the read-only connect witness.

The Task 2 dispatch cells (same plan, Task 2) retain the dispatch-terminal
interval as an overlap candidate while the claimed row forms none,
re-derive a missing keyed correction from a retained dispatch-terminal
row, list the dispatch-terminal member as terminal evidence in the landed
census CLI verdict (a claimed row stays in the unknown class), and pin
the appended correction's suppression key to the armed line's carrier-id
token and fire instant.

The census cells (plan
docs/history/plans/2026-11-14-post-fire-verification-arm-zero-executions.md
Task 1) cover runs-driven member enumeration, the recurring and
not-yet-fired exclusions, the nonterminal and aged-out unknown class, the
window default and its override, the unwired signal, the read-only connect
witness, and error containment.

The Task 2 census matrix cells pin the CLI dispatch verdict, the note,
correction, and ambiguous trace reads, the unreadable and absent surface
degradation, the mixed traced/untraced member set, and the read-only
negative control with HOME and ZCODE_DATA_BASE_DIR redirected.

The session-store cross-check cells (plan
docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
Task 1) pin the read path's terminal-evidence consult: the contradiction
and corroboration arms, the store-unavailable demotion reusing the
missing-table and missing-columns shapes, the demoted payload shape, the
missing-session and reuse-ambiguous demotions, dispatch-terminal
isolation, the claimed-status parity, the redirected-home hermeticity
guard, the read-only closed-connection contract, the out-of-map and NULL
store-token demotions, the URI metachar path hardening, and the fixture
schema's session_id index parity with the live store. An autouse fixture
redirects HOME to a fixture home carrying no session store for every
cell and asserts every sqlite connection targets the fixture root.

The Task 2 cells (same plan) pin the census member set's per-member
cross-check (the census's own unknown arms keep precedence): a
contradicted member is listed class unknown with the named reason and
excluded from eligible_count, a corroborated member keeps today's
eligible class, the record path refuses every demoted consult shape
with the scheduler state notes[] array byte-identical, and a
cross-check-demoted row routes the re-derivation through the
unknown-no-append path.
"""

import json
import os
import re
import sqlite3
import sys
import unittest.mock as mock
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import maintenance_fire_outcomes as mfo
import scheduler_state_lock
from scheduler_state_verify import SchedulerStateVerify

# --- pinned UTC epochs (all fixtures use these; nothing reads the clock) ---
FIRE_MS = 1793934000000          # 2026-11-06T03:00:00Z, the incident fire time
LATE_FIRE_MS = 1793937600000     # 2026-11-06T04:00:00Z
REUSE_FIRE_MS = LATE_FIRE_MS + 60 * 60 * 1000      # reuse-witness fire slot
REUSE2_FIRE_MS = REUSE_FIRE_MS + 60_000            # the reused session's peer
RUN_END_MS = FIRE_MS + 60_000    # terminal updated_at one minute after fire
OVERLAP_FIRE_MS = FIRE_MS + 30_000
OVERLAP_END_MS = FIRE_MS + 90_000
NOW_ISO = "2026-11-06T03:05:00+00:00"
CENSUS_NOW_MS = FIRE_MS + 48 * 60 * 60 * 1000  # pinned census clock for the function-level window cells

WORKSPACE = "/fixtures/repo"
AUTO_ID = "automation-1111"
AUTO_ID_OTHER = "automation-2222"
AUTO_ID_RECURRING = "automation-recurring"
SESSION_ID = "sess-abcdef01-2345-6789"
RAW_MESSAGE = "exceed quota limit"
RAW_REQUEST_ID = "req-9f8e7d6c-5b4a"
# a raw localized host error as the dispatch rows' error column carries it;
# it must never reach any persisted surface (plan Task 1 safety witness)
RAW_DISPATCH_ERROR = "Verbindung zum Ausfuehrungshost fehlgeschlagen (Fehler 10060)"

SCHEMA_SQL = [
    """CREATE TABLE automation_runs (
        run_id TEXT PRIMARY KEY,
        automation_id TEXT NOT NULL,
        workspace_key TEXT NOT NULL,
        scheduled_at INTEGER,
        trigger TEXT NOT NULL DEFAULT 'schedule',
        dispatch_status TEXT NOT NULL DEFAULT 'claimed',
        outcome TEXT,
        session_id TEXT,
        error TEXT,
        attempts INTEGER NOT NULL DEFAULT 0,
        created_at INTEGER NOT NULL,
        updated_at INTEGER NOT NULL
      )""",
    """CREATE TABLE tasks (
        workspace_key TEXT NOT NULL,
        task_id TEXT NOT NULL,
        meta_json TEXT NOT NULL DEFAULT '{}',
        PRIMARY KEY (workspace_key, task_id)
      )""",
    """CREATE TABLE automations (
        automation_id TEXT PRIMARY KEY,
        workspace_key TEXT NOT NULL,
        prompt TEXT NOT NULL DEFAULT '',
        recurring INTEGER NOT NULL DEFAULT 1
      )""",
]


def run_row(automation_id, scheduled_at, outcome, session_id, updated_at,
            run_id=None, dispatch_status="dispatched", attempts=1,
            error="{}"):
    return (
        run_id or "%s:%s" % (automation_id, scheduled_at),
        automation_id,
        WORKSPACE,
        scheduled_at,
        "schedule",
        dispatch_status,
        outcome,
        session_id,
        error,
        attempts,
        scheduled_at - 1000,
        updated_at,
    )


def build_db(tmp_path, runs=(), tasks_meta=None, automations=(),
             drop_required_column=None, name="tasks-index.sqlite"):
    db_path = tmp_path / name
    conn = sqlite3.connect(str(db_path))
    for statement in SCHEMA_SQL:
        if drop_required_column and drop_required_column in statement \
                and "automation_runs" in statement:
            # build a schema missing the required column (missing-columns
            # arm): rename the named column's own DDL fragment whatever its
            # type and constraints, so any required column (outcome,
            # attempts, ...) can be dropped, not only the outcome column
            statement = re.sub(
                r"(?m)^(\s*)%s\s+[^,]+" % re.escape(drop_required_column),
                r"\1%s_x TEXT" % drop_required_column,
                statement, count=1)
        conn.execute(statement)
    for row in runs:
        conn.execute(
            "INSERT INTO automation_runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", row)
    for workspace_key, task_id, meta in (tasks_meta or []):
        conn.execute("INSERT INTO tasks VALUES (?,?,?)", (workspace_key, task_id, meta))
    for automation in automations:
        # positional automations inserts grew the recurring column (census
        # fixture amendment); suite fixtures are one-shot records unless a
        # cell passes an explicit recurring value
        automation_id, prompt = automation[0], automation[1]
        recurring = automation[2] if len(automation) > 2 else 0
        conn.execute(
            "INSERT INTO automations (automation_id, workspace_key, prompt,"
            " recurring) VALUES (?,?,?,?)",
            (automation_id, WORKSPACE, prompt, recurring))
    conn.commit()
    conn.close()
    return db_path


def failed_meta():
    """A live-shaped meta_json: the raw message/detail/request id sit next
    to the structured attribution the adapter may extract."""
    return json.dumps({
        "taskId": SESSION_ID,
        "cronAutomationId": AUTO_ID,
        "lastError": {
            "code": "1005",
            "message": RAW_MESSAGE,
            "detail": "turn failed request=%s provider=acct reason=quota" % RAW_REQUEST_ID,
            "attribution": {
                "source": "provider",
                "exceptionKind": "provider_business",
                "reason": "invalid_request",
                "retryable": False,
                "providerErrorCode": "1005",
            },
        },
    })


# --- session-store fixtures (the runtime session database surface; plan
# docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
# Terms) ---
SESSION_CREATED_MS = FIRE_MS - 60_000
SESSION_UPDATED_MS = RUN_END_MS
RAW_STORE_MESSAGE = "fixture session message body"

SESSION_SCHEMA_SQL = [
    """CREATE TABLE session (
        id TEXT PRIMARY KEY,
        last_outcome TEXT,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL
      )""",
    # the message table mirrors the live store's probed shape (tracked
    # witness: the probed-facts clause of the amendment sentence in
    # docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md,
    # read-only probe 2026-11-21)
    """CREATE TABLE message (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        data TEXT NOT NULL,
        sequence INTEGER
      )""",
    # the live store's session_id-led covering index (same witness): the
    # consult's COUNT(*) FROM message WHERE session_id=? is an index
    # SEARCH on the live surface, never a scan of the multi-GB table; the
    # fixture carries the equivalent index and the parity cell asserts it,
    # so fixture schema drift cannot hide the unindexed-scan hazard class
    """CREATE INDEX message_session_sequence_idx
        ON message(session_id, sequence, time_created, id)""",
]


def build_session_db(tmp_path, sessions=(), messages=(),
                     name="session-store.sqlite"):
    """A session-store fixture: the session table (id, last_outcome,
    time_created, time_updated) and the live-shaped message table (content
    records keyed by session_id, carrying the live store's
    session_id-led covering index). sessions entries are (id, last_outcome)
    pairs; messages entries are (id, session_id) pairs carrying an inert
    body."""
    db_path = tmp_path / name
    conn = sqlite3.connect(str(db_path))
    for statement in SESSION_SCHEMA_SQL:
        conn.execute(statement)
    for session_id, last_outcome in sessions:
        conn.execute(
            "INSERT INTO session VALUES (?,?,?,?)",
            (session_id, last_outcome, SESSION_CREATED_MS, SESSION_UPDATED_MS))
    for message_id, message_session in messages:
        conn.execute(
            "INSERT INTO message (id, session_id, time_created,"
            " time_updated, data) VALUES (?,?,?,?,?)",
            (message_id, message_session, SESSION_CREATED_MS,
             SESSION_UPDATED_MS, RAW_STORE_MESSAGE))
    conn.commit()
    conn.close()
    return db_path


def corroborating_store(tmp_path, ledger_outcome="failed",
                        session_id=SESSION_ID, message_count=1,
                        name="session-store.sqlite"):
    """A session store whose row corroborates the given ledger outcome
    through the corroboration map (failed matches error, succeeded
    matches completed), so pre-existing terminal cells keep today's
    shape under the cross-check."""
    return build_session_db(
        tmp_path,
        sessions=[(session_id, mfo.SESSION_OUTCOME_CORROBORATION[ledger_outcome])],
        messages=[("msg-%d" % index, session_id)
                  for index in range(message_count)],
        name=name,
    )


def write_state(tmp_path, notes=None):
    state_path = tmp_path / "scheduler-state.json"
    state = {
        "schema": 4,
        "last_run_at": "2026-11-06T02:00:00+00:00",
        "children": [],
        "notes": notes if notes is not None else [],
        "alert": None,
    }
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return state_path


def write_index(tmp_path, lines, name="MEMORY.md"):
    index_path = tmp_path / name
    index_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return index_path


def armed_line(automation_id):
    return ("scheduler armed one-shot %s fires at 2026-11-06T03:00:00Z "
            "(mandate: nightly maintenance)" % automation_id)


@pytest.fixture
def failed_db(tmp_path):
    return build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        tasks_meta=[(WORKSPACE, SESSION_ID, failed_meta())],
        automations=[(AUTO_ID, "Run the   maintenance turn")],
    )


@pytest.fixture
def succeeded_db(tmp_path):
    return build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "succeeded", SESSION_ID, RUN_END_MS)],
        automations=[(AUTO_ID, "Run the   maintenance turn")],
    )


@pytest.fixture
def dispatch_failed_db(tmp_path):
    # the witnessed incident shape: a final failed_to_dispatch verdict,
    # outcome NULL, attempts 4, the raw localized host error in the error
    # column, no session id (the payload never ran)
    return build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                      dispatch_status="failed_to_dispatch", attempts=4,
                      error=RAW_DISPATCH_ERROR)],
        name="dispatch-failed.sqlite",
    )


@pytest.fixture
def skipped_db(tmp_path):
    # the live skipped shape (2026-11-18 probe receipt): attempts 0,
    # outcome NULL
    return build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                      dispatch_status="skipped", attempts=0,
                      error=RAW_DISPATCH_ERROR)],
        name="dispatch-skipped.sqlite",
    )


# ---------------------------------------------------------------------------
# Terminal success and failure recording
# ---------------------------------------------------------------------------


def test_success_records_note_and_keyed_correction(tmp_path, succeeded_db):
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(succeeded_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert result["status"] == "terminal"
    assert result["outcome"] == "succeeded"
    assert result["session_id"] == SESSION_ID
    assert result["error_class"] == mfo.UNKNOWN

    recorded = mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert recorded["status"] == "recorded"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["notes"]) == 1
    note = state["notes"][0]
    assert note["at"] == NOW_ISO
    assert note["note"].startswith(mfo.NOTE_PREFIX)
    assert "correction=pending" in note["note"]
    assert "automation_id=%s" % AUTO_ID in note["note"]
    assert "scheduled_at=%s" % FIRE_MS in note["note"]
    assert "outcome=succeeded" in note["note"]
    assert "session_id=%s" % SESSION_ID in note["note"]
    assert "type=" not in note["note"]

    appended = mfo.append_correction(index_path, result)
    assert appended["status"] == "appended"
    index_text = index_path.read_text(encoding="utf-8")
    # the armed memory line stays intact; the correction supersedes it keyed
    assert armed_line(AUTO_ID) in index_text
    lines = index_text.splitlines()
    correction = [l for l in lines if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(correction) == 1
    assert "automation_id=%s" % AUTO_ID in correction[0]
    assert "scheduled_at=%s" % FIRE_MS in correction[0]
    assert "supersedes=%s@%s" % (AUTO_ID, FIRE_MS) in correction[0]
    assert "outcome=succeeded" in correction[0]
    assert "session_id=%s" % SESSION_ID in correction[0]

    confirmed = mfo.read_correction(index_path, AUTO_ID, FIRE_MS)
    assert confirmed["status"] == "complete"
    marked = mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")
    assert marked["status"] == "updated"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=done" in state["notes"][0]["note"]


def test_failure_records_structured_error_class(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert result["status"] == "terminal"
    assert result["outcome"] == "failed"
    assert result["error_class"] == "provider_business/invalid_request"
    assert result["retryable"] is False

    recorded = mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert recorded["status"] == "recorded"
    note = json.loads(state_path.read_text(encoding="utf-8"))["notes"][0]["note"]
    assert "error=provider_business/invalid_request" in note
    assert "retryable=false" in note
    assert "scheduled_at=%s" % FIRE_MS in note

    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    appended = mfo.append_correction(index_path, result)
    assert appended["status"] == "appended"
    correction = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                  if l.startswith(mfo.CORRECTION_PREFIX)][0]
    assert "outcome=failed" in correction
    assert "scheduled_at=%s" % FIRE_MS in correction
    assert "error=provider_business/invalid_request" in correction
    assert "supersedes=%s@%s" % (AUTO_ID, FIRE_MS) in correction


def test_no_type_field_in_note_grammar(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    text = mfo.outcome_note_text(result)
    fields = mfo.parse_outcome_note(text)
    assert "type" not in fields
    assert fields["correction"] == "pending"
    assert set(fields) == {
        "automation_id", "scheduled_at", "outcome", "session_id",
        "error", "retryable", "correction",
    }


# ---------------------------------------------------------------------------
# Unknown without write: duplicate, nonterminal, missing event, bad schema
# ---------------------------------------------------------------------------


def test_duplicate_observation_is_idempotent(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    first = mfo.record_outcome_note(state_path, result, NOW_ISO)
    second = mfo.record_outcome_note(state_path, result, "2026-11-06T04:05:00+00:00")
    assert second["status"] == "unchanged"
    assert second["reason"] == "identical-note-reused"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["notes"]) == 1
    assert state["notes"][0]["at"] == NOW_ISO  # the first stamp is kept


def test_nonterminal_yields_unknown_and_writes_nothing(tmp_path):
    db_path = build_db(tmp_path,
                       runs=[run_row(AUTO_ID, FIRE_MS, "running", SESSION_ID,
                                     RUN_END_MS)])
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "nonterminal"
    assert result["observed_outcome"] == "running"
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == "unknown"
    assert mfo.append_correction(index_path, result)["status"] == "unknown"
    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index


def test_missing_event_yields_unknown_and_writes_nothing(tmp_path):
    db_path = build_db(tmp_path)  # empty ledger
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "missing-event"
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == "unknown"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["notes"] == []


def test_ambiguous_multiple_rows_yield_unknown(tmp_path):
    db_path = build_db(tmp_path, runs=[
        run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS),
        run_row(AUTO_ID, FIRE_MS, "failed", "sess-other", RUN_END_MS,
                run_id="dup-run"),
    ])
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "ambiguous"
    assert len(result["matched_run_ids"]) == 2


def test_unknown_database_and_schema_write_nothing(tmp_path):
    missing_db = tmp_path / "absent.sqlite"
    no_table_db = tmp_path / "empty.sqlite"
    conn = sqlite3.connect(str(no_table_db))
    conn.execute("CREATE TABLE unrelated (x INTEGER)")
    conn.commit()
    conn.close()
    bad_column_db = build_db(tmp_path, drop_required_column="outcome")
    state_path = write_state(tmp_path, notes=[{"at": "t0", "note": "keep me"}])
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()

    for db_path, reason in ((missing_db, "missing-database"),
                            (no_table_db, "missing-table"),
                            (bad_column_db, "missing-columns")):
        result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
        assert result["status"] == "unknown", db_path
        assert result["reason"] == reason, (db_path, result)
        outcome = mfo.record_outcome_note(state_path, result, NOW_ISO)
        assert outcome["status"] == "unknown"
        append = mfo.append_correction(index_path, result)
        assert append["status"] != "appended"

    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index
    assert json.loads(state_path.read_text(encoding="utf-8"))["notes"] == \
        [{"at": "t0", "note": "keep me"}]


# ---------------------------------------------------------------------------
# Dispatch-terminal classification (plan
# docs/history/plans/2026-11-18-fire-outcome-dispatch-failure-skip-blind-spot.md
# Task 1): the failed_to_dispatch and skipped classes read terminal failed
# with their class tokens, the claimed pre-dispatch state stays unknown and
# writes nothing, record and correction flow end to end, and the raw error
# column never reaches a persisted surface. Every cell carries dispatch in
# its name so the pinned -k dispatch selector collects it.
# ---------------------------------------------------------------------------


def test_dispatch_failed_read_classifies_terminal_failed(tmp_path, dispatch_failed_db):
    result = mfo.read_fire_outcome(dispatch_failed_db, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"
    assert result["outcome"] == "failed"
    assert result["error_class"] == "dispatch-failed/attempts=4"
    assert result["retryable"] is None
    assert result["session_id"] == mfo.UNKNOWN  # the payload never ran
    assert RAW_DISPATCH_ERROR not in json.dumps(result, sort_keys=True)


def test_dispatch_skipped_read_classifies_asleep_skip(tmp_path, skipped_db):
    result = mfo.read_fire_outcome(skipped_db, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"
    assert result["outcome"] == "failed"
    assert result["error_class"] == "asleep-skip/attempts=0"
    assert RAW_DISPATCH_ERROR not in json.dumps(result, sort_keys=True)


def test_dispatch_null_attempts_render_unknown_at_helper_seam():
    # the pinned suite schema declares attempts NOT NULL, so the null case
    # runs at the classification helper's seam, never through a DB row
    classed = mfo.dispatch_terminal_class("failed_to_dispatch", None)
    assert classed["outcome"] == "failed"
    assert classed["error_class"] == "dispatch-failed/attempts=unknown"
    assert mfo.dispatch_terminal_class("skipped", None)["error_class"] == \
        "asleep-skip/attempts=unknown"
    # non-dispatch verdicts classify to nothing
    assert mfo.dispatch_terminal_class("dispatched", 1) is None
    assert mfo.dispatch_terminal_class("claimed", 0) is None
    assert mfo.dispatch_terminal_class(None, 0) is None


def test_dispatch_claimed_empty_outcome_stays_unknown_and_writes_nothing(tmp_path):
    # the pre-dispatch state never classifies terminal: a claimed verdict
    # with an empty outcome keeps every path unknown, interval-free, and
    # write-free
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                    dispatch_status="claimed"),
            run_row(AUTO_ID_OTHER, OVERLAP_FIRE_MS, "succeeded", "sess-peer",
                    OVERLAP_END_MS),
        ],
        name="dispatch-claimed.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "nonterminal"
    assert result["dispatch_status"] == "claimed"
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == "unknown"
    assert mfo.append_correction(index_path, result)["status"] == "unknown"
    # no overlap interval forms for the claimed row even beside a
    # time-overlapping terminal peer
    runs = mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000)
    assert mfo.find_overlaps(runs) == []
    # the rederivation walk reports a nonterminal entry and writes nothing
    report = mfo.rederive_missing_corrections(db_path, index_path, WORKSPACE,
                                              automation_id=AUTO_ID)
    assert len(report) == 1
    assert report[0]["status"] == "unknown"
    assert report[0]["reason"] == "nonterminal"
    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index


def test_dispatch_token_survives_session_id_precedence(tmp_path):
    # the dispatch verdict outranks session attribution: a dispatch-terminal
    # row that also carries a session id keeps the dispatch token; the
    # attribution branch runs only for genuinely executed failed rows
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, None, SESSION_ID, RUN_END_MS,
                      dispatch_status="failed_to_dispatch", attempts=4,
                      error=RAW_DISPATCH_ERROR)],
        tasks_meta=[(WORKSPACE, SESSION_ID, failed_meta())],
        name="dispatch-precedence.sqlite",
    )
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"
    assert result["error_class"] == "dispatch-failed/attempts=4"
    assert result["retryable"] is None
    assert result["session_id"] == SESSION_ID


def test_dispatch_failed_record_and_correct_end_to_end(tmp_path, dispatch_failed_db):
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(dispatch_failed_db, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"
    recorded = mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert recorded["status"] == "recorded"
    note = json.loads(state_path.read_text(encoding="utf-8"))["notes"][0]["note"]
    assert "outcome=failed" in note
    assert "error=dispatch-failed/attempts=4" in note
    assert "correction=pending" in note
    assert "session_id=%s" % mfo.UNKNOWN in note
    appended = mfo.append_correction(index_path, result)
    assert appended["status"] == "appended"
    correction = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                  if l.startswith(mfo.CORRECTION_PREFIX)][0]
    assert "outcome=failed" in correction
    assert "error=dispatch-failed/attempts=4" in correction
    assert "supersedes=%s@%s" % (AUTO_ID, FIRE_MS) in correction
    confirmed = mfo.read_correction(index_path, AUTO_ID, FIRE_MS)
    assert confirmed["status"] == "complete"
    marked = mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")
    assert marked["status"] == "updated"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=done" in state["notes"][0]["note"]


def test_dispatch_skipped_record_and_correct_end_to_end(tmp_path, skipped_db):
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(skipped_db, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"
    recorded = mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert recorded["status"] == "recorded"
    note = json.loads(state_path.read_text(encoding="utf-8"))["notes"][0]["note"]
    assert "error=asleep-skip/attempts=0" in note
    assert "correction=pending" in note
    assert "session_id=%s" % mfo.UNKNOWN in note
    appended = mfo.append_correction(index_path, result)
    assert appended["status"] == "appended"
    correction = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                  if l.startswith(mfo.CORRECTION_PREFIX)][0]
    assert "error=asleep-skip/attempts=0" in correction
    assert "supersedes=%s@%s" % (AUTO_ID, FIRE_MS) in correction


def test_dispatch_schema_gate_missing_attempts_reads_unknown(tmp_path):
    db_path = build_db(tmp_path, drop_required_column="attempts",
                       name="dispatch-missing-attempts.sqlite")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "missing-columns"
    assert result["missing"] == ["attempts"]


def test_dispatch_raw_host_error_never_persisted(tmp_path, dispatch_failed_db):
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(dispatch_failed_db, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"  # the classed row flows through the writes
    mfo.record_outcome_note(state_path, result, NOW_ISO)
    mfo.append_correction(index_path, result)
    mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")
    note = json.loads(state_path.read_text(encoding="utf-8"))["notes"][0]["note"]
    for surface in (json.dumps(result, sort_keys=True),
                    state_path.read_text(encoding="utf-8"),
                    index_path.read_text(encoding="utf-8")):
        assert RAW_DISPATCH_ERROR not in surface
    # the persisted note carries only the token and the attempts count
    assert "error=dispatch-failed/attempts=4" in note


def test_dispatch_read_connect_opens_read_only_uri(tmp_path, dispatch_failed_db):
    real_connect = sqlite3.connect
    recorded = []

    def recording_connect(*args, **kwargs):
        recorded.append((args[0], kwargs))
        return real_connect(*args, **kwargs)

    with mock.patch.object(mfo.sqlite3, "connect",
                           side_effect=recording_connect):
        result = mfo.read_fire_outcome(dispatch_failed_db, AUTO_ID, FIRE_MS,
                                       WORKSPACE)
    assert result["status"] == "terminal"
    assert recorded
    for uri, kwargs in recorded:
        assert uri.startswith("file:")
        assert "mode=ro" in uri
        assert kwargs.get("uri") is True


# ---------------------------------------------------------------------------
# Dispatch-terminal retention (same plan, Task 2): the workspace overlap
# filter and the rederivation walk and the census retain a dispatch-terminal
# row as terminal non-success evidence; the claimed-and-empty row still
# forms no interval and stays in the unknown class; the appended keyed
# correction carries the suppression identity the survey matches on.
# ---------------------------------------------------------------------------


def test_dispatch_terminal_row_retained_as_overlap_candidate(tmp_path):
    # a dispatch-terminal row's interval (scheduled_at through updated_at)
    # is an overlap candidate: read_workspace_runs already returns the row,
    # so the RED leg is the overlap filter that dropped it as nonterminal
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                    dispatch_status="failed_to_dispatch", attempts=4,
                    error=RAW_DISPATCH_ERROR),
            run_row(AUTO_ID_OTHER, OVERLAP_FIRE_MS, "succeeded", "sess-peer",
                    OVERLAP_END_MS),
        ],
        name="dispatch-overlap.sqlite",
    )
    runs = mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000)
    assert [run["run_id"] for run in runs] == [
        "%s:%s" % (AUTO_ID, FIRE_MS),
        "%s:%s" % (AUTO_ID_OTHER, OVERLAP_FIRE_MS),
    ]
    candidates = mfo.find_overlaps(runs)
    assert len(candidates) == 1
    candidate = candidates[0]
    assert set(candidate["run_ids"]) == {
        "%s:%s" % (AUTO_ID, FIRE_MS),
        "%s:%s" % (AUTO_ID_OTHER, OVERLAP_FIRE_MS),
    }
    intervals = {iv["run_id"]: (iv["start"], iv["end"])
                 for iv in candidate["intervals"]}
    assert intervals["%s:%s" % (AUTO_ID, FIRE_MS)] == (FIRE_MS, RUN_END_MS)
    assert candidate["mandate_match"] == mfo.UNKNOWN  # no automations rows


def test_dispatch_claimed_row_forms_no_overlap_interval(tmp_path):
    # negative reuse of the claimed-and-empty boundary: the claimed row
    # joins no candidate even in a workspace whose dispatch-terminal row is
    # retained beside the same time-overlapping terminal peer
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                    dispatch_status="claimed"),
            run_row(AUTO_ID_OTHER, OVERLAP_FIRE_MS, None, None, OVERLAP_END_MS,
                    dispatch_status="failed_to_dispatch", attempts=4,
                    error=RAW_DISPATCH_ERROR),
            run_row("automation-peer", FIRE_MS + 10_000, "succeeded",
                    "sess-peer", FIRE_MS + 50_000),
        ],
        name="dispatch-claimed-overlap.sqlite",
    )
    claimed_run_id = "%s:%s" % (AUTO_ID, FIRE_MS)
    runs = mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000)
    assert claimed_run_id in {run["run_id"] for run in runs}
    candidates = mfo.find_overlaps(runs)
    assert len(candidates) == 1  # only the dispatch-terminal + peer pair
    assert claimed_run_id not in candidates[0]["run_ids"]
    assert set(candidates[0]["run_ids"]) == {
        "%s:%s" % (AUTO_ID_OTHER, OVERLAP_FIRE_MS),
        "automation-peer:%s" % (FIRE_MS + 10_000),
    }


def test_dispatch_rederive_processes_member_with_missing_correction(
        tmp_path, dispatch_failed_db):
    # a retained dispatch-terminal member whose keyed correction is missing
    # is processed by the rederivation walk instead of being skipped as
    # nonterminal: the walk appends the keyed correction and the armed line
    # stays intact
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    report = mfo.rederive_missing_corrections(dispatch_failed_db, index_path,
                                              WORKSPACE)
    assert len(report) == 1
    entry = report[0]
    assert entry["automation_id"] == AUTO_ID
    assert entry["scheduled_at"] == FIRE_MS
    assert entry["status"] == "appended"
    index_text = index_path.read_text(encoding="utf-8")
    assert armed_line(AUTO_ID) in index_text  # armed line preserved
    corrections = [l for l in index_text.splitlines()
                   if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corrections) == 1
    assert "outcome=failed" in corrections[0]
    assert "error=dispatch-failed/attempts=4" in corrections[0]
    # a second survey turn coalesces instead of duplicating
    report2 = mfo.rederive_missing_corrections(dispatch_failed_db, index_path,
                                               WORKSPACE)
    assert report2[0]["status"] == "complete"
    assert len([l for l in index_path.read_text(encoding="utf-8").splitlines()
                if l.startswith(mfo.CORRECTION_PREFIX)]) == 1


def test_census_dispatch_terminal_member_listed_terminal(tmp_path, capsys):
    # the landed census subcommand over a fixture holding a
    # dispatch-terminal one-shot row, invoked with explicit --since-ms and
    # explicit --db, --state, and --index paths per the suite's CLI
    # convention: the member is listed as terminal non-success evidence
    # (eligible) instead of the unknown nonterminal class
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                      dispatch_status="failed_to_dispatch", attempts=4,
                      error=RAW_DISPATCH_ERROR)],
        automations=[(AUTO_ID, "the maintenance turn")],
        name="census-dispatch-eligible.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc = mfo.main([
        "census", "--db", str(db_path), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS - 1000),
        "--state", str(state_path), "--index", str(index_path),
    ])
    assert rc == 0
    verdict = json.loads(capsys.readouterr().out)
    assert verdict["status"] == "ok"
    assert verdict["eligible_count"] == 1
    member = verdict["members"][0]
    assert member["automation_id"] == AUTO_ID
    assert member["scheduled_at"] == FIRE_MS
    assert member["dispatch_status"] == "failed_to_dispatch"
    assert member["class"] == "eligible"
    assert member["eligible"] is True
    assert member["unknown_reason"] is None
    assert verdict["unwired"] is True  # readable surfaces, zero traces
    # the terminal non-success evidence flows through the arm's writes
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "terminal"
    assert result["error_class"] == "dispatch-failed/attempts=4"
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == \
        "recorded"
    assert mfo.append_correction(index_path, result)["status"] == "appended"


def test_census_dispatch_claimed_row_stays_unknown(tmp_path, capsys):
    # census negative direction over the same landed subcommand: a
    # claimed-and-empty row stays in the unknown class and is never listed
    # as terminal evidence
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, None, None, RUN_END_MS,
                      dispatch_status="claimed")],
        automations=[(AUTO_ID, "the maintenance turn")],
        name="census-dispatch-claimed.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc = mfo.main([
        "census", "--db", str(db_path), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS - 1000),
        "--state", str(state_path), "--index", str(index_path),
    ])
    assert rc == 0
    verdict = json.loads(capsys.readouterr().out)
    assert verdict["status"] == "ok"
    assert verdict["eligible_count"] == 0
    member = verdict["members"][0]
    assert member["class"] == "unknown"
    assert member["eligible"] is False
    assert member["unknown_reason"] == "nonterminal"
    assert verdict["unwired"] == mfo.UNKNOWN


def test_dispatch_correction_suppression_key_matches_armed_line(
        tmp_path, dispatch_failed_db):
    # the survey's read-side suppression matches on (automation_id,
    # scheduled_at): the appended correction's automation_id equals the
    # armed line's carrier-id token and its scheduled_at equals the epoch
    # ms of the armed line's ISO instant
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(dispatch_failed_db, AUTO_ID, FIRE_MS,
                                   WORKSPACE)
    assert mfo.append_correction(index_path, result)["status"] == "appended"
    armed = [l for l in index_path.read_text(encoding="utf-8").splitlines()
             if "scheduler armed one-shot" in l][0]
    match = re.search(r"armed one-shot (\S+) fires at (\S+)", armed)
    carrier_id, instant = match.group(1), match.group(2)
    armed_epoch_ms = int(datetime.fromisoformat(
        instant.replace("Z", "+00:00")).timestamp() * 1000)
    assert armed_epoch_ms == FIRE_MS  # the armed instant is the fire time
    correction = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                  if l.startswith(mfo.CORRECTION_PREFIX)][0]
    fields = {}
    for chunk in correction.split("|"):
        if "=" in chunk:
            name, _, value = chunk.partition("=")
            fields[name] = value
    assert fields["automation_id"] == carrier_id
    assert fields["scheduled_at"] == str(armed_epoch_ms)


# ---------------------------------------------------------------------------
# Error attribution: absent detail and sensitive-field omission
# ---------------------------------------------------------------------------


def test_absent_error_detail_yields_unknown_class(tmp_path):
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        # no tasks row at all: attribution absent
    )
    session_db = corroborating_store(tmp_path)
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert result["status"] == "terminal"
    assert result["outcome"] == "failed"
    assert result["error_class"] == mfo.UNKNOWN
    assert result["retryable"] is None
    state_path = write_state(tmp_path)
    mfo.record_outcome_note(state_path, result, NOW_ISO)
    note = json.loads(state_path.read_text(encoding="utf-8"))["notes"][0]["note"]
    assert "error=unknown" in note
    assert "retryable=unknown" in note


def test_absent_attribution_member_yields_unknown_class(tmp_path):
    partial = json.dumps({
        "lastError": {"attribution": {"exceptionKind": "provider_business"}}})
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        tasks_meta=[(WORKSPACE, SESSION_ID, partial)],
    )
    session_db = corroborating_store(tmp_path)
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert result["error_class"] == mfo.UNKNOWN
    assert result["retryable"] is None


def test_sensitive_raw_fields_are_never_persisted(tmp_path, failed_db):
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(corroborating_store(tmp_path)))
    mfo.record_outcome_note(state_path, result, NOW_ISO)
    mfo.append_correction(index_path, result)
    mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")
    for surface in (json.dumps(result), state_path.read_text(encoding="utf-8"),
                    index_path.read_text(encoding="utf-8")):
        assert RAW_MESSAGE not in surface
        assert RAW_REQUEST_ID not in surface
        assert "providerErrorCode" not in surface
        assert "detail" not in surface


def test_sqlite_connection_is_read_only(tmp_path):
    db_path = build_db(tmp_path,
                       runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID,
                                     RUN_END_MS)])
    conn = mfo._connect_ro(db_path)
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("INSERT INTO automation_runs (run_id, automation_id,"
                         " workspace_key, created_at, updated_at)"
                         " VALUES ('x','y','z',1,2)")
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Overlap candidates (post-fire, report-only)
# ---------------------------------------------------------------------------


def overlap_db(tmp_path, prompts=(("Run the   maintenance turn",),
                                  ("Run the maintenance turn",))):
    runs = [
        run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS),
        run_row(AUTO_ID_OTHER, OVERLAP_FIRE_MS, "succeeded", "sess-peer",
                OVERLAP_END_MS),
    ]
    return build_db(
        tmp_path, runs=runs, name="overlap.sqlite",
        automations=[(AUTO_ID, prompts[0][0]), (AUTO_ID_OTHER, prompts[1][0])],
    )


def test_recurring_overlap_reported_with_both_run_ids(tmp_path):
    db_path = overlap_db(tmp_path)
    runs = mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000)
    candidates = mfo.find_overlaps(runs)
    assert len(candidates) == 1
    candidate = candidates[0]
    ids = set(candidate["run_ids"])
    assert "%s:%s" % (AUTO_ID, FIRE_MS) in ids
    assert "%s:%s" % (AUTO_ID_OTHER, OVERLAP_FIRE_MS) in ids
    assert candidate["mandate_match"] is True  # prompts normalize equal
    # non-overlapping intervals produce no candidate
    runs_disjoint = [dict(r) for r in runs]
    runs_disjoint[1]["scheduled_at"] = RUN_END_MS + 1
    runs_disjoint[1]["updated_at"] = RUN_END_MS + 1000
    assert mfo.find_overlaps(runs_disjoint) == []


def test_recurring_carrier_runs_are_included(tmp_path):
    runs = [
        run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS),
        run_row(AUTO_ID_RECURRING, FIRE_MS + 10_000, "succeeded", "sess-rec",
                FIRE_MS + 40_000),
    ]
    db_path = build_db(tmp_path, runs=runs,
                       automations=[(AUTO_ID, "prompt one"),
                                    (AUTO_ID_RECURRING, "prompt two")])
    candidates = mfo.find_overlaps(
        mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000))
    assert len(candidates) == 1
    assert candidates[0]["mandate_match"] is False  # both prompts differ


def test_missing_prompt_mandate_match_unknown(tmp_path):
    # no automations rows at all: prompts absent for both runs
    db_path = build_db(tmp_path, runs=[
        run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS),
        run_row(AUTO_ID_OTHER, OVERLAP_FIRE_MS, "succeeded", "sess-peer",
                OVERLAP_END_MS),
    ])
    candidates = mfo.find_overlaps(
        mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000))
    assert len(candidates) == 1
    assert candidates[0]["mandate_match"] == mfo.UNKNOWN
    assert len(candidates[0]["run_ids"]) == 2


def test_nonterminal_rows_form_no_interval(tmp_path):
    db_path = build_db(tmp_path, runs=[
        run_row(AUTO_ID, FIRE_MS, "running", SESSION_ID, RUN_END_MS),
        run_row(AUTO_ID_OTHER, OVERLAP_FIRE_MS, "succeeded", "sess-peer",
                OVERLAP_END_MS),
    ])
    candidates = mfo.find_overlaps(
        mfo.read_workspace_runs(db_path, WORKSPACE, FIRE_MS - 1000))
    assert candidates == []


# ---------------------------------------------------------------------------
# Retention cap: newest 30 outcome notes, unrelated notes preserved
# ---------------------------------------------------------------------------


def test_retention_keeps_newest_30_same_prefix_only(tmp_path):
    state_path = write_state(
        tmp_path,
        notes=[{"at": "old", "note": "unrelated incident note"}],
    )
    base = {
        "automation_id": AUTO_ID,
        "session_id": SESSION_ID,
        "error_class": mfo.UNKNOWN,
        "retryable": None,
    }
    for index in range(31):
        result = dict(base, outcome="succeeded", scheduled_at=FIRE_MS + index * 1000)
        outcome = mfo.record_outcome_note(state_path, result, NOW_ISO)
        assert outcome["status"] == "recorded"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    outcome_notes = [n for n in state["notes"]
                     if n["note"].startswith(mfo.NOTE_PREFIX)]
    assert len(outcome_notes) == mfo.RETENTION_CAP
    # the oldest same-prefix note (FIRE_MS itself) was pruned
    scheduled = {int(mfo.parse_outcome_note(n["note"])["scheduled_at"])
                 for n in outcome_notes}
    assert FIRE_MS not in scheduled
    assert FIRE_MS + 1000 in scheduled
    # the unrelated note survives every prune
    assert {"at": "old", "note": "unrelated incident note"} in state["notes"]


def test_retention_ignores_correction_status(tmp_path):
    state_path = write_state(tmp_path)
    base = {"automation_id": AUTO_ID, "session_id": SESSION_ID,
            "error_class": mfo.UNKNOWN, "retryable": None,
            "outcome": "succeeded", "scheduled_at": FIRE_MS}
    mfo.record_outcome_note(state_path, base, NOW_ISO)
    mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")
    for index in range(30):
        result = dict(base, scheduled_at=FIRE_MS + 5000 + index * 1000)
        mfo.record_outcome_note(state_path, result, NOW_ISO)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    outcome_notes = [n for n in state["notes"]
                     if n["note"].startswith(mfo.NOTE_PREFIX)]
    assert len(outcome_notes) == mfo.RETENTION_CAP
    scheduled = {int(mfo.parse_outcome_note(n["note"])["scheduled_at"])
                 for n in outcome_notes}
    assert FIRE_MS not in scheduled  # the done note aged out like any other


# ---------------------------------------------------------------------------
# Memory correction: append-first supersession, recovery, concurrency
# ---------------------------------------------------------------------------


def test_append_first_supersession_keeps_armed_line(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    first = mfo.append_correction(index_path, result)
    assert first["status"] == "appended"
    text = index_path.read_text(encoding="utf-8")
    assert text.splitlines().index(armed_line(AUTO_ID)) == 0  # line preserved
    # exact-key read: identical entry is complete; a retry appends nothing
    second = mfo.append_correction(index_path, result)
    assert second["status"] == "complete"
    assert second["reason"] == "identical-entry-present"
    lines = [l for l in text.splitlines() if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(index_path.read_text(encoding="utf-8").splitlines()) == \
        len(text.splitlines())  # no duplicate appended
    assert lines == [l for l in
                     index_path.read_text(encoding="utf-8").splitlines()
                     if l.startswith(mfo.CORRECTION_PREFIX)]


def test_failed_append_recovery_via_rederivation(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    index_path = write_index(
        tmp_path, [armed_line(AUTO_ID), armed_line(AUTO_ID)])  # non-unique
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    mfo.record_outcome_note(state_path, result, NOW_ISO)

    blocked = mfo.append_correction(index_path, result)
    assert blocked["status"] == "blocked"
    assert blocked["reason"] == "armed-target-not-uniquely-identified"
    # no correction may exist after a blocked append
    assert mfo.read_correction(index_path, AUTO_ID, FIRE_MS)["status"] == "absent"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=pending" in state["notes"][0]["note"]

    # repair the index to a uniquely identified armed target, then the
    # survey's re-derivation retries the append and closes the correction
    index_path.write_text(armed_line(AUTO_ID) + "\n", encoding="utf-8")
    report = mfo.rederive_missing_corrections(failed_db, index_path, WORKSPACE,
                                              state_path=state_path,
                                              session_db=str(session_db))
    assert report and report[0]["status"] == "appended"
    assert report[0]["note_status"] == "updated"
    assert mfo.read_correction(index_path, AUTO_ID, FIRE_MS)["status"] == "complete"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=done" in state["notes"][0]["note"]


def test_missing_correction_rederived_after_note_ages_out(tmp_path, failed_db):
    # runtime row retained; the state note was pruned by retention earlier
    session_db = corroborating_store(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    report = mfo.rederive_missing_corrections(failed_db, index_path, WORKSPACE,
                                              session_db=str(session_db))
    assert report and report[0]["status"] == "appended"
    assert mfo.read_correction(index_path, AUTO_ID, FIRE_MS)["status"] == "complete"
    # a second survey re-derivation coalesces instead of duplicating
    report2 = mfo.rederive_missing_corrections(failed_db, index_path, WORKSPACE,
                                               session_db=str(session_db))
    assert report2 and report2[0]["status"] == "complete"
    corrections = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                   if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corrections) == 1


def test_run_row_aged_out_reports_unknown(tmp_path):
    db_path = build_db(tmp_path)  # the row aged out of the ledger
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    report = mfo.rederive_missing_corrections(db_path, index_path, WORKSPACE)
    assert report == []


# ---------------------------------------------------------------------------
# Unavailable source: visible unknown entries, never an empty-list fold
# (pass 2 focused fix; a present store with no retained rows still reads
# empty, which is the aged-out case asserted directly above)
# ---------------------------------------------------------------------------


def test_workspace_read_raises_source_unavailable(tmp_path):
    missing_db = tmp_path / "absent-workspace.sqlite"
    no_table_db = tmp_path / "no-runs-table.sqlite"
    conn = sqlite3.connect(str(no_table_db))
    conn.execute("CREATE TABLE unrelated (x INTEGER)")
    conn.commit()
    conn.close()
    bad_column_db = build_db(tmp_path, drop_required_column="outcome",
                             name="bad-runs-columns.sqlite")
    corrupt_db = tmp_path / "corrupt-workspace.sqlite"
    corrupt_db.write_bytes(b"definitely not a sqlite database")
    expected = {
        missing_db: "missing-database",
        no_table_db: "missing-table",
        bad_column_db: "missing-columns",
        corrupt_db: "db-error",
    }
    for db_path, reason in expected.items():
        with pytest.raises(mfo.SourceUnavailable) as excinfo:
            mfo.read_workspace_runs(db_path, WORKSPACE, 0)
        assert excinfo.value.reason == reason, (db_path, excinfo.value.reason)
        assert excinfo.value.unknown_payload()["status"] == mfo.UNKNOWN


def test_rederive_reports_unavailable_source_as_unknown_entry(tmp_path):
    missing_db = tmp_path / "absent-rederive.sqlite"
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    state_path = write_state(tmp_path)
    before_index = index_path.read_bytes()
    report = mfo.rederive_missing_corrections(
        missing_db, index_path, WORKSPACE, state_path=state_path)
    assert len(report) == 1
    entry = report[0]
    assert entry["status"] == mfo.UNKNOWN
    assert entry["reason"] == "missing-database"
    # a workspace-level unknown entry, not a per-run entry
    assert "automation_id" not in entry
    assert "scheduled_at" not in entry
    # nothing inferred, nothing written
    assert index_path.read_bytes() == before_index
    assert json.loads(state_path.read_text(encoding="utf-8"))["notes"] == []

    # a corrupt store reports the same visibility with the db-error reason
    corrupt_db = tmp_path / "corrupt-rederive.sqlite"
    corrupt_db.write_bytes(b"still not a database")
    report = mfo.rederive_missing_corrections(corrupt_db, index_path, WORKSPACE)
    assert len(report) == 1
    assert report[0]["status"] == mfo.UNKNOWN
    assert report[0]["reason"] == "db-error"


def test_cli_overlaps_reports_unavailable_source(tmp_path, capsys):
    absent_db = tmp_path / "absent-overlaps.sqlite"
    rc = mfo.main([
        "overlaps", "--db", str(absent_db), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS - 1000),
    ])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 1
    assert payload[0]["status"] == mfo.UNKNOWN
    assert payload[0]["reason"] == "missing-database"
    # a present-but-empty ledger still prints a plain empty candidate list
    empty_db = build_db(tmp_path, name="empty-overlaps.sqlite")
    rc = mfo.main([
        "overlaps", "--db", str(empty_db), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS - 1000),
    ])
    assert rc == 0
    assert json.loads(capsys.readouterr().out) == []


def test_cli_rederive_reports_unavailable_source(tmp_path, capsys):
    absent_db = tmp_path / "absent-rederive-cli.sqlite"
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc = mfo.main([
        "rederive-corrections", "--db", str(absent_db), "--workspace-key",
        WORKSPACE, "--index", str(index_path),
    ])
    assert rc == 0
    report = json.loads(capsys.readouterr().out)
    assert len(report) == 1
    assert report[0]["status"] == mfo.UNKNOWN
    assert report[0]["reason"] == "missing-database"


def test_concurrent_identical_state_observation_coalesces(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    peer_note = {"at": "2026-11-06T03:04:00+00:00",
                 "note": mfo.outcome_note_text(result)}

    real_load = mfo._load_state
    state = {"calls": 0}

    def racing_load(path):
        state["calls"] += 1
        if state["calls"] == 1:
            # the peer lands its identical note before our drift re-read
            current = json.loads(Path(path).read_text(encoding="utf-8"))
            current["notes"].append(peer_note)
            Path(path).write_text(json.dumps(current, indent=2) + "\n",
                                  encoding="utf-8")
        return real_load(path)

    with mock.patch.object(mfo, "_load_state", side_effect=racing_load):
        outcome = mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert outcome["status"] == "unchanged"
    assert outcome["reason"] == "identical-note-reused"
    notes = json.loads(state_path.read_text(encoding="utf-8"))["notes"]
    matching = [n for n in notes if mfo.outcome_note_key(n["note"]) ==
                (AUTO_ID, str(FIRE_MS))]
    assert len(matching) == 1  # coalesced with the peer's identical note


def test_concurrent_identical_index_observation_coalesces(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    peer_line = mfo.correction_line_text(result)

    real_read = mfo._read_bytes
    state = {"calls": 0}

    def racing_read(path):
        state["calls"] += 1
        if state["calls"] == 1:
            # the peer appends its identical correction before our re-read
            current = Path(path).read_bytes()
            Path(path).write_bytes(current + peer_line.encode("utf-8") + b"\n")
            return current
        return real_read(path)

    with mock.patch.object(mfo, "_read_bytes", side_effect=racing_read):
        outcome = mfo.append_correction(index_path, result)
    assert outcome["status"] == "complete"
    assert outcome["reason"] == "identical-entry-present"
    corrections = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                   if l.startswith(mfo.CORRECTION_PREFIX)]
    assert corrections == [peer_line]


def test_second_drift_records_loss_without_writing(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))

    real_load = mfo._load_state
    state = {"calls": 0}

    def always_drifting_load(path):
        state["calls"] += 1
        if state["calls"] > 1 and state["calls"] % 2 == 0:
            # a concurrent writer keeps moving the file before every commit
            current = Path(path).read_text(encoding="utf-8")
            Path(path).write_text(current.replace(
                '"children": []', '"children": [], "drift": %d' % state["calls"]),
                encoding="utf-8")
        return real_load(path)

    with mock.patch.object(mfo, "_load_state", side_effect=always_drifting_load):
        outcome = mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert outcome["status"] == "unknown"
    assert outcome["reason"] == "state-drift-unresolved"
    notes = json.loads(state_path.read_text(encoding="utf-8"))["notes"]
    assert not [n for n in notes if n["note"].startswith(mfo.NOTE_PREFIX)]


def test_state_write_lock_timeout_returns_unknown_without_writing(
    tmp_path, failed_db, monkeypatch
):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    before = state_path.read_bytes()
    result = mfo.read_fire_outcome(
        failed_db, AUTO_ID, FIRE_MS, WORKSPACE, session_db=str(session_db)
    )

    def refuse(*args, **kwargs):
        raise mfo.StateWriteLockTimeout(
            tmp_path / "scheduler-state.lock",
            2.0,
            {"pid": 4321, "operation": "peer-edit", "started_at": "now"},
        )

    monkeypatch.setattr(mfo, "scheduler_state_write_lock", refuse)
    outcome = mfo.record_outcome_note(state_path, result, NOW_ISO)

    assert outcome["status"] == "unknown"
    assert outcome["reason"] == "state-write-lock-timeout"
    assert outcome["last_recorded_lock_metadata"]["pid"] == 4321
    assert state_path.read_bytes() == before


# ---------------------------------------------------------------------------
# Conflicting outcomes
# ---------------------------------------------------------------------------


def test_conflicting_state_outcome_is_unknown_without_write(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == "recorded"

    conflicting = dict(result, outcome="succeeded")
    outcome = mfo.record_outcome_note(state_path, conflicting, NOW_ISO)
    assert outcome["status"] == "unknown"
    assert outcome["reason"] == "conflicting-outcome-data"
    notes = json.loads(state_path.read_text(encoding="utf-8"))["notes"]
    assert len(notes) == 1  # the original note stands; no second note written
    assert "outcome=failed" in notes[0]["note"]


def test_re_record_identical_data_after_done_flip_reuses_note(tmp_path, failed_db):
    # idempotency is decided on the outcome-data fields only: the
    # writer-managed correction status never collides with it, so
    # re-recording identical outcome data after this module flipped the
    # note to done is idempotent reuse, not unknown
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == "recorded"
    mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")

    again = mfo.record_outcome_note(state_path, result, "2026-11-06T05:05:00+00:00")
    assert again["status"] == "unchanged"
    assert again["reason"] == "identical-note-reused"
    notes = json.loads(state_path.read_text(encoding="utf-8"))["notes"]
    assert len(notes) == 1  # no duplicate note
    assert "correction=done" in notes[0]["note"]  # the flip stands
    assert notes[0]["at"] == NOW_ISO  # the first stamp is kept


def test_re_record_different_outcome_after_done_flip_still_conflicts(tmp_path, failed_db):
    # a genuinely different outcome datum is a conflict even when the
    # correction status also differs
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    mfo.record_outcome_note(state_path, result, NOW_ISO)
    mfo.update_correction_status(state_path, AUTO_ID, FIRE_MS, "done")

    conflicting = dict(result, outcome="succeeded")
    outcome = mfo.record_outcome_note(state_path, conflicting, NOW_ISO)
    assert outcome["status"] == "unknown"
    assert outcome["reason"] == "conflicting-outcome-data"
    notes = json.loads(state_path.read_text(encoding="utf-8"))["notes"]
    assert len(notes) == 1
    assert "outcome=failed" in notes[0]["note"]
    assert "correction=done" in notes[0]["note"]


def test_conflicting_index_entries_are_ambiguous(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert mfo.append_correction(index_path, result)["status"] == "appended"
    conflicting = dict(result, outcome="succeeded")
    outcome = mfo.append_correction(index_path, conflicting)
    assert outcome["status"] == "ambiguous"
    assert outcome["reason"] == "conflicting-entries-present"
    # the rejected append wrote nothing: one valid entry stands, the plain
    # exact-key read stays complete
    assert mfo.read_correction(index_path, AUTO_ID, FIRE_MS)["status"] == "complete"
    corrections = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                   if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corrections) == 1
    # when two conflicting bodies do exist at the exact key (an older
    # writer's residue), the read is ambiguous and further appends refuse
    with open(index_path, "a", encoding="utf-8") as handle:
        handle.write(mfo.correction_line_text(conflicting) + "\n")
    assert mfo.read_correction(index_path, AUTO_ID, FIRE_MS)["status"] == "ambiguous"
    assert mfo.append_correction(index_path, result)["status"] == "ambiguous"
    assert mfo.append_correction(index_path, conflicting)["status"] == "ambiguous"
    corrections = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                   if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corrections) == 2  # report-only; nothing is deleted


def test_ambiguous_conflict_is_reported_not_corrected(tmp_path, failed_db):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    mfo.record_outcome_note(state_path, result, NOW_ISO)
    mfo.append_correction(index_path, result)
    conflicting = dict(result, outcome="succeeded")
    with open(index_path, "a", encoding="utf-8") as handle:
        handle.write(mfo.correction_line_text(conflicting) + "\n")
    report = mfo.rederive_missing_corrections(failed_db, index_path, WORKSPACE,
                                              state_path=state_path,
                                              session_db=str(session_db))
    assert report[0]["status"] == "ambiguous"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=pending" in state["notes"][0]["note"]  # never flipped done


def test_rederive_done_flip_requires_matching_body(tmp_path):
    # a single same-key correction whose body conflicts with the derived
    # body (here: appended from an attribution-absent read, error=unknown,
    # then re-derived from a run row WITH attribution) keeps the note
    # pending and is reported ambiguous; nothing is written to the index
    db_plain = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="plain-fire.sqlite",
    )
    session_db = corroborating_store(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    plain = mfo.read_fire_outcome(db_plain, AUTO_ID, FIRE_MS, WORKSPACE,
                                  session_db=str(session_db))
    assert plain["error_class"] == mfo.UNKNOWN
    assert mfo.append_correction(index_path, plain)["status"] == "appended"
    before_index = index_path.read_bytes()

    db_attribution = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        tasks_meta=[(WORKSPACE, SESSION_ID, failed_meta())],
        name="attribution-fire.sqlite",
    )
    state_path = write_state(tmp_path)
    result = mfo.read_fire_outcome(db_attribution, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert result["error_class"] != plain["error_class"]
    mfo.record_outcome_note(state_path, result, NOW_ISO)

    report = mfo.rederive_missing_corrections(
        db_attribution, index_path, WORKSPACE, state_path=state_path,
        session_db=str(session_db))
    assert report and report[0]["status"] == "ambiguous"
    assert report[0]["index_status"] == "ambiguous"
    assert "note_status" not in report[0]  # no done flip attempted
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=pending" in state["notes"][0]["note"]
    assert index_path.read_bytes() == before_index  # nothing appended
    # the gate is the expected-body read itself, not a plain same-key hit
    confirmed = mfo.read_correction(index_path, AUTO_ID, FIRE_MS,
                                    expected_line=mfo.correction_line_text(result))
    assert confirmed["status"] == "ambiguous"


def test_rederive_done_flip_with_matching_body(tmp_path, failed_db):
    # the index already holds the identical derived correction body; the
    # re-derivation confirms complete-with-matching-body and flips done
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    result = mfo.read_fire_outcome(failed_db, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    mfo.record_outcome_note(state_path, result, NOW_ISO)
    assert mfo.append_correction(index_path, result)["status"] == "appended"

    report = mfo.rederive_missing_corrections(
        failed_db, index_path, WORKSPACE, state_path=state_path,
        session_db=str(session_db))
    assert report and report[0]["status"] == "complete"
    assert report[0]["note_status"] == "updated"
    assert report[0]["note_reason"] == "correction-done"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=done" in state["notes"][0]["note"]


# ---------------------------------------------------------------------------
# Session-store cross-check (plan
# docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
# Task 1): the read path consults the runtime session store at the
# terminal-evidence boundary before any terminal fact is consumed. Every
# cell passes an explicit session-store fixture path; no consult reaches
# the home fallback (the autouse hermeticity guard enforces it suite-wide).
# ---------------------------------------------------------------------------


def test_session_store_contradiction_demotes_terminal_failed(tmp_path):
    # the witnessed incident shape: the ledger records failed (empty error
    # column, zero attempts) while the linked session completed with
    # message records present
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                      attempts=0, error="")],
        name="contradiction-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-1", SESSION_ID), ("msg-2", SESSION_ID),
                  ("msg-3", SESSION_ID)],
        name="contradiction-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-contradiction"
    assert result["observed_outcome"] == "failed"
    assert result["store_last_outcome"] == "completed"
    assert result["message_count"] == 3
    assert result["session_id"] == SESSION_ID
    # structured members only: the store's content records never surface
    assert RAW_STORE_MESSAGE not in json.dumps(result, sort_keys=True)


def test_session_store_corroboration_keeps_terminal_shape(tmp_path):
    # the same ledger shape with the session row reading error stays a
    # confident terminal failed in today's result shape, unchanged
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="corroboration-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="corroboration-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "terminal"
    assert result["reason"] == "ok"
    assert result["outcome"] == "failed"
    assert result["session_id"] == SESSION_ID
    assert result["error_class"] == mfo.UNKNOWN
    # the map's other arm: ledger succeeded matches store completed
    succeeded_ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID_OTHER, LATE_FIRE_MS, "succeeded", SESSION_ID,
                      LATE_FIRE_MS + 60_000)],
        name="corroboration-succeeded-ledger.sqlite",
    )
    completed_store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-2", SESSION_ID)],
        name="corroboration-completed-store.sqlite",
    )
    result = mfo.read_fire_outcome(succeeded_ledger, AUTO_ID_OTHER,
                                   LATE_FIRE_MS, WORKSPACE,
                                   session_db=str(completed_store))
    assert result["status"] == "terminal"
    assert result["outcome"] == "succeeded"
    assert result["reason"] == "ok"


def test_session_store_unavailable_demotes_with_reused_shapes(tmp_path):
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="unavailable-ledger.sqlite",
    )

    missing_store = tmp_path / "absent-session-store.sqlite"

    no_tables_store = tmp_path / "no-session-table.sqlite"
    conn = sqlite3.connect(str(no_tables_store))
    conn.execute("CREATE TABLE unrelated (x INTEGER)")
    conn.commit()
    conn.close()

    no_last_outcome_store = tmp_path / "no-last-outcome-column.sqlite"
    conn = sqlite3.connect(str(no_last_outcome_store))
    conn.execute("CREATE TABLE session (id TEXT PRIMARY KEY,"
                 " time_created INTEGER NOT NULL,"
                 " time_updated INTEGER NOT NULL)")
    conn.execute("CREATE TABLE message (id TEXT PRIMARY KEY,"
                 " session_id TEXT NOT NULL, content TEXT)")
    conn.commit()
    conn.close()

    no_message_table_store = tmp_path / "no-message-table.sqlite"
    conn = sqlite3.connect(str(no_message_table_store))
    conn.execute("CREATE TABLE session (id TEXT PRIMARY KEY,"
                 " last_outcome TEXT, time_created INTEGER NOT NULL,"
                 " time_updated INTEGER NOT NULL)")
    conn.commit()
    conn.close()

    no_message_session_store = tmp_path / "no-message-session-column.sqlite"
    conn = sqlite3.connect(str(no_message_session_store))
    conn.execute("CREATE TABLE session (id TEXT PRIMARY KEY,"
                 " last_outcome TEXT, time_created INTEGER NOT NULL,"
                 " time_updated INTEGER NOT NULL)")
    conn.execute("CREATE TABLE message (id TEXT PRIMARY KEY, body TEXT)")
    conn.commit()
    conn.close()

    expected = [
        (missing_store, None, None),
        (no_tables_store, "session", None),
        (no_last_outcome_store, "session", ["last_outcome"]),
        (no_message_table_store, "message", None),
        (no_message_session_store, "message", ["session_id"]),
    ]
    for store_path, table, missing in expected:
        result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                       session_db=str(store_path))
        assert result["status"] == "unknown", store_path
        assert result["reason"] == "session-store-unavailable", \
            (store_path, result)
        assert result["observed_outcome"] == "failed", (store_path, result)
        assert "outcome" not in result, (store_path, result)
        if table is not None:
            assert result["table"] == table, (store_path, result)
        if missing is not None:
            assert result["missing"] == missing, (store_path, result)


def test_session_store_demoted_payload_carries_observed_outcome_member(tmp_path):
    # the demoted result carries the observed ledger outcome as a
    # non-outcome member (the reader's observed_outcome precedent), never
    # a top-level outcome field
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                      attempts=0, error="")],
        name="demoted-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-1", SESSION_ID)],
        name="demoted-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "unknown"
    assert "outcome" not in result
    assert result["observed_outcome"] == "failed"


def test_session_store_missing_session_demotes_naming_absent_side(tmp_path):
    # ledger side: the executed row carries a null session id even though
    # the store is present and readable
    null_ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", None, RUN_END_MS)],
        name="missing-session-null-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="missing-session-store.sqlite",
    )
    result = mfo.read_fire_outcome(null_ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-missing-session"
    assert result["absent_side"] == "ledger"
    assert result["session_id"] is None
    assert "outcome" not in result
    # store side: the named session has no row in a present store
    absent_ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="missing-session-absent-ledger.sqlite",
    )
    other_store = build_session_db(
        tmp_path,
        sessions=[("sess-other", "error")],
        messages=[("msg-2", "sess-other")],
        name="missing-session-other-store.sqlite",
    )
    result = mfo.read_fire_outcome(absent_ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(other_store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-missing-session"
    assert result["absent_side"] == "store"
    assert result["session_id"] == SESSION_ID
    assert "outcome" not in result


def test_session_store_reuse_ambiguous_names_both_runs(tmp_path):
    # the sess_6cb2b511 shape: two retained run rows share one session id
    # even though the store's last_outcome agrees with the failed row
    ledger = build_db(
        tmp_path,
        runs=[
            run_row("automation-46d13827", FIRE_MS, "failed", SESSION_ID,
                    RUN_END_MS, run_id="automation-46d13827"),
            run_row("automation-5e314d42", LATE_FIRE_MS, "succeeded",
                    SESSION_ID, LATE_FIRE_MS + 60_000,
                    run_id="automation-5e314d42"),
        ],
        name="reuse-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="reuse-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, "automation-46d13827", FIRE_MS,
                                   WORKSPACE, session_db=str(store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-reuse-ambiguous"
    assert result["matched_run_ids"] == ["automation-46d13827",
                                         "automation-5e314d42"]
    assert result["ledger_outcomes"] == {
        "automation-46d13827": "failed",
        "automation-5e314d42": "succeeded",
    }
    assert result["session_id"] == SESSION_ID
    assert "outcome" not in result
    # the joined peer demotes the same way from its own key
    peer = mfo.read_fire_outcome(ledger, "automation-5e314d42", LATE_FIRE_MS,
                                 WORKSPACE, session_db=str(store))
    assert peer["status"] == "unknown"
    assert peer["reason"] == "session-store-reuse-ambiguous"


def test_session_store_dispatch_terminal_skips_the_consult(tmp_path):
    # a dispatch-terminal verdict is terminal evidence on its own: no
    # session consult runs even when a contradicting store row exists,
    # and an unresolvable store path leaves the verdict unchanged
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, None, SESSION_ID, RUN_END_MS,
                      dispatch_status="failed_to_dispatch", attempts=4,
                      error=RAW_DISPATCH_ERROR)],
        name="dispatch-isolation-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-1", SESSION_ID)],
        name="dispatch-isolation-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "terminal"
    assert result["outcome"] == "failed"
    assert result["error_class"] == "dispatch-failed/attempts=4"
    assert RAW_DISPATCH_ERROR not in json.dumps(result, sort_keys=True)
    # the same verdict over a missing store path: the consult never ran
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(tmp_path / "absent-store.sqlite"))
    assert result["status"] == "terminal"
    assert result["error_class"] == "dispatch-failed/attempts=4"


def test_session_store_consult_runs_for_claimed_status_row(tmp_path):
    # the dispatch_status value never gates the consult: a terminal row
    # whose dispatch_status reads the schema default claimed corroborates
    # and demotes exactly like a dispatched row
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                      dispatch_status="claimed", attempts=0)],
        name="claimed-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="claimed-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "terminal"
    assert result["outcome"] == "failed"
    contradicting = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-2", SESSION_ID)],
        name="claimed-contradicting-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(contradicting))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-contradiction"
    assert result["store_last_outcome"] == "completed"


def test_session_store_out_of_map_and_null_tokens_never_corroborate(tmp_path):
    # r1 finding F7 witness: the live store's last_outcome vocabulary
    # probes completed, error, interrupted, and null (plan Gist edge
    # cases); an out-of-map token and a NULL token are contradiction
    # evidence carrying the observed store value, never silent
    # corroboration
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                      attempts=0, error="")],
        name="out-of-map-ledger.sqlite",
    )
    interrupted_store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "interrupted")],
        messages=[("msg-1", SESSION_ID)],
        name="interrupted-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(interrupted_store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-contradiction"
    assert result["store_last_outcome"] == "interrupted"
    assert result["observed_outcome"] == "failed"
    assert "outcome" not in result
    null_store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, None)],
        messages=[("msg-2", SESSION_ID)],
        name="null-store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(null_store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-contradiction"
    assert result["store_last_outcome"] is None
    assert result["observed_outcome"] == "failed"
    assert "outcome" not in result


def test_session_store_unselected_is_unknown_without_home_probe(
        tmp_path, monkeypatch):
    # hermeticity: with HOME redirected to a fixture home, no session store
    # is selected, so the resolver yields None and the consult reports
    # unknown instead of inferring a store from the home directory
    home = tmp_path / "redirected-home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    assert mfo.resolve_session_db_path() is None
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="fallback-ledger.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-unavailable"


def test_session_store_consult_is_read_only_and_closes_connections(tmp_path):
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="readonly-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-1", SESSION_ID), ("msg-2", SESSION_ID)],
        name="readonly-store.sqlite",
    )
    snapshot = _census_dir_snapshot(tmp_path)
    real_connect = sqlite3.connect
    recorded = []
    opened = []

    def recording_connect(target, *args, **kwargs):
        recorded.append((target, kwargs))
        conn = real_connect(target, *args, **kwargs)
        opened.append(conn)
        return conn

    with mock.patch.object(mfo.sqlite3, "connect",
                           side_effect=recording_connect):
        result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                       session_db=str(store))
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-contradiction"
    targets = [uri for uri, _ in recorded]
    assert any(str(ledger) in target for target in targets)
    assert any(str(store) in target for target in targets)
    for uri, kwargs in recorded:
        assert uri.startswith("file:")
        assert "mode=ro" in uri
        assert kwargs.get("uri") is True
    assert opened
    for conn in opened:
        # every connection closed on every path
        with pytest.raises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")
    # no write to either store and no journal or wal sidecar appeared
    assert _census_dir_snapshot(tmp_path) == snapshot


def test_session_store_fixture_schema_carries_session_id_index(tmp_path):
    # r1 finding F4 pin: the live store's message table carries a
    # session_id-led covering index (tracked witness: the probed-facts
    # clause of the amendment sentence in
    # docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md,
    # read-only probe 2026-11-21), so the consult's per-row COUNT is an
    # index SEARCH there, never a scan of the multi-GB table; the fixture
    # carries the equivalent index so a fixture schema drift cannot hide
    # that hazard class
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="fixture-index-parity-store.sqlite",
    )
    conn = sqlite3.connect(str(store))
    try:
        session_id_led = {}
        for row in conn.execute("PRAGMA index_list(message)").fetchall():
            name = row[1]
            columns = [info[2] for info in
                       conn.execute("PRAGMA index_info(%s)" % name).fetchall()]
            if columns and columns[0] == "session_id":
                session_id_led[name] = columns
        assert session_id_led.get("message_session_sequence_idx") == \
            ["session_id", "sequence", "time_created", "id"], session_id_led
        # metadata-only compile: the placeholder matches no fixture row
        plan = conn.execute(
            "EXPLAIN QUERY PLAN"
            " SELECT COUNT(*) FROM message WHERE session_id = ?",
            ("fixture-parity-probe-no-row",)).fetchall()
        detail = " ".join(str(cell) for row in plan for cell in row)
        assert "SEARCH" in detail and "COVERING INDEX" in detail, detail
    finally:
        conn.close()


def test_session_store_consult_survives_uri_metachar_path(tmp_path):
    # r1 finding F5 witness: a store path containing a raw '?' must keep
    # mode=ro intact; an unencoded '?' would split the URI so the consult
    # opened a handle against a wrong path (pre-hardening, the split URI
    # names a nonexistent store). A corroborating store at such a path
    # still reads terminal through the map, proving the encoded URI
    # reached the real file.
    weird_dir = tmp_path / "metachar?dir"
    weird_dir.mkdir()
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="metachar-ledger.sqlite",
    )
    store = build_session_db(
        weird_dir,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="metachar?store.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(store))
    assert result["status"] == "terminal"
    assert result["reason"] == "ok"
    assert result["outcome"] == "failed"
    assert result["session_id"] == SESSION_ID


def test_session_store_consult_membership_guard_demotes_unmapped_outcome(
        tmp_path):
    # r2 finding F16 pin at the helper surface: the map-membership guard
    # inside consult_session_store requires the ledger outcome to be a
    # SESSION_OUTCOME_CORROBORATION member before any corroboration
    # equality runs; an unmapped ledger outcome ("running") beside a NULL
    # store last_outcome must demote with session-store-contradiction,
    # never fall into a None == None equality and read as corroboration
    # (the consult returns None, not a payload, on corroboration)
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "running", SESSION_ID, RUN_END_MS)],
        name="membership-guard-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, None)],
        messages=[("msg-1", SESSION_ID)],
        name="membership-guard-store.sqlite",
    )
    result = mfo.consult_session_store(ledger, store, SESSION_ID, "running")
    assert result is not None  # a demotion payload, never corroboration
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-contradiction"
    assert result["observed_outcome"] == "running"
    assert result["store_last_outcome"] is None
    assert result["message_count"] == 1
    assert result["session_id"] == SESSION_ID


# ---------------------------------------------------------------------------
# Session-store census and record-outcome integration (same plan, Task 2):
# the census member set rides the same per-member cross-check as the read
# path (the census's own unknown arms keep precedence, so an aged-out,
# ambiguous, or nonterminal member reports no consult result), and the
# record path refuses every demoted consult shape with the scheduler
# state's notes[] array byte-identical. Every census consult cell passes an
# explicit session-store fixture path.
# ---------------------------------------------------------------------------


def test_census_consult_demotes_contradicted_member_to_unknown(tmp_path):
    # the census contradiction witness: a member whose ledger terminal
    # contradicts its session row is listed class unknown with the named
    # reason and excluded from eligible_count, while a dispatch-terminal
    # peer (whose payload never ran, so no consult) stays eligible
    ledger = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                    attempts=0, error=""),
            run_row(AUTO_ID_OTHER, LATE_FIRE_MS, None, None,
                    LATE_FIRE_MS + 60_000,
                    dispatch_status="failed_to_dispatch", attempts=4,
                    error=RAW_DISPATCH_ERROR),
        ],
        automations=[(AUTO_ID, "the maintenance turn"),
                     (AUTO_ID_OTHER, "the dispatch-terminal turn")],
        name="census-contradiction-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-1", SESSION_ID), ("msg-2", SESSION_ID)],
        name="census-contradiction-store.sqlite",
    )
    verdict = mfo.census_members(ledger, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 session_db=str(store))
    assert verdict["status"] == "ok"
    members = {(m["automation_id"], m["scheduled_at"]): m
               for m in verdict["members"]}
    contradicted = members[(AUTO_ID, FIRE_MS)]
    assert contradicted["class"] == "unknown"
    assert contradicted["unknown_reason"] == "session-store-contradiction"
    assert contradicted["eligible"] is False
    assert contradicted["outcome"] == "failed"  # the ledger value stays reported
    dispatch_member = members[(AUTO_ID_OTHER, LATE_FIRE_MS)]
    assert dispatch_member["class"] == "eligible"
    assert dispatch_member["unknown_reason"] is None
    assert verdict["eligible_count"] == 1  # excludes the contradicted member


def test_census_consult_corroboration_keeps_member_eligible(tmp_path):
    # the census corroboration witness: a ledger failed corroborated by the
    # store's error token keeps today's eligible class unchanged
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        automations=[(AUTO_ID, "the maintenance turn")],
        name="census-corroboration-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)],
        name="census-corroboration-store.sqlite",
    )
    verdict = mfo.census_members(ledger, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 session_db=str(store))
    assert verdict["status"] == "ok"
    member = verdict["members"][0]
    assert member["class"] == "eligible"
    assert member["eligible"] is True
    assert member["unknown_reason"] is None
    assert member["outcome"] == "failed"
    assert verdict["eligible_count"] == 1


def test_record_outcome_refuses_every_demoted_consult_shape(tmp_path):
    # the record-outcome no-write witness: every demoted shape the Task 1
    # witnesses permit (contradiction, unavailable, missing-session,
    # reuse-ambiguous) carries no top-level outcome field, so the existing
    # non-terminal guard refuses the write and the scheduler state's
    # notes[] array stays byte-identical
    ledger = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                    attempts=0, error=""),
            run_row(AUTO_ID_OTHER, LATE_FIRE_MS, "failed", None,
                    LATE_FIRE_MS + 60_000),
            run_row("automation-reuse-a", REUSE_FIRE_MS, "failed",
                    "sess-reuse", REUSE_FIRE_MS + 60_000,
                    run_id="automation-reuse-a"),
            run_row("automation-reuse-b", REUSE2_FIRE_MS, "succeeded",
                    "sess-reuse", REUSE2_FIRE_MS + 60_000,
                    run_id="automation-reuse-b"),
        ],
        name="demoted-record-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed"), ("sess-reuse", "error")],
        messages=[("msg-1", SESSION_ID), ("msg-2", "sess-reuse")],
        name="demoted-record-store.sqlite",
    )
    absent_store = tmp_path / "absent-demoted-record-store.sqlite"
    state_path = write_state(tmp_path, notes=[{"at": "t0", "note": "keep me"}])
    before_state = state_path.read_bytes()
    expected = [
        (AUTO_ID, FIRE_MS, str(store), "session-store-contradiction"),
        (AUTO_ID, FIRE_MS, str(absent_store), "session-store-unavailable"),
        (AUTO_ID_OTHER, LATE_FIRE_MS, str(store),
         "session-store-missing-session"),
        ("automation-reuse-a", REUSE_FIRE_MS, str(store),
         "session-store-reuse-ambiguous"),
    ]
    for automation_id, scheduled_at, session_db, reason in expected:
        result = mfo.read_fire_outcome(ledger, automation_id, scheduled_at,
                                       WORKSPACE, session_db=session_db)
        assert result["status"] == "unknown", (automation_id, result)
        assert result["reason"] == reason, (automation_id, result)
        # the demoted payload carries no top-level outcome field, so the
        # existing non-terminal guard refuses the write
        assert "outcome" not in result, (automation_id, result)
        recorded = mfo.record_outcome_note(state_path, result, NOW_ISO)
        assert recorded["status"] == "unknown", (automation_id, recorded)
        assert recorded["reason"] == "non-terminal-outcome-no-write", \
            (automation_id, recorded)
    assert state_path.read_bytes() == before_state  # notes[] byte-identical
    assert json.loads(state_path.read_text(encoding="utf-8"))["notes"] == \
        [{"at": "t0", "note": "keep me"}]


def test_rederive_routes_contradicted_row_through_unknown_no_append(tmp_path):
    # r1 finding F9 witness: the survey-arm re-derivation sentence (a
    # cross-check-demoted terminal row routes through the unknown-no-write
    # path, its recorded note not re-confirmed) pinned over a contradicting
    # store: the demoted row reports the named reason and appends no
    # correction
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS,
                      attempts=0, error="")],
        name="rederive-contradiction-ledger.sqlite",
    )
    store = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed")],
        messages=[("msg-1", SESSION_ID)],
        name="rederive-contradiction-store.sqlite",
    )
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)],
                             name="rederive-contradiction-MEMORY.md")
    before = index_path.read_bytes()
    report = mfo.rederive_missing_corrections(
        ledger, index_path, WORKSPACE, session_db=str(store))
    assert len(report) == 1
    entry = report[0]
    assert entry["automation_id"] == AUTO_ID
    assert entry["scheduled_at"] == FIRE_MS
    assert entry["status"] == "unknown"
    assert entry["reason"] == "session-store-contradiction"
    assert index_path.read_bytes() == before  # no correction appended
    assert not any(line.startswith(mfo.CORRECTION_PREFIX)
                   for line in
                   index_path.read_text(encoding="utf-8").splitlines())


# ---------------------------------------------------------------------------
# Path resolution and CLI entry points
# ---------------------------------------------------------------------------


def test_resolver_precedence(tmp_path, monkeypatch):
    explicit = tmp_path / "explicit.sqlite"
    env_base = tmp_path / "envbase"
    home = tmp_path / "home"
    monkeypatch.setenv("ZCODE_DATA_BASE_DIR", str(env_base))
    assert mfo.resolve_db_path(explicit=explicit) == explicit
    assert mfo.resolve_db_path(env=str(env_base)) == env_base / "v2" / "tasks-index.sqlite"
    monkeypatch.delenv("ZCODE_DATA_BASE_DIR", raising=False)
    assert mfo.resolve_db_path(home=home) is None


def test_resolver_defaults_never_probe_live_paths(tmp_path, monkeypatch):
    # with no explicit or env selection, no resolution infers a store, so
    # no default can reach the live store; stores are read only when named
    monkeypatch.delenv("ZCODE_DATA_BASE_DIR", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert mfo.resolve_db_path() is None
    assert mfo.resolve_session_db_path() is None


def test_zcode_defaults_are_runtime_selected_and_env_distinct(tmp_path):
    # the ZCode adapter's defaults: the env override wins over the home
    # path, and the home path is the only default when no override is set
    home = tmp_path / "home"
    env_base = tmp_path / "envbase"
    ledger, session = mfo.zcode_default_paths(home=home, env="")
    assert ledger == home / ".zcode" / "v2" / "tasks-index.sqlite"
    assert session == home / ".zcode" / "cli" / "db" / "db.sqlite"
    env_ledger, env_session = mfo.zcode_default_paths(home=home, env=str(env_base))
    assert env_ledger == env_base / "v2" / "tasks-index.sqlite"
    assert env_ledger != ledger
    assert env_session == session


def test_shared_resolver_ignores_environment_without_adapter(tmp_path, monkeypatch):
    # a shared invocation reads no ZCode locator from the environment
    monkeypatch.setenv("ZCODE_DATA_BASE_DIR", str(tmp_path / "envbase"))
    assert mfo.resolve_db_path() is None


def test_cli_record_and_append(tmp_path, failed_db, capsys):
    session_db = corroborating_store(tmp_path)
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc = mfo.main([
        "record-outcome", "--db", str(failed_db), "--workspace-key", WORKSPACE,
        "--session-db", str(session_db),
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--state", str(state_path), "--at", NOW_ISO,
    ])
    assert rc == 0
    rc = mfo.main([
        "append-correction", "--db", str(failed_db), "--workspace-key", WORKSPACE,
        "--session-db", str(session_db),
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--index", str(index_path),
    ])
    assert rc == 0
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["notes"]) == 1
    corrections = [l for l in index_path.read_text(encoding="utf-8").splitlines()
                   if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corrections) == 1


def test_cli_unknown_reports_failure_without_write(tmp_path, capsys):
    state_path = write_state(tmp_path)
    absent_db = tmp_path / "absent.sqlite"
    rc = mfo.main([
        "record-outcome", "--db", str(absent_db), "--workspace-key", WORKSPACE,
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--state", str(state_path), "--at", NOW_ISO,
    ])
    assert rc == 1
    assert json.loads(state_path.read_text(encoding="utf-8"))["notes"] == []


def test_cli_read_outcome_and_overlaps(tmp_path, failed_db, capsys):
    session_db = corroborating_store(tmp_path)
    rc = mfo.main([
        "read-outcome", "--db", str(failed_db), "--workspace-key", WORKSPACE,
        "--session-db", str(session_db),
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
    ])
    assert rc == 0
    assert '"status": "terminal"' in capsys.readouterr().out
    db_with_overlap = overlap_db(tmp_path)
    rc = mfo.main([
        "overlaps", "--db", str(db_with_overlap), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS - 1000),
    ])
    assert rc == 0
    assert '"mandate_match": true' in capsys.readouterr().out


def _run_record_child_outcome_cli(tmp_path, state_path, selector, expected,
                                  update, now_ms):
    import subprocess

    fixture_home = tmp_path / "record-child-outcome-home"
    fixture_home.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["HOME"] = str(fixture_home)
    env.pop("ZCODE_DATA_BASE_DIR", None)
    return subprocess.run(
        [sys.executable, str(Path(mfo.__file__)), "record-child-outcome",
         "--state", str(state_path),
         "--selector-json", json.dumps(selector, sort_keys=True),
         "--expected-json", json.dumps(expected, sort_keys=True),
         "--update-json", json.dumps(update, sort_keys=True),
         "--now-ms", str(now_ms)],
        cwd=str(Path(__file__).resolve().parents[1]), env=env,
        capture_output=True, text=True, timeout=120, check=False)


@pytest.mark.parametrize(
    "now_ms,event_ms,expected_ms",
    [(FIRE_MS + 30_000, FIRE_MS + 60_000, FIRE_MS + 60_000),
     (FIRE_MS + 90_000, FIRE_MS + 60_000, FIRE_MS + 90_000)])
def test_record_child_outcome_cli_updates_exact_row_and_stamps_later_time(
        tmp_path, now_ms, event_ms, expected_ms):
    exact = child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                      created_at=NOW_ISO, outcome="pending",
                      progress_mark="p1")
    near_matches = [
        child_row(TARGET_B, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                  created_at=NOW_ISO, outcome="pending", progress_mark="p1"),
        child_row(TARGET_A, automation_id="automation-near", fire_at=FIRE_ISO,
                  created_at=NOW_ISO, outcome="pending", progress_mark="p1"),
        child_row(TARGET_A, automation_id=AUTO_ID, fire_at=NOW_ISO,
                  created_at=NOW_ISO, outcome="pending", progress_mark="p1"),
        child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                  created_at=FIRE_ISO, outcome="pending", progress_mark="p1"),
    ]
    state_path = sched_state(tmp_path, children=[exact] + near_matches,
                             name="record-child-outcome.json")
    selector = {key: exact[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {key: exact[key] for key in
                ("outcome", "outcome_checked_at", "progress_mark")}
    update = {"outcome": "failed", "outcome_reason": "gate-refusal",
              "task_index_terminal_ms": event_ms}

    result = _run_record_child_outcome_cli(
        tmp_path, state_path, selector, expected, update, now_ms)

    assert result.returncode == 0, result.stderr + result.stdout
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["children"][0]["outcome"] == "failed"
    assert state["children"][0]["outcome_reason"] == "gate-refusal"
    assert state["children"][0]["outcome_checked_at"] == \
        mfo.iso_from_epoch_ms(expected_ms)
    assert state["children"][0]["progress_mark"] == "p1"
    assert state["children"][1:] == near_matches


def test_record_child_outcome_cli_stale_expected_values_do_not_write(tmp_path):
    entry = child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                      created_at=NOW_ISO, outcome="pending")
    state_path = sched_state(tmp_path, children=[entry],
                             name="record-child-outcome-stale.json")
    selector = {key: entry[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {"outcome": "failed", "outcome_checked_at": None,
                "progress_mark": None}
    before = state_path.read_bytes()

    result = _run_record_child_outcome_cli(
        tmp_path, state_path, selector, expected,
        {"outcome": "failed", "outcome_reason": "stale"}, FIRE_MS)

    assert result.returncode != 0
    assert "stale" in (result.stdout + result.stderr).lower()
    assert state_path.read_bytes() == before


def test_preterminal_refusal_stays_unstamped_during_task_index_outage(
        tmp_path, monkeypatch):
    refusal = child_row(TARGET_A, automation_id=AUTO_ID, fire_at=None,
                        created_at=NOW_ISO, outcome="pending")
    live = [child_row("outage-live-%d" % index, outcome="pending")
            for index in range(20)]
    state_path = sched_state(tmp_path, children=live + [refusal],
                             name="preterminal-refusal.json")
    absent_db = tmp_path / "absent-task-index.sqlite"
    monkeypatch.setattr(mfo, "resolve_db_path",
                        lambda *_a, **_k: absent_db)
    assert mfo.resolve_db_path() == absent_db
    selector = {key: refusal[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {"outcome": "pending", "outcome_checked_at": None,
                "progress_mark": None}
    refused = _run_record_child_outcome_cli(
        tmp_path, state_path, selector, expected,
        {"outcome": "failed", "outcome_reason": "gate-refusal"},
        FIRE_MS + 36 * 60 * 60 * 1000)
    assert refused.returncode == 0, refused.stderr + refused.stdout
    state = json.loads(state_path.read_text(encoding="utf-8"))
    refusal_row = next(row for row in state["children"]
                       if row["target"] == TARGET_A)
    assert refusal_row["outcome"] == "failed"
    assert refusal_row["outcome_checked_at"] is None

    later = mfo.append_child_row(
        state_path, child_row(TARGET_B, outcome="failed"),
        now_ms=FIRE_MS + 60 * 60 * 60 * 1000)

    assert later["status"] == "appended", later
    after = json.loads(state_path.read_text(encoding="utf-8"))
    assert any(row["target"] == TARGET_A for row in after["children"])


@pytest.mark.parametrize("event", ["nonterminal", "malformed"])
def test_unstamped_scheduled_failure_is_retained_when_event_is_unknown(
        tmp_path, monkeypatch, event):
    status = "dispatched" if event == "nonterminal" else "failed_to_dispatch"
    attempts = 1 if event == "nonterminal" else "not-an-int"
    db_path = build_db(
        tmp_path, runs=[tuple(run_row(
            AUTO_ID, FIRE_MS, "running", SESSION_ID, RUN_END_MS,
            dispatch_status=status, attempts=attempts))],
        name="unknown-terminal-event.sqlite")
    row = child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                    outcome="failed", outcome_checked_at=None)
    state_path = sched_state(tmp_path, children=[row],
                             name="unknown-terminal-event.json")
    monkeypatch.setattr(mfo, "resolve_db_path", lambda *_a, **_k: db_path)
    assert mfo.resolve_db_path() == db_path

    result = mfo.append_child_row(state_path,
                                  child_row(TARGET_B, outcome="failed"),
                                  now_ms=BEYOND_SLOT_MS)
    assert result["status"] == "appended", result
    retained = json.loads(state_path.read_text(encoding="utf-8"))["children"]
    assert any(item["target"] == TARGET_A and
               item["outcome_checked_at"] is None for item in retained)


@pytest.mark.parametrize("duplicate,reason", [(False, "missing"),
                                               (True, "ambiguous")])
def test_record_child_outcome_cli_missing_or_ambiguous_selector_no_write(
        tmp_path, duplicate, reason):
    entry = child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                      created_at=NOW_ISO, outcome="pending")
    rows = [entry, dict(entry)] if duplicate else []
    state_path = sched_state(tmp_path, children=rows,
                             name="record-child-outcome-select.json")
    selector = {key: entry[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {"outcome": "pending", "outcome_checked_at": None,
                "progress_mark": None}
    before = state_path.read_bytes()

    result = _run_record_child_outcome_cli(
        tmp_path, state_path, selector, expected,
        {"outcome": "failed", "outcome_reason": "test"}, FIRE_MS)

    assert result.returncode != 0
    assert reason in (result.stdout + result.stderr).lower()
    assert state_path.read_bytes() == before


def test_template_unblock_refusal_recovery_stays_with_original_work_item():
    template = (Path(__file__).resolve().parents[1] /
                "agents/skills/maintenance/template-unblock.md")
    text = template.read_text(encoding="utf-8").lower()
    start = text.index("gate-refusal deferral:")
    section = text[start:]
    next_heading = re.search(r"\n[a-z][a-z -]+:", section[1:])
    if next_heading is not None:
        section = section[:next_heading.start() + 1]

    required_order = ["self-heal", "gate retry", "write refusal outcome",
                      "potential blocker", "unchanged `refused_tip`",
                      "no helper", "changed tip", "fresh attempt"]
    positions = [section.find(term) for term in required_order]
    assert all(position >= 0 for position in positions), section
    assert positions == sorted(positions), section

    # Bind the named source-contract scenarios to the corresponding policy clauses.
    scenarios = {
        "fixable": ["safely fix an in-scope cause", "perform one gate retry",
                    "if it passes, continue"],
        "unchanged_refusal": ["if it remains refused", "write refusal outcome",
                               "potential blocker on the original plan/dependency",
                               "unchanged `refused_tip`", "no helper"],
        "changed_tip": ["changed tip resets", "one fresh attempt"],
        "safety_or_ownership": ["genuine safety or ownership conundrum",
                                "remains held", "existing ownership gates"],
    }
    for scenario, ordered_terms in scenarios.items():
        found = [section.find(term) for term in ordered_terms]
        assert all(position >= 0 for position in found), (scenario, section)
        assert found == sorted(found), (scenario, section)
    assert "outcome_checked_at` unset" in section
    survey = (Path(__file__).resolve().parents[1] /
              "agents/skills/maintenance/survey-arms.md")
    survey_text = survey.read_text(encoding="utf-8").lower()
    survey_section = next(
        line for line in survey_text.splitlines()
        if line.startswith("- parked-dependency liveness arm:"))
    selection_scenarios = [
        "refusal-cycle bound takes precedence over same-tip potential-blocker classification",
        "refusal_count` reaches 3",
        "needing human disposition",
        "refused_tip` equals the freshly resolved tip",
        "refusal_count` is at least 1 and less than 3",
        "classified as a potential blocker, not actionable",
        "suppresses redispatch",
        "a changed tip resets the count and permits one fresh attempt",
        "deferred_until",
    ]
    selection_positions = [survey_section.find(term)
                           for term in selection_scenarios]
    assert all(position >= 0 for position in selection_positions), survey_section
    assert selection_positions == sorted(selection_positions), survey_section


def test_task_index_outage_keeps_refusal_blocked_and_uses_in_session_fallback():
    primitives = (Path(__file__).resolve().parents[1] /
                  "agents/skills/maintenance/zcode-scheduling-primitives.md")
    text = primitives.read_text(encoding="utf-8").lower()
    start = text.index("task-index outage refusal:")
    section = text[start:]
    next_heading = re.search(r"\n[a-z][a-z -]+:", section[1:])
    if next_heading is not None:
        section = section[:next_heading.start() + 1]

    required_order = ["self-heal", "one task-index read retry",
                      "potential blocker", "no additional scheduled child",
                      "in-session execution fallback", "resume normal dispatch",
                      "five-hour successor"]
    positions = [section.find(term) for term in required_order]
    assert all(position >= 0 for position in positions), text
    assert positions == sorted(positions), text

    # This source contract covers a sustained outage with distinct dependencies
    # while normal scheduled-child primitives exist, then recovery after Step 1
    # can read the terminal event.
    outage_scenario = [
        "sustained outage with several distinct dependencies",
        "ordinary child dispatch primitives available",
        "one reader diagnosis and one retry",
        "not one helper or retry per dependency",
        "no additional scheduled child",
        "continue only eligible work through the existing in-session execution fallback",
        "subject to its quota, lane, ownership, fleet-cap, and worktree guards",
        "resume normal dispatch only after it reads the refusal's terminal task-index event",
        "five-hour successor quota-pause path",
    ]
    found = [section.find(term) for term in outage_scenario]
    assert all(position >= 0 for position in found), section
    assert found == sorted(found), section


# ---------------------------------------------------------------------------
# Census enumeration (post-fire verification arm; plan
# docs/history/plans/2026-11-14-post-fire-verification-arm-zero-executions.md
# Task 1): runs-driven member enumeration, exclusions, the unknown class,
# the unwired signal, read-only safety, and error containment. Warning-only:
# every classified verdict exits 0 and the census writes nothing.
# ---------------------------------------------------------------------------


def test_census_enumerates_terminal_one_shot_members(tmp_path):
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, "succeeded", SESSION_ID, RUN_END_MS),
            run_row(AUTO_ID_OTHER, LATE_FIRE_MS, "failed", "sess-peer",
                    LATE_FIRE_MS + 60_000),
        ],
        automations=[(AUTO_ID, "prompt one"), (AUTO_ID_OTHER, "prompt two")],
        name="census-enumerate.sqlite",
    )
    # both members' sessions corroborate through the corroboration map
    session_db = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed"), ("sess-peer", "error")],
        messages=[("msg-1", SESSION_ID), ("msg-2", "sess-peer")],
        name="census-enumerate-store.sqlite",
    )
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 session_db=str(session_db))
    assert verdict["status"] == "ok"
    assert verdict["eligible_count"] == 2
    members = {(m["automation_id"], m["scheduled_at"]): m
               for m in verdict["members"]}
    assert len(members) == 2
    first = members[(AUTO_ID, FIRE_MS)]
    assert first["outcome"] == "succeeded"
    assert first["session_id"] == SESSION_ID
    assert first["recurring"] == 0
    assert first["record_present"] is True
    assert first["eligible"] is True
    assert first["class"] == "eligible"
    second = members[(AUTO_ID_OTHER, LATE_FIRE_MS)]
    assert second["outcome"] == "failed"
    assert second["session_id"] == "sess-peer"
    assert second["eligible"] is True


def test_census_excludes_recurring_record_members(tmp_path):
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID_RECURRING, FIRE_MS, "succeeded", SESSION_ID,
                      RUN_END_MS)],
        automations=[(AUTO_ID_RECURRING, "nightly prompt", 1)],
        name="census-recurring.sqlite",
    )
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000)
    assert verdict["status"] == "ok"
    # a recurring record never becomes a member at all
    assert verdict["members"] == []
    assert verdict["eligible_count"] == 0
    assert verdict["unwired"] == mfo.UNKNOWN


def test_census_excludes_not_yet_fired_one_shot(tmp_path):
    # a one-shot record armed for a future slot has no run row yet, so the
    # runs-driven enumeration lists no member for it
    db_path = build_db(tmp_path, runs=[],
                       automations=[(AUTO_ID, "future one-shot")],
                       name="census-future.sqlite")
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=0)
    assert verdict["status"] == "ok"
    assert verdict["members"] == []
    assert verdict["unwired"] == mfo.UNKNOWN


def test_census_lists_nonterminal_members_in_unknown_class(tmp_path):
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, "running", SESSION_ID, RUN_END_MS),
            run_row(AUTO_ID_OTHER, LATE_FIRE_MS, "", "sess-peer",
                    LATE_FIRE_MS + 60_000),
        ],
        automations=[(AUTO_ID, "prompt one"), (AUTO_ID_OTHER, "prompt two")],
        name="census-nonterminal.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path, index_path=index_path)
    assert verdict["status"] == "ok"
    assert len(verdict["members"]) == 2
    for member in verdict["members"]:
        assert member["class"] == "unknown"
        assert member["unknown_reason"] == "nonterminal"
        assert member["eligible"] is False
        assert member["note_state"] == "absent"
        assert member["correction_state"] == "absent"
    assert verdict["eligible_count"] == 0
    assert verdict["unwired"] == mfo.UNKNOWN
    # no note or correction write: the census only reads
    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index


def test_census_aged_out_record_lists_unknown_and_processes_like_terminal(tmp_path):
    # the automation record aged out of the automations table while the
    # terminal run row is still retained
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        automations=[],
        name="census-aged-out.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path, index_path=index_path)
    assert verdict["status"] == "ok"
    assert len(verdict["members"]) == 1
    member = verdict["members"][0]
    assert member["automation_id"] == AUTO_ID
    assert member["scheduled_at"] == FIRE_MS
    assert member["outcome"] == "failed"
    assert member["record_present"] is False
    assert member["recurring"] == mfo.UNKNOWN  # record-derived field unknown
    assert member["eligible"] is False  # never counts eligible
    assert member["class"] == "unknown"
    assert member["unknown_reason"] == "aged-out"
    assert verdict["eligible_count"] == 0
    # a member set holding only aged-out records is never unwired true/false
    assert verdict["unwired"] == mfo.UNKNOWN
    # the arm's existing writes process it like a terminal member: the
    # writes read only the retained run rows
    session_db = corroborating_store(tmp_path)
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    assert result["status"] == "terminal"
    assert mfo.record_outcome_note(state_path, result, NOW_ISO)["status"] == "recorded"
    assert mfo.append_correction(index_path, result)["status"] == "appended"


def test_census_empty_member_set_reports_unwired_unknown(tmp_path):
    # only a recurring carrier fired: the passed-fire one-shot set is empty
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID_RECURRING, FIRE_MS, "succeeded", SESSION_ID,
                      RUN_END_MS)],
        automations=[(AUTO_ID_RECURRING, "nightly prompt", 1)],
        name="census-empty-recurring.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [])
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path, index_path=index_path)
    assert verdict["members"] == []
    assert verdict["unwired"] == mfo.UNKNOWN  # never true or false
    # an entirely empty ledger is the same no-member case
    empty_db = build_db(tmp_path, runs=[], automations=[],
                        name="census-empty-ledger.sqlite")
    verdict = mfo.census_members(empty_db, WORKSPACE, since_ms=0,
                                 state_path=state_path, index_path=index_path)
    assert verdict["members"] == []
    assert verdict["unwired"] == mfo.UNKNOWN


def test_census_window_bounding_excludes_out_of_window_runs(tmp_path):
    hour = 60 * 60 * 1000
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, CENSUS_NOW_MS - 25 * hour, "succeeded",
                    SESSION_ID, CENSUS_NOW_MS - 25 * hour + 60_000),
            run_row(AUTO_ID_OTHER, CENSUS_NOW_MS - 23 * hour, "succeeded",
                    "sess-peer", CENSUS_NOW_MS - 23 * hour + 60_000),
            run_row("automation-future", CENSUS_NOW_MS + hour, "succeeded",
                    "sess-future", CENSUS_NOW_MS + hour + 60_000),
        ],
        automations=[(AUTO_ID, "older than window"),
                     (AUTO_ID_OTHER, "inside window"),
                     ("automation-future", "not yet fired")],
        name="census-window.sqlite",
    )
    # the in-window member's session corroborates through the map, so it
    # stays eligible; the out-of-window slots never enumerate or consult
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded",
                                     session_id="sess-peer",
                                     name="census-window-store.sqlite")
    verdict = mfo.census_members(
        db_path, WORKSPACE,
        since_ms=CENSUS_NOW_MS - mfo.DEFAULT_WINDOW_MS, now_ms=CENSUS_NOW_MS,
        session_db=str(session_db))
    assert verdict["status"] == "ok"
    # only the run inside the window is a member: older-than-lookback and
    # not-yet-fired slots are both outside the window
    assert [(m["automation_id"], m["scheduled_at"])
            for m in verdict["members"]] == \
        [(AUTO_ID_OTHER, CENSUS_NOW_MS - 23 * hour)]


def test_census_window_defaults_to_24h_and_since_ms_overrides(tmp_path):
    hour = 60 * 60 * 1000
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, CENSUS_NOW_MS - 25 * hour, "succeeded",
                    SESSION_ID, CENSUS_NOW_MS - 25 * hour + 60_000),
            run_row(AUTO_ID_OTHER, CENSUS_NOW_MS - 23 * hour, "succeeded",
                    "sess-peer", CENSUS_NOW_MS - 23 * hour + 60_000),
        ],
        automations=[(AUTO_ID, "older"), (AUTO_ID_OTHER, "newer")],
        name="census-default-window.sqlite",
    )
    # both members' sessions corroborate through the corroboration map
    session_db = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed"), ("sess-peer", "completed")],
        messages=[("msg-1", SESSION_ID), ("msg-2", "sess-peer")],
        name="census-default-window-store.sqlite",
    )
    default_verdict = mfo.census_members(db_path, WORKSPACE,
                                         now_ms=CENSUS_NOW_MS,
                                         session_db=str(session_db))
    assert default_verdict["since_ms"] == CENSUS_NOW_MS - mfo.DEFAULT_WINDOW_MS
    assert [m["automation_id"] for m in default_verdict["members"]] == \
        [AUTO_ID_OTHER]
    override_verdict = mfo.census_members(db_path, WORKSPACE,
                                          since_ms=CENSUS_NOW_MS - 26 * hour,
                                          now_ms=CENSUS_NOW_MS,
                                          session_db=str(session_db))
    assert {m["automation_id"] for m in override_verdict["members"]} == \
        {AUTO_ID, AUTO_ID_OTHER}


def test_census_cli_window_default_and_since_ms_override(tmp_path, capsys):
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "succeeded", SESSION_ID, RUN_END_MS)],
        automations=[(AUTO_ID, "the maintenance turn")],
        name="census-cli-window.sqlite",
    )
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    rc = mfo.main(["census", "--db", str(db_path),
                   "--workspace-key", WORKSPACE])
    assert rc == 0
    verdict = json.loads(capsys.readouterr().out)
    # the fixture fire is far older than the default 24h lookback
    assert verdict["members"] == []
    rc = mfo.main(["census", "--db", str(db_path), "--workspace-key", WORKSPACE,
                   "--since-ms", str(FIRE_MS - 1000),
                   "--session-db", str(session_db)])
    assert rc == 0
    verdict = json.loads(capsys.readouterr().out)
    assert len(verdict["members"]) == 1
    assert verdict["eligible_count"] == 1


def _census_eligible_db(tmp_path, name):
    return build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "succeeded", SESSION_ID, RUN_END_MS)],
        automations=[(AUTO_ID, "the maintenance turn")],
        name=name,
    )


def test_census_unwired_true_when_no_traces_exist(tmp_path):
    db_path = _census_eligible_db(tmp_path, "census-unwired-true.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    state_path = write_state(tmp_path)  # readable, zero outcome notes
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])  # zero corrections
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path, index_path=index_path,
                                 session_db=str(session_db))
    assert verdict["eligible_count"] == 1
    assert verdict["unwired"] is True
    assert verdict["unwired_reason"] == "no-traces"
    member = verdict["members"][0]
    assert member["note_state"] == "absent"
    assert member["correction_state"] == "absent"


def test_census_unwired_false_when_note_trace_exists(tmp_path):
    db_path = _census_eligible_db(tmp_path, "census-unwired-note.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    state_path = write_state(
        tmp_path, notes=[{"at": NOW_ISO, "note": mfo.outcome_note_text(result)}])
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path, index_path=index_path,
                                 session_db=str(session_db))
    assert verdict["unwired"] is False
    assert verdict["unwired_reason"] == "traces-present"
    assert verdict["members"][0]["note_state"] == "present"


def test_census_unwired_false_when_correction_trace_exists(tmp_path):
    db_path = _census_eligible_db(tmp_path, "census-unwired-correction.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID),
                                        mfo.correction_line_text(result)])
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path, index_path=index_path,
                                 session_db=str(session_db))
    assert verdict["unwired"] is False
    assert verdict["unwired_reason"] == "traces-present"
    assert verdict["members"][0]["correction_state"] == "present"
    assert verdict["members"][0]["note_state"] == "absent"


def test_census_unwired_unknown_when_trace_surface_unsupplied(tmp_path):
    db_path = _census_eligible_db(tmp_path, "census-unwired-unsupplied.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    # neither surface supplied
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 session_db=str(session_db))
    assert verdict["unwired"] == mfo.UNKNOWN
    assert verdict["unwired_reason"] == "trace-surface-unsupplied"
    # state supplied and readable, index unsupplied
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=state_path,
                                 session_db=str(session_db))
    assert verdict["unwired"] == mfo.UNKNOWN
    assert verdict["members"][0]["note_state"] == "absent"
    assert verdict["members"][0]["correction_state"] == mfo.UNKNOWN
    # index supplied and readable, state unsupplied
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 index_path=index_path,
                                 session_db=str(session_db))
    assert verdict["unwired"] == mfo.UNKNOWN
    assert verdict["members"][0]["note_state"] == mfo.UNKNOWN
    assert verdict["members"][0]["correction_state"] == "absent"
    # a readable surface's traces never produce unwired false while the
    # other surface is unsupplied
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    index_with_trace = write_index(
        tmp_path, [armed_line(AUTO_ID), mfo.correction_line_text(result)],
        name="MEMORY-with-trace.md")
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 index_path=index_with_trace,
                                 session_db=str(session_db))
    assert verdict["unwired"] == mfo.UNKNOWN
    assert verdict["unwired"] is not False


def _census_dir_snapshot(root):
    snapshot = {}
    for path in sorted(root.rglob("*")):
        key = str(path.relative_to(root))
        if path.is_dir():
            snapshot[key + "/"] = b""
        else:
            snapshot[key] = path.read_bytes()
    return snapshot


def test_census_connect_is_read_only_and_writes_nothing(tmp_path):
    db_path = _census_eligible_db(tmp_path, "census-readonly.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    snapshot = _census_dir_snapshot(tmp_path)
    real_connect = sqlite3.connect
    recorded = []

    def recording_connect(*args, **kwargs):
        recorded.append((args[0], kwargs))
        return real_connect(*args, **kwargs)

    with mock.patch.object(mfo.sqlite3, "connect",
                           side_effect=recording_connect):
        verdict = mfo.census_members(db_path, WORKSPACE,
                                     since_ms=FIRE_MS - 1000,
                                     state_path=state_path,
                                     index_path=index_path,
                                     session_db=str(session_db))
    assert verdict["status"] == "ok"
    assert recorded
    for uri, kwargs in recorded:
        assert uri.startswith("file:")
        assert "mode=ro" in uri
        assert kwargs.get("uri") is True
    # byte snapshot plus no-sidecar directory assertion: nothing in the
    # fixture tree changed and no journal or wal sidecar appeared
    assert _census_dir_snapshot(tmp_path) == snapshot


def test_census_error_containment_reports_unknown_and_exits_zero(tmp_path, capsys):
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()
    runs_sql, tasks_sql, automations_sql = SCHEMA_SQL

    missing_db = tmp_path / "absent-census.sqlite"

    corrupt_db = tmp_path / "corrupt-census.sqlite"
    corrupt_db.write_bytes(b"definitely not a sqlite database")

    no_runs_table_db = tmp_path / "no-runs-table.sqlite"
    conn = sqlite3.connect(str(no_runs_table_db))
    conn.execute(tasks_sql)
    conn.execute(automations_sql)
    conn.commit()
    conn.close()

    no_automations_table_db = tmp_path / "no-automations-table.sqlite"
    conn = sqlite3.connect(str(no_automations_table_db))
    conn.execute(runs_sql)
    conn.execute(tasks_sql)
    conn.commit()
    conn.close()

    no_recurring_column_db = tmp_path / "no-recurring-column.sqlite"
    conn = sqlite3.connect(str(no_recurring_column_db))
    conn.execute(runs_sql)
    conn.execute(tasks_sql)
    conn.execute(
        "CREATE TABLE automations ("
        " automation_id TEXT PRIMARY KEY,"
        " workspace_key TEXT NOT NULL,"
        " prompt TEXT NOT NULL DEFAULT '')")
    conn.commit()
    conn.close()

    bad_runs_column_db = build_db(tmp_path, drop_required_column="outcome",
                                  name="census-bad-runs-column.sqlite")

    expected = [
        (missing_db, "missing-database", None),
        (corrupt_db, "db-error", None),
        (no_runs_table_db, "missing-table", "automation_runs"),
        (no_automations_table_db, "missing-table", "automations"),
        (no_recurring_column_db, "missing-columns", "automations"),
        (bad_runs_column_db, "missing-columns", "automation_runs"),
    ]
    for db_path, reason, table in expected:
        verdict = mfo.census_members(db_path, WORKSPACE, since_ms=0,
                                     state_path=state_path,
                                     index_path=index_path)
        assert verdict["status"] == mfo.UNKNOWN, (db_path, verdict)
        assert verdict["reason"] == reason, (db_path, verdict)
        if table is not None:
            assert verdict["table"] == table, (db_path, verdict)
        assert verdict["members"] == []
        assert verdict["eligible_count"] == 0
        assert verdict["unwired"] == mfo.UNKNOWN

    # the CLI reports the same source-unavailable unknown verdict, exit 0
    rc = mfo.main(["census", "--db", str(missing_db),
                   "--workspace-key", WORKSPACE])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == mfo.UNKNOWN
    assert payload["reason"] == "missing-database"
    # nothing was written to either trace surface across the whole cell
    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index


# ---------------------------------------------------------------------------
# Census classification matrix (same plan, Task 2): the CLI dispatch
# surface, per-member trace reads, unreadable and absent surface
# degradation, the mixed traced/untraced member set, and the read-only
# negative control. Every cell carries census in its name so the pinned
# -k census selector collects it.
# ---------------------------------------------------------------------------


def _census_cli_verdict(db_path, state_path, index_path, capsys,
                        since_ms=None, session_db=None):
    """Dispatch the census subcommand over injected fixture paths and
    return (rc, verdict)."""
    argv = [
        "census", "--db", str(db_path), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS - 1000 if since_ms is None else since_ms),
        "--state", str(state_path), "--index", str(index_path),
    ]
    if session_db is not None:
        argv += ["--session-db", str(session_db)]
    rc = mfo.main(argv)
    return rc, json.loads(capsys.readouterr().out)


def test_census_cli_dispatch_reports_members_and_unwired(tmp_path, capsys):
    # the census subcommand over fixture stores exits 0 and prints a JSON
    # verdict carrying members and unwired
    eligible_db = _census_eligible_db(tmp_path, "census-cli-dispatch.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc, verdict = _census_cli_verdict(eligible_db, state_path, index_path,
                                      capsys, session_db=session_db)
    assert rc == 0
    assert verdict["members"] and \
        verdict["members"][0]["automation_id"] == AUTO_ID
    assert verdict["eligible_count"] == 1
    assert verdict["unwired"] is True  # readable surfaces, zero traces
    # a second fixture store with no members keeps the same verdict shape
    empty_db = build_db(tmp_path, runs=[], automations=[],
                        name="census-cli-dispatch-empty.sqlite")
    rc, verdict = _census_cli_verdict(empty_db, state_path, index_path,
                                      capsys, since_ms=0)
    assert rc == 0
    assert verdict["members"] == []
    assert verdict["unwired"] == mfo.UNKNOWN


def test_census_cli_note_trace_present_sets_unwired_false(tmp_path, capsys):
    db_path = _census_eligible_db(tmp_path, "census-cli-note-trace.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    state_path = write_state(
        tmp_path, notes=[{"at": NOW_ISO, "note": mfo.outcome_note_text(result)}])
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc, verdict = _census_cli_verdict(db_path, state_path, index_path, capsys,
                                      session_db=session_db)
    assert rc == 0
    assert verdict["unwired"] is False
    assert verdict["unwired_reason"] == "traces-present"
    member = verdict["members"][0]
    assert member["note_state"] == "present"
    assert member["correction_state"] == "absent"


def test_census_cli_correction_trace_present_sets_unwired_false(tmp_path, capsys):
    db_path = _census_eligible_db(tmp_path,
                                  "census-cli-correction-trace.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID),
                                        mfo.correction_line_text(result)])
    rc, verdict = _census_cli_verdict(db_path, state_path, index_path, capsys,
                                      session_db=session_db)
    assert rc == 0
    assert verdict["unwired"] is False
    assert verdict["unwired_reason"] == "traces-present"
    member = verdict["members"][0]
    assert member["correction_state"] == "present"
    assert member["note_state"] == "absent"


def test_census_cli_ambiguous_correction_reports_ambiguous_and_writes_nothing(tmp_path, capsys):
    db_path = _census_eligible_db(tmp_path, "census-cli-ambiguous.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    # the fixture outcome is succeeded; the conflicting body differs at the
    # same exact key
    conflicting = dict(result, outcome="failed")
    index_path = write_index(tmp_path, [
        armed_line(AUTO_ID),
        mfo.correction_line_text(result),
        mfo.correction_line_text(conflicting),
    ])
    before_index = index_path.read_bytes()
    state_path = write_state(tmp_path)
    rc, verdict = _census_cli_verdict(db_path, state_path, index_path, capsys,
                                      session_db=session_db)
    assert rc == 0
    member = verdict["members"][0]
    assert member["correction_state"] == "ambiguous"
    assert member["note_state"] == "absent"
    # an ambiguous body is still a trace: the set-level signal reads false
    assert verdict["unwired"] is False
    assert verdict["unwired_reason"] == "traces-present"
    assert index_path.read_bytes() == before_index  # nothing written


def test_census_unreadable_trace_surfaces_degrade_unwired_to_unknown(tmp_path, capsys):
    db_path = _census_eligible_db(tmp_path,
                                  "census-unreadable-surfaces.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    # a corrupt state file is unreadable (json.loads fails); the denied
    # index raises OSError on read_bytes (deterministic regardless of euid)
    corrupt_state = tmp_path / "corrupt-scheduler-state.json"
    corrupt_state.write_bytes(b"{not json")
    denied_index = tmp_path / "denied-MEMORY.md"
    denied_index.write_bytes(b"armed line\n")
    before = (corrupt_state.read_bytes(), denied_index.read_bytes())
    real_read_bytes = Path.read_bytes

    def denying_read_bytes(path_self):
        if path_self == Path(denied_index):
            raise PermissionError(13, "unreadable fixture surface")
        return real_read_bytes(path_self)

    with mock.patch.object(Path, "read_bytes", denying_read_bytes):
        # both surfaces unreadable: per-member states unknown, unwired unknown
        rc, verdict = _census_cli_verdict(db_path, corrupt_state,
                                          denied_index, capsys,
                                          session_db=session_db)
        assert rc == 0
        member = verdict["members"][0]
        assert member["note_state"] == mfo.UNKNOWN
        assert member["correction_state"] == mfo.UNKNOWN
        assert verdict["unwired"] == mfo.UNKNOWN
        assert verdict["unwired_reason"] == "trace-surface-unreadable"
        assert verdict["trace_state_status"] == "unreadable"
        assert verdict["trace_index_status"] == "unreadable"
        # state unreadable + index readable with a trace: the signal stays
        # unknown regardless of the readable surface's content
        traced_index = write_index(
            tmp_path,
            [armed_line(AUTO_ID), mfo.correction_line_text(result)],
            name="MEMORY-state-unreadable.md")
        rc, verdict = _census_cli_verdict(db_path, corrupt_state,
                                          traced_index, capsys,
                                          session_db=session_db)
        assert rc == 0
        assert verdict["unwired"] == mfo.UNKNOWN
        member = verdict["members"][0]
        assert member["note_state"] == mfo.UNKNOWN
        assert member["correction_state"] == "present"
        # state readable with a trace + index unreadable: the same unknown
        traced_state = write_state(
            tmp_path, notes=[{"at": NOW_ISO,
                              "note": mfo.outcome_note_text(result)}])
        rc, verdict = _census_cli_verdict(db_path, traced_state,
                                          denied_index, capsys,
                                          session_db=session_db)
        assert rc == 0
        assert verdict["unwired"] == mfo.UNKNOWN
        member = verdict["members"][0]
        assert member["note_state"] == "present"
        assert member["correction_state"] == mfo.UNKNOWN
    # nothing written: both unreadable surfaces kept their bytes
    assert (corrupt_state.read_bytes(), denied_index.read_bytes()) == before


def test_census_absent_trace_surfaces_degrade_unwired_to_unknown(tmp_path, capsys):
    db_path = _census_eligible_db(tmp_path, "census-absent-surfaces.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    absent_state = tmp_path / "never-created-scheduler-state.json"
    absent_index = tmp_path / "never-created-MEMORY.md"
    # both surfaces supplied but absent: per-member states unknown and the
    # unwired signal unknown, never a false unwired from the index reader's
    # empty-file behavior
    rc, verdict = _census_cli_verdict(db_path, absent_state, absent_index,
                                      capsys, session_db=session_db)
    assert rc == 0
    member = verdict["members"][0]
    assert member["note_state"] == mfo.UNKNOWN
    assert member["correction_state"] == mfo.UNKNOWN
    assert verdict["unwired"] == mfo.UNKNOWN
    assert verdict["unwired_reason"] == "trace-surface-absent"
    assert verdict["trace_state_status"] == "absent"
    assert verdict["trace_index_status"] == "absent"
    assert not absent_state.exists()  # nothing written, files still absent
    assert not absent_index.exists()
    # one supplied-but-absent + the other readable with a trace: the signal
    # stays unknown regardless of the readable surface's content
    traced_index = write_index(
        tmp_path, [armed_line(AUTO_ID), mfo.correction_line_text(result)],
        name="MEMORY-state-absent.md")
    rc, verdict = _census_cli_verdict(db_path, absent_state, traced_index,
                                      capsys, session_db=session_db)
    assert rc == 0
    assert verdict["unwired"] == mfo.UNKNOWN
    member = verdict["members"][0]
    assert member["note_state"] == mfo.UNKNOWN
    assert member["correction_state"] == "present"
    traced_state = write_state(
        tmp_path, notes=[{"at": NOW_ISO,
                          "note": mfo.outcome_note_text(result)}])
    rc, verdict = _census_cli_verdict(db_path, traced_state, absent_index,
                                      capsys, session_db=session_db)
    assert rc == 0
    assert verdict["unwired"] == mfo.UNKNOWN
    member = verdict["members"][0]
    assert member["note_state"] == "present"
    assert member["correction_state"] == mfo.UNKNOWN
    assert not absent_state.exists()
    assert not absent_index.exists()


def test_census_mixed_traced_and_untraced_members_report_per_member_states(tmp_path, capsys):
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, "succeeded", SESSION_ID, RUN_END_MS),
            run_row(AUTO_ID_OTHER, LATE_FIRE_MS, "failed", "sess-peer",
                    LATE_FIRE_MS + 60_000),
        ],
        automations=[(AUTO_ID, "prompt one"), (AUTO_ID_OTHER, "prompt two")],
        name="census-mixed-set.sqlite",
    )
    # both members' sessions corroborate (succeeded matches completed,
    # failed matches error)
    session_db = build_session_db(
        tmp_path,
        sessions=[(SESSION_ID, "completed"), ("sess-peer", "error")],
        messages=[("msg-1", SESSION_ID), ("msg-2", "sess-peer")],
        name="census-mixed-set-store.sqlite",
    )
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    state_path = write_state(
        tmp_path, notes=[{"at": NOW_ISO, "note": mfo.outcome_note_text(result)}])
    index_path = write_index(tmp_path, [armed_line(AUTO_ID),
                                        armed_line(AUTO_ID_OTHER)])
    rc, verdict = _census_cli_verdict(db_path, state_path, index_path, capsys,
                                      session_db=session_db)
    assert rc == 0
    # the unwired signal is set-level: one traced member is enough for false
    assert verdict["unwired"] is False
    assert verdict["unwired_reason"] == "traces-present"
    members = {(m["automation_id"], m["scheduled_at"]): m
               for m in verdict["members"]}
    traced = members[(AUTO_ID, FIRE_MS)]
    untraced = members[(AUTO_ID_OTHER, LATE_FIRE_MS)]
    assert traced["note_state"] == "present"
    assert traced["correction_state"] == "absent"
    # the untraced member's note and correction states are reported absent
    assert untraced["note_state"] == "absent"
    assert untraced["correction_state"] == "absent"


def test_census_negative_control_redirects_resolution_and_writes_nothing(tmp_path, monkeypatch, capsys):
    db_path = _census_eligible_db(tmp_path, "census-negative-control.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    result = mfo.read_fire_outcome(db_path, AUTO_ID, FIRE_MS, WORKSPACE,
                                   session_db=str(session_db))
    state_path = write_state(
        tmp_path, notes=[{"at": NOW_ISO, "note": mfo.outcome_note_text(result)}])
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    # HOME and ZCODE_DATA_BASE_DIR redirected to the temp root: a fallback
    # resolution would miss there, so the ok verdict proves the injected
    # store was read
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("ZCODE_DATA_BASE_DIR", str(tmp_path))
    snapshot = _census_dir_snapshot(tmp_path)
    recorded = []
    session_recorded = []
    real_resolve = mfo.resolve_db_path
    real_session_resolve = mfo.resolve_session_db_path

    def recording_resolve(explicit=None, env=None, home=None):
        resolved = real_resolve(explicit=explicit, env=env, home=home)
        recorded.append((explicit, str(resolved)))
        return resolved

    def recording_session_resolve(explicit=None, home=None):
        session_recorded.append(explicit)
        return real_session_resolve(explicit=explicit, home=home)

    with mock.patch.object(mfo, "resolve_db_path",
                           side_effect=recording_resolve), \
            mock.patch.object(mfo, "resolve_session_db_path",
                              side_effect=recording_session_resolve):
        rc, verdict = _census_cli_verdict(db_path, state_path, index_path,
                                          capsys, session_db=session_db)
    assert rc == 0
    # no fallback resolution consulted: every resolution was explicit
    assert recorded and all(explicit is not None for explicit, _ in recorded)
    assert recorded[0][1] == str(db_path)
    # the census consult's session-store resolution was explicit too
    assert session_recorded and \
        all(explicit is not None for explicit in session_recorded)
    assert verdict["status"] == "ok"
    assert verdict["eligible_count"] == 1
    assert verdict["unwired"] is False  # the injected surfaces were read
    assert verdict["members"][0]["note_state"] == "present"
    # nothing written anywhere in the fixture tree (no sidecars either)
    assert _census_dir_snapshot(tmp_path) == snapshot


# ---------------------------------------------------------------------------
# Target-linked liveness reconciliation in census & bounded dropped branch
# (plan docs/history/plans/2026-11-30-carrier-fire-failure-silent-gap.md
# Task 1)
# ---------------------------------------------------------------------------


def _make_plans_root(tmp_path, name="custom-plans", open_plans=(),
                     completed_plans=(), deferred_plans=(),
                     rejected_plans=()):
    root = tmp_path / name
    root.mkdir(parents=True, exist_ok=True)
    for subdir, items in (("", open_plans), ("completed", completed_plans),
                          ("deferred", deferred_plans),
                          ("rejected", rejected_plans)):
        target_dir = root / subdir if subdir else root
        target_dir.mkdir(parents=True, exist_ok=True)
        for plan_name in items:
            (target_dir / plan_name).write_text("# Plan\n", encoding="utf-8")
    return root


def _armed_target_line(automation_id, plan_name, iso="2026-11-06T03:00:00Z"):
    return ("scheduler armed one-shot %s fires at %s (plan=%s)"
            % (automation_id, iso, plan_name))


def _paused_target_line(automation_id, plan_name, resume_id=None,
                        resume_at=None, iso=None):
    parts = [automation_id, "PAUSED"]
    if iso is not None:
        parts.extend(["at", iso])
    parts.append("plan=%s" % plan_name)
    if resume_id is not None:
        token = "%s@%s" % (resume_id, resume_at) if resume_at else resume_id
        parts.extend(["resume via", token])
    return " ".join(parts)


def _inflight_target_line(automation_id, plan_name, iso=None):
    parts = [automation_id, "FIRED 2026-11-06 IN FLIGHT"]
    if iso is not None:
        parts.extend(["at", iso])
    parts.append("plan=%s" % plan_name)
    return " ".join(parts)


def test_census_reconciles_armed_paused_inflight_with_archived_or_absent_target(
        tmp_path, capsys):
    old_fire = FIRE_MS - 72 * 60 * 60 * 1000
    old_end = old_fire + 60_000
    old_iso = mfo.iso_from_epoch_ms(old_fire).replace("+00:00", "Z")
    plans_root = _make_plans_root(
        tmp_path, name="nondefault-plans",
        completed_plans=("done-plan.md",),
    )
    db_path = build_db(
        tmp_path,
        runs=[
            run_row("automation-armed", old_fire, "succeeded", "sess-a", old_end),
            run_row("automation-paused", old_fire, "failed", "sess-p", old_end),
            run_row("automation-inflight", old_fire, "succeeded", "sess-i", old_end),
        ],
        automations=[
            ("automation-armed", "p1", 0),
            ("automation-paused", "p2", 0),
            ("automation-inflight", "p3", 0),
        ],
        name="liveness-shapes.sqlite",
    )
    session_db = build_session_db(
        tmp_path,
        sessions=[("sess-a", "completed"), ("sess-p", "error"),
                  ("sess-i", "completed")],
        messages=[("m1", "sess-a"), ("m2", "sess-p"), ("m3", "sess-i")],
        name="liveness-shapes-store.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [
        _armed_target_line("automation-armed", "done-plan.md", iso=old_iso),
        _paused_target_line("automation-paused", "absent-plan.md", iso=old_iso),
        _inflight_target_line("automation-inflight", "done-plan.md", iso=old_iso),
    ])
    snapshot = _census_dir_snapshot(tmp_path)
    verdict = mfo.census_members(
        db_path, WORKSPACE, since_ms=FIRE_MS, now_ms=CENSUS_NOW_MS,
        state_path=state_path, index_path=index_path,
        session_db=str(session_db), plans_root=str(plans_root),
    )
    assert verdict["status"] == "ok"
    assert verdict["eligible_count"] == 3
    by_id = {m["automation_id"]: m for m in verdict["members"]}
    for aid in ("automation-armed", "automation-paused", "automation-inflight"):
        assert by_id[aid]["eligible"] is True
        assert by_id[aid]["class"] == "eligible"
        assert by_id[aid]["scheduled_at"] == old_fire
    # census remains strictly read-only (state/index bytes and SQLite sidecars)
    assert _census_dir_snapshot(tmp_path) == snapshot

    # session-store contradiction demotes the candidate to unknown
    bad_store = build_session_db(
        tmp_path,
        sessions=[("sess-a", "error"), ("sess-p", "error"),
                  ("sess-i", "completed")],
        messages=[("m1", "sess-a"), ("m2", "sess-p"), ("m3", "sess-i")],
        name="liveness-shapes-bad-store.sqlite",
    )
    verdict_bad = mfo.census_members(
        db_path, WORKSPACE, since_ms=FIRE_MS, now_ms=CENSUS_NOW_MS,
        state_path=state_path, index_path=index_path,
        session_db=str(bad_store), plans_root=str(plans_root),
    )
    by_id_bad = {m["automation_id"]: m for m in verdict_bad["members"]}
    assert by_id_bad["automation-armed"]["eligible"] is False
    assert by_id_bad["automation-armed"]["unknown_reason"] == \
        "session-store-contradiction"


def test_census_unkeyed_record_resolves_unique_retained_event_outside_24h(
        tmp_path):
    old_fire = CENSUS_NOW_MS - 96 * 60 * 60 * 1000
    old_end = old_fire + 60_000
    plans_root = _make_plans_root(
        tmp_path, completed_plans=("archived-plan.md",),
    )
    db_path = build_db(
        tmp_path,
        runs=[
            run_row("automation-uniq", old_fire, "succeeded", "sess-u", old_end),
            run_row("automation-multi", old_fire, "succeeded", "sess-m1", old_end),
            run_row("automation-multi", old_fire + 120_000, "succeeded",
                    "sess-m2", old_end + 120_000),
        ],
        automations=[
            ("automation-uniq", "p1", 0),
            ("automation-multi", "p2", 0),
        ],
        name="liveness-unkeyed.sqlite",
    )
    session_db = build_session_db(
        tmp_path,
        sessions=[("sess-u", "completed"), ("sess-m1", "completed"),
                  ("sess-m2", "completed")],
        messages=[("m1", "sess-u")],
        name="liveness-unkeyed-store.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [
        _inflight_target_line("automation-uniq", "archived-plan.md"),
        _inflight_target_line("automation-multi", "archived-plan.md"),
        _inflight_target_line("automation-none", "archived-plan.md"),
    ])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()
    verdict = mfo.census_members(
        db_path, WORKSPACE, now_ms=CENSUS_NOW_MS,
        state_path=state_path, index_path=index_path,
        session_db=str(session_db), plans_root=str(plans_root),
    )
    by_id = {m["automation_id"]: m for m in verdict["members"]}
    assert by_id["automation-uniq"]["eligible"] is True
    assert by_id["automation-uniq"]["scheduled_at"] == old_fire
    assert by_id["automation-multi"]["eligible"] is False
    assert by_id["automation-multi"]["unknown_reason"] == "ambiguous"
    assert by_id["automation-none"]["eligible"] is False
    assert by_id["automation-none"]["unknown_reason"] == "missing-event"
    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index


def test_census_null_scheduled_at_rows_stay_unknown_and_write_nothing(tmp_path):
    # B3 regression: a NULL (or drifted non-integer) scheduled_at row in
    # automation_runs is excluded from candidate and resume matching instead
    # of raising TypeError/ValueError out of census_members; the target-linked
    # candidate stays unknown with no state or index write
    plans_root = _make_plans_root(
        tmp_path, completed_plans=("done-plan.md",),
    )
    db_path = build_db(tmp_path, name="liveness-null-sched.sqlite")
    conn = sqlite3.connect(str(db_path))
    # (run_id, automation_id, workspace_key, scheduled_at, trigger,
    #  dispatch_status, outcome, session_id, error, attempts, created_at,
    #  updated_at); the schema allows a NULL scheduled_at
    conn.execute(
        "INSERT INTO automation_runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        ("null-sched-row", AUTO_ID, WORKSPACE, None, "schedule", "dispatched",
         "succeeded", SESSION_ID, "{}", 1, -1000, RUN_END_MS))
    conn.execute(
        "INSERT INTO automation_runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        ("null-sched-row-2", "automation-nullkey", WORKSPACE, None, "schedule",
         "dispatched", "failed", "sess-nullkey", "{}", 1, -1000, RUN_END_MS))
    # a drifted text-typed scheduled_at rides the windowed query (text sorts
    # above integers in SQLite) and must be skipped by the grouping guard
    conn.execute(
        "INSERT INTO automation_runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        ("text-sched-row", "automation-textsched", WORKSPACE, "not-a-number",
         "schedule", "dispatched", "succeeded", "sess-text", "{}", 1, -1000,
         RUN_END_MS))
    conn.commit()
    conn.close()
    state_path = write_state(tmp_path)
    iso_fire = mfo.iso_from_epoch_ms(FIRE_MS).replace("+00:00", "Z")
    index_path = write_index(tmp_path, [
        _armed_target_line(AUTO_ID, "done-plan.md", iso=iso_fire),
        _inflight_target_line("automation-nullkey", "done-plan.md"),
        _inflight_target_line("automation-textsched", "done-plan.md"),
    ])
    before_state = state_path.read_bytes()
    before_index = index_path.read_bytes()
    verdict = mfo.census_members(
        db_path, WORKSPACE, since_ms=0, now_ms=CENSUS_NOW_MS,
        state_path=state_path, index_path=index_path,
        plans_root=str(plans_root),
    )
    assert verdict["status"] == "ok"
    by_id = {m["automation_id"]: m for m in verdict["members"]}
    # the run-driven grouping skipped the text-typed row (no member at all)
    assert "automation-textsched" not in by_id or \
        by_id["automation-textsched"]["scheduled_at"] != "not-a-number"
    # both target-linked candidates resolved to no usable ledger event and
    # stay unknown, without raising on the NULL scheduled_at rows
    assert by_id[AUTO_ID]["class"] == "unknown"
    assert by_id[AUTO_ID]["unknown_reason"] == "missing-event"
    assert by_id["automation-nullkey"]["class"] == "unknown"
    assert by_id["automation-nullkey"]["unknown_reason"] == "missing-event"
    assert verdict["eligible_count"] == 0
    assert state_path.read_bytes() == before_state
    assert index_path.read_bytes() == before_index


def test_cli_append_correction_dropped_branch_and_bounds(
        tmp_path, monkeypatch, capsys):
    # Pin module clock after FIRE_MS so FIRE_MS has passed
    monkeypatch.setattr(mfo, "_now_ms", lambda: FIRE_MS + 600_000)
    horizon_ms = FIRE_MS - 3600_000
    db_path = build_db(
        tmp_path,
        runs=[run_row("automation-horizon", horizon_ms, "succeeded",
                      "sess-h", horizon_ms + 60_000)],
        automations=[
            (AUTO_ID, "one-shot", 0),
            ("automation-rec", "recurring", 1),
        ],
        name="dropped-bounds.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc = mfo.main([
        "append-correction", "--db", str(db_path),
        "--workspace-key", WORKSPACE,
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--index", str(index_path), "--state", str(state_path),
    ])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["outcome"] == "dropped"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["notes"]) == 1
    assert "outcome=dropped" in state["notes"][0]["note"]
    # the pinned dropped-note error class (state-file.md one-shot-fire-outcome|
    # field paragraph), never the bare unknown token
    assert "error=absent-row/within-retention" in state["notes"][0]["note"]
    assert "correction=done" in state["notes"][0]["note"]
    lines = index_path.read_text(encoding="utf-8").splitlines()
    assert armed_line(AUTO_ID) in lines
    corr = [l for l in lines if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corr) == 1
    assert "outcome=dropped" in corr[0]
    assert "error=absent-row/within-retention" in corr[0]
    assert "supersedes=%s@%s" % (AUTO_ID, FIRE_MS) in corr[0]

    # Negative cases: paused, in-flight, future fire, recurring, aged-out,
    # missing store -> all unknown/no-write
    iso_fire = mfo.iso_from_epoch_ms(FIRE_MS).replace("+00:00", "Z")
    future_ms = FIRE_MS + 3600_000
    iso_future = mfo.iso_from_epoch_ms(future_ms).replace("+00:00", "Z")
    aged_ms = horizon_ms - 60_000
    iso_aged = mfo.iso_from_epoch_ms(aged_ms).replace("+00:00", "Z")
    neg_cases = [
        ("paused", "automation-p", FIRE_MS,
         [_paused_target_line("automation-p", "done.md", resume_id="automation-r", iso=iso_fire)],
         db_path, "dropped-source-not-armed-oneshot"),
        ("in-flight", "automation-i", FIRE_MS,
         [_inflight_target_line("automation-i", "done.md", iso=iso_fire)],
         db_path, "dropped-source-not-armed-oneshot"),
        ("future", "automation-f", future_ms,
         [_armed_target_line("automation-f", "done.md", iso=iso_future)],
         db_path, "future-fire-time"),
        ("recurring", "automation-rec", FIRE_MS,
         [_armed_target_line("automation-rec", "done.md", iso=iso_fire)],
         db_path, "recurring-carrier-no-dropped"),
        ("aged-out", "automation-old", aged_ms,
         [_armed_target_line("automation-old", "done.md", iso=iso_aged)],
         db_path, "aged-out-beyond-retention-horizon"),
        ("missing-db", AUTO_ID, FIRE_MS,
         [armed_line(AUTO_ID)],
         tmp_path / "absent.sqlite", "missing-database"),
        # (a store problem never enters the dropped branch: the CLI gate
        # requires the adapter's missing-event reason, so the raw read
        # reason surfaces)
        # prefix collision (B2 regression): the only armed line names
        # automation-x.automation-y, so the substring match for automation-x
        # passes the uniqueness check and must be refused by the exact
        # automation_id comparison
        ("prefix-collision", "automation-x", FIRE_MS,
         [_armed_target_line("automation-x.automation-y", "done.md",
                             iso=iso_fire)],
         db_path, "dropped-source-not-armed-oneshot"),
    ]
    for label, aid, sched_ms, idx_lines, case_db, reason in neg_cases:
        c_state = write_state(tmp_path)
        c_index = write_index(tmp_path, idx_lines, name="idx-%s.md" % label)
        b_state = c_state.read_bytes()
        b_index = c_index.read_bytes()
        rc = mfo.main([
            "append-correction", "--db", str(case_db),
            "--workspace-key", WORKSPACE,
            "--automation-id", aid, "--scheduled-at", str(sched_ms),
            "--index", str(c_index), "--state", str(c_state),
        ])
        assert rc == 1, label
        payload = json.loads(capsys.readouterr().out)
        assert payload["status"] == mfo.UNKNOWN, label
        assert payload["reason"] == reason, label
        assert c_state.read_bytes() == b_state, label
        assert c_index.read_bytes() == b_index, label


def test_census_plans_root_absent_or_unreadable_keeps_candidates_unknown(
        tmp_path, capsys):
    old_fire = FIRE_MS - 72 * 60 * 60 * 1000
    old_iso = mfo.iso_from_epoch_ms(old_fire).replace("+00:00", "Z")
    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, old_fire, "succeeded", SESSION_ID, old_fire + 60_000)],
        automations=[(AUTO_ID, "p1", 0)],
        name="liveness-no-plans-root.sqlite",
    )
    session_db = corroborating_store(tmp_path, ledger_outcome="succeeded")
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [
        _armed_target_line(AUTO_ID, "done-plan.md", iso=old_iso),
    ])
    b_state = state_path.read_bytes()
    b_index = index_path.read_bytes()

    # Absent --plans-root
    rc = mfo.main([
        "census", "--db", str(db_path), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS),
        "--state", str(state_path), "--index", str(index_path),
        "--session-db", str(session_db),
    ])
    assert rc == 0
    v_absent = json.loads(capsys.readouterr().out)
    assert v_absent["eligible_count"] == 0
    assert v_absent["members"][0]["class"] == "unknown"
    assert v_absent["members"][0]["unknown_reason"] == "plans-root-absent"

    # Unreadable / non-existent --plans-root
    rc = mfo.main([
        "census", "--db", str(db_path), "--workspace-key", WORKSPACE,
        "--since-ms", str(FIRE_MS),
        "--state", str(state_path), "--index", str(index_path),
        "--session-db", str(session_db),
        "--plans-root", str(tmp_path / "does-not-exist"),
    ])
    assert rc == 0
    v_unread = json.loads(capsys.readouterr().out)
    assert v_unread["eligible_count"] == 0
    assert v_unread["members"][0]["class"] == "unknown"
    assert v_unread["members"][0]["unknown_reason"] == "plans-root-unreadable"
    assert state_path.read_bytes() == b_state
    assert index_path.read_bytes() == b_index


def test_census_stale_evidence_boundaries_and_resume_carrier_override(tmp_path):
    old_fire = FIRE_MS - 72 * 60 * 60 * 1000
    old_end = old_fire + 60_000
    old_iso = mfo.iso_from_epoch_ms(old_fire).replace("+00:00", "Z")
    plans_root = _make_plans_root(
        tmp_path,
        open_plans=("open-plan.md",),
        deferred_plans=("deferred-plan.md",),
        rejected_plans=("rejected-plan.md",),
    )
    db_path = build_db(
        tmp_path,
        runs=[
            run_row("automation-open", old_fire, "succeeded", "s1", old_end),
            run_row("automation-def", old_fire, "succeeded", "s2", old_end),
            run_row("automation-rej", old_fire, "succeeded", "s3", old_end),
            run_row("automation-parent", old_fire, "succeeded", "s4", old_end),
            run_row("automation-p-ok", old_fire, "succeeded", "s5", old_end),
            run_row("automation-res-ok", old_fire + 60_000, "succeeded", "s6", old_end + 60_000),
            run_row("automation-p-run", old_fire, "succeeded", "s7", old_end),
            run_row("automation-res-run", old_fire + 60_000, "running", "s8", old_end + 60_000),
            run_row("automation-p-amb", old_fire, "succeeded", "s9", old_end),
            run_row("automation-res-amb", old_fire + 60_000, "succeeded", "s10", old_end + 60_000),
            run_row("automation-res-amb", old_fire + 120_000, "succeeded", "s11", old_end + 120_000),
        ],
        automations=[
            ("automation-open", "p", 0),
            ("automation-def", "p", 0),
            ("automation-rej", "p", 0),
            ("automation-parent", "standing parent", 1),
            ("automation-p-ok", "p", 0),
            ("automation-res-ok", "p", 0),
            ("automation-p-run", "p", 0),
            ("automation-res-run", "p", 0),
            ("automation-p-amb", "p", 0),
            ("automation-res-amb", "p", 0),
        ],
        name="liveness-boundaries.sqlite",
    )
    session_db = build_session_db(
        tmp_path,
        sessions=[("s%d" % i, "completed") for i in range(1, 12)],
        messages=[("m%d" % i, "s%d" % i) for i in range(1, 12)],
        name="liveness-boundaries-store.sqlite",
    )
    state_path = write_state(tmp_path)
    index_path = write_index(tmp_path, [
        _armed_target_line("automation-open", "open-plan.md", iso=old_iso),
        _armed_target_line("automation-def", "deferred-plan.md", iso=old_iso),
        _armed_target_line("automation-rej", "rejected-plan.md", iso=old_iso),
        # Standing recurring parent without target plan: untouched
        armed_line("automation-parent"),
        # Paused on open target WITH exact terminal resume carrier -> eligible
        _paused_target_line("automation-p-ok", "open-plan.md",
                            resume_id="automation-res-ok", iso=old_iso),
        # Paused on open target WITH running resume carrier -> unknown
        _paused_target_line("automation-p-run", "open-plan.md",
                            resume_id="automation-res-run", iso=old_iso),
        # Paused on open target WITH ambiguous resume carrier -> unknown
        _paused_target_line("automation-p-amb", "open-plan.md",
                            resume_id="automation-res-amb", iso=old_iso),
    ])
    verdict = mfo.census_members(
        db_path, WORKSPACE, since_ms=FIRE_MS, now_ms=CENSUS_NOW_MS,
        state_path=state_path, index_path=index_path,
        session_db=str(session_db), plans_root=str(plans_root),
    )
    by_id = {m["automation_id"]: m for m in verdict["members"]}
    assert "automation-parent" not in by_id
    assert by_id["automation-open"]["eligible"] is False
    assert by_id["automation-def"]["eligible"] is False
    assert by_id["automation-rej"]["eligible"] is False
    assert by_id["automation-p-run"]["eligible"] is False
    assert by_id["automation-p-amb"]["eligible"] is False
    assert by_id["automation-p-ok"]["eligible"] is True
    assert verdict["eligible_count"] == 1


def test_repeat_survey_recovery_for_dropped_and_conflicting_bodies(
        tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(mfo, "_now_ms", lambda: FIRE_MS + 600_000)
    horizon_ms = FIRE_MS - 3600_000
    db_path = build_db(
        tmp_path,
        runs=[run_row("automation-horizon", horizon_ms, "succeeded",
                      "sess-h", horizon_ms + 60_000)],
        automations=[(AUTO_ID, "one-shot", 0)],
        name="dropped-recovery.sqlite",
    )
    # 1. Dropped note still pending after interrupted append -> repeat command
    #    appends one exact correction and flips correction=done
    pending_note = (
        "one-shot-fire-outcome|automation_id=%s|scheduled_at=%s|"
        "outcome=dropped|session_id=unknown|error=absent-row/within-retention|"
        "retryable=unknown|correction=pending" % (AUTO_ID, FIRE_MS)
    )
    state_path = write_state(tmp_path, notes=[{"at": NOW_ISO, "note": pending_note}])
    index_path = write_index(tmp_path, [armed_line(AUTO_ID)])
    rc = mfo.main([
        "append-correction", "--db", str(db_path),
        "--workspace-key", WORKSPACE,
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--index", str(index_path), "--state", str(state_path),
    ])
    assert rc == 0
    _ = capsys.readouterr()
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "correction=done" in state["notes"][0]["note"]
    assert "error=absent-row/within-retention" in state["notes"][0]["note"]
    lines = index_path.read_text(encoding="utf-8").splitlines()
    assert armed_line(AUTO_ID) in lines
    corrections = [l for l in lines if l.startswith(mfo.CORRECTION_PREFIX)]
    assert len(corrections) == 1
    assert "error=absent-row/within-retention" in corrections[0]

    # 2. Repeat again with identical correction already present -> idempotent
    rc2 = mfo.main([
        "append-correction", "--db", str(db_path),
        "--workspace-key", WORKSPACE,
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--index", str(index_path), "--state", str(state_path),
    ])
    assert rc2 == 0
    _ = capsys.readouterr()
    assert len([l for l in index_path.read_text(encoding="utf-8").splitlines()
                if l.startswith(mfo.CORRECTION_PREFIX)]) == 1

    # 3. Conflicting correction body -> unknown/no-write
    conflict_line = (
        "fire-outcome-correction|automation_id=%s|scheduled_at=%s|"
        "outcome=failed|supersedes=%s@%s|session_id=unknown|error=unknown|"
        "retryable=unknown" % (AUTO_ID, FIRE_MS, AUTO_ID, FIRE_MS)
    )
    c_state = write_state(tmp_path)
    c_index = write_index(tmp_path, [armed_line(AUTO_ID), conflict_line],
                          name="conflict.md")
    b_state = c_state.read_bytes()
    b_index = c_index.read_bytes()
    rc3 = mfo.main([
        "append-correction", "--db", str(db_path),
        "--workspace-key", WORKSPACE,
        "--automation-id", AUTO_ID, "--scheduled-at", str(FIRE_MS),
        "--index", str(c_index), "--state", str(c_state),
    ])
    assert rc3 == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == mfo.UNKNOWN
    assert c_state.read_bytes() == b_state
    assert c_index.read_bytes() == b_index


# ---------------------------------------------------------------------------
# Suite-level guard: the live scheduler state, memory index, and session
# store surfaces are never touched (snapshot at import; verified at suite
# end), and every cell runs under a redirected HOME carrying no session
# store with every sqlite connection pinned to the fixture root.
# ---------------------------------------------------------------------------

REAL_HOME_AT_IMPORT = Path.home()


@pytest.fixture(autouse=True)
def hermetic_home_guard(tmp_path, monkeypatch):
    """The cross-check suite's hermeticity guard (plan
    docs/history/plans/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
    Task 1, hermeticity witness): every cell runs with HOME redirected to
    a fixture home carrying no session store and ``ZCODE_DATA_BASE_DIR``
    pointed inside the fixture root, and every sqlite connection the cell
    opens must target a path under that root, so no consult or fallback
    resolution can reach the live home surfaces."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ZCODE_DATA_BASE_DIR", str(tmp_path / "envbase"))
    real_connect = sqlite3.connect
    recorded = []

    def recording_connect(target, *args, **kwargs):
        recorded.append(target)
        return real_connect(target, *args, **kwargs)

    with mock.patch.object(sqlite3, "connect", side_effect=recording_connect):
        yield
    for target in recorded:
        assert str(tmp_path) in str(target), \
            "a sqlite connection escaped the fixture root: %r" % (target,)


def _primary_checkout():
    import subprocess
    try:
        common_dir = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return Path(common_dir).resolve().parent
    except (subprocess.CalledProcessError, OSError):
        return None


def _live_surface_paths():
    paths = {}
    checkout = _primary_checkout()
    if checkout is not None:
        paths["live-scheduler-state"] = checkout / ".ai-playbook" / "scheduler-state.json"
    # the import-time real home, not the redirected per-cell HOME, so the
    # snapshot and the verification always resolve the same live surfaces.
    # The runtime session store is deliberately absent: the live host writes
    # it during any suite window (it records this suite's own runs), so
    # byte-absence is unassertable there, and sqlite write containment rides
    # the autouse hermetic-home fixture instead. It was a read_bytes() member
    # until 2026-11-21: the store alone is multi-GB, and the two full content
    # reads per pytest invocation (snapshot plus verification) put multi-GB
    # copies in this process's heap, the operator-kill incident recorded in
    # docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md.
    home = REAL_HOME_AT_IMPORT
    for name, candidate in (
        ("live-memory-claude", home / ".claude" / "MEMORY.md"),
        ("live-memory-codex", home / ".codex" / "MEMORY.md"),
        ("live-memory-agents", home / ".agents" / "MEMORY.md"),
        ("live-memory-cursor", home / ".cursor" / "MEMORY.md"),
    ):
        paths[name] = candidate
    return paths


def _digest(path):
    # stat fingerprint, never a content read: size + mtime_ns + inode (plus
    # -wal/-shm siblings, the sqlite write path) detect every write this
    # guard's purpose needs at O(1) memory; read_bytes() here was the
    # 2026-11-21 memory incident's root cause.
    try:
        st = path.stat()
    except OSError:
        return None  # absent surface
    parts = [(st.st_size, st.st_mtime_ns, st.st_ino)]
    for suffix in ("-wal", "-shm"):
        try:
            sst = Path(str(path) + suffix).stat()
            parts.append((sst.st_size, sst.st_mtime_ns, sst.st_ino))
        except OSError:
            parts.append(None)
    return tuple(parts)


LIVE_SNAPSHOT_AT_IMPORT = {name: _digest(path)
                           for name, path in _live_surface_paths().items()}


def test_live_surfaces_untouched_across_suite():
    current = {name: _digest(path) for name, path in _live_surface_paths().items()}
    assert current == LIVE_SNAPSHOT_AT_IMPORT, (
        "a live maintenance surface's stat fingerprint changed during the "
        "suite; every helper in this suite must be invoked with explicit "
        "temporary paths")


# ---------------------------------------------------------------------------
# Task 1 arming leg (plan
# docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md;
# origins docs/history/backlog/2026-12-03-zero-turn-fired-carrier-silent-death-no-successor.md
# and docs/history/backlog/2026-12-03-carrier-exit-records-unreliable-or-absent.md):
# the census lineage witness, the per-target child-create permit, the
# runtime-local capacity reservation, the parked-marker reader and its
# in-session discharge, retention saturation, the zero-turn exit observer,
# and the R8 state-machine regression cases. Fixtures stay hermetic under
# the same pinned-epoch discipline as the cells above.
# ---------------------------------------------------------------------------

ORIGIN_AUTO = "automation-origin"
RETRY_ORIGIN_KEY = "%s@%s" % (ORIGIN_AUTO, FIRE_MS)
RUNTIME_LOCAL = "runtime-alpha"
RUNTIME_OTHER = "runtime-beta"
RUNTIME_THIRD = "runtime-gamma"
SESSION_A = "sess-current-0001"
SESSION_B = "sess-peer-0002"
SESSION_C = "sess-third-0003"
TWELVE_HOURS_MS = FIRE_MS + 12 * 60 * 60 * 1000
BEYOND_SLOT_MS = FIRE_MS + 24 * 60 * 60 * 1000 + 5 * 60 * 1000
ORIGIN_SLOT_NOW_MS = FIRE_MS + 6 * 60 * 60 * 1000  # origin fire inside its slot
FIRE_ISO = "2026-11-06T03:00:00+00:00"
TARGET_A = "docs/history/plans/plan-a.md"
TARGET_B = "docs/history/plans/plan-b.md"
PARK_KIND = "execute"


def sched_state(tmp_path, children=None, notes=None, pending_dispatch=None,
                execution_queue=None, decision_reason=None,
                name="sched-state.json"):
    state = {
        "schema": 4,
        "last_run_at": NOW_ISO,
        "parent_automation_id": None,
        "pending_dispatch": pending_dispatch,
        "pending_rearm": None,
        "execution_queue": execution_queue if execution_queue is not None else [],
        "children": children if children is not None else [],
        "notes": notes if notes is not None else [],
        "consecutive_failures": 0,
        "consecutive_turn_errors": 0,
        "alert": None,
        "decision": {"execution": "execute", "authoring": "author"},
        "decision_reason": decision_reason
        if decision_reason is not None else {"execution": "", "authoring": ""},
    }
    path = tmp_path / name
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return path


def child_row(target, kind="execute", automation_id=None, fire_at=None,
              created_at=None, outcome="pending", note=None,
              runtime_id=None, session_id=None, **overrides):
    entry = {
        "automation_id": automation_id,
        "kind": kind,
        "target": target,
        "created_at": created_at or NOW_ISO,
        "requested_at": None,
        "fire_at": fire_at,
        "quota_status": "ok",
        "outcome": outcome,
        "outcome_checked_at": None,
        "progress_mark": None,
        "resume_count": 0,
        "outcome_reason": None,
        "dispatch_plan_sha": None,
        "quota_signal": None,
        "worktree": None,
    }
    if note is not None:
        entry["note"] = note
    if runtime_id is not None:
        entry["runtime_id"] = runtime_id
    if session_id is not None:
        entry["session_id"] = session_id
    entry.update(overrides)
    return entry


def permit_note(phase="before-create", expected_fire_at=FIRE_ISO,
                fire_lineage="ordinary", retry_origin=None,
                claim_runtime=RUNTIME_LOCAL, claim_session=SESSION_A,
                claim_started_at=NOW_ISO):
    return mfo.permit_note_text(claim_runtime, claim_session, claim_started_at,
                                phase, expected_fire_at, fire_lineage,
                                retry_origin=retry_origin)


def ordinary_snapshot_note(expected_fire_at=FIRE_ISO):
    """The finalized child's fire-time snapshot: the permit tokens with the
    phase token dropped at finalization, so the note proves lineage
    without reading as an unresolved permit."""
    return mfo._strip_note_token(
        permit_note(expected_fire_at=expected_fire_at,
                    fire_lineage="ordinary"),
        "phase")


def retry_snapshot_note(expected_fire_at=FIRE_ISO, origin=RETRY_ORIGIN_KEY):
    return mfo._strip_note_token(
        permit_note(expected_fire_at=expected_fire_at, fire_lineage="retry",
                    retry_origin=origin),
        "phase")


def failed_run_db(tmp_path, automation_id=AUTO_ID, scheduled_at=FIRE_MS,
                  session_id=SESSION_ID, name="lineage.sqlite",
                  extra_runs=(), automations=None):
    runs = [run_row(automation_id, scheduled_at, "failed", session_id,
                    scheduled_at + 60_000)]
    runs.extend(extra_runs)
    records = automations if automations is not None \
        else [(automation_id, "maintenance turn")]
    return build_db(tmp_path, runs=runs, automations=records, name=name)


def marker_note(automation_id=ORIGIN_AUTO, scheduled_at=FIRE_MS,
                disposition="parked", carrier=None, carrier_scheduled_at=None,
                payload_path=None):
    return mfo.retry_marker_text(automation_id, scheduled_at, disposition,
                                 carrier=carrier,
                                 carrier_scheduled_at=carrier_scheduled_at,
                                 payload_path=payload_path)


def write_payload(tmp_path, name, body="retry payload body"):
    path = tmp_path / name
    path.write_text(body, encoding="utf-8")
    return path


def park_entry(target, note=None, decided_at=NOW_ISO):
    park = {"kind": PARK_KIND, "target": target, "payload_slug": "execute",
            "decided_at": decided_at}
    if note is not None:
        park["note"] = note
    return park


# --- census lineage witness -------------------------------------------------


def test_lineage_unique_ordinary_snapshot_returns_ordinary(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == "terminal"
    assert result["lineage"] == "ordinary"
    assert result["retry_origin"] is None


def test_lineage_unique_retry_snapshot_returns_keyed_with_origin(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=retry_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == "terminal"
    assert result["lineage"] == "keyed"
    assert result["retry_origin"] == {"automation_id": ORIGIN_AUTO,
                                      "scheduled_at": FIRE_MS}


def test_lineage_prompt_change_after_fire_cannot_flip_keyed_to_ordinary(
        tmp_path):
    db_path = failed_run_db(tmp_path, automations=[
        (AUTO_ID, "edited prompt fire_lineage=ordinary no origin here")])
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=retry_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    # the fire-time snapshot governs; an edited prompt that now claims
    # ordinary conflicts and demotes, never flips the classification
    assert result["status"] == mfo.UNKNOWN
    assert result.get("reason") == "prompt-conflict"
    assert result.get("lineage") is None


def test_lineage_missing_child_proof_unknown(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    state_path = sched_state(tmp_path, children=[])
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "missing-child-proof"


def test_lineage_duplicate_child_proof_unknown(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [
        child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                  outcome="failed", note=retry_snapshot_note()),
        child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                  outcome="failed", note=ordinary_snapshot_note()),
    ]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "duplicate-child-proof"


def test_lineage_malformed_token_unknown(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    bad_note = permit_note().replace("fire_lineage=ordinary",
                                     "fire_lineage=bogus")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=bad_note)]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "invalid-fire-lineage"


def test_lineage_duplicate_token_unknown(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    dup_note = retry_snapshot_note() + "|retry_origin=%s" % RETRY_ORIGIN_KEY
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=dup_note)]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "duplicate-lineage-token"


def test_lineage_stale_origin_unknown(tmp_path):
    stale_ms = FIRE_MS - 25 * 60 * 60 * 1000
    stale_key = "%s@%s" % (ORIGIN_AUTO, stale_ms)
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed",
                          note=retry_snapshot_note(origin=stale_key))]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "stale-origin"


def test_lineage_prompt_conflict_unknown(tmp_path):
    db_path = failed_run_db(tmp_path, automations=[
        (AUTO_ID, "prompt carrying fire_lineage=retry "
                  "retry_origin=automation-somewhere@123")])
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "prompt-conflict"


def test_lineage_join_mismatch_unknown(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    # the child entry names a different fire time, so the evidence does not join
    children = [child_row(TARGET_A, automation_id=AUTO_ID,
                          fire_at=mfo.iso_from_epoch_ms(LATE_FIRE_MS),
                          outcome="failed", note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "missing-child-proof"


def test_lineage_conflicting_run_rows_unknown(tmp_path):
    db_path = failed_run_db(
        tmp_path,
        extra_runs=[run_row(AUTO_ID, FIRE_MS, "succeeded", "sess-other",
                            FIRE_MS + 30_000, run_id="run-second")],
        name="conflicting-runs.sqlite")
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "ambiguous"


def test_lineage_never_returns_prompt_body(tmp_path):
    prompt = "SECRET-PROMPT-BODY maintenance turn with credentials xyzzy"
    db_path = failed_run_db(tmp_path, automations=[(AUTO_ID, prompt)])
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    result = mfo.classify_fire_lineage(db_path, state_path, AUTO_ID, FIRE_MS,
                                       WORKSPACE, session_db=str(session_db))
    assert result["status"] == "terminal"
    assert "SECRET-PROMPT-BODY" not in json.dumps(result)
    assert "xyzzy" not in json.dumps(result)


def test_census_members_carry_lineage_snapshot(tmp_path):
    db_path = failed_run_db(tmp_path)
    session_db = corroborating_store(tmp_path, ledger_outcome="failed")
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed", note=retry_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    verdict = mfo.census_members(db_path, WORKSPACE, since_ms=FIRE_MS - 1000,
                                 state_path=str(state_path),
                                 session_db=str(session_db))
    assert verdict["status"] == "ok"
    member = verdict["members"][0]
    assert member["lineage"] == "keyed"
    assert member["lineage_retry_origin"] == RETRY_ORIGIN_KEY
    assert "prompt body" not in json.dumps(verdict)


# --- lost-finalization lineage recovery -------------------------------------


def listing_row(automation_id, scheduled_at, prompt, target=TARGET_A):
    return {"automation_id": automation_id, "scheduled_at": scheduled_at,
            "prompt": prompt, "target": target}


def provisional_retry_note():
    """The live pre-success permit row's note: phase still present (the
    row is the unresolved permit), fire-time lineage tokens already
    immutable."""
    return permit_note(fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY)


def test_repair_child_pre_fire_listing_only_repairs_without_second_create(
        tmp_path):
    # success finalization was lost: the permit row still has a null
    # automation id before the fire; one unique live listing record repairs
    # the row without any census row and without a second create
    note = provisional_retry_note()
    children = [child_row(TARGET_A, note=note)]
    state_path = sched_state(
        tmp_path, children=children,
        notes=[{"at": NOW_ISO,
                "note": marker_note(disposition="armed", payload_path=None)}])
    listing = [listing_row("automation-new", FIRE_MS,
                           "retry payload retry_origin=%s fire_lineage=retry"
                           % RETRY_ORIGIN_KEY)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, listing, require_census=False)
    assert result["status"] == "repaired"
    repaired = json.loads(state_path.read_text(encoding="utf-8"))
    entry = repaired["children"][0]
    assert entry["automation_id"] == "automation-new"
    assert entry["fire_at"] == FIRE_ISO
    # the immutable fire-time lineage tokens survive the repair and the
    # phase token is dropped, so the row stops being an unresolved permit
    tokens = mfo.lineage_tokens(entry["note"])
    assert tokens["state"] == "ok"
    assert tokens["fire_lineage"] == "retry"
    assert tokens["retry_origin"] == (ORIGIN_AUTO, FIRE_MS)
    assert "phase=" not in entry["note"]
    assert mfo.unresolved_permit_for_target(repaired["children"],
                                            TARGET_A) is None
    capacity = mfo.runtime_local_capacity(repaired["children"], [],
                                          RUNTIME_LOCAL)
    assert capacity["unresolved_permits_considered"] == 0
    # the retry marker is finalized with the recovered carrier
    assert repaired["notes"][0]["note"] == marker_note(
        disposition="armed", carrier="automation-new",
        carrier_scheduled_at=FIRE_MS, payload_path=None)


def test_repair_creates_missing_marker_and_blocks_renomination(tmp_path):
    # repair with no pre-existing marker appends the finalized armed marker
    # (the retention-saturation hold would stop the repair first), so the
    # origin key is the already-decided record on the next survey
    origin_child = child_row(TARGET_A, automation_id=ORIGIN_AUTO,
                             fire_at=FIRE_ISO, outcome="failed",
                             note=ordinary_snapshot_note())
    permit = child_row(TARGET_B, note=permit_note(fire_lineage="retry",
                                                  retry_origin=RETRY_ORIGIN_KEY))
    state_path = sched_state(tmp_path, children=[origin_child, permit])
    listing = [listing_row("automation-new", FIRE_MS,
                           "retry payload retry_origin=%s fire_lineage=retry"
                           % RETRY_ORIGIN_KEY, target=TARGET_B)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_B, FIRE_MS, listing, require_census=False)
    assert result["status"] == "repaired"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert [n["note"] for n in state["notes"]] == [marker_note(
        disposition="armed", carrier="automation-new",
        carrier_scheduled_at=FIRE_MS, payload_path=None)]
    derived = mfo.derive_retry_candidates(
        state, [failed_member(automation_id=ORIGIN_AUTO)], TWELVE_HOURS_MS)
    assert derived["selected"] is None
    assert derived["reports"][0]["decision"] == "already-decided"
    assert derived["reports"][0]["reason"] == "marker-armed"


def test_repair_after_fire_requires_exact_census_row(tmp_path):
    db_path = failed_run_db(tmp_path, automation_id="automation-new",
                            name="repair-after.sqlite")
    children = [child_row(TARGET_A, note=provisional_retry_note())]
    state_path = sched_state(tmp_path, children=children)
    listing = [listing_row("automation-new", FIRE_MS,
                           "retry payload retry_origin=%s fire_lineage=retry"
                           % RETRY_ORIGIN_KEY)]
    repaired = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, listing, db_path=db_path,
        workspace_key=WORKSPACE, require_census=True)
    assert repaired["status"] == "repaired"


def test_repair_after_fire_missing_census_row_stays_unknown(tmp_path):
    db_path = failed_run_db(tmp_path, name="repair-no-row.sqlite")
    children = [child_row(TARGET_A, note=provisional_retry_note())]
    state_path = sched_state(tmp_path, children=children)
    listing = [listing_row("automation-new", FIRE_MS,
                           "retry payload retry_origin=%s fire_lineage=retry"
                           % RETRY_ORIGIN_KEY)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, listing, db_path=db_path,
        workspace_key=WORKSPACE, require_census=True)
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "census-row-missing"
    entry = json.loads(state_path.read_text(encoding="utf-8"))["children"][0]
    assert entry["automation_id"] is None


def test_repair_mismatched_evidence_retains_permit(tmp_path):
    children = [child_row(TARGET_A, note=provisional_retry_note())]
    state_path = sched_state(tmp_path, children=children)
    good_prompt = ("retry payload retry_origin=%s fire_lineage=retry"
                   % RETRY_ORIGIN_KEY)
    wrong_time = [listing_row("automation-new", LATE_FIRE_MS, good_prompt)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, wrong_time, require_census=False)
    assert result["status"] == mfo.UNKNOWN
    wrong_target = [listing_row("automation-new", FIRE_MS, good_prompt,
                                target=TARGET_B)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, wrong_target, require_census=False)
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "mismatched-target"
    wrong_prompt = [listing_row("automation-new", FIRE_MS,
                                "ordinary payload with no origin")]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, wrong_prompt, require_census=False)
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "mismatched-prompt"
    no_prompt = [listing_row("automation-new", FIRE_MS, None)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, no_prompt, require_census=False)
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "unavailable-prompt"
    entry = json.loads(state_path.read_text(encoding="utf-8"))["children"][0]
    assert entry["automation_id"] is None


def test_repair_ambiguous_join_stays_unknown(tmp_path):
    children = [child_row(TARGET_A, note=provisional_retry_note())]
    state_path = sched_state(tmp_path, children=children)
    good_prompt = ("retry payload retry_origin=%s fire_lineage=retry"
                   % RETRY_ORIGIN_KEY)
    listing = [listing_row("automation-new", FIRE_MS, good_prompt),
               listing_row("automation-other", FIRE_MS, good_prompt)]
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, listing, require_census=False)
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "ambiguous-listing-match"
    entry = json.loads(state_path.read_text(encoding="utf-8"))["children"][0]
    assert entry["automation_id"] is None


# --- runtime-local capacity reservation -------------------------------------


def test_capacity_two_distinct_targets_one_slot_last_held(tmp_path):
    # two of the three active-runtime slots are occupied: the first
    # distinct-target acquisition proceeds and the second is held with no
    # create (no permit row appended)
    workers = [child_row(TARGET_A, outcome="pending",
                         runtime_id=RUNTIME_LOCAL, session_id=SESSION_B),
               child_row(TARGET_B, outcome="pending",
                         runtime_id=RUNTIME_LOCAL, session_id=SESSION_C)]
    state_path = sched_state(tmp_path, children=list(workers))
    first = mfo.acquire_child_create_permit(
        state_path, "docs/history/plans/plan-c.md", "execute",
        RUNTIME_LOCAL, SESSION_A, FIRE_ISO, "ordinary",
        now_iso=NOW_ISO, live_worker_rows=[])
    assert first["status"] == "recorded"
    second = mfo.acquire_child_create_permit(
        state_path, "docs/history/plans/plan-d.md", "execute",
        RUNTIME_LOCAL, SESSION_A, FIRE_ISO, "ordinary",
        now_iso=NOW_ISO, live_worker_rows=[])
    assert second["status"] == mfo.UNKNOWN
    assert second["reason"] == "runtime-local-capacity-full"
    targets = [entry["target"] for entry in
               json.loads(state_path.read_text(encoding="utf-8"))["children"]]
    assert "docs/history/plans/plan-d.md" not in targets


def test_capacity_three_local_workers_block(tmp_path):
    workers = [
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_B},
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_C},
        {"runtime_id": RUNTIME_LOCAL, "session_id": "sess-four"},
    ]
    result = mfo.runtime_local_capacity([], workers, RUNTIME_LOCAL)
    assert result["count"] == 3
    assert result["admits"] is False


def test_capacity_other_runtime_rows_excluded_only_with_exact_identity():
    # one active session in the deciding runtime plus three pending workers
    # bound to other runtimes with exact identity leave the local count at
    # one and permit a dispatch
    workers = [
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_A},
        {"runtime_id": RUNTIME_OTHER, "session_id": SESSION_B},
        {"runtime_id": RUNTIME_THIRD, "session_id": SESSION_C},
        {"runtime_id": RUNTIME_OTHER, "session_id": "sess-other-2"},
    ]
    result = mfo.runtime_local_capacity([], workers, RUNTIME_LOCAL)
    assert result["count"] == 1
    assert result["admits"] is True
    # the same snapshot without exact identity stays conservative and blocks
    legacy = [
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_A},
        {"session_id": SESSION_B},
        {"runtime_id": RUNTIME_THIRD},
        {},
    ]
    result = mfo.runtime_local_capacity([], legacy, RUNTIME_LOCAL)
    assert result["count"] == 4
    assert result["admits"] is False


def test_capacity_permit_excluded_only_with_exact_row_identity():
    workers = [{"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_A}]
    matching_permit = child_row(
        TARGET_B, note=permit_note(claim_runtime=RUNTIME_OTHER,
                                   claim_session=SESSION_B))
    # the other-runtime permit corroborated by its exact row identity is
    # excluded from the deciding runtime's count
    corroborating = workers + [child_row(
        TARGET_B, outcome="pending", runtime_id=RUNTIME_OTHER,
        session_id=SESSION_B)]
    result = mfo.runtime_local_capacity([matching_permit], corroborating,
                                        RUNTIME_LOCAL)
    assert result["count"] == 1
    assert result["admits"] is True
    # without the corroborating row identity the permit counts conservatively
    result = mfo.runtime_local_capacity([matching_permit], workers,
                                        RUNTIME_LOCAL)
    assert result["count"] == 2
    assert result["admits"] is True


def test_capacity_overlapping_permit_counts_once():
    # two active local workers including one already represented by an
    # unresolved permit count two, so a distinct third reservation is
    # admitted while a fourth local worker blocks
    workers = [
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_A},
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_B},
    ]
    permit = child_row(TARGET_A, note=permit_note(claim_session=SESSION_A))
    result = mfo.runtime_local_capacity([permit], workers, RUNTIME_LOCAL)
    assert result["count"] == 2
    assert result["admits"] is True
    fourth = workers + [{"runtime_id": RUNTIME_LOCAL,
                         "session_id": "sess-fourth"}]
    result = mfo.runtime_local_capacity([permit], fourth, RUNTIME_LOCAL)
    assert result["count"] == 3
    assert result["admits"] is False


def test_capacity_mismatched_claim_session_cannot_transfer_ownership():
    workers = [
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_A},
        {"runtime_id": RUNTIME_LOCAL, "session_id": SESSION_B},
    ]
    # a permit claiming the first worker's slot under a mismatched session
    # id cannot transfer that ownership and counts as its own slot
    mismatched = child_row(TARGET_A, note=permit_note(claim_session="sess-x"))
    result = mfo.runtime_local_capacity([mismatched], workers, RUNTIME_LOCAL)
    assert result["count"] == 3
    assert result["admits"] is False
    # with the exact matching session id the permit deduplicates into the
    # represented worker's slot and the third reservation is admitted
    matched = child_row(TARGET_A, note=permit_note(claim_session=SESSION_A))
    result = mfo.runtime_local_capacity([matched], workers, RUNTIME_LOCAL)
    assert result["count"] == 2
    assert result["admits"] is True


# --- R8 state-machine regression cases --------------------------------------


def test_r8_case1_refusal_parks_marker_then_turn_two_discovers_and_discharges(
        tmp_path):
    # turn one: the retry create is refused while a different target owns
    # pending_dispatch; the keyed marker and the origin-keyed paired payload
    # persist without disturbing the existing park
    unrelated_payload = write_payload(tmp_path, "unrelated-park-payload.md",
                                      "unrelated park body")
    unrelated_bytes = unrelated_payload.read_bytes()
    state_path = sched_state(
        tmp_path,
        children=[child_row(TARGET_A, note=permit_note(fire_lineage="retry",
                                                       retry_origin=RETRY_ORIGIN_KEY))],
        pending_dispatch=park_entry(TARGET_B))
    result = mfo.finalize_child_refusal(
        state_path, TARGET_A, "execute", "quota-refused",
        now_iso=NOW_ISO, fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY,
        paired_payload_path="docs/tmp/retry-origin-pair.md")
    assert result["status"] == "parked"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    # the unrelated park is byte-for-byte unchanged
    assert state["pending_dispatch"] == park_entry(TARGET_B)
    assert unrelated_payload.read_bytes() == unrelated_bytes
    # the keyed marker is parked and points at the origin-keyed pair
    markers = [n["note"] for n in state["notes"]
               if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)]
    assert len(markers) == 1
    marker = mfo.parse_retry_marker(markers[0])
    assert marker["disposition"] == "parked"
    assert marker["payload_path"] == "docs/tmp/retry-origin-pair.md"
    # the permit is removed
    assert all(entry.get("note") is None or
               mfo.parse_permit_note(entry.get("note")) is None
               for entry in state["children"])
    # no permit row for the refused target remains pending
    assert mfo.unresolved_permit_for_target(state["children"], TARGET_A) is None

    # turn two: the parked marker is discovered without relying on
    # pending_dispatch, passes admission, and discharges exactly that retry;
    # the matching park stays set through the claimant run
    payload_copy = tmp_path / "docs" / "tmp" / "retry-origin-pair.md"
    payload_copy.parent.mkdir(parents=True, exist_ok=True)
    payload_copy.write_text("origin-keyed retry payload", encoding="utf-8")
    state2 = json.loads(state_path.read_text(encoding="utf-8"))
    state2["pending_dispatch"] = park_entry(TARGET_A)
    state_path.write_text(json.dumps(state2, indent=2), encoding="utf-8")
    claimed = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert claimed["status"] == "claimed"
    state3 = json.loads(state_path.read_text(encoding="utf-8"))
    # the matching park stays byte-for-byte through the claim; the
    # unrelated payload survives untouched
    assert state3["pending_dispatch"] == park_entry(TARGET_A)
    assert unrelated_payload.read_bytes() == unrelated_bytes
    # the marker is armed with null carrier and schedule, keeping the
    # recorded payload path; the paired copy survives the claim
    armed = [n["note"] for n in state3["notes"]
             if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)][0]
    parsed = mfo.parse_retry_marker(armed)
    assert parsed["disposition"] == "armed"
    assert parsed["carrier"] is None
    assert parsed["carrier_scheduled_at"] is None
    assert parsed["payload_path"] == "docs/tmp/retry-origin-pair.md"
    # the in-session child entry is recorded, the paired copy retained, and
    # the claimant row carries the intent join key
    in_session = [entry for entry in state3["children"]
                  if "(in-session)" in (entry.get("target") or "")]
    assert len(in_session) == 1
    assert in_session[0]["target"].startswith(TARGET_A)
    lineage = mfo.lineage_tokens(in_session[0].get("note"))
    assert lineage["state"] == "ok"
    assert lineage["fire_lineage"] == "retry"
    assert lineage["retry_origin"] == (ORIGIN_AUTO, FIRE_MS)
    assert payload_copy.exists()
    # completion-time finalization: clear only the matching park, null the
    # payload path, remove the paired copy only after the edit survives
    finalized = mfo.finalize_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, target=TARGET_A,
        payload_root=str(tmp_path))
    assert finalized["status"] == "finalized"
    assert finalized["park_cleared"] is True
    state4 = json.loads(state_path.read_text(encoding="utf-8"))
    assert state4["pending_dispatch"] is None
    armed2 = [n["note"] for n in state4["notes"]
              if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)][0]
    parsed2 = mfo.parse_retry_marker(armed2)
    assert parsed2["disposition"] == "armed"
    assert parsed2["payload_path"] is None
    assert not payload_copy.exists()
    # an unrelated park would have survived: a finalize naming a foreign
    # target clears nothing
    state4["pending_dispatch"] = park_entry(TARGET_B)
    state_path.write_text(json.dumps(state4, indent=2), encoding="utf-8")
    kept = mfo.finalize_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, target=TARGET_A,
        payload_root=str(tmp_path))
    assert kept["status"] == "finalized"
    assert kept["park_cleared"] is False
    state5 = json.loads(state_path.read_text(encoding="utf-8"))
    assert state5["pending_dispatch"] == park_entry(TARGET_B)


def test_r8_case4_claimant_row_survives_trim_under_unresolved_marker(
        tmp_path):
    """An unresolved retry marker keeps a terminal claimant row through a
    public append; finalizing the marker lets the next append release it."""
    claimant = {
        "automation_id": None, "kind": "execute",
        "target": TARGET_A + " (in-session)", "created_at": NOW_ISO,
        "requested_at": None, "fire_at": None, "quota_status": "ok",
        "outcome": "failed", "outcome_checked_at": NOW_ISO,
        "progress_mark": None, "resume_count": 0, "outcome_reason": None,
        "dispatch_plan_sha": None, "quota_signal": None,
        "note": "fire_lineage=retry|retry_origin=%s@%s"
                % (ORIGIN_AUTO, FIRE_MS),
        "worktree": None, "runtime_id": RUNTIME_LOCAL, "session_id": "s1",
    }
    fillers = [child_row("filler-%d" % i, outcome="pending")
               for i in range(20)]
    marker = marker_note(automation_id=ORIGIN_AUTO, scheduled_at=FIRE_MS,
                         disposition="armed", payload_path="pair.md")
    state_path = sched_state(
        tmp_path, children=fillers + [dict(claimant)],
        notes=[{"at": NOW_ISO, "note": marker}],
        pending_dispatch=park_entry(TARGET_A))

    appended = mfo.append_child_row(
        state_path, child_row("trigger-before-finalize", outcome="failed"),
        now_ms=BEYOND_SLOT_MS)
    assert appended["status"] == "appended", appended
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 22
    assert any(entry["target"] == claimant["target"]
               for entry in state["children"])

    finalized = mfo.finalize_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, target=TARGET_A,
        now_ms=BEYOND_SLOT_MS)
    assert finalized["status"] == "finalized", finalized
    assert finalized["park_cleared"] is True
    appended_after = mfo.append_child_row(
        state_path, child_row("trigger-after-finalize", outcome="failed"),
        now_ms=BEYOND_SLOT_MS)
    assert appended_after["status"] == "appended", appended_after
    state_after = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state_after["children"]) == 21
    assert not any(entry["target"] == claimant["target"]
                   for entry in state_after["children"])
    assert sum(entry["outcome"] == "pending"
               for entry in state_after["children"]) == 20


def test_r8_case2_owner_status_exact_echo_transfers_mismatched_echo_holds(
        tmp_path):
    children = [child_row(TARGET_A, note=permit_note(phase="before-create"))]
    state_path = sched_state(tmp_path, children=children)
    listing = []
    # a complete healthy ledger read showing no row at the expected fire
    db_path = build_db(tmp_path, name="owner-status.sqlite")
    # the provider receives and echoes the exact claim-session id with
    # terminal: the permit transfers
    exact = {"session_id": SESSION_A, "status": "terminal"}
    transferred = mfo.transfer_before_create_permit(
        state_path, TARGET_A, FIRE_MS, listing, db_path=db_path,
        workspace_key=WORKSPACE, provider_available=True,
        provider_result=exact, new_claim_runtime=RUNTIME_LOCAL,
        new_claim_session=SESSION_B, now_iso=NOW_ISO)
    assert transferred["status"] == "transferred"
    entry = mfo.unresolved_permit_for_target(
        json.loads(state_path.read_text(encoding="utf-8"))["children"], TARGET_A)
    permit = mfo.parse_permit_note(entry["note"])
    assert permit["claim_session"] == SESSION_B
    assert permit["phase"] == "before-create"
    # a different echoed id is a response-id mismatch: the permit holds and
    # no create follows
    state_path2 = sched_state(
        tmp_path, name="hold-state.json",
        children=[child_row(TARGET_A, note=permit_note(phase="before-create"))])
    mismatched = {"session_id": "sess-someone-else", "status": "terminal"}
    held = mfo.transfer_before_create_permit(
        state_path2, TARGET_A, FIRE_MS, listing, db_path=db_path,
        workspace_key=WORKSPACE, provider_available=True,
        provider_result=mismatched, new_claim_runtime=RUNTIME_LOCAL,
        new_claim_session=SESSION_B, now_iso=NOW_ISO)
    assert held["status"] == mfo.UNKNOWN
    assert held["reason"] == "response-id-mismatch"
    entry2 = mfo.unresolved_permit_for_target(
        json.loads(state_path2.read_text(encoding="utf-8"))["children"], TARGET_A)
    assert entry2 is not None
    assert mfo.parse_permit_note(entry2["note"])["claim_session"] == SESSION_A


def test_transfer_claim_identity_changed_under_the_lock_holds_no_write(
        tmp_path):
    # NF1: a transfer whose evidence was gathered against the pre-lock
    # claim identity must not steal the permit when a concurrent transfer
    # changed that identity before the locked mutate; the loser reports
    # claim-identity-changed with no write and the winner's identity stays
    # intact; an identical retry against the current identity still
    # transfers
    state_path = sched_state(
        tmp_path, children=[child_row(TARGET_A,
                                      note=permit_note(phase="before-create"))])
    listing = []
    db_path = build_db(tmp_path, name="identity-cas.sqlite")
    raw_a = state_path.read_bytes()
    winner = json.loads(raw_a.decode("utf-8"))
    winner["children"][0]["note"] = permit_note(
        phase="before-create", claim_runtime=RUNTIME_OTHER,
        claim_session=SESSION_B)
    raw_b = json.dumps(winner, indent=2).encode("utf-8") + b"\n"
    # NF6 (r2): the loser leg consumes exactly two reads (the evidence
    # read, then one locked read whose identity mismatch ends the edit
    # with no_write), so the staged list carries exactly those two and the
    # read count is pinned below
    staged = [(raw_a, json.loads(raw_a.decode("utf-8"))),
              (raw_b, json.loads(raw_b.decode("utf-8")))]
    exact_a = {"session_id": SESSION_A, "status": "terminal"}
    with mock.patch.object(mfo, "_load_state",
                           side_effect=staged) as staged_load:
        loser = mfo.transfer_before_create_permit(
            state_path, TARGET_A, FIRE_MS, listing, db_path=db_path,
            workspace_key=WORKSPACE, provider_available=True,
            provider_result=exact_a, new_claim_runtime=RUNTIME_LOCAL,
            new_claim_session=SESSION_C, now_iso=NOW_ISO)
    assert loser["status"] == mfo.UNKNOWN, loser
    assert loser["reason"] == "claim-identity-changed"
    assert loser["target"] == TARGET_A
    assert loser["no_write"] is True
    # the loser wrote nothing: the disk still carries the pre-race bytes
    assert state_path.read_bytes() == raw_a
    assert staged_load.call_count == 2
    # the concurrent winner's write lands on disk; the loser's evidence
    # stays stale against it
    state_path.write_bytes(raw_b)
    # an identical retry against the current identity still transfers
    exact_b = {"session_id": SESSION_B, "status": "terminal"}
    retry = mfo.transfer_before_create_permit(
        state_path, TARGET_A, FIRE_MS, listing, db_path=db_path,
        workspace_key=WORKSPACE, provider_available=True,
        provider_result=exact_b, new_claim_runtime=RUNTIME_LOCAL,
        new_claim_session=SESSION_C, now_iso=NOW_ISO)
    assert retry["status"] == "transferred", retry
    entry = mfo.unresolved_permit_for_target(
        json.loads(state_path.read_text(encoding="utf-8"))["children"],
        TARGET_A)
    assert mfo.parse_permit_note(entry["note"])["claim_session"] == SESSION_C


def test_r8_case3_permit_lifecycle_state_transitions(tmp_path):
    state_path = sched_state(tmp_path)
    recorded = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert recorded["status"] == "recorded"
    entry = json.loads(state_path.read_text(encoding="utf-8"))["children"][0]
    permit = mfo.parse_permit_note(entry["note"])
    # expected_fire_at equals the final requested schedule; the fire time and
    # automation id stay null while the permit is provisional
    assert permit["expected_fire_at"] == FIRE_ISO
    assert entry["fire_at"] is None
    assert entry["automation_id"] is None
    assert entry["outcome"] == "pending"
    assert permit["phase"] == "before-create"
    # immediately before the external create the phase flips atomically
    submitted = mfo.mark_permit_submitted(state_path, TARGET_A)
    assert submitted["status"] == "recorded"
    entry = json.loads(state_path.read_text(encoding="utf-8"))["children"][0]
    assert mfo.parse_permit_note(entry["note"])["phase"] == "create-submitted"
    # an ambiguous result retains create-submitted and permits no second
    # create for the same target
    again = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert again["status"] == mfo.UNKNOWN
    assert again["reason"] == "same-target-permit-unresolved"
    # verified success finalizes the row
    finalized = mfo.finalize_child_success(
        state_path, TARGET_A, AUTO_ID, FIRE_MS, FIRE_ISO,
        now_iso=NOW_ISO, mutation_session=SESSION_A)
    assert finalized["status"] == "finalized"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    entry = state["children"][0]
    assert entry["automation_id"] == AUTO_ID
    assert entry["fire_at"] == FIRE_ISO
    assert "mutation_session=%s" % SESSION_A in entry["note"]
    assert "fire_lineage=ordinary" in entry["note"]
    # refusal on a fresh target removes the permit and parks the target
    state_path3 = sched_state(tmp_path, name="refusal-state.json")
    recorded3 = mfo.acquire_child_create_permit(
        state_path3, TARGET_B, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert recorded3["status"] == "recorded"
    refused = mfo.finalize_child_refusal(
        state_path3, TARGET_B, "execute", "create-refused", now_iso=NOW_ISO,
        fire_lineage="ordinary")
    assert refused["status"] == "parked"
    state3 = json.loads(state_path3.read_text(encoding="utf-8"))
    assert state3["pending_dispatch"]["target"] == TARGET_B
    assert state3["decision_reason"]["execution"] == "create-refused"
    assert all(mfo.parse_permit_note(entry.get("note") or "") is None
               for entry in state3["children"])


def test_r8_case5_ambiguous_permit_holds_a_distinct_b_creates(tmp_path):
    children = [child_row(TARGET_A, note=permit_note(phase="create-submitted"))]
    state_path = sched_state(tmp_path, children=children)
    held = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_B,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert held["status"] == mfo.UNKNOWN
    assert held["reason"] == "same-target-permit-unresolved"
    distinct = mfo.acquire_child_create_permit(
        state_path, TARGET_B, "execute", RUNTIME_LOCAL, SESSION_B,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert distinct["status"] == "recorded"
    # same-target retry and ordinary Step 5 cannot both create: a second
    # permit for target B is refused while the first is unresolved
    second = mfo.acquire_child_create_permit(
        state_path, TARGET_B, "execute", RUNTIME_LOCAL, SESSION_B,
        FIRE_ISO, "retry", retry_origin=RETRY_ORIGIN_KEY, now_iso=NOW_ISO)
    assert second["status"] == mfo.UNKNOWN
    assert second["reason"] == "same-target-permit-unresolved"


def test_r8_case6_child_mutations_preserve_rows_above_old_cap(
        tmp_path):
    # A protected permit and every pending lane row survive an append above
    # the retired count cap.
    filler = [child_row("docs/history/plans/filler-%d.md" % index,
                        outcome="failed")
              for index in range(19)]
    permit = child_row(TARGET_A, note=permit_note())
    pending = child_row(TARGET_B, outcome="pending")
    state_path = sched_state(tmp_path, children=filler + [permit, pending])
    assert len(json.loads(state_path.read_text(encoding="utf-8"))["children"]) == 21
    result = mfo.append_child_row(
        state_path, child_row("docs/history/plans/extra.md", outcome="failed"),
        now_ms=ORIGIN_SLOT_NOW_MS)
    assert result["status"] == "appended"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 22
    assert mfo.unresolved_permit_for_target(state["children"], TARGET_A) is not None
    assert any(entry["target"] == TARGET_B and entry["outcome"] == "pending"
               for entry in state["children"])
    # A ledger with 20 protected entries still accepts another child.
    protected = [child_row("docs/history/plans/held-%d.md" % index,
                           outcome="pending") for index in range(19)]
    protected.append(child_row(TARGET_A, note=permit_note()))
    state_path2 = sched_state(tmp_path, children=protected,
                              name="saturated-state.json")
    deferred = mfo.append_child_row(
        state_path2, child_row("docs/history/plans/extra.md", outcome="failed"),
        now_ms=ORIGIN_SLOT_NOW_MS)
    assert deferred["status"] == "appended"
    assert len(json.loads(
        state_path2.read_text(encoding="utf-8"))["children"]) == 21


def test_children_append_preserves_live_rows_above_old_cap(
        tmp_path):
    # A later append does not evict any live row, even when the ledger grows
    # beyond the former count cap.
    live = [child_row("docs/history/plans/live-%d.md" % index,
                      outcome="pending", runtime_id=RUNTIME_OTHER,
                      session_id=SESSION_B) for index in range(21)]
    state_path = sched_state(tmp_path, children=live)
    result = mfo.append_child_row(
        state_path, child_row("docs/history/plans/extra.md", outcome="failed"),
        now_ms=ORIGIN_SLOT_NOW_MS)
    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 22
    assert {entry["target"] for entry in live}.issubset(
        {entry["target"] for entry in state["children"]})
    assert result["pruned_targets"] == []


def test_permit_creation_preserves_retry_reader_rows_above_old_cap(tmp_path):
    fixed_now_ms = FIRE_MS + 10_000
    fixed_now_iso = mfo.iso_from_epoch_ms(fixed_now_ms)
    retained = [
        child_row("retry-row-%d" % index,
                  automation_id="retry-auto-%d" % index,
                  fire_at=fixed_now_iso, created_at=fixed_now_iso,
                  outcome="failed", outcome_checked_at=fixed_now_iso,
                  note=ordinary_snapshot_note(expected_fire_at=fixed_now_iso))
        for index in range(21)
    ]
    state_path = sched_state(tmp_path, children=retained,
                             name="permit-over-old-cap.json")

    acquired = mfo.acquire_child_create_permit(
        state_path, TARGET_B, "execute", "runtime-new", "session-new",
        fixed_now_iso, "ordinary", now_iso=fixed_now_iso,
        now_ms=fixed_now_ms)

    assert acquired["status"] == "recorded", acquired
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 22
    assert {row["target"] for row in retained}.issubset(
        {row["target"] for row in state["children"]})
    assert mfo.unresolved_permit_for_target(
        state["children"], TARGET_B) is not None


def test_terminal_reader_window_uses_local_observation_stamp(tmp_path):
    # Fire time is already outside the retry reader window, while the local
    # observation stamp remains inside the terminal-event reader window.
    local_stamp_ms = FIRE_MS + 48 * 60 * 60 * 1000
    fire_at = mfo.iso_from_epoch_ms(FIRE_MS)
    checked_at = mfo.iso_from_epoch_ms(local_stamp_ms)
    terminal = child_row(
        TARGET_A, automation_id=AUTO_ID, fire_at=fire_at,
        created_at=NOW_ISO, outcome="failed", outcome_checked_at=checked_at,
        note=ordinary_snapshot_note(expected_fire_at=fire_at))
    fillers = [child_row("live-reader-%d" % index, outcome="pending")
               for index in range(20)]
    state_path = sched_state(tmp_path, children=fillers + [terminal],
                             name="terminal-local-window.json")

    result = mfo.append_child_row(
        state_path, child_row(TARGET_B, outcome="failed"),
        now_ms=local_stamp_ms + 24 * 60 * 60 * 1000)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert any(row["target"] == TARGET_A for row in state["children"])


def test_terminal_local_reader_window_releases_after_inclusive_endpoint(
        tmp_path):
    local_stamp_ms = FIRE_MS + 48 * 60 * 60 * 1000
    fire_at = mfo.iso_from_epoch_ms(FIRE_MS)
    checked_at = mfo.iso_from_epoch_ms(local_stamp_ms)
    terminal = child_row(
        TARGET_A, automation_id=AUTO_ID, fire_at=fire_at,
        created_at=NOW_ISO, outcome="failed", outcome_checked_at=checked_at,
        note=ordinary_snapshot_note(expected_fire_at=fire_at))
    fillers = [child_row("live-release-%d" % index, outcome="pending")
               for index in range(20)]
    state_path = sched_state(tmp_path, children=fillers + [terminal],
                             name="terminal-local-release.json")

    result = mfo.append_child_row(
        state_path, child_row(TARGET_B, outcome="failed"),
        now_ms=local_stamp_ms + 24 * 60 * 60 * 1000 + 1)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert not any(row["target"] == TARGET_A for row in state["children"])


@pytest.mark.parametrize("elapsed_ms", [-1, 0, 1])
def test_live_children_and_unresolved_permits_survive_24_hour_boundaries(
        tmp_path, elapsed_ms):
    fixed_now_ms = FIRE_MS + 24 * 60 * 60 * 1000 + elapsed_ms
    fixed_now_iso = mfo.iso_from_epoch_ms(fixed_now_ms)
    rows = [child_row("live-boundary-%d" % index,
                      fire_at=FIRE_ISO, outcome="pending")
            for index in range(20)]
    rows.append(child_row(
        TARGET_A, fire_at=FIRE_ISO, outcome="pending",
        note=permit_note(expected_fire_at=fixed_now_iso)))
    state_path = sched_state(tmp_path, children=rows,
                             name="live-boundary-%d.json" % elapsed_ms)

    result = mfo.append_child_row(
        state_path, child_row(TARGET_B, outcome="failed"),
        now_ms=fixed_now_ms)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 22
    assert {row["target"] for row in rows}.issubset(
        {row["target"] for row in state["children"]})


def test_missing_outcome_remains_until_adjudicated(tmp_path):
    unresolved = child_row(TARGET_A, outcome=None, fire_at=None,
                           outcome_checked_at=None)
    live = [child_row("missing-outcome-live-%d" % index, outcome="pending")
            for index in range(20)]
    state_path = sched_state(tmp_path, children=live + [unresolved],
                             name="missing-outcome-retained.json")

    result = mfo.append_child_row(
        state_path, child_row(TARGET_B, outcome="failed"), now_ms=BEYOND_SLOT_MS)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert any(row["target"] == TARGET_A and row["outcome"] is None
               for row in state["children"])


def test_unparseable_fire_time_does_not_prevent_release_without_other_reader(
        tmp_path):
    expired = child_row(TARGET_A, fire_at="not-a-fire-time", outcome="failed",
                        outcome_checked_at=mfo.iso_from_epoch_ms(FIRE_MS))
    second_expired = child_row(
        TARGET_B, fire_at="not-a-fire-time", outcome="failed",
        outcome_checked_at=mfo.iso_from_epoch_ms(FIRE_MS))
    live = [child_row("unparseable-live-%d" % index, outcome="pending")
            for index in range(19)]
    state_path = sched_state(tmp_path,
                             children=live + [expired, second_expired],
                             name="unparseable-release.json")

    result = mfo.append_child_row(
        state_path, child_row("trigger-release", outcome="failed"),
        now_ms=BEYOND_SLOT_MS)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert not any(row["target"] in {TARGET_A, TARGET_B}
                   for row in state["children"])


def test_unsupported_numeric_fire_time_is_retained_and_mutation_succeeds(
        tmp_path, monkeypatch):
    unsupported = child_row(
        TARGET_A, automation_id=AUTO_ID, fire_at=123.5, outcome="failed",
        outcome_checked_at=None)
    state_path = sched_state(tmp_path, children=[unsupported],
                             name="unsupported-numeric-fire.json")
    unavailable_db = tmp_path / "absent-task-index.sqlite"
    monkeypatch.setattr(mfo, "resolve_db_path",
                        lambda *_a, **_k: unavailable_db)
    assert mfo.resolve_db_path() == unavailable_db
    assert mfo._parse_ts_ms(123.5) is None

    result = mfo.append_child_row(
        state_path, child_row(TARGET_B, outcome="failed"), now_ms=BEYOND_SLOT_MS)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    retained = next(row for row in state["children"]
                    if row["target"] == TARGET_A)
    assert retained["fire_at"] == 123.5
    assert retained["outcome"] == "failed"
    assert retained["outcome_checked_at"] is None


def test_unparseable_fire_time_stamps_readable_event_then_releases_after_window(
        tmp_path, monkeypatch):
    unresolved = child_row(
        TARGET_A, automation_id=AUTO_ID, fire_at="not-a-fire-time",
        outcome="failed", outcome_checked_at=None)
    unresolved["runtime_id"] = "zcode"
    live = [child_row("unresolved-event-live-%d" % index, outcome="pending")
            for index in range(20)]
    state_path = sched_state(tmp_path, children=live + [unresolved],
                             name="unparseable-fire-unresolved.json")
    unavailable_db = tmp_path / "task-index-unavailable.sqlite"
    assert mfo._task_index_terminal_event_ms(unresolved, unavailable_db) is None

    event_ms = FIRE_MS + 36 * 60 * 60 * 1000
    result = mfo.append_child_row(
        state_path, child_row("trigger-unresolved-event", outcome="failed"),
        now_ms=event_ms - 1, db_path=unavailable_db)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    retained = next(row for row in state["children"]
                    if row["target"] == TARGET_A)
    assert retained["outcome"] == "failed"
    assert retained["fire_at"] == "not-a-fire-time"
    assert retained["outcome_checked_at"] is None

    db_path = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, event_ms,
                      dispatch_status="failed_to_dispatch", attempts=1)],
        name="unparseable-fire-readable-event.sqlite")
    assert mfo._task_index_terminal_event_ms(unresolved, db_path) == event_ms

    observed = mfo.append_child_row(
        state_path, child_row("trigger-readable-event", outcome="failed"),
        now_ms=event_ms - 1, db_path=db_path)
    assert observed["status"] == "appended", observed
    state = json.loads(state_path.read_text(encoding="utf-8"))
    stamped = next(row for row in state["children"]
                   if row["target"] == TARGET_A)
    assert stamped["fire_at"] == "not-a-fire-time"
    assert stamped["outcome_checked_at"] == mfo.iso_from_epoch_ms(event_ms)

    at_boundary = mfo.append_child_row(
        state_path, child_row("trigger-local-boundary", outcome="failed"),
        now_ms=event_ms + 24 * 60 * 60 * 1000)
    assert at_boundary["status"] == "appended", at_boundary
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert any(row["target"] == TARGET_A and
               row["outcome_checked_at"] == mfo.iso_from_epoch_ms(event_ms)
               for row in state["children"])

    after_window = mfo.append_child_row(
        state_path, child_row("trigger-local-release", outcome="failed"),
        now_ms=event_ms + 24 * 60 * 60 * 1000 + 1)
    assert after_window["status"] == "appended", after_window
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert not any(row["target"] == TARGET_A for row in state["children"])


def test_unparseable_fire_time_keeps_row_when_event_lookup_is_ambiguous(
        tmp_path, monkeypatch):
    unresolved = child_row(
        TARGET_A, automation_id=AUTO_ID, fire_at="not-a-fire-time",
        outcome="failed", outcome_checked_at=None)
    live = [child_row("ambiguous-event-live-%d" % index, outcome="pending")
            for index in range(20)]
    state_path = sched_state(tmp_path, children=live + [unresolved],
                             name="unparseable-fire-ambiguous.json")
    event_ms = FIRE_MS + 36 * 60 * 60 * 1000
    db_path = build_db(
        tmp_path,
        runs=[
            run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, event_ms,
                    dispatch_status="failed_to_dispatch", attempts=1),
            run_row(AUTO_ID, FIRE_MS + 60_000, "failed", SESSION_ID,
                    event_ms + 60_000,
                    dispatch_status="failed_to_dispatch", attempts=1),
        ],
        name="unparseable-fire-ambiguous-events.sqlite")
    monkeypatch.setattr(mfo, "resolve_db_path", lambda *_a, **_k: db_path)
    assert mfo._task_index_terminal_event_ms(unresolved) is None

    result = mfo.append_child_row(
        state_path, child_row("trigger-ambiguous-event", outcome="failed"),
        now_ms=event_ms)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    retained = next(row for row in state["children"]
                    if row["target"] == TARGET_A)
    assert retained["outcome"] == "failed"
    assert retained["fire_at"] == "not-a-fire-time"
    assert retained["outcome_checked_at"] is None


@pytest.mark.parametrize("event_field", ["updated_at", "created_at"])
def test_unparseable_fire_time_is_retained_after_observed_terminal_event(
        tmp_path, event_field):
    # A mapped terminal task-index event is recorded locally. Once the
    # event is observed, retention uses that local stamp even though the
    # row's fire_at cannot supply retry lineage.
    event_ms = FIRE_MS + 36 * 60 * 60 * 1000
    terminal_run = list(run_row(
        AUTO_ID, FIRE_MS, "failed", SESSION_ID, event_ms,
        dispatch_status="failed_to_dispatch", attempts=1))
    if event_field == "created_at":
        terminal_run[10] = event_ms
        terminal_run[11] = "unparseable-updated-at"
    db_path = build_db(
        tmp_path, runs=[tuple(terminal_run)],
        name="unparseable-fire-terminal-event.sqlite")
    observed = mfo.read_fire_outcome(
        db_path, AUTO_ID, FIRE_MS, WORKSPACE)
    assert observed["status"] == "terminal", observed
    if event_field == "updated_at":
        terminal_event_ms = observed["updated_at"]
    else:
        conn = sqlite3.connect(str(db_path))
        created_at = conn.execute(
            "SELECT created_at FROM automation_runs WHERE automation_id = ?"
            " AND scheduled_at = ?", (AUTO_ID, FIRE_MS)).fetchone()[0]
        conn.close()
        terminal_event_ms = created_at
    assert terminal_event_ms == event_ms

    entry = child_row(
        TARGET_A, automation_id=AUTO_ID, fire_at="not-a-fire-time",
        created_at=NOW_ISO, outcome="pending")
    live = [child_row("observed-live-%d" % index, outcome="pending")
            for index in range(20)]
    state_path = sched_state(tmp_path, children=live + [entry],
                             name="unparseable-fire-observed.json")
    selector = {key: entry[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {"outcome": "pending", "outcome_checked_at": None,
                "progress_mark": None}
    recorded = _run_record_child_outcome_cli(
        tmp_path, state_path, selector, expected,
        {"outcome": "failed", "outcome_reason": "terminal-event",
         "task_index_terminal_ms": terminal_event_ms}, event_ms - 1)
    assert recorded.returncode == 0, recorded.stderr + recorded.stdout

    retained = mfo.append_child_row(
        state_path, child_row("trigger-retain-observed", outcome="failed"),
        now_ms=event_ms + 24 * 60 * 60 * 1000)
    assert retained["status"] == "appended", retained
    at_boundary = json.loads(state_path.read_text(encoding="utf-8"))
    assert any(row["target"] == TARGET_A and
               row["outcome_checked_at"] ==
               mfo.iso_from_epoch_ms(event_ms)
               for row in at_boundary["children"])
    after_window = mfo.append_child_row(
        state_path, child_row("trigger-release-observed", outcome="failed"),
        now_ms=event_ms + 24 * 60 * 60 * 1000 + 1)
    assert after_window["status"] == "appended", after_window
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert not any(row["target"] == TARGET_A for row in state["children"])


def test_unstamped_outcome_cleanup_uses_created_at_fallback(
        tmp_path, monkeypatch):
    event_ms = FIRE_MS + 36 * 60 * 60 * 1000
    terminal_run = list(run_row(
        AUTO_ID, FIRE_MS, "failed", SESSION_ID, "unparseable-updated-at",
        dispatch_status="failed_to_dispatch", attempts=1))
    terminal_run[10] = event_ms
    db_path = build_db(
        tmp_path, runs=[tuple(terminal_run)],
        name="unstamped-created-at-fallback.sqlite")
    entry = child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                      outcome="pending")
    entry["runtime_id"] = "zcode"
    state_path = sched_state(
        tmp_path, children=[entry], name="unstamped-created-at-fallback.json")
    selector = {key: entry[key] for key in
                ("target", "automation_id", "fire_at", "created_at")}
    expected = {key: entry[key] for key in
                ("outcome", "outcome_checked_at", "progress_mark")}
    recorded = _run_record_child_outcome_cli(
        tmp_path, state_path, selector, expected,
        {"outcome": "failed", "outcome_reason": "terminal-event"},
        event_ms - 1)
    assert recorded.returncode == 0, recorded.stderr + recorded.stdout
    assert json.loads(state_path.read_text(encoding="utf-8"))["children"][0][
        "outcome_checked_at"] is None

    first = mfo.append_child_row(
        state_path, child_row("trigger-fallback-stamp", outcome="failed"),
        now_ms=event_ms - 1, db_path=db_path)
    assert first["status"] == "appended", first
    state = json.loads(state_path.read_text(encoding="utf-8"))
    stamped = next(row for row in state["children"]
                   if row["target"] == TARGET_A)
    assert stamped["outcome_checked_at"] == mfo.iso_from_epoch_ms(event_ms)

    boundary = mfo.append_child_row(
        state_path, child_row("trigger-fallback-boundary", outcome="failed"),
        now_ms=event_ms + 24 * 60 * 60 * 1000, db_path=db_path)
    assert boundary["status"] == "appended", boundary
    at_boundary = json.loads(state_path.read_text(encoding="utf-8"))
    assert any(row["target"] == TARGET_A for row in at_boundary["children"])

    released = mfo.append_child_row(
        state_path, child_row("trigger-fallback-release", outcome="failed"),
        now_ms=event_ms + 24 * 60 * 60 * 1000 + 1)
    assert released["status"] == "appended", released
    after_window = json.loads(state_path.read_text(encoding="utf-8"))
    assert not any(row["target"] == TARGET_A
                   for row in after_window["children"])


def test_terminal_in_session_rows_without_task_index_evidence_release(
        tmp_path):
    terminal_rows = [
        child_row(TARGET_A + " (in-session)", kind="execute",
                  outcome="failed", fire_at=None,
                  outcome_checked_at=mfo.iso_from_epoch_ms(FIRE_MS)),
        child_row(TARGET_B + " (in-session)", kind="execute",
                  outcome="failed", fire_at=None, outcome_checked_at=None),
    ]
    live = [child_row("in-session-live-%d" % index, outcome="pending")
            for index in range(19)]
    state_path = sched_state(tmp_path, children=live + terminal_rows,
                             name="terminal-in-session-release.json")

    result = mfo.append_child_row(
        state_path, child_row("trigger-in-session-release", outcome="failed"),
        now_ms=BEYOND_SLOT_MS)

    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert not any("(in-session)" in row["target"]
                   for row in state["children"])


def test_child_permit_and_retry_mutations_allow_more_than_twenty_rows(tmp_path):
    # The permit and in-session retry mutation paths share the lifecycle
    # behavior: append a protected row without a global array-size deferral.
    live = [child_row("docs/history/plans/live-%d.md" % index,
                      outcome="pending", runtime_id=RUNTIME_OTHER,
                      session_id=SESSION_B) for index in range(21)]
    state_path = sched_state(tmp_path, children=live)
    acquired = mfo.acquire_child_create_permit(
        state_path, TARGET_B, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO, now_ms=ORIGIN_SLOT_NOW_MS)
    assert acquired["status"] == "recorded", acquired
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 22
    assert {entry["target"] for entry in live}.issubset(
        {entry["target"] for entry in state["children"]})
    assert mfo.unresolved_permit_for_target(state["children"],
                                            TARGET_B) is not None
    # through the in-session discharge claim site
    state_path2, payload = parked_state(tmp_path, TARGET_A, "pair-trim.md")
    state2 = json.loads(state_path2.read_text(encoding="utf-8"))
    state2["children"] = json.loads(json.dumps(live))
    state_path2.write_text(json.dumps(state2, indent=2) + "\n",
                           encoding="utf-8")
    claimed = mfo.claim_parked_retry_discharge(
        state_path2, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_B, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert claimed["status"] == "claimed", claimed
    state3 = json.loads(state_path2.read_text(encoding="utf-8"))
    assert len(state3["children"]) == 22
    assert {entry["target"] for entry in live}.issubset(
        {entry["target"] for entry in state3["children"]})


def test_r8_case7_guard_trace_then_ordinary_refusal_park_rules(tmp_path):
    # the ordered fixed-guard/admission trace is recorded before permit
    # acquisition: derivation reports precede the acquire call
    member = {"automation_id": ORIGIN_AUTO, "scheduled_at": FIRE_MS,
              "outcome": "failed", "eligible": True, "class": "eligible"}
    children = [child_row(TARGET_A, automation_id=ORIGIN_AUTO,
                          fire_at=FIRE_ISO, outcome="failed",
                          note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")), [member],
        ORIGIN_SLOT_NOW_MS)
    assert derived["selected"]["automation_id"] == ORIGIN_AUTO
    assert [(r["decision"], r["reason"]) for r in derived["reports"]] == [
        ("candidate", "oldest-eligible")]
    # fresh ordinary refusal with an empty pending_dispatch parks the target
    acquired = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert acquired["status"] == "recorded"
    refused = mfo.finalize_child_refusal(
        state_path, TARGET_A, "execute", "fresh-ordinary-refused",
        now_iso=NOW_ISO, fire_lineage="ordinary")
    assert refused["status"] == "parked"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["pending_dispatch"]["target"] == TARGET_A
    assert state["decision_reason"]["execution"] == "fresh-ordinary-refused"
    # with an unrelated occupied park the refusal preserves the foreign park
    # byte-for-byte, keeps the popped execution target in the queue, and
    # records the exact refusal reason
    foreign = park_entry(TARGET_B, note="quota-pause-resume")
    state_path2 = sched_state(tmp_path, name="foreign-park-state.json",
                              pending_dispatch=foreign)
    acquired2 = mfo.acquire_child_create_permit(
        state_path2, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert acquired2["status"] == "recorded"
    refused2 = mfo.finalize_child_refusal(
        state_path2, TARGET_A, "execute", "foreign-park-refused",
        now_iso=NOW_ISO, fire_lineage="ordinary", popped_from_queue=True)
    assert refused2["status"] == "queued"
    state2 = json.loads(state_path2.read_text(encoding="utf-8"))
    assert state2["pending_dispatch"] == foreign
    assert state2["execution_queue"] == [TARGET_A]
    assert state2["decision_reason"]["execution"] == "foreign-park-refused"


# --- retention saturation ---------------------------------------------------


def _marker_notes(count, now_ms, disposition="armed", payload_path=None,
                  oldest_offset_ms=25 * 60 * 60 * 1000):
    """Prunable markers: origin fires beyond the 24-hour slot, null
    carrier, nothing parked. ``oldest_offset_ms`` is the oldest stamp; the
    rest are newer in one-minute steps, so the list's LAST marker is the
    single victim an append would prune."""
    notes = []
    for index in range(count):
        scheduled = now_ms - oldest_offset_ms + index * 60_000
        notes.append({"at": NOW_ISO, "note": marker_note(
            automation_id="automation-old-%d" % index,
            scheduled_at=scheduled, disposition=disposition,
            payload_path=payload_path)})
    return notes


def test_marker_retention_saturated_when_origin_still_in_slot(tmp_path):
    # the single would-be victim carries a non-null carrier whose successor
    # fire is still inside its own 24-hour slot: the append holds before
    # any side effect
    notes = _marker_notes(29, ORIGIN_SLOT_NOW_MS)
    notes.insert(0, {"at": NOW_ISO, "note": marker_note(
        automation_id="automation-protected",
        scheduled_at=ORIGIN_SLOT_NOW_MS - 26 * 60 * 60 * 1000,
        disposition="armed", carrier="automation-successor",
        carrier_scheduled_at=ORIGIN_SLOT_NOW_MS)})
    block = mfo.marker_retention_block(notes, ORIGIN_SLOT_NOW_MS)
    assert block is not None
    assert block["reason"] == "marker-retention-saturated"
    assert any("automation-protected" in victim for victim in block["victims"])


def test_marker_retention_saturated_for_invalid_or_parked_victims(tmp_path):
    # a missing origin scheduled_at protects a victim
    notes = _marker_notes(29, ORIGIN_SLOT_NOW_MS)
    notes.insert(0, {"at": NOW_ISO,
                     "note": "carrier-retry-arm|automation_id=automation-bad|"
                             "scheduled_at=not-a-number|disposition=armed|"
                             "carrier=null|carrier_scheduled_at=null|"
                             "payload_path=null"})
    block = mfo.marker_retention_block(notes, ORIGIN_SLOT_NOW_MS)
    assert block is not None
    assert block["reason"] == "marker-retention-saturated"
    # a parked payload still required for discharge protects too
    notes = _marker_notes(29, ORIGIN_SLOT_NOW_MS)
    notes.insert(0, {"at": NOW_ISO, "note": marker_note(
        automation_id="automation-parked",
        scheduled_at=ORIGIN_SLOT_NOW_MS - 26 * 60 * 60 * 1000,
        disposition="parked", payload_path="docs/tmp/pair.md")})
    block = mfo.marker_retention_block(notes, ORIGIN_SLOT_NOW_MS)
    assert block is not None


def test_marker_retention_proceeds_when_victims_are_safe(tmp_path):
    # every victim is beyond its own slot, carries no carrier, and parks
    # nothing, so the newest-30 prune is safe and no hold fires
    notes = _marker_notes(30, ORIGIN_SLOT_NOW_MS)
    block = mfo.marker_retention_block(notes, ORIGIN_SLOT_NOW_MS)
    assert block is None


def test_retry_refusal_holds_before_park_when_retention_saturated(tmp_path):
    notes = _marker_notes(29, ORIGIN_SLOT_NOW_MS)
    notes.insert(0, {"at": NOW_ISO, "note": marker_note(
        automation_id="automation-parked",
        scheduled_at=ORIGIN_SLOT_NOW_MS - 26 * 60 * 60 * 1000,
        disposition="parked", payload_path="docs/tmp/pair.md")})
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_A, note=permit_note(fire_lineage="retry",
                                                       retry_origin=RETRY_ORIGIN_KEY))])
    result = mfo.finalize_child_refusal(
        state_path, TARGET_A, "execute", "quota-refused", now_iso=NOW_ISO,
        fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY,
        paired_payload_path="docs/tmp/pair.md", now_ms=ORIGIN_SLOT_NOW_MS)
    assert result["status"] == "held"
    assert result["reason"] == "marker-retention-saturated"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["pending_dispatch"] is None
    assert len(state["notes"]) == 30  # no marker write, no prune


def test_retry_refusal_holds_when_stale_stamp_candidate_lands_in_own_slice(
        tmp_path):
    # NF1 (r2): 30 proven-safe markers and a retry origin stamping OLDER
    # than every retained stamp: the candidate falls into its own prune
    # slice, so the hold fires before any write and the notes array stays
    # byte-identical (no over-cap residue, no self-pruned decision marker);
    # a fresh-stamping candidate on the same fixture still records and
    # prunes the oldest victim as today
    stale_now_ms = FIRE_MS + 30 * 60 * 60 * 1000
    notes = _marker_notes(30, stale_now_ms)
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_A, note=permit_note(fire_lineage="retry",
                                                       retry_origin=RETRY_ORIGIN_KEY))])
    result = mfo.finalize_child_refusal(
        state_path, TARGET_A, "execute", "quota-refused", now_iso=NOW_ISO,
        fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY,
        paired_payload_path="docs/tmp/pair.md", now_ms=stale_now_ms)
    assert result["status"] == "held", result
    assert result["reason"] == "marker-retention-saturated"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["notes"] == notes  # no append, no prune
    assert state["pending_dispatch"] is None
    # a fresh-stamping origin on the same fixture records and prunes the
    # oldest victim, the appended marker kept (the path stays as today)
    fresh_origin = "%s@%s" % (ORIGIN_AUTO, stale_now_ms - 60_000)
    state_path2 = sched_state(
        tmp_path, name="fresh-candidate-state.json",
        notes=_marker_notes(30, stale_now_ms),
        children=[child_row(TARGET_A, note=permit_note(
            fire_lineage="retry", retry_origin=fresh_origin))])
    result2 = mfo.finalize_child_refusal(
        state_path2, TARGET_A, "execute", "quota-refused", now_iso=NOW_ISO,
        fire_lineage="retry", retry_origin=fresh_origin,
        paired_payload_path="docs/tmp/pair.md", now_ms=stale_now_ms)
    assert result2["status"] == "parked", result2
    state2 = json.loads(state_path2.read_text(encoding="utf-8"))
    markers = [n["note"] for n in state2["notes"]
               if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)]
    assert len(markers) == 30
    assert any("automation_id=%s|" % ORIGIN_AUTO in text
               and "scheduled_at=%d|" % (stale_now_ms - 60_000) in text
               for text in markers), "fresh candidate marker missing"
    assert not any("automation_id=automation-old-0|" in text
                   for text in markers), "oldest victim not pruned"


def _saturated_marker_notes():
    """The refusal-site saturation fixture mirrored for the other
    ``marker_retention_block`` sites: 29 proven-safe markers plus one
    protected parked payload victim as the oldest entry."""
    notes = _marker_notes(29, ORIGIN_SLOT_NOW_MS)
    notes.insert(0, {"at": NOW_ISO, "note": marker_note(
        automation_id="automation-parked",
        scheduled_at=ORIGIN_SLOT_NOW_MS - 26 * 60 * 60 * 1000,
        disposition="parked", payload_path="docs/tmp/pair.md")})
    return notes


def test_acquire_permit_holds_when_marker_retention_saturated(tmp_path):
    # NF3: the acquire site's retention hold is wired: 29 proven-safe
    # markers plus one protected victim hold the permit before any write
    notes = _saturated_marker_notes()
    state_path = sched_state(tmp_path, notes=notes)
    before = state_path.read_bytes()
    result = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "retry", retry_origin=RETRY_ORIGIN_KEY,
        now_iso=NOW_ISO, now_ms=ORIGIN_SLOT_NOW_MS)
    assert result["status"] == "held", result
    assert result["reason"] == "marker-retention-saturated"
    assert state_path.read_bytes() == before


def test_acquire_permit_prevent_reading_refuses_standing_same_target_park(
        tmp_path):
    # NF4 (r2): the contract-cited prevent arm (the initial retry claim's
    # same_target_park="prevent" reading over the successor's standing
    # park): unknown with the exact refusal reason, no write, and the
    # state stays byte-identical; the default preserve reading on the same
    # fixture records the permit (an ordinary create for the parked target
    # remains its own sanctioned discharge path)
    state_path = sched_state(tmp_path, pending_dispatch=park_entry(TARGET_A))
    before = state_path.read_bytes()
    prevented = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "retry", retry_origin=RETRY_ORIGIN_KEY,
        now_iso=NOW_ISO, now_ms=ORIGIN_SLOT_NOW_MS,
        same_target_park="prevent")
    assert prevented["status"] == mfo.UNKNOWN, prevented
    assert prevented["reason"] == "same-target-park-prevents-claim"
    assert prevented["no_write"] is True
    assert state_path.read_bytes() == before
    preserved = mfo.acquire_child_create_permit(
        state_path, TARGET_A, "execute", RUNTIME_LOCAL, SESSION_A,
        FIRE_ISO, "retry", retry_origin=RETRY_ORIGIN_KEY,
        now_iso=NOW_ISO, now_ms=ORIGIN_SLOT_NOW_MS)
    assert preserved["status"] == "recorded", preserved


def test_finalize_success_holds_when_marker_retention_saturated(tmp_path):
    # NF3: the success-finalize site's retention hold is wired with the
    # same fixture: the whole edit holds before any write
    notes = _saturated_marker_notes()
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_B, note=permit_note(
            fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY))])
    before = state_path.read_bytes()
    result = mfo.finalize_child_success(
        state_path, TARGET_B, "automation-new", LATE_FIRE_MS,
        mfo.iso_from_epoch_ms(LATE_FIRE_MS), now_iso=NOW_ISO,
        now_ms=ORIGIN_SLOT_NOW_MS)
    assert result["status"] == "held", result
    assert result["reason"] == "marker-retention-saturated"
    assert result["victims"]
    assert state_path.read_bytes() == before


def test_repair_holds_when_marker_retention_saturated(tmp_path):
    # NF3: the lost-finalization repair site's retention hold is wired
    # with the same fixture: the repair holds before any write
    notes = _saturated_marker_notes()
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_A, note=provisional_retry_note())])
    listing = [listing_row("automation-new", FIRE_MS,
                           "retry payload retry_origin=%s fire_lineage=retry"
                           % RETRY_ORIGIN_KEY)]
    before = state_path.read_bytes()
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, listing, require_census=False,
        now_ms=ORIGIN_SLOT_NOW_MS)
    assert result["status"] == "held", result
    assert result["reason"] == "marker-retention-saturated"
    assert state_path.read_bytes() == before


def test_finalize_success_holds_when_stale_stamp_candidate_lands_in_own_slice(
        tmp_path):
    # R3-M1: the success site's candidate_stamp wiring: 30 proven-safe
    # markers all stamped NEWER than the permit's origin stamp put the
    # appended finalize marker's stale candidate into its own prune
    # slice, so the hold fires before any write and the notes array
    # stays byte-identical (no self-pruned decision marker, no over-cap
    # residue)
    stale_now_ms = FIRE_MS + 30 * 60 * 60 * 1000
    notes = _marker_notes(30, stale_now_ms)
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_B, note=permit_note(
            fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY))])
    before = state_path.read_bytes()
    result = mfo.finalize_child_success(
        state_path, TARGET_B, "automation-new", LATE_FIRE_MS,
        mfo.iso_from_epoch_ms(LATE_FIRE_MS), now_iso=NOW_ISO,
        now_ms=stale_now_ms)
    assert result["status"] == "held", result
    assert result["reason"] == "marker-retention-saturated"
    assert result["no_write"] is True
    assert result["victims"] == []
    assert state_path.read_bytes() == before


def test_repair_holds_when_stale_stamp_candidate_lands_in_own_slice(tmp_path):
    # R3-M1: the repair site's candidate_stamp wiring, the same fixture
    # shape: 30 proven-safe markers all stamped NEWER than the child-note
    # snapshot's origin stamp hold the repair before any write, the notes
    # array byte-identical
    stale_now_ms = FIRE_MS + 30 * 60 * 60 * 1000
    notes = _marker_notes(30, stale_now_ms)
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_A, note=permit_note(
            fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY))])
    listing = [listing_row("automation-new", FIRE_MS,
                           "retry payload retry_origin=%s fire_lineage=retry"
                           % RETRY_ORIGIN_KEY)]
    before = state_path.read_bytes()
    result = mfo.repair_child_automation_id(
        state_path, TARGET_A, FIRE_MS, listing, require_census=False,
        now_ms=stale_now_ms)
    assert result["status"] == "held", result
    assert result["reason"] == "marker-retention-saturated"
    assert result["no_write"] is True
    assert state_path.read_bytes() == before


def test_success_finalize_append_prunes_marker_newest_30(tmp_path):
    # 30 proven-safe markers plus a success finalize: the append prunes to
    # the newest 30 exactly like the refusal path, evicting the oldest
    # marker, so writer-produced state never sits over the cap the
    # verifier flags
    notes = _marker_notes(30, BEYOND_SLOT_MS)
    state_path = sched_state(
        tmp_path, notes=notes,
        children=[child_row(TARGET_B, note=permit_note(
            fire_lineage="retry", retry_origin=RETRY_ORIGIN_KEY))])
    result = mfo.finalize_child_success(
        state_path, TARGET_B, "automation-new", LATE_FIRE_MS,
        mfo.iso_from_epoch_ms(LATE_FIRE_MS), now_iso=NOW_ISO,
        now_ms=BEYOND_SLOT_MS)
    assert result["status"] == "finalized"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    armed = [n["note"] for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)]
    assert len(armed) == 30
    assert any("automation_id=%s|" % ORIGIN_AUTO in text for text in armed)
    assert not any("automation_id=automation-old-0|" in text
                   for text in armed), "oldest marker not evicted"
    assert any("automation_id=automation-old-29|" in text for text in armed)


# --- zero-turn exit observer ------------------------------------------------


def test_zero_turn_exit_note_written_once_and_never_duplicated(tmp_path):
    zero_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, "error")], messages=[],
        name="zero-store.sqlite")
    db_path = failed_run_db(tmp_path, name="zero-turn.sqlite")
    state_path = sched_state(tmp_path)
    first = mfo.observe_zero_turn_exit(
        db_path, str(zero_store), state_path, AUTO_ID, FIRE_MS, WORKSPACE,
        now_iso=NOW_ISO)
    assert first["status"] == "recorded"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 1
    fields = mfo.parse_carrier_exit_note(exits[0]["note"])
    assert fields["automation_id"] == AUTO_ID
    assert fields["scheduled_at"] == str(FIRE_MS)
    assert fields["outcome"] == "no-op"
    # a repeated survey does not duplicate the keyed note
    repeat = mfo.observe_zero_turn_exit(
        db_path, str(zero_store), state_path, AUTO_ID, FIRE_MS, WORKSPACE,
        now_iso=NOW_ISO)
    assert repeat["status"] == "unchanged"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 1


def test_zero_turn_observer_reads_canonical_silent_death_store_shape(tmp_path):
    # F2: the canonical zero-turn death shape (the session store's
    # last_outcome never written, zero content-bearing records) demotes
    # read_fire_outcome's corroboration; the observer treats that demotion
    # (observed ledger outcome failed, message_count 0) as its positive
    # zero-turn evidence and the keyed no-op note lands
    silent_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, None)], messages=[],
        name="silent-store.sqlite")
    db_path = failed_run_db(tmp_path, name="silent-death.sqlite")
    state_path = sched_state(tmp_path)
    result = mfo.observe_zero_turn_exit(
        db_path, str(silent_store), state_path, AUTO_ID, FIRE_MS, WORKSPACE,
        now_iso=NOW_ISO)
    assert result["status"] == "recorded", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 1
    fields = mfo.parse_carrier_exit_note(exits[0]["note"])
    assert fields["automation_id"] == AUTO_ID
    assert fields["scheduled_at"] == str(FIRE_MS)
    assert fields["outcome"] == "no-op"
    # a demotion whose message count is nonzero is not zero-turn evidence:
    # the observer stays unknown and writes nothing
    talking_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, None)],
        messages=[("msg-0", SESSION_ID)], name="talking-store.sqlite")
    state_path2 = sched_state(tmp_path, name="talking-state.json")
    result2 = mfo.observe_zero_turn_exit(
        db_path, str(talking_store), state_path2, AUTO_ID, FIRE_MS,
        WORKSPACE, now_iso=NOW_ISO)
    assert result2["status"] == mfo.UNKNOWN, result2
    assert result2["reason"] == "not-terminal-failed"
    assert json.loads(
        state_path2.read_text(encoding="utf-8"))["notes"] == []


def test_zero_turn_observer_rejects_written_store_token_with_zero_records(
        tmp_path):
    # NF2 (r2): the carve-out's stated predicate is the store's
    # last_outcome token never written; a demotion carrying a written
    # non-error token ("completed") with zero message records is a session
    # that demonstrably reached its close, never silent-death evidence:
    # the observer reads unknown and writes nothing, while the canonical
    # None+0 shape keeps landing its keyed note
    completed_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, "completed")], messages=[],
        name="completed-zero-store.sqlite")
    db_path = failed_run_db(tmp_path, name="completed-zero.sqlite")
    state_path = sched_state(tmp_path)
    result = mfo.observe_zero_turn_exit(
        db_path, str(completed_store), state_path, AUTO_ID, FIRE_MS,
        WORKSPACE, now_iso=NOW_ISO)
    assert result["status"] == mfo.UNKNOWN, result
    assert result["reason"] == "not-terminal-failed"
    assert json.loads(
        state_path.read_text(encoding="utf-8"))["notes"] == []


def test_exit_note_closeout_note_suppresses_observer_and_unscheduled_closes_accumulate(
        tmp_path):
    # a closing report's own note for a scheduled fire takes the zero-turn
    # observer's place for the same exact key (the observer fires only with
    # no matching closeout note), the observer's own repeat stays
    # unchanged, and two distinct unscheduled closes accumulate their own
    # notes (the second is never suppressed by the first one's key); a
    # verbatim resubmission of one close reuses its note
    zero_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, "error")], messages=[],
        name="closeout-suppress-store.sqlite")
    db_path = failed_run_db(tmp_path, name="closeout-suppress.sqlite")
    state_path = sched_state(tmp_path)
    closeout = mfo.record_carrier_exit_note(
        state_path, AUTO_ID, FIRE_MS, "landed",
        "landed at recorded tip 1a2b3c4d5e6f", NOW_ISO)
    assert closeout["status"] == "recorded"
    observed = mfo.observe_zero_turn_exit(
        db_path, str(zero_store), state_path, AUTO_ID, FIRE_MS, WORKSPACE,
        now_iso=NOW_ISO)
    assert observed["status"] == "unchanged", observed
    first = mfo.record_carrier_exit_note(
        state_path, None, None, "no-op", "quota pause before exhaustion",
        NOW_ISO)
    assert first["status"] == "recorded", first
    second = mfo.record_carrier_exit_note(
        state_path, None, None, "no-op", "empty dispatch queue at close",
        NOW_ISO)
    assert second["status"] == "recorded", second
    repeat = mfo.record_carrier_exit_note(
        state_path, None, None, "no-op", "quota pause before exhaustion",
        NOW_ISO)
    assert repeat["status"] == "unchanged", repeat
    assert repeat["note"] == first["note"]
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n["note"] for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 3, exits
    assert sum(1 for text in exits
               if text.endswith("detail=quota pause before exhaustion")) == 1
    assert sum(1 for text in exits
               if text.endswith(
                   "detail=empty dispatch queue at close")) == 1


def test_exit_note_null_key_closes_prune_by_at_stamp(tmp_path):
    # distinct unscheduled closes accumulate, so the at-axis prune genuinely
    # fires for the ("null","null") shape: 30 null-key unscheduled closes
    # with ascending at stamps plus one new unscheduled close prunes the
    # oldest-by-at close and keeps the newest
    old_notes = [{"at": "2026-06-01T00:%02d:00+00:00" % index,
                  "note": mfo.carrier_exit_note_text(
                      None, None, "no-op", "unscheduled close %d" % index)}
                 for index in range(30)]
    state_path = sched_state(tmp_path, notes=old_notes)
    result = mfo.record_carrier_exit_note(
        state_path, None, None, "landed",
        "landed at recorded tip 1a2b3c4d5e6f", NOW_ISO)
    assert result["status"] == "recorded", result
    assert result["reason"] == "exit-note-recorded-with-retention-prune"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n["note"] for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 30, exits
    assert any(text.endswith("detail=unscheduled close 29")
               for text in exits)
    assert not any(text.endswith("detail=unscheduled close 0")
                   for text in exits), "oldest-by-at close not pruned"
    assert any(text.endswith("detail=landed at recorded tip 1a2b3c4d5e6f")
               for text in exits)


def test_exit_note_retention_keeps_newest_30_and_repeat_survey_unchanged(
        tmp_path):
    # 30 older exit notes plus the appended note: retention prunes the
    # oldest same-prefix note and keeps the just-appended one (newest 30 by
    # the note's scheduled_at stamp); a note whose stamp is missing or
    # unparseable is protected, never pruned
    old_notes = [{"at": NOW_ISO, "note": mfo.carrier_exit_note_text(
        "automation-old-%d" % index, FIRE_MS - (index + 1) * 60_000,
        "landed", "old exit")}
        for index in range(30)]
    state_path = sched_state(tmp_path, notes=old_notes)
    first = mfo.record_carrier_exit_note(
        state_path, AUTO_ID, FIRE_MS, "no-op",
        "zero-turn carrier death observed by survey", NOW_ISO)
    assert first["status"] == "recorded"
    assert first["reason"] == "exit-note-recorded-with-retention-prune"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n["note"] for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 30
    assert mfo.carrier_exit_note_key(exits[-1]) == (AUTO_ID, str(FIRE_MS))
    assert mfo.carrier_exit_note_text("automation-old-29",
                                      FIRE_MS - 30 * 60_000, "landed",
                                      "old exit") not in exits
    # a repeated survey after retention still reuses the surviving note
    zero_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, "error")], messages=[],
        name="exit-retention-store.sqlite")
    db_path = failed_run_db(tmp_path, name="exit-retention.sqlite")
    repeat = mfo.observe_zero_turn_exit(
        db_path, str(zero_store), state_path, AUTO_ID, FIRE_MS, WORKSPACE,
        now_iso=NOW_ISO)
    assert repeat["status"] == "unchanged"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 30


def test_exit_note_null_scheduled_prunes_by_at_stamp(tmp_path):
    # 30 null-scheduled exit notes with ascending at stamps plus one new
    # stamped note: the new note survives and the oldest-by-at null note
    # prunes (null-scheduled notes order by their at write timestamp, not
    # permanent protection); a genuinely unparseable stamp stays protected
    old_notes = [{"at": "2026-06-01T00:%02d:00+00:00" % index,
                  "note": mfo.carrier_exit_note_text(
                      "automation-null-%d" % index, None, "no-op",
                      "unscheduled exit")}
                 for index in range(30)]
    state_path = sched_state(tmp_path, notes=old_notes)
    first = mfo.record_carrier_exit_note(
        state_path, AUTO_ID, FIRE_MS, "landed",
        "landed at recorded tip 1a2b3c4d5e6f", NOW_ISO)
    assert first["status"] == "recorded"
    assert first["reason"] == "exit-note-recorded-with-retention-prune"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    exits = [n["note"] for n in state["notes"]
             if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits) == 30
    assert any("automation_id=%s|" % AUTO_ID in text for text in exits)
    assert not any("automation_id=automation-null-0|" in text
                   for text in exits), "oldest-by-at null note not pruned"
    assert any("automation_id=automation-null-29|" in text
               for text in exits)
    # an unparseable stamp (null scheduled_at, unparseable at member)
    # stays protected: it survives the prune while parseable null-stamped
    # peers order by their at stamps
    mixed = old_notes[:-1] + [
        {"at": "not-a-timestamp",
         "note": mfo.carrier_exit_note_text(
             "automation-unparseable", None, "no-op", "unscheduled exit")},
        old_notes[-1]]
    state_path2 = sched_state(tmp_path, notes=mixed,
                              name="unparseable-state.json")
    second = mfo.record_carrier_exit_note(
        state_path2, AUTO_ID, FIRE_MS, "landed",
        "landed at recorded tip 1a2b3c4d5e6f", NOW_ISO)
    assert second["status"] == "recorded"
    state2 = json.loads(state_path2.read_text(encoding="utf-8"))
    exits2 = [n["note"] for n in state2["notes"]
              if n["note"].startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits2) == 30
    assert any("automation_id=automation-unparseable|" in text
               for text in exits2), "unparseable stamp was pruned"
    assert not any("automation_id=automation-null-0|" in text
                   for text in exits2)


def test_exit_note_retention_saturated_stampless_head_holds_before_write(
        tmp_path):
    # NF2: 30 tolerated stampless legacy closes fill the prefix cap (each
    # protected by its unparseable stamp); a new close would land into the
    # prune slice and prune itself, so the writer holds before any write
    # (exit-note-retention-saturated) and the notes array stays
    # byte-identical; the normal accumulate path still records and prunes
    legacy = [mfo.carrier_exit_note_text(
        "automation-old-%d" % index, None, "no-op",
        "legacy close %d" % index) for index in range(30)]
    state_path = sched_state(tmp_path, notes=legacy)
    result = mfo.record_carrier_exit_note(
        state_path, AUTO_ID, FIRE_MS, "no-op",
        "zero-turn carrier death observed by survey", NOW_ISO)
    assert result["status"] == "held", result
    assert result["reason"] == "exit-note-retention-saturated"
    assert result["no_write"] is True
    assert json.loads(
        state_path.read_text(encoding="utf-8"))["notes"] == legacy
    # below the cap the same close records normally
    state_path2 = sched_state(tmp_path, notes=legacy[:29],
                              name="below-cap-state.json")
    result2 = mfo.record_carrier_exit_note(
        state_path2, AUTO_ID, FIRE_MS, "no-op",
        "zero-turn carrier death observed by survey", NOW_ISO)
    assert result2["status"] == "recorded", result2
    assert result2["reason"] == "exit-note-recorded"
    state2 = json.loads(state_path2.read_text(encoding="utf-8"))
    exits2 = [text for text in (n if isinstance(n, str) else n.get("note")
                                for n in state2["notes"])
              if isinstance(text, str)
              and text.startswith(mfo.CARRIER_EXIT_PREFIX)]
    assert len(exits2) == 30
    assert mfo.carrier_exit_note_key(exits2[-1]) == (AUTO_ID, str(FIRE_MS))


def test_zero_turn_exit_requires_zero_content_records(tmp_path):
    nonzero_store = build_session_db(
        tmp_path, sessions=[(SESSION_ID, "error")],
        messages=[("msg-1", SESSION_ID)], name="nonzero-store.sqlite")
    db_path = failed_run_db(tmp_path, name="nonzero-turn.sqlite")
    state_path = sched_state(tmp_path)
    result = mfo.observe_zero_turn_exit(
        db_path, str(nonzero_store), state_path, AUTO_ID, FIRE_MS, WORKSPACE,
        now_iso=NOW_ISO)
    assert result["status"] == "not-zero-turn"
    assert result["message_count"] == 1
    assert json.loads(state_path.read_text(encoding="utf-8"))["notes"] == []


# --- own-slot witness --------------------------------------------------------


def test_own_slot_twelve_hours_in_beyond_24h_out(tmp_path):
    member_in = {"automation_id": ORIGIN_AUTO, "scheduled_at": FIRE_MS,
                 "outcome": "failed", "eligible": True, "class": "eligible"}
    member_out = {"automation_id": AUTO_ID_OTHER,
                  "scheduled_at": FIRE_MS - 25 * 60 * 60 * 1000,
                  "outcome": "failed", "eligible": True, "class": "eligible"}
    children = [child_row(TARGET_A, automation_id=ORIGIN_AUTO,
                          fire_at=FIRE_ISO, outcome="failed",
                          note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")),
        [member_in, member_out], TWELVE_HOURS_MS)
    decisions = {report["automation_id"]: report
                 for report in derived["reports"]}
    assert derived["selected"]["automation_id"] == ORIGIN_AUTO
    assert decisions[AUTO_ID_OTHER]["decision"] == "not-arming"
    assert decisions[AUTO_ID_OTHER]["reason"] == "outside-own-slot"


def test_own_slot_positive_case_fails_under_six_hour_cutoff():
    # the witness for the 24-hour bound: the same eligible fire inside the
    # 12-hour mark would fail under a 6-hour cutoff, so the 24-hour window
    # is the operative predicate, not the 6-hour post-fire horizon
    assert mfo.within_own_slot(FIRE_MS, TWELVE_HOURS_MS) is True
    assert mfo.within_own_slot(
        FIRE_MS, TWELVE_HOURS_MS, window_ms=6 * 60 * 60 * 1000) is False
    assert mfo.within_own_slot(FIRE_MS, BEYOND_SLOT_MS) is False


# --- evaluation ordering, dedup, generational stop, safety witness ----------


def failed_member(automation_id=AUTO_ID, scheduled_at=FIRE_MS):
    return {"automation_id": automation_id, "scheduled_at": scheduled_at,
            "outcome": "failed", "eligible": True, "class": "eligible"}


def test_census_record_writes_never_suppress_candidate_derivation(tmp_path):
    # the census's own keyed outcome note and correction for the same key
    # exist, and the candidate is still derived from the failed row
    outcome_note = (
        "one-shot-fire-outcome|automation_id=%s|scheduled_at=%s|"
        "outcome=failed|session_id=%s|error=unknown|retryable=unknown|"
        "correction=done" % (ORIGIN_AUTO, FIRE_MS, SESSION_ID))
    correction = (
        "fire-outcome-correction|automation_id=%s|scheduled_at=%s|"
        "outcome=failed|supersedes=%s@%s|session_id=%s|error=unknown|"
        "retryable=unknown" % (ORIGIN_AUTO, FIRE_MS, ORIGIN_AUTO, FIRE_MS,
                               SESSION_ID))
    children = [child_row(TARGET_A, automation_id=ORIGIN_AUTO,
                          fire_at=FIRE_ISO, outcome="failed",
                          note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children,
                             notes=[{"at": NOW_ISO, "note": outcome_note},
                                    {"at": NOW_ISO, "note": correction}])
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")),
        [failed_member(automation_id=ORIGIN_AUTO)], TWELVE_HOURS_MS)
    assert derived["selected"] is not None
    assert derived["selected"]["automation_id"] == ORIGIN_AUTO


def test_permit_reserves_key_and_decided_marker_is_skipped(tmp_path):
    # a provisional permit whose note carries the retry origin reserves the
    # key: no second create
    member_key_origin = "%s@%s" % (AUTO_ID, FIRE_MS)
    children = [
        child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                  outcome="failed", note=ordinary_snapshot_note()),
        child_row(TARGET_B, note=permit_note(fire_lineage="retry",
                                             retry_origin=member_key_origin)),
    ]
    state_path = sched_state(tmp_path, children=children)
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")), [failed_member()],
        TWELVE_HOURS_MS)
    reserved = derived["reports"][0]
    assert reserved["decision"] == "reserved-by-permit"
    assert reserved["reason"] == "retry-key-reserved"
    # a finalized armed marker is the already-decided record
    children[1] = child_row(TARGET_B, outcome="failed")
    state_path = sched_state(tmp_path, children=children)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["notes"].append({"at": NOW_ISO, "note": marker_note(
        automation_id=AUTO_ID, scheduled_at=FIRE_MS)})
    derived = mfo.derive_retry_candidates(state, [failed_member()],
                                          TWELVE_HOURS_MS)
    assert derived["reports"][0]["decision"] == "already-decided"
    assert derived["selected"] is None


def test_finalize_success_creates_armed_marker_and_blocks_renomination(tmp_path):
    # a successful retry create with no pre-existing marker finalizes the
    # origin's armed marker (the retention-saturation hold would stop the
    # finalization first), so the decided key never re-nominates
    origin_child = child_row(TARGET_A, automation_id=ORIGIN_AUTO,
                             fire_at=FIRE_ISO, outcome="failed",
                             note=ordinary_snapshot_note())
    permit = child_row(TARGET_B, note=permit_note(fire_lineage="retry",
                                                  retry_origin=RETRY_ORIGIN_KEY))
    state_path = sched_state(tmp_path, children=[origin_child, permit])
    result = mfo.finalize_child_success(
        state_path, TARGET_B, "automation-new", LATE_FIRE_MS,
        mfo.iso_from_epoch_ms(LATE_FIRE_MS), now_iso=NOW_ISO)
    assert result["status"] == "finalized"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert [n["note"] for n in state["notes"]] == [marker_note(
        disposition="armed", carrier="automation-new",
        carrier_scheduled_at=LATE_FIRE_MS, payload_path=None)]
    derived = mfo.derive_retry_candidates(
        state, [failed_member(automation_id=ORIGIN_AUTO)], TWELVE_HOURS_MS)
    assert derived["selected"] is None
    assert derived["reports"][0]["decision"] == "already-decided"
    assert derived["reports"][0]["reason"] == "marker-armed"


def test_generational_stop_parks_instead_of_second_generation(tmp_path):
    # the failed row's carrier id matches an existing marker's successor id
    children = [child_row(TARGET_A, automation_id=ORIGIN_AUTO,
                          fire_at=FIRE_ISO, outcome="failed",
                          note=ordinary_snapshot_note())]
    state_path = sched_state(tmp_path, children=children)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["notes"].append({"at": NOW_ISO, "note": marker_note(
        automation_id="automation-eldersource", scheduled_at=BEYOND_SLOT_MS,
        disposition="armed", carrier=ORIGIN_AUTO,
        carrier_scheduled_at=FIRE_MS)})
    derived = mfo.derive_retry_candidates(
        state, [failed_member(automation_id=ORIGIN_AUTO)], TWELVE_HOURS_MS)
    stop = derived["reports"][0]
    assert stop["decision"] == "generation-stop"
    assert "generation-stop" in stop["decision_reason"]
    # a keyed census lineage with a retry_origin matching the source key is
    # the same one-generation bound
    children = [child_row(TARGET_A, automation_id=AUTO_ID, fire_at=FIRE_ISO,
                          outcome="failed",
                          note=retry_snapshot_note(
                              origin="%s@%s" % (ORIGIN_AUTO, FIRE_MS)))]
    state_path = sched_state(tmp_path, children=children)
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")),
        [failed_member(automation_id=AUTO_ID)], TWELVE_HOURS_MS)
    stop = derived["reports"][0]
    assert stop["decision"] == "generation-stop"
    assert stop["retry_origin"]["automation_id"] == ORIGIN_AUTO


def test_safety_unknown_lineage_never_arms(tmp_path):
    # unknown lineage: the existing unknown-no-write bound holds and no arm
    # fires for the row
    state_path = sched_state(tmp_path, children=[])
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")), [failed_member()],
        TWELVE_HOURS_MS)
    assert derived["selected"] is None
    report = derived["reports"][0]
    assert report["decision"] == "not-arming"
    assert report["reason"] == "missing-child-proof"
    assert report["decision_reason"] == "unknown-lineage-no-write"


def test_two_eligible_keys_arm_only_the_oldest(tmp_path):
    children = [
        child_row(TARGET_A, automation_id=ORIGIN_AUTO, fire_at=FIRE_ISO,
                  outcome="failed", note=ordinary_snapshot_note()),
        child_row(TARGET_B, automation_id=AUTO_ID,
                  fire_at=mfo.iso_from_epoch_ms(LATE_FIRE_MS),
                  outcome="failed", note=ordinary_snapshot_note()),
    ]
    state_path = sched_state(tmp_path, children=children)
    derived = mfo.derive_retry_candidates(
        json.loads(state_path.read_text(encoding="utf-8")),
        [failed_member(automation_id=AUTO_ID, scheduled_at=LATE_FIRE_MS),
         failed_member(automation_id=ORIGIN_AUTO, scheduled_at=FIRE_MS)],
        TWELVE_HOURS_MS)
    assert derived["selected"]["automation_id"] == ORIGIN_AUTO
    other = [report for report in derived["reports"]
             if report["automation_id"] == AUTO_ID][0]
    assert other["decision"] == "report-only"
    assert other["reason"] == "one-retry-action-per-turn"


# --- parked discharge races and holds ----------------------------------------


def parked_state(tmp_path, target=TARGET_A, payload_name="pair-a.md",
                 origin=RETRY_ORIGIN_KEY):
    payload = write_payload(tmp_path, payload_name, "origin-keyed payload")
    state_path = sched_state(tmp_path, notes=[{"at": NOW_ISO, "note": marker_note(
        disposition="parked", payload_path=payload_name)}])
    return state_path, payload


def test_two_parked_targets_one_slot_winner_claims_loser_retains(tmp_path):
    state_path, payload_a = parked_state(tmp_path, TARGET_A, "pair-a.md")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["children"] = [
        child_row("docs/history/plans/x.md", outcome="pending",
                  runtime_id=RUNTIME_LOCAL, session_id=SESSION_B),
        child_row("docs/history/plans/y.md", outcome="pending",
                  runtime_id=RUNTIME_LOCAL, session_id=SESSION_C),
    ]
    state["notes"].append({"at": NOW_ISO, "note": marker_note(
        automation_id="automation-origin-b", scheduled_at=LATE_FIRE_MS,
        disposition="parked", payload_path="pair-b.md")})
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    payload_b = write_payload(tmp_path, "pair-b.md", "origin payload b")
    bytes_b = payload_b.read_bytes()
    winner = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert winner["status"] == "claimed"
    loser = mfo.claim_parked_retry_discharge(
        state_path, "automation-origin-b", LATE_FIRE_MS, RUNTIME_LOCAL,
        SESSION_A, target=TARGET_B, now_iso=NOW_ISO,
        payload_root=str(tmp_path))
    assert loser["status"] == "held"
    assert loser["reason"] == "runtime-local-capacity-full"
    # the loser keeps its marker and its exact payload
    state_after = json.loads(state_path.read_text(encoding="utf-8"))
    loser_markers = [n["note"] for n in state_after["notes"]
                     if "automation-origin-b" in n["note"]]
    assert len(loser_markers) == 1
    assert mfo.parse_retry_marker(loser_markers[0])["disposition"] == "parked"
    assert mfo.parse_retry_marker(loser_markers[0])["payload_path"] == "pair-b.md"
    assert payload_b.read_bytes() == bytes_b


def test_concurrent_dischargers_only_one_claim_survives(tmp_path):
    state_path, payload = parked_state(tmp_path)
    first = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert first["status"] == "claimed"
    second = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_B,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    # the concurrent loser sees the marker changed and yields; no create
    assert second["status"] == "held"
    assert second["reason"] == "marker-not-parked"


def test_quota_refusal_or_active_child_retains_parked_retry(tmp_path):
    state_path, payload = parked_state(tmp_path)
    payload_bytes = payload.read_bytes()
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["children"] = [child_row(TARGET_A, outcome="pending")]
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    held = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert held["status"] == "held"
    assert held["reason"] == "same-target-child-in-flight"
    final_state = json.loads(state_path.read_text(encoding="utf-8"))
    marker = mfo.parse_retry_marker(
        [n["note"] for n in final_state["notes"]
         if n["note"].startswith(mfo.CARRIER_RETRY_ARM_PREFIX)][0])
    assert marker["disposition"] == "parked"
    assert payload.read_bytes() == payload_bytes


def test_discharge_requires_intact_payload_pair(tmp_path):
    state_path, payload = parked_state(tmp_path)
    payload.unlink()
    result = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "payload-pair-missing"


def _discharge_legs(state_path, tmp_path):
    claim = mfo.claim_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    finalize = mfo.finalize_parked_retry_discharge(
        state_path, ORIGIN_AUTO, FIRE_MS, target=TARGET_A,
        payload_root=str(tmp_path))
    return claim, finalize


def test_discharge_legs_keep_distinct_marker_absent_reasons(tmp_path):
    claim, finalize = _discharge_legs(sched_state(tmp_path), tmp_path)
    assert claim["status"] == finalize["status"] == mfo.UNKNOWN
    assert claim["reason"] == "parked-marker-absent"
    assert finalize["reason"] == "retry-marker-absent"


def test_discharge_legs_refuse_duplicate_markers(tmp_path):
    notes = [{"at": NOW_ISO, "note": marker_note(
        disposition="parked", payload_path="pair-a.md")} for _ in range(2)]
    claim, finalize = _discharge_legs(sched_state(tmp_path, notes=notes),
                                      tmp_path)
    assert claim["status"] == finalize["status"] == mfo.UNKNOWN
    assert claim["reason"] == finalize["reason"] == "duplicate-retry-marker"


@pytest.mark.parametrize("shape", ["absolute", "parent-relative"])
def test_discharge_contains_payload_token_to_payload_root(tmp_path, shape):
    root = tmp_path / "root"
    root.mkdir()
    outside_dir = tmp_path / "root-sibling"
    outside_dir.mkdir()
    outside = outside_dir / "outside.md"
    outside.write_text("outside bytes", encoding="utf-8")
    token = (str(outside) if shape == "absolute"
             else "../root-sibling/outside.md")
    parked = sched_state(tmp_path, notes=[{"at": NOW_ISO, "note": marker_note(
        disposition="parked", payload_path=token)}])
    result = mfo.claim_parked_retry_discharge(
        parked, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(root))
    assert result["status"] == mfo.UNKNOWN
    assert result["reason"] == "payload-pair-missing"
    armed = sched_state(tmp_path, name="armed-state.json", notes=[
        {"at": NOW_ISO, "note": marker_note(
            disposition="armed", payload_path=token)}])
    finalized = mfo.finalize_parked_retry_discharge(
        armed, ORIGIN_AUTO, FIRE_MS, target=TARGET_A,
        payload_root=str(root))
    assert finalized["status"] == "finalized"
    assert outside.read_bytes() == b"outside bytes"
    # positive control: a nested in-root token is claimed and removed
    (root / "sub").mkdir()
    inside = root / "sub" / "pair.md"
    inside.write_text("inside", encoding="utf-8")
    nested = sched_state(tmp_path, name="nested-state.json", notes=[
        {"at": NOW_ISO, "note": marker_note(
            disposition="parked", payload_path="sub/pair.md")}])
    claimed = mfo.claim_parked_retry_discharge(
        nested, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
        target=TARGET_A, now_iso=NOW_ISO, payload_root=str(root))
    assert claimed["status"] == "claimed"
    done = mfo.finalize_parked_retry_discharge(
        nested, ORIGIN_AUTO, FIRE_MS, target=TARGET_A,
        payload_root=str(root))
    assert done["status"] == "finalized"
    assert not inside.exists()


# --- note grammars -----------------------------------------------------------


def test_permit_note_grammar_validation():
    note = permit_note()
    parsed = mfo.parse_permit_note(note)
    assert parsed["phase"] == "before-create"
    assert parsed["fire_lineage"] == "ordinary"
    assert parsed["retry_origin"] is None
    # a retry permit requires the origin; an ordinary permit forbids one
    with pytest.raises(ValueError):
        mfo.permit_note_text(RUNTIME_LOCAL, SESSION_A, NOW_ISO, "before-create",
                             FIRE_ISO, "retry")
    with pytest.raises(ValueError):
        mfo.permit_note_text(RUNTIME_LOCAL, SESSION_A, NOW_ISO, "before-create",
                             FIRE_ISO, "ordinary", retry_origin=RETRY_ORIGIN_KEY)
    # an unknown phase or lineage value never parses
    assert mfo.parse_permit_note(note.replace("before-create", "later")) is None
    assert mfo.parse_permit_note(
        note.replace("fire_lineage=ordinary", "fire_lineage=other")) is None


def test_marker_grammar_roundtrip_null_tokens():
    text = marker_note(disposition="armed", carrier=None,
                       carrier_scheduled_at=None, payload_path=None)
    parsed = mfo.parse_retry_marker(text)
    assert parsed["disposition"] == "armed"
    assert parsed["carrier"] is None
    assert parsed["carrier_scheduled_at"] is None
    assert parsed["payload_path"] is None
    full = marker_note(disposition="parked", carrier="automation-s",
                       carrier_scheduled_at=LATE_FIRE_MS,
                       payload_path="docs/tmp/pair.md")
    parsed = mfo.parse_retry_marker(full)
    assert parsed["carrier"] == "automation-s"
    assert parsed["carrier_scheduled_at"] == LATE_FIRE_MS
    assert parsed["payload_path"] == "docs/tmp/pair.md"
    # a foreign note class never parses as a marker
    assert mfo.parse_retry_marker("unrelated note text") is None


def _incomplete_entry():
    """A dict-shaped children entry missing most required keys."""
    return {"kind": "execute", "target": "docs/history/plans/plan-a.md",
            "outcome": "pending"}


def _expected_refusal_reason(entry):
    """The classified refusal reason: the stable token followed by the
    missing keys, computed against the required-key tuple's single home."""
    missing = [key for key in SchedulerStateVerify.CHILDREN_REQUIRED_KEYS
               if key not in entry]
    return "children-shape-refused: " + ", ".join(missing)


def test_children_composing_paths_call_boundary_validation(tmp_path):
    # wiring: each of the three children-composing write paths calls
    # validate_children_required_keys on exactly the entries its write
    # introduces, inside the write-lock body (each write still lands
    # while its introduced entry is complete)
    complete = child_row(TARGET_B)
    state_path = sched_state(tmp_path, name="wired-append.json")
    # the spy delegates to the real boundary so each pin witnesses the
    # full wiring, not just call-site presence
    with mock.patch.object(
        mfo, "validate_children_required_keys",
        side_effect=scheduler_state_lock.validate_children_required_keys,
    ) as spy:
        result = mfo.append_child_row(state_path, complete)
    assert result["status"] == "appended", result
    spy.assert_called_once_with([complete])

    state_path2 = sched_state(tmp_path, name="wired-permit.json")
    with mock.patch.object(
        mfo, "validate_children_required_keys",
        side_effect=scheduler_state_lock.validate_children_required_keys,
    ) as spy:
        recorded = mfo.acquire_child_create_permit(
            state_path2, TARGET_B, "execute", RUNTIME_LOCAL, SESSION_A,
            FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert recorded["status"] == "recorded", recorded
    introduced = spy.call_args[0][0]
    assert len(introduced) == 1 and introduced[0]["target"] == TARGET_B
    permit = mfo.parse_permit_note(introduced[0]["note"])
    assert permit is not None and permit["phase"] == "before-create"

    state_path3, _payload = parked_state(tmp_path, TARGET_A, "pair-wired.md")
    with mock.patch.object(
        mfo, "validate_children_required_keys",
        side_effect=scheduler_state_lock.validate_children_required_keys,
    ) as spy:
        claimed = mfo.claim_parked_retry_discharge(
            state_path3, ORIGIN_AUTO, FIRE_MS, RUNTIME_LOCAL, SESSION_A,
            target=TARGET_A, now_iso=NOW_ISO, payload_root=str(tmp_path))
    assert claimed["status"] == "claimed", claimed
    introduced = spy.call_args[0][0]
    assert len(introduced) == 1
    assert introduced[0]["target"] == "%s (in-session)" % TARGET_A


def test_incomplete_introduced_entry_refused_with_classified_reason(tmp_path):
    # classified refusal contract: a composing write whose introduced
    # entry misses required keys returns the existing lock-failure status
    # shape with a reason beginning the stable children-shape-refused
    # token followed by the missing keys, instead of a crash
    incomplete = _incomplete_entry()
    state_path = sched_state(tmp_path)
    refused = mfo.append_child_row(state_path, incomplete)
    assert refused["status"] == mfo.UNKNOWN, refused
    assert refused["reason"] == _expected_refusal_reason(incomplete)
    assert json.loads(state_path.read_text(encoding="utf-8"))["children"] == []
    # through the permit path the composition point is injected incomplete:
    # the boundary check sits after composition, before the replace
    state_path2 = sched_state(tmp_path, name="refused-permit.json")
    before2 = state_path2.read_bytes()
    with mock.patch.object(mfo, "_new_permit_child_entry",
                           return_value=dict(incomplete)):
        refused2 = mfo.acquire_child_create_permit(
            state_path2, TARGET_B, "execute", RUNTIME_LOCAL, SESSION_A,
            FIRE_ISO, "ordinary", now_iso=NOW_ISO)
    assert refused2["status"] == mfo.UNKNOWN, refused2
    assert refused2["reason"] == _expected_refusal_reason(incomplete)
    assert state_path2.read_bytes() == before2


def test_carried_incomplete_entry_never_gates_a_composing_write(tmp_path):
    # writer-level carried-entry passthrough: a pre-existing incomplete
    # entry carried unchanged in the replacement never gates the write;
    # only the entries the write introduces are examined
    carried = _incomplete_entry()
    state_path = sched_state(tmp_path, children=[carried])
    result = mfo.append_child_row(state_path, child_row(TARGET_B))
    assert result["status"] == "appended", result
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(state["children"]) == 2
    assert state["children"][0] == carried


def test_writer_refusal_keeps_state_bytes_identical(tmp_path):
    # writer refusal witness: the refused write never reaches the atomic
    # replace, so the state file stays byte-identical, and the script
    # surfaces the classified refusal status with the missing-key reason
    incomplete = _incomplete_entry()
    state_path = sched_state(tmp_path, notes=[{"at": NOW_ISO,
                                               "note": "prior note"}])
    before = state_path.read_bytes()
    refused = mfo.append_child_row(state_path, incomplete)
    assert refused["status"] == mfo.UNKNOWN, refused
    assert refused["reason"] == _expected_refusal_reason(incomplete)
    assert state_path.read_bytes() == before


def test_carrier_exit_note_grammar_roundtrip():
    text = mfo.carrier_exit_note_text(AUTO_ID, FIRE_MS, "no-op", "zero-turn")
    fields = mfo.parse_carrier_exit_note(text)
    assert fields["automation_id"] == AUTO_ID
    assert fields["scheduled_at"] == str(FIRE_MS)
    assert fields["outcome"] == "no-op"
    null_fields = mfo.parse_carrier_exit_note(
        mfo.carrier_exit_note_text(None, None, "landed", "unscheduled exit"))
    assert null_fields["automation_id"] == "null"
    assert null_fields["scheduled_at"] == "null"
