#!/usr/bin/env python3
"""Rearm-on-touch mechanical check for the maintenance Step 0 duty.

Mirrors agents/skills/maintenance/SKILL.md Step 0 and zcode.md ("Recurring
automation recipe"): reads scheduler state state-first, classifies loop state,
applies the three listing-gated bookkeeping edits, and emits a verdict. Never
calls automation primitives; the caller runs any listing or re-arm and may pass
--listing-json.

Decision flow:
1. no state file -> `no-scheduler-state-file`, rc 0;
2. unparseable state JSON -> `malformed`, exit 3;
3. mtime > 1 cadence (2h) -> `stale-state-listing-required` (or listing decides);
4. state-first: parent id + null absence -> `parent-ok`; absence + live child
   (<6h) -> `surrendered-live-child`; undispositioned `parent-paused-empty-queue|`
   note surfaces a pause note; absence >= 2h -> `darkness-rearm-required`;
   absence < 2h -> `listing-required` (`fresh-absence`); null parent id ->
   `listing-required` (`null-parent-id`);
5. with --listing-json: listing decides and applies locked bookkeeping edits
   (parent_automation_id adopt, parent_absent_since set/clear keeping earliest,
   rearm_note clear skipping live bounds).

Output: one JSON verdict line, one human summary line, and `OUTCOME: pass`
(rc 0) or `OUTCOME: tool_error` (rc 3) per scripts/OUTCOME_CONTRACT.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scheduler_state_lock import StateWriteLockTimeout, scheduler_state_write_lock

# Outcome contract (scripts/OUTCOME_CONTRACT.md): the four outcomes and the
# argparse override. A usage violation exits 3 with a final `OUTCOME:
# tool_error` line on stderr before exit (the usage text and the error
# message share that stream); every classified verdict run's final line is
# `OUTCOME: pass` on stdout after the verdict JSON, and the malformed-state
# and unexpected-exception arms end with `OUTCOME: tool_error` on stdout
# after the verdict JSON.
OUTCOME_LABELS = {0: "pass", 1: "fail", 2: "indeterminate", 3: "tool_error"}


class OutcomeArgumentParser(argparse.ArgumentParser):
    """Argument parser whose usage errors exit 3 (tool error) with a final
    `OUTCOME: tool_error` line on stderr before exit, overriding argparse's
    default exit 2; `--help` stays a metadata exit without an `OUTCOME:`
    line."""

    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("%s: error: %s\n" % (self.prog, message))
        sys.stderr.write("OUTCOME: %s\n" % OUTCOME_LABELS[3])
        raise SystemExit(3)

# Cadence period and live-child horizon (maintenance SKILL.md State file
# semantics: darkness at one cadence period; a pending child explains an
# absence only while it is live, fewer than six hours past).
CADENCE = timedelta(hours=2)
LIVE_CHILD_HORIZON = timedelta(hours=6)

# Recognition literals, mirrored from the pinned source of record:
# agents/skills/maintenance/zcode.md ("Recurring automation recipe"). This
# script mirrors, never edits, them.
RECOGNITION_TITLE = "Maintenance scheduler turn"
RECOGNITION_PROMPT_OPENING = "You are the maintenance scheduler for the repository at"

STATE_REL_PATH = ".ai-playbook/scheduler-state.json"

# The empty-queue deliberate-pause record (agents/skills/maintenance/
# state-file.md, the `parent-paused-empty-queue|` notes[] record class).
# When a record stands undispositioned (no later `disposition=` suffix, the
# consuming re-arm records that suffix), the classifier surfaces a note
# beside the verdict; the verdict vocabulary and the exit contract are
# unchanged.
PAUSE_NOTE_PREFIX = "parent-paused-empty-queue|"
LIVE_BOUND_TOKENS = frozenset({
    "reactivation-patch-refused",
    "reactivation-patch-unverified",
    "parent-sync-refused",
    "parent-sync-unverified",
    "refused-fallback-re-create",
    "precheck-absent-leg",
    "refused-delete-leg",
    "rearm-loop-listing-guard",
})

CLASS_PARENT_OK = "parent-ok"
CLASS_SURRENDERED = "surrendered-live-child"
CLASS_DARKNESS = "darkness-rearm-required"
CLASS_LISTING_REQUIRED = "listing-required"
CLASS_STALE = "stale-state-listing-required"
CLASS_NO_STATE_FILE = "no-scheduler-state-file"
CLASS_MALFORMED = "malformed"

# The three fields this script may touch (and nothing else).
BOOKKEEPING_FIELDS = ("parent_automation_id", "parent_absent_since", "rearm_note")


class RearmError(Exception):
    """Loud failure: malformed input or a refused bookkeeping edit (tool
    error, exit 3)."""


# --------------------------------------------------------------------------- #
# Time and state helpers.
# --------------------------------------------------------------------------- #
def parse_iso(value):
    """Parse an ISO-8601 timestamp string; naive values read as UTC."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def iso_z(moment):
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def live_pending_child(state, now):
    """True when a pending children[] entry is live: its fire_at (or
    created_at for idle-time entries) is fewer than LIVE_CHILD_HORIZON past,
    with no failed outcome. A ghost record past the horizon, or one with a
    failed outcome, explains nothing and never suppresses darkness."""
    children = state.get("children")
    if not isinstance(children, list):
        return False
    for entry in children:
        if not isinstance(entry, dict):
            continue
        if entry.get("outcome") == "failed":
            continue
        reference = parse_iso(entry.get("fire_at")) or parse_iso(entry.get("created_at"))
        if reference is None:
            continue
        if (now - reference) < LIVE_CHILD_HORIZON:
            return True
    return False


def standing_pause_record(state):
    """True when notes[] carries the structured `parent-paused-empty-queue|`
    prefix with no later `disposition=` suffix (the deliberate-pause witness
    standing undispositioned; the consuming re-arm records the suffix beside
    the pause note)."""
    notes = state.get("notes")
    if not isinstance(notes, list):
        return False
    for entry in notes:
        if not isinstance(entry, dict):
            continue
        note = entry.get("note")
        if not isinstance(note, str) or not note.startswith(PAUSE_NOTE_PREFIX):
            continue
        if "disposition=" not in note:
            return True
    return False


def pause_verdict_note():
    """The deliberate-pause note surfaced beside the verdict (never a new
    verdict class)."""
    return ("parent-paused-empty-queue pause record standing without a "
            "disposition suffix: the absence is the deliberate pause; read "
            "the recipe's empty-queue termination bullet (consume arm first) "
            "instead of unexplained darkness")


# --------------------------------------------------------------------------- #
# Recognition rule (mirrored literals).
# --------------------------------------------------------------------------- #
def is_recognition_match(entry, repo_root):
    """ENABLED + recipe title + prompt opening + resolved repo root contained.
    A prompt that is missing or not a string can never match (the prompt
    conjuncts are part of the rule)."""
    if not isinstance(entry, dict):
        return False
    if entry.get("enabled") is not True:
        return False
    if str(entry.get("title") or "").strip() != RECOGNITION_TITLE:
        return False
    prompt = entry.get("prompt")
    if not isinstance(prompt, str) or not prompt:
        return False
    if not prompt.startswith(RECOGNITION_PROMPT_OPENING):
        return False
    return repo_root in prompt


def entry_id(entry):
    value = entry.get("automationId")
    return value if isinstance(value, str) and value else None


# --------------------------------------------------------------------------- #
# Listing input.
# --------------------------------------------------------------------------- #
_NOT_JSON_LITERAL = object()


def load_listing(listing_arg):
    """Read --listing-json (an inline JSON object or array literal, a path
    to a listing file, or '-' for stdin). Returns (entries, used).

    Detection attempts the JSON parse of the literal before the path read,
    so a readable file whose bare name parses as a JSON scalar takes the
    shape refusal; such names stay reachable as files via an absolute or
    ./-prefixed path."""
    if listing_arg is None:
        return None, False
    if listing_arg == "-":
        raw = sys.stdin.read()
    else:
        try:
            doc = json.loads(listing_arg)
        except ValueError:
            doc = _NOT_JSON_LITERAL
        if isinstance(doc, (list, dict)):
            return extract_entries(doc), True
        if doc is not _NOT_JSON_LITERAL:
            # Parsed but wrong shape (a JSON scalar literal): the shape
            # refusal, even when a same-named file exists.
            raise RearmError(
                "listing input is neither an array nor an object with a known array field"
            )
        try:
            with open(listing_arg, "r", encoding="utf-8") as handle:
                raw = handle.read()
        except OSError as exc:
            raise RearmError(
                "listing input unreadable: %s; pass an inline JSON object "
                "or array, a path to a listing file, or - for stdin" % exc
            )
    try:
        doc = json.loads(raw)
    except ValueError as exc:
        raise RearmError("listing input is not parseable JSON: %s" % exc)
    return extract_entries(doc), True


def extract_entries(doc):
    """Accept a bare array or an object carrying the array under a known key."""
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        for key in ("automations", "items", "results", "data", "tasks"):
            value = doc.get(key)
            if isinstance(value, list):
                return value
    raise RearmError(
        "listing input is neither an array nor an object with a known array field"
    )


# --------------------------------------------------------------------------- #
# Targeted bookkeeping edit: only the named fields, byte-preserving elsewhere,
# through a temp file plus atomic replace, with the one-retry drift guard.
# --------------------------------------------------------------------------- #
def field_pattern(field):
    return re.compile(r'("%s"\s*:\s*)(null|"(?:[^"\\]|\\.)*")' % re.escape(field))


def insert_field(text, field, new_json):
    """Atomic structural insert of one BOOKKEEPING_FIELDS key into an
    existing state-file text: the new key lands immediately before the
    closing brace, byte-preserving every other byte of the file (the
    pre-field state file self-heals on its next touch instead of ending
    every observation in the same refusal). A memberless object refuses
    (fail-closed: the splice grammar assumes an existing last member)."""
    idx = text.rindex("}")
    if text[:idx].rstrip().endswith("{"):
        raise RearmError("state file is an empty JSON object; refusing an insert")
    return text[:idx] + ',\n  "%s": %s\n' % (field, new_json) + text[idx:]


def apply_bookkeeping(state_path, updates):
    """Apply the named-field edits atomically. A missing field inside
    BOOKKEEPING_FIELDS is inserted atomically in this same loop (the
    witnessed pre-field-file refusal is retired); a missing field outside
    the tool's own tuple still refuses a structural insert. Returns the
    applied-edits dict ({} when nothing changed). Raises RearmError on
    structural surprises."""
    if not updates:
        return {}
    try:
        with scheduler_state_write_lock(
            state_path, operation="rearm-on-touch-bookkeeping"
        ):
            return _apply_bookkeeping_locked(state_path, updates)
    except StateWriteLockTimeout as exc:
        owner = exc.owner or {}
        raise RearmError(
            "scheduler state lock timed out after {:.3f}s (last-recorded "
            "metadata pid={}, operation={}, since={})".format(
                exc.timeout,
                owner.get("pid", "unknown"),
                owner.get("operation", "unknown"),
                owner.get("started_at", "unknown"),
            )
        ) from exc


def _apply_bookkeeping_locked(state_path, updates):
    """Apply already-decided edits while the caller holds the state lock."""
    for _attempt in range(2):
        raw = state_path.read_text(encoding="utf-8")
        try:
            before = json.loads(raw)
        except ValueError as exc:
            raise RearmError("state file turned unparseable mid-run: %s" % exc)
        if not isinstance(before, dict):
            raise RearmError("state file is not a JSON object")
        text = raw
        applied = {}
        for field, value in updates.items():
            new_json = json.dumps(value)
            match = field_pattern(field).search(text)
            if not match:
                if field not in BOOKKEEPING_FIELDS:
                    raise RearmError(
                        "state file has no %s field; refusing a structural insert"
                        % field
                    )
                if field in before:
                    raise RearmError(
                        "state file has a %s value the field pattern cannot "
                        "match; refusing a structural insert" % field
                    )
                text = insert_field(text, field, new_json)
                applied[field] = {"from": "(inserted)", "to": value}
                continue
            if match.group(2) == new_json:
                continue
            text = field_pattern(field).sub(
                lambda m: m.group(1) + new_json, text, count=1
            )
            applied[field] = {"from": before.get(field), "to": value}
        if not applied:
            return {}
        tmp_path = state_path.with_name(
            "%s.rearm-tmp-%d" % (state_path.name, os.getpid())
        )
        try:
            tmp_path.write_text(text, encoding="utf-8")
            if state_path.read_text(encoding="utf-8") == raw:
                os.replace(tmp_path, state_path)
                return applied
        finally:
            if tmp_path.exists():
                tmp_path.unlink()
    raise RearmError("state file drifted twice during bookkeeping; no write performed")


# --------------------------------------------------------------------------- #
# Verdict plumbing.
# --------------------------------------------------------------------------- #
def build_verdict(cls, reason=None, skipped=False, listing_used=False,
                  rearm_required=False, matches=None, bookkeeping=None, notes=None):
    return {
        "check": "rearm-on-touch",
        "class": cls,
        "reason": reason,
        "skipped": skipped,
        "listing_used": listing_used,
        "rearm_required": rearm_required,
        "recognition_matches": matches,
        "bookkeeping": bookkeeping if bookkeeping else None,
        "notes": notes or [],
    }


def human_summary(verdict):
    if verdict["class"] == CLASS_MALFORMED:
        return "rearm-on-touch: FAILED: %s" % (verdict["reason"] or "unspecified")
    bits = ["rearm-on-touch:", verdict["class"]]
    if verdict["reason"]:
        bits.append("reason=%s" % verdict["reason"])
    bits.append("rearm_required=%s" % ("true" if verdict["rearm_required"] else "false"))
    bits.append("listing=%s" % ("used" if verdict["listing_used"] else "none"))
    bits.append("edits=%d" % (len(verdict["bookkeeping"]) if verdict["bookkeeping"] else 0))
    for note in verdict["notes"]:
        bits.append("note: %s" % note)
    return " ".join(bits)


def emit(verdict, stream=None):
    stream = stream or sys.stdout
    print(json.dumps(verdict), file=stream)
    print(human_summary(verdict), file=stream)


# --------------------------------------------------------------------------- #
# Main decision flow.
# --------------------------------------------------------------------------- #
def resolve_repo_root(explicit):
    if explicit:
        return os.path.abspath(explicit)
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True, timeout=30,
        )
        root = out.stdout.strip()
        if root:
            return root
    except Exception:
        pass
    return os.getcwd()


def _parse_structured_live_bound(note):
    """Parse a structured first-line live-bound rearm_note into
    (token, automation_id, recorded_at), or None when invalid."""
    if not isinstance(note, str) or not note.strip():
        return None
    first = note.splitlines()[0].strip()
    parts = [p.strip() for p in first.split("|")] if first.count("|") >= 2 else first.split()
    if len(parts) < 3:
        return None
    token, bound_id, ts_raw = parts[0], parts[1], parts[2]
    if token not in LIVE_BOUND_TOKENS or not bound_id:
        return None
    recorded_at = parse_iso(ts_raw)
    if recorded_at is None:
        return None
    return token, bound_id, recorded_at


def classify_state_first(state, now):
    """The no-listing state-first decision (rc 0 verdicts only)."""
    recorded = state.get("parent_automation_id")
    absent_since = parse_iso(state.get("parent_absent_since"))
    notes = [pause_verdict_note()] if standing_pause_record(state) else []
    if not recorded:
        return build_verdict(CLASS_LISTING_REQUIRED, reason="null-parent-id", notes=notes)
    if absent_since is None:
        parsed_bound = _parse_structured_live_bound(state.get("rearm_note"))
        if parsed_bound is not None and timedelta(0) <= (now - parsed_bound[2]) <= 2 * CADENCE:
            return build_verdict(
                CLASS_LISTING_REQUIRED, reason="live-bound-rearm-note", notes=notes
            )
        return build_verdict(CLASS_PARENT_OK, notes=notes)
    if live_pending_child(state, now):
        return build_verdict(CLASS_SURRENDERED, notes=notes)
    if (now - absent_since) > CADENCE:
        return build_verdict(CLASS_DARKNESS, rearm_required=True, notes=notes)
    return build_verdict(CLASS_LISTING_REQUIRED, reason="fresh-absence", notes=notes)


def classify_with_listing(state, state_path, entries, repo_root, now, stale, notes):
    """The listing-informed decision plus the three listing-gated bookkeeping
    edits (adoption guards, set-or-clear keeping the earliest value,
    armed-again clears)."""
    try:
        with scheduler_state_write_lock(
            state_path, operation="rearm-on-touch-listing-edit"
        ):
            raw = state_path.read_text(encoding="utf-8")
            try:
                fresh_state = json.loads(raw)
            except ValueError as exc:
                raise RearmError("state file turned unparseable mid-run: %s" % exc)
            if not isinstance(fresh_state, dict):
                raise RearmError("state file is not a JSON object")
            return _classify_with_listing_locked(
                fresh_state, state_path, entries, repo_root, now, stale, notes
            )
    except StateWriteLockTimeout as exc:
        owner = exc.owner or {}
        raise RearmError(
            "scheduler state lock timed out after {:.3f}s (last-recorded "
            "metadata pid={}, operation={}, since={})".format(
                exc.timeout,
                owner.get("pid", "unknown"),
                owner.get("operation", "unknown"),
                owner.get("started_at", "unknown"),
            )
        ) from exc


def is_live_bound_rearm_note(note, parent_ids, now):
    """True when note opens with a structured live-bound line matching a known
    defect token, a matched parent automation id, and a timestamp within CADENCE."""
    if not parent_ids:
        return False
    parsed = _parse_structured_live_bound(note)
    if parsed is None:
        return False
    _token, bound_id, recorded_at = parsed
    return bound_id in parent_ids and timedelta(0) <= (now - recorded_at) <= CADENCE


def _classify_with_listing_locked(state, state_path, entries, repo_root, now, stale, notes):
    """Re-evaluate listing evidence against current state while locked."""
    recorded = state.get("parent_automation_id")
    absent_since_raw = state.get("parent_absent_since")
    absent_since = parse_iso(absent_since_raw)
    matches = [e for e in entries if is_recognition_match(e, repo_root)]
    live = live_pending_child(state, now)

    updates = {}
    if stale:
        notes.append("state file stale past one cadence; the listing decided")
    differing = [m for m in matches if entry_id(m) != recorded]
    recorded_live = recorded is not None and any(
        entry_id(e) == recorded and e.get("enabled") is True for e in entries
    )
    if len(differing) == 1 and not recorded_live:
        updates["parent_automation_id"] = entry_id(differing[0])
    elif len(differing) > 1:
        notes.append("multiple differing-id matches; adoption deferred to the "
                     "duplicate-parent tripwire")
    if matches:
        # Armed again: clear absence clock and non-live-bound rearm_note.
        # A missing parent_absent_since key inserts canonical null atomically.
        if absent_since_raw is not None or "parent_absent_since" not in state:
            updates["parent_absent_since"] = None
        bound_ids = {
            entry_id(e)
            for e in entries
            if e.get("enabled") is True
            and isinstance(e.get("prompt"), str)
            and e["prompt"].lstrip().startswith(RECOGNITION_PROMPT_OPENING)
            and repo_root in e["prompt"]
            and entry_id(e)
        }
        if state.get("rearm_note") is not None and not is_live_bound_rearm_note(
            state.get("rearm_note"), bound_ids, now
        ):
            updates["rearm_note"] = None
    elif absent_since is None:
        # First observation of the absence, at this observation's timestamp.
        updates["parent_absent_since"] = iso_z(now)
    # else: the absence persists, so the field keeps its earliest value and is
    # never refreshed; rearm_note is left to its own writers.

    applied = _apply_bookkeeping_locked(state_path, updates)

    # Final classification uses the post-bookkeeping absence value.
    if matches:
        cls, reason, rearm_required = CLASS_PARENT_OK, None, False
    elif live:
        cls, reason, rearm_required = CLASS_SURRENDERED, None, False
    elif not recorded:
        cls, reason, rearm_required = CLASS_LISTING_REQUIRED, "null-parent-id", False
    else:
        effective_absent = updates.get("parent_absent_since", absent_since_raw)
        effective_dt = parse_iso(effective_absent)
        if effective_dt is not None and (now - effective_dt) > CADENCE:
            cls, reason, rearm_required = CLASS_DARKNESS, None, True
        else:
            cls, reason, rearm_required = CLASS_LISTING_REQUIRED, "fresh-absence", False

    if standing_pause_record(state):
        notes.append(pause_verdict_note())

    return build_verdict(
        cls, reason=reason, listing_used=True, rearm_required=rearm_required,
        matches=len(matches), bookkeeping=applied, notes=notes,
    )


def run_check(args, repo_root, state_path, now):
    if not state_path.exists():
        emit(build_verdict(CLASS_NO_STATE_FILE, reason=CLASS_NO_STATE_FILE, skipped=True))
        return 0
    raw = state_path.read_text(encoding="utf-8")
    try:
        state = json.loads(raw)
    except ValueError as exc:
        raise RearmError("scheduler state file is not parseable JSON: %s" % exc)
    if not isinstance(state, dict):
        raise RearmError("scheduler state file is not a JSON object")

    entries, listing_used = load_listing(args.listing_json)

    if listing_used:
        mtime = state_path.stat().st_mtime
        stale = (now - datetime.fromtimestamp(mtime, tz=timezone.utc)) > CADENCE
        emit(classify_with_listing(state, state_path, entries, repo_root, now, stale, []))
        return 0

    mtime = state_path.stat().st_mtime
    if (now - datetime.fromtimestamp(mtime, tz=timezone.utc)) > CADENCE:
        emit(build_verdict(CLASS_STALE))
        return 0
    emit(classify_state_first(state, now))
    return 0


def parse_args(argv):
    parser = OutcomeArgumentParser(
        description="Rearm-on-touch mechanical check (maintenance Step 0). "
                    "Classifies the scheduler state file state-first, applies "
                    "listing-gated bookkeeping, and prints a JSON verdict plus "
                    "a one-line human summary. Never calls automation "
                    "primitives."
    )
    parser.add_argument("--repo-root", default=None,
                        help="repository root (default: git toplevel of cwd)")
    parser.add_argument("--state-path", default=None,
                        help="scheduler state file (default: <repo-root>/"
                             + STATE_REL_PATH + ")")
    parser.add_argument("--listing-json", default=None,
                        help="an inline automation listing JSON object or "
                             "array, a path to a listing JSON file, or - "
                             "for stdin; decision input only")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    now = datetime.now(timezone.utc)
    try:
        repo_root = resolve_repo_root(args.repo_root)
        state_path = (Path(args.state_path) if args.state_path
                      else Path(repo_root) / STATE_REL_PATH)
        rc = run_check(args, repo_root, state_path, now)
    except RearmError as exc:
        emit(build_verdict(CLASS_MALFORMED, reason=str(exc)))
        print("rearm-on-touch: FAILED: %s" % exc, file=sys.stderr)
        print("OUTCOME: %s" % OUTCOME_LABELS[3])
        return 3
    except Exception as exc:  # unexpected: loud fail, never a silent pass
        message = "unexpected %s: %s" % (type(exc).__name__, exc)
        emit(build_verdict(CLASS_MALFORMED, reason=message))
        print("rearm-on-touch: FAILED: %s" % message, file=sys.stderr)
        print("OUTCOME: %s" % OUTCOME_LABELS[3])
        return 3
    # A classified verdict (any class, a skip included) passes on the exit
    # channel; the final OUTCOME line follows the verdict JSON on stdout.
    print("OUTCOME: %s" % OUTCOME_LABELS[0])
    return rc


if __name__ == "__main__":
    sys.exit(main())
