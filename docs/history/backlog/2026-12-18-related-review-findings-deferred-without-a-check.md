---
worth: yes
reason: a run that reviewed its own change staged six related, valid findings as `deferred` and closed the plan; the rule that forbids this lives in one skill the run never loaded, and nothing checks the record
where: agents/skills/review-staging/SKILL.md (Triage values), agents/skills/doing-code-review/SKILL.md (triage map), agents/skills/maintenance/template-execution.md (exec closeout), agents/skills/receiving-review/SKILL.md (Backlog admission)
added: 2026-12-18
seen: 1
level: cause
---

# Backlog: related review findings can be deferred and archived with no check

## Observed versus expected

Expected: a valid finding that is related to the change is fixed in the same run (Backlog admission in `receiving-review`). It is never `deferred`, and it never becomes a backlog item. Only a not-related finding can be `deferred`. A rule-backed finding that needs a design decision is held for the operator.

Observed on 2026-12-18, plan `2026-12-18-load-aware-required-suite-gate`: the review panel returned 14 findings on the new runner, landing script and tests. One blocking finding was fixed. Six related, valid, non-blocking findings (F4, F5, F7, F11, F12, F14 in the review record) were staged as `Triage: deferred` with a one-line reason such as "follow-up work, not a blocker". The plan was then archived as completed. The operator had to ask why they were not fixed.

## Cause (what the investigation found)

1. The rule has one home. `agents/skills/receiving-review/SKILL.md` (Backlog admission) says a related finding never ends triage as `deferred`. A run that triages its own review through `doing-code-review` and `review-staging` never loads that skill.
2. The two skills such a run does load say the opposite by omission. `review-staging` lists the Triage values `pending`, `fixed`, `dropped`, `deferred` with no qualifier. `doing-code-review` maps its `deferred` outcome to "valid but intentionally deferred".
3. `agents/skills/maintenance/template-execution.md` (the exec closeout) names receiving-review only for non-blocking fix-risk asks. It has no step that reads the record for `deferred` rows and checks each row's relation to the change.
4. No script reads the Triage lines. `scripts/land_squash.sh` checks that an execution note exists for an archive. It does not look at the code review record.
5. The "exit on zero blocking findings" bar (Review-fix cycles exit on zero unresolved blocking findings) is easy to read as "non-blocking findings may wait".

## Options

- Put the related-versus-not-related test into `review-staging` beside the Triage values: `deferred` is valid only for a not-related finding, and the Analysis line names why it is not related.
- Add one exec closeout step: list every `deferred` row of the round's record, and for each one fix it, hold it for ask, or name why it is not related.
- Add a landing check in `scripts/land_squash.sh`, next to the execution-note check: an archive whose review record has a `deferred` row with no `not related:` reason stops the landing.
- Do nothing mechanical and only add the review-staging qualifier (cheapest; leaves the closeout unchecked).

## Done so far (2026-12-18)

- `review-staging` Triage values and the `doing-code-review` triage map now say `deferred` is valid only for a finding that is not related to the reviewed change, and the related outcomes are listed.
- Still open: the exec closeout step and the landing check below.

## Open

- Whether the check is a script (landing) or a skill step (closeout), or both.
- Whether a related finding that is too large for the plan is a new plan, a hold for ask, or still a fix in the same run.
