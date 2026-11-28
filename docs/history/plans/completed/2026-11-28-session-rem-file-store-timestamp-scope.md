# Plan: Keep Ancillary Records from Hiding Session Evidence

Backlog origin: docs/history/backlog/2026-11-28-session-rem-file-stores-drop-readable-sessions.md
Driving force: code-quality
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/tests/test_codex_adapter.py, agents/skills/session-rem/tests/test_claude_code_adapter.py, docs/maintenance/recurring-tasks/friction-audit.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/session-rem/scripts/session_digest.py:569
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-session-rem-file-store-timestamp-scope-r*.md
Execution budget: 1.5h total, largest task 1.5h
Executed: yes (00b64319189eea60db828bef0c14bf7b1b29f160)
Language guidelines: [Python](projects/.ai-playbook/python_guidelines.md)

## Terms

- **Required record:** A record kind that carries session content or establishes session identity and needs a usable timestamp for the reader's existing window rules.
- **Ancillary record:** A record kind that carries no session content in the current adapter. Its usable timestamp still contributes to the window; a missing or unusable timestamp does not.

## Why

Both file-store adapters reject a whole session when any record has a missing or unusable timestamp, before they decide whether that record kind carries session content. A paired synthetic reproduction retained one valid in-window session until it added a content-free record without a timestamp, which changed the result to a whole-session skip. The live skip totals do not show how many real sessions have this cause.

## Gist & Examples

TLDR: Make timestamp checks depend on record kind, so ancillary records do not hide usable session evidence for code-quality.

Before, the same digest window contains a valid in-window session record and an ancillary record without a usable timestamp. Each file-store adapter rejects the whole session before it checks the ancillary record's kind.

After, the adapter keeps the valid session. The missing timestamp on the content-free record does not invalidate the session. A missing or malformed timestamp on a required record still produces a shape skip.

Edge cases: A valid timestamp on an ancillary record keeps its existing contribution to the time window. If a Claude transcript has a session ID but no usable timestamp on any record, skip it as a shape error because it has no window evidence; do not let an empty timestamp list raise an uncaught exception. Invalid JSON, malformed required payloads, and oversized lines keep their current skip or size behavior. The Codex and Claude Code stores keep separate coverage lines.

## Outcome

The Codex and Claude Code readers keep usable sessions when an unrelated content-free record lacks a timestamp.

- The Codex reader lists a session with valid in-window evidence even if an ancillary record has no usable timestamp.
- The Claude Code reader does the same for its current record-kind model.
- A Claude transcript with a session ID but no usable timestamps is counted as a shape skip because it has no window evidence, without raising an uncaught exception.
- Malformed required records still count as skips, and valid ancillary timestamps keep their current window behavior.

Gate delta: no machinery, gate, refusal, fence, protocol, schema field, dispatch pause, or external survey is added or removed.

## Assumptions

- The paired synthetic reproduction isolates the timestamp-ordering mechanism; it does not attribute all live skips to that mechanism. Basis: the backlog row and matching investigation entry.
- The session-rem skill forbids direct store reads, and names the recurring-task data map as the source for store shapes. Basis: `agents/skills/session-rem/SKILL.md`.
- The change can stay within the existing adapter code lines by classifying record kinds before applying the timestamp requirement. Basis: the current inline timestamp blocks in both adapter functions.

Decision points requiring a grill: none remain.

## Documentation Impact Assessment

The `docs/maintenance/recurring-tasks/friction-audit.md` data map is the canonical description of the Codex and Claude Code file-store records. Update it to state that Codex `session_meta` and `event_msg` records and Claude Code `user` and `assistant` records still require usable timestamps. Other top-level record kinds carry no extracted session content; their usable timestamps still contribute to the window, but a missing or unusable timestamp does not reject the session. The data map does not give a finite list of those other kinds, so the change must not invent one. No other documentation needs a change.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each adapter lists a valid in-window session beside a timestamp-free ancillary record, still counts malformed required records as skips, and the Claude reader safely skips a transcript with no usable timestamps.
- Compatibility: line-size limits, JSON and payload checks, valid ancillary timestamp handling, read-only access, and separate coverage lines remain intact.
- Evidence: a guarded before/after run uses the same time window and reports the Codex and Claude Code coverage separately; it does not claim that every live skip came from this defect.

**Done when:** Both focused adapter suites pass, and the guarded live run records before/after coverage for each file store with the same time window.

**Ship when:** none; this repository change has no deployment or external-owner condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Task 1)

**Tests:**
- `agents/skills/session-rem/tests/test_codex_adapter.py` (Task 1)
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (Task 1)

**Documentation:**
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 1)

**Plan-related extension:** A change outside these paths is in scope only when it implements this task, fixes a regression from it, closes wiring or documentation implied by it, or contradicts a contract it changes.

**Out of scope; reject unless plan-related:**
- ZCode adapter and tests; this defect is in the two file-store adapters.
- Coverage counters or new record-kind telemetry; the existing reader cannot attribute all live skips, and this plan needs no new instrumentation.
- Size caps or output policy; the defect is timestamp validation before record-kind classification.

## Validation Commands

Run each command from the repository root under the memory guard:

```bash
scripts/py_guard.sh python3 -m unittest discover -s agents/skills/session-rem/tests -p 'test_codex_adapter.py'
scripts/py_guard.sh python3 -m unittest discover -s agents/skills/session-rem/tests -p 'test_claude_code_adapter.py'
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base 51e65cb5c562f413a0177261c8fa9c6f1a5a6fb6 --head 4adc03be4919f5857e42c1480bd7456435ce9100 --plan docs/history/plans/2026-11-28-session-rem-file-store-timestamp-scope.md
bash scripts/check-no-em-dash.sh added-lines --base main
PUBLIC_HYGIENE_REPO_ROOT="$PWD" bash scripts/scan-public-hygiene.sh --files agents/skills/session-rem/scripts/session_digest.py agents/skills/session-rem/tests/test_codex_adapter.py agents/skills/session-rem/tests/test_claude_code_adapter.py
```

For the live acceptance check, run the existing reader under `scripts/py_guard.sh` from `agents/skills/session-rem/`, with one recorded UTC `--start` and `--end` pair before and after the change. Compare only the Codex and Claude Code coverage lines. Store access stays read-only.

### Task 1: Make timestamp requirements depend on record kind

Context surface: the Terms, this task, and the session-rem skill's existing read-only and size-limit rules.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_codex_adapter.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`
- `docs/maintenance/recurring-tasks/friction-audit.md`

Primary class anchors:
- `_codex_session_record` and `_claude_session_record` in `agents/skills/session-rem/scripts/session_digest.py`
- `WindowTests` in `agents/skills/session-rem/tests/test_codex_adapter.py`
- `WindowTests` in `agents/skills/session-rem/tests/test_claude_code_adapter.py`

- [x] Add a Codex regression case: given valid in-window `session_meta` and `event_msg` records plus an ancillary top-level record with a missing or unusable timestamp, expect the session to be listed and the invalid ancillary timestamp not to contribute a time to the window.
- [x] Add a Claude Code regression case: given valid in-window `user` or `assistant` records plus an ancillary top-level record with a missing or unusable timestamp, expect the session to be listed and the invalid ancillary timestamp not to contribute a time to the window.
- [x] Add a Claude Code regression case: given a transcript with a session ID and only ancillary records whose timestamps are missing or unusable, expect a shape skip and no uncaught exception because no record provides window evidence.
- [x] Pin the required-record failure in both existing adapter suites: given a missing or malformed timestamp on a required record, expect the session to be skipped and the skip count to increase.
- [x] Implement the smallest inline change in each adapter: require usable timestamps for Codex `session_meta` and `event_msg`, and Claude Code `user` and `assistant`; keep required-payload checks; for other top-level kinds, ignore a missing or unusable timestamp and preserve the existing window contribution of a usable one.
- [x] Before building the Claude `SessionRecord`, treat an empty timestamp set as a shape skip so an ancillary-only transcript without a usable time does not call `min([])` or `max([])`.
- [x] Update the data map to describe this generic rule without inventing a fixed list of ancillary kinds; it names the record kinds whose content the reader extracts, while the reader accepts other top-level kinds as content-free records.
- [x] Keep the reader's line-size cap, JSON and required-payload validation, read-only behavior, and separate store coverage unchanged.
- [x] Run → expect GREEN: the two focused adapter suites and the guarded before/after live coverage check pass with the same time window.
- [x] Verify the parser's non-test line count does not grow; add no helper, metric, counter, gate, or other machinery.
- [x] Commit: `fix: scope file-store timestamps to content records` (4adc03be4919f5857e42c1480bd7456435ce9100)

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-28-session-rem-file-stores-drop-readable-sessions.md`: implemented by this plan; the Codex and Claude Code file-store readers now require usable timestamps only for content records. The backlog item is deleted in the same archive commit.

## Disposition of question file

No question file listed this plan under `docs/history/questions/` when the archive was prepared. Resolution: lean. No operator answer was required. The deciding commit is the archive move and backlog deletion commit.
