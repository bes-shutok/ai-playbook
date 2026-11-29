# Plan: Session digest failure classes from the store

Backlog origin: docs/history/backlog/2026-11-28-session-rem-zcode-failures-lose-lesson-match.md
Driving force: code-quality + automation
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/SKILL.md, docs/maintenance/recurring-tasks/friction-audit.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-29-session-rem-digest-failure-class-recurrence.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-session-rem-lesson-use-failure-evidence-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 1h
Executed: yes (e3c9ff10b pre-squash tip)

## Terms

- session digest: the day output the session-rem skill builds per session from transcripts and store records: digest.md, records.jsonl, coverage.json.
- friction reader: agents/skills/maintenance/scripts/friction_audit_quant.py, the companion script that aggregates tool errors across sessions.
- tool_usage: the store table that carries one row per tool call with session_id, tool_name, status, started_at, cancelled_by_user, error_type, error_code, and error_message.
- status-only: the current ZCode failure record, which keeps the tool part status label and drops every reason.
- error class: a bounded recognized failure kind (`stale-read`, `not-read`, `replace-no-match`, `cancelled`, or the normalized provider-code form `[1302][<desc>]` / `[1308][<desc>]` produced by the friction normalizer contract with request ids dropped and digit runs collapsed), or the `unknown` bucket.
- stale-read class: the recognized family whose message reports a file modified after read.
- bounded unknown fallback: the fixed `unknown` bucket for failures no recognized kind matches; it never carries raw error text or paths.
- session key: the identifier that ties a record to the one session that produced it.
- friction signals: the digest day section that lists per tool the recognized failure classes and the sessions that hit them.
- remember pass: the session-rem daily half that digests sessions and files the issue patterns the digest shows.
- removal and refactor routes: the existing filing and analysis surfaces the remember pass already uses: `learn` Step 1.8 and Step 1.9 capture (with `learn`'s `recurrence-route-decline` keyed memory-index one-liner for declined recurrence pressure), `investigate` backlog items, and `root-cause`'s why-table delete option.
- parity test: the test that pins the digest classifier's provider-code output to the friction reader's `_message_class` output over shared rate-limit fixtures.

## Why

The 2026-11-28 digest collapsed 177 Edit failures into one status label and detached them from their sessions, so the audit could not tell whether a lesson matched, was applied, or changed a recurrence. The store already carries the reason per failure in tool_usage, keyed by session. One redundant status-only path hides that evidence.

## Gist & Examples

TLDR: the digest replaces the status-only failure path with per-session error classes from the store's tool_usage table, so lesson match evidence carries a class and a session key, and the digest surfaces friction candidates through the existing removal and refactor routes; both changes serve the code-quality and automation forces.

Before: a digest card repeats `Edit: error` 177 times with no class and no per-session split. The analyst cannot tell a stale read from a missing read, and a running call can sit in the failure list.

After: the card says `Edit: stale-read` with the session key preserved, running calls stay out, cancelled rows classify as `cancelled`, and the day digest carries a friction signals section the remember pass routes through `learn` Step 1.8/1.9 (with `recurrence-route-decline`), `investigate` backlog items, and `root-cause`'s delete option.

## Outcome

The digest failure evidence carries a recognized class and a session key, so the audit can separate a lesson that failed from one that was never applicable.

- The ZCode adapter reads `status = 'error'` rows from `tool_usage` for each selected session with the session key preserved and classifies each row into the bounded recognized set with an `unknown` fallback.
- Running and completed calls never enter the failure list; user-cancelled error rows classify as `cancelled`.
- Raw error text and paths never enter the classed failure evidence added by this plan (`tool_failures` lines and the friction signals section); existing card `project:` and coverage `path` fields stay unchanged.
- The day digest carries a friction signals section, and the remember pass routes removal or refactor candidates through `learn` Step 1.8/1.9 (`recurrence-route-decline`), `investigate` backlog items, and `root-cause`'s delete option with matched, applied, and recurrence-changed claims kept separate.

Gate delta: one refusal surface swap: the status-only tool part failure append (session_digest.py:388) is removed, and a `tool_usage` table or column read failure degrades only failure evidence while reporting a note on the store's existing coverage line (no new `coverage.json` schema key and no new refusal class); the friction signals section and the remember pass filing prose are output and wording additions priced by the operator's answered decision docs/history/questions/answered/2026-11-29-session-rem-digest-failure-class-recurrence.md; no new gate, schema field, or blocking review step; removed refusal surface: the status-only failure append.

## Assumptions

- assume the friction reader stays byte unchanged; basis: the digest mirrors its normalization contract, and the audit lane keeps its procedure of record.
- assume the Codex and Claude adapters keep their failure shapes; basis: the origin row scopes the ZCode shape, and the sibling row docs/history/backlog/2026-11-28-session-rem-zcode-shape-arms-untested.md owns adapter error handling.
- assume `tool_failures` stays a list of strings with the line format `tool: class`; basis: the distill pass reads no `tool_failures` field (verified against session_digest.py), and the card rendering keeps its single section call.
- assume the operator's hold on the corpus redesign stands; basis: the answered question's rejected alternative and the 2026-11-23 deferral docs/history/questions/answered/2026-11-23-lessons-corpus-consumption.md.
- assume the store locator and the digest window semantics stay pinned as the data map records them; basis: docs/maintenance/recurring-tasks/friction-audit.md Data map.

Decision points requiring a grill: failure source is tool_usage not part state: probe 2026-11-29 16:40Z read only over the live store, part state carried an error key in 2 of 200 sampled tool parts while tool_usage carries session_id with cancelled_by_user, error_type, error_code, error_message and a completed, error, running status vocabulary (all 129 cancelled_by_user=1 rows carry status='error' and error_type='tool_cancelled'); affects Task 1; classifier local with parity test, no cross skill import: the session-rem skill bundles its scripts for standalone runs so the digest implements the documented normalization contract locally and a guarded parity test in Task 1 pins provider code output against the friction normalizer in this repository; affects Task 1

## Standing constraints

- Clear technical English per docs/AGENTS.md; new lines carry no em dash.
- Raw error text and paths stay out of the classed failure evidence this plan adds: `tool_failures` lines, the friction signals section, and any failure-class summary output (existing card `project:` and coverage `path` fields stay unchanged).
- Every reader or test invocation runs under the memory guard (scripts/py_guard.sh).
- agents/skills/maintenance/scripts/friction_audit_quant.py is frozen for this plan.

## Evaluation Criteria

**Quality dimensions:**
- correctness: a fixture store with one failure per recognized class produces exactly that class per row, cancelled error rows produce `cancelled`, and running rows produce no failure.
- evidence quality: every failure line carries a class and a session key, and the stale-read fixture associates with the applicable lesson trigger through the normal digest.
- containment: no raw error text or path appears in `tool_failures` lines or the friction signals section for classed failures.
- compatibility: distill output stays unchanged on saved day folders, `read_zcode`'s 4-tuple return contract stays intact, `coverage.json` keeps its existing key set, and the friction reader tests stay green.

**Done when:**
- The reader tests pass under the memory guard: `python3 -m unittest discover -s agents/skills/session-rem/tests`.
- The fixture digest run shows `Edit: stale-read` on the seeded session with no raw error text.
- The parity test passes in this repository and skips cleanly when the maintenance sibling is absent.
- The em dash gate and the byte budget gate pass on touched files.

**Ship when:**
- None; the work is repository local. The next remember pass reads the new digest output on its own cadence.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Task 1, Task 2)

**Tests:**
- `agents/skills/session-rem/tests/test_zcode_adapter.py` (Task 1)
- `agents/skills/session-rem/tests/test_session_digest.py` (Task 2)

**Documentation:**
- `agents/skills/session-rem/SKILL.md` (Task 2)
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/scripts/friction_audit_quant.py`; frozen reader of record (Standing constraints).
- The Codex and Claude adapter sections of session_digest.py; the origin row scopes the ZCode shape, and the sibling row owns adapter error handling.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m unittest discover -s agents/skills/session-rem/tests -q
bash scripts/check-no-em-dash.sh touched
python3 scripts/skill_text_budget.py --check
```

### Task 1: ZCode adapter failure classes from tool_usage and parity pin

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_zcode_adapter.py`

Primary class anchors:
- `_zcode_record` in `agents/skills/session-rem/scripts/session_digest.py`
- `read_zcode` in `agents/skills/session-rem/scripts/session_digest.py`
- `read_store` and `StoreOutcome` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] `read_zcode` reads all `status = 'error'` rows from `tool_usage` for each selected session (`WHERE session_id = ? AND status = 'error' ORDER BY started_at, id`), mirroring the per-session transcript read without re-filtering by window, and keeps `read_zcode`'s 4-tuple return contract intact: given a fixture store (with `tool_usage` added to the base `SCHEMA`) holding one error row, one completed row, and one running row for the seeded session, expects the record to carry only the error row [class: IMPLEMENTATION_REQUIRED]
- [x] `_zcode_record` classifies each error row in fixed precedence using `cancelled_by_user`, `error_type`, `error_message`, and `error_code`, formatting lines as `tool: class`: (1) `cancelled_by_user == 1` or `error_type == 'tool_cancelled'` yields `cancelled`; (2) lowercased whitespace-collapsed `error_message` matching `^\[(1302|1308)\]\[(.*?)\](?:\[[^\]]*\])?$` yields the exact friction normalizer form `[{code}][{digit-collapsed description}]` (request id dropped, digit runs collapsed to `<n>`); (3) case-insensitive substring checks on `error_message` yield `stale-read` (modified since read), `not-read` (file has not been read yet), or `replace-no-match` (string to replace not found or multiple matches found); (4) `error_code` equal to `1302` or `1308` (string or integer) without a matching bracketed message yields `[1302][provider-limit]` or `[1308][provider-limit]`; (5) everything else yields `unknown`. Given rows for each branch plus free text, expects `cancelled`, the exact `[1302][...]` / `[1308][...]` form, `stale-read`, `not-read`, `replace-no-match`, the code fallback, and `unknown` [class: IMPLEMENTATION_REQUIRED]
- [x] the parity test in `test_zcode_adapter.py` pins the digest classifier's provider-code output to `friction_audit_quant._message_class` over a shared rate-limit fixture corpus (covering `1302` and `1308` with trailing request ids and digit runs), resolving `agents/skills/maintenance/scripts/friction_audit_quant.py` relative to the test file and skipping with a reported reason if the sibling file is absent so standalone vendored test runs stay green: given the shared corpus in this repository, expects identical class strings from both implementations [class: REPOSITORY_TEST]
- [x] the status-only tool part append (`session_digest.py:388-389`) is removed, running or pending part states never enter `tool_failures`, and the existing `test_tool_failures_one_entry_per_non_completed_part` test is replaced to verify `tool_usage`-sourced classes: given a fixture part stream with a running tool part and an error tool part alongside `tool_usage`, expects no failure from the running part and failures to surface solely through `tool_usage` [class: IMPLEMENTATION_REQUIRED]
- [x] a missing `tool_usage` table or missing expected `tool_usage` column degrades only the failure evidence, never skipping the session's transcript record (the session stays listed with empty `tool_failures`), and appends a coverage note on `StoreOutcome.line()` without adding any new key to `coverage.json` (via an optional `notes` channel between `read_store` and `read_zcode` that preserves `read_zcode`'s 4-tuple return): given a fixture store lacking `tool_usage` or lacking `error_message`, expects the session to stay listed, `tool_failures` to be empty, `coverage.json` to keep its existing keys, and the coverage line to report the degraded `tool_usage` note with exit 0 [class: IMPLEMENTATION_REQUIRED]
- [x] classed failures carry no raw error text and no paths in `tool_failures` lines or rendered card failure lines (normalized provider-code labels drop request ids and collapse digit runs; free-text error messages map to `unknown`): given fixture error rows containing file paths and arbitrary raw error text, expects neither the raw text nor the path to appear in `record.tool_failures` or the card's `tool failures:` section [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the new fixture and parity tests fail on the current status-only path [class: REPOSITORY_TEST]
- [x] Write minimal implementation
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `feat: class zcode digest failures from tool_usage`

### Task 2: Digest friction signals section, filing prose, and the data map

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_session_digest.py`
- `agents/skills/session-rem/SKILL.md`
- `docs/maintenance/recurring-tasks/friction-audit.md`

Primary class anchors:
- `render_digest_md` in `agents/skills/session-rem/scripts/session_digest.py`
- `render_card` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] Run → expect RED: the friction signals section test in `test_session_digest.py` fails on the current digest output [class: REPOSITORY_TEST]
- [x] `render_digest_md` renders a `## Friction signals` section summarizing classed failures per tool with class counts and the distinct session keys that hit each class, carrying no raw error text or paths: given a fixture window with classed failures across two tools and two sessions, expects the section to list tool, class, count, and session keys only, with no raw error text or paths [class: IMPLEMENTATION_REQUIRED]
- [x] Write minimal implementation
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] the end-to-end fixture digest run through the normal `digest` command shows `Edit: stale-read` on the seeded session's card and in `## Friction signals`, with no raw error text or paths in either failure surface: given a fixture store seeded with the 2026-11-28 stale-read message, expects `digest.md` to carry `Edit: stale-read` under that session's card and under `## Friction signals` with no raw message text [class: REPOSITORY_TEST]
- [x] `agents/skills/session-rem/SKILL.md` Consolidate section adds concise prose routing removal or refactor candidates surfaced by `## Friction signals` (scripts, guards, or skill phrasing that add friction without helping) through the existing removal and refactor routes (`learn` Step 1.8 and Step 1.9 capture with `recurrence-route-decline`, `investigate` backlog items, and `root-cause`'s delete option), keeping matched, applied, and recurrence-changed claims separate and naming agent, session identifier, and day folder (staying within the file's byte budget): given the updated section, expects `python3 scripts/skill_text_budget.py --check` to pass and the filing prose to name those exact existing routes [class: IMPLEMENTATION_REQUIRED]
- [x] `docs/maintenance/recurring-tasks/friction-audit.md` Data map records the digest reader's `tool_usage` failure-class read shape beside the transcript census shapes (table, `session_id` scope, `status = 'error'` filter, `started_at` order, bounded recognized classes with `unknown` fallback, and fail-open coverage degradation): given the updated Data map, expects that paragraph to carry the table, scope, filter, and class rule [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: digest friction signals section and filing rule`
