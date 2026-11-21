# Backlog: interactive operator-directed ad-hoc changes have no focused-review-panel mandate

- **Filed:** 2026-11-21, operator direction in the memory-guard review-panel session ("We should never do ad-hoc changes without focused review panel. Create backlog and investigate it.")
- **Status:** covered (docs/history/plans/completed/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md)
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class (process-machinery text; plan-shaped by the ad-hoc eligibility test — multi-surface governance text, a blocking-ceremony addition, open design choices)
- **Origin class:** witnessed defect (operator challenge 2026-11-21: "did you run a focused review panel for the changes at least?" — the challenged landing had gates but no panel; the post-hoc panel then found two blocking defects)
- **Skill/step:** the exec lane's Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) mandates the doing-code-review panel plus the fail-closed `Ad-hoc-panel-pass` receipt for its own ad-hoc path; the interactive operator-directed ad-hoc path (a same-session landing ordered by the operator, no EXEC-PROMPTS entry, no arm flow) has no codified home and inherits no panel duty
- **Cluster:** none — single origin (the witnessed incident row is evidence, not a same-class sibling: docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md)

## Observed versus expected

Observed: the 2026-11-21 memory-guard landing (commit 24e89c826: `scripts/py_guard.sh`, its 8-pin suite, AGENTS.md mandate wiring) ran its gates (suite, byte-budget, hygiene, a dogfooded inventory) but no review panel — the interactive operator-directed path has no duty that would have required one. The operator challenged after the fact; the dispatched 3-lens read-only panel (mechanics / digest-fidelity / risk-wiring) returned BLOCKING 1+0+1, SHOULD-FIX 4+2+2, LOW 4+4+5, and both blocking findings were real defects in the landed bytes: (1) no signal trap — a killed wrapper left the fresh process group running with no memory ceiling at all, strictly worse than pre-guard; (2) `mise run test:required` — the mandate's own flagship command — ran the whole inventory outside the guard. Both fixed in remediation commit edb98cfb6; the panel outcome is recorded in the incident row's Disposition section.

Expected: no interactive operator-directed ad-hoc change to machinery or operative text claims done without a focused review panel over the full change delta, with blocking findings folded first — the same duty the exec lane's ad-hoc path already carries, extended to the interactive path.

## Suggested direction

One AGENTS.md bullet (extending the Machinery admission protocol section or the ad-hoc sentence in Commit & Pull Request Guidelines) mandating the focused panel for interactive operator-directed ad-hoc changes to machinery or operative text before the work claims done, by reference to the Ad-hoc backlog arm's panel semantics (the doing-code-review panel of record, blocking findings folded before the claim, the `Ad-hoc-panel-pass` receipt shape where the path lands commits) — never restating the arm's duties (skill-text anti-growth: land the rule, cite the incident). Scope the mandate by blast radius in the plan (machinery and operative text; a trivial docs fix stays outside). Any checker or enforcement arm beyond the text mandate routes through the machinery admission fields.

## Machinery admission

- Concrete incident: this row (the 2026-11-21 challenge; the post-hoc panel's two blocking findings, both real, both fixed post-landing in edb98cfb6).
- Expected catch frequency: every interactive machinery/operative-text ad-hoc landing — rare but load-bearing; the single witnessed instance caught two blockings.
- False-positive cost: a panel round on a small change — bounded by the scope arm (machinery/operative text only) and by the arm's existing panel mechanics.
- Sunset/review date: 2027-02-21, aligned with the memory-guard machinery review.

## Dedup probe

Searched open rows and PLAN-PROMPTS entries for panel, ad-hoc landing, review mandate: the archive-ceremony receipt-carrying gap entry (`## archive-ceremony-receipt-carrying-gap-at-adhoc-landings`) owns receipt carrying at ad-hoc landings, not the panel mandate; the closeout-migrate guard rows own different surfaces. No open row owns the interactive ad-hoc panel gap.
