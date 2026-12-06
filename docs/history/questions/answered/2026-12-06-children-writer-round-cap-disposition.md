---
asked: 2026-12-06
for:
  - docs/history/plans/2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md
answer: ""
---

# Question: how should the children-writer-shape-drift review loop close after round 4 ended ready=no at the round cap?

## Words used

- **Review round**: one review panel pass over the plan. The round records sit in `.ai-playbook/reviews/` (r1-r4).
- **Full-panel round budget**: the review-loop budget policy (operator directive D-8): 3 full rounds for a plan that declares a 3-to-4-hour execution budget. This plan declares `Execution budget: 3h total, largest task 1h`.
- **Delta round**: a focused re-review of only the fold diff. Delta rounds do not consume the full-panel budget (D-8).
- **Fold**: a plan edit that applies an accepted review finding.
- **Recertification**: `scripts/plan_readiness.py` over the plan's current bytes; it passes only when the newest review record says `ready=yes`.
- **Strict verifier**: `scripts/scheduler_state_verify.py`; unchanged, strict, and read-only.
- **Allowlist**: the plan's six approved child-entry identity digests with their exact missing-key shapes.
- **Retention (keep-20 trim)**: the state write that keeps only the newest 20 `children[]` entries and drops the oldest.
- **Out-of-scope malformed row**: a `children[]` entry missing required keys that matches no allowlisted digest.

## Situation

- The plan is landed on main. Task 1 (writer pointers) is executed. Task 2 (the bounded state repair) is parked by the plan's own no-write preflight.
- Round 4 ended `ready=no` with three Medium blocking findings, each carrying a recorded fix. The full-panel budget was 3 rounds; r4 breached it by one, so the round-cap operator gate owns the disposition.
- The plan's committed `## Residual findings` section records the route: the findings remain for operator disposition.
- Today the six approved digests have all aged out of the state file through retention, so the approved repair scope is empty. The strict verifier still reports out-of-scope malformed rows (5 at the 14:14Z preflight; counts re-derive at execution time). Under the plan's own follow-up disposition, Task 2 holds with a sanitized report and the plan stays open until retention leaves no malformed out-of-scope row.

## Options

Recommended: Option 1. The three findings already carry precise fixes in the r4 record; folding them closes the review loop without a new full panel, and the folded contract matches the state the repair will actually meet.

1. Continue: fold the three r4 fixes into the plan (scope the repair-permission validation to the Scheduler-turn writer class; treat an absent fingerprint as already resolved and repair only still-present exact matches; hold on any verifier finding beyond the expected allowlisted missing keys), re-verify the fold diff with one focused delta round, land the folds, recert, and resume the lane decision. Task 2 then runs its preflight at execution time and holds on any out-of-scope row per the folded contract until retention clears them.
2. Extend: authorize one more full-panel review round over the plan's current bytes before any fold.
3. Park: make no fold. The plan stays open with the r4 findings for a later operator-directed revival, and the execution lane treats it as held.
