#!/usr/bin/env python3
"""Manifest-free helpers retained for plans authoring and repository checks.

The execute-plan implementation route is host-native and sequential. This
module no longer owns worker manifests, claims, launch lifecycle, or recovery.
It keeps the precondition and carrier-liveness CLI operations plus small
compatibility helpers used by repository tooling.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import runtime_capabilities as capabilities


def _outcome(
    status: str,
    reason_code: str,
    evidence: list[str],
    action_scope: str,
    checkpoint_identity: str,
    generation: int,
    next_action: str,
    **extra: Any,
) -> dict[str, Any]:
    """Build the stable result envelope shared by retained CLI operations."""

    result = {
        "status": status,
        "reason_code": reason_code,
        "evidence": evidence,
        "action_scope": action_scope,
        "checkpoint_identity": checkpoint_identity,
        "generation": generation,
        "next_action": next_action,
    }
    result.update(extra)
    return result


_EVIDENCE_LIMIT_DIMENSIONS = (
    ("evidence criterion exceeds UTF-8 item byte limit", "item bytes"),
    ("evidence criteria exceed UTF-8 aggregate byte limit", "aggregate bytes"),
    ("evidence criteria exceed receipt item-count limit", "count"),
)
_EVIDENCE_PROOF_LINE = "limits are never raised silently without consumer proof"


def _evidence_limit_message(task_id: str, criteria: list[Any], dimension: str, bare_message: str) -> str:
    byte_counts = [len(item.encode("utf-8")) for item in criteria if isinstance(item, str)]
    total = sum(byte_counts)
    if dimension == "item bytes":
        offenders = [
            (len(item.encode("utf-8")), item)
            for item in criteria
            if isinstance(item, str)
            and len(item.encode("utf-8")) > capabilities.MAX_EVIDENCE_ITEM_BYTES
        ]
        details = "; ".join(
            f"{size} UTF-8 bytes, limit {capabilities.MAX_EVIDENCE_ITEM_BYTES}): {item}"
            for size, item in offenders
        )
        return (
            f"task '{task_id}': {bare_message} (over-cap criteria: {details}; split the criteria into "
            f"independently verifiable criteria preserving complete acceptance coverage; {_EVIDENCE_PROOF_LINE}"
        )
    if dimension == "aggregate bytes":
        return (
            f"task '{task_id}': {bare_message} ({total} UTF-8 bytes, limit {capabilities.MAX_EVIDENCE_BYTES}); "
            f"consolidate the criteria (or split them further) so the aggregate fits; {_EVIDENCE_PROOF_LINE}"
        )
    return (
        f"task '{task_id}': {bare_message}: {len(criteria)} criteria supplied; "
        f"consolidate the criteria so the count fits; {_EVIDENCE_PROOF_LINE}"
    )


def _named_evidence_limit_error(task_map: Mapping[str, Mapping[str, Any]], error: ValueError) -> ValueError:
    """Attribute an existing evidence-limit refusal to the task that caused it."""

    message = str(error)
    dimension = next((name for needle, name in _EVIDENCE_LIMIT_DIMENSIONS if needle in message), None)
    if dimension is None:
        return error
    for task_id in sorted(task_map):
        criteria = task_map[task_id].get("required_criteria", [])
        try:
            capabilities.evidence_criterion_ids(criteria)
        except ValueError as task_error:
            if str(task_error) == message:
                return ValueError(
                    _evidence_limit_message(
                        str(task_id),
                        list(criteria) if isinstance(criteria, (list, tuple)) else [],
                        dimension,
                        message,
                    )
                )
    return error


def _checkbox_flip_identity(content: str, *, checked: bool) -> str | None:
    marker = "- [x]" if checked else "- [ ]"
    if not content.startswith(marker):
        return None
    rest = content[len(marker):]
    return rest[1:] if rest.startswith(" ") else rest


def _diff_is_checkbox_marker_only(diff_text: str) -> bool:
    """Recognize a diff made solely of paired unchecked-to-checked flips."""

    removed: list[str] = []
    added: list[str] = []
    for line in diff_text.splitlines():
        if line.startswith("-") and not line.startswith("---"):
            identity = _checkbox_flip_identity(line[1:], checked=False)
            if identity is None:
                return False
            removed.append(identity)
        elif line.startswith("+") and not line.startswith("+++"):
            identity = _checkbox_flip_identity(line[1:], checked=True)
            if identity is None:
                return False
            added.append(identity)
    return bool(removed or added) and sorted(removed) == sorted(added)


def _resolved_facts_dir(repo_root: Path, key: str) -> Path | None:
    try:
        import facts_paths
        raw = facts_paths.resolve_toml_key_raw(repo_root, key)
    except (ImportError, AttributeError):
        return None
    if not isinstance(raw, str) or not raw.strip():
        return None
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = repo_root / candidate
    return candidate.resolve()


def _safe_relative_path(repo_root: Path, value: str) -> str:
    if not value or "\x00" in value:
        raise ValueError("path must be non-empty and NUL-free")
    candidate = Path(value)
    if candidate.is_absolute() or ".." in candidate.parts or value.startswith(("~", "-")):
        raise ValueError("path escapes repository root")
    resolved = (repo_root / candidate).resolve()
    if resolved != repo_root and repo_root not in resolved.parents:
        raise ValueError("path escapes repository root")
    if value.endswith("/") or resolved.is_dir():
        raise ValueError(f"allowed path names a directory; list files explicitly instead of a directory prefix: {value}")
    return resolved.relative_to(repo_root).as_posix()


def _git_commit_matching_reference(repo_root: Path, reference: str) -> bool:
    result = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "--verify", "--quiet", f"{reference}^{{commit}}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.returncode == 0


def _git_head_revision(repo_root: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def _git_is_ancestor(repo_root: Path, ancestor: str, descendant: str) -> bool:
    result = subprocess.run(
        ["git", "-C", str(repo_root), "merge-base", "--is-ancestor", ancestor, descendant],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.returncode == 0


def _artifact_clause_malformation(value: Any, field: str) -> str | None:
    """Describe a malformed artifact clause field value, naming the field."""

    if isinstance(value, str):
        return None if value else f"{field} must be a non-empty string"
    if isinstance(value, (list, tuple)):
        if not value:
            return f"{field} must be a non-empty list of non-empty strings"
        if any(not isinstance(clause, str) or not clause for clause in value):
            return f"{field} must be a list of non-empty strings"
        return None
    return f"{field} must be a non-empty string or a non-empty list of non-empty strings"


def _artifact_contains_malformation(contains: Any) -> str | None:
    """Describe a malformed artifact 'contains' value, naming the field."""

    if contains is None:
        return "contains must be a non-empty string or a non-empty list of non-empty strings"
    return _artifact_clause_malformation(contains, "contains")


def _artifact_must_not_contain_malformation(must_not_contain: Any) -> str | None:
    """Describe a malformed artifact 'must_not_contain' value, naming the field."""

    if must_not_contain is None:
        return None
    return _artifact_clause_malformation(must_not_contain, "must_not_contain")


def verify_preconditions(repo_root: Path | str, document: Mapping[str, Any]) -> dict[str, Any]:
    """Verify plan-declared repository-local predecessor evidence."""

    root = Path(repo_root).resolve()

    def malformed(message: str) -> dict[str, Any]:
        return _outcome("blocked", "precondition-unverified", [message], "repository-read", "precondition:verify", 0, "preserve-and-reconcile", resume_allowed=True, predecessors=[])

    if not root.is_dir():
        return malformed(f"repository root missing or not a directory: {root}")
    if not isinstance(document, Mapping):
        return malformed("malformed predecessors document: expected a JSON object mapping")
    if "predecessors" in document and not isinstance(document["predecessors"], (list, tuple)):
        return malformed("malformed predecessors document: 'predecessors' must be a list")
    predecessors = document.get("predecessors", [])
    head = _git_head_revision(root)
    diagnostics: list[str] = []
    evidence: list[str] = []
    per_predecessor: list[dict[str, Any]] = []

    for declaration in predecessors:
        ref = declaration.get("ref") if isinstance(declaration, Mapping) else None
        outcomes = declaration.get("outcomes") if isinstance(declaration, Mapping) else None
        label = ref if isinstance(ref, str) and ref.strip() else "<missing>"
        if not isinstance(ref, str) or not ref.strip() or not isinstance(outcomes, (list, tuple)) or not outcomes:
            diagnostics.append(f"malformed predecessor declaration: ref={label} requires a non-empty ref and a non-empty outcomes list")
            per_predecessor.append({"ref": label, "verified": False, "verified_by": None})
            continue
        verified_by = None
        attempted: list[str] = []
        malformed_decl = False
        for outcome in outcomes:
            if not isinstance(outcome, Mapping):
                malformed_decl = True
                attempted.append("malformed-outcome")
                continue
            kind = str(outcome.get("kind", ""))
            if kind not in {"history-ref", "ancestry", "artifact", "validator"}:
                malformed_decl = True
                attempted.append(f"unknown-kind {kind or '<missing>'}")
                continue
            if kind == "validator":
                attempted.append("validator (orchestrator-run; exit evidence in manifest.md)")
                continue
            target = outcome.get("value") or outcome.get("path")
            detail = str(target or "<missing>")
            if kind in {"history-ref", "ancestry"} and isinstance(target, str) and target.startswith("-"):
                malformed_decl = True
                attempted.append(f"{kind} {detail} (malformed declaration: leading-dash value)")
                continue
            if kind == "artifact":
                contains_fault = _artifact_contains_malformation(outcome.get("contains"))
                forbidden_fault = _artifact_must_not_contain_malformation(outcome.get("must_not_contain"))
                if not isinstance(outcome.get("path"), str) or contains_fault is not None or forbidden_fault is not None:
                    malformed_decl = True
                    faults = "".join(
                        f": {fault}" for fault in (contains_fault, forbidden_fault) if fault is not None
                    )
                    attempted.append(f"artifact {detail} (malformed declaration{faults})")
                    continue
            attempted.append(f"{kind} {detail}")
            matched = False
            if kind == "history-ref" and isinstance(target, str):
                matched = _git_commit_matching_reference(root, target)
            elif kind == "ancestry" and isinstance(target, str) and head:
                matched = _git_is_ancestor(root, target, head)
            elif kind == "artifact":
                file_text = None
                try:
                    safe_path = _safe_relative_path(root, str(outcome["path"]))
                    file_text = (root / safe_path).read_text(encoding="utf-8")
                except (OSError, ValueError):
                    file_text = None
                if file_text is None:
                    matched = False
                else:
                    declared = outcome["contains"]
                    required = list(declared) if isinstance(declared, (list, tuple)) else [declared]
                    missing = [clause for clause in required if clause not in file_text]
                    forbidden_declared = outcome.get("must_not_contain")
                    if forbidden_declared is None:
                        forbidden: list[str] = []
                    else:
                        forbidden = list(forbidden_declared) if isinstance(forbidden_declared, (list, tuple)) else [forbidden_declared]
                    hits = [clause for clause in forbidden if clause in file_text]
                    matched = not missing and not hits
                    if missing:
                        attempted[-1] += f" (missing required clause: {'; '.join(missing)})"
                    if hits:
                        attempted[-1] += f" (forbidden clause present: {'; '.join(hits)})"
            if matched and verified_by is None:
                verified_by = {"kind": kind, "target": str(target or "")}
        per_predecessor.append({"ref": ref, "verified": verified_by is not None, "verified_by": verified_by})
        if verified_by is not None:
            evidence.append(f"ref={ref} verified by {verified_by['kind']}")
        else:
            note = " (malformed declaration)" if malformed_decl else ""
            diagnostics.append(f"predecessor ref={ref} unverified{note}; outcomes tried: {', '.join(attempted)}")
    if diagnostics:
        return _outcome("blocked", "precondition-unverified", diagnostics, "repository-read", "precondition:verify", 0, "preserve-and-reconcile", resume_allowed=True, predecessors=per_predecessor)
    return _outcome("success", "completed", evidence or ["no predecessors declared"], "repository-read", "precondition:verify", 0, "continue-parent", predecessors=per_predecessor)


_CARRIER_LIVENESS_OPERATION = "carrier-liveness"
# The missed-fire grace window (plan
# 2026-11-12-maintenance-indefinite-operation-stop-gaps Task 4): a recorded
# fire time younger than this is never classified missed, because a fire
# that just happened may still be inside its survey turn and its store row
# may still lag the fire. Bounded default: two hours.
CARRIER_LIVENESS_GRACE_WINDOW_SECONDS = 2 * 60 * 60


def _carrier_liveness_verdict(status: str, reason: str, **extra: Any) -> dict[str, Any]:
    result = {"status": status, "reason": reason}
    result.update(extra)
    return result


def _carrier_liveness_epoch_from_iso(value: str) -> float | None:
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        stamp = datetime.fromisoformat(text)
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.timestamp()


def _carrier_liveness_parent_listing(db_path: Path, automation_id: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Read the recorded parent's listing row from the task-index store with
    maintenance_fire_outcomes.py's conventions (the mode=ro URI connect, then
    the same missing-database / db-error / missing-table / missing-columns
    unknown family; an absent parent row is parent-automation-absent).
    Returns (listing, None) on success or (None, unknown-verdict)."""
    path = Path(db_path) if db_path is not None else None
    if path is None or not path.is_file():
        return None, _carrier_liveness_verdict("unknown", "missing-database", db_path=str(db_path))
    try:
        conn = sqlite3.connect("file:%s?mode=ro" % path.resolve().as_posix(), uri=True)
    except sqlite3.Error as exc:
        return None, _carrier_liveness_verdict("unknown", "db-error", db_path=str(db_path), detail=str(exc))
    try:
        try:
            columns = {row[1] for row in conn.execute("PRAGMA table_info(automations)").fetchall()}
        except sqlite3.Error as exc:
            return None, _carrier_liveness_verdict("unknown", "db-error", db_path=str(db_path), detail=str(exc))
        if not columns:
            return None, _carrier_liveness_verdict("unknown", "missing-table", table="automations")
        import maintenance_fire_outcomes as fire_outcomes
        required = fire_outcomes.REQUIRED_AUTOMATION_COLUMNS | {"last_run_at"}
        if not required.issubset(columns):
            return None, _carrier_liveness_verdict(
                "unknown", "missing-columns", table="automations",
                missing=sorted(required - columns),
            )
        try:
            row = conn.execute(
                "SELECT last_run_at, enabled, lifecycle_status FROM automations"
                " WHERE automation_id = ?",
                (automation_id,),
            ).fetchone()
        except sqlite3.Error as exc:
            return None, _carrier_liveness_verdict("unknown", "db-error", db_path=str(db_path), detail=str(exc))
    finally:
        conn.close()
    if row is None:
        return None, _carrier_liveness_verdict("unknown", "parent-automation-absent", automation_id=automation_id)
    last_run_at, enabled, lifecycle_status = row
    listing = {
        # lastRunAt appears in the listing only after the first run; a
        # non-numeric cell reads the same as an absent one.
        "last_run_at_epoch_ms": last_run_at if isinstance(last_run_at, (int, float)) and not isinstance(last_run_at, bool) else None,
        "parent_enabled": bool(enabled) if isinstance(enabled, int) else None,
        "parent_lifecycle_status": lifecycle_status if isinstance(lifecycle_status, str) else None,
    }
    return listing, None


ZERO_TURN_CENSUS_LOOKBACK_SECONDS = 48 * 60 * 60


def _zero_turn_census_member(status: str, reason: str, **extra: Any) -> dict[str, Any]:
    """Build the additive ``zero_turn_census`` verdict member; the member is
    always present on every carrier-liveness verdict, warning-only, and its
    consumer (a survey turn, report-only) decides."""
    result = {"status": status, "reason": reason, "warnings": [], "markers": []}
    result.update(extra)
    return result


def _zero_turn_census_session_store(payload: Mapping[str, Any], root: Path) -> tuple[Path | None, str | None]:
    """Resolve the session store from the adapter-supplied ``session_db_path``
    payload key only. A shared invocation never infers a store from the
    facts document or the home directory; an absent key yields the census
    unknown marker (``unresolvable-session-store``)."""
    explicit = payload.get("session_db_path")
    if explicit is not None and str(explicit).strip():
        return Path(str(explicit)).expanduser(), None
    return None, "unresolvable-session-store"


def _zero_turn_session_content_after(conn: "sqlite3.Connection", session_id: str, after_ms: int) -> bool:
    """Content-bearing read: an assistant record created after ``after_ms``
    with text parts (the ``part`` table joined on ``message_id``) or output
    tokens above zero (``model_usage`` completed after the same cutoff)."""
    try:
        messages = conn.execute(
            "SELECT id, data FROM message WHERE session_id = ? AND time_created > ?",
            (session_id, after_ms),
        ).fetchall()
    except sqlite3.Error:
        return False
    for message_id, data in messages:
        try:
            record = json.loads(data) if isinstance(data, (str, bytes)) else {}
        except (ValueError, TypeError):
            record = {}
        if not isinstance(record, Mapping) or record.get("role") != "assistant":
            continue
        try:
            parts = conn.execute(
                "SELECT data FROM part WHERE message_id = ?", (message_id,)
            ).fetchall()
        except sqlite3.Error:
            parts = []
        for (part_data,) in parts:
            try:
                part_record = json.loads(part_data) if isinstance(part_data, (str, bytes)) else {}
            except (ValueError, TypeError):
                part_record = {}
            if (
                isinstance(part_record, Mapping)
                and part_record.get("type") == "text"
                and str(part_record.get("text") or "").strip()
            ):
                return True
    try:
        usage = conn.execute(
            "SELECT 1 FROM model_usage WHERE session_id = ? AND completed_at > ?"
            " AND output_tokens > 0 LIMIT 1",
            (session_id, after_ms),
        ).fetchone()
    except sqlite3.Error:
        usage = None
    return usage is not None


def _zero_turn_census_operation(payload: Mapping[str, Any], root: Path, now_epoch: float) -> dict[str, Any]:
    """The fired-but-zero-turn carrier census arm (plan
    2026-11-13-errored-zero-turn-carrier-recovery Task 1).

    Reads failed ``automation_runs`` rows inside the lookback (the
    ``lookback_seconds`` payload key, default
    ``ZERO_TURN_CENSUS_LOOKBACK_SECONDS`` = 48 hours, bounded on
    ``automation_runs.created_at``), joins each to its ``tasks`` row by
    ``tasks.task_id = automation_runs.session_id``, and warns for a run
    whose linked task row reads ``task_status`` ``error`` and whose session
    holds no content-bearing assistant record created after the run's
    ``created_at`` (the witnessed conjunction: the task-status half of the
    warning contract is required, not the task row's mere presence).
    Read-only: every connection opens
    ``file:...?mode=ro`` with ``uri=True`` and nothing is written; every
    query wraps ``sqlite3.Error`` into the verdict, never raising, so the
    census stays warning-only with exit 0."""
    import maintenance_fire_outcomes as fire_outcomes

    task_db_path = fire_outcomes.resolve_db_path(payload.get("db_path"))
    if task_db_path is None or not task_db_path.is_file():
        return _zero_turn_census_member("unknown", "missing-database", db_path=str(task_db_path))
    raw_lookback = payload.get("lookback_seconds")
    if raw_lookback is None:
        lookback_seconds = ZERO_TURN_CENSUS_LOOKBACK_SECONDS
    elif isinstance(raw_lookback, (int, float)) and not isinstance(raw_lookback, bool) and raw_lookback >= 0:
        lookback_seconds = float(raw_lookback)
    else:
        raise ValueError("carrier-liveness lookback_seconds must be a non-negative number of seconds")
    cutoff_ms = int((now_epoch - lookback_seconds) * 1000)
    try:
        task_conn = sqlite3.connect("file:%s?mode=ro" % task_db_path.resolve().as_posix(), uri=True)
    except sqlite3.Error as exc:
        return _zero_turn_census_member("unknown", "db-error", db_path=str(task_db_path), detail=str(exc))
    runs: list[tuple] = []
    titles: dict[str, str] = {}
    try:
        try:
            run_columns = {row[1] for row in task_conn.execute("PRAGMA table_info(automation_runs)").fetchall()}
            task_columns = {row[1] for row in task_conn.execute("PRAGMA table_info(tasks)").fetchall()}
            automation_columns = {row[1] for row in task_conn.execute("PRAGMA table_info(automations)").fetchall()}
        except sqlite3.Error as exc:
            return _zero_turn_census_member("unknown", "db-error", db_path=str(task_db_path), detail=str(exc))
        required_run = {"run_id", "automation_id", "session_id", "created_at", "scheduled_at", "outcome"}
        if not run_columns:
            return _zero_turn_census_member("unknown", "missing-table", table="automation_runs", db_path=str(task_db_path))
        if not required_run.issubset(run_columns):
            return _zero_turn_census_member(
                "unknown", "missing-columns", table="automation_runs",
                missing=sorted(required_run - run_columns), db_path=str(task_db_path),
            )
        if not task_columns:
            return _zero_turn_census_member("unknown", "missing-table", table="tasks", db_path=str(task_db_path))
        if not {"task_id", "task_status"}.issubset(task_columns):
            return _zero_turn_census_member(
                "unknown", "missing-columns", table="tasks",
                missing=sorted({"task_id", "task_status"} - task_columns), db_path=str(task_db_path),
            )
        if automation_columns and {"automation_id", "title"}.issubset(automation_columns):
            # The title join is best-effort: an automations table without a
            # title column still censuses (the warning row's title reads
            # None), the warning itself never depending on the join.
            try:
                titles = {
                    row[0]: row[1]
                    for row in task_conn.execute("SELECT automation_id, title FROM automations").fetchall()
                    if isinstance(row[0], str)
                }
            except sqlite3.Error as exc:
                return _zero_turn_census_member("unknown", "db-error", db_path=str(task_db_path), detail=str(exc))
        try:
            runs = task_conn.execute(
                "SELECT run_id, automation_id, session_id, created_at, scheduled_at"
                " FROM automation_runs WHERE outcome = 'failed' AND created_at >= ?",
                (cutoff_ms,),
            ).fetchall()
            task_statuses = {
                row[0]: row[1]
                for row in task_conn.execute("SELECT task_id, task_status FROM tasks").fetchall()
                if isinstance(row[0], str)
            }
        except sqlite3.Error as exc:
            return _zero_turn_census_member("unknown", "db-error", db_path=str(task_db_path), detail=str(exc))
    finally:
        task_conn.close()

    session_db_path, store_reason = _zero_turn_census_session_store(payload, root)
    if session_db_path is None:
        return _zero_turn_census_member("unknown", store_reason or "unresolvable-session-store")
    if not session_db_path.is_file():
        return _zero_turn_census_member("unknown", "missing-database", db_path=str(session_db_path))
    try:
        session_conn = sqlite3.connect("file:%s?mode=ro" % session_db_path.resolve().as_posix(), uri=True)
    except sqlite3.Error as exc:
        return _zero_turn_census_member("unknown", "db-error", db_path=str(session_db_path), detail=str(exc))
    warnings: list[dict[str, Any]] = []
    markers: list[str] = []
    try:
        try:
            message_count_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(message)").fetchall()}
            part_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(part)").fetchall()}
            usage_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(model_usage)").fetchall()}
        except sqlite3.Error as exc:
            return _zero_turn_census_member("unknown", "db-error", db_path=str(session_db_path), detail=str(exc))
        if not message_count_columns:
            return _zero_turn_census_member("unknown", "missing-table", table="message", db_path=str(session_db_path))
        if not {"id", "session_id", "time_created", "data"}.issubset(message_count_columns):
            return _zero_turn_census_member(
                "unknown", "missing-columns", table="message",
                missing=sorted({"id", "session_id", "time_created", "data"} - message_count_columns),
                db_path=str(session_db_path),
            )
        if part_columns and not {"message_id", "data"}.issubset(part_columns):
            return _zero_turn_census_member(
                "unknown", "missing-columns", table="part",
                missing=sorted({"message_id", "data"} - part_columns), db_path=str(session_db_path),
            )
        if usage_columns and not {"session_id", "completed_at", "output_tokens"}.issubset(usage_columns):
            return _zero_turn_census_member(
                "unknown", "missing-columns", table="model_usage",
                missing=sorted({"session_id", "completed_at", "output_tokens"} - usage_columns),
                db_path=str(session_db_path),
            )
        for run_id, automation_id, session_id, created_at, scheduled_at in runs:
            if not isinstance(session_id, str) or not session_id.strip():
                markers.append("missing-session|run=%s" % (run_id,))
                continue
            # The missing-task branch (the run-to-task join is
            # tasks.task_id = automation_runs.session_id): a failed run
            # inside the lookback with no task row warns nothing and marks.
            if session_id not in task_statuses:
                markers.append("missing-task|run=%s|session=%s" % (run_id, session_id))
                continue
            # The task-status conjunction: the warning contract requires the
            # linked task row to read task_status error, so a failed run
            # whose task row carries any other status warns nothing.
            if task_statuses.get(session_id) != "error":
                continue
            try:
                transcript_rows = session_conn.execute(
                    "SELECT 1 FROM message WHERE session_id = ? LIMIT 1", (session_id,)
                ).fetchone()
            except sqlite3.Error:
                transcript_rows = None
            row_markers: list[str] = []
            if transcript_rows is None:
                row_markers.append("transcript-absent")
            content_after = False if transcript_rows is None else _zero_turn_session_content_after(
                session_conn, session_id, int(created_at)
            )
            if content_after:
                # A contrast run: the session holds a content-bearing
                # assistant record created after the run's created_at, so
                # this run is not a zero-turn carrier.
                continue
            warnings.append({
                "automation_id": automation_id,
                "automation_title": titles.get(automation_id) if isinstance(automation_id, str) else None,
                "session_id": session_id,
                "scheduled_at": scheduled_at,
                "run_id": run_id,
                "markers": row_markers,
            })
    finally:
        session_conn.close()
    return _zero_turn_census_member("ok", "census-complete", warnings=warnings, markers=markers)


def _carrier_liveness_operation(payload: Mapping[str, Any], repo_root: Path | str) -> dict[str, Any]:
    """The read-only missed-fire carrier-liveness verdict (plan
    2026-11-12-maintenance-indefinite-operation-stop-gaps Task 4).

    Classifies the scheduler carrier's fire state from the state file's
    ``next_turn_at`` recorded fire time plus the recorded parent's listing
    state (its ``lastRunAt``) read through the task-index store conventions
    scripts/maintenance_fire_outcomes.py already uses. ``ok`` covers a fire
    not yet due, a fresh fire still inside the two-hour grace window
    (``CARRIER_LIVENESS_GRACE_WINDOW_SECONDS``: a fresh fire is never a
    missed classification), and a fire whose lastRunAt advanced past it;
    ``missed-fire`` requires the recorded fire time past the grace window
    with lastRunAt not advanced past it; an unreadable state file or store
    is ``unknown`` and infers nothing. Read-only: writes nothing. Optional
    payload keys: ``state_path`` (default
    ``<repo-root>/.ai-playbook/scheduler-state.json``), ``db_path`` (default
    the store ``maintenance_fire_outcomes`` resolves), and ``now_epoch``
    (epoch seconds; default the current time, so tests and re-derivations
    pin the clock).

    Every returned verdict also carries the additive ``zero_turn_census``
    member (plan 2026-11-13-errored-zero-turn-carrier-recovery Task 1): the
    fired-but-zero-turn census read runs before and independent of the
    missed-fire early returns, computed from the task-index store plus the
    session store (payload key ``session_db_path`` only; no facts or home
    inference); a store failure yields the census unknown marker with the
    member still present.
    Warning-only report data; the consumer decides."""
    root = Path(repo_root or Path.cwd()).resolve()
    raw_now = payload.get("now_epoch")
    if raw_now is None:
        now_epoch = datetime.now(timezone.utc).timestamp()
    elif isinstance(raw_now, (int, float)) and not isinstance(raw_now, bool):
        now_epoch = float(raw_now)
    else:
        raise ValueError("carrier-liveness now_epoch must be an epoch-seconds number")
    # The census arm runs before and independent of the missed-fire early
    # returns: every verdict below carries the additive member, and a store
    # failure degrades the census to its unknown marker without touching
    # the missed-fire classification.
    census = _zero_turn_census_operation(payload, root, now_epoch)
    verdict = _carrier_liveness_core(payload, root, now_epoch)
    verdict["zero_turn_census"] = census
    return verdict


def _carrier_liveness_core(payload: Mapping[str, Any], root: Path, now_epoch: float) -> dict[str, Any]:
    """The missed-fire classification proper (the state-file read plus the
    recorded parent's listing), split so the census arm wraps every
    verdict."""
    import maintenance_fire_outcomes as fire_outcomes

    state_path = Path(str(payload.get("state_path") or (root / ".ai-playbook" / "scheduler-state.json")))
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _carrier_liveness_verdict("unknown", "state-unreadable", state_path=str(state_path), detail=str(exc))
    if not isinstance(state, Mapping):
        return _carrier_liveness_verdict("unknown", "state-unreadable", state_path=str(state_path), detail="state file is not a JSON object")
    recorded_fire_at = state.get("next_turn_at")
    parent_id = state.get("parent_automation_id")
    if not isinstance(recorded_fire_at, str) or not recorded_fire_at.strip():
        return _carrier_liveness_verdict("unknown", "missing-next-turn-at", state_path=str(state_path))
    fire_epoch = _carrier_liveness_epoch_from_iso(recorded_fire_at)
    if fire_epoch is None:
        return _carrier_liveness_verdict("unknown", "unparseable-next-turn-at", state_path=str(state_path), recorded_fire_at=recorded_fire_at)
    if not isinstance(parent_id, str) or not parent_id.strip():
        return _carrier_liveness_verdict("unknown", "missing-parent-automation-id", state_path=str(state_path), recorded_fire_at=recorded_fire_at)
    context = {
        "recorded_fire_at": recorded_fire_at,
        "recorded_fire_epoch": fire_epoch,
        "parent_automation_id": parent_id,
        "grace_window_seconds": CARRIER_LIVENESS_GRACE_WINDOW_SECONDS,
        "now_epoch": now_epoch,
    }
    if now_epoch < fire_epoch:
        return _carrier_liveness_verdict("ok", "not-yet-due", **context)
    if now_epoch < fire_epoch + CARRIER_LIVENESS_GRACE_WINDOW_SECONDS:
        return _carrier_liveness_verdict("ok", "fresh-fire-inside-grace-window", **context)
    listing, unknown = _carrier_liveness_parent_listing(
        fire_outcomes.resolve_db_path(payload.get("db_path")), parent_id
    )
    if unknown is not None:
        unknown.update(context)
        return unknown
    assert listing is not None
    last_run_ms = listing["last_run_at_epoch_ms"]
    advanced = last_run_ms is not None and last_run_ms > int(fire_epoch * 1000)
    return _carrier_liveness_verdict(
        "ok" if advanced else "missed-fire",
        "last-run-advanced-past-fire" if advanced else "past-grace-window-last-run-not-advanced",
        last_run_advanced=advanced,
        **listing,
        **context,
    )


_STRAND_LIVENESS_OPERATION = "strand-liveness"
# The strand grace window mirrors CARRIER_LIVENESS_GRACE_WINDOW_SECONDS
# (plan 2026-11-28-carrier-work-conservation-and-strand-death-recovery
# Task 2): a strand whose dispatch instant is younger than this is never
# classified stranded, because its owning session may still be inside its
# first turns and its store rows may still lag the dispatch. Bounded
# default: two hours.
STRAND_LIVENESS_GRACE_WINDOW_SECONDS = CARRIER_LIVENESS_GRACE_WINDOW_SECONDS
# The state file's recorded nonterminal outcome set (the strand set's
# outcome half, per the plan's strand term).
_STRAND_NONTERMINAL_OUTCOMES = frozenset({"pending", "progress", "in_progress"})


def _strand_liveness_verdict(status: str, reason: str, **extra: Any) -> dict[str, Any]:
    result = {"status": status, "reason": reason}
    result.update(extra)
    return result


def _strand_target_stem(target: Any) -> str:
    """The plan stem a dispatch target names: annotation cut, basename,
    ``.md`` suffix and plan date prefix stripped, so the stem matches the
    canonical ``exec/<slug>-t<N>`` claim branch shape. Dispatch targets
    can carry annotations (" (idle leg)", " (resume: ...; worktree
    exec/<slug>-t1)") whose text may contain slashes, so the annotation
    is cut on the full target string before taking the basename."""
    stem = str(target or "").split(" (", 1)[0]
    stem = Path(stem).name
    if stem.endswith(".md"):
        stem = stem[: -len(".md")]
    if (
        len(stem) > 11
        and stem[4] == "-"
        and stem[7] == "-"
        and stem[:4].isdigit()
        and stem[5:7].isdigit()
        and stem[8:10].isdigit()
    ):
        stem = stem[11:]
    return stem


def _strand_claim_stands(root: Path, entry: Mapping[str, Any]) -> tuple[bool, bool, bool]:
    """The strand set's claim half: ``(stands, probe_failed, unevaluable)``.
    The entry's recorded worktree still a directory on disk, or a local
    ``exec/*`` claim branch naming the entry's target stem still listing
    (the Branch-claim consult's occupancy notion). A probe failure (git
    missing, non-repository root, nonzero exit, timeout) reads
    not-standing with ``probe_failed`` set; a target that reduces to an
    empty stem is unevaluable, so an unresolvable or unnameable claim
    never invents a strand and the consult can report its own blindness."""
    worktree = entry.get("worktree")
    if isinstance(worktree, str) and worktree.strip():
        candidate = Path(worktree).expanduser()
        if candidate.is_dir():
            return True, False, False
    stem = _strand_target_stem(entry.get("target"))
    if not stem:
        return False, False, True
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "branch", "--list", "exec/*"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return False, True, False
    if result.returncode != 0:
        return False, True, False
    for line in result.stdout.splitlines():
        name = line.strip()
        if name.startswith("* ") or name.startswith("+ "):
            name = name[2:]
        name = name.strip()
        if name.startswith("exec/"):
            body = name[len("exec/"):]
            tail = body[len(stem):] if body.startswith(stem) else None
            if tail is not None and (tail == "" or (tail.startswith("-t") and tail[2:].isdigit())):
                return True, False, False
    return False, False, False


# Claim-level wall-marker commit vocabulary (the span's commit-message
# token leg): the checkpoint commits a pausing session leaves on its own
# claim branch name the wall explicitly.
_STRAND_WALL_COMMIT_TOKENS = (
    "quota wall", "quota-wall", "walled", "quota pause", "quota-pause", "budget pause",
)
# Recorded-state stall vocabulary for the notes[] wall-record leg (the
# witnessed scheduler-turn stall note's own tokens included).
_STRAND_WALL_NOTE_VOCABULARY = (
    "wall", "stall", "frozen", "paused", "pause", "quota", "rate_limited", "budget_pause",
)
# The derived recovery window (the rate-limit event and ledger-terminal
# legs): 24 hours, the landed rate_pressure count's window.
_STRAND_RATE_LIMIT_WINDOW_SECONDS = 24 * 60 * 60
_ISO_STAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?(?:Z|z|[+-]\d{2}:?\d{2})?"
)


def _strand_claim_level_candidates(
    root: Path, covered_stems: set[str]
) -> tuple[list[dict[str, str]], bool]:
    """The claim-level candidate net (span item 1): every live ``exec/*``
    or ``plan/*`` claim branch or worktree whose plan stem no standing
    tracked candidate covers, deduped by target stem (a stem covered only
    by terminal-outcome entries stays eligible). Returns
    ``(candidates, probe_failed)``: a probe failure on the branch or
    worktree set reads as the consult's own blindness, never as an
    invented strand."""
    candidates: dict[str, dict[str, str]] = {}
    probe_failed = False
    try:
        branches = subprocess.run(
            ["git", "-C", str(root), "branch", "--list", "exec/*", "plan/*"],
            capture_output=True, text=True, check=False, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        branches = None
    if branches is None or branches.returncode != 0:
        probe_failed = True
    else:
        for line in branches.stdout.splitlines():
            name = line.strip()
            if name.startswith("* ") or name.startswith("+ "):
                name = name[2:]
            name = name.strip()
            if not (name.startswith("exec/") or name.startswith("plan/")):
                continue
            body = name.split("/", 1)[1]
            stem = re.sub(r"-t\d+$", "", body)
            if not stem or stem in covered_stems:
                continue
            candidates.setdefault(stem, {"stem": stem, "branch": name, "worktree": ""})
    # Worktrees attached to claim branches ride beside the same stems the
    # branch set carries (the Branch-claim consult's worktree half), so a
    # candidate's manifest resolution can use its resolved worktree.
    try:
        worktrees = subprocess.run(
            ["git", "-C", str(root), "worktree", "list", "--porcelain"],
            capture_output=True, text=True, check=False, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        worktrees = None
    if worktrees is None or worktrees.returncode != 0:
        probe_failed = True
    else:
        current_path = ""
        for line in worktrees.stdout.splitlines():
            if line.startswith("worktree "):
                current_path = line[len("worktree "):].strip()
            elif line.startswith("branch ") and current_path:
                ref = line[len("branch "):].strip()
                short = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref
                if short.startswith("exec/") or short.startswith("plan/"):
                    body = short.split("/", 1)[1]
                    stem = re.sub(r"-t\d+$", "", body)
                    if stem and stem not in covered_stems:
                        entry = candidates.setdefault(
                            stem, {"stem": stem, "branch": short, "worktree": current_path}
                        )
                        if not entry.get("worktree"):
                            entry["worktree"] = current_path
            elif not line.strip():
                current_path = ""
    return list(candidates.values()), probe_failed


def _strand_stamp_from_text(text: str) -> float | None:
    """The first ISO stamp in free text (manifest stop lines, notes[]
    records, budget_pause sinks), as epoch seconds."""
    match = _ISO_STAMP_RE.search(text)
    if match is None:
        return None
    return _carrier_liveness_epoch_from_iso(match.group(0))


def _strand_claim_wall_attribution(
    root: Path,
    state: Mapping[str, Any],
    candidate: Mapping[str, str],
    task_conn: "sqlite3.Connection | None",
    now_epoch: float,
) -> tuple[float | None, str | None]:
    """The wall-or-pause attribution predicate (span item 2): the first
    applicable disjunct's ``(stall_epoch, leg)``, ``(None, None)`` reads
    unattributed. Every leg reads an existing surface only (no new state
    field or store); every read failure skips its leg, fail-open, so an
    unevaluable surface never invents an attribution and the report-only
    fence bounds the miss mode. Precedence puts the recorded-state and
    ledger legs (the witnessed stall's evidence classes) ahead of the
    commit-marker and manifest legs."""
    stem = candidate["stem"]
    branch = candidate.get("branch", "")
    worktree = candidate.get("worktree", "")
    window_start = now_epoch - _STRAND_RATE_LIMIT_WINDOW_SECONDS

    # (b/c) the task-index ledger's terminal-failed rows joined through the
    # stem's terminal-outcome entries' automation ids; the row's terminal
    # instant (updated_at, falling back to created_at) is the stall.
    ledger_ids = sorted({
        entry.get("automation_id")
        for entry in state.get("children") or []
        if isinstance(entry, Mapping)
        and isinstance(entry.get("automation_id"), str)
        and entry.get("automation_id").strip()
        and _strand_target_stem(entry.get("target")) == stem
        and entry.get("outcome") not in _STRAND_NONTERMINAL_OUTCOMES
    })
    for automation_id in (ledger_ids if task_conn is not None else []):
        try:
            runs = task_conn.execute(
                "SELECT created_at, updated_at FROM automation_runs"
                " WHERE automation_id = ? AND outcome = 'failed'",
                (automation_id,),
            ).fetchall()
        except sqlite3.Error:
            continue
        for created_at, updated_at in runs:
            stamp = updated_at if isinstance(updated_at, (int, float)) and not isinstance(updated_at, bool) else created_at
            if not isinstance(stamp, (int, float)) or isinstance(stamp, bool):
                continue
            stall = float(stamp) / 1000.0
            if window_start <= stall <= now_epoch:
                return stall, "ledger-terminal-row"

    # (b) the state file's rate_limited_events for the strand's target
    # within the derived 24-hour window (entries carry ts, kind, target).
    for event in state.get("rate_limited_events") or []:
        if not isinstance(event, Mapping):
            continue
        if _strand_target_stem(event.get("target")) != stem:
            continue
        raw_ts = event.get("ts")
        if isinstance(raw_ts, (int, float)) and not isinstance(raw_ts, bool):
            stall = float(raw_ts)
            if stall >= 1e12:  # epoch milliseconds
                stall = stall / 1000.0
        elif isinstance(raw_ts, str):
            parsed = _carrier_liveness_epoch_from_iso(raw_ts)
            if parsed is None:
                continue
            stall = parsed
        else:
            continue
        if window_start <= stall <= now_epoch:
            return stall, "rate-limited-event"

    # (a/c) the notes[] wall records: a stall-vocabulary record naming the
    # strand's stem, branch, or worktree; its at stamp is the stall.
    for note in state.get("notes") or []:
        text = ""
        at_epoch = None
        if isinstance(note, Mapping):
            raw_note = note.get("note")
            if isinstance(raw_note, str):
                text = raw_note
            elif raw_note is not None:
                text = json.dumps(raw_note, ensure_ascii=False)
            at_epoch = _carrier_liveness_epoch_from_iso(str(note.get("at") or ""))
        elif isinstance(note, str):
            text = note
            at_epoch = _strand_stamp_from_text(text)
        lowered = text.lower()
        if not any(token in lowered for token in _STRAND_WALL_NOTE_VOCABULARY):
            continue
        if not any(name and name in text for name in (stem, branch, worktree)):
            continue
        if at_epoch is not None:
            return at_epoch, "recorded-state-wall-record"

    # (c) the boundary's budget_pause record sink (the Budget gate
    # protocol's plan-requirements-<slug>.md file, read-only). The
    # record's paused_at line is the pause-recorded instant, read the
    # same one-record-at-a-time way as the first-ISO fallback; a legacy
    # record without the field keeps that fallback unchanged.
    for base in (root, Path(os.environ.get("TMPDIR") or "/tmp")):
        sink = base / f"plan-requirements-{stem}.md"
        try:
            text = sink.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "budget_pause" not in text:
            continue
        paused = None
        for line in text.splitlines():
            field = line.strip()
            if field.startswith(("-", "*")):
                field = field[1:].strip()
            if not field.startswith("paused_at:"):
                continue
            paused = _carrier_liveness_epoch_from_iso(field.split(":", 1)[1])
            break
        stall = paused if paused is not None else _strand_stamp_from_text(text)
        if stall is not None:
            return stall, "budget-pause-record"

    # (a) the session manifest's rate-limited stop line (the line-initial
    # rate_limited: token followed by an ISO timestamp), resolved by the
    # failure-cap.md manifest convention's repository-relative path inside
    # the resolved worktree, else the primary checkout.
    for base in ([worktree] if worktree else []) + [str(root)]:
        manifest = Path(base) / "execute-plan" / stem / "manifest.md"
        try:
            text = manifest.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            if not line.startswith("rate_limited:"):
                continue
            stall = _strand_stamp_from_text(line)
            if stall is not None:
                return stall, "manifest-stop-line"

    # (a) the commit-message wall token on the claim branch's last commit;
    # the commit date is the stall instant.
    if branch:
        try:
            result = subprocess.run(
                ["git", "-C", str(root), "log", "-1", "--format=%s%x00%ct", branch],
                capture_output=True, text=True, check=False, timeout=10,
            )
        except (OSError, subprocess.SubprocessError):
            return None, None
        if result.returncode == 0 and result.stdout.strip():
            subject, _, raw_ct = result.stdout.partition("\x00")
            lowered = subject.lower()
            if any(token in lowered for token in _STRAND_WALL_COMMIT_TOKENS):
                try:
                    return float(raw_ct.strip()), "commit-wall-token"
                except ValueError:
                    return None, None
    return None, None


def _strand_claim_fresh_activity(
    state: Mapping[str, Any], candidate: Mapping[str, str], root: Path, stall_epoch: float
) -> bool:
    """The landed activity definition, claim-side reading: a nonterminal
    entry stamp or a claim-branch commit strictly after the stall instant
    keeps the lineage live."""
    stem = candidate["stem"]
    for entry in state.get("children") or []:
        if not isinstance(entry, Mapping) or entry.get("outcome") not in _STRAND_NONTERMINAL_OUTCOMES:
            continue
        if _strand_target_stem(entry.get("target")) != stem:
            continue
        stamp = entry.get("created_at") or entry.get("outcome_checked_at")
        parsed = _carrier_liveness_epoch_from_iso(stamp) if isinstance(stamp, str) else None
        if parsed is not None and parsed > stall_epoch:
            return True
    branch = candidate.get("branch", "")
    if branch:
        try:
            result = subprocess.run(
                ["git", "-C", str(root), "log", "--format=%ct", "-n", "20", branch],
                capture_output=True, text=True, check=False, timeout=10,
            )
        except (OSError, subprocess.SubprocessError):
            return False
        if result.returncode == 0:
            for line in result.stdout.splitlines():
                try:
                    if float(line.strip()) > stall_epoch:
                        return True
                except ValueError:
                    continue
    return False


def _strand_claim_row(
    candidate: Mapping[str, str],
    stall_epoch: float | None,
    leg: str | None,
    verdict: str,
    reason: str,
) -> dict[str, Any]:
    """One claim-level candidate's report-only verdict row. The stranded
    class's recognition shape keys the ``strand-resume-recovery`` token
    beside the claim branch name and target stem (the strand's own session
    id is absent by construction), so the consult's dedup guard reads the
    same shape a prior dispatch recorded and still blocks the
    re-dispatch."""
    row: dict[str, Any] = {
        "verdict": verdict,
        "reason": reason,
        "automation_id": None,
        "session_id": None,
        "target": candidate["stem"],
        "outcome": "claim-level",
    }
    if stall_epoch is not None:
        row["dispatch_instant_epoch"] = stall_epoch
    if verdict == "stranded":
        stall_text = datetime.fromtimestamp(stall_epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        row["detail"] = (
            f"strand-resume-recovery {candidate.get('branch', '')} {candidate['stem']}"
            f" stall={stall_text} attribution={leg}"
        )
    else:
        row["detail"] = (
            f"claim branch {candidate.get('branch', '')} stands; consultative only"
        )
    return row


def _strand_liveness_operation(payload: Mapping[str, Any], repo_root: Path | str) -> dict[str, Any]:
    """The read-only strand-liveness consult verdict (plan
    2026-11-28-carrier-work-conservation-and-strand-death-recovery Task 2).

    Reads the scheduler state file (payload key ``state_path``, default
    ``<repo-root>/.ai-playbook/scheduler-state.json``), selects every
    ``children[]`` entry of kind execute whose outcome reads nonterminal
    (``pending``, ``progress``, or ``in_progress``) and whose claim branch
    or recorded worktree still stands, resolves each strand's owning
    session by the fire-ledger join (``automation_runs.automation_id`` to
    ``session_id``; the task row join is ``tasks.task_id =
    automation_runs.session_id``, the zero-turn census's join), reads the
    session store (payload key ``session_db_path`` only), and
    returns per-strand verdicts ``live``, ``stranded``, or ``unknown``
    with reasons. The deadness predicate is pinned: ``stranded`` requires
    the census's witnessed conjunction (the joined task-index row reads a
    terminal error status AND zero content-bearing assistant records
    since the strand's dispatch instant, per
    ``_zero_turn_session_content_after``) AND the grace window elapsed
    since the strand's dispatch instant
    (``STRAND_LIVENESS_GRACE_WINDOW_SECONDS``, mirroring
    ``CARRIER_LIVENESS_GRACE_WINDOW_SECONDS``); a session with no
    terminal-status row reads ``live`` or ``unknown``, never ``stranded``;
    an absent session row reads ``unknown``. Claim-level candidates
    (plan 2026-11-29-strand-detector-untracked-claim-strands): besides the
    tracked set, every live ``exec/*`` or ``plan/*`` claim branch or
    worktree whose plan stem no standing tracked candidate covers is
    enumerated (dedup by target stem; a stem covered only by
    terminal-outcome entries stays eligible) and evaluated through the
    wall-or-pause attribution predicate over existing surfaces only (the
    commit-message wall token, the notes[] wall records and budget_pause
    sink, ``rate_limited_events``, the ledger's terminal-failed rows, the
    manifest rate-limited stop line); an admitted candidate past the
    grace window with no fresh claim activity reads ``stranded`` with the
    ``strand-resume-recovery`` recognition shape, an unattributed
    candidate keeps the report-only fence (``claim-stall-unattributed``,
    consultative row, never a dispatch), and a probe failure on the
    branch or worktree set reads as the consult's own blindness, never as
    an invented strand. Fail-open with the census
    and post-fire verification demotion families: a missing store
    (``missing-database``), schema drift (``missing-table`` /
    ``missing-columns``), no resolvable session
    (``session-store-missing-session``), or a session joined to multiple
    retained rows (``session-store-reuse-ambiguous``) each read
    ``unknown`` with the named reason and dispatch nothing.

    Read-only: every connection opens ``file:...?mode=ro`` with
    ``uri=True`` and nothing is written. Optional payload keys:
    ``state_path``, ``db_path`` (default the store
    ``maintenance_fire_outcomes`` resolves), ``session_db_path``, and
    ``now_epoch`` (epoch seconds; default the current time, so tests and
    re-derivations pin the clock). Warning-only report data; the consumer
    (the survey's Strand-liveness consult arm) decides."""
    root = Path(repo_root or Path.cwd()).resolve()
    raw_now = payload.get("now_epoch")
    if raw_now is None:
        now_epoch = datetime.now(timezone.utc).timestamp()
    elif isinstance(raw_now, (int, float)) and not isinstance(raw_now, bool):
        now_epoch = float(raw_now)
    else:
        raise ValueError("strand-liveness now_epoch must be an epoch-seconds number")
    context = {
        "grace_window_seconds": STRAND_LIVENESS_GRACE_WINDOW_SECONDS,
        "now_epoch": now_epoch,
    }
    state_path = Path(str(payload.get("state_path") or (root / ".ai-playbook" / "scheduler-state.json")))
    context["state_path"] = str(state_path)
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _strand_liveness_verdict("unknown", "state-unreadable", strands=[], detail=str(exc), **context)
    if not isinstance(state, Mapping):
        return _strand_liveness_verdict(
            "unknown", "state-unreadable", strands=[], detail="state file is not a JSON object", **context
        )
    children = state.get("children")
    if not isinstance(children, list):
        return _strand_liveness_verdict("unknown", "missing-children", strands=[], **context)
    strand_entries: list[Mapping[str, Any]] = []
    claim_probe_errors = 0
    unevaluable_claim_candidates = 0
    candidates_seen = 0
    for entry in children:
        if (
            not isinstance(entry, Mapping)
            or entry.get("kind") != "execute"
            or entry.get("outcome") not in _STRAND_NONTERMINAL_OUTCOMES
        ):
            continue
        candidates_seen += 1
        stands, probe_failed, unevaluable = _strand_claim_stands(root, entry)
        if probe_failed:
            claim_probe_errors += 1
        if unevaluable:
            unevaluable_claim_candidates += 1
        if stands:
            strand_entries.append(entry)
    context["claim_probe_errors"] = claim_probe_errors
    context["unevaluable_claim_candidates"] = unevaluable_claim_candidates
    # The claim-level net (besides the tracked candidates): every live
    # exec/* or plan/* claim branch or worktree whose stem no standing
    # tracked candidate covers, deduped by target stem. A probe failure on
    # the branch or worktree set reads as the consult's own blindness,
    # never as an invented strand.
    tracked_stems = {_strand_target_stem(entry.get("target")) for entry in strand_entries}
    claim_candidates, claim_enumeration_failed = _strand_claim_level_candidates(root, tracked_stems)
    if claim_enumeration_failed:
        claim_probe_errors += 1
    context["claim_probe_errors"] = claim_probe_errors
    if not strand_entries and not claim_candidates:
        if claim_enumeration_failed or (
            candidates_seen and claim_probe_errors + unevaluable_claim_candidates == candidates_seen
        ):
            # Every candidate's claim was probe-failed or unevaluable: the
            # consult was fully blind, so an all-clear label would mask the
            # strand population it exists to catch.
            return _strand_liveness_verdict("unknown", "claim-probe-blind", strands=[], **context)
        return _strand_liveness_verdict("ok", "no-standing-strands", strands=[], **context)

    import maintenance_fire_outcomes as fire_outcomes

    task_db_path = fire_outcomes.resolve_db_path(payload.get("db_path"))
    session_db_path, store_reason = _zero_turn_census_session_store(payload, root)
    task_present = task_db_path is not None and task_db_path.is_file()
    session_present = session_db_path is not None and session_db_path.is_file()
    if not (task_present and session_present):
        if not claim_candidates:
            if not task_present:
                return _strand_liveness_verdict(
                    "unknown", "missing-database", strands=[], store="task-index",
                    db_path=None if task_db_path is None else str(task_db_path), **context
                )
            if session_db_path is None:
                return _strand_liveness_verdict(
                    "unknown", store_reason or "unresolvable-session-store", strands=[], **context
                )
            return _strand_liveness_verdict(
                "unknown", "missing-database", strands=[], store="session-store", db_path=str(session_db_path), **context
            )
        # Store-blind consult: tracked strands need store evidence and read
        # unknown per row; the claim-level net reads git and the state file,
        # and its ledger leg is unavailable without the task index.
        blind_rows = [
            _strand_store_blind_row(entry, task_present=task_present, session_present=session_present,
                                    task_db_path=task_db_path, session_db_path=session_db_path)
            for entry in strand_entries
        ]
        # The task index, when readable, still feeds the claim ledger leg.
        task_conn = None
        if task_present:
            try:
                task_conn = sqlite3.connect("file:%s?mode=ro" % task_db_path.resolve().as_posix(), uri=True)
            except sqlite3.Error:
                task_conn = None
        try:
            try:
                claim_rows = _strand_claim_rows(root, state, claim_candidates, task_conn, now_epoch)
            except sqlite3.Error:
                claim_rows = _strand_claim_rows(root, state, claim_candidates, None, now_epoch)
        finally:
            if task_conn is not None:
                task_conn.close()
        blind_rows.extend(claim_rows)
        return _strand_liveness_verdict(
            "ok", "consult-complete", strands=blind_rows,
            store_missing=[name for name, present in (("task-index", task_present), ("session-store", session_present)) if not present],
            **context,
        )
    try:
        task_conn = sqlite3.connect("file:%s?mode=ro" % task_db_path.resolve().as_posix(), uri=True)
    except sqlite3.Error as exc:
        return _strand_liveness_verdict(
            "unknown", "db-error", strands=[], store="task-index", db_path=str(task_db_path), detail=str(exc), **context
        )
    try:
        session_conn = sqlite3.connect("file:%s?mode=ro" % session_db_path.resolve().as_posix(), uri=True)
    except sqlite3.Error as exc:
        task_conn.close()
        return _strand_liveness_verdict(
            "unknown", "db-error", strands=[], store="session-store", db_path=str(session_db_path), detail=str(exc), **context
        )
    rows: list[dict[str, Any]] = []
    try:
        try:
            run_columns = {row[1] for row in task_conn.execute("PRAGMA table_info(automation_runs)").fetchall()}
            task_columns = {row[1] for row in task_conn.execute("PRAGMA table_info(tasks)").fetchall()}
        except sqlite3.Error as exc:
            return _strand_liveness_verdict(
                "unknown", "db-error", strands=[], store="task-index", db_path=str(task_db_path), detail=str(exc), **context
            )
        required_run = {"run_id", "automation_id", "session_id", "created_at"}
        if not run_columns:
            return _strand_liveness_verdict(
                "unknown", "missing-table", strands=[], store="task-index", table="automation_runs", db_path=str(task_db_path), **context
            )
        if not required_run.issubset(run_columns):
            return _strand_liveness_verdict(
                "unknown", "missing-columns", strands=[], store="task-index", table="automation_runs",
                missing=sorted(required_run - run_columns), db_path=str(task_db_path), **context,
            )
        if not task_columns:
            return _strand_liveness_verdict(
                "unknown", "missing-table", strands=[], store="task-index", table="tasks", db_path=str(task_db_path), **context
            )
        if not {"task_id", "task_status"}.issubset(task_columns):
            return _strand_liveness_verdict(
                "unknown", "missing-columns", strands=[], store="task-index", table="tasks",
                missing=sorted({"task_id", "task_status"} - task_columns), db_path=str(task_db_path), **context,
            )
        try:
            session_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(session)").fetchall()}
            message_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(message)").fetchall()}
            part_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(part)").fetchall()}
            usage_columns = {row[1] for row in session_conn.execute("PRAGMA table_info(model_usage)").fetchall()}
        except sqlite3.Error as exc:
            return _strand_liveness_verdict(
                "unknown", "db-error", strands=[], store="session-store", db_path=str(session_db_path), detail=str(exc), **context
            )
        if not session_columns:
            return _strand_liveness_verdict(
                "unknown", "missing-table", strands=[], store="session-store", table="session", db_path=str(session_db_path), **context
            )
        if not {"id"}.issubset(session_columns):
            return _strand_liveness_verdict(
                "unknown", "missing-columns", strands=[], store="session-store", table="session",
                missing=sorted({"id"} - session_columns), db_path=str(session_db_path), **context,
            )
        if not message_columns:
            return _strand_liveness_verdict(
                "unknown", "missing-table", strands=[], store="session-store", table="message", db_path=str(session_db_path), **context
            )
        if not {"id", "session_id", "time_created", "data"}.issubset(message_columns):
            return _strand_liveness_verdict(
                "unknown", "missing-columns", strands=[], store="session-store", table="message",
                missing=sorted({"id", "session_id", "time_created", "data"} - message_columns), db_path=str(session_db_path), **context,
            )
        if part_columns and not {"message_id", "data"}.issubset(part_columns):
            return _strand_liveness_verdict(
                "unknown", "missing-columns", strands=[], store="session-store", table="part",
                missing=sorted({"message_id", "data"} - part_columns), db_path=str(session_db_path), **context,
            )
        if usage_columns and not {"session_id", "completed_at", "output_tokens"}.issubset(usage_columns):
            return _strand_liveness_verdict(
                "unknown", "missing-columns", strands=[], store="session-store", table="model_usage",
                missing=sorted({"session_id", "completed_at", "output_tokens"} - usage_columns), db_path=str(session_db_path), **context,
            )
        for entry in strand_entries:
            rows.append(_strand_liveness_row(
                task_conn, session_conn, entry,
                task_db_path=task_db_path, session_db_path=session_db_path,
                now_epoch=now_epoch,
            ))
        # Claim-level rows: the wall-or-pause attribution predicate admits
        # a candidate to the stranded class; an unattributed candidate
        # keeps the report-only fence (consultative row, never stranded,
        # never a dispatch); the claim-side deadness reading applies the
        # grace window and the landed activity definition, never requiring
        # the joined task-index predicate.
        rows.extend(_strand_claim_rows(root, state, claim_candidates, task_conn, now_epoch))
    finally:
        task_conn.close()
        session_conn.close()
    return _strand_liveness_verdict("ok", "consult-complete", strands=rows, **context)


def _strand_claim_rows(
    root: Path,
    state: Mapping[str, Any],
    claim_candidates: list[Mapping[str, str]],
    task_conn: "sqlite3.Connection | None",
    now_epoch: float,
) -> list[dict[str, Any]]:
    """Claim-level verdict rows. The ledger leg reads the task index only
    when one is open (``task_conn`` None skips it); every other leg reads
    git and the state file, so the verdict survives a store-blind consult."""
    rows: list[dict[str, Any]] = []
    for candidate in claim_candidates:
        stall_epoch, leg = _strand_claim_wall_attribution(
            root, state, candidate, task_conn, now_epoch
        )
        if stall_epoch is None:
            rows.append(_strand_claim_row(candidate, None, None, "unattributed", "claim-stall-unattributed"))
            continue
        if _strand_claim_fresh_activity(state, candidate, root, stall_epoch):
            rows.append(_strand_claim_row(candidate, stall_epoch, leg, "live", "claim-activity-after-stall"))
            continue
        if now_epoch < stall_epoch + STRAND_LIVENESS_GRACE_WINDOW_SECONDS:
            rows.append(_strand_claim_row(candidate, stall_epoch, leg, "live", "claim-stall-inside-grace-window"))
            continue
        rows.append(_strand_claim_row(candidate, stall_epoch, leg, "stranded", "strand-resume-recovery"))
    return rows


def _strand_store_blind_row(
    entry: Mapping[str, Any],
    *,
    task_present: bool,
    session_present: bool,
    task_db_path: Path | None,
    session_db_path: Path | None,
) -> dict[str, Any]:
    """A tracked strand's row when a store is absent: the store evidence
    needed to decide it is missing, so the row reads unknown, never stranded."""
    target = entry.get("target")
    missing_store = "task-index" if not task_present else "session-store"
    db_path = task_db_path if not task_present else session_db_path
    return {
        "verdict": "unknown",
        "reason": "missing-database",
        "automation_id": entry.get("automation_id") if isinstance(entry.get("automation_id"), str) else None,
        "session_id": None,
        "target": target if isinstance(target, str) else None,
        "outcome": entry.get("outcome") if isinstance(entry.get("outcome"), str) else None,
        "store": missing_store,
        "db_path": str(db_path) if db_path is not None else None,
    }


def _strand_liveness_row(
    task_conn: "sqlite3.Connection",
    session_conn: "sqlite3.Connection",
    entry: Mapping[str, Any],
    *,
    task_db_path: Path,
    session_db_path: Path,
    now_epoch: float,
) -> dict[str, Any]:
    """One strand's verdict row; every failure demotes to ``unknown`` with
    the census or post-fire verification demotion family's named reason,
    never raising (the consult stays fail-open and report-only)."""
    target = entry.get("target")
    outcome = entry.get("outcome")
    row: dict[str, Any] = {
        "verdict": "unknown",
        "reason": "unresolved",
        "automation_id": None,
        "session_id": None,
        "target": target if isinstance(target, str) else None,
        "outcome": outcome if isinstance(outcome, str) else None,
    }
    automation_id = entry.get("automation_id")
    if not isinstance(automation_id, str) or not automation_id.strip():
        row.update({"verdict": "unknown", "reason": "missing-automation-id"})
        return row
    row["automation_id"] = automation_id
    # The fire-ledger join: automation-id to session-id resolution through
    # the task-index fire ledger.
    try:
        runs = task_conn.execute(
            "SELECT run_id, session_id, created_at FROM automation_runs WHERE automation_id = ?",
            (automation_id,),
        ).fetchall()
    except sqlite3.Error as exc:
        row.update({"reason": "db-error", "detail": str(exc), "db_path": str(task_db_path)})
        return row
    if not runs:
        row.update({"reason": "session-store-missing-session", "absent_side": "ledger"})
        return row
    session_ids = sorted({r[1] for r in runs if isinstance(r[1], str) and r[1].strip()})
    if not session_ids:
        # Run rows exist but none carries a session id: the ledger side
        # cannot resolve the owning session (the census family's
        # missing-session reason, not reuse-ambiguity).
        row.update({
            "reason": "session-store-missing-session",
            "absent_side": "ledger",
            "matched_run_ids": sorted(str(r[0]) for r in runs),
        })
        return row
    if len(session_ids) > 1:
        row.update({
            "reason": "session-store-reuse-ambiguous",
            "matched_run_ids": sorted(str(r[0]) for r in runs),
        })
        return row
    session_id = session_ids[0]
    row["session_id"] = session_id
    # A session joined to multiple retained run rows is reuse-ambiguous by
    # construction (the post-fire verification arm's demotion shape).
    try:
        joined = task_conn.execute(
            "SELECT run_id FROM automation_runs WHERE session_id = ?", (session_id,)
        ).fetchall()
    except sqlite3.Error as exc:
        row.update({"reason": "db-error", "detail": str(exc), "db_path": str(task_db_path)})
        return row
    if len(joined) > 1:
        row.update({
            "reason": "session-store-reuse-ambiguous",
            "matched_run_ids": sorted(str(r[0]) for r in joined),
        })
        return row
    dispatch_ms_values = [
        r[2] for r in runs
        if isinstance(r[2], (int, float)) and not isinstance(r[2], bool)
    ]
    if not dispatch_ms_values:
        row["reason"] = "unparseable-dispatch-instant"
        return row
    dispatch_ms = int(max(dispatch_ms_values))
    dispatch_epoch = dispatch_ms / 1000
    row["dispatch_instant_epoch"] = dispatch_epoch
    # The session row's presence in the session store: an absent session
    # row reads unknown, never stranded.
    try:
        present = session_conn.execute(
            "SELECT 1 FROM session WHERE id = ?", (session_id,)
        ).fetchone()
    except sqlite3.Error as exc:
        row.update({"reason": "db-error", "detail": str(exc), "db_path": str(session_db_path)})
        return row
    if present is None:
        row.update({"reason": "session-store-missing-session", "absent_side": "store"})
        return row
    # The joined task-index row (tasks.task_id = automation_runs.session_id,
    # the zero-turn census's join): a row with no terminal error status
    # reads live, never stranded.
    try:
        task_row = task_conn.execute(
            "SELECT task_status FROM tasks WHERE task_id = ?", (session_id,)
        ).fetchone()
    except sqlite3.Error as exc:
        row.update({"reason": "db-error", "detail": str(exc), "db_path": str(task_db_path)})
        return row
    if task_row is None:
        row["reason"] = "missing-task-row"
        return row
    task_status = task_row[0] if isinstance(task_row[0], str) else None
    if task_status != "error":
        row.update({"verdict": "live", "reason": "task-row-not-terminal-error", "task_status": task_status})
        return row
    content_after = _zero_turn_session_content_after(session_conn, session_id, dispatch_ms)
    if content_after:
        row.update({"verdict": "live", "reason": "session-content-after-dispatch"})
        return row
    if now_epoch < dispatch_epoch + STRAND_LIVENESS_GRACE_WINDOW_SECONDS:
        row.update({"verdict": "live", "reason": "dispatch-inside-grace-window"})
        return row
    row.update({"verdict": "stranded", "reason": "silent-wall-death"})
    return row


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--operation",
        choices=("precondition", _CARRIER_LIVENESS_OPERATION, _STRAND_LIVENESS_OPERATION),
        required=True,
    )
    parser.add_argument("--predecessors-file", type=Path)
    parser.add_argument(
        "--input",
        help="inline JSON object passed as one argument (never a file path or per-key flags); "
        "for carrier-liveness the object keys are all optional: state_path "
        "(default <repo-root>/.ai-playbook/scheduler-state.json), db_path "
        "(default the task-index store maintenance_fire_outcomes resolves), "
        "and now_epoch (epoch seconds; default the current time); "
        "for strand-liveness the keys are the same plus session_db_path "
        "(the session store; default the census's resolution chain)",
    )
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--runtime",
        choices=("zcode",),
        default=None,
        help="the active runtime adapter; zcode fills db_path and session_db_path "
        "with the ZCode store defaults when the input omits them; absent, no store is read",
    )
    args = parser.parse_args(argv)
    try:
        payload = json.loads(args.input) if args.input else {}
        if args.runtime == "zcode" and isinstance(payload, dict):
            import maintenance_fire_outcomes as fire_outcomes_defaults

            ledger_default, session_default = fire_outcomes_defaults.zcode_default_paths()
            payload["db_path"] = payload.get("db_path") or str(ledger_default)
            payload["session_db_path"] = payload.get("session_db_path") or str(session_default)
        if args.operation == "precondition":
            if args.predecessors_file is None:
                parser.error("--predecessors-file is required for --operation precondition")
            try:
                predecessors_document = json.loads(
                    args.predecessors_file.read_text(encoding="utf-8")
                )
            except (OSError, json.JSONDecodeError) as exc:
                result = _outcome(
                    "blocked",
                    "precondition-unverified",
                    [f"predecessors file could not be read or parsed: {args.predecessors_file}: {exc}"],
                    "repository-read",
                    "precondition:verify",
                    0,
                    "preserve-and-reconcile",
                    resume_allowed=True,
                    predecessors=[],
                )
            else:
                result = verify_preconditions(args.repo_root, predecessors_document)
        elif args.operation == _CARRIER_LIVENESS_OPERATION:
            # The carrier-liveness dispatch branch (plan
            # 2026-11-12-maintenance-indefinite-operation-stop-gaps Task 4):
            # a read-only verdict, no state_path requirement and no
            # authoring adapter; the payload keys are optional injection
            # points so tests can pin the state file, the store, and the
            # clock. Warning-only: the verdict exits 0 and its consumer
            # (a survey turn, report-only) decides.
            if not isinstance(payload, Mapping):
                raise ValueError("carrier-liveness input must be a JSON object")
            result = _carrier_liveness_operation(payload, args.repo_root)
        elif args.operation == _STRAND_LIVENESS_OPERATION:
            # The strand-liveness dispatch branch (plan
            # 2026-11-28-carrier-work-conservation-and-strand-death-recovery
            # Task 2): a read-only verdict beside carrier-liveness, no
            # state_path requirement and no authoring adapter; the payload
            # keys are optional injection points so tests can pin the
            # state file, both stores, and the clock. Warning-only: the
            # verdict exits 0 and its consumer (the survey's
            # Strand-liveness consult arm) decides.
            if not isinstance(payload, Mapping):
                raise ValueError("strand-liveness input must be a JSON object")
            result = _strand_liveness_operation(payload, args.repo_root)
        print(json.dumps(result, sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"execute-plan runtime operation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
