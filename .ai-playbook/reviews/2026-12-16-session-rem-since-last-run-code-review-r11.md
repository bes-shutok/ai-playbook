# Code Review: session-rem-since-last-run (r11)

## Metadata
- Type: Code Review
- Date: 2026-12-16
- URL or Artifact: `docs/history/plans/2026-12-14-session-rem-since-last-run.md`
- Round: r11
- Base: `27c01a97dab90bca34aaeac32e187c9f11dcbc90` (`main` at launch)
- Merge base: `c31502135ad6bafdff2a7e342380bb36098e3828`
- Reviewed head: `3c62e0602ddc27c968b71c0d81ef15cbeea2d7fa`
- Diff bytes: 214987
- Source digest: `ececc46d5a66ad5117cfec9e3aa75d8f14d579bfc61ca86f39e4cd15337816be`
- Panel: correctness-completeness (`r11_correctness`), testing (`r11_testing`), design-simplicity (`r11_design`), contract-docs (`r11_contract_docs`), risk (`r11_risk`)
- Findings: 1 (0 blocking)
- Worker payloads: `docs/tmp/execute-plan/session-rem-since-last-run/review-11-worker-correctness-completeness-payload.md`, `review-11-worker-testing-payload.md`, `review-11-worker-design-simplicity-payload.md`, `review-11-worker-contract-docs-payload.md`, `review-11-worker-risk-payload.md`

## Scope
Full `main...HEAD` diff under the plan's Review Scope. Must-fix paths are all paths declared in the plan's Review Scope. Out of scope: `agents/skills/learn/` and every learn call site (Part 2 owns them); `agents/skills/maintenance/scripts/friction_audit_quant.py` (its checkpoints already advance per run). No unrelated backlog origin applies. Prior findings were context, not a review filter.

## Findings

### Critical
None.

### High
None.

### Medium
None.

### Low

#### F1. Narrow the same-second retry guarantee
- **Severity**: Low
- **Blocking**: false
- **Consequence**: The session-rem instructions promise that any same-second retry has no new window, although a failed window stays at its start and can be retried in that same second. An operator could rely on the wrong retry behavior after a store failure.
- **Anchor**: `agents/skills/session-rem/SKILL.md:69`, same-second retry sentence.
- **Workers**: contract-docs (`r11_contract_docs`)
- **Triage**: fixed

#### Comment (posted as-is when approved)
The same-second retry guarantee is too broad. When a store failure holds a window, `_run_since_last_run` leaves the watermark at that window’s start, so a retry in the same second has a window to retry. Please scope this sentence to successful runs whose watermark already reached the current end; for example: “After a successful run advances the watermark to the current UTC second, a same-second retry has no new window and leaves the existing folder and watermark unchanged.”

#### Analysis (not posted)
Verified against `session_digest.py`: a held failure sets `advance = window_start` (line 2362) before persisting the watermark, so a subsequent same-second invocation still has that window. `test_second_window_store_failure_holds_and_does_not_read_third` proves the watermark remains at the failed window's start. The fix narrows only the skill sentence to the successful-advance case. It was checked against the code path and scoped text, hygiene, and diff checks; no test ran for this documentation-only correction. The finding is related to the current plan and fixed in the run.

## Mutator failure-mode matrix

| Public mutating operation | Failure mode checked | Evidence | Result |
|---|---|---|---|
| Default digest (`main` with `--since-last-run`) | Lock contention, acquisition failure, held store failure, and same-second rerun must preserve shared state or retry the held window as specified. | `test_refuses_default_digest_when_digest_lock_is_held`, `test_refuses_digest_when_lock_acquisition_fails`, `test_second_window_store_failure_holds_and_does_not_read_third`, `test_default_runs_in_same_second_do_not_replace_a_day_folder` in `agents/skills/session-rem/tests/test_session_digest.py`; focused reader suite passed 289 tests in round 10. | Checked; held-failure watermark contract correction recorded in F1. |
| Manual digest (`main` with `--start` and `--end`) | Lock contention must refuse without changing output; manual mode must never read or write the default watermark. | `test_refuses_manual_digest_when_digest_lock_is_held`, `test_manual_run_never_reads_or_changes_watermark` in `agents/skills/session-rem/tests/test_session_digest.py`; focused reader suite passed 289 tests in round 10. | Checked. |
| Distill (`main` with `distill`) | Lock contention must refuse before day-folder reads/report writes; normal path writes report and mid-write failure leaves no partial report. | `test_refuses_distill_before_reading_day_folders_when_digest_lock_is_held`, `test_cli_distill_writes_report_for_utc_today_and_exits_0`, `test_cli_distill_mid_write_failure_leaves_no_partial_report` in session-rem test suites; focused reader suite passed 289 tests in round 10. | Checked. |

## Panel results

| Lens | Result | Evidence |
|---|---|---|
| correctness-completeness | No finding | `review-r11-correctness-completeness-early.md`; authoritative payload above |
| testing | No finding | `review-r11-testing-early.md`; authoritative payload above |
| design-simplicity | No finding | `review-r11-design-simplicity-early.md`; cause analysis found no simpler adequate mechanism |
| contract-docs | F1, Low, nonblocking | `review-r11-contract-docs-early.md` |
| risk | No finding | `review-r11-risk-early.md`; security, concurrency, and premortem loaded; no persona descendants |

## Guideline Pack

Opened and applied `agents/skills/doing-code-review/python.md`, shared `python_guidelines.md` and `coding_guidelines.md`, `profile-pet.md`, repository `AGENTS.md`, and `docs/AGENTS.md`. Company guidance did not apply; `docs/maintenance/project-guidelines.md` was absent. The panel applied the relevant quality, implementation, testing, architecture, simplification, documentation, consistency, security, concurrency, premortem, and severity-calibration catalogs. Applied Python hints included #4, #5, #7, #12, #21, and #28 where relevant; applied coding hints included #2, #15, #22, #26, and #28 where relevant. Exact per-lens use is recorded in the five early logs.

## Summary

The full five-lens panel found one valid Low, nonblocking contract wording issue; it is fixed. No blocking findings remain. Mutator failure modes were checked against concrete test evidence. Finding class: unbalanced operative-text growth; the accepted documentation correction grows `agents/skills/session-rem/SKILL.md` by 70 bytes without an equivalent deletion.

Verdict: ready=yes
