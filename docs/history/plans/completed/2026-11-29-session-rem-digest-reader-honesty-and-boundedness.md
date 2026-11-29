# Plan: session-rem digest reader honesty and boundedness

Backlog origins (scope of record):
- docs/history/backlog/2026-11-28-session-rem-claude-text-list-asks-dropped.md
- docs/history/backlog/2026-11-28-session-rem-env-fails-render-as-shape-skips.md
- docs/history/backlog/2026-11-28-session-rem-reader-boundedness-giant-session.md
- docs/history/backlog/2026-11-28-session-rem-zcode-shape-arms-untested.md
Driving force: code-quality
Surface: agents/skills/session-rem/scripts/session_digest.py
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-30-session-rem-digest-reader-lean-check-landing.md
Cause evidence: agents/skills/session-rem/scripts/session_digest.py:471, agents/skills/session-rem/scripts/session_digest.py:679, agents/skills/session-rem/scripts/session_digest.py:874, docs/history/plans/completed/2026-11-25-session-rem-skill.md
Lean claim: no machinery; the fixes add one coverage-line phrase, per-session read bounds, shape joins, and tests, with net new gates at zero and no new state, guard, or validator
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-session-rem-digest-reader-honesty-and-boundedness-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 5h total, largest task 1.5h
Executed: yes (253f301a1)

## Terms

- session digest reader: `agents/skills/session-rem/scripts/session_digest.py`, the bundled script that reads session stores and renders the per-session digest; it installs the two commands `digest` and `distill`.
- adapter: one of the three store readers the script installs: `read_zcode` (one SQLite database), `read_codex` (JSON-lines rollout files), `read_claude_code` (JSON-lines transcripts).
- coverage line: the one-line per-store summary `StoreOutcome.line()` renders, for example `zcode: 3 sessions listed, 1 sessions skipped on unrecognized shape`; also carried as data in the day folder's `coverage.json`.
- coverage-honesty contract: the rule that a missing, silent, or changed store always appears as a coverage line, never as silence; the session-rem SKILL.md Terms state it as "listed, skipped, or could not be read, and why".
- shape skip: a session whose records do not match the shape its adapter expects; counted in `StoreOutcome.skipped` and rendered as `N sessions skipped on unrecognized shape`.
- environmental failure: a per-entry failure caused by the environment rather than the record shape: a permission-locked transcript, a vanished entry, a stat failure, a directory where a rollout file is expected, a locked-store `sqlite3.OperationalError`.
- store-unreadable line: the existing coverage phrase `store unreadable at <path>`, rendered when an adapter raises `_StoreUnreadable`; the degradation path for a whole store the process cannot read, including a ZCode store whose session-table SELECT raises `sqlite3.OperationalError`.
- not-readable count: the third coverage counter this plan adds, rendered as `N sessions not readable`.
- message chain: the per-session list of message texts an adapter accumulates before `cap_messages` trims it to head and tail.
- accumulation cap: a bound applied while the chain grows, so peak retained text stops scaling with the largest single session.
- text-only-list record: a Claude Code user record whose `message.content` is a list of plain text items with no `tool_result` entries.
- join idiom: the ZCode adapter's practice of joining one message's text pieces into one string before use.
- fail-open arm: an adapter branch that degrades a shape mismatch to a skip count instead of an error.
- oversize: a record over the per-record ceiling (64 KB), counted separately from skips, its count surviving a later shape error in the same session.
- head-and-tail caps: at most the first 20 and last 20 messages per session, each cut to 2,000 characters; applied today once, after the whole chain is built.
- memory guard: `scripts/py_guard.sh`, the wrapper that kills a process group at a 1 GiB default ceiling.
- live-store witness: a digest run against the real session stores on this machine, read-only, under the memory guard.
- `StoreOutcome`: the dataclass in the digest reader that carries one store's records and coverage facts.
- per-record ceiling: the 64 KB limit above which a record is skipped and counted, never parsed or cut.

## Why

The session digest reader loses real Claude asks to an unenumerated record shape, reports locked or unreadable stores as shape drift, and can die to the memory guard on one giant session. The parent plan's reviews deferred all four refinements on the same surface; this plan lands them together so one review cycle prices the whole class.

## Gist & Examples

TLDR: the digest reader counts what it drops under truthful phrases and bounds what it reads per session, so a drifted store, a locked transcript, or one giant session degrades to a coverage line instead of silence, a wrong label, or a killed run; the driving force is code-quality, making the reader's stated honesty contract true rather than partial.

1. Claude text-only-list asks. Before: a real transcript whose user record carries `message.content` as a list of text items renders no ask, no turn, and no skip count; the session vanishes while every coverage line stays green. After: the items join into one ask (the ZCode adapter's join idiom), or a list whose items carry no ask lands the session on the shape-skip line.
2. Environmental failures. Before: a permission-locked transcript, a vanished entry, a stat failure, or a locked store renders as `N sessions skipped on unrecognized shape`, and a locked ZCode store can render a silent `0 sessions in window`; both send the operator to chase adapter drift or read an empty window. After: per-entry environmental failures render as `N sessions not readable`; a store whose session table cannot be read renders its existing `store unreadable` line; only record-shape mismatches keep the shape phrase.
3. Bounded reads. Before: the ZCode adapter reads each session's transcript rows with `fetchall()` and holds the whole uncut message chain before the head-and-tail caps trim it, so peak memory scales with the largest session in the window. After: rows stream and the chain trims as it accumulates, so one outlier giant session cannot push the run into the memory guard's ceiling.
4. Pinned arms. Before: the adapters implement about twenty fail-open arms and the tests pin a fraction, so a store update that changes a payload shape can turn drift into a crash or a mislabeled count. After: every arm the adapters implement is pinned by a test asserting the truthful coverage-line degradation.

## Outcome

The digest reader renders every dropped session under a truthful phrase and reads every session under a bounded memory profile.

- A text-only-list Claude user record renders its items as one joined ask, or counts the session as a shape skip when the items carry no ask.
- Environmental failures render as `N sessions not readable`, and a locked or unreadable ZCode store renders its existing `store unreadable` line, so the operator reaches for permissions or a locked store instead of chasing adapter drift or reading an empty window.
- One outlier giant session cannot kill a digest run; per-session reads stay bounded and the reader's output bytes stay identical on today's fixtures.
- Every unrecognized-shape arm the adapters implement is pinned by a test, so shape drift degrades to the coverage line, never to a crash or a mislabeled count.

Gate delta: one coverage counter and phrase added (shape skips split; the new `N sessions not readable` phrase and its `as_coverage()` field), one accumulation cap added inside the existing head-and-tail semantics through one shared accumulation helper, and the ZCode session-table count fallback removed (its `len(rows)` shape-skip count and its silent-zeros return are replaced by the existing `_StoreUnreadable` degradation); priced by the witnessed misoperations the split removes (the origin rows record operators chasing adapter drift for permission failures and the guard-kill class on giant sessions); no new refusal classes, hard gates, fences, protocol layers, or scheduler state fields; no other removed refusal, check, or field; review-layer steps unchanged.

Follow-up disposition: no anticipated leads. The four origin rows close with this plan, and the coverage-honesty contract keeps routing any new shape to a coverage line; a shape the live-store witness surfaces goes to receiving-review Backlog capture as a fresh row, never into this plan.

## Assumptions

- The catch classification splits at today's exception types: shape errors (`_ZcodeShapeError`, `_CodexShapeError`, `_ClaudeShapeError`) keep the shape phrase; `OSError` legs (locked or unreadable files, vanished entries, stat failures, directories where files are expected) and per-session `sqlite3.OperationalError` legs (locked store) move to the not-readable count. Basis: the origin rows name exactly these environmental causes.
- The ZCode session-table selection failure degrades through the existing `_StoreUnreadable` path: the windowed session SELECT raising `sqlite3.OperationalError` renders the existing `store unreadable` coverage line, and the count-fallback sub-arm (the `len(rows)` shape-skip count, the silent-zeros return) is removed. Basis: the r1 review reproduced at runtime that a held lock raises in both of that arm's queries and returns silent zeros, and the origin row names the locked-store `OperationalError` among the causes expected to render truthfully; the prompt's pin duty is honored by the new store-unreadable pin.
- Claude degenerate user-record lists: an empty `message.content` list and a list of only unknown-typed items keep today's silent listing (no ask, no turn, no skip); a list holding at least one text item joins the ask; a text-only list whose text items all carry empty text raises the shape error. Basis: shape-skip noise on bookkeeping shapes is the misoperation this plan removes, and the join covers the witnessed ask-bearing shape; the mixed text-plus-`tool_result` list joins the text while failures still collect.
- The accumulation cap preserves `cap_messages` output bytes for any input: the same first-20 and last-20 windows and the same 2,000-character cuts, only computed during growth. Basis: the reader's digest output contract must not change while its memory profile does.
- The skill text already states the contract this plan implements ("listed, skipped, or could not be read, and why" in the session-rem SKILL.md Terms), so no skill text changes. Basis: the SKILL.md Terms entry read on 2026-11-29.
- Trigger declaration: the prompt entry's cause check recorded Seen 2 with the four origin rows excluded; the readiness gate counts the live corpus without that exclusion and reports Seen 7 for the surface, so this header declares T1 yes and cites the surviving defect lines and the archived parent plan as cause evidence. The fix level stays mechanism and the Resolution stays lean: T2 (machinery) is no.
Decision points requiring a grill: none remain.

## Standing constraints

- The repository's hard rule "Clear technical English" binds all prose; the em-dash added-lines gate must pass on every touched line.
- Every read of a real session store runs under the memory guard (`scripts/py_guard.sh`).
- The fail-open contract holds throughout: shape drift degrades to the coverage line, never to a crash, and the phrase split never makes an environmental failure fatal.
- Python work follows `projects/.ai-playbook/python_guidelines.md`; its silent-failure and mock patterns bind the test tasks.
- Shared seam: the sibling plan session-rem-lesson-use-failure-evidence (in authoring review in its own worktree at this plan's writing) may touch the same adapter error-handling arms in `agents/skills/session-rem/scripts/session_digest.py`. Disposition: both plans open, so execution declares the header execution dependency per the Seam rule; this plan changes the catch routing and counters, the sibling changes per-session failure-class attribution; the executor re-anchors on whichever plan lands second's rebase onto the first's landed form, and a conflict on one arm resolves by re-deriving the arm from the landed union, never by reverting the sibling's bytes.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every dropped session appears under exactly one truthful phrase; a fixture store exercising each arm renders the expected line, and oversize counts survive a later shape error or environmental failure in the same session.
- performance: peak retained head/tail chain text per session stays bounded by the caps plus one message through the shared accumulator, while `asks`, `commands`, and `tool_failures` remain proportional to session activity by the output contract; the giant-session fixture is sized so the unfixed reader exceeds the memory guard ceiling, making the bounded-read witness falsifiable.
- maintainability: the counter split keeps `StoreOutcome.line()` and `as_coverage()` consistent (a not-readable-only outcome never renders the `0 sessions in window` phrase), and no phrase folds two causes into one word.

**Done when:**
- The four refinements land in `agents/skills/session-rem/scripts/session_digest.py` with the session-rem test suite green.
- One live-store digest witness under the memory guard completes exit 0 and its coverage lines carry the new phrase shape.

**Ship when:**
- The next scheduled session-rem daily pass runs against the live stores without a guard kill and its digest carries the truthful coverage lines. [class: OPERATIONS_FOLLOW_UP] Evidence owner: the daily REM automation's run report; closure condition: one clean daily pass after landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Tasks 1, 2, 3)

**Tests:**
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (Tasks 1, 2, 3, 4)
- `agents/skills/session-rem/tests/test_zcode_adapter.py` (Tasks 2, 3, 4)
- `agents/skills/session-rem/tests/test_codex_adapter.py` (Tasks 2, 3, 4)
- `agents/skills/session-rem/tests/test_session_digest.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/session-rem/SKILL.md`; its Terms already state the could-not-be-read coverage class this plan implements, so no skill text changes.
- The monthly distill pass; it consumes saved digests and its contract is unchanged by the counter split.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest agents/skills/session-rem/tests/ -q
# live-store witness (read-only, window chosen at execution time), under the memory guard:
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 agents/skills/session-rem/scripts/session_digest.py digest --start <window-start-iso> --end <window-end-iso>
```

### Task 1: the Claude adapter renders text-only-list user records or counts them

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`

Primary class anchors:
- `_claude_session_record` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] `_claude_session_record` delivers `text-only-list join`: given a user record whose `message.content` is a list of text items that each carry text, expects the items' text to join into one ask with `turn_count` incremented (the ZCode adapter's join idiom) [class: IMPLEMENTATION_REQUIRED]
- [x] `_claude_session_record` delivers `empty text-only-list counts as shape skip`: given a text-only list holding at least one text item whose text items all carry empty text, expects the session on the shape-skip line, never silence [class: IMPLEMENTATION_REQUIRED]
- [x] `_claude_session_record` delivers `degenerate list handling`: given an empty `message.content` list or a list of only unknown-typed items, expects today's silent listing kept (no ask, no turn, no skip); given a list mixing text items with `tool_result` items, expects the text items to join into one ask while `is_error` failures still collect [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a user record whose `message.content` list carries `tool_result` items beside other item types, expects today's behavior unchanged (no ask from `tool_result` items, `is_error` failures collected, unknown item types ignored) and no crash [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the join and skip behaviors fail in `test_claude_code_adapter.py` [class: REPOSITORY_TEST]
- [x] Write minimal implementation
- [x] Run → expect GREEN: the session-rem suite passes [class: REPOSITORY_TEST]
- [x] Commit: `feat: render text-only-list Claude user records as joined asks`

### Task 2: environmental failures count as not readable

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_zcode_adapter.py`
- `agents/skills/session-rem/tests/test_codex_adapter.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`
- `agents/skills/session-rem/tests/test_session_digest.py`

Primary class anchors:
- `StoreOutcome` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] `StoreOutcome` delivers `not-readable counter`: given a store outcome, expects a distinct counter for sessions dropped to environmental failures, rendered by `line()` as `N sessions not readable` and carried by `as_coverage()`, kept apart from the shape-skip and oversize counters [class: IMPLEMENTATION_REQUIRED]
- [x] The adapters deliver `environmental routing`: given a permission-locked transcript, a vanished entry, a stat failure on a store entry, a directory where a rollout file is expected, or a per-session locked-store `sqlite3.OperationalError`, expects the session counted as not readable, never under the shape phrase; given the ZCode windowed session SELECT raising `sqlite3.OperationalError`, expects the adapter to raise `_StoreUnreadable` so the store renders its existing `store unreadable` line, never a silent `0 sessions in window` or a shape-skip count; record-shape errors keep the shape phrase [class: IMPLEMENTATION_REQUIRED]
- [x] `StoreOutcome` delivers `not-readable-only rendering`: given a store outcome whose only drops are not-readable sessions, expects the line to render the not-readable phrase without the `0 sessions in window` phrase, mirrored in `as_coverage()` [class: IMPLEMENTATION_REQUIRED]
- [x] The adapters deliver `oversize survival on the new leg`: given a store entry whose oversize lines are counted before an environmental failure ends the entry, expects the not-readable catch to preserve the oversize box exactly as the shape catch does [class: IMPLEMENTATION_REQUIRED]
- [x] The module docstring delivers `phrase documentation`: the coverage-line contract in the digest reader's module docstring names the third phrase and the store-unreadable degradation of the session-table leg [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a chmod-000 transcript among readable ones, expects the digest to complete exit 0 with the store's line carrying the not-readable phrase, never a crash [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a ZCode store held under `BEGIN EXCLUSIVE`, expects the digest to complete with the store's line reading `store unreadable at <path>`, never silence [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the environmental fixtures assert the shape phrase today, so the moved pins fail [class: REPOSITORY_TEST]
- [x] Update the fail-open pins: environmental fixtures (the chmod-000 transcript, the stray directory, the stat-failure entries) assert the not-readable phrase; create the locked-store fixture asserting the `store unreadable` line; the session-table fallback pins assert the store-unreadable line; shape-drift fixtures keep the shape phrase [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the session-rem suite passes with the split counters [class: REPOSITORY_TEST]
- [x] Commit: `feat: count environmental store failures as not readable`

### Task 3: per-session reads bounded

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_zcode_adapter.py`
- `agents/skills/session-rem/tests/test_codex_adapter.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`

Primary class anchors:
- `read_zcode` in `agents/skills/session-rem/scripts/session_digest.py`
- `cap_messages` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] `read_zcode` delivers `streamed rows`: given the per-session reads, expects row iteration over a database cursor for the message rows and per-message part SELECTs (one bounded query per message, no whole-session parts dictionary), so peak memory stops scaling with the session's full row or part set [class: IMPLEMENTATION_REQUIRED]
- [x] The adapters deliver `accumulation cap`: given a session whose message chain exceeds the head-and-tail width, expects the chain trimmed as it accumulates in all three adapters through one shared accumulation helper (with `cap_messages` kept as the byte-contract owner), with `cap_messages` output bytes identical to today for any input [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a synthetic giant-session fixture sized so the unfixed reader's peak memory exceeds the memory guard's default 1 GiB ceiling, expects the fixed digest run to complete under the same ceiling [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: a peak-retention probe over the whole per-session read path (chain and parsed parts) shows unbounded growth before the fix [class: REPOSITORY_TEST]
- [x] Write minimal implementation
- [x] Run → expect GREEN: the session-rem suite passes and the digest outputs on existing fixtures are byte-identical [class: REPOSITORY_TEST]
- [x] Commit: `feat: bound per-session transcript reads against one giant session`

### Task 4: pin the implemented unrecognized-shape arms

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/session-rem/tests/test_zcode_adapter.py`
- `agents/skills/session-rem/tests/test_codex_adapter.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`

Primary class anchors:
- `read_zcode` in `agents/skills/session-rem/scripts/session_digest.py`
- `read_codex` in `agents/skills/session-rem/scripts/session_digest.py`
- `read_claude_code` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] The ZCode pins deliver `arm coverage`: given one fixture per unpinned raise site in the adapter (the census at authoring names: part data is not text, part data is not JSON, part shape unrecognized, message data is not text, message role unrecognized, text part without text, tool part without tool or status, part type unrecognized) plus a session-table selection failure rendering the store-unreadable line, expects each arm to degrade to its truthful coverage line, never a crash [class: REPOSITORY_TEST]
- [x] The Codex pins deliver `arm coverage`: given one fixture per unpinned raise site in the adapter (the census at authoring names: a message item without a content list, a content item without text, a rollout record that is not an object, a session_meta without an id, an item_completed without an item, a CommandExecution without a command, and an empty rollout file), expects the same degradation [class: REPOSITORY_TEST]
- [x] The Claude pins deliver `arm coverage`: given one fixture per unpinned raise site in the adapter (the census at authoring names: a transcript record that is not an object, a text item without text, and a Bash tool_use without a command), expects the same degradation [class: REPOSITORY_TEST]
- [x] The pin census delivers `no duplicate pins`: execution re-censuses every `raise` site in the three adapters against the existing pins before writing fixtures and adds exactly the unpinned sites (sites already pinned at authoring: the ZCode message-not-JSON and session-table fallback pins, the Codex not-JSON, no-usable-timestamp, first-record, and payload pins, and the Claude not-JSON, no-usable-timestamp, assistant-content, user-content, and sessionId pins are not duplicated); a site whose pin exists keeps it [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the session-rem suite passes with the new pins in place [class: REPOSITORY_TEST]
- [x] Commit: `test: pin every implemented unrecognized-shape arm in the digest adapters`

## Disposition of question file

At the first archive pass no question file cited this plan (verified by search at archive time). The landing lean check then refused the squash (ask condition A5, net non-test harness lines +161), and the question file docs/history/questions/2026-11-30-session-rem-digest-reader-lean-check-landing.md was filed and answered; this same change records the answer and deletes the served file.

- Resolution: operator (header; answered 2026-11-30); the operator's answer, verbatim: "sure, but please analyze, create backlog ad investigate why the plan was marked as lean in the first place if now it fails the test"
- Deciding commit: 4a4745865 (2026-11-30) recorded the answer on the base branch.
- Why the question existed: the landing lean check measures net non-test harness lines and refuses any growth for a plan declared lean; the executed fix grew the reader script by 161 net lines through priced mechanism work (the streaming read path, the bounded chain helper, the not-readable counter split, and review-round docstring corrections), which two review panels verified adds no machinery. The operator accepted the measured growth for this plan; the header now carries Resolution: operator with this file as the Operator decision record, and the gate itself is untouched.
- The question file's for list named only this plan, and this section records the answer verbatim, so this same landing change deletes the served file.
