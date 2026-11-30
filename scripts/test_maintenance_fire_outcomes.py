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


def test_session_store_fallback_resolution_stays_inside_redirected_home(
        tmp_path, monkeypatch):
    # hermeticity: with HOME redirected to a fixture home carrying no
    # session store, the fallback resolution lands inside it and a consult
    # through the fallback demotes instead of reaching the live store
    home = tmp_path / "redirected-home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    resolved = mfo.resolve_session_db_path()
    assert resolved == home / ".zcode" / "cli" / "db" / "db.sqlite"
    assert str(REAL_HOME_AT_IMPORT) not in str(resolved)
    ledger = build_db(
        tmp_path,
        runs=[run_row(AUTO_ID, FIRE_MS, "failed", SESSION_ID, RUN_END_MS)],
        name="fallback-ledger.sqlite",
    )
    result = mfo.read_fire_outcome(ledger, AUTO_ID, FIRE_MS, WORKSPACE)
    assert result["status"] == "unknown"
    assert result["reason"] == "session-store-unavailable"
    assert str(home) in result["path"]
    assert str(REAL_HOME_AT_IMPORT) not in result["path"]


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
    assert mfo.resolve_db_path(home=home) == home / ".zcode" / "v2" / "tasks-index.sqlite"


def test_resolver_defaults_never_probe_live_paths(tmp_path, monkeypatch):
    # with the env and home redirected, no resolution can reach the live
    # store; the live task-index is only read via an explicit path.
    monkeypatch.delenv("ZCODE_DATA_BASE_DIR", raising=False)
    monkeypatch.setattr(mfo, "expand_path", lambda value, home=None: str(tmp_path))
    resolved = mfo.resolve_db_path()
    assert str(tmp_path) in str(resolved)
    assert "~" not in str(resolved)
    # the session-store fallback resolves inside the redirected home too
    session_resolved = mfo.resolve_session_db_path()
    assert str(tmp_path) in str(session_resolved)
    assert "~" not in str(session_resolved)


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
