---
asked: 2026-11-26
for:
  - docs/history/backlog/2026-11-26-friction-audit-log-phase-whole-delta-rss.md
  - docs/history/plans/2026-11-26-friction-audit-store-pushdown-gz-contract.md
answer: "Streaming rewrite approved for the log phase (2026-11-26, interactive, Option 1): the operator declined to create the ack file (Option 2's precondition stayed unmet) and ordered completion via self-heal in the maintenance session, so the streaming `_scan_logs` rewrite landed the same day, panel-reviewed (focused 4-worker r1 + verification passes) with a tracemalloc peak-bound test pinning the non-retaining property; the store-side SQL watermark pushdown (the option's other half) and the .gz rotation-contract note remain open on the for-row; the 2026-11-26 07:2xZ per-day staging recovery stands as the recorded interim shape and is retired by this landing for future cadences."
---
# Question: How should the friction-audit log phase get its memory back: streaming rewrite, raised cap, staging mode, or a mix?

## Options

1. **Approve the streaming rewrite (recommended).** A behavior-preserving plan task rewrites `_scan_logs` to stream line by line and pushes the store watermark filters into SQL; every future run fits the default 1 GiB cap with wide margin, no operator involvement, and the guard keeps its teeth for genuinely runaway processes.
2. **Raise the cap for this invocation via the ack file, alone or paired with the streaming rewrite.** You create `~/.ai-playbook/memory-guard-acks.json` with a `max_cap_mib` at or above 4096 and runs pass `--operator-ack`; the ack unblocks the cadence immediately while the streaming rewrite lands, and the ack file is deleted at the rewrite's landing so the raised cap does not outlive its need. The ack half alone changes no code, but every run of this script may then grow toward 4 GiB and the retain-whole-delta shape stays.
3. **Keep the per-day staging workaround as the operating mode.** No code, no cap change; each cadence run mines day by day through staged `--logs-dir` invocations (the 2026-11-26 recovery shape, recorded in the audit state), paying several invocations and side-carried chunk digests per cycle indefinitely.

Merged 2026-11-28: previous options 2 and 3 combined; both named the same ack-file mechanism.

## What happened

- 2026-11-25 19:07Z and 19:14Z: the audit's log-mining phase was killed twice by the memory guard (1134 and 1351 MiB against the 1024 MiB default cap) while mining a 24-day, about 563 MB log delta; the phase retains every delta day's text and parsed lines in memory until the run ends, so the kill is deterministic at weekly cadence.
- 2026-11-26 07:25Z-07:31Z: a self-heal recovery completed the phase in-authority with five per-day staging runs plus one canonical run (all under the cap, zero breaches); the evidence row carries the cause and the workaround record.
- 2026-11-26: cause_check measures 4 touching records on the script in 60 days, so the recurrence rule applies and this question replaces the fix authoring.

## Why it matters

The friction-audit lane is one of the recurring tasks the indefinite-operation mandate depends on; at current log volumes its quantitative pass cannot complete a normal weekly delta under the default cap, so every cadence either burns a strike (and, until the slot-capture fix, a work-lane slot) or needs operator involvement each cycle. The choice is between one bounded code fix and a standing operational tax.

## What I tried

- The smallest in-authority workaround (per-day `--logs-dir` staging) was applied and verified 2026-11-26; it completes the phase but is multi-invocation and leaves the root cause standing.
- The ack path was checked first: `~/.ai-playbook/memory-guard-acks.json` still did not exist as of 2026-11-26 07:25Z, so no raised-cap run was available.
- Dropping the log phase was rejected: the per-day event histograms are the audit recipe's named data map, and the store tables do not carry event-class data.

## Examples

- Option 1: the next cadence run (due 2026-12-03) mines the full week in one invocation under the default cap.
- Option 2: the next cadence run passes `--operator-ack` and peaks somewhere under 4 GiB; the guard admits it on your ack file, and when the streaming rewrite lands from its plan the ack file is deleted at that landing.
- Option 3: the 2026-12-03 run stages per-day invocations and side-carries per-day chunk digests, as today's recovery did.

## Words used

- friction-audit quant script: `scripts/friction_audit_quant.py`, the watermark-driven quantitative pass of the audit lane.
- log-mining phase: the `_scan_logs` half of that script, which mines daily `zcode-YYYY-MM-DD.jsonl` files past the log watermark into per-day event histograms.
- memory guard: `scripts/py_guard.sh`, the 1 GiB process-group RSS ceiling wrapper mandated for agent-initiated Python; breaches kill the group and record an incident line.
- ack file: `~/.ai-playbook/memory-guard-acks.json`, the operator-owned file whose `max_cap_mib` plus the `--operator-ack` flag permits a cap above the default, hard-capped at 4 GiB.
- staging workaround: pointing the script's documented `--logs-dir` argument at a temporary directory holding one day's log at a time, so each run's delta is one file.
- streaming rewrite: reading each log file line by line with incremental per-day aggregation and freeing per-file structures, plus SQL-side watermark filtering for the store tables.
- recurrence rule: the rule that asks a question instead of landing another fix when a surface has 3 or more touching records in 60 days, counted by `scripts/cause_check.py`.
- cadence run: the friction-audit lane's weekly run; its due date is stamped in `.ai-playbook/friction-audit/state.json` as `next_due` (currently 2026-12-03T07:31:05Z).
- `--logs-dir`: the quant script's argument that points the log-mining phase at a given log directory instead of the default per-day log home; the staging workaround points it at a temporary directory holding one day's log at a time.
- `--operator-ack`: the memory guard's flag that admits a cap above the default when the operator-owned ack file exists.
- `_scan_logs`: the quant script's function that implements the log-mining phase.
- `max_cap_mib`: the ack file's key that states the raised memory cap in MiB; the guard hard-caps it at 4 GiB.
- `~/.ai-playbook/memory-guard-acks.json`: the operator-owned ack file whose presence plus `--operator-ack` permits the raised cap.
