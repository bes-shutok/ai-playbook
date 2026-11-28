# Plan: Stream the tool runtime stats reads to fit the memory cap

Design input: docs/history/prompts/plan/2026-11-26-tool-runtime-stats-memory-bounded.md (this landing prunes it)

Backlog origin: docs/history/backlog/2026-11-26-tool-runtime-stats-memory-bound.md
Driving force: efficiency
Surface: scripts/tool_runtime_stats.py
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-27-plan-review-tool-runtime-stats-memory-bounded-r*.md
Execution budget: 1.0h total, largest task 0.5h
Executed: yes (b9e9aee37)

## Terms

- Miner: `scripts/tool_runtime_stats.py`, the offline script that writes the weekly tool-runtime report from the session store.
- Weekly rider: the recurring maintenance step that runs the miner with no arguments and appends its digest to `docs/maintenance/tool-runtime-stats-log.md`.
- Memory guard: `scripts/py_guard.sh`, the wrapper that kills a Python process above its resident-size cap, 1,024 MiB by default.
- Session store: the runtime's local SQLite database; the miner reads its `tool_usage`, `turn_usage`, and `part` tables.
- Part JSON: the `data` text of one row of the `part` table; it holds a stored message part, including a tool call's input and output.
- Bash join: the miner's query that pairs each Bash tool row with its tool part so the command can be read.
- Slug map: the miner's dictionary from a Bash tool row id to a script file name, or to `other` when no script is attributed.
- Whole-result read: a query result loaded into one list before the first row is used.
- Streaming read: a query read through its cursor, with one row held at a time.
- Day rows and day summaries: the report's per-day rows (one per day, tool, and script) and its per-day token summaries.
- Bucket: the running totals the miner keeps for one day, tool, and script while it reads rows.
- Duration list: the list of call durations one bucket keeps to compute its mean and its p95.
- Token allocation: the rule that spreads a turn's tokens evenly across that turn's tool rows.
- Joined count: the number of tool rows a turn has.
- Nearest-rank p95: the exact 95th percentile, taken as the sorted value at rank equal to the ceiling of 0.95 times the count.
- Peak allocation: the largest amount of memory Python allocates during a call, as traced by `tracemalloc`.
- Memory-shape witness: a test that runs one miner call on a sized fixture under the tracer and asserts the traced peak stays under a bound.

## Why

On 2026-11-26 the memory guard killed the weekly report at 1,056,560 KiB, and nothing was written. The miner loads each query result whole before using it, and the largest result is the Bash join: 771,191,690 bytes of part JSON for 197,811 Bash rows on the current store (memory map of 2026-11-27; the store keeps growing, so the two later measurements in this plan read 197,859 rows and 197,940 slug-map entries). Reading each query one row at a time removes that cost and changes no reported number.

## Gist & Examples

TLDR: The miner reads the session store one row at a time instead of loading whole results, so the weekly report finishes under the memory cap, for efficiency.

**Before (today):** The weekly rider runs the miner with no arguments on the 8.25 GB session store (7.7 GiB, measured 2026-11-27). The Bash join loads all 197,811 matched parts, 735.6 MiB of text, into one list before the first script name is derived. The memory guard kills the run at its 1,024 MiB cap (the incident line records 1,056,560 KiB), no report is written, and the rider takes its one-day failure advance.

**After (this plan):** The same run reads the Bash join one row at a time. The largest matched part is 44,752 bytes, so at most that much part text is held at once, beside a slug map of about 32 MiB. The tool-row read (285,598 rows) and the turn-row read (9,710 rows) are streamed the same way. The streamed join peaked at 68.8 MiB on the live store in the authoring measurement; the run exits 0 under the default cap and writes the report that today's code writes on the same store bytes.

**Edge cases:**

- A Bash row with no matching part still gets `other` and still counts as degraded; malformed part JSON still raises the store error.
- Under a `--days` window, a row's token share still divides by its turn's whole-store joined count, and a window that covers every row reports what the all-history run reports.
- The command string is still read only to derive the script name and never reaches any artifact.

## Outcome

The weekly tool-runtime report completes on the current store within the default memory cap and reports the same numbers as before.

- The three store reads no longer hold a whole query result; the miner's memory now follows the number of tool rows instead of the store's part text.
- The bare rider invocation, the all-history default, token allocation, the exact nearest-rank p95, grouping by day, tool, and script, the trend, and the candidates are unchanged.
- No guard, validator, ledger, or ceremony is added, and the miner does not grow.

Gate delta: no machinery added; no refusal, check, fence, protocol layer, schema field, or dispatch-pausing condition changes; three whole-result reads become streaming reads and two memory-shape tests join the miner's own suite; existing review duties remain unchanged.

Follow-up disposition: this plan leaves no follow-up candidates. If the structures it keeps (the slug map, the per-turn maps, and the duration lists) ever reach the cap, that is new work under the trigger wording of the completed window-bounded plan, not a residual of this one.

## Assumptions

- Assume streaming changes no reported value: the three queries, their parameters, and the cursor order stay the same, so every row is processed in today's order and the floating-point sums accumulate identically; basis: day rows and day summaries are byte-identical between today's code and the streamed transform on the live store with the join stubbed, and on three synthetic stores, measured 2026-11-27.
- Assume the Bash join matches one part per Bash row on the current store: 197,859 rows, 197,859 distinct ids, none unmatched; basis: the streamed join run on the live store, 2026-11-27. The miner keeps its last-row-wins assignment, so a store with duplicate parts behaves exactly as before.
- Assume the structures this plan keeps are small and grow with tool rows, not with part text: the slug map measures 171 bytes per entry (32.2 MiB at 197,940 entries), the duration lists about 9 MiB, and the per-turn maps under 5 MiB at 9,710 turns; basis: measurements on the live store, 2026-11-27. At about 0.17 MiB per 1,000 Bash rows plus 0.03 MiB per 1,000 tool rows, the default cap is reached near 15 times today's tool-row count.
- Assume the join's run time is outside this plan: the streamed join took 473 seconds on the live store, the same scan cost as today; basis: the completed window-bounded plan keeps the join pre-filter behind its own trigger (a live run above about 10 minutes or a store above about 20 GB), docs/history/plans/completed/2026-09-28-p62-tool-runtime-stats-tail.md.
- Assume SQL-side extraction of the command is not needed: streaming alone bounds the held part text by the largest single matched part (44,752 bytes); basis: that measurement, 2026-11-27. A SQL-side extraction agreed with today's Python parsing on all 197,859 rows, so it stays available for a later plan.
- Assume SQL-side grouping and temporary storage are rejected: grouping and summing in SQLite would sum in a different order than the Python loop and move the local-date conversion, so the unrounded token sums and the three-decimal means could drift, and it would rewrite the aggregation the suite pins; temporary storage for the duration lists and the slug map would add a temp-file lifecycle for structures that measure in tens of MiB; basis: the memory map in the design input and the measurements above.
- Assume the memory-shape bounds separate today's code from the streamed code: on the witnesses' fixtures, built with the suite's own `_build_store`, today's code traces 24.6 MiB for the Bash join and 38.2 MiB for the tool-row read, and the streamed code 0.45 MiB and 3.2 MiB; basis: both witnesses run as tests in a scratch copy of the suite at the three task points, 2026-11-27, with the same readings over repeated runs. Each bound sits at least three times below today's reading and at least three times above the streamed one. The witnesses follow the traced-peak pattern already used in `scripts/test_friction_audit_quant.py`.
- Assume the open session-rem plan does not touch the miner: it cites `scripts/tool_runtime_stats.py` as the basis of its store-location and exit-contract assumptions and checks that the script's manifest row survives, while its `Surface:` line and file lists leave the miner out; basis: that plan on main, read 2026-11-27 (docs/history/plans/2026-11-25-session-rem-skill.md).
- Cause check: Seen 0; the run dies at the memory guard (symptom), the reads load whole query results before using them (mechanism), and the reads were written that way when the store was small, so memory tracks the store's largest column rather than the small aggregated output (cause); level cause; self-made, and the fix removes three lines; deleting the miner would remove the rider's report source.
Decision points requiring a grill: none remain.

## Standing constraints

- Change only how rows are read: every query, parameter, window filter, and the processing order stay as they are; the slug derivation and the aggregation arithmetic are frozen.
- Keep the command string private: it is read only to derive the script name and is never written to any output.
- Add no file, flag, guard, validator, ledger, or log line; the miner's net change in non-test lines is zero or less.
- Run every Python command through `scripts/py_guard.sh`; the silent-failure patterns to avoid in tests are listed in projects/.ai-playbook/python_guidelines.md.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the hermetic suite passes with its existing assertions unchanged, and the day rows and day summaries of the streamed code equal today's code on the same store bytes.
- Memory shape: no whole-result read remains, and the peak allocation of the Bash join and of the tool-row read stays under its bound on the sized fixture.
- Contract: the bare invocation, the all-history default, token allocation by the turn's whole-store joined count, and the exact nearest-rank p95 are unchanged.
- No growth: the miner's net non-test line change against the base recorded by Task 1 is zero or less (Validation Commands, check 2), and the change stays inside the two files the tasks declare (Review Scope).

**Done when:**
- The miner contains no whole-result read.
- Given 3,000 sessions that each hold one Bash row with an 8 KiB part, the peak allocation of the Bash join stays under 8 MiB.
- Given 60,000 non-Bash tool rows over 1,000 turns, the peak allocation of the tool-row read stays under 12 MiB.
- The hermetic suite passes.
- The miner's net non-test line change against the base recorded by Task 1 is zero or less.
- The bare miner run under the memory guard at the default cap exits 0 on the live store and writes its report pair.

**Ship when:** none; this is a repository-local change with no external prerequisite or release gate.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:**
- `scripts/tool_runtime_stats.py` (Task 1: `bash_command_slugs`; Task 2: `collect_day_rows`, `collect_day_summaries`)

**Tests:**
- `scripts/test_tool_runtime_stats.py` (Task 1, Task 2)

**Plan-related extension:** implementation and review may change files not listed above only when the change is causally related to this plan, such as correcting a regression introduced by a streamed read. Otherwise reject the finding with a one-line reason.

**Out of scope; reject unless plan-related:**
- All other functions in `scripts/tool_runtime_stats.py`, and inside the three named functions every line except the read sites; frozen, reject any finding that touches them.
- `docs/maintenance/recurring-tasks/weekly-measurement-rider.md`; the rider's bare invocation does not change.
- `scripts/py_guard.sh` and its cap; no cap change is authorized.
- The Bash join's query shape and the store's indexes; the completed window-bounded plan keeps the join pre-filter behind its own trigger.
- `scripts/runtime-scripts.list`; no file is added or moved.
- The slug map, the per-turn maps, and the duration lists; this plan keeps them (see Assumptions).

## Validation Commands

Run from any directory inside the repository checkout. The block starts its own Bash process so zsh callers use the same Bash semantics. `BASE` is the revision Task 1 records before its first commit; export it in the shell that runs the block.

```bash
bash <<'BASH'
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
MINER="$REPO/scripts/tool_runtime_stats.py"
PLAN="$REPO/docs/history/plans/2026-11-26-tool-runtime-stats-memory-bounded.md"
cd "$REPO"

# 1. No whole-result read remains anywhere in the miner, neither a call nor a mention (Tasks 1 and 2).
if grep -nF 'fetchall()' "$MINER"; then
  echo "FAIL: a whole-result read remains in the miner" >&2
  exit 1
else
  rc=$?
  test "$rc" -eq 1 || { echo "FAIL: grep exited $rc" >&2; exit "$rc"; }
fi

# 2. The miner did not grow in non-test lines against the base Task 1 recorded.
test -n "${BASE:-}" || { echo "FAIL: BASE not recorded (Task 1 first item)" >&2; exit 1; }
STATS="$(git diff --numstat "$BASE" -- scripts/tool_runtime_stats.py | awk '{print $1 " " $2}')"
test -n "$STATS" || { echo "FAIL: the miner is unchanged since BASE" >&2; exit 1; }
read -r ADDED REMOVED <<< "$STATS"
test "$((ADDED - REMOVED))" -le 0 || { echo "FAIL: the miner grew by $((ADDED - REMOVED)) non-test lines" >&2; exit 1; }

# 3. The hermetic suite, including both memory-shape witnesses, passes under the memory guard.
PYTHONPATH=scripts scripts/py_guard.sh python3 -m unittest scripts.test_tool_runtime_stats > /dev/null

# 4. Text policy over the scoped paths and the added lines.
bash scripts/check-no-em-dash.sh file "$PLAN"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- scripts/tool_runtime_stats.py scripts/test_tool_runtime_stats.py
bash scripts/scan-public-hygiene.sh --files scripts/tool_runtime_stats.py scripts/test_tool_runtime_stats.py
BASH
```

Validation preamble (authoring-time, 2026-11-27):

- RED-today probe at base commit `822a08ab6cdda324ebd45fab9caee8291420797b`: the Validation Commands block exited 1 at check 1, listing the whole-result reads at lines 250, 323, and 390 of the miner.
- Rule 22 mechanical audit: the block passed `bash -n`; the three deleted lines and three replacement loop headers of the two Stream items, extracted from this file, each matched exactly one line of the miner, and the edited miner carried no whole-result read and compiled; the eleven test names the tasks pin as regression guards and the three function anchors each matched one definition in the current bytes.
- Both polarities of the block, run in a scratch copy of the checkout with `BASE` set to the base commit: after the prescribed edits it exited 0 (suite and scans included); it exited 1 on the unchanged tree, after Task 1's edit alone, with four added comment lines (check 2, the miner grew), and with one added comment naming the whole-result read (check 1); with `BASE` unset it exited 1 and with an unusable `BASE` it exited 128. The scoped em-dash scan of check 4, run alone, exited 0 on clean added lines and 1 on an em dash added to either scoped file.
- Witness simulation: the two memory-shape tests written as prescribed and run inside the suite. Today's code traced 24.6 MiB for the Bash join and 38.2 MiB for the tool-row read and failed both; after Task 1's edit the join traced 0.45 MiB with one test failing; after Task 2's edits the tool-row read traced 3.2 MiB and all 48 tests passed. The suite with both witnesses ran in 1.9 seconds.
- No-em-dash scans (`file` over this plan, `added-lines` against the base commit): exit 0. Public hygiene over the two scoped files and over the whole tree: `OUTCOME: pass`. `plan_readiness.py --pre-round`: `OUTCOME: pass`.
- Review round 1 (record r1): `ready=yes`, 0 blocking, 3 Low, all three folded: the live-store figures are date-stamped, the session-rem assumption states its full basis, and the turn-row read is owned by check 1 with its memory-shape assertion removed. On the folded bytes the span audit passed again, the witness simulation kept its readings, the RED-today run still exits 1 at check 1, and the em-dash and hygiene scans and the pre-round readiness check still pass.

### Task 1: Stream the Bash join

Context surface: the plan's Terms, this task, and Standing constraints.

Files:

- `scripts/tool_runtime_stats.py`
- `scripts/test_tool_runtime_stats.py`

Primary class anchors:

- `bash_command_slugs` in `scripts/tool_runtime_stats.py`

Evidence:

- Line 250 of the miner loads the whole Bash join before the first script name is derived; on the live store that result was 197,811 rows carrying 771,191,690 bytes of part JSON (memory map of 2026-11-27).
- The largest matched part is 44,752 bytes (live store, 2026-11-27), so one row at a time is a negligible held amount.
- The streamed join peaked at 68.8 MiB on the live store, where the whole-result read was killed at the 1,024 MiB cap.

- [x] Record the base revision in the run notes before any task commit: `BASE="$(git rev-parse HEAD)"`. [class: REPOSITORY_TEST]
- [x] Memory-shape witness, a new test class `MemoryShapeTests` holding one test: given a store built with `_build_store` from 3,000 sessions that each hold one Bash row and its matching tool part (the suite's `SANCTIONED_TOOL_PART` shape, command `echo ok`, plus an `output` field of 8 KiB), expects the peak allocation around one `bash_command_slugs` call on that store to stay under 8 MiB; the tracer starts before the call and is read and stopped after it. [class: REPOSITORY_TEST]
- [x] Run → expect RED: the memory-shape witness fails on its peak assertion (today's code traces 24.6 MiB) and every other test passes (47 tests run, 46 pass). [class: REPOSITORY_TEST]
- [x] Stream the join read in `bash_command_slugs`: delete the line `rows = conn.execute(tool_query, params).fetchall()` and change the loop header `for row_id, part_data in rows:` to `for row_id, part_data in conn.execute(tool_query, params):`; add no other line and change no query text, so the slug map and the degradation count stay what today's code returns on the same store, a Bash row with two matching parts included (the cursor returns the same rows in the same order, so the same one still wins). [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the memory-shape witness passes (the streamed code traces 0.45 MiB), the whole suite passes, and exactly two whole-result reads remain in the miner (the turn-row and tool-row sites Task 2 owns). [class: REPOSITORY_TEST]
- [x] Unchanged-behavior regression pins, existing tests expected GREEN before and after (`BashAttributionTests.test_missing_part_rows_degrade_to_other` for a Bash row with no matching part, `BashAttributionTests.test_malformed_part_data_raises`, `BashAttributionTests.test_bash_command_attribution_to_script_slug`, `BashAttributionTests.test_non_bash_tools_unaffected`, `OutputContractTests.test_artifacts_carry_aggregates_only` for the command string never reaching an artifact); given their stores, expects the same outcomes as before this task. [class: REPOSITORY_TEST]
- [x] Commit: `stats: stream the tool runtime stats bash join`. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Stream the tool-row and turn-row reads

Context surface: the plan's Terms, this task, and Standing constraints.

Files:

- `scripts/tool_runtime_stats.py`
- `scripts/test_tool_runtime_stats.py`

Primary class anchors:

- `collect_day_rows` in `scripts/tool_runtime_stats.py`
- `collect_day_summaries` in `scripts/tool_runtime_stats.py`

Evidence:

- Line 390 of the miner loads all 285,598 tool rows (eight columns each) before the first bucket is updated: 213.6 MiB peak on the live store with the join stubbed, 36.3 MiB when streamed.
- Line 323 loads all 9,710 turn rows the same way.
- Streaming changes no tie or empty-bucket behavior: every row reaches the same bucket arithmetic in the same order, so the existing report pins are the regression proof.

- [x] Memory-shape witness, a second test in `MemoryShapeTests`: given a store built with `_build_store` from 1,000 turns that each hold 60 non-Bash tool rows (Read and Edit), with no Bash rows and no parts, and with row ids of 105 characters, session ids of 60, and turn ids of 47, expects the peak allocation around one `collect_day_rows` call on that store to stay under 12 MiB. The turn-row read gets no memory-shape assertion: 1,000 narrow turn rows measure about 0.2 MiB whole or streamed alike, so Validation Commands check 1 owns that site with the report-parity pins below. [class: REPOSITORY_TEST]
- [x] Report-parity regression pins, existing tests expected GREEN before and after (`TokenJoinTests.test_tokens_joined_by_session_and_turn`, `TokenJoinTests.test_no_judgment_share_is_single_tool_turns_per_day`, `ToolRuntimeStatsTests.test_duration_present_uses_store_timing` for the nearest-rank p95 one rank below the maximum, `RankingReportTests.test_digest_names_attributed_rows_by_slug` for the digest naming attributed rows by their slug, `DaysWindowTests.test_days_window_summary_and_share_cohort` for a row's token share under a window, `DaysWindowTests.test_days_window_covering_is_behavior_identical` for a window that covers every row); given their stores, expects the same outcomes as before this task. [class: REPOSITORY_TEST]
- [x] Run → expect RED: the memory-shape witness fails on its `collect_day_rows` peak assertion (today's code traces 38.2 MiB) and every other test passes, Task 1's witness included (48 tests run, 47 pass). [class: REPOSITORY_TEST]
- [x] Stream the two reads: in `collect_day_summaries` delete the line `turns = conn.execute(turn_query, turn_params).fetchall()` and change the loop header `for session_id, turn_id, started_at, input_tokens, output_tokens in turns:` to `for session_id, turn_id, started_at, input_tokens, output_tokens in conn.execute(turn_query, turn_params):`; in `collect_day_rows` delete the line `rows = conn.execute(row_query, row_params).fetchall()` and change the loop header `for row_id, session_id, turn_id, started_at, completed_at, duration_ms, tool_name, status in rows:` to `for row_id, session_id, turn_id, started_at, completed_at, duration_ms, tool_name, status in conn.execute(row_query, row_params):`; add no other line and change no query text, so day rows and day summaries stay what today's code returns on the same store bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the whole suite passes (the streamed code traces 3.2 MiB for `collect_day_rows`) and no whole-result read remains in the miner. [class: REPOSITORY_TEST]
- [x] Live-store witness: given the default session store on this host, expects the miner run with no history argument, under `scripts/py_guard.sh` at the default cap and with `--out-root` pointing at a scratch directory, to exit 0 and write its report pair; when the default store is absent, expects the run to be skipped with a note in the run log. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block with `BASE` exported; expect every check to pass. [class: REPOSITORY_TEST]
- [x] Commit: `stats: stream the tool runtime stats row reads`. [class: IMPLEMENTATION_REQUIRED]

## Documentation Impact Assessment

The `docs/` directory was scanned. No document changes. The rider's invocation line, the report's fields, and the tool-runtime log's format are unchanged, and there is no new file or flag to document. The landing prunes the design-input entry and marks the origin row with this plan's path through the plan lifecycle.


## Disposition of backlog origin and design input

- Resolution: lean (the plan's Fix level; no question file governs this plan).
- The origin row docs/history/backlog/2026-11-26-tool-runtime-stats-memory-bound.md is deleted in this archive commit; the design-input entry docs/history/prompts/plan/2026-11-26-tool-runtime-stats-memory-bounded.md was already pruned from the tree before this run started (the plan header's "this landing prunes it" disposition is thereby already satisfied).
- Deciding commit: the squash landing of branch exec/tool-runtime-stats-memory-bounded-t1 onto main (pre-squash head b9e9aee37).
