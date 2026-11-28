# Plan: Push the friction-audit store watermarks into SQL and record the .gz rotation contract

Backlog origin: docs/history/backlog/2026-11-26-friction-audit-log-phase-whole-delta-rss.md
Driving force: efficiency
Surface: docs/maintenance/recurring-tasks/friction-audit.md, agents/skills/maintenance/scripts/friction_audit_quant.py, agents/skills/maintenance/tests/test_friction_audit_quant.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md
Cause evidence: .ai-playbook/memory-guard/incidents.jsonl records the 2026-11-25 kills of the quant pass at 1134 and 1351 MiB group RSS against the 1024 MiB default cap; the question answered 2026-11-26 approved the streaming route and landed it for the log half, leaving the store-side SQL watermark pushdown and the .gz rotation-contract note open on the for-row; this plan completes that remainder
Lean claim: no machinery; harness non-test growth of the quant script bounded at no more than 24 net added-minus-removed lines over the base, realized at the two declared scan sites (the per-site split is guidance; the Validation block's check 2 is the enforcement surface), plus the recipe note's doc bytes; no other operative file grows
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-friction-audit-store-pushdown-gz-contract-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.0h total, largest task 0.5h
Executed: yes (23de8548e29e1c16a5ecad0c1cf81e69e37f1aa6 pre-squash branch tip)

## Terms

- Quant pass: `agents/skills/maintenance/scripts/friction_audit_quant.py`, the audit lane's deterministic script pass (the audit recipe's Script invocation step invokes it; the backlog row's `scripts/friction_audit_quant.py` paths predate the script's current home).
- Store pass: the two store scans, `_scan_tool_usage` and `_scan_session_input`, the quant pass's only sqlite readers.
- Whole-table read: `fetchall()` on a query with no WHERE clause, holding every row of the table in one list before the first row is used.
- Watermark floor: the prior state's per-source max timestamp; a delta row's timestamp must be strictly after it (`_filter_rows` semantics). The `--since` bound is the analogous lower bound a row must meet or exceed.
- Python arbiter: `_filter_rows`, which parses each timestamp in dual form (epoch-ms number or digit string, or ISO-8601 string), skips missing or unparseable ones with a warning, applies the floor and since comparisons, sorts the kept rows, and returns them. It is the single place the delta membership is decided.
- Conservative pre-filter: a SQL predicate that can only exclude rows the Python arbiter would also exclude, so it never changes the returned delta; it may pass through rows the arbiter will drop.
- Numeric-typed row: a row whose timestamp column reads back with SQLite typeof integer or real; the host store's documented shape (epoch-ms integers).
- Pass-through row: a row whose timestamp reads back as text or null (ISO-8601 fixture shapes, digit strings, missing values); the SQL leg never excludes it, the Python arbiter decides as today.
- Cursor streaming: reading a query through its cursor one row at a time instead of one fetchall list.
- Rotation contract: the recorded statement of whether rotated-away log days are inside or outside the histogram's mining scope.
- Rotated-away day: a day whose log file the runtime has compressed to `zcode-YYYY-MM-DD.jsonl.gz` or removed; the quant pass's daily-file selector admits only plain `zcode-YYYY-MM-DD.jsonl` names.
- Memory-shape witness: a test that runs one scan call on a sized fixture under `tracemalloc` and asserts the traced peak stays under a bound set so that today's whole-table read breaches it and the pushed-down read passes it.
- Parity reference: a whole-table scan with the Python arbiter only (today's shape), computed inside a test and compared row-for-row against the pushed-down scan's output.

## Why

The backlog row's evidence (2026-11-25): the memory guard killed the quant pass twice in one audit run (1134 and 1351 MiB against the 1024 MiB cap), and the log half of the cause was fixed the next day (585a3adc8, the streaming `_scan_logs`). The store half stands: both scans run `SELECT ... FROM <table>` with no WHERE and `fetchall()` the whole table, then filter by watermark in Python, so every run transfers and holds the full table regardless of how small the delta is. The audit state at the 2026-11-28 tip records 601,405 cumulative `tool_usage` rows and 8,881 `session_input` rows (the watermark counters), and the host tables measure about 299,000 and 5,400 rows (read-only counts during authoring, 2026-11-28; the live store grows between readings); the weekly delta is a few hundred rows, so the whole-table lists dominate the store pass's retained memory either way. The same run silently skips `.gz`-rotated log days: the daily-file selector's exact name and length checks admit only plain `.jsonl` names, five `.gz` siblings (2026-10-31 through 2026-11-04) stand in the logs dir at the tip, and the plain forms of 2026-11-05 through 2026-11-21 are gone entirely, so those days never reach the histogram and no document names that behavior. The answered question approved the streaming route and left exactly these two items open on the for-row; this plan completes them.

## Gist & Examples

TLDR: The store pass filters each table in SQL against its watermark floor and the `--since` bound instead of loading the whole table into Python, and the audit recipe records the .gz rotation contract, for efficiency.

**Before (today):** A cadence run opens the store read-only and fetchalls `tool_usage` and `session_input` whole (no WHERE clause), holds both lists at once beside the log half's structures, then drops all but the delta rows in `_filter_rows`. RSS scales with the whole tables. On a host store whose tables measure about 299,000 tool rows and 5,400 input rows (read-only count, 2026-11-28; the watermark counters record 601,405 and 8,881 cumulative), the whole-table lists are the dominant retained structure of the store pass, and table growth re-enters the guard wall unboundedly (the row's witnessed failure shape at the log half). `_daily_log_files` skips `.gz` siblings silently, and the recipe's data map does not mention rotation at all.

**After (this plan):** Each scan's SQL carries a conservative pre-filter pinned to one clause shape: a typeof-guarded numeric-arm-only predicate (rows whose timestamp reads back integer or real are excluded when at or before the floor or before since; every other row, text or null, passes through untouched), and the surviving rows stream from the cursor into the unchanged `_filter_rows`, which already iterates any iterable and sorts once at the end. The returned delta, its sort order, the skip warnings for rows the SQL leg passes, and every downstream count are byte-identical; the whole-table lists are gone. The recipe's data map gains a rotation-contract paragraph recording that rotated-away days are outside mining scope by construction, that the selector admits only plain daily names, and that a rotated day re-enters scope only when decompressed back to its plain name while its day still sits after the logs watermark.

**Edge cases:**

- A store whose timestamp columns hold ISO-8601 text (the fixture shapes before the builders convert them) or digit strings: the SQL leg passes every such row through and the Python arbiter decides exactly as today, so behavior is affinity-independent and form-independent; this holds only under the pinned typeof-guarded clause, because a bare numeric comparison lets SQLite apply the column's affinity to the bound parameter and compare lexicographically, demonstrated to exclude digit-string rows the arbiter keeps.
- A row with a missing or unparseable timestamp: it passes the SQL leg (null and text are pass-through forms) and `_filter_rows` skips it with the same warning as today; the warning text and count are unchanged for every row the SQL leg passes.
- A numeric-typed row whose value the parser cannot parse (a negative out-of-datetime-range integer such as minus 10 to the 15th, which sits below any admissible floor): the SQL leg excludes it before the arbiter sees it, so its skip warning disappears; this divergence from today's warnings is accepted and recorded here, and the byte-identical-warnings claim is scoped to rows the SQL leg passes.
- An empty prior state (cold start): both bounds are absent, the SQL leg degenerates to the bare table scan streamed from the cursor, and the delta is the full corpus exactly as today.
- A `.gz` sibling in the logs dir: it never enters the histogram, by contract, without any warning line; the note is the record, not a code change.

## Outcome

The friction-audit cadence run's store pass holds only the delta rows instead of the whole tables, on the documented host shape, and the rotation contract is a recorded fact of the data map instead of an undocumented silent skip.

- `_scan_tool_usage` and `_scan_session_input` contain no `fetchall` and no unbounded whole-table read; their queries carry the conservative pre-filter; rows stream from the cursor.
- The Python arbiter is unchanged: same parsing, same skip warnings, same floor and since comparisons, same sort. Every `counts.json` field is byte-identical on the suite's fixtures.
- The recipe's data map records the rotation contract; no code change touches `_daily_log_files` or the LOG constants.
- No guard, validator, ledger, or ceremony is added, and no file outside the three declared surfaces changes.

Gate delta: no machinery added; the two scan sites trade a whole-table fetchall for a WHERE clause plus a cursor loop, and two tests join the script's own suite; the recipe gains one documentation paragraph; existing review duties remain unchanged.

Follow-up disposition: this plan leaves no follow-up candidates. If a future contract decision flips rotated days into mining scope, that is new script work (a decompressing reader) under its own trigger and row; if text-form timestamps ever dominate the host store's timestamp columns, the pass-through leg re-enters the whole-table wall, which is new work under a witnessed trigger, not a residual of this plan.

## Assumptions

- Assume the SQL numeric comparison is exact for numeric-typed rows on the floor leg and conservative on the since leg: for integer and real timestamps the pinned derivation makes `dt > floor_dt` equivalent to `value_ms > floor_ms` (SQL never drops a row the arbiter keeps), while for a fractional `--since` bound the SQL leg may pass rows the arbiter drops, never the reverse, so the delta stays correct; the pinned derivation is the largest integer millisecond the arbiter excludes: derive the floor bound with `math.floor` over the parsed bound's epoch-ms (never `round`, which demonstrably loses rows the arbiter keeps whenever a floor carries sub-millisecond microseconds, 4,500 violations across a 10,000-value sweep; never bare `int()` truncation, which is wrong for pre-1970 bounds), and derive it without any float participation when the watermark value is a digit string (parse it directly as an integer); an equivalent pure-integer derivation from the parsed datetime's fields satisfies the same pin; basis: the documented epoch-ms column shape, the suite's fixture builders, and the conservative-contract fixture's floor-neighborhood rows, which pin the exactness at the boundary including a sub-millisecond-ISO floor case.
- Assume the pre-filter is conservative under every column affinity: SQLite TEXT affinity converts inserted numbers to text, so a TEXT-affinity column stores numeric-looking text, typeof reads text, and the row passes through to the Python arbiter; correctness never depends on the affinity, and the memory win is realized exactly on the documented INTEGER-affinity host shape; basis: SQLite type-affinity rules and the fixture builders' behavior.
- Assume the retained set after the change is the post-filter delta, the same rows today's code retains after `_filter_rows`, minus the whole-table lists today's code holds before filtering: the cursor is passed into the unchanged `_filter_rows`, which accumulates `kept` exactly as it does today and sorts once at the end; basis: `_filter_rows`'s current body, read at the tip.
- Assume the recipe note is the decision the option left open, and no code mines `.gz` files: the entry's rejected alternative records that mining code before a contract note would encode a decision nobody made, and this plan's note is that decision recorded, so the selector's code stays frozen; basis: the design input's rejected-alternatives block.
- Assume aggregation stays in Python: SQL-side grouping would reorder the per-tool accumulation and the message-class building and rewrite what the suite pins, for no memory gain beyond the filter this plan already pushes down; basis: the aggregation functions' current bodies and the suite's exact-value pins.
- Assume the memory-shape bounds separate today's code from the pushed-down code: on the witness fixture, today's whole-table read traces above the bound and the pushed-down read traces far below it, with both polarities recorded in the run notes; basis: the log half's precedent witness (`test_scan_logs_releases_lines_while_streaming`), which pins the same property for `_scan_logs`.
- Assume the live-store witness is safe: the quant pass opens the store read-only and writes only to `--out-dir`, so pointing `--out-dir` at a scratch directory leaves the audit lane's real state file untouched; basis: `_connect_ro` and the artifact-writing code path at the tip.
- Cause check: the T1 trigger fired (cause_check measures 4 touching records on the quant script in 60 days; the row records seen: 4), so the resolution is operator, not lean; symptom, the guard kills and the whole-table transfer; mechanism, the two scans fetchall with no WHERE clause; cause, the scans predate the watermark filter's introduction and kept the whole-table shape when the filter was added in Python; level cause, recorded on the row. Decision points requiring a grill: none remain; the answered question owns the direction.

## Standing constraints

- Change only how the two store scans select and transfer rows: the queries' column lists stay the same; `_filter_rows`, `_aggregate_tools`, `_aggregate_provider_codes`, `_correction_candidates`, `_scan_logs`, and `_daily_log_files` are frozen; the histogram, noise filter, and correction logic are unchanged.
- The recipe note is documentation only: no change to `_daily_log_files`, the LOG constants, or any other script behavior; no warning line is added for skipped `.gz` files.
- Add no file, flag, guard, validator, ledger, or log line; the script's non-test growth stays at no more than 24 net added-minus-removed lines over the base (the Validation block's check 2), realized at the two declared scan sites, net of the deleted fetchall lines.
- Run every Python command through `scripts/py_guard.sh`; the silent-failure patterns to avoid in tests are listed in projects/.ai-playbook/python_guidelines.md.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the hermetic suite passes with its existing assertions unchanged, and the pushed-down scans return the same delta as the parity reference on every fixture, mixed timestamp forms included.
- Conservatism: no test can construct a row the Python arbiter would keep that the SQL leg excludes; the conservative-contract test asserts this against the parity reference.
- Memory shape: neither scan retains a whole-table list, and the witness's traced peak stays under its bound on the sized fixture.
- Contract: the rotation-contract paragraph exists at its pinned anchor and states the outside-scope decision, the silent-skip shape, and the decompression lever.

**Done when:**
- Neither store scan contains `fetchall` (Validation Commands, check 1).
- The conservative-contract test passes: integer, ISO-text, digit-string-text, and null timestamp forms under a set floor yield the same delta as the parity reference.
- The memory-shape witness passes: with a large pre-watermark population and a small delta, the traced peak around one scan call stays under the bound today's code breaches.
- The hermetic suite passes.
- The recipe carries the rotation-contract paragraph (Validation Commands, check 4).
- The script's non-test growth since BASE is within the declared bound (Validation Commands, check 2).

**Ship when:** none; this is a repository-local change with no external prerequisite or release gate.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.

**Production code:**
- `agents/skills/maintenance/scripts/friction_audit_quant.py` (Task 2: `_scan_tool_usage`, `_scan_session_input`)

**Tests:**
- `agents/skills/maintenance/tests/test_friction_audit_quant.py` (Task 2)

**Documentation:**
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 1: the rotation-contract paragraph)

**Plan-related extension:** implementation and review may change files not listed above only when the change is causally related to this plan, such as correcting a regression introduced by the pushed-down scans. Otherwise reject the finding with a one-line reason.

**Out of scope; reject unless plan-related:**
- `_scan_logs`, `_daily_log_files`, and the LOG constants; the log half's fix and the rotation contract's code shape are frozen (the note is the contract).
- `_filter_rows` and every aggregation function; the Python arbiter and the aggregation are frozen.
- The audit recipe's sections other than the added paragraph, and the script's CLI surface; no flag or default changes.
- The audit lane's state file shape and watermark semantics; the counts and watermark fields are unchanged.
- `scripts/py_guard.sh` and its cap; no cap change is authorized.

## Validation Commands

Run from the repository root. `BASE` is the revision Task 1 records before its first commit; export it in the shell that runs the block.

```bash
bash <<'BASH'
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
QUANT="$REPO/agents/skills/maintenance/scripts/friction_audit_quant.py"
TESTS="$REPO/agents/skills/maintenance/tests/test_friction_audit_quant.py"
RECIPE="$REPO/docs/maintenance/recurring-tasks/friction-audit.md"
PLAN="$REPO/docs/history/plans/2026-11-26-friction-audit-store-pushdown-gz-contract.md"
cd "$REPO"

# 1. No whole-table read remains in the quant pass (Task 2).
if grep -nF 'fetchall' "$QUANT"; then
  echo "FAIL: a whole-table read remains in the quant pass" >&2
  exit 1
fi

# 2. The script's non-test growth stays inside the declared bound against the base Task 1 recorded.
test -n "${BASE:-}" || { echo "FAIL: BASE not recorded (Task 1 first item)" >&2; exit 1; }
STATS="$(git diff --numstat "$BASE" -- agents/skills/maintenance/scripts/friction_audit_quant.py | awk '{print $1 " " $2}')"
test -n "$STATS" || { echo "FAIL: the quant script is unchanged since BASE" >&2; exit 1; }
read -r ADDED REMOVED <<< "$STATS"
test "$((ADDED - REMOVED))" -le 24 || { echo "FAIL: the script grew by $((ADDED - REMOVED)) non-test lines, over the declared bound" >&2; exit 1; }

# 3. The hermetic suite, including the conservative-contract test and the memory-shape witness, passes under the memory guard.
scripts/py_guard.sh python3 -m unittest discover -s agents/skills/maintenance/tests -p 'test_friction_audit_quant.py' > /dev/null

# 4. The rotation-contract paragraph exists at its pinned anchor.
grep -qF 'Rotation contract' "$RECIPE" || { echo "FAIL: the rotation-contract paragraph is missing" >&2; exit 1; }

# 5. Text policy over the scoped paths and the added lines.
bash scripts/check-no-em-dash.sh file "$PLAN"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/maintenance/scripts/friction_audit_quant.py agents/skills/maintenance/tests/test_friction_audit_quant.py docs/maintenance/recurring-tasks/friction-audit.md
bash scripts/scan-public-hygiene.sh --files agents/skills/maintenance/scripts/friction_audit_quant.py agents/skills/maintenance/tests/test_friction_audit_quant.py docs/maintenance/recurring-tasks/friction-audit.md
BASH
```

### Task 1: Record the rotation contract in the audit recipe

Context surface: the plan's Terms, this task, and Standing constraints.

Files:

- `docs/maintenance/recurring-tasks/friction-audit.md`

Primary class anchors:

- the `Log location and event schema` paragraph in the recipe's Data map section (the new paragraph sits directly after it)

Evidence:

- The daily-file selector in `_daily_log_files` admits only names matching the `zcode-` prefix, the `.jsonl` suffix, and the exact `zcode-YYYY-MM-DD.jsonl` length, so a `.gz` sibling fails both the suffix and the length checks and never reaches the histogram.
- Verified at the 2026-11-28 tip: the logs dir holds `zcode-2026-10-31.jsonl.gz` through `zcode-2026-11-04.jsonl.gz` and plain files for 2026-11-22 through 2026-11-28; the days 2026-11-05 through 2026-11-21 are absent in both forms.
- The recipe's data map names the log location and schema but never mentions rotation; the row's expected clause asks the recipe to name the contract either way.

- [x] Record the base revision in the run notes before any commit: `BASE="$(git rev-parse HEAD)"`. [class: REPOSITORY_TEST]
- [x] Run, expect RED: `grep -qF 'Rotation contract' "$RECIPE"` exits 1 (the anchor is absent). [class: REPOSITORY_TEST]
- [x] Add one paragraph directly after the `Log location and event schema` paragraph in the Data map section, opening with the literal `Rotation contract (recorded 2026-11-28, origin docs/history/backlog/2026-11-26-friction-audit-log-phase-whole-delta-rss.md):` and stating, in this order: rotated-away days are outside mining scope; the quant script's daily-file selector admits only plain `zcode-YYYY-MM-DD.jsonl` names (exact prefix, suffix, and length), so a `.gz`-rotated sibling silently never reaches the per-day histogram; a decompressed day re-enters scope only when its day still sits after the logs watermark, because the watermark marks the day processed; and the verification fact that the logs dir at the 2026-11-28 tip held five `.gz` siblings (2026-10-31 through 2026-11-04) while the plain forms of 2026-11-05 through 2026-11-21 were gone entirely. Name no code change and add no warning-line requirement. [class: IMPLEMENTATION_REQUIRED]
- [x] Run, expect GREEN: the check 4 grep passes and `bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- docs/maintenance/recurring-tasks/friction-audit.md` exits 0. [class: REPOSITORY_TEST]
- [x] Commit: `friction-audit: record the gz rotation contract in the recipe data map`. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Push the store watermark filters into SQL

Context surface: the plan's Terms, this task, and Standing constraints.

Files:

- `agents/skills/maintenance/scripts/friction_audit_quant.py`
- `agents/skills/maintenance/tests/test_friction_audit_quant.py`

Primary class anchors:

- `_scan_tool_usage` in `agents/skills/maintenance/scripts/friction_audit_quant.py`
- `_scan_session_input` in `agents/skills/maintenance/scripts/friction_audit_quant.py`

Evidence:

- `_scan_tool_usage` runs `SELECT tool_name, status, error_code, error_message, started_at FROM tool_usage` with no WHERE and fetchalls it whole; `_scan_session_input` does the same over `SELECT time_created, session_id, payload FROM session_input`. The audit state at the tip records 601,405 cumulative tool rows and 8,881 input rows (the watermark counters), and the host tables measure about 299,000 and 5,400 rows (read-only counts during authoring, 2026-11-28); the weekly delta is a few hundred, so the whole-table lists dominate the store pass's retained memory.
- `_filter_rows` decides delta membership today over the whole fetched list; pushing the numeric comparison into SQL leaves its decisions byte-identical because the SQL leg only excludes numeric rows the arbiter would exclude (strictly-after and at-or-after comparisons over the same parsed bounds, the bound being the largest integer millisecond the arbiter excludes).
- The log half's precedent witness pins the same non-retention property for `_scan_logs` with a tracemalloc peak bound; the store-half witness mirrors it.

- [x] Conservative-contract test, a new test in the suite's main test class: given a fixture store whose `tool_usage` and `session_input` tables hold rows in all four documented timestamp forms (epoch-ms integers, ISO-8601 text, digit-string text, null) plus one real-typed timestamp row (a fractional-milliseconds float), one row exactly one millisecond after the floor, and a floor carrying sub-millisecond microseconds (an ISO-8601 string whose microseconds component is at or above 500 and not a multiple of 1000, so a rounding derivation demonstrably differs from the pinned floor derivation), expects the scanned delta of each scan to equal a parity reference computed in the test by whole-table fetch plus the unchanged `_filter_rows`, with the warnings lists compared alongside the delta rows. The fixture shape must actually hold the text forms: SQLite INTEGER affinity converts a well-formed digit string to an integer on storage, so the fixture also builds a TEXT-affinity variant of each table (digit strings stay text there, and the scanned delta equals the parity reference on that variant too, proving the pinned clause keeps text rows under lexicographic affinity pressure) alongside the host-shape integer columns, and the fixture asserts `typeof(...)` per row so a silently converted form fails the fixture rather than passing vacuously. [class: REPOSITORY_TEST]
- [x] Memory-shape witness, a new test in the suite: given a fixture store with a large pre-watermark population (on the order of 5,000 `tool_usage` rows and 2,000 `session_input` rows below the floor, each carrying realistic message and payload text so the whole-table retention measures above the bound) and a small delta tail (on the order of 40 rows above the floor), expects the traced peak around one scan call of each scan to stay under 1 MiB, a bound today's whole-table read breaches and the pushed-down read passes; each scan's returned delta is also asserted to equal the fixture's delta tail, so the witness cannot pass on a scan that streams nothing. Both halves must breach the bound on today's code before implementation: at 2,000 input rows the payload text needs roughly 300 or more characters on average to push the whole-table peak over 1 MiB, so the population sizes or text lengths are the implementer's to tune until both halves observe RED, recorded in the run notes (measured at review: 5,000 tool rows at about 130-character messages trace 4,468 KiB, while 2,000 input rows at about 250-character payloads trace only 899 KiB, under the bound). [class: REPOSITORY_TEST]
- [x] Run, expect RED: the memory-shape witness fails on its peak assertions (today's code fetchalls the whole fixture tables) and every existing test passes (the conservative-contract test passes on today's code; it is a parity pin, not a RED driver). [class: REPOSITORY_TEST]
- [x] Push the filter down in both scans: in `_scan_tool_usage` and `_scan_session_input`, compute the epoch-ms bounds with the pinned derivation (the floor bound is the largest integer millisecond the arbiter excludes: `math.floor` over the parsed bound's epoch-ms, never `round`, never bare `int()` truncation; a digit-string watermark value parses directly as an integer with no float participation; absent bound stays absent), add the conservative WHERE clause in the pinned clause shape to each query (the typeof-guarded numeric-arm-only predicate: rows whose timestamp column reads back integer or real are excluded when at or before the floor bound or before the since bound; text and null rows are never excluded by SQL), pass the bounds as bound parameters, delete the `fetchall()` whole-table read, and pass the cursor into the unchanged `_filter_rows`, which already iterates any iterable and sorts once at the end, so the returned delta, order, warnings for rows the SQL leg passes, and downstream counts are byte-identical on the same store. Keep the change inside the two scan sites plus, if shared, one small helper they alone call; no other function changes, and no inline copy of the arbiter's logic is written. [class: IMPLEMENTATION_REQUIRED]
- [x] Run, expect GREEN: the memory-shape witness passes, the conservative-contract test passes, and the whole suite passes with no existing assertion changed. [class: REPOSITORY_TEST]
- [x] Unchanged-behavior regression pins, existing tests expected GREEN before and after (`FrictionAuditQuantTest.test_cold_start_full_scan` for the no-bounds degeneration, `FrictionAuditQuantTest.test_watermark_delta_only` for the floor comparison, `FrictionAuditQuantTest.test_digest_and_counts_written` for byte-identical artifacts, `FrictionAuditQuantTest.test_state_wrong_field_types_degrade_to_cold_start` for the warned cold start); given their stores, expects the same outcomes as before this task. [class: REPOSITORY_TEST]
- [x] Live-store witness: given the default session store on this host, expects the quant pass run under `scripts/py_guard.sh` at the default cap with `--out-dir` pointing at a scratch directory (never the audit lane's real `.ai-playbook/friction-audit`) to exit 0 and write its report pair; when the default store is absent, expects the run to be skipped with a note in the run log. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block with `BASE` exported; expect every check to pass. [class: REPOSITORY_TEST]
- [x] Commit: `friction-audit: push the store watermark filters into SQL`. [class: IMPLEMENTATION_REQUIRED]

## Documentation Impact Assessment

The `docs/` directory was scanned. Task 1 adds the rotation-contract paragraph to the audit recipe's data map; no other document changes. The quant pass's invocation, artifacts, and state shape are unchanged, so no other recipe or skill text is touched. The landing prunes the design-input entry and marks the origin row with this plan's path through the plan lifecycle (the row stays as the execution scope of record; the exec lane closes it).

## Disposition of backlog origin and design input

- Resolution: operator; the answered question file docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md owns the direction, and this plan completes the option's store half plus the rotation-contract note.
- The design input's landing-time sentence ("prunes the origin row's open residuals or closes the row") is satisfied by the lifecycle convention rather than a landing-time row deletion: the `plan:` marking at landing covers the row, and the exec lane closes it at execution (the shape the canonical completed plans record, the origin row deleted in the archive commit after execution).
- The origin row docs/history/backlog/2026-11-26-friction-audit-log-phase-whole-delta-rss.md gains `plan:` front matter naming this plan at landing and stays at the backlog root as the covered-pending-execution scope of record.
- The design-input entry docs/history/prompts/plan/2026-11-26-friction-audit-store-pushdown-gz-contract.md is pruned by this landing as a rider, with this section as its receipt.
