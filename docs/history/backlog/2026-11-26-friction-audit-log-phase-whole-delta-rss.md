---
worth: yes
reason: the audit's log-mining phase loads every delta day's full text plus all parsed lines into one list retained to run end (and the store pass fetchalls both tables whole), so a weekly delta at current per-day volumes deterministically exceeds the default 1 GiB guard cap, killing the phase and burning a registry strike each cadence
where: scripts/friction_audit_quant.py
added: 2026-11-26
seen: 4
level: cause
---

# Backlog: friction-audit log phase retains the whole delta in RSS (streaming rewrite owed)

**Skill/step:** the quant script's `_scan_logs` (scripts/friction_audit_quant.py:348-376) and the whole-table store scans (:295-324), invoked by the audit recipe's script invocation step (docs/maintenance/recurring-tasks/friction-audit.md).

## Observed versus expected

**Observed (2026-11-25 19:07Z and 19:14Z, this repository):** two memory-guard kills of the quant pass in one audit run (1134 MiB and 1351 MiB group RSS against the 1024 MiB default cap; `.ai-playbook/memory-guard/incidents.jsonl`). The 24-day log delta was about 563 MB of raw JSONL across six daily files; `_scan_logs` reads each file whole (`read_text`), splits it a second time (`splitlines`), parses every line into a dict, and appends all of it to one `processed` list that lives until the run ends, so RSS scales with the whole delta at once. The store scans compound it: `tool_usage` and `session_input` are `fetchall`ed whole before the watermark filter. A steady weekly cadence at current volumes (about 80 MB/day) re-enters the same wall every run, so each cadence burns a strike plus a work-lane slot capture (the adjacent row docs/history/backlog/2026-11-25-soft-failing-audit-refire-captures-work-lane-slot.md) with no audit progress. Recovery on 2026-11-26 07:2x-07:3xZ used the existing `--logs-dir` surface with per-day staging dirs (five chunk runs plus one canonical run, all under the cap, zero breaches; chunk digests under `.ai-playbook/friction-audit/chunks/`) - a workaround, not a fix.

**Expected:** the log phase streams: iterate a file line by line, aggregate the per-day histogram incrementally, and free per-file structures as it goes, so RSS is bounded by one line plus counters regardless of delta size; the store scans push the watermark filter into SQL instead of fetching whole tables. Same lines, same noise filter, same counts (behavior-preserving, checkable against the existing fixtures). Secondary finding while reading the source: `_daily_log_files` silently skips `.gz`-rotated files, so rotated-away days (11-05 through 11-19 are already gone from the logs dir entirely) never reach the histogram; the recipe should name the rotation contract either way.

**Recurrence note (T1):** cause_check measures 4 touching records on this script in 60 days, so per the root-cause routing this row carries the evidence while the question file docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md asks the operator to pick the remedy; no fix plan is authored until it is answered.

## Evidence (2026-11-26, the streaming rewrite landed for the log half)

The operator directed the completion interactively (the `$self-heal` order in the maintenance session, after declining the ack-file route): the log phase now streams (`_scan_logs` folds the per-day histogram in place, each line parsed and released; JSON-null lines classify unparseable at parity with the old explicit branch; the universal-newlines vs `str.splitlines` divergence is recorded in the docstring), with a tracemalloc peak-bound test pinning the non-retaining property and a count-parity test for the unparseable/blank arms (suite 8/8; real-corpus cold start over 7 plain log days, 725,368 lines, exit 0 under the default 1 GiB cap; r1 margins: retained shape 72,839 KiB vs streamed 152 KiB traced peak). Guard kills 2026-11-25 19:07Z/19:14:45Z are fixed at the log half; this row stays open for the store-side SQL watermark pushdown and the `.gz` rotation-contract note. Question docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md answered 2026-11-26 (streaming route approved; the 2026-11-26 07:2xZ per-day staging recovery remains the recorded interim shape).
