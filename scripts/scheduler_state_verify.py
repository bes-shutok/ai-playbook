#!/usr/bin/env python3
"""Read-only scheduler-state verifier: asserts the recorded schema-4 shape
and the keep-caps of `.ai-playbook/scheduler-state.json`; never writes.

Plan: docs/history/plans/2026-11-24-state-edit-corruption-inline-recovery-gap.md,
section "### Task 2: implement the read-only verifier (GREEN)". The verifier is
the standard post-write check a maintenance turn runs after every targeted
state edit, so a corruption is caught by a fixed check whose verdict does not
depend on per-turn improvisation.

Check inventory (derived at execution from the contract homes, not duplicated
in the plan):
- agents/skills/maintenance/state-file.md: the schema-4 state example (the
  required top-level fields, the schema field's recorded value, and the
  children entry keys), the optional `children[].note` member (absent stays
  valid, a present value must be a string), the children keep-last-20 cap
  ("The `children` array keeps the last 20 entries"), and the newest-30
  prefix-scoped retention caps for the `carrier-exit|` and
  `carrier-retry-arm|` notes classes (each counted within its own prefix);
- agents/skills/maintenance/survey-arms.md (the carrier-liveness consult
  bullet): the carrier-liveness notes newest-30 prefix-scoped retention cap
  ("retention keeps at most the newest 30 of them ... pruning only older
  notes carrying the `carrier-liveness|` prefix; unrelated notes[] entries
  are never touched").

Tolerances the recorded contract carries:
- additive unknown top-level fields are tolerated: the required-field check
  is presence-based, not an exhaustive shape match;
- a notes entry may be an object (the `{"at", "note"}` record shape, with the
  `{"ts", "note"}` legacy spelling tolerated) or a plain string (the witnessed
  legacy shape); an entry that is neither object nor string (a bare boolean,
  the witnessed corruption shape) is a finding naming the entry.

Outcome contract (scripts/OUTCOME_CONTRACT.md): exit 0 pass, 1 fail, 3 tool
error. Findings print one per line naming the violated contract term; a clean
run ends with the final `OUTCOME: pass` line on stdout, a findings run ends
with `OUTCOME: fail`, and unreadable or malformed input ends with
`OUTCOME: tool_error` (no traceback). Exactly one final `OUTCOME:` line per
run, on stdout. A usage violation overrides argparse to exit 3 (message on
stderr, the final `OUTCOME: tool_error` line on stdout); `--help` is a
metadata exit with no `OUTCOME:` line. No indeterminate class is modeled: a
parseable document either conforms (exit 0) or carries findings (exit 1).

Read-only pledge: the script opens the checked path read-only and performs no
write, no temp file, and no atomic replace anywhere.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

# Outcome contract (scripts/OUTCOME_CONTRACT.md).
OUTCOME_PASS = "pass"
OUTCOME_FAIL = "fail"
OUTCOME_TOOL_ERROR = "tool_error"

STATE_REL_PATH = ".ai-playbook/scheduler-state.json"

# The carrier-liveness notes prefix (survey-arms.md, the carrier-liveness
# consult bullet; the one-shot-fire-outcome pattern's prefix-scoped shape).
CARRIER_LIVENESS_PREFIX = "carrier-liveness|"

# The carrier-exit and carrier-retry-arm notes prefixes (state-file.md, the
# two keyed note-class paragraphs; the same prefix-scoped newest-30 shape,
# each cap counted within its own prefix only).
CARRIER_EXIT_PREFIX = "carrier-exit|"
CARRIER_RETRY_ARM_PREFIX = "carrier-retry-arm|"

# The ceiling-boundary turn-note class (the indefinite-operation dispatch
# continuation plan Task 1): the boundary turn's own `turn_note` carries one
# of the hyphenated markers; the note must name a compliant disposition
# (a verified handoff or the operator-park route) or the boundary walk ran
# unverified. The survey's carrier-liveness telemetry notes are a different
# arm's records and stay outside this class.
CEILING_BOUNDARY_NOTE_MARKER = "ceiling-boundary"
CEILING_BOUNDARY_COMPLIANT_TOKENS = (
    "verified handoff",
    "rebind-handoff|",
    "loop-exit:operator-park",
    "operator-park route",
    "pending_rearm park",
)


class ToolError(Exception):
    """The script could not perform its check reliably (unreadable input,
    malformed JSON, or an unheld operating-context assumption): tool error,
    exit 3, never a domain finding."""


class SchedulerStateVerify:
    """The behavior owner: loads the state document read-only and returns the
    findings list against the recorded schema-4 contract. The check
    inventory's sources are the two contract homes above; the constants below
    mirror them and never edit them."""

    # Required top-level fields (state-file.md schema-4 state example).
    # Presence-based: an unknown additive field is tolerated, a missing
    # required field is a finding.
    REQUIRED_TOP_LEVEL_FIELDS = (
        "schema",
        "last_run_at",
        "parent_automation_id",
        "parent_automation_form",
        "parent_absent_since",
        "next_turn_at",
        "pending_dispatch",
        "authoring_cycle_gate",
        "pending_rearm",
        "execution_queue",
        "execution_priority",
        "parked_dependencies",
        "park_proposals",
        "queued_execution",
        "rate_limited_events",
        "rate_limited_dedup_ledger",
        "correction_authorizations",
        "survey",
        "decision",
        "decision_reason",
        "quota_at_decision",
        "pricing_cache",
        "turn_error",
        "rearm_note",
        "children",
        "notes",
        "consecutive_failures",
        "consecutive_turn_errors",
        "alert",
    )

    # Required children entry keys (state-file.md children[] entry example).
    CHILDREN_REQUIRED_KEYS = (
        "automation_id",
        "kind",
        "target",
        "created_at",
        "requested_at",
        "fire_at",
        "quota_status",
        "outcome",
        "outcome_checked_at",
        "progress_mark",
        "resume_count",
        "outcome_reason",
        "dispatch_plan_sha",
        "quota_signal",
        "worktree",
    )

    # Keep-caps: children keep-last-20 (state-file.md scoping note);
    # carrier-liveness notes newest-30 prefix-scoped (survey-arms.md,
    # the carrier-liveness consult bullet); carrier-exit and
    # carrier-retry-arm notes newest-30 prefix-scoped (state-file.md, the
    # two keyed note-class paragraphs).
    CHILDREN_KEEP_CAP = 20
    CARRIER_LIVENESS_KEEP_CAP = 30
    CARRIER_EXIT_KEEP_CAP = 30
    CARRIER_RETRY_ARM_KEEP_CAP = 30

    # The recorded schema version (state-file.md schema-4 example): a present
    # schema field carrying a different value is one finding; absence stays a
    # required-field finding (presence-based tolerance for everything else).
    SCHEMA_VERSION = 4

    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        """Read the checked file read-only and parse it. An unreadable file
        or malformed JSON raises ToolError (exit 3), never a schema finding."""
        try:
            raw = self.path.read_bytes()
        except OSError as exc:
            raise ToolError("scheduler state file unreadable: %s" % exc)
        try:
            return json.loads(raw.decode("utf-8"),
                              parse_constant=self._reject_non_standard_constant)
        except (ValueError, UnicodeDecodeError) as exc:
            raise ToolError("scheduler state file is not parseable JSON: %s" % exc)

    @staticmethod
    def _reject_non_standard_constant(name):
        """NaN/Infinity are not valid JSON (RFC 8259); python's decoder
        accepts them by default, so reject them into the tool-error arm
        (a sanctioned writer computing a nan value would land spec-malformed
        bytes this verifier must not wave through)."""
        raise ValueError("non-standard JSON constant: %s" % name)

    def findings(self, state):
        """The check inventory over a loaded document; returns the findings
        list (empty when the recorded shape holds)."""
        found = []
        if not isinstance(state, dict):
            found.append(
                "top level: state document is not a JSON object "
                "(schema-4 records an object; no field checks run)"
            )
            return found

        found.extend(self._required_field_findings(state))
        found.extend(self._schema_value_findings(state))
        found.extend(self._children_findings(state))
        found.extend(self._notes_findings(state))
        found.extend(self._ceiling_boundary_note_findings(state))
        return found

    def _ceiling_boundary_note_findings(self, state):
        """The ceiling-boundary turn-note class (the dispatch continuation
        plan Task 1): a `turn_note` carrying the hyphenated ceiling-boundary
        marker must name a compliant disposition (a verified handoff or the
        operator-park route); a note naming neither means the boundary walk
        ran unverified, a report-only finding. The survey's carrier-liveness
        telemetry notes are a different arm's records and never enter."""
        found = []
        turn_note = state.get("turn_note")
        if not isinstance(turn_note, str):
            return found
        if CEILING_BOUNDARY_NOTE_MARKER not in turn_note:
            return found
        for token in CEILING_BOUNDARY_COMPLIANT_TOKENS:
            if token in turn_note:
                return found
        found.append(
            "ceiling-boundary turn note names neither a verified handoff "
            "nor an operator-park record (the dispatch continuation plan "
            "Task 1): turn_note carries the %r marker without any "
            "compliant disposition token; the boundary walk ran unverified"
            % CEILING_BOUNDARY_NOTE_MARKER
        )
        return found

    def _required_field_findings(self, state):
        found = []
        for field in self.REQUIRED_TOP_LEVEL_FIELDS:
            if field not in state:
                found.append(
                    "missing required top-level field: %s "
                    "(state-file.md schema-4 example; presence check)"
                    % field
                )
        return found

    def _schema_value_findings(self, state):
        found = []
        if "schema" in state and state["schema"] != self.SCHEMA_VERSION:
            found.append(
                "schema: value %r, not the recorded schema %d "
                "(state-file.md schema-4 example)"
                % (state["schema"], self.SCHEMA_VERSION)
            )
        return found

    def _children_findings(self, state):
        found = []
        children = state.get("children")
        if not isinstance(children, list):
            found.append(
                "children: not an array (state-file.md schema-4 records an "
                "array; found %s)" % type(children).__name__
            )
            return found
        if len(children) > self.CHILDREN_KEEP_CAP:
            found.append(
                "children keep-cap exceeded: %d entries recorded, cap %d "
                "(state-file.md: children keeps the last %d entries)"
                % (len(children), self.CHILDREN_KEEP_CAP, self.CHILDREN_KEEP_CAP)
            )
        for index, entry in enumerate(children):
            if not isinstance(entry, dict):
                found.append(
                    "children[%d]: entry is not an object (state-file.md "
                    "schema-4 records object entries; found %s: %r)"
                    % (index, type(entry).__name__, entry)
                )
                continue
            for key in self.CHILDREN_REQUIRED_KEYS:
                if key not in entry:
                    found.append(
                        "children[%d]: missing required key %s "
                        "(state-file.md children[] entry example)" % (index, key)
                    )
            if "note" in entry and not isinstance(entry["note"], str):
                found.append(
                    "children[%d]: note member is not a string (found %s: "
                    "%r); state-file.md records an optional string "
                    "`children[].note` member, absent staying valid"
                    % (index, type(entry["note"]).__name__, entry["note"])
                )
        return found

    def _notes_findings(self, state):
        found = []
        notes = state.get("notes")
        if not isinstance(notes, list):
            found.append(
                "notes: not an array (state-file.md schema-4 records an "
                "array; found %s)" % type(notes).__name__
            )
            return found
        liveness_count = 0
        exit_count = 0
        retry_arm_count = 0
        for index, entry in enumerate(notes):
            text = self._note_text(entry)
            if isinstance(text, str) and text.startswith(CARRIER_LIVENESS_PREFIX):
                liveness_count += 1
            if isinstance(text, str) and text.startswith(CARRIER_EXIT_PREFIX):
                exit_count += 1
            if isinstance(text, str) and \
                    text.startswith(CARRIER_RETRY_ARM_PREFIX):
                retry_arm_count += 1
            if isinstance(entry, (dict, str)):
                continue
            found.append(
                "notes[%d]: entry is neither object nor string (%s, %r); "
                "the schema tolerates object entries and plain-string "
                "entries" % (index, type(entry).__name__, entry)
            )
        if liveness_count > self.CARRIER_LIVENESS_KEEP_CAP:
            found.append(
                "carrier-liveness notes keep-cap exceeded: %d entries with "
                "the %s prefix, cap %d (survey-arms.md: retention keeps at "
                "most the newest %d, prefix-scoped; unrelated notes[] "
                "entries are never touched)"
                % (liveness_count, CARRIER_LIVENESS_PREFIX,
                   self.CARRIER_LIVENESS_KEEP_CAP, self.CARRIER_LIVENESS_KEEP_CAP)
            )
        if exit_count > self.CARRIER_EXIT_KEEP_CAP:
            found.append(
                "carrier-exit notes keep-cap exceeded: %d entries with "
                "the %s prefix, cap %d (state-file.md: retention keeps at "
                "most the newest %d, prefix-scoped; unrelated notes[] "
                "entries are never touched)"
                % (exit_count, CARRIER_EXIT_PREFIX,
                   self.CARRIER_EXIT_KEEP_CAP, self.CARRIER_EXIT_KEEP_CAP)
            )
        if retry_arm_count > self.CARRIER_RETRY_ARM_KEEP_CAP:
            found.append(
                "carrier-retry-arm notes keep-cap exceeded: %d entries with "
                "the %s prefix, cap %d (state-file.md: retention keeps at "
                "most the newest %d, prefix-scoped; unrelated notes[] "
                "entries are never touched)"
                % (retry_arm_count, CARRIER_RETRY_ARM_PREFIX,
                   self.CARRIER_RETRY_ARM_KEEP_CAP,
                   self.CARRIER_RETRY_ARM_KEEP_CAP)
            )
        return found

    @staticmethod
    def _note_text(entry):
        """The note text a prefix count reads: a plain string entry's own
        text, or an object entry's `note` member when it is a string."""
        if isinstance(entry, str):
            return entry
        if isinstance(entry, dict):
            value = entry.get("note")
            if isinstance(value, str):
                return value
        return None

    def run(self):
        """One classified run: returns (exit code, findings). The checked
        path is only ever read."""
        state = self.load()
        found = self.findings(state)
        if found:
            return 1, found
        return 0, []


def resolve_repo_anchor():
    """The repo anchor: the git toplevel of the working directory (not the
    process cwd as an anchor in itself). Unresolvable when the working
    directory is not inside a git checkout: a tool error (an unheld
    operating-context assumption)."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ToolError("repo anchor unresolved (git toplevel): %s" % exc)
    root = out.stdout.strip()
    if not root:
        raise ToolError("repo anchor unresolved: git printed no toplevel")
    return root


class OutcomeArgumentParser(argparse.ArgumentParser):
    """Argument parser whose usage errors exit 3 (tool error), overriding
    argparse's default exit 2; the usage text and the error message share
    stderr and the final `OUTCOME: tool_error` line goes to stdout so every
    classified run still ends with exactly one final `OUTCOME:` line on
    stdout. `--help` stays a metadata exit without an `OUTCOME:` line."""

    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("%s: error: %s\n" % (self.prog, message))
        print("OUTCOME: %s" % OUTCOME_TOOL_ERROR)
        raise SystemExit(3)


def parse_args(argv):
    parser = OutcomeArgumentParser(
        description="Read-only scheduler-state verifier: asserts the "
                    "recorded schema-4 shape and the keep-caps of the "
                    "scheduler state file; never writes. Prints findings "
                    "one per line and ends with exactly one final "
                    "OUTCOME: line (pass, fail, or tool_error)."
    )
    parser.add_argument(
        "path", nargs="?", default=None,
        help="scheduler state file to check (default: %s relative to the "
             "repo anchor, the git toplevel)" % STATE_REL_PATH,
    )
    return parser.parse_args(argv)


def emit_tool_error(exc):
    """The tool-error ending: evidence line on stdout (never a traceback),
    exactly one final `OUTCOME: tool_error` line on stdout."""
    print("scheduler-state verify: %s" % exc)
    print("OUTCOME: %s" % OUTCOME_TOOL_ERROR)


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.path is not None:
            state_path = Path(args.path)
        else:
            state_path = Path(resolve_repo_anchor()) / STATE_REL_PATH
        code, found = SchedulerStateVerify(state_path).run()
    except ToolError as exc:
        emit_tool_error(exc)
        return 3
    except Exception as exc:  # unexpected: loud tool error, never a traceback
        emit_tool_error("unexpected %s: %s" % (type(exc).__name__, exc))
        return 3
    if found:
        for line in found:
            print(line)
        print("OUTCOME: %s" % OUTCOME_FAIL)
        return code
    print("scheduler-state verify: %s: no findings (schema-4 shape and "
          "keep-caps hold)" % state_path)
    print("OUTCOME: %s" % OUTCOME_PASS)
    return code


if __name__ == "__main__":
    try:
        code = main()
        sys.stdout.flush()  # surface a dead stdout as an exception here,
        # never as an exit-code override at interpreter shutdown
    except SystemExit:
        # a usage error or --help with a dead stdout still exits with its
        # own code (3 and 0): guarded flush here, and on flush failure
        # point fd 1 at devnull so the interpreter's shutdown flush cannot
        # override the re-raised exit code (the BaseException arm's guard)
        try:
            sys.stdout.flush()
        except BaseException:
            try:
                os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
            except OSError:
                pass
        raise
    except BaseException as exc:  # any unhandled failure (a post-verdict
        # print failure such as EPIPE included): exactly one final
        # `OUTCOME: tool_error` line on stdout and exit 3, never a bare
        # exit colliding with the findings class for exit-only callers
        try:
            emit_tool_error("unexpected %s: %s" % (type(exc).__name__, exc))
            sys.stdout.flush()
        except BaseException:
            # stdout itself is unwritable (the EPIPE shape): point fd 1 at
            # devnull so the interpreter's shutdown flush cannot override
            # the exit code
            try:
                os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
            except OSError:
                pass
        code = 3
    sys.exit(code)
