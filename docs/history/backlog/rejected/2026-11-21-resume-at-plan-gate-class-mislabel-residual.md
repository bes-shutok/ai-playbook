---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Wording nit in an archived plan's constraint; no incident
where: scripts/skill_text_budget.py
added: 2026-11-21
---
# Backlog: the certified resume-at plan's byte-budget clause mislabels the advisory ratchet cap as a blocking ceiling


## Observed versus expected

The certified plan's Standing constraints carry: "inside its 16566 blocking ceiling cap". The gate's source (scripts/skill_text_budget.py) names exactly one blocking class: the 100000-byte single-read ceiling. The 16566 figure is quota-policy.md's per-file ratchet cap (scripts/skill_text_budget_caps.json): crossing it prints `BREACH (advisory)` and the exit stays 0. Expected: the clause names 16566 as the advisory per-file ratchet cap in one clause and the 100000 single-read ceiling as the blocking class in the next, per the r2 finding's Comment reword.

## Suggested direction

Amend the certified plan's Standing constraints byte-clause to the two-clause form (the r2 finding's Comment carries the exact reword); an already-archived plan edit goes through the document registry's audit rules for completed-history corrections rather than an in-place rewrite.

## Dedup probe

No open row owns this surface (2026-11-21): the budget-gate mechanics rows own the gate's caps, not this plan's prose; the residual is the only witness of the mislabel.
