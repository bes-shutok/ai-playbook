"""Hermetic pytest suite for the observer-side strand-liveness consult (plan
2026-11-28-carrier-work-conservation-and-strand-death-recovery Task 2).

Every ambient input is injected: each case passes explicit ``db_path``,
``session_db_path``, ``state_path``, and ``now_epoch`` payload keys plus
``--repo-root``, so the fixture stores (a task-index DB and a session
store, both built in a tmp directory) are the only surfaces the operation
reads and the facts/home fallback chain is never reachable. The missing
store case passes an explicit nonexistent tmp path.

The deadness predicate is pinned (the landed dispatch-instant grace anchor
adjudication; the plan checkbox's grace-baseline wording is superseded by
the run's recorded owner adjudication): ``stranded`` requires
the census's witnessed conjunction (the joined task-index row reads a
terminal error status AND zero content-bearing assistant records since the
strand's dispatch instant) AND the grace window elapsed since the strand's
dispatch instant; a session with no terminal-status row reads ``live`` or
``unknown``, never ``stranded``; an absent session row reads ``unknown``.
Read-only over both stores: the silent-wall case asserts the store row
counts survive the consult unchanged.
"""
from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "scripts" / "execute_plan_runtime.py"

# Fixed clock: every fixture derives its instants from NOW_EPOCH, so no
# case ever reads the wall clock.
NOW_EPOCH = 1_800_000_000
GRACE_SECONDS = 2 * 60 * 60
DISPATCH_PAST_S = NOW_EPOCH - 3 * 60 * 60  # grace window elapsed
DISPATCH_RECENT_S = NOW_EPOCH - 30 * 60  # inside the grace window
PRE_DISPATCH_MS = (DISPATCH_PAST_S - 60 * 60) * 1000
POST_DISPATCH_MS = (DISPATCH_PAST_S + 5 * 60) * 1000

AUTOMATION_ID = "auto-strand-1"
SESSION_ID = "sess-strand-1"
RUN_ID = "run-strand-1"


def run_strand_liveness(payload: dict, repo_root: Path) -> dict:
    """Run the read-only CLI operation over the injected payload.

    The child environment strips every ``GIT_*`` variable so the driven
    branch probe cannot resolve an ambient repository through
    ``GIT_DIR``/``GIT_WORK_TREE``; the harness stays hermetic against the
    invoking shell's git context.
    """
    child_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    # The branch probe walks ancestors upward for a repository: pin the
    # ceiling to the fixture repo root so an ancestor repository of the
    # temp root can never satisfy the probe.
    child_env["GIT_CEILING_DIRECTORIES"] = str(repo_root)
    child_env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    child_env["GIT_CONFIG_SYSTEM"] = "/dev/null"
    # The attribution sink leg's second read base is the ambient TMPDIR:
    # pin it to the fixture root so the probe can never discover a sink
    # file in the invoking shell's temp directory.
    child_env["TMPDIR"] = str(repo_root)
    completed = subprocess.run(
        [
            sys.executable,
            "-E",
            "-s",
            str(RUNTIME),
            "--operation",
            "strand-liveness",
            "--input",
            json.dumps(payload),
            "--repo-root",
            str(repo_root),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        env=child_env,
        timeout=120,
    )
    assert completed.returncode == 0, (
        f"strand-liveness CLI exited {completed.returncode}: {completed.stderr}"
    )
    return json.loads(completed.stdout)


def make_task_index(tmp_path: Path) -> Path:
    path = tmp_path / "tasks-index.sqlite"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE automations (
            automation_id TEXT PRIMARY KEY, workspace_key TEXT, prompt TEXT
        );
        CREATE TABLE automation_runs (
            run_id TEXT PRIMARY KEY, automation_id TEXT, session_id TEXT,
            created_at INTEGER, scheduled_at INTEGER, outcome TEXT,
            updated_at INTEGER
        );
        CREATE TABLE tasks (
            task_id TEXT PRIMARY KEY, task_status TEXT
        );
        """
    )
    conn.commit()
    conn.close()
    return path


def make_session_store(tmp_path: Path) -> Path:
    path = tmp_path / "session-store.sqlite"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE session (id TEXT PRIMARY KEY, last_outcome TEXT);
        CREATE TABLE message (
            id TEXT PRIMARY KEY, session_id TEXT, time_created INTEGER,
            data TEXT
        );
        CREATE TABLE part (message_id TEXT, data TEXT);
        CREATE TABLE model_usage (
            session_id TEXT, completed_at INTEGER, output_tokens INTEGER
        );
        """
    )
    conn.commit()
    conn.close()
    return path


def add_task_row(task_index: Path, task_id: str, task_status: str) -> None:
    conn = sqlite3.connect(task_index)
    conn.execute(
        "INSERT INTO tasks (task_id, task_status) VALUES (?, ?)",
        (task_id, task_status),
    )
    conn.commit()
    conn.close()


def add_run_row(
    task_index: Path,
    run_id: str,
    automation_id: str,
    session_id: str,
    created_at_ms: int,
    updated_at_ms: int | None = None,
) -> None:
    conn = sqlite3.connect(task_index)
    conn.execute(
        "INSERT INTO automation_runs"
        " (run_id, automation_id, session_id, created_at, scheduled_at, outcome, updated_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (run_id, automation_id, session_id, created_at_ms, created_at_ms, "succeeded", updated_at_ms),
    )
    conn.commit()
    conn.close()


def add_session_row(session_store: Path, session_id: str) -> None:
    conn = sqlite3.connect(session_store)
    conn.execute(
        "INSERT INTO session (id, last_outcome) VALUES (?, ?)",
        (session_id, "error"),
    )
    conn.commit()
    conn.close()


def add_assistant_text_message(
    session_store: Path, session_id: str, created_at_ms: int
) -> None:
    """One content-bearing assistant record (text part) at the instant."""
    message_id = f"msg-{session_id}-{created_at_ms}"
    conn = sqlite3.connect(session_store)
    conn.execute(
        "INSERT INTO message (id, session_id, time_created, data)"
        " VALUES (?, ?, ?, ?)",
        (
            message_id,
            session_id,
            created_at_ms,
            json.dumps({"role": "assistant"}),
        ),
    )
    conn.execute(
        "INSERT INTO part (message_id, data) VALUES (?, ?)",
        (
            message_id,
            json.dumps({"type": "text", "text": "worked the strand"}),
        ),
    )
    conn.commit()
    conn.close()


def add_model_usage_row(
    session_store: Path, session_id: str, completed_at_ms: int, output_tokens: int
) -> None:
    """One content-bearing usage record (the content read's second arm)."""
    conn = sqlite3.connect(session_store)
    conn.execute(
        "INSERT INTO model_usage (session_id, completed_at, output_tokens)"
        " VALUES (?, ?, ?)",
        (session_id, completed_at_ms, output_tokens),
    )
    conn.commit()
    conn.close()


HERMETIC_GIT_ENV = {
    k: v for k, v in os.environ.items() if not k.startswith("GIT_")
}
HERMETIC_GIT_ENV["GIT_CONFIG_GLOBAL"] = "/dev/null"
HERMETIC_GIT_ENV["GIT_CONFIG_SYSTEM"] = "/dev/null"


def make_git_repo_with_exec_branches(repo_root: Path, branches: list[str]) -> None:
    """One hermetic git repository carrying exec/* claim branches.

    The fixture's own git calls run under the same sanitized environment
    the consult child gets (GIT_* stripped, global/system config pinned to
    /dev/null), so an ambient GIT_DIR can neither redirect the fixture's
    writes into the invoking repository nor leak into the probe, and a
    signing or hook-configured global config cannot break the fixture
    commit."""
    fixture_env = dict(HERMETIC_GIT_ENV)
    fixture_env["GIT_CEILING_DIRECTORIES"] = str(repo_root)
    # Synthetic clock: date the init commit relative to the module's
    # pinned NOW_EPOCH, so a suite run after a fixture instant still sees
    # the same pre-stall commit age instead of the real wall clock.
    fixture_env["GIT_AUTHOR_DATE"] = iso(NOW_EPOCH - 40 * 24 * 60 * 60)
    fixture_env["GIT_COMMITTER_DATE"] = iso(NOW_EPOCH - 40 * 24 * 60 * 60)
    subprocess.run(
        ["git", "init", "-q", str(repo_root)],
        check=True, capture_output=True, env=fixture_env,
    )
    subprocess.run(
        [
            "git", "-C", str(repo_root),
            "-c", "user.email=probe@example.invalid",
            "-c", "user.name=probe",
            "commit", "--allow-empty", "-q", "-m", "init",
        ],
        check=True, capture_output=True, env=fixture_env,
    )
    for branch in branches:
        subprocess.run(
            ["git", "-C", str(repo_root), "branch", branch],
            check=True, capture_output=True, env=fixture_env,
        )


def iso(epoch_s: float) -> str:
    """UTC Z-suffixed ISO stamp, the landed at/ts shape the state surfaces
    carry."""
    return datetime.fromtimestamp(epoch_s, tz=timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def add_branch_commit(repo_root: Path, branch: str, message: str, epoch_s: float) -> None:
    """One commit on an existing branch with pinned author/committer
    dates, via plumbing (no checkout), under the same sanitized fixture
    environment."""
    fixture_env = dict(HERMETIC_GIT_ENV)
    fixture_env["GIT_CEILING_DIRECTORIES"] = str(repo_root)
    stamp = datetime.fromtimestamp(epoch_s, tz=timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%S+00:00"
    )
    fixture_env["GIT_AUTHOR_DATE"] = stamp
    fixture_env["GIT_COMMITTER_DATE"] = stamp

    def git(*args: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(repo_root), *args],
            check=True, capture_output=True, text=True, env=fixture_env,
        )
        return result.stdout.strip()

    head = git("rev-parse", branch)
    tree = git("rev-parse", f"{branch}^{{tree}}")
    new = git("commit-tree", tree, "-p", head, "-m", message)
    git("branch", "-f", branch, new)


class StrandFixture:
    """One hermetic consult fixture: stores, state file, and payload."""

    def __init__(self, tmp_path: Path, dispatch_s: float = DISPATCH_PAST_S) -> None:
        self.tmp_path = tmp_path
        self.repo_root = tmp_path / "repo"
        self.repo_root.mkdir()
        self.worktree = tmp_path / "worktree-strand-1"
        self.worktree.mkdir()  # the recorded worktree stands, so the strand is in scope
        self.task_index = make_task_index(tmp_path)
        self.session_store = make_session_store(tmp_path)
        self.dispatch_ms = int(dispatch_s * 1000)
        self.state_path = tmp_path / "scheduler-state.json"
        self.payload: dict = {}

    def write_state(self, entries: list[dict], **extra) -> None:
        state = {"children": entries}
        state.update(extra)
        self.state_path.write_text(
            json.dumps(state), encoding="utf-8"
        )

    def payload_with(self, **overrides) -> dict:
        payload = {
            "state_path": str(self.state_path),
            "db_path": str(self.task_index),
            "session_db_path": str(self.session_store),
            "now_epoch": NOW_EPOCH,
        }
        payload.update(overrides)
        self.payload = payload
        return payload


def exec_entry(entry_worktree: Path, **overrides) -> dict:
    entry = {
        "automation_id": AUTOMATION_ID,
        "kind": "execute",
        "target": "docs/history/plans/2026-11-27-example-plan.md",
        "created_at": "2026-11-28T00:00:00+00:00",
        "requested_at": None,
        "fire_at": None,
        "quota_status": "ok",
        "outcome": "in_progress",
        "outcome_checked_at": None,
        "progress_mark": None,
        "resume_count": 0,
        "outcome_reason": None,
        "dispatch_plan_sha": None,
        "quota_signal": None,
        "worktree": str(entry_worktree),
    }
    entry.update(overrides)
    return entry


REPORT_ONLY_VERDICT_KEYS = {
    "status", "reason", "strands", "grace_window_seconds", "now_epoch",
    "state_path", "store", "db_path", "detail", "table", "missing",
    "claim_probe_errors", "unevaluable_claim_candidates",
}
REPORT_ONLY_ROW_KEYS = {
    "verdict", "reason", "automation_id", "session_id", "target", "outcome",
    "db_path", "detail", "matched_run_ids", "absent_side",
    "task_status", "dispatch_instant_epoch",
}


def assert_report_only(verdict: dict) -> None:
    """No verdict or strand row carries a member outside the report-only
    key sets: an additive dispatch-enabling member under any name fails
    loudly, not just the two historical key names."""
    assert "recommendation" not in verdict
    assert "dispatch_recommendation" not in verdict
    unexpected = set(verdict) - REPORT_ONLY_VERDICT_KEYS
    assert not unexpected, (
        f"verdict carries non-report-only members: {sorted(unexpected)}"
    )
    for row in verdict.get("strands", []):
        assert "recommendation" not in row
        assert "dispatch_recommendation" not in row
        unexpected_row = set(row) - REPORT_ONLY_ROW_KEYS
        assert not unexpected_row, (
            f"strand row carries non-report-only members: {sorted(unexpected_row)}"
        )


def store_row_counts(task_index: Path, session_store: Path) -> tuple[int, int, int]:
    conn = sqlite3.connect(task_index)
    counts = (
        conn.execute("SELECT COUNT(*) FROM automation_runs").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0],
    )
    conn.close()
    conn = sqlite3.connect(session_store)
    counts += (conn.execute("SELECT COUNT(*) FROM message").fetchone()[0],)
    conn.close()
    return counts


def test_silent_wall_death_reads_stranded_at_past_grace_boundary(tmp_path) -> None:
    """Terminal-error task row, zero content since dispatch, grace elapsed:
    the silent-wall class reads stranded; the exact grace boundary holds."""
    fixture = StrandFixture(tmp_path, dispatch_s=NOW_EPOCH - GRACE_SECONDS)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    add_assistant_text_message(fixture.session_store, SESSION_ID, PRE_DISPATCH_MS)
    fixture.write_state([exec_entry(fixture.worktree)])
    counts_before = store_row_counts(fixture.task_index, fixture.session_store)

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["reason"] == "silent-wall-death"
    assert row["session_id"] == SESSION_ID
    assert row["automation_id"] == AUTOMATION_ID
    assert_report_only(verdict)
    # Read-only over both stores: the fixture rows survive the consult.
    assert store_row_counts(fixture.task_index, fixture.session_store) == counts_before


def test_live_session_with_fresh_content_reads_live(tmp_path) -> None:
    """Terminal-error task row past the grace window, but the session holds
    a content-bearing assistant record after the dispatch instant: live."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    add_assistant_text_message(fixture.session_store, SESSION_ID, POST_DISPATCH_MS)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "live"
    assert verdict["strands"][0]["reason"] == "session-content-after-dispatch"
    assert_report_only(verdict)


def test_fresh_content_within_grace_window_reads_live(tmp_path) -> None:
    """Terminal-error task row whose session content is fresh within the
    grace window: live, never stranded."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_RECENT_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    add_assistant_text_message(
        fixture.session_store, SESSION_ID, fixture.dispatch_ms + 60_000
    )
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "live"
    assert verdict["strands"][0]["reason"] == "session-content-after-dispatch"
    assert_report_only(verdict)


def test_dispatch_inside_grace_window_never_stranded(tmp_path) -> None:
    """Terminal-error task row with no content since the dispatch instant
    whose dispatch instant sits inside the grace window: not stranded."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_RECENT_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] != "stranded"
    assert row["verdict"] == "live"
    assert row["reason"] == "dispatch-inside-grace-window"
    assert_report_only(verdict)


def test_task_row_without_terminal_error_status_never_stranded(tmp_path) -> None:
    """A session whose joined task row carries no terminal error status
    reads live, never stranded (the pinned predicate's first conjunct)."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "success")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "live"
    assert verdict["strands"][0]["reason"] == "task-row-not-terminal-error"
    assert_report_only(verdict)


def test_absent_session_row_reads_unknown(tmp_path) -> None:
    """The joined session row absent from the session store: unknown."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "session-store-missing-session"
    assert row["absent_side"] == "store"
    assert_report_only(verdict)


def test_unjoined_automation_reads_unknown(tmp_path) -> None:
    """No resolvable session on the ledger side (no run row for the
    automation id): unknown with the named demotion reason."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "session-store-missing-session"
    assert row["absent_side"] == "ledger"
    assert_report_only(verdict)


def test_missing_session_store_reads_unknown(tmp_path) -> None:
    """The missing-store case: an explicit nonexistent tmp path for the
    session store, the facts/home fallback chain never reachable."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])
    missing_store = tmp_path / "nonexistent" / "missing.sqlite"

    verdict = run_strand_liveness(
        fixture.payload_with(session_db_path=str(missing_store)), fixture.repo_root
    )

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "missing-database"
    assert verdict["store"] == "session-store"
    assert verdict["db_path"] == str(missing_store)
    assert verdict["strands"] == []
    assert_report_only(verdict)


def test_drifted_session_store_reads_unknown(tmp_path) -> None:
    """A store with drifted tables (the message table missing a required
    column): unknown with the census's missing-columns family."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    conn = sqlite3.connect(fixture.session_store)
    conn.execute("ALTER TABLE message RENAME TO message_old")
    conn.execute(
        "CREATE TABLE message (id TEXT PRIMARY KEY, session_id TEXT, time_created INTEGER)"
    )
    conn.execute("DROP TABLE message_old")
    conn.commit()
    conn.close()
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "missing-columns"
    assert verdict["table"] == "message"
    assert "data" in verdict["missing"]
    assert verdict["strands"] == []
    assert_report_only(verdict)


def test_session_reuse_ambiguous_reads_unknown(tmp_path) -> None:
    """A session joined to multiple retained run rows: unknown with the
    post-fire arm's reuse-ambiguous demotion reason."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_run_row(
        fixture.task_index,
        "run-strand-2",
        AUTOMATION_ID,
        SESSION_ID,
        fixture.dispatch_ms + 60_000,
    )
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "session-store-reuse-ambiguous"
    assert row["matched_run_ids"] == [RUN_ID, "run-strand-2"]
    assert_report_only(verdict)


def test_null_automation_id_reads_unknown(tmp_path) -> None:
    """An entry with a null automation id: unknown, no join attempted."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    fixture.write_state([exec_entry(fixture.worktree, automation_id=None)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "missing-automation-id"
    assert_report_only(verdict)


def test_non_execute_and_terminal_entries_produce_no_rows(tmp_path) -> None:
    """Negative controls: an authoring-kind entry and a terminal-outcome
    execute entry produce no verdict rows."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [
            exec_entry(fixture.worktree, kind="author"),
            exec_entry(fixture.worktree, outcome="failed"),
            exec_entry(fixture.worktree),  # the in-scope control row
        ]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["automation_id"] == AUTOMATION_ID
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert_report_only(verdict)


def test_stale_worktree_and_missing_branch_leave_no_strand(tmp_path) -> None:
    """An entry whose recorded worktree is gone and whose claim probe fails
    on an infrastructure reason (non-repository root) reads unknown with
    the claim-probe-blind reason: total blindness never renders as an
    all-clear."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [exec_entry(fixture.worktree, worktree=str(tmp_path / "gone-worktree"))]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "claim-probe-blind"
    assert verdict["strands"] == []
    # The probe failure is visible, never silent: the non-repo root's git
    # probe failed for the only candidate, so the consult reports its own
    # blindness instead of an all-clear.
    assert verdict["claim_probe_errors"] >= 1
    assert_report_only(verdict)


def test_genuinely_absent_branch_reads_no_strand(tmp_path) -> None:
    """A real repository whose exec/* listing succeeds but carries no
    branch matching the tracked entry's stem reads zero probe errors: a
    genuine tracked absence, not a blindness. The listing's own claim
    branch (a stem no tracked candidate covers) surfaces as an
    unattributed claim-level consultative row, never as a tracked strand
    and never as a probe error."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/example-plan-t1"])
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [
            exec_entry(
                fixture.worktree,
                worktree=str(tmp_path / "gone"),
                target="docs/history/plans/2026-11-27-other-plan.md",
            )
        ]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["outcome"] == "claim-level"
    assert row["target"] == "example-plan"
    assert row["verdict"] == "unattributed"
    assert "unattributed" in row["reason"]
    assert verdict["claim_probe_errors"] == 0
    assert_report_only(verdict)


def test_unreadable_state_file_reads_unknown(tmp_path) -> None:
    """A state file that is not valid JSON reads unknown with the
    state-unreadable demotion reason, never raising."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    fixture.state_path.write_text("not-json{", encoding="utf-8")

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "state-unreadable"
    assert verdict["strands"] == []
    assert_report_only(verdict)


def test_runs_with_distinct_session_ids_read_reuse_ambiguous(tmp_path) -> None:
    """One automation id joined to run rows carrying distinct session ids:
    unknown with the reuse-ambiguous demotion reason and both run ids."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_run_row(
        fixture.task_index,
        "run-strand-2",
        AUTOMATION_ID,
        "sess-strand-2",
        fixture.dispatch_ms + 60_000,
    )
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "session-store-reuse-ambiguous"
    assert row["matched_run_ids"] == [RUN_ID, "run-strand-2"]
    assert_report_only(verdict)


def test_unparseable_dispatch_instant_reads_unknown(tmp_path) -> None:
    """A run row whose created_at is not numeric: unknown with the
    unparseable-dispatch-instant reason, never stranded."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    conn = sqlite3.connect(fixture.task_index)
    conn.execute(
        "INSERT INTO automation_runs"
        " (run_id, automation_id, session_id, created_at, scheduled_at, outcome)"
        " VALUES (?, ?, ?, NULL, NULL, ?)",
        (RUN_ID, AUTOMATION_ID, SESSION_ID, "succeeded"),
    )
    conn.commit()
    conn.close()
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "unparseable-dispatch-instant"
    assert_report_only(verdict)


def test_claim_branch_stands_keeps_strand_when_worktree_gone(tmp_path) -> None:
    """The claim-branch half's positive path: the recorded worktree is gone
    but a canonical exec/<slug>-t<N> branch lists, so the strand stays in
    scope and its silent-wall verdict still reads stranded."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/example-plan-t1"])
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [exec_entry(fixture.worktree, worktree=str(tmp_path / "gone"))]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["reason"] == "silent-wall-death"
    assert verdict["claim_probe_errors"] == 0
    assert_report_only(verdict)


def test_resume_annotated_target_matches_claim_branch(tmp_path) -> None:
    """The resume-annotated target shape (the annotation carries slashes)
    still matches the exec branch through the stem normalization."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/example-plan-t1"])
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [
            exec_entry(
                fixture.worktree,
                worktree=None,
                target=(
                    "docs/history/plans/2026-11-27-example-plan.md"
                    " (resume: quota; worktree exec/example-plan-t1)"
                ),
            )
        ]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert verdict["claim_probe_errors"] == 0
    assert_report_only(verdict)


def test_sibling_prefix_branch_does_not_match(tmp_path) -> None:
    """A branch whose body only shares the stem as a prefix (exec/foobar
    for stem foo) keeps the tracked strand out of the set: no false
    membership for the tracked entry. The foobar stem itself enumerates
    as its own unattributed claim-level consultative row."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/foobar-t1"])
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [
            exec_entry(
                fixture.worktree,
                worktree=str(tmp_path / "gone"),
                target="docs/history/plans/2026-11-27-foo.md",
            )
        ]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["outcome"] == "claim-level"
    assert row["target"] == "foobar"
    assert "unattributed" in row["reason"]
    assert all(r["target"] != "foo" for r in verdict["strands"])
    assert verdict["claim_probe_errors"] == 0
    assert_report_only(verdict)


def test_pending_and_progress_outcomes_stay_in_strand_set(tmp_path) -> None:
    """pending and progress outcomes are nonterminal strand-set members
    beside in_progress (the outcome half's full pinned vocabulary)."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state(
        [
            exec_entry(fixture.worktree, outcome="pending"),
            exec_entry(fixture.worktree, outcome="progress"),
        ]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 2
    assert {row["outcome"] for row in verdict["strands"]} == {"pending", "progress"}
    assert all(row["verdict"] == "stranded" for row in verdict["strands"])
    assert_report_only(verdict)


def test_usage_only_content_after_dispatch_reads_live(tmp_path) -> None:
    """The content-bearing read's model_usage arm: usage recorded after the
    dispatch instant with no text part reads live."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    add_model_usage_row(fixture.session_store, SESSION_ID, POST_DISPATCH_MS, 123)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "live"
    assert verdict["strands"][0]["reason"] == "session-content-after-dispatch"
    assert_report_only(verdict)


def test_missing_task_index_reads_unknown(tmp_path) -> None:
    """The task-index store missing: unknown/missing-database with
    store=task-index (the task-index-side missing-store arm)."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])
    missing_index = tmp_path / "nonexistent" / "tasks-index.sqlite"

    verdict = run_strand_liveness(
        fixture.payload_with(db_path=str(missing_index)), fixture.repo_root
    )

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "missing-database"
    assert verdict["store"] == "task-index"
    assert verdict["strands"] == []
    assert_report_only(verdict)


def test_missing_task_row_reads_unknown(tmp_path) -> None:
    """The session row exists but the joined task row was pruned:
    unknown with the missing-task-row reason, never stranded."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_session_row(fixture.session_store, SESSION_ID)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unknown"
    assert row["reason"] == "missing-task-row"
    assert_report_only(verdict)


def test_drifted_task_index_reads_unknown(tmp_path) -> None:
    """The task index with a drifted automation_runs table: unknown with
    the store=task-index drift family."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    conn = sqlite3.connect(fixture.task_index)
    conn.execute("ALTER TABLE automation_runs RENAME TO automation_runs_old")
    conn.commit()
    conn.close()
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "missing-table"
    assert verdict["store"] == "task-index"
    assert verdict["strands"] == []
    assert_report_only(verdict)


def test_non_content_record_after_dispatch_stays_stranded(tmp_path) -> None:
    """A post-dispatch record that fails the content gates (zero
    output_tokens usage) is not content-bearing: the strand stays
    stranded, pinning the predicate's negative arm."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    add_run_row(fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID, fixture.dispatch_ms)
    add_task_row(fixture.task_index, SESSION_ID, "error")
    add_session_row(fixture.session_store, SESSION_ID)
    add_model_usage_row(fixture.session_store, SESSION_ID, POST_DISPATCH_MS, 0)
    fixture.write_state([exec_entry(fixture.worktree)])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["reason"] == "silent-wall-death"
    assert_report_only(verdict)


def test_grace_window_mirrors_the_carrier_liveness_constant(tmp_path) -> None:
    """The strand grace window mirrors CARRIER_LIVENESS_GRACE_WINDOW_SECONDS
    (the plan's mirroring pin), so the two consults cannot silently drift
    apart."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import execute_plan_runtime as runtime

    assert (
        runtime.STRAND_LIVENESS_GRACE_WINDOW_SECONDS
        == runtime.CARRIER_LIVENESS_GRACE_WINDOW_SECONDS
    )


def test_all_unevaluable_claims_read_claim_probe_blind(tmp_path) -> None:
    """Nonterminal execute entries whose targets reduce to empty stems are
    unevaluable: when every candidate is unevaluable the consult reads
    unknown/claim-probe-blind, never an all-clear."""
    fixture = StrandFixture(tmp_path, dispatch_s=DISPATCH_PAST_S)
    fixture.write_state(
        [
            exec_entry(fixture.worktree, worktree=None, target=None),
            exec_entry(fixture.worktree, worktree=None, target=" (idle leg)"),
        ]
    )

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "unknown"
    assert verdict["reason"] == "claim-probe-blind"
    assert verdict["strands"] == []
    assert verdict["unevaluable_claim_candidates"] == 2
    # The claim-level enumeration probe fails in the same non-repository
    # root, and its failure is visible beside the unevaluable count.
    assert verdict["claim_probe_errors"] == 1
    assert_report_only(verdict)


def _nested_fixture(tmp_path: Path, name: str) -> StrandFixture:
    """One fixture per sub-case under its own directory, so one test can
    walk several hermetic consult scenarios independently."""
    root = tmp_path / name
    root.mkdir()
    return StrandFixture(root)


STALL_S = NOW_EPOCH - 3 * 60 * 60  # a stall instant past the grace window
RESET_S = NOW_EPOCH + 48 * 60 * 60  # a future quota-window reset instant


def test_claim_branch_without_entry_enumerates_claim_level_candidate(tmp_path) -> None:
    """A live exec/* claim branch whose stem no tracked candidate covers is
    enumerated as a claim-level candidate (the unattributed report-only
    fence reading); two branches sharing the stem dedup to one candidate."""
    fixture = _nested_fixture(tmp_path, "enumeration")
    make_git_repo_with_exec_branches(
        fixture.repo_root, ["exec/unclaimed-plan-t1", "exec/unclaimed-plan-t2"]
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["outcome"] == "claim-level"
    assert row["target"] == "unclaimed-plan"
    assert row["verdict"] == "unattributed"
    assert "unattributed" in row["reason"]
    assert row["automation_id"] is None
    assert row["session_id"] is None
    assert_report_only(verdict)


def test_wall_or_pause_attribution_admits_claim_candidates(tmp_path) -> None:
    """Each admitting leg (commit-message wall token, rate_limited_events
    entry, manifest stop line, recorded-state wall record, ledger
    terminal-failed row) reaches the stranded evaluation past the grace
    window; the same claim with none of the five reads unattributed and
    report-only."""
    # (a) commit-message wall token on the claim branch's last commit
    commit = _nested_fixture(tmp_path, "commit-token")
    make_git_repo_with_exec_branches(commit.repo_root, ["exec/attributed-plan-t1"])
    add_branch_commit(
        commit.repo_root, "exec/attributed-plan-t1",
        "wip: checkpoint before quota wall", STALL_S,
    )
    commit.write_state([])
    verdict = run_strand_liveness(commit.payload_with(), commit.repo_root)
    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert verdict["strands"][0]["reason"] == "strand-resume-recovery"
    assert_report_only(verdict)

    # (b) a rate_limited_events entry naming the target within 24h
    event = _nested_fixture(tmp_path, "rate-event")
    make_git_repo_with_exec_branches(event.repo_root, ["exec/attributed-plan-t1"])
    event.write_state(
        [],
        rate_limited_events=[
            {
                "ts": iso(STALL_S),
                "kind": "turn",
                "target": "docs/history/plans/2026-11-27-attributed-plan.md",
            }
        ],
    )
    verdict = run_strand_liveness(event.payload_with(), event.repo_root)
    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert_report_only(verdict)

    # (a) a session manifest rate-limited stop line naming the target
    manifest = _nested_fixture(tmp_path, "manifest-stop")
    make_git_repo_with_exec_branches(manifest.repo_root, ["exec/attributed-plan-t1"])
    manifest_dir = manifest.repo_root / "execute-plan" / "attributed-plan"
    manifest_dir.mkdir(parents=True)
    (manifest_dir / "manifest.md").write_text(
        f"updated: {iso(NOW_EPOCH - 60 * 60)}\n"
        f"rate_limited: {iso(STALL_S)} run stopped at the usage wall\n",
        encoding="utf-8",
    )
    manifest.write_state([])
    verdict = run_strand_liveness(manifest.payload_with(), manifest.repo_root)
    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert_report_only(verdict)

    # (a/c) a recorded-state wall record: a notes[] stall record naming the stem
    recorded = _nested_fixture(tmp_path, "recorded-wall")
    make_git_repo_with_exec_branches(recorded.repo_root, ["exec/attributed-plan-t1"])
    recorded.write_state(
        [],
        notes=[
            {
                "at": iso(STALL_S),
                "note": "scheduler-turn|attributed-plan claimed by a stalled exec"
                        " session, branch tip frozen",
            }
        ],
    )
    verdict = run_strand_liveness(recorded.payload_with(), recorded.repo_root)
    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert_report_only(verdict)

    # (b/c) the ledger's terminal-failed row joined through the stem's
    # terminal-outcome entry's automation id
    ledger = _nested_fixture(tmp_path, "ledger-terminal")
    make_git_repo_with_exec_branches(ledger.repo_root, ["exec/attributed-plan-t1"])
    add_run_row(
        ledger.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID,
        int(STALL_S * 1000), updated_at_ms=int(STALL_S * 1000),
    )
    conn = sqlite3.connect(ledger.task_index)
    conn.execute("UPDATE automation_runs SET outcome = 'failed' WHERE run_id = ?", (RUN_ID,))
    conn.commit()
    conn.close()
    ledger.write_state(
        [
            exec_entry(
                ledger.worktree,
                worktree=str(ledger.tmp_path / "gone"),
                target="docs/history/plans/2026-11-27-attributed-plan.md",
                outcome="failed",
            )
        ]
    )
    verdict = run_strand_liveness(ledger.payload_with(), ledger.repo_root)
    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    assert verdict["strands"][0]["verdict"] == "stranded"
    assert_report_only(verdict)

    # the negative arm: none of the five legs, the unattributed report-only
    # verdict (consultative row, never stranded, never a dispatch)
    bare = _nested_fixture(tmp_path, "unattributed")
    make_git_repo_with_exec_branches(bare.repo_root, ["exec/unattributed-plan-t1"])
    bare.write_state([])
    verdict = run_strand_liveness(bare.payload_with(), bare.repo_root)
    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unattributed"
    assert "unattributed" in row["reason"]
    assert "dispatch_instant_epoch" not in row
    assert_report_only(verdict)


def test_terminal_child_timestamp_reader_window_is_inclusive_and_uses_event(
        tmp_path) -> None:
    """The local terminal stamp can outlive an old fire_at, and the task
    index event anchors the inclusive reader window with created_at fallback."""
    event_ms = (NOW_EPOCH - 24 * 60 * 60) * 1000
    for terminal_stamp_field in ("updated_at", "created_at"):
        fixture = _nested_fixture(
            tmp_path, "terminal-stamp-" + terminal_stamp_field)
        make_git_repo_with_exec_branches(
            fixture.repo_root, ["exec/attributed-plan-t1"])
        add_run_row(
            fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID,
            event_ms, updated_at_ms=(event_ms
                                     if terminal_stamp_field == "updated_at"
                                     else None))
        conn = sqlite3.connect(fixture.task_index)
        conn.execute(
            "UPDATE automation_runs SET outcome = 'failed' WHERE run_id = ?",
            (RUN_ID,))
        conn.commit()
        conn.close()
        local_stamp = datetime.fromtimestamp(
            event_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        fixture.write_state([
            exec_entry(
                fixture.worktree,
                target="docs/history/plans/2026-11-27-attributed-plan.md",
                outcome="failed", fire_at="2000-01-01T00:00:00Z",
                outcome_checked_at=local_stamp,
            )
        ])

        verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

        assert verdict["status"] == "ok"
        assert len(verdict["strands"]) == 1
        assert verdict["strands"][0]["verdict"] == "stranded"
        assert verdict["strands"][0]["reason"] == "strand-resume-recovery"
        assert_report_only(verdict)


def test_terminal_child_attribution_ends_just_after_event_window(
        tmp_path) -> None:
    """The mapped terminal event no longer attributes a child one second
    beyond the inclusive 24-hour reader window."""
    event_ms = (NOW_EPOCH - 24 * 60 * 60 - 1) * 1000
    for terminal_stamp_field in ("updated_at", "created_at"):
        fixture = _nested_fixture(
            tmp_path, "terminal-after-" + terminal_stamp_field)
        make_git_repo_with_exec_branches(
            fixture.repo_root, ["exec/attributed-plan-t1"])
        add_run_row(
            fixture.task_index, RUN_ID, AUTOMATION_ID, SESSION_ID,
            event_ms, updated_at_ms=(event_ms
                                     if terminal_stamp_field == "updated_at"
                                     else None))
        conn = sqlite3.connect(fixture.task_index)
        conn.execute(
            "UPDATE automation_runs SET outcome = 'failed' WHERE run_id = ?",
            (RUN_ID,))
        conn.commit()
        conn.close()
        # Keep local retention active after the reader's event-time window
        # closes. An incorrect local-stamp-based reader would still
        # attribute this event.
        local_stamp = datetime.fromtimestamp(
            NOW_EPOCH, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        fixture.write_state([
            exec_entry(
                fixture.worktree,
                target="docs/history/plans/2026-11-27-attributed-plan.md",
                outcome="failed", fire_at="2000-01-01T00:00:00Z",
                outcome_checked_at=local_stamp,
            )
        ])

        verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

        assert verdict["status"] == "ok"
        assert len(verdict["strands"]) == 1
        row = verdict["strands"][0]
        assert row["verdict"] == "unattributed"
        assert "unattributed" in row["reason"]
        assert_report_only(verdict)


def test_claim_side_stranded_dispatch_shape_and_fresh_activity_live(tmp_path) -> None:
    """The stranded claim-level row carries the resume-shaped recovery's
    recognition fields (the strand-resume-recovery token keyed beside the
    claim branch name and target stem, the stall instant as the dispatch
    instant); fresh claim activity strictly after the stall instant reads
    live."""
    fixture = _nested_fixture(tmp_path, "dispatch-shape")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/dispatch-plan-t1"])
    add_branch_commit(
        fixture.repo_root, "exec/dispatch-plan-t1",
        "wip: checkpoint before quota wall", STALL_S,
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["reason"] == "strand-resume-recovery"
    assert row["target"] == "dispatch-plan"
    assert row["outcome"] == "claim-level"
    assert row["automation_id"] is None
    assert row["session_id"] is None
    assert row["dispatch_instant_epoch"] == STALL_S
    assert "strand-resume-recovery" in row["detail"]
    assert "exec/dispatch-plan-t1" in row["detail"]
    assert_report_only(verdict)

    live = _nested_fixture(tmp_path, "fresh-activity")
    make_git_repo_with_exec_branches(live.repo_root, ["exec/dispatch-plan-t1"])
    add_branch_commit(
        live.repo_root, "exec/dispatch-plan-t1",
        "wip: checkpoint before quota wall", STALL_S,
    )
    add_branch_commit(
        live.repo_root, "exec/dispatch-plan-t1",
        "wip: resume after the wall", NOW_EPOCH - 30 * 60,
    )
    # The stall attribution rides a recorded-state surface (the last
    # commit carries no wall token once the resume commit landed on top),
    # while the fresh activity rides the branch commit strictly after the
    # stall instant.
    live.write_state(
        [],
        rate_limited_events=[
            {
                "ts": iso(STALL_S),
                "kind": "turn",
                "target": "docs/history/plans/2026-11-27-dispatch-plan.md",
            }
        ],
    )

    verdict = run_strand_liveness(live.payload_with(), live.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "live"
    assert row["reason"] == "claim-activity-after-stall"
    assert_report_only(verdict)


def write_budget_pause_sink(fixture: StrandFixture, text: str) -> None:
    """One budget_pause record in the boundary's sink file (the Budget
    gate protocol's plan-requirements-<slug>.md at the injected repo
    root, the attribution sink leg's first read base)."""
    (fixture.repo_root / "plan-requirements-attributed-plan.md").write_text(
        text, encoding="utf-8"
    )


def test_budget_pause_sink_prefers_paused_at_over_the_first_iso_stamp(tmp_path) -> None:
    """A budget_pause record carrying paused_at dates the claim's stall at
    the pause-recorded instant, never at the future reset time the record
    lists first: the claim reads stranded at the paused_at epoch."""
    fixture = _nested_fixture(tmp_path, "paused-at")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/attributed-plan-t1"])
    write_budget_pause_sink(
        fixture,
        "budget_pause record for attributed-plan\n"
        "runtime: codex\n"
        f"reset_at: {iso(RESET_S)} (reset_epoch {int(RESET_S)})\n"
        f"paused_at: {iso(STALL_S)}\n"
        "binding: primary\n"
        "resume_scheduled: no\n",
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["reason"] == "strand-resume-recovery"
    assert row["dispatch_instant_epoch"] == STALL_S
    assert "budget-pause-record" in row["detail"]
    assert_report_only(verdict)


def test_budget_pause_sink_legacy_record_without_paused_at_keeps_first_iso_reading(tmp_path) -> None:
    """A legacy record without a paused_at line keeps today's first-ISO
    reading unchanged: the reset ISO is the stall epoch and the claim
    stays live inside the grace window until the reset passes."""
    fixture = _nested_fixture(tmp_path, "legacy-fallback")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/attributed-plan-t1"])
    write_budget_pause_sink(
        fixture,
        "budget_pause record for attributed-plan\n"
        "runtime: codex\n"
        f"reset_at: {iso(RESET_S)} (reset_epoch {int(RESET_S)})\n"
        "resume_scheduled: no\n",
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "live"
    assert row["reason"] == "claim-stall-inside-grace-window"
    assert row["dispatch_instant_epoch"] == RESET_S
    assert_report_only(verdict)


def test_budget_pause_sink_malformed_paused_at_fails_open_to_first_iso(tmp_path) -> None:
    """A paused_at value that parses to nothing keeps the legacy first-ISO
    reading: the record degrades to the reset ISO as the stall epoch."""
    fixture = _nested_fixture(tmp_path, "paused-at-malformed")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/attributed-plan-t1"])
    write_budget_pause_sink(
        fixture,
        "budget_pause record for attributed-plan\n"
        f"reset_at: {iso(RESET_S)} (reset_epoch {int(RESET_S)})\n"
        "paused_at: not-a-timestamp\n"
        "resume_scheduled: no\n",
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    row = verdict["strands"][0]
    assert row["verdict"] == "live"
    assert row["dispatch_instant_epoch"] == RESET_S


def test_budget_pause_sink_bulleted_paused_at_line_is_preferred(tmp_path) -> None:
    """A Markdown-bulleted field line (the witnessed sink style) is
    detected like a bare line: the paused instant dates the stall, never
    the future reset epoch."""
    fixture = _nested_fixture(tmp_path, "paused-at-bulleted")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/attributed-plan-t1"])
    write_budget_pause_sink(
        fixture,
        "budget_pause record for attributed-plan\n"
        "- runtime: codex\n"
        f"- reset_at: {iso(RESET_S)} (reset_epoch {int(RESET_S)})\n"
        f"- paused_at: {iso(STALL_S)}\n"
        "- binding: primary\n"
        "- resume_scheduled: no\n",
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["dispatch_instant_epoch"] == STALL_S


def test_budget_pause_sink_reads_the_first_paused_at_line_only(tmp_path) -> None:
    """Several records in one sink: the first paused_at line is the stall,
    even when a later record carries a different paused_at."""
    fixture = _nested_fixture(tmp_path, "first-paused-at-wins")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/attributed-plan-t1"])
    write_budget_pause_sink(
        fixture,
        "budget_pause record for attributed-plan\n"
        f"paused_at: {iso(STALL_S)}\n"
        f"reset_at: {iso(RESET_S)} (reset_epoch {int(RESET_S)})\n"
        f"paused_at: {iso(RESET_S)}\n",
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    row = verdict["strands"][0]
    assert row["verdict"] == "stranded"
    assert row["dispatch_instant_epoch"] == STALL_S


def test_budget_pause_sink_record_without_stamp_or_paused_at_reads_unattributed(tmp_path) -> None:
    """A budget_pause record carrying neither paused_at nor any ISO stamp
    attributes nothing: the claim keeps the report-only unattributed
    reading."""
    fixture = _nested_fixture(tmp_path, "no-stamp")
    make_git_repo_with_exec_branches(fixture.repo_root, ["exec/attributed-plan-t1"])
    write_budget_pause_sink(
        fixture,
        "budget_pause record for attributed-plan\n"
        "runtime: codex\n"
        "thresholds: margin 20, used 90\n"
        "next step: schedule the resume automation\n"
        "resume_scheduled: no\n",
    )
    fixture.write_state([])

    verdict = run_strand_liveness(fixture.payload_with(), fixture.repo_root)

    assert verdict["status"] == "ok"
    assert len(verdict["strands"]) == 1
    row = verdict["strands"][0]
    assert row["verdict"] == "unattributed"
    assert "unattributed" in row["reason"]
    assert "dispatch_instant_epoch" not in row
    assert_report_only(verdict)
