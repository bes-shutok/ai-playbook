# Plan: Review sessions across local profiles

Backlog origin: none
Driving force: automation
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/SKILL.md, README.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-16-session-rem-profiles.md
Plan review record: the review series .ai-playbook/reviews/2026-12-16-plan-review-session-rem-profiles-r*.md (the highest rN is authoritative, including any residual-findings list).
Language guidelines: projects/.ai-playbook/python_guidelines.md
Execution budget: 6h total, largest task 2.5h
Executed: yes (f184cb524f29a685e38663e4637e65c871356926)

## Terms

- Profile: a local account folder with saved sessions.
- Source: one agent and its resolved session folder or database.
- Watermark: the end of the last processed interval for one source.
- Digest: the saved report, session records and coverage for an interval.

## Why

One path per agent excludes other profiles. One shared time cannot describe a successful read in one folder and a failed read in another.

## Gist & Examples

TLDR: Automate profile discovery and track each source so one invocation can cover a month of missed sessions.

Today a new folder inherits the last run time or starts with one day. After the change a new folder starts 30 days back. A current folder reads only new activity.

## Outcome

One request checks every selected local source.

- Report missing coverage by source.
- Count a copied session once and retain the source names.
- Preserve progress for temporarily absent sources.

Gate delta: Add one separate map of source times and hold counts. Keep legacy state. No new gate.

## Assumptions

- Standard named profile directories are direct children of the home directory, as verified locally.
- The previous watermark has no profile identity, as verified in the reader.

Decision points requiring a grill: none. The operator selected one combined local report and a one-time 30-day replay.

## Evaluation Criteria

**Quality dimensions:**
- Coverage: all selected sources have a stated result.
- Reliability: a failed source cannot advance another source or erase its digest.

**Done when:**
- The guarded reader tests demonstrate discovery, recovery, deduplication and monthly reporting with temporary stores.

**Ship when:**
- The installed skill matches the reviewed files.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Task 1)
- `agents/skills/session-rem/SKILL.md` (Task 1)
- `README.md` (Task 1)
- `docs/maintenance/recurring-tasks/session-rem.md`

**Tests:**
- `agents/skills/session-rem/tests/` (Task 1)

**Plan-related extension:** include direct consumers of changed coverage or progress data.

**Out of scope; reject unless plan-related:**
- Changes to raw session stores and the separate friction audit database.

## Validation Commands

```bash
cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests
```

### Task 1: Discover profiles and process missed sessions

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/SKILL.md`
- `README.md`
- `docs/maintenance/recurring-tasks/session-rem.md`

Primary class anchors:
- `StoreOutcome` in `agents/skills/session-rem/scripts/session_digest.py`

- [x] Given standard and named Codex and Claude folders, read each distinct store once per interval. Respect explicit paths and collapse aliases. Keep the single ZCode source.
- [x] Given a new source or a gap longer than 30 days, cover the trailing 30 days in bounded daily intervals in one invocation. Report older gaps and recover unfiled folders within 30 days.
- [x] Safety witness: given a failed source, retain its progress for two runs and name the gap on the third. Continue healthy sources. Save progress atomically after digest publication under the existing lock.
- [x] Safety witness: given corrupt state, refuse before reading stores. Manual intervals leave progress unchanged. Retries preserve successful evidence.
- [x] Given copied sessions, count each agent and session identity once per interval. Preserve child links and distinct agents. Monthly reports count distinct sessions across overlapping profile reads.
- [x] Run → expect RED on missing profile coverage.
- [x] Write minimal implementation and update usage.
- [x] Run → expect GREEN on the guarded reader suite.
- [x] Commit: `session-rem: cover missed sessions across profiles`

## Compatibility and recovery

The skill passes `--profiles` on daily and manual reads. Keep single-store calls compatible. Use a separate ignored profile progress file under the existing lock. Leave the old watermark intact. First use replays 30 days once, even with a legacy watermark. A command-line directory selects only that agent’s specified store. Otherwise include the configured path, standard folder and direct named siblings matching .codex-* or .claude-* with the expected store. Never search arbitrary subtrees.

Use one combined report per daily interval. Give profile reports their own directory to avoid replacing legacy evidence. Preserve previous reports during retries. Count copies by agent and session ID, retaining the latest ending. Report source paths and original counts separately from the unique roster. Include profile reports in monthly analysis without displacing other sources on overlap. Keep manual reports separate. Use only temporary fixture stores in tests.

Use one private, unique folder per publication under session-rem/profiles. Publish a complete temporary directory by rename, then replace progress. Take at most 31 consecutive slices ending at UTC midnight or now, starting at the oldest due time. For each eligible source clip the start to its own cursor. Release each slice before the next. Stop a failed source for that invocation. Preserve its time while missing and report absence without spending holds. Retry unreadable sources twice, then report and advance past the failed slice. Count mixed holds as a held scheduler run. Scan both report roots for recovery, citing full paths.

- [x] Given healthy A and unreadable B, only A advances on the first attempt. Two separate holds precede a gap. On B recovery or a crash after publication but before state replacement, the next publication leaves A intact. Removal and return preserve the cursor.
- [x] Given overlapping legacy and profile folders with shared and unique sessions, include every profile publication alongside the legacy selection. Count each agent and session ID once for monthly evidence. Different IDs stay distinct across stores. Keep existing within-store Claude linking.
- [x] Given an implicit profile symlink outside the expected roots, skip it. Explicit paths can select external roots. Given ignore rules covering only the old path, refuse the actual state and report paths. Check every payload and summary path, keep combined folders private and use the shared lock. Keep proposals ignored.
- [x] Verify with `cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests`.

## Disposition of question file

Resolution: operator. The operator answered “1” in docs/history/questions/answered/2026-12-16-session-rem-profiles.md. This approves one combined local report, independent progress and a one-time 30-day replay. The decision landed in 4ba138923453e4003264912814f60f10e535174f.
