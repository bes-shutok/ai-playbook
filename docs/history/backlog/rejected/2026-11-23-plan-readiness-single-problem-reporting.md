---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Multi-problem output for own readiness gate adds enumeration to harness script; no other-project witness
where: scripts/plan_readiness.py
added: 2026-11-23
---
# Backlog: the plan readiness gate reports one failing gate per invocation, so certification discovers its blockers one round apart

- **Surface:** the plan readiness checker (`scripts/plan_readiness.py`), the certification loop's readiness invocation.
- **Skill/step:** review-plan and execute-plan certification rounds that call readiness before claiming ready.

## Observed versus expected

**Observed:** the checker computes a single problem and exits, so a plan failing several readiness conditions costs one certification round per condition; the 24h window shows a plan reaching readiness at round 4 with earlier rounds spent discovering each next gate, and the plan's own review record series runs six rounds on disk.

**Expected:** the checker reports every failing condition in one pass (a bounded enumeration of the same checks it already runs), so a failing plan's first readiness call names all its blockers; certification rounds then shrink to fix-and-recheck instead of discover-and-recheck. Output-shape change to a guard-bearing script: any strictness change goes through the machinery admission protocol; the reporting arm itself is warning-scope (same failures, more of them per call).

## Reproduction evidence (trimmed)

- The checker's flow on disk: one `check()` returning a single problem string, printed and exit 1 on the first failure (verified at filing).
- Window witness: an authoring run's readiness invocation passed at round 4 after earlier rounds; the plan's review record series runs six rounds on disk (r1 through r6 in the reviews home).

## Environment context

Repo script; no environment-specific values involved.

## Why not fixed now

Guard-bearing script change with a certification-loop design choice (batch-report shape versus keep one-at-a-time); beyond a harvest run's authority.
