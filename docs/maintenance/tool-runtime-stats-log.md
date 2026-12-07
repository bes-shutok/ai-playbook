# Tool runtime stats log

Durable aggregates-only log for the weekly measurement rider (maintenance Step 7). One section per run; created by the executing run of the `2026-09-22-tool-script-runtime-statistics` plan. Aggregates only: counts, durations, tool and script names, token sums; never prompts, message content, or foreign paths.

## 2026-09-23 run 20260923T025944 (collected date range 2026-08-24 through 2026-09-23, 31 days, full store history as of this run, host-wide)

- Top time-loss rows (window totals): Agent 4,877 calls, 261 errors, 1,717,199 s total (about 55,394 s/day host-wide across parallel sessions, mean about 352 s per call); TaskOutput 206 calls, 5 errors, 47,257 s; AskUserQuestion 61 calls, 2 errors, 42,889 s; Bash unattributed bucket 24,280 calls, 19 errors, 27,555 s; Bash/manifest.md 754 calls, 19,167 s; Bash/done-lock.sh 2,818 calls, 3 errors, 11,267 s.
- Day token summaries: about 11.68 billion input tokens and 101.1 million output tokens joined to tool turns across the window; est_no_judgment_token_share stayed between 0.00 and 0.0183 per day (single-joined-row turns are rare on this host; sessions join many tools per turn).
- Scriptable candidates: none cleared the filing threshold (total >= 300 s/day, or mean >= 10 s at >= 50 calls/day). Every high-cost row failed the judgment-free predicate (single-joined-row call ratio 0.00 to 0.05 against the 0.80 bar); unattributed Bash volume aggregates as `other` by the repo-anchor contract.
- no-action: below threshold; top row Agent measured at 1,717,199 s across the 31-day window (about 55,394 s/day, 5.4 percent error rate, single-joined-row ratio 0.00), so no replacement backlog item is filed from this run.
- Trend: baseline run for the report home; no comparable prior report exists (the two immediately preceding same-day runs were implementation calibration runs minutes earlier, not weekly measurements).
- Retention: the report home keeps the newest 8 run-stamped artifact pairs per the miner's retention line.

## 2026-10-04 run 20261004T183348 (weekly-measurement-rider, scheduler turn 2026-10-04)

- Window: 31 days (2026-09-04 through 2026-10-04); report at docs/tmp/tool-runtime-stats/tool-runtime-stats-20261004T183348.md (retention keeps the newest 8 pairs).
- Time ranking (total seconds per active day): Agent 3,228,937 s (6,306 calls, 104,159 s/day, 8.1 percent error rate, judgment required); TaskOutput 114,854 s; unattributed Bash/other 81,653 s (53,157 calls); test_execute_plan_runtime.py 13,093 s; test_release_skill_selftest.py 1,042 s.
- Token ranking: Bash/other 4.23B, Read 2.65B, Edit 1.80B, Bash/SKILL.md 1.08B, Agent 1.06B (estimated no-judgment share per day summaries).
- Error ranking (calls >= 50): CronUpdate 19.7 percent (12/61), CronCreate 10.7 percent (45/419), Agent 8.1 percent (513/6306), Edit 6.3 percent (1110/17495), Skill 2.6 percent.
- Scriptable candidates: none cleared the filing threshold (total >= 300 s/day, or mean >= 10 s at >= 50 calls/day).
- no-action: below threshold; top row Agent measured at 3,228,937 s across the 31-day window (about 104,159 s/day, 8.1 percent error rate, judgment required), so no replacement backlog item is filed from this run.
- Review-metrics pass: FAILED this run (scripts/summarize_review_stats.py raised TypeError: 'int' object is not iterable over a sidecar findings field); fail-open, no metrics-log section appended; the rider state record carries last_result and the consult's one-day failure advance.

### Throughput

- Retention bound: the scheduler state file keeps the last 20 children[] entries; per-kind counts below are a lower bound over that window, not a true period total.
- Entries by recorded kind over the window: author/authoring-family entries 12 (of which 10 record a completed landing with worktree+branch+claim cleanup, 1 is the in-session authoring run of this turn recorded pending at survey time and completed at closeout, 1 survey-only); execute-family entries 0 in the window (the window's execution completions predate it); legacy free-text kind/outcome forms 18 entries carried verbatim from before the enum convention; formally-enumerated kinds 2.
- Authoring completions in the window (evidenced by the certification oracle over the landed plan bytes): 6 (landing receipts 160e85a5, b32dfc64, 083d0db3, 9f6981e4, 9de75c8b, 2c94d008). Execution completions in the window (evidenced by target plan archived): 0 in-window (mrbf/docs-branch/cnxe landing receipts d06cb8f1/a58f98ef/3032e750 sit outside the 20-entry window and are cited from the git log, not counted).
- Failure and park entries: entries whose outcome records failed 0; entries whose outcome_reason records a park 0; standing state at report time: turn_error null, pending_dispatch SET (registry task friction-audit parked: a live peer authoring session held the authoring lane for audit purposes at decision time), pending_rearm null, alert null, consecutive_failures 0.
- Queue depth at report time: ready prompt-log entries 10, plan-uncovered open backlog items 20, open top-level plans 1 (live counts, no retention bound).

## 2026-10-12T132741 run (weekly rider, sess_9f5841ba)

- Window: 31 active day(s) through 2026-10-12; report docs/tmp/tool-runtime-stats/tool-runtime-stats-20261012T132741.md
- Time ranking top row: Agent total=3,694,997 s (6,147 calls, 198.3 calls/day, error rate 10.2 percent; judgment required, not scriptable)
- No-action verdict: no candidate cleared the filing threshold (total >= 300 s/day, or mean >= 10 s at >= 50 calls/day); the top measured row (Agent, above) requires judgment, so no replacement shape is filed this week.
- Review-metrics pass: report review-metrics-20261012T132741.md under ~/.ai-playbook/review-telemetry/reports/; 1,977 loops, 2,519 legacy-bucket sidecars, 57 malformed-finding skips; ready rate r1 0.16, r2 0.26, r3 0.24, decaying to 0.00 by r16.

### Throughput

Lower bound over the scheduler state file's last-20 children[] retention window:

- By kind: authoring-kind 9 (authoring 5, author 3, authoring-landing-drain 1), execute 6, untyped legacy entries 5; audit/retriage 0 in window.
- Evidenced outcomes: complete (including complete-authoring-pending-landing and executed-landed-in-session) 10; progress 2; stood-down (evidenced stop) 1; pending 1 (this turn's in-session authoring entry).
- Failure/park proxy: 0 failed entries in the window; standing state at report time: turn_error=interrupted-manifest-census-growth (drain alarm, 5 dispositions executed this turn), pending_dispatch=memory-index-audit (retained per D-5), pending_rearm null. Proxy decision: the state file keeps no per-turn error ledger, so the retention-window failure and park entries stand in for the manual-interventions measure.
- Queue depth: ready prompt-log entries 15 (12 plan + 3 exec), plan-uncovered open backlog items 163, open top-level plans 1 (live reads, no retention bound).

## 20261020T121209 run (weekly rider)

- Window: 31 active day(s) through 2026-10-20; report docs/tmp/tool-runtime-stats/tool-runtime-stats-20261020T121209.md
- Time ranking top row: Agent total=3,479,804 s (6,007 calls, 193.8 calls/day, 112,251.7 s/day, error rate 9.9 percent; judgment required, not scriptable)
- Token ranking: Bash/other 5.32B, Read 2.94B, Edit 1.77B, Bash/SKILL.md 1.40B, Agent 1.15B (estimated no-judgment share per day summaries).
- Error ranking (calls >= 50): CronCreate 13.7 percent (48/351), Agent 9.9 percent (596/6007), Edit 6.8 percent (991/14499), Skill 3.9 percent (38/982), TaskOutput 2.5 percent (15/600).
- Scriptable candidates: none cleared the filing threshold (total >= 300 s/day, or mean >= 10 s at >= 50 calls/day).
- no-action: below threshold; top row Agent measured at 3,479,804 s across the 31-day window (about 112,252 s/day, 9.9 percent error rate, judgment required), so no replacement backlog item is filed from this run.
- Review-metrics pass: report review-metrics-20261020T121209.md under ~/.ai-playbook/review-telemetry/reports/; 1,270 loops, 1,532 legacy-bucket sidecars, 41 malformed-finding skips.

### Throughput

Lower bound over the scheduler state file's children[] retention window (the documented bound is the last 20 entries; the array currently holds 46 entries, so the counts below are over the retained window and remain a lower bound over the true period total):

- By kind: author 24, exec 14, authoring 1, adhoc 2, scheduler 1, untyped legacy status-only entries 4 (LANDED x3, HELD x1).
- Evidenced outcomes: authoring completions 15 (14 evidenced by the certification oracle over landed plan bytes, 1 close-origins completion evidenced by its adjudication review ready=yes with no landed plan); execution completions 11 (target plan archived); legacy status-only LANDED entries 3; adhoc landing 1; scheduler restart sweep 1; unevidenced complete entries 4; evidenced stops (stood-down/superseded/retired) 5; failure 1; progress 1; pending/in-flight 2 (live peer entries at report time); empty entry 1; legacy HELD 1.
- Failure and park entries: entries whose outcome records failed 1 (headless model-creation failure at fire; mandate discharged in-session by the operator); entries recording a parked recovery 3 (two gate-removal teardown parks standing on the series-token gap row, one ad-hoc run stood down before landing with its entry reopened); standing state at report time: turn_error null, pending_dispatch null, pending_rearm null, alert null, consecutive_failures 0. Proxy decision: the state file keeps no per-turn error ledger, so the retention-window failure and park entries stand in for the origin's manual-interventions measure.
- Queue depth at report time: ready prompt-log entries 12 (7 plan of 8 with 1 frozen + 5 exec), plan-uncovered open backlog items 84 (90 open top-level, 6 covered by open plans), open top-level plans 13 (live counts, no retention bound).

## 2026-10-27 run 20261027T130729 (collected window 31 active day(s), host-wide; weekly rider)

- Digest source: docs/tmp/tool-runtime-stats/tool-runtime-stats-20261027T130729.json (+ .md); review-metrics report: ~/.ai-playbook/review-telemetry/reports/review-metrics-20261027T1300.md (841 loop(s), legacy bucket 960, malformed-findings skips 27).
- Tool ranking (total s/day): Agent 93218.5 (calls/day 162.6, error 10.6 percent, judgment required); TaskOutput 7781.7; Bash/other 2938.6; Bash/test_done_run_wrapper.py 1316.8 (judgment required); WebSearch 544.6. Error ranking (>=50 calls): CronCreate 14.0 percent, Agent 10.6 percent, Edit 7.2 percent, CronDelete 6.6 percent.
- No-action verdict: no filing candidate cleared the threshold (total >= 300 s/day or mean >= 10 s at >= 50 calls/day) with a scriptable replacement: the top row is Agent at 93218.5 s/day over 31 active day(s), scriptable candidate: no (judgment required); every top-5 row is non-scriptable.

## 2026-11-06 run 20261106T212251 (31 active day(s), host-wide; weekly rider)

- Digest source: `docs/tmp/tool-runtime-stats/tool-runtime-stats-20261106T212251.json` (+ `.md`); no filing candidate cleared the threshold (total >= 300 s/day or mean >= 10 s at >= 50 calls/day).
- Tool ranking: Agent 80,321.1 s/day (3,970 calls; 11.0 percent errors; judgment required); TaskOutput 9,033.7 s/day; Bash/other 3,261.5 s/day; all top-five candidates require judgment or are unattributed.
- Error ranking (>=50 calls): CronCreate 13.3 percent, Agent 11.0 percent, Edit 8.1 percent, CronDelete 6.9 percent, TaskOutput 5.5 percent.
- No-action verdict: no scriptable replacement candidate met the filing threshold.

### Throughput

Lower bound over the scheduler state file's last-20 `children[]` retention window:

- By kind: author 10, exec 8, execute 1, untyped legacy 1.
- Recorded landed outcomes: author 6, exec 3; `execute` 0. Other outcomes: progress 1, deferred 4, pending 2, stood-down 1, failed 1, in-progress 1.
- Failure/park proxy: one failed child and four deferred children in the retained entries; standing `turn_error` is the prior interrupted-manifest witness refusal, `pending_dispatch` and `pending_rearm` are null, and `alert` is null. The state file keeps no per-turn error ledger, so retained outcomes are a proxy rather than a period total.
- Queue depth at report time: ready prompt-log entries 89 (13 plan, 76 exec); plan-uncovered open backlog items 349; open top-level plans 7 (live counts, no retention bound).


## Run 20261119T112309 (rider 2026-11-19)

Digest: report docs/tmp/tool-runtime-stats/tool-runtime-stats-20261119T112309.md; store-resolved session telemetry; headline per-day row Agent 2026-10-12: 140 calls, mean 556.698s, total 77937.661s.
Filing: 324 qualifying rows; one batched origin filed docs/history/backlog/2026-11-19-tool-runtime-agent-worker-cost-cluster.md (Agent worker dispatch class, 39 rows, dominant); residual classes (Bash test-suite rows, TaskOutput waits) named as data in the item, no per-row items.
Throughput:
- children[] counts by kind and evidenced outcome over the retention window (last 20 entries, lower bound): execute 14 (pending 5, failed 9 by ledger-canonical missed/cancelled merges), audit 3 (pending 1 idle-dispatched this turn, succeeded 2 by prior evidence), author 3 (succeeded 2 by certification-oracle evidence, pending 1); counts read at report time after the 2026-11-19 ledger outcome merge.
- error/park proxy: children[] failed entries in the window: 9 (clocked-order missed/cancelled merges); standing turn_error: queued-execution-starved (the aging-bound record, this turn's); parked records: none (pending_dispatch and pending_rearm null at report time). This proxy counts retention-window failures and parks, not a direct manual-intervention measure (the state file keeps no per-turn error ledger).
- queue depth at report time: ready prompt-log entries 53 (both logs, unfrozen, plan-absent), plan-uncovered open backlog items 434, open top-level plans 32.

## Run 20261127T205113 (rider 2026-11-27)

- Digest source: `docs/tmp/tool-runtime-stats/tool-runtime-stats-20261127T205113.md` (+ `.json`); 47 active days through 2026-11-27.
- Time ranking: Agent 65,546.6 s/day (5,727 calls; 7.7 percent errors; judgment required), TaskOutput 9,303.8 s/day, Bash/other 6,886.8 s/day, Bash/py_guard.sh 3,029.3 s/day, Bash/test_land_squash.py 637.9 s/day.
- Token totals reported: Bash/other 10.40B; Read 3.436B; Edit 1.856B; Agent 971.6M; Bash/py_guard.sh 333.8M.
- Error ranking (calls >= 50): ReadSession 18.0 percent (11/61), CronCreate 13.7 percent (89/649), CronUpdate 8.3 percent (7/84), Edit 8.0 percent (1,203/15,000), Agent 7.7 percent (442/5,727).
- Scriptable candidates: no candidate cleared the filing threshold (total >= 300 s/day, or mean >= 10 s at >= 50 calls/day).
- No-action verdict: no candidate cleared the filing threshold; the top row, Agent, measured 3,080,690 s across 47 active days (65,546.6 s/day; 7.7 percent errors) and requires judgment, so no backlog item was filed.

### Throughput

Lower bound over the scheduler state file's last-20 `children[]` retention window:

- By kind: author 6, execute 10, exec 1, audit 2, retriage 1. Recorded outcomes: `landed_as` 10, `complete` 5, `complete_1/1` 2, `completed` 1 (superseded idle entry), `no_plan` 1, and `failed` 1.
- Evidenced completions: authoring 5 (certified plans at ready=yes); execution 10 (target plans archived; the superseded idle entry excluded); audit 1 and retriage 1 completed.
- Failure/park proxy: one failed child and zero explicit parked-outcome entries in the window; standing state at report time: `turn_error=parent-carrier-listing-unavailable`, `pending_dispatch=null`, `pending_rearm=SET`, `alert=null`. The state file keeps no per-turn error ledger, so retention-window failures and parked outcomes are a proxy for manual interventions, not a direct measure.
- Queue depth at report time: ready prompt-log entries 15 (9 exec, 6 plan), plan-uncovered open backlog items 46, open top-level plans 6 (live counts, no retention bound).

## Run 20261205T154620 (rider 2026-12-05)

- Digest source: docs/tmp/tool-runtime-stats/tool-runtime-stats-20261205T154620.md (+ .json); 55 active days 2026-10-12 to 2026-12-05.
- Time ranking: Agent 56,013.1 s/day (7,048 calls; 6.3 percent errors; judgment required), Bash 9,672.0 s/day (236,826 calls; 0.1 percent errors), TaskOutput 9,142.0 s/day (1,641 calls; 3.7 percent errors).
- Token totals reported: Bash 22.54B; Read 4.57B; Edit 2.36B; Agent 1.21B; TaskOutput 257.7M.
- Error ranking (calls >= 50): OffPeakCreate 55.2 percent (37/67), TaskStop 12.6 percent (11/87), ReadSession 12.5 percent (11/88), CronCreate 12.4 percent (90/726), CronUpdate 11.0 percent (11/100).
- Scriptable candidates: the threshold-clearing rows are Agent (judgment required), TaskOutput (sub-agent waits, judgment), Bash/other (unattributed), Bash/py_guard.sh, Bash/done-lock.sh, Bash/land_squash.sh (the loop's own machinery).
- No-action verdict: no candidate cleared the filing threshold with a scriptable replacement; the top row, Agent, measured 3,080,723 s across 55 active days (56,013.1 s/day; 6.3 percent errors) and requires judgment, so no backlog item was filed.

### Throughput

Lower bound over the scheduler state file's last-20 children[] retention window (counts below are a lower bound over the true period total):

- By kind: author 4, authoring 2 (legacy spelling), execute 7, exec 1, audit 4, adhoc 2. Recorded outcomes: completed 14, done 3, landed 1, failed 3, pending 1 (the audit dispatched this turn at report time).
- Recorded terminal-positive entries: authoring 6, execution 7 (target plans archived per their completion adjudications), audit 2; recorded outcomes are counted as landed, not re-verified at report time.
- Failure/park proxy: three failed children in the window (the two stale 09:08Z dispatches adjudicated this turn, plus the ceiling-bound interrupted weekly-skill-review delivery at 15:44Z); zero explicit parked-outcome entries; standing state at report time: turn_error null, pending_dispatch null, pending_rearm null, alert SET (child-cap tripped 15:46Z, scheduling children stopped until human clear), consecutive_failures 3. Proxy decision: the state file keeps no per-turn error ledger, so retention-window failure and park entries stand in for the manual-interventions measure.
- Queue depth at report time: ready prompt-log entries 3 (unclaimed eligible plan entries), plan-uncovered open backlog items 21, open top-level plans 1 (live counts, no retention bound).

## Run 20261207T144907 (weekly rider 2026-12-07)

- Report: `docs/tmp/tool-runtime-stats/tool-runtime-stats-20261207T144907.md` (+ JSON); 57 active days, 2026-10-12 through 2026-12-07. The worktree report home had no prior pair, so trend comparison starts here.
- Time ranking: Agent 3,080,728 s across 7,254 calls (54,047.9 s/day; 6.1 percent errors; judgment required); TaskOutput 502,808 s; Bash/other 328,734 s; Bash/py_guard.sh 50,308 s; CreateWorkflow 1,801 s.
- Token ranking: Bash/other 12.77B; Read 4.74B; Edit 2.47B; Bash/py_guard.sh 1.40B; Bash/validate_review_staging.py 1.25B.
- Error ranking (calls >= 50): OffPeakCreate 63.2 percent (55/87), TaskStop 14.4 percent (13/90), ReadSession 12.6 percent (12/95), CronCreate 12.1 percent (91/754), CronUpdate 10.7 percent (11/103).
- Scriptable candidates: none cleared the filing threshold. No-action: no backlog item filed; top row Agent requires judgment and has no scriptable replacement.

### Throughput

- Retention bound: the scheduler state file keeps the last 20 `children[]` entries; counts are a lower bound over that window.
- By kind: adhoc 5, audit 1, author 4, execute 10. By recorded outcome: succeeded 14, progress 2, completed 2, done 1, landed 1.
- Evidenced completions: authoring 2 (both entries cite certified, landed plans); execution 10 (each target plan is archived in `docs/history/plans/completed/`).
- Failure/park proxy: failed entries 0, parked-outcome entries 0; standing state at report time: `turn_error=null`, `pending_dispatch=null`, `pending_rearm=null`, `alert=null`. The state file keeps no per-turn error ledger, so retained outcomes are a proxy, not a direct manual-intervention measure.
- Queue depth at report time: ready prompt entries 0 (both plan prompt entries had existing plan-claim branches); uncovered open backlog rows 17 (23 open rows, 6 with plan pointers); open top-level plans 1. These are live counts without a retention bound.
