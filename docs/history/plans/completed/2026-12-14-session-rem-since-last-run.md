# Plan: session-rem covers every session since its last run

Backlog origin: none
Driving force: efficiency + automation
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/SKILL.md, docs/maintenance/recurring-tasks/session-rem.md, docs/maintenance/recurring-tasks/friction-audit.md, README.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md
Plan review record: the review series .ai-playbook/reviews/2026-12-14-plan-review-session-rem-since-last-run-r*.md (the highest rN is authoritative, including any residual-findings list).
Language guidelines: projects/.ai-playbook/python_guidelines.md
Execution budget: 8h total, largest task 2.5h
Executed: yes (eb58f635725339f3b8754f378acb10b55f1d6462)

## Terms

- session-rem: the skill whose daily pass reads recent agent sessions through one reader and files the patterns it finds through the learn skill.
- learn: the skill that files lessons into the corpus (backlog rows, lessons, rules).
- reader: `agents/skills/session-rem/scripts/session_digest.py`, the only code that reads the session stores.
- session store: the files an agent keeps about its sessions (ZCode database, Codex rollout files, Claude Code transcript files).
- window: the time range from a start up to an end that one digest covers.
- day folder: the output folder of one window (`digest.md`, `records.jsonl`, `coverage.json`).
- output root: the folder that holds the day folders. Every relative value (the default and a relative `--out-root`) resolves against the primary checkout (the first entry of `git worktree list`), so a worktree run and a primary run share one root. An absolute value is unchanged. Outside a repository, or when `git` fails, the working directory stays the anchor. The tracked-tree refusal check runs against the resolved root's own repository.
- consolidated marker: an empty `consolidated` file that the skill writes (by replace) in a day folder after it writes that folder's summary; a folder without it has not reached filing. The reader deletes the marker after each successful rewrite of a folder, so a rewritten window is filed again. A legacy folder (its `coverage.json` entries carry no `window_start`) counts as consolidated.
- coverage line: one line per store that says how many sessions were listed, how many child runs, and how many were skipped or unreadable, and why. "Listed" counts top-level sessions only; child runs are counted apart, and the digest's roster header and friction signals keep counting top-level sessions only.
- store failure: a coverage line that reports a whole store unreadable. A session that is not readable is counted in its coverage line but is not a store failure, and a missing store (no path) is not a store failure.
- card: the block a digest prints for one session (asks, tool failures, commands, ending).
- child card: the short card of a child run: its first ask, its tool failures, and its ending; no commands and no head or tail messages.
- ask: one user message in a session; the reader keeps every ask, each cut to 2,000 characters.
- watermark: the saved end time of the last window a default run covered without a store failure, or covered after the hold limit.
- watermark file: `<output root>/session-rem/watermark.json`, holding `covered_until` and `held_runs` (how many runs in a row stopped at the window that starts at `covered_until`). It is the only home of the watermark; the recurring task's scheduler record does not copy it.
- hold limit: 2; a window with a store failure is held for at most 2 runs in a row. The third run writes it, moves the watermark past it, sets `held_runs` back to 0, and prints a `gap:` coverage line that names the window and the store that stayed unreadable. A store that stays unreadable for days therefore slows the pass to one window per 3 runs, each with a `gap:` line; this is bounded and visible, and the 14-day limit can then drop older windows, which the next run's `gap:` line names.
- catch-up limit: 14 days; a run never reads further back than this.
- window cap: 3; one default run writes at most 3 windows, so a long gap is caught up over several daily runs.
- child run: a session another session started (a Claude Code transcript under a `subagents` folder or with `isSidechain` true, a Codex rollout with `parent_thread_id`, a ZCode session with `parent_id` or the `subagent_child` task type).
- manual run: a run whose window the operator names with `--start` and `--end`; it never reads or writes the watermark file.
- output-root lock: one advisory lock held while a digest or distill operation reads or writes shared session-rem output; the lock file stays in place while the operating system releases the held lock when the process exits.
- overlapping digest runs: two default or manual digest commands whose write intervals overlap and resolve to the same output root.
- recurring task: a file under `docs/maintenance/recurring-tasks/` that the maintenance loop runs on its `cadence_days`; its scheduler record (`last_run_at`, `next_due`) defaults to `.ai-playbook/maintenance/<id>.json`.
- authoring lane: the maintenance slot that plan-authoring and audit children share; a dispatched audit child takes it for that turn.
- distill pass: the monthly session-rem pass that proposes repeated work patterns as skill candidates.

## Why

The daily pass reads a fixed 24-hour window and saves no record of its last run, so a skipped day loses those sessions. Worker sessions are only counted, so lessons from plan workers reach no one unless a boundary learn run reads them. The pass must cover every session reliably before the boundary learn runs can be removed (Part 2, `docs/history/plans/2026-12-14-retire-boundary-learn.md`).

## Gist & Examples

TLDR: session-rem reads sessions from its last-run watermark up to 14 days back, reports any older gap, includes worker sessions, and runs every day, for efficiency (one daily pass instead of many boundary runs) and automation (no one has to start it).

What changes:

1. A default run reads from the watermark to now. The reader splits that range into windows of at most 24 hours and writes up to 3 of them, oldest first, one day folder each. A trailing remainder shorter than 1 hour joins the window before it (so a window can be up to 25 hours). After each folder it moves the watermark to the window end, unless the window had a store failure: then the run stops there, prints a `held:` line in the digest header, and the next run reads that window again. After the hold limit (2 runs in a row) the third run moves past the window with a `gap:` line. The first run (no watermark file) reads the last `session_rem_window_hours` (fallback 24), split the same way.
2. A run never reads further back than 14 days. When the watermark is older, the run starts at now minus 14 days, and the first day folder's coverage lines name the gap.
3. Child runs get short child cards, printed under their parent. Coverage lines count listed sessions and child runs apart. The distill pass ignores child records.
4. Each entry of a day folder's `coverage.json` list carries `window_start` and `window_end` (the file stays a list). For each date, the distill pass selects the largest set of non-overlapping windows; when multiple sets contain the same number of folders, it prefers the set with later window ends. Legacy folders with no start bound overlap every folder of that date.
5. The skill marks each day folder `consolidated` after it files that folder. Every default run first files the unmarked folders of the last 14 days, oldest first, before it reads new windows, so a stopped run loses no window.
6. A recurring task runs the daily pass with `cadence_days = 1` and writes its own scheduler record.
7. A digest operation uses one advisory lock for its shared output root. The first release warns on contention and continues; after a verified catch, contention refuses the later run before it reads or writes shared digest state.

Examples:

- Watermark `2026-12-10T06:00Z`, run at `2026-12-13T09:00Z`: windows `12-10T06:00..12-11T06:00`, `12-11T06:00..12-12T06:00`, `12-12T06:00..12-13T06:00` are written; the watermark ends at `2026-12-13T06:00Z`; the remaining `12-13T06:00..12-13T09:00` waits for the next run.
- Watermark `2026-11-20T00:00Z`, run at `2026-12-14T00:00Z`: start is `2026-11-30T00:00Z`; three day folders; the first one's coverage lines say `gap: 2026-11-20T00:00Z..2026-11-30T00:00Z not read (catch-up limit 14 days)`; the watermark ends at `2026-12-03T00:00Z`.
- Window two has the whole Codex store not readable (a locked database or folder): folders one and two are written, the watermark stays at the end of window one with `held_runs = 1`, the digest header says `held:`, the run exits 0, and the next run starts at window two again. If the store is still unreadable on the third run, that run writes window two, prints `gap:` for the Codex store, and moves on.
- The third window fails to write: the watermark stays at the end of the second window, the run exits 1.
- A run stops on its token budget after filing folder one of three: folders two and three have no `consolidated` marker, and the next run files them first.
- Manual run `--start 2026-12-01 --end 2026-12-08`: uses the same root rule as the default run; the watermark file is not read, created, or changed.
- An execute-plan run with three Claude Code subagents: the parent card is followed by three child cards; the coverage line keeps today's wording and says `12 sessions listed, 3 child runs counted`.
- Edge: a session that is still running at a window end shows in two windows; the pass dedupes its issues against existing rows at filing time, so it is filed once.
- Edge: a second digest command reaches an output root while its lock is held; after promotion it exits with a clear refusal and leaves day folders and the watermark unchanged.

## Outcome

Aim: the daily session pass covers sessions from its last-run watermark up to 14 days back, reports any older gap, includes worker sessions, and runs without anyone starting it.

- A skipped or failed day is read and filed by a later run, up to 14 days back; a store that stays unreadable is named in a `gap:` line, not hidden.
- Worker sessions show as short cards under their parent, so their friction reaches the filing step.
- The pass runs every day from the maintenance loop.
- Overlapping digest commands cannot interleave day-folder rollback with watermark advancement.

Gate delta: adds one watermark file (two fields), one `consolidated` marker per day folder, one recurring task (`cadence_days = 1`), and a shared-output lock; the daily audit child takes the authoring lane's slot on each due turn (seven per week instead of none). The original behavior changes are priced by `docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md`; the lock admission is witnessed by `docs/history/questions/2026-12-14-session-rem-concurrency-decision.md`. It adds the reader's refusal of a malformed watermark file (exit 1, no write) and removes nothing.

Follow-up disposition: Part 2 (`docs/history/plans/2026-12-14-retire-boundary-learn.md`) consumes this plan's output after seven daily runs. A gap the shadow comparison finds is filed as a backlog row against this plan's surfaces.

## Assumptions

- assume one watermark for all three stores; basis: one digest run reads all stores over one window.
- assume the watermark file lives under the gitignored output root, apart from the recurring task's scheduler record; basis: the registry consult reads the scheduler record's `next_due` and treats other shapes as corrupt (`agents/skills/maintenance/SKILL.md`, registry consult).
- assume a session that spans two windows can show in both digests and is deduped at filing time; basis: simpler-design check against a per-session ledger, which would add a second state field.
- assume child cards are smaller than top-level cards; basis: a measured one-day digest of 63 sessions was 2.6 MB with 100 child runs uncarded (review r1, F8), so full child cards would not fit one audit child's budget.
- assume the recurring task uses `kind = "audit"`; basis: the registry already dispatches audit-kind tasks (`docs/maintenance/recurring-tasks/memory-index-audit.md`).
- assume the reader keeps every ask today; basis: all three adapters append each user message to `asks` with no count cap (`cut_message` only); Task 1 pins it.
- assume a Claude Code subagent transcript carries its parent's `sessionId`; basis: checked on a live transcript (review r1, F4); the child's identity is its transcript file stem.
- the shared-output lock is admitted by operator answer `1` in `docs/history/questions/2026-12-14-session-rem-concurrency-decision.md`; warning-only detection is promoted only after Task 4 verifies a contention catch. Expected catch frequency: occasional, because a duplicate or manual digest must overlap the daily task's write interval; no measured baseline exists. False-positive cost: one invocation receives a clear refusal; review by 2027-03-15.
Decision points requiring a grill: worker coverage: digest child runs (user, 2026-12-14, Task 2); catch-up: up to 14 days (user, 2026-12-14, Task 1); cutover: shadow week before removals (user, 2026-12-14, Part 2 header)

## Evaluation Criteria

**Quality dimensions:**
- correctness: reader tests cover the watermark move, the window cap, the 14-day limit, the stop on a store failure, the hold limit, a failed write, the root rule from a worktree, a malformed watermark file, a manual run, and child cards in all three stores.
- coverage: a window with child runs shows each child card under its parent, and the coverage line counts listed sessions and child runs apart.
- safety: stores stay read-only; output stays in the gitignored root; caps hold for child cards.

**Done when:**
- The session-rem reader tests pass under the memory guard.
- `docs/maintenance/recurring-tasks/session-rem.md` exists with `cadence_days = 1`, a State record section, and a Failure arm and caps section.

**Ship when:**
- The maintenance loop dispatches the daily task on this machine for seven consecutive days. [class: OPERATIONS_FOLLOW_UP] Evidence owner: the operator; closure: seven day folders with joined windows under the primary checkout's output root (Task 1 output) and seven `last_run_at` stamps in `.ai-playbook/maintenance/session-rem.json` (Task 3 output), every folder of the week carrying a `consolidated` marker, and the count of authoring dispatches lost to the audit lane over the seven days.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Tasks 1, 2, 4, and 5)
- `agents/skills/session-rem/SKILL.md` (Task 3)
- `docs/maintenance/recurring-tasks/session-rem.md` (Task 3) *(new)*
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 2)
- `README.md` (Task 3)

**Tests:**
- `agents/skills/session-rem/tests/test_session_digest.py` (Task 1, Task 2)
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (Task 2)
- `agents/skills/session-rem/tests/test_codex_adapter.py` (Task 2)
- `agents/skills/session-rem/tests/test_zcode_adapter.py` (Task 2)
- `agents/skills/session-rem/tests/test_distill.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

Two additional full Phase 3 code-review rounds, rounds 8 and 9, cover the complete branch diff after Tasks 4 and 5 and their focused checks are complete.

**Out of scope; reject unless plan-related:**
- `agents/skills/learn/` and every learn call site; Part 2 owns them.
- `agents/skills/maintenance/scripts/friction_audit_quant.py`; its checkpoints already advance per run.

## Validation Commands

```bash
(cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests)
(cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests -p test_session_digest.py)
grep -n 'cadence_days = 1' docs/maintenance/recurring-tasks/session-rem.md
grep -n '^## State record' docs/maintenance/recurring-tasks/session-rem.md
grep -n '^## Failure arm and caps' docs/maintenance/recurring-tasks/session-rem.md
grep -n 'completion plus one day' docs/maintenance/recurring-tasks/session-rem.md
grep -n '^kind = "audit"' docs/maintenance/recurring-tasks/session-rem.md
grep -n 'since-last-run' agents/skills/session-rem/SKILL.md
grep -n 'consolidated` marker' agents/skills/session-rem/SKILL.md
! grep -n 'now minus `session_rem_window_hours`' agents/skills/session-rem/SKILL.md
! grep -n 'pinned window' agents/skills/session-rem/SKILL.md README.md
! grep -n '^state_file' docs/maintenance/recurring-tasks/session-rem.md
bash scripts/check-no-em-dash.sh touched
```

### Task 1: Default runs read from the watermark

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_session_digest.py`

Primary class anchors:
- `build_parser` in `agents/skills/session-rem/scripts/session_digest.py`
- `run_digest` in `agents/skills/session-rem/scripts/session_digest.py`
- `resolve_out_root` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] `build_parser` delivers the `digest --since-last-run` mode: given `--since-last-run` with `--start` or `--end`, expects exit 2 with a usage error; given `--since-last-run` alone, expects the range to end at the run's current time. [class: IMPLEMENTATION_REQUIRED]
- [x] Watermark windows and the window cap: given watermark `2026-12-10T06:00Z` and a run at `2026-12-13T09:00Z`, expects the three day folders and the watermark `2026-12-13T06:00Z` from the Gist; given watermark `2026-12-13T06:00Z` and a run at `2026-12-13T09:00Z`, expects one folder for the 3-hour window; given a range of 24h30m, expects one folder of 24h30m. [class: IMPLEMENTATION_REQUIRED]
- [x] First run: given no watermark file and existing day folders, expects the folders ignored, windows covering now minus `session_rem_window_hours` (fallback 24; a value above 24 splits into 24-hour windows under the window cap) to now, and a new watermark file. [class: IMPLEMENTATION_REQUIRED]
- [x] Catch-up limit: given a watermark 24 days old, expects the start at now minus 14 days and a coverage line in the first folder naming the unread gap; given a watermark exactly 14 days old, expects no gap line. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a run whose second window has a store failure, expects both folders written, the watermark at the end of window one with `held_runs = 1`, a `held:` line in the digest header, exit 0, and a third window not read; given the same store absent (no path) instead, expects the watermark at the end of window two and `held_runs = 0`. [class: IMPLEMENTATION_REQUIRED]
- [x] Hold limit witness: given the same store failure on the same window across three runs, expects the watermark unchanged after runs one and two and moved past the window on run three, with a `gap:` line naming the window and the store and `held_runs = 0` after it; given the failure cleared on run two, expects no `gap:` line, a normal advance, and `held_runs = 0`. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a run whose third window fails to write, expects the watermark at the end of the second window, exit 1, and the first two day folders intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a watermark file that is not JSON, lacks `covered_until`, has a `held_runs` that is not a whole number from 0 to 2, or names a time later than now, expects exit 1 with a message naming the file, no folder written, and the file unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a manual run (`--start` and `--end`) with a watermark file present, expects the file byte-identical after the run; given a manual run with no watermark file, expects none created. [class: IMPLEMENTATION_REQUIRED]
- [x] `resolve_out_root` delivers one shared root: given the default root and a run from a linked worktree, expects the root under the primary checkout; given a relative `--out-root` from a linked worktree, expects the primary-anchored path; given an absolute `--out-root`, expects it unchanged; given a working directory outside any repository, expects the working directory as the anchor. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a run from a linked worktree whose primary-anchored root is not git-ignored in the primary checkout, expects exit 1 with the refusal message and no folder written. [class: IMPLEMENTATION_REQUIRED]
- [x] Each entry of a day folder's `coverage.json` list carries `window_start` and `window_end` (UTC instants); the file stays a list, so existing readers of its entries keep working. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a Codex or Claude Code store root that exists but cannot be listed (mode 000; an `os.scandir` probe raises), expects a whole-store failure and a `held:` line, not an empty window; given a plain file where the store folder is expected, expects the same. [class: IMPLEMENTATION_REQUIRED]
- [x] Each default run prints one `wrote: <folder>` line per day folder it wrote, so the skill knows which folders the run made. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a marker delete that fails after a successful rewrite, expects exit 1 and a message naming the folder, so the folder is not left marked as filed in silence. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given one session file not readable in a window and the rest of its store readable, expects the session counted in the coverage line, no hold, and a normal watermark advance. [class: IMPLEMENTATION_REQUIRED]
- [x] Rerun witness: given a day folder with a `consolidated` marker and a run that rewrites that same window (a held window read again), expects the marker deleted after the successful replace; given a failed replace, expects the old folder and its marker unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Pin: given a session with 60 user messages, expects all 60 asks in its card (each cut to 2,000 characters). [class: REPOSITORY_TEST]
- [x] Run → expect RED: the behavior's failing checks (tests, fixtures, and commands are selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [x] Write minimal implementation: the watermark file is written by replace (temp file plus `os.replace`), like the day folders. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `feat: session-rem default runs cover every session since the last run` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Child runs get short cards under their parent

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_session_digest.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py`
- `agents/skills/session-rem/tests/test_codex_adapter.py`
- `agents/skills/session-rem/tests/test_zcode_adapter.py`
- `agents/skills/session-rem/tests/test_distill.py`
- `docs/maintenance/recurring-tasks/friction-audit.md`

Primary class anchors:
- `read_claude_code` in `agents/skills/session-rem/scripts/session_digest.py`
- `read_codex` in `agents/skills/session-rem/scripts/session_digest.py`
- `read_zcode` in `agents/skills/session-rem/scripts/session_digest.py`
- `render_card` in `agents/skills/session-rem/scripts/session_digest.py`
- `run_distill` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] Each store adapter delivers child records: given a window with one parent session and two child runs, expects three records, each child record carrying its own id and the parent's session id in `parent_id`, and the coverage line reading `1 session listed, 2 child runs counted` (today's wording, so existing pinned coverage text stays). Given the same window, expects the roster header to count 1 session and the friction signals to read only the top-level record, while `records.jsonl` holds all three records. For Claude Code, the fixture's child transcripts carry the parent's `sessionId` (the live shape); expects the child id from the transcript file stem, `parent_id` equal to the parent's session id, and the child kept out of the parent merge. For ZCode, expects the child's transcript read and `parent_id` set from the session row. [class: IMPLEMENTATION_REQUIRED]
- [x] `render_card` delivers child cards: given a parent with two children, expects two child cards (first ask, tool failures, ending; no commands, head, or tail) printed directly after the parent card; given a child whose parent is outside the window, expects its child card on its own with its parent id. The child-to-parent match uses every session id absorbed into a merged Claude Code record, not only its first id: given a continued session whose child names the later file's id, expects the child card under the merged parent. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a child transcript with one record larger than 64 KB, expects that record skipped and counted as oversize, never cut, and the rest of the child card built. [class: IMPLEMENTATION_REQUIRED]
- [x] `run_distill` delivers child exclusion: given day folders where the same worker prompt repeats in child records on three days, expects no candidate from them; given the same prompt as a top-level ask on three days in three sessions, expects a candidate (control case). [class: IMPLEMENTATION_REQUIRED]
- [x] `run_distill` delivers same-date folders, reading window bounds from `coverage.json`: for each date, expects the largest set of non-overlapping windows counted; when multiple sets contain the same number of folders, expects the set with later window ends and then folder-name sort keys; expects a legacy folder with no start bound to overlap every folder and compete as a single-folder set; expects distinct days counted from record start dates, not folder names. [class: IMPLEMENTATION_REQUIRED]
- [x] Update existing tests that pin the old coverage-line text. [class: REPOSITORY_TEST]
- [x] Run → expect RED: the behavior's failing checks (tests, fixtures, and commands are selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [x] Write minimal implementation [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Update the `## Data map` section of `docs/maintenance/recurring-tasks/friction-audit.md`: the reader now extracts child-run content (child identity per store as above) and still counts child runs. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: session-rem digests worker sessions so their lessons reach filing` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Daily task and skill text

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/session-rem/SKILL.md`
- `docs/maintenance/recurring-tasks/session-rem.md` *(new)*
- `README.md`

- [x] `docs/maintenance/recurring-tasks/session-rem.md` holds a TOML header with `id = "session-rem"`, `cadence_days = 1`, and `kind = "audit"` (no `state_file` key, so the scheduler record takes its default path), and these sections, modeled on `docs/maintenance/recurring-tasks/memory-index-audit.md`: a run procedure that points to the session-rem skill's Daily remember pass (the skill stays the procedure's single home); `## State record` (one atomic update per run of `.ai-playbook/maintenance/session-rem.json` with `last_run_at`, the advanced `next_due` (completion plus one day), and the folders filed; it does not copy the watermark, whose only home is the watermark file); `## Failure arm and caps` (a failed or held run records `last_result` naming the held window or the unfiled folders, advances `next_due` by one day, and increments `consecutive_failures`; caps copied from `memory-index-audit.md`: at most 2 sub-agents, a token budget recorded by the first completed run, idle or off-peak dispatch preferred; when the idle leg refuses, the task is retained per the registry consult and never holds work lanes). The body also says the run starts from the primary checkout, that filing commits land per the learn skill's own placement and commit rules, and that the run leaves the primary checkout clean. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the task file, expects its header and section headings to match those of `memory-index-audit.md` (the repository has no registry-consult parser to run), and its State record text to say `next_due` is completion plus one day; checked by the Validation Commands greps. [class: REPOSITORY_TEST]
- [x] `agents/skills/session-rem/SKILL.md`: the description and the remember-pass term say "since its last run" instead of "pinned window"; the Gather step runs `digest --since-last-run` for a default run and keeps `--start` and `--end` for a manual run; the friction reader's `--since` takes the first window's start; Terms gain watermark, watermark file, catch-up limit, window cap, and child card; the Configuration table names the watermark file and says `session_rem_window_hours` sets only the first run's range; the Consolidate step reads the run's day folders oldest first, files child cards like other cards naming the parent session, writes one summary per folder, and then writes that folder's `consolidated` marker by replace; the Gather step of a default run first lists the day folders (names that match the window stem form only) of the last 14 days with no marker, skipping legacy folders, and consolidates them, oldest first, before it reads new windows; an unmarked folder older than 14 days is named as a gap in the run summary, not consolidated; Terms gain consolidated marker and hold limit. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a run stopped after filing folder one of three, expects folders two and three unmarked and consolidated first by the next run; given an unmarked folder older than 14 days, expects it named as a gap and not consolidated; given 17 legacy folders and 1 new unmarked folder, expects only the new folder consolidated (checked as a dry walk of the skill text against fixture folders). The skill reads the run's folders from the reader's `wrote:` lines. [class: REPOSITORY_TEST]
- [x] Given an unmarked day folder whose `coverage.json` is not valid JSON, expects the folder treated as not consolidated and named in the run summary. [class: IMPLEMENTATION_REQUIRED]
- [x] `README.md` catalog row for session-rem names the 14-day catch-up limit and reports older skipped gaps. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the skill text after the edit, expects no remaining instruction to compute the default window as now minus `session_rem_window_hours` by hand. [class: REPOSITORY_TEST]
- [x] Run the em-dash scan on the touched files. [class: REPOSITORY_TEST]
- [x] Commit: `docs: run session-rem daily from the last covered time` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Detect overlapping digest writers

Context surface: the plan's Terms, the shared-output risk in `.ai-playbook/reviews/2026-12-14-review-reconciliation-session-rem-since-last-run.md`, and the admission decision in `docs/history/questions/2026-12-14-session-rem-concurrency-decision.md`.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_session_digest.py`

Primary class anchors:
- `main` in `agents/skills/session-rem/scripts/session_digest.py`
- `_run_since_last_run` in `agents/skills/session-rem/scripts/session_digest.py`
- `_replace_files` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] Run → expect RED: the focused check for warning-only contention fails before implementation (test selection is made from repository evidence). [class: REPOSITORY_TEST]
- [x] Implement warning-only advisory lock detection for digest commands that resolve to the same output root. Before opening or creating the exact lock-file path, run the existing read-only output-root refusal check against that path; a refusal creates no output directory or file. A run that acquires the lock holds it through the complete digest operation; a contending run reports the overlap and continues during this stage. Keep the lock file stable and do not unlink it after release. [class: IMPLEMENTATION_REQUIRED]
- [x] Run focused checks → expect GREEN: `(cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests -p test_session_digest.py)`; a deterministic overlapping-run witness holds the lock in one invocation, expects the other invocation to report contention, and confirms the warning-only invocation continues. [class: REPOSITORY_TEST]
- [x] Verify and record the true catch before promotion: the overlap witness detects the competing digest operation that can otherwise share the day-folder and watermark state. [class: REPOSITORY_TEST]
- [x] Commit: `fix: detect overlapping session-rem digest writers` [class: IMPLEMENTATION_REQUIRED]

### Task 5: Refuse overlapping digest writers

Context surface: the plan's Terms and Task 4's verified true catch.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_session_digest.py`
- `agents/skills/session-rem/SKILL.md`

Primary class anchors:
- `main` in `agents/skills/session-rem/scripts/session_digest.py`
- `_run_since_last_run` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] Run → expect RED: the focused check for promoted contention failure passes only after locking is promoted (test selection is made from repository evidence). [class: REPOSITORY_TEST]
- [x] Promote the warning-only lock to fail-fast contention handling for default and manual digest commands. Run the existing read-only output-root refusal check against the exact lock-file path before opening or creating it; a refusal creates no output directory or file. Reject a pre-existing symlink at the lock path. Acquire the lock before reading the watermark or reading stores, and hold it through every day-folder write and watermark update. The distill command acquires the same lock before scanning day folders and holds it through writing the monthly report, so it cannot read a daily file during replacement. A contending command exits 1 with a clear message before changing shared state. Lock acquisition errors also fail before shared state changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Update the session-rem skill's run instructions to describe the contention refusal and that a refused invocation leaves digest folders and the watermark unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Run focused checks → expect GREEN: `(cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests -p test_session_digest.py)`; with one invocation holding the lock, expect a second invocation to exit 1 before it reads stores or creates a day folder or watermark, then expect the lock holder to complete normally. With the lock held, expect distill to refuse before reading day folders or writing the monthly report, then expect it to succeed after release. Bound the manual contention-test wait and release the held lock in `finally`. [class: REPOSITORY_TEST]
- [x] Run the final text and public-hygiene checks for every scoped non-Markdown path: `bash scripts/check-no-em-dash.sh file agents/skills/session-rem/scripts/session_digest.py agents/skills/session-rem/tests/test_session_digest.py agents/skills/session-rem/tests/test_claude_code_adapter.py agents/skills/session-rem/tests/test_codex_adapter.py agents/skills/session-rem/tests/test_zcode_adapter.py agents/skills/session-rem/tests/test_distill.py` and `PUBLIC_HYGIENE_REPO_ROOT=. bash scripts/scan-public-hygiene.sh --files agents/skills/session-rem/scripts/session_digest.py agents/skills/session-rem/tests/test_session_digest.py agents/skills/session-rem/tests/test_claude_code_adapter.py agents/skills/session-rem/tests/test_codex_adapter.py agents/skills/session-rem/tests/test_zcode_adapter.py agents/skills/session-rem/tests/test_distill.py`. [class: REPOSITORY_TEST]
- [x] Commit: `fix: serialize session-rem digest writers` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

Resolution: operator. Operator decision from `docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md` (verbatim): “Yes. Make the daily session pass collect everything missed since its last run, including worker sessions, with a catch-up limit of 14 days, and run it every day. Run both paths for a shadow week first. Then remove the learn steps from the workflow boundaries, from the done skill, and from the compaction rule. Keep learn as the filing skill and as a command I can run on demand.” Deciding commit: `ef581592dc8308552b8e9eacd97d5fe71f3967d4`.

Other served decisions: the concurrency decision “1” is recorded at `3b6872a60f511e74b1e008fde554125acd496a7d`; the two-review-round directions are recorded at `7583cd99711d4797f2fb824e3bd7dac99e028f5f` and `032f421b16e7f5a0f0881e6b33acb8162d237ca3`; round 10 authorization “1” is recorded at `2b49d3c32210da47b75edb4c8f89a7fd5512cc03`; round 11 authorization “1” is recorded at `605ffe1ab723911ceedaaa8ee9ae61c99ef1b57d`. The shared boundary-learn question remains open for `docs/history/plans/2026-12-14-retire-boundary-learn.md`; this plan's target was removed.
