---
worth: yes
reason: the weekly tool-runtime report hit the default memory guard on the current store; the failure is separate from the earlier time/size trigger for streaming
where: scripts/tool_runtime_stats.py
added: 2026-11-26
seen: 0
level: cause
plan: docs/history/plans/2026-11-26-tool-runtime-stats-memory-bounded.md
---

# Backlog: tool-runtime stats miner exceeds guarded memory on the full store

## Problem and evidence

On 2026-11-26 the due weekly rider's full-history run was killed by `py_guard` at 1,056,560 KiB against the 1,048,576 KiB default cap; the store was 7.6 GB, the run lasted about 7½ minutes, and no report artifact was produced. `scripts/tool_runtime_stats.py` fetches the Bash join and full tool rows, retains per-turn token and joined-count maps, and keeps duration lists in output buckets (`scripts/tool_runtime_stats.py:250, 368-390, 402-405`). Full-history mode is the default. The guard incident is recorded in `.ai-playbook/memory-guard/incidents.jsonl`.

Earlier plan `docs/history/plans/completed/2026-09-28-p62-tool-runtime-stats-tail.md` deferred streamed aggregation until a live run exceeds about 10 minutes or the store exceeds about 20 GB. Neither trigger fired here; this row records the separate memory-cap failure and does not claim that deferral was discharged.

Expected: the scheduled weekly report completes at the current supported store size while preserving its all-history aggregates under the default cap.

Suggested next step: assess whether a bounded-memory design is warranted for this failure despite the earlier time/size deferral, and select an approach that preserves the per-day, tool, script, token-allocation, percentile, trend, and candidate results. Why not fixed now: this maintenance turn completed its one-plan authoring mandate; the rider's fail-open rule recorded a one-day retry, and no cap increase was authorized.

## Cause check

- Seen: 0 (`scripts/cause_check.py seen --repo . scripts/tool_runtime_stats.py`).
- Why chain: the report hits the memory guard because the all-history scan fetches and retains full-table rows and per-turn maps; memory therefore grows with the historical store until it exceeds the process cap.
- Level: cause.
- Self-made: yes; the failing surface is this repository's report script, and a streaming or SQL-bounded fix adds no machinery.
- Delete option: deleting the miner removes the weekly tool-runtime measurement source required by the rider.
