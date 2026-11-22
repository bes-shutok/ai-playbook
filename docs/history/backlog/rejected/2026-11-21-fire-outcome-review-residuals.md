# Fire-outcome session-store cross-check: review residuals

Status: rejected (2026-11-22; non-blocking review or certification residual with no witnessed incident; 2026-11-22 triage sweep under the Machinery admission protocol)
Cluster: docs/history/plans/completed/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
Filed: 2026-11-21, execute-plan Phase 3 r2 close (staging records .ai-playbook/reviews/2026-11-21-automation-run-terminal-outcome-contradicts-session-store-code-review-r{1,2}.md)

Non-blocking review residuals deferred from the r1/r2 rounds. All are valid findings; none blocks the plan's Done-when. Owner: next executor picking up this row; trigger: any future edit touching `scripts/maintenance_fire_outcomes.py`'s consult surface or the sibling read-only URI builders.

- `quality#duplication` (r1 F14, r2 F11): the census consult-set predicate (`outcome in TERMINAL_OUTCOMES and dispatch_terminal_class(...) is None`) is spelled in adjacent guards; a one-line shared predicate single-homes it.
- `quality#n-plus-one` (r1 F15, r2 F12): `consult_session_store` reopens the ledger per member for the reuse probe while the census loop already holds the joined rows; pass the joined set in.
- `testing#eqp-query-text-duplication` (r2 F4): the parity cell EXPLAINs a re-typed copy of the consult COUNT SQL; share the query constant so production-side drift is visible.
- `documentation#docstring-parity-overclaim` (r2 F9): test docstring says the cell pins parity "with the live store"; it pins the receipt-recorded shape. One-clause reword.
- `security#reuse-arm-null-run-id` (r2 F8): `sorted(row[0] ...)` in the reuse arm raises on NULL run_id, escaping the census never-raises contract; pre-existing class on main.
- `documentation#stale-primitive-receipt-premise` (r2 F5): `agents/skills/maintenance/zcode-primitive-verification.md` still records the bare ledger-outcome terminal premise the cross-check disproves; add a one-clause caveat.
- `security#sibling-uri-hardening-not-propagated` (r2 F6): `scripts/execute_plan_runtime.py:618,793,854` and `scripts/tool_runtime_stats.py:122` build unencoded `file:%s?mode=ro` URIs (one against the same session-store surface); apply the same `urllib.parse.quote` hardening `maintenance_fire_outcomes.py` now carries.
- `documentation#unwired-config-key` (r1 F17, Medium): the facts `session_store_path` key is defined for the session store but never consumed by the consult resolver; on a store-outside-fallback host the arm goes dormant (report-only). Wire the key (resolver reads facts over the home fallback) and/or extend the SKILL.md config row purpose note.

r3 focused-round additions (2026-11-21, same owner/trigger):
- `documentation#plan-witness-undercovers-table-shape` (r3 contract-docs): the tracked amendment clause records the covering-index facts but not the full probed message-table shape (column types/nullability); the fixture DDL's non-indexed columns cite a witness that under-covers them.
- `documentation#f16-round-misattribution` (r3 contract-docs): test comment says "r2 finding F16"; the none-equality finding is r1-record F16 (r2 re-derived it as F2). Wording-grade citation fix.
- `testing#docstring-inventory-omits-guard-cell` (r3 testing): the module docstring's session-store coverage inventory omits the membership-guard cell.
- `testing#live-guard-scheduler-arm-silent-degradation` (r3 testing): `_primary_checkout()` returning None silently drops the suite's live scheduler-state containment arm in a git-degraded environment; a warning line would keep the thinning visible.
