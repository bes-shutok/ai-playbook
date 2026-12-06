# Review metrics log

Status: DORMANT (retired 2026-11-22 by e7abdec40, which removed the producing pass and its `summarize_review_stats.py` script from the weekly-measurement-rider); nothing appends to this log anymore, and the entries below are historical aggregates only.

Aggregates only; per-run reports live under ~/.ai-playbook/review-telemetry/reports/ (gitignored).

## ai-playbook 2026-10-12T132741 (weekly rider, sess_9f5841ba)

- Loops 1,977; legacy-bucket sidecars 2,519; malformed-finding skips 57.
- Ready rate per round: r1 0.16, r2 0.26, r3 0.24, r4 0.21, r5 0.17, then decaying (r8 0.04, r12 0.01, r16 0.00); findings per round decay 12,670 (r1) to 72 (r16).
- Cap-exhaustion share and complexity-band segmentation: not present in this run's report output; recorded as absent rather than synthesized.

## ai-playbook 2026-10-20T121209 (weekly rider)

- Loops 1,270; legacy-bucket sidecars 1,532; malformed-finding skips 41.
- Findings per round decay: 7,942 (r1), 4,263 (r2), 2,928 (r3), 2,022 (r4), 1,343 (r5), down to 58 (r16) and 15 (r20).
- Ready rate per round: r1 0.18, r2 0.25, r3 0.23, r4 0.21, r5 0.17, r6 0.10, then decaying (r8 0.04, r12 0.01, r20 0.00).
- Cap-exhaustion share: 34 of 1,270 loops (0.03).
- Complexity-band segmentation: small 50 loops (cap share 0.00, ready r1 0.50), medium 280 (0.02, ready r1 0.24), large 570 (0.05, ready r1 0.14), unknown 370 (0.00, ready r1 0.16; the legacy bucket counts in the unknown band).

## 2026-10-27 review-metrics run (aggregates only)

- Source: review-metrics-20261027T1300.md; 841 loop(s) parsed, legacy bucket 960, 27 malformed-findings stats files skipped (per-file skip lines in the report).
Throughput
- children[] by kind over the retention window (last 20 entries; lower bound, not a period total): {"?": 1, "author": 7, "exec": 9, "execute": 2, "execution": 1}.
- Evidenced completions in window: execution landings 2 (java-guideline rule 27 squash 9763a98ad; plan-authoring-branch-manifest-handoff squash eee052601, target plan archived this turn), authoring completions 1 (done-writer-adoption-guards plan at the plans root, certification oracle pass), audit dispatches 1 (deferred-retriage idle child offpeak-b79324e8, queued).
- Error/park proxy: entries with failed outcome or parked recovery in window: 0 read this turn; standing turn_error names the persistent interrupted-manifest refused head 20261025T194856Z-75b095a82a7d (deliverables witness failed); pending_dispatch null; pending_rearm null.
- Queue depth: ready prompt-log entries log:4 EXEC + 9 PLAN (1 frozen), plan-uncovered open backlog items 107, open top-level plans 21 (post-landing; live counts at report time).

## 2026-11-06 review-metrics run 20261106T212251 (weekly rider)

- Source: `~/.ai-playbook/review-telemetry/reports/review-metrics-20261106T212251.md`; 988 loops, 969 sidecars in the legacy bucket, 21 cap closures (0.02 share).
- Ready rate per round: r1 0.20, r2 0.25, r3 0.23, r4 0.18, r5 0.14, decaying to 0.01 by r20. Findings fell from 5,205 at r1 to 27 at r20.
- Complexity bands: small 46 loops (cap share 0.00, r1 ready 0.46); medium 227 (0.01, 0.26); large 371 (0.05, 0.14); unknown 344 (0.00, 0.18; includes legacy bucket).


## Run 20261119T112325Z (rider 2026-11-19; project ai-playbook)

Report: review-metrics-20261119T112325Z.md under the telemetry reports home. Loops 1127; legacy bucket 993; malformed-findings skips 25. Findings-per-round decay: r1 6016 findings (1859 blocking, ready rate 0.19) decaying to r6 537 (150 blocking, 0.08); ready-rate per round peaks r2 0.25; cap-exhaustion share carried in the report's per-band tables.
