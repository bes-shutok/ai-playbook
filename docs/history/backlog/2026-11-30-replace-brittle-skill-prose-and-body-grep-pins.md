---
worth: yes
reason: medium urgency; surface seen count 5 (T1 recurrence) from brittle skill-prose placement pins and redundant body-grep tests
where: scripts/test_maintenance_d17_continuation_scenarios.py
added: 2026-11-30
seen: 5
level: cause
---
# Backlog: replace brittle skill-prose placement pins and redundant body-grep tests

## Urgency

Medium (priority 2 of the pin-pruning queue in this repository): reduces recurring test churn whenever skill prose is clarified or refactored, without dropping any behavioral or memory-bound safety check.

## Observed versus expected

Observed: skill test suites carry formal-hardening meta-pins that couple tests to exact prose layout, paragraph adjacency, markdown fence placement, and source-body regexes rather than observable behavior:

- `scripts/test_maintenance_d17_continuation_scenarios.py` (lines 507-594): pins exact verbatim substrings, exact `SITES` sets, zero non-blank lines between two prose paragraphs, and exact tail placement inside a markdown fence (`test_work_conserving_continuation_spans_pinned`, `test_strand_liveness_consult_spans_pinned`).
- `scripts/test_maintenance_fire_outcomes.py` (lines 1329, 2894), `scripts/test_review_contract_impact_closure.py` (lines 75-87), `scripts/test_review_agent_doors.py` (line 246), `scripts/test_check_adhoc_panel_receipts.py` (line 104): verbatim skill-prose span pins.
- `agents/skills/maintenance/tests/test_friction_audit_quant.py` (lines 435-448): `test_scan_logs_body_holds_no_whole_file_read` regex-scrapes `friction_audit_quant.py` source text for `read_text(` / `splitlines(`, duplicating the behavioral `tracemalloc` streaming pin directly above it (lines 388-416).

Expected: delete the redundant source-body regex grep in `test_friction_audit_quant.py` (keeping the behavioral `tracemalloc` streaming pins) and loosen or retire paragraph-adjacency, fence-placement, and brittle verbatim-prose pins in favor of contract/behavioral checks on the actual scripts.

## Why it keeps happening

why chain: skill-prose edits historically added verbatim substring and placement assertions to prove a doc sentence landed, creating gates-on-gates (`formal-hardening`) that break on harmless clarity edits and generate follow-up churn (`seen: 5` on `test_maintenance_d17_continuation_scenarios.py`).

## Evidence

- Source: 2026-11-30 cross-repo pins audit; `cause_check.py seen --repo .` = 5 across `scripts/test_maintenance_d17_continuation_scenarios.py`, `scripts/test_maintenance_fire_outcomes.py`, and `agents/skills/maintenance/tests/test_friction_audit_quant.py`.
- Capture hygiene: scan not applicable (private owning repository).
