## pre-review-sweep-omits-pre-round-probe

Added: 2026-12-05

Terms: Pre-round structural probe = `python3 scripts/plan_readiness.py --pre-round <plan>`, the review-record-independent structural readiness set. Pre-review text-policy sweep = the plan-quality-gate boundary that orders the text gates before round one.

Work-type verdict: plan-worthy. A trigger of the root-cause skill fired for the plans surface (T1, Seen 10 today). A fired trigger never routes an exec-lane entry. The fix orders one existing script at one existing skill boundary, an operative skill-text change. The verdict rests on those two named instruments.

Origins: docs/history/backlog/2026-12-05-pre-review-sweep-omits-pre-round-probe.md

Roster: single origin. The Stage 0 sweep found 19 open rows and grouped no sibling on the sweep-ordering defect class. The nearest same-file rows own different defect classes (a move-audit probe, a growth-gate re-run).

Cause check: Expected: an authoring run catches mechanical plan-shape defects before the first review round. Observed: a `Cause evidence:` header with prose tokens survived r1 and r2. The full oracle refused certification with `needs-operator:` after the review loop closed. The repair was a mechanical format commit. History: seen: 10 for the plans surface. Lesson 386 (family-a.md) witnessed the same economics on 2026-11-03: the gate churned r5 through r11 one failure at a time. Earlier fixes: lesson 386 directs the probe at the sweep and at every fold batch. The sweep module mentions `--pre-round` only as an optional "may run", so sessions following the module text skip it. Why table: (1) the sweep orders the text-policy gates only. Observed in agents/skills/plans/plan-quality-gate.md, the sweep section. (2) The probe is named in the readiness section with permissive wording. Observed in the same file. (3) The corpus rule and the module composition live in different homes. Observed in docs/maintenance/lessons/family-a.md lesson 386. (4) No boundary order ties the probe to the sweep's exit-code gating. Inferred from the two reads. Level: cause. Self-made: yes, the corpus rule predates the witnessed bites. Delete option: none. The probe exists and the sweep already gates its launch on exit codes, so ordering it removes a coverage gap without adding machinery. Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Lean claim: no machinery. The sweep composes an existing script at its existing boundary. Harness non-test lines <= 0: every added line is paid by tightening in the same file.

Cause evidence: docs/history/backlog/2026-12-05-pre-review-sweep-omits-pre-round-probe.md, docs/maintenance/lessons/family-a.md:716, 84b29bb66

Prompt: Author a plan from this entry. The plan makes one change in the plans skill's pre-review text-policy sweep: the sweep orders the pre-round structural probe beside the em-dash and hygiene gates. The first round launch gates on the probe's exit code. The fold boundary re-runs the probe per lesson 386's rule (b). The plan reads lesson 386 as the rule's home and does not restate it. The plan pays every added skill-text line per the byte-budget gate with tightening in the same file. The sweep's own composition line ("this step composes existing scripts at an earlier boundary; it adds no new gate") stays the admission record. The plan adds no gate, validator, or refusal class.

Rejected alternatives:
- Rely on lesson 386's corpus guidance alone: the permissive module wording lost twice (2026-11-03 and 2026-12-05); the sweep is the boundary sessions actually follow. Evidence: docs/maintenance/lessons/family-a.md
- Order the full readiness oracle pre-round instead of the probe. The full gate short-circuits on the review-record check before the structural set, the exact masking lesson 386 records. The probe runs that set review-record-independently. Evidence: scripts/plan_readiness.py
- Enforce the probe with a hook or a new validator: machinery with no witnessed incident outside this repository; the composition arm needs none. Evidence: AGENTS.md
