---
asked: 2026-12-12
for:
  - docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md
  - docs/history/plans/2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings.md
answer: "Option 1: Narrow the drop outcome"
---

# Question: May a review run still discard a related finding that breaks a loaded project rule or an operator-facing contract?

## Words used

- **Related finding**: a valid review finding about a file, behavior, contract, or record that the current change creates or modifies.
- **Drop**: the triage outcome `not important now`. The finding is recorded in the review record only and no one fixes it.
- **Backlog admission**: the rule in `AGENTS.md` that gives a related finding exactly two outcomes, fix or drop. It records your direction of 2026-11-22.
- **Guideline pack**: the company and project rule documents that a review loads before it judges a change.
- **Operator-facing contract**: a metric, an alert, a flag, a config default, or an operations document that people outside the code rely on.
- **Low**: the lowest finding severity. The severity table calls a missing metric or a document gap Low unless harm is shown.
- `receiving-review`: the skill that decides fix or drop for each review finding.
- `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md`: an open plan that adds warning-only checks of review records in a stack run.
- `not important now`: the recorded reason for a drop.
- `agents/skills/review-agents/severity-calibration.md`: the table that sets the default severity for each finding class.

## Options

Recommended: Option 1, never drop a related finding that cites a loaded rule or an operator-facing contract.
Why: Six such findings were dropped in one stacked run, and external reviewers raised all six again.

1. **Narrow the drop outcome.** Some related findings are never dropped. These are findings that cite a rule of the loaded guideline pack and findings that touch an operator-facing contract. The run fixes them or asks you. A missing metric or a flag default that a loaded rule requires also rates one severity level higher. Other related findings keep both outcomes. Cost: more fixes per run, and Backlog admission changes for this one class.
2. **Raise severity only.** Backlog admission stays as written. A rule-backed missing metric or flag default rates one level higher. Cost: a non-blocking related finding can still be dropped, so the witnessed drops stay possible.
3. **Change nothing.** Cost: the drop path stays the cheapest outcome, and the same findings reach external review again.

## What happened

- In one stacked pull request run, the internal review raised six related points. They were a time-to-live value with no validation, a flag that nothing read, and a flag default that broke a project rule. The other three were a counter that mixed three cases, a missing latency metric, and a logger reset placed before the start.
- Each point was dropped as `not important now`, left to a later task in the stack, or fixed with a documentation line only. External reviewers then raised the same six points and each was fixed in code.
- The record is in `docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md`.
- `agents/skills/receiving-review/SKILL.md` (Backlog admission, line 383) allows the drop for every non-blocking related finding. `agents/skills/review-agents/severity-calibration.md` (line 78) rates missing metrics Low even where a project rule makes metrics mandatory.

## Why it matters

The review already loaded the project rules, so it knew these points broke them. The cheap drop path won each time. Each repeat cost an external review round and a second fix pass. A narrower drop outcome removes the repeat but also overrides part of your 2026-11-22 direction, so it is your call.

## What I tried

The cause pass ran the repeat count for `agents/skills/receiving-review/SKILL.md` and found 16 rows and plans in 60 days, so the recurrence trigger fires. The why table has two branches. Branch one: the drop rule is too wide for rule-backed findings. Evidence: the rule text at `agents/skills/receiving-review/SKILL.md` line 383 never mentions a loaded rule. Branch two: severity is calibrated without the loaded pack, so findings reach the drop path as Low. Evidence: `agents/skills/review-agents/severity-calibration.md` line 78. Both branches stand. Branch two alone does not stop the drop, because a non-blocking finding can be dropped at any severity.

I also checked the open plan `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md`. It checks final review records and per-task records. It does not carry a deferred finding to a later task, so it does not cover this item. A carry-forward note would add a new record format, which that plan's standing constraints forbid, so I left it out of every option.

No option passes the lean test. Option 1 and option 2 each add at least one sentence to harness text. Option 1 also changes a recorded operator direction, which only you can change. The delete option, removing the drop outcome altogether, would also remove the safe way to close a finding that is truly not worth fixing.

## Examples

- Option 1, before: a related finding "the flag default breaks the project rule that new flags default to off" is dropped with `not important now`. After: the run fixes the default or asks you.
- Option 2, before: the same finding is Low and non-blocking, and it is dropped. After: it rates Medium, and it can still be dropped because it is non-blocking.
- Option 3: before and after are the same.
