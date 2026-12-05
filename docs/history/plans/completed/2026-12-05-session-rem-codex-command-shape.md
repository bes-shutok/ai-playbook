# Plan: Restore Codex session coverage

Backlog origin: docs/history/backlog/2026-12-05-session-rem-codex-unrecognized-shape-persistent.md
Driving force: efficiency
Surface: agents/skills/session-rem/scripts/session_digest.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/session-rem/scripts/session_digest.py:770
Lean claim: No new machinery or net non-test harness lines. Tighten redundant reader prose in the same file where needed.
Plan review record: .ai-playbook/reviews/2026-12-05-plan-review-session-rem-codex-command-shape-r*.md
Execution budget: 1.0h total, largest task 1.0h
Executed: yes (9674e2cb6)

## Terms

- Session digest: a report of recent agent sessions.
- Rollout: a Codex session file with one JSON record per line.
- Command arguments: the ordered strings that describe a program and its inputs.
- Fixture: an invented rollout used in a test.
- Friction summary: the digest section that groups failures and reports counts.

## Why

The digest reader expects a command to be a string. Codex stores commands as lists of strings in the sampled rollouts. The current reader skipped all 20 sampled sessions at the command check. A rejected command removes the entire session from the digest.

The planning prompt is design input at `docs/history/prompts/plan/2026-12-05-session-rem-codex-command-shape.md`.

## Gist & Examples

TLDR: Restore Codex coverage by reading both command forms, so the digest can use existing sessions efficiently.

Before: A list of command arguments causes the reader to skip the session.

After: The digest retains the session, its messages, and the text and exit status of a failed command.

Edge cases: Legacy command strings retain their exact text. Quoting preserves arguments with spaces or empty text. A list with line breaks uses escaped display on one line. Invalid commands and oversized records retain their current coverage rules.

## Outcome

The digest includes Codex sessions that store command arguments as a list.

- Both command forms yield readable command text.
- Failed commands retain their existing exit-status evidence.
- The friction summary counts Codex failures without exposing command text.
- The data map shows both forms and the rules for rejecting invalid input.

Gate delta: none.

Follow-up disposition rule: Record any separate reason to skip a session found by the comparison. Include its aggregate count. File a backlog item with a planning prompt for a verified coverage gap outside this plan.

## Assumptions

- The existing size limit applies to the whole JSON line before parsing. The Codex reader calls `over_record_ceiling` before it reads the command.
- The local comparison uses the same fixed set of files and time window for both reader versions. The committed fixtures use invented data.

Decision points requiring a grill: Command rendering: maintenance authoring selection, 2026-12-05. Shell quoting preserves argument boundaries for ordinary lists. Escaped JSON keeps arguments with line breaks on one display line. Review reproduced the split output from shell quoting alone. The parser probe confirmed exact legacy text and unchanged rejection for invalid commands.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: the reader keeps session messages and command evidence for a valid list.
- Simplicity: the current command check accepts both forms in one place.

**Done when:**

- A valid list with spaces and an empty argument yields display text that preserves each argument. The same text appears in failure evidence with the exit status. [class: REPOSITORY_TEST]
- In both report views, a failed command with an argument containing CR or LF consumes one line per entry. Its display retains the argument boundaries and exit status. [class: REPOSITORY_TEST]
- A legacy command string yields the exact same command and failure text. Empty lists, lists containing non-strings, missing commands, and empty strings retain the shape-skip result. [class: REPOSITORY_TEST]
- A mixed session preserves its user messages, and oversized records retain their existing coverage count. [class: REPOSITORY_TEST]
- The friction summary uses a fixed label for Codex commands. It counts failures by a numeric exit status or a generic failure class. It excludes command text and paths. [class: REPOSITORY_TEST]
- The Codex data map lists both command forms. A before-and-after local comparison reports only coverage totals and remaining skip counts. [class: IMPLEMENTATION_REQUIRED]

**Ship when:** repository checks pass.

## Review Scope

**Explicit must-fix:**

- `agents/skills/session-rem/scripts/session_digest.py`
- `docs/maintenance/recurring-tasks/friction-audit.md`

**Plan-related extension:** include fixture changes and findings that stem directly from this parsing or data-map change.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-session-rem-codex-command-shape.md
python3 -m unittest discover -s agents/skills/session-rem/tests
git diff --check
```

### Task 1: Read both Codex command forms

Context surface: the Terms and this task.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `docs/maintenance/recurring-tasks/friction-audit.md`

Primary class anchors:
- `_codex_session_record` in `agents/skills/session-rem/scripts/session_digest.py`
- `friction_signals` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] Given a failed command list with spaces and an empty argument, expect quoted arguments and exit status. Verify that the session and its user messages remain visible. [class: REPOSITORY_TEST]
- [x] Given a failed command list with CR or LF in an argument, expect single-line display. Verify that the escaped display retains the original arguments. [class: REPOSITORY_TEST]
- [x] Given a failed Codex command that includes a path and `: `, expect its full text only in session details. Expect the friction summary to show a fixed label and its numeric exit class. Cover the generic failure class when no numeric exit status is available. [class: REPOSITORY_TEST]
- [x] Given a legacy non-empty string, expect identical text. Given empty lists, mixed-type lists, empty strings, and missing commands, expect the existing shape-skip result. [class: REPOSITORY_TEST]
- [x] Pin the coverage count for an oversized record in a valid mixed session. Run the new fixture tests and verify that the list case fails before the edit. [class: REPOSITORY_TEST]
- [x] Accept non-empty lists of strings at the command parsing site. Render ordinary lists with `shlex.join`. Render lists containing CR or LF with `json.dumps(command, ensure_ascii=True)`. Keep legacy strings verbatim. Shorten redundant text in the reader to keep the net non-test harness line count at zero or below. [class: IMPLEMENTATION_REQUIRED]
- [x] Use a fixed label for Codex in `friction_signals`. Derive the class from the final generated suffix. Use a generic failure class if the suffix does not carry a numeric exit status. Keep detailed failure text and other agents' aggregation unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the Codex data map for both command forms. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the fixture suite. Use `scripts/py_guard.sh` to compare aggregate coverage on the same local files with both reader versions. Output aggregate counts and skip reasons only. If the sample is unavailable, record that and use the invented fixture as the coverage witness. [class: REPOSITORY_TEST]
- [x] Commit as `fix: preserve Codex sessions with list commands`. [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

Completed former origin `docs/history/backlog/2026-12-05-session-rem-codex-unrecognized-shape-persistent.md`.

The same 19 local rollouts went from 19 shape skips to four listed sessions
and 15 counted child runs. No new skip reason appeared. All 208 focused tests
passed. The reader derives the friction class from the integer source status
before it formats the detail. This avoids classifying suffix-like text as
a numeric status and retains the saved record format.

## Disposition of question file

Resolution was lean. No operator question was associated with this plan.
