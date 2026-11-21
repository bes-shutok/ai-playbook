# Backlog: the certified resume-at plan's byte-budget clause mislabels the advisory ratchet cap as a blocking ceiling

- **Filed:** 2026-11-21, the authoring closeout of docs/history/plans/2026-11-21-resume-at-arming-escapes-schedule-at-contract.md (r2 certification residual F1, documentation#gate-class-mislabel, non-blocking, Low; recorded in the terminal record's overflow and dispositioned by this row per the certification-residual routing)
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class (one wording correction inside an archived plan's Standing constraints; the operative numbers in the clause are verified correct, only the gate-class label is wrong)
- **Origin class:** fold-defect (the r1 fold batch that wrote the clause introduced the mislabel; r2's blind probe staged it)

## Observed versus expected

The certified plan's Standing constraints carry: "inside its 16566 blocking ceiling cap". The gate's source (scripts/skill_text_budget.py) names exactly one blocking class: the 100000-byte single-read ceiling. The 16566 figure is quota-policy.md's per-file ratchet cap (scripts/skill_text_budget_caps.json): crossing it prints `BREACH (advisory)` and the exit stays 0. Expected: the clause names 16566 as the advisory per-file ratchet cap in one clause and the 100000 single-read ceiling as the blocking class in the next, per the r2 finding's Comment reword.

## Suggested direction

Amend the certified plan's Standing constraints byte-clause to the two-clause form (the r2 finding's Comment carries the exact reword); an already-archived plan edit goes through the document registry's audit rules for completed-history corrections rather than an in-place rewrite.

## Dedup probe

No open row owns this surface (2026-11-21): the budget-gate mechanics rows own the gate's caps, not this plan's prose; the residual is the only witness of the mislabel.
