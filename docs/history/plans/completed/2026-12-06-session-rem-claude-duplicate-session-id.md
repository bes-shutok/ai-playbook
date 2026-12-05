# Plan: session-rem reader merges Claude Code transcripts that share a session ID

Backlog origin: docs/history/backlog/2026-12-04-session-rem-claude-duplicate-session-id.md
Driving force: code-quality, simplicity
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/SKILL.md, docs/maintenance/recurring-tasks/friction-audit.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-session-rem-claude-duplicate-session-id.md
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-session-rem-claude-duplicate-session-id-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 1h
Executed: yes (17ec8fb31)

## Terms

- Session ID: the `sessionId` value of the first record in a transcript file that carries one; the reader already uses it as the record's `session_id`.
- Transcript file: one `.jsonl` file under the Claude Code projects folder. Resuming or forking a session writes a new file.
- Shared history: the records a resumed or forked transcript file copies from its source session. They keep the original session ID and the original tool call ids.
- Ending: where a transcript file stops: its last timestamp and its last assistant text.
- Merged record: the one record the reader lists for all transcript files with one session ID.
- Earlier endings: the new list on a record that holds the endings of the merged files other than the latest one.
- Record: one session block in `records.jsonl` and one card in `digest.md`.
- Coverage count: the "sessions listed" number the digest prints for a store.
- Friction tally: the per-tool failure counts in the digest section "Friction signals".

## Why

One Claude Code session can own several transcript files, because a resumed session copies its history into a new file. The reader lists one record for each file, so the coverage count and the friction tally count the same history more than once. On 2026-12-04 one session ID was listed three times and 63 failure entries were counted three times.

## Gist & Examples

TLDR: the Claude Code reader lists one merged record for each session ID and keeps every distinct ending on it, because the digest counts must be correct (code-quality) and the fix reuses the reader's existing key (simplicity).

Before: three transcript files carry session ID `178daad9-...`. The digest lists three sessions. The friction tally counts each of the 63 shared failure entries three times. The three cards each show one ending.

After: the same three files give one record. The coverage count lists one session. Each of the 95 distinct failure entries counts once. The record shows the latest ending as its outcome and the two other endings under "earlier endings".

Before: two files share a session ID, and both ran `git status` twice in the shared history. After: the merged record keeps `git status` twice, not four times. A repeated command that really ran twice stays visible.

Before: a session with one transcript file prints a card without any earlier-endings section. After: the card is byte-identical to today's card.

## Outcome

The Claude Code reader reports each session once and still shows how each of its transcript files ended.

- The coverage count lists one session for each Claude Code session ID.
- Failure entries that appear in several transcript files of one session count once in the friction tally.
- Independent failures with similar wording still count separately, because each entry carries its own tool call id.
- Each distinct ending of a merged session stays visible on its card.

Gate delta: adds one optional record field (`earlier_endings`) and one merge step in the Claude Code adapter, with no new gate, refusal, check, or protocol layer. The addition is priced by the operator's answer in the question file named in `Operator decision` and by the 2026-12-04 day folder witness (63 shared failure entries counted three times). It removes nothing.

Follow-up disposition: the `oversize` and shape-skip counters stay per transcript file, and only files listed in the window merge; a session whose files fall on different days lists on each day it is active. A mismatch found later gets its own backlog row. Files that copy history but carry a different first-record session ID are not merged; a 2026-12-06 store probe found one such pair (15 shared tool results, one shared failure entry), and a duplicate of that shape gets its own backlog row. The merged `turn_count` is the largest per-file value, so it undercounts sibling forks like the ask and command counts do. The Codex and ZCode adapters list one record for each of their own session keys and have no witnessed duplicate. A duplicate found later in those stores gets its own backlog row.

## Assumptions

- assume the session ID is the first record's `sessionId`, as the adapter already reads it; basis: a probe of the 2026-12-04 transcript files showed three files whose first record carries `178daad9-c1c6-40d8-9a2b-0b7732a4a87e`, while two of them also carry a second session ID on later records.
- assume shared history repeats the same failure entry text, which starts with the tool call id; basis: the same probe counted 63 failure entries present in all three files and 95 distinct entries in their union, so entries unique to one file are real extra failures.
- assume the files of one session ID never describe two different sessions; basis: the adapter already uses the session ID as the record key, and the daily roster sorts on it.
- assume an ordered merge keyed by value and occurrence number keeps repeated asks and commands that really repeated, because shared history repeats them at equal counts in each file; basis: the simpler alternative (drop every repeated value) would hide a real second `git status`, and the simpler alternative (keep the longest file only) is option 2 of the question file, which the operator did not choose.
- assume the persisted key tuple stays unchanged and the new key is emitted only when non-empty; basis: the existing record-key tests compare against that tuple, and conditional emission keeps every other record byte-equal.
- assume no coverage field is added: the card's earlier-endings section already shows that files merged; basis: the simplest change that satisfies the operator's answer.
Decision points requiring a grill: merge versus keep-latest versus keep-all: option 1 "Merge shared history", operator answer in docs/history/questions/answered/2026-12-04-session-rem-claude-duplicate-session-id.md, 2026-12-04, affects Task 1 and Task 2

## Evaluation Criteria

**Quality dimensions:**
- Correctness of counts: three files with one session ID give one listed session and each distinct failure entry counted once.
- Evidence kept: every distinct ending of the merged files stays on the record; a repeated command that really ran twice stays twice.
- Compatibility: a session with one transcript file produces a record and card equal to today's; the saved records stay readable by the monthly distill pass.
- Plain docs: the skill text and the data map describe the merge in the same words the code uses.

**Done when:**
- The Claude Code adapter's focused test suite and the session-rem suite pass, including cases for the merge rules above.
- The coverage count, friction tally, card, and `records.jsonl` for a three-file fixture match the After example.

**Ship when:**
- none: the change is repository-owned and needs no release step.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Task 1)
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (Task 1, merge cases)

**Documentation:**
- `agents/skills/session-rem/SKILL.md` (Task 2)
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- the Codex and ZCode adapter functions in `agents/skills/session-rem/scripts/session_digest.py`; no witnessed duplicate, frozen by this plan
- the monthly distill functions in `agents/skills/session-rem/scripts/session_digest.py`; they read the saved records unchanged, frozen by this plan

## Validation Commands

```bash
cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests
cd ../../.. && bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh --files agents/skills/session-rem/scripts/session_digest.py agents/skills/session-rem/SKILL.md docs/maintenance/recurring-tasks/friction-audit.md
```

### Task 1: Merge transcript files that share a session ID

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (merge cases)

Primary class anchors:
- `read_claude_code` in `agents/skills/session-rem/scripts/session_digest.py`, the adapter that lists one record per transcript file today
- `SessionRecord` in `agents/skills/session-rem/scripts/session_digest.py`, the record that gains the `earlier_endings` field

Merge rules the task implements (the adapter groups its records by session ID after the transcript loop and before the final sort):

- A group with one record is returned unchanged. Its `earlier_endings` is an empty list.
- `start` is the earliest start and `end` is the latest end of the group. `project_dir` is the first non-empty value in start order. `turn_count` is the largest value in the group.
- `last_outcome`, `tail_text` come from the record with the latest end. `head_text` comes from the record with the earliest start.
- `asks`, `commands`, and `tool_failures` are ordered unions. Each value is keyed by its text and its occurrence number inside its own record, so a value that repeats at equal counts in several records counts once, and a value that really ran twice stays twice.
- `earlier_endings` lists one text for each distinct ending that is not the latest one, oldest first, as the end time and the cut outcome text. Two files with the same end and the same outcome give one ending.
- The persisted record key tuple stays unchanged. The record's JSON form adds `earlier_endings` after the existing keys only when the list is not empty, so every record without earlier endings (all Codex and ZCode records, and every one-file Claude record) serializes exactly as today. The card prints an "earlier endings" section only when the list is not empty.
- Order: the group is walked in start order, ties broken by transcript path. Each ordered union lists values in order of first appearance in that walk, so a merged command list can show two commands side by side that no single file ran side by side; this is accepted.
- Occurrence counting: a value that repeats at equal counts in several files counts once at that count. When files diverge after a fork, the merged count is the largest per-file count, never the sum, so a repeat that happened once in each fork is kept once. Failure entries start with a tool call id, so they are never undercounted.
- An `earlier_endings` text is `<end>: <outcome>`, with `(none)` when the outcome is missing; equal ends with equal outcomes give one entry. Equal latest ends break the tie by transcript path, the later path winning.
- The adapter's docstring and the reader's store comment that describe one transcript file per session are corrected in the same commit.
- The coverage count is the number of merged records. The other adapters and the monthly distill reader stay unchanged.

- [x] `read_claude_code` delivers one merged record per session ID: given three transcript files with one session ID, expects `listed` of 1 and one roster line [class: IMPLEMENTATION_REQUIRED]
- [x] Shared failures count once: given three files whose failure entries overlap as in the 2026-12-04 trio (63 shared, 95 distinct in the union), expects 95 failure entries on the record and each tally count of 1 for a shared entry [class: REPOSITORY_TEST]
- [x] Similar independent failures stay separate: given two failures with the same error text and different tool call ids in one file, expects both entries kept after the merge [class: REPOSITORY_TEST]
- [x] Safety witness (evidence kept): given files A and B that ran `git status` twice and file C that ran it three times (shared history plus one more), expects three `git status` entries on the merged record, and given the three distinct endings of the trio, expects the latest as the outcome and the other two under `earlier_endings`, oldest first [class: REPOSITORY_TEST]
- [x] A session with one transcript file is unchanged: given a one-file fixture, expects the same record values and a byte-equal card as before the change, with `earlier_endings` empty and no earlier-endings section [class: REPOSITORY_TEST]
- [x] The saved records stay readable: given a merged `records.jsonl` line, expects the monthly distill reader to read it and ignore the new key; and given a Codex or ZCode record, expects its JSON line to carry no `earlier_endings` key and the existing record-key tests to pass unchanged [class: REPOSITORY_TEST]
- [x] Order and tie witness: given two files with equal start times, expects the path order to decide the walk, and given a fork where each file ran `git status` once more than the shared history, expects the larger per-file count, not the sum [class: REPOSITORY_TEST]
- [x] Run → expect RED: the merge cases fail because the adapter lists three records [class: REPOSITORY_TEST]
- [x] Write minimal implementation: a merge step in the Claude Code adapter, the new record field, and the conditional card section [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the session-rem suite passes under the memory guard [class: REPOSITORY_TEST]
- [x] Commit: `fix: merge Claude Code transcript files that share a session ID`

### Task 2: Document the merge where the reader's shape is described

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/session-rem/SKILL.md`
- `docs/maintenance/recurring-tasks/friction-audit.md`

- [x] `SKILL.md` Terms define the merged record and the earlier endings in the words of this plan's Terms, and the reading step says a card can carry an "earlier endings" section [class: IMPLEMENTATION_REQUIRED]
- [x] The Data map's Claude Code paragraph in `friction-audit.md` says a resumed or forked transcript file copies earlier records under the original `sessionId`, and that the reader merges files by that ID [class: IMPLEMENTATION_REQUIRED]
- [x] `SKILL.md` Configuration row for `claude_projects_dir` no longer says "one JSON-lines transcript file per session" for the Claude Code store [class: IMPLEMENTATION_REQUIRED]
- [x] Stale-reference sweep: search both documents for "transcript file per session" and "one record per transcript", and rewrite each hit that misstates the Claude Code store [class: REPOSITORY_TEST]
- [x] Commit: `docs: describe the merged Claude Code session record`

## Execution record

- Executed by the maintenance execution child (runtime claude) on branch `exec/session-rem-claude-duplicate-session-id-t1`; recorded tip 17ec8fb31.
- Task 1: merge step, `earlier_endings` field and conditional card section in `session_digest.py`; RED seen (4 failures, 3 errors), then GREEN; session-rem suite 219 tests pass under the memory guard.
- Task 2: `SKILL.md` Terms, reading step and Configuration row, and the `friction-audit.md` Data map updated; the stale-reference sweep found no remaining hit.
- Review: one full-panel round, no blocking finding; two non-blocking nits fixed (test for merged scalar fields, record docstring), the rest dropped with reasons in the code review record.
- Plan r2 Low findings: F2 and F3 folded into the plan text (test file in Task 1 Files, witness wording, `turn_count` undercount note); F1 named in the follow-up disposition and filed as `docs/history/backlog/2026-12-06-session-rem-claude-shared-history-different-session-id.md`.

## Disposition of question file

- Resolution: operator.
- Operator answer: "Merge shared history (Recommended)".
- Deciding commit: the commit that records this disposition (the archive commit of this plan); the question file moves to `docs/history/questions/answered/` because the archived plan's header cites it.
