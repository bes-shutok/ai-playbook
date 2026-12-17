---
worth: yes
reason: a plan certified with a lean claim of no added harness lines (non-test lines at most zero), then its implementation needed a net +45 lines, and the landing lean-check refused the branch
where: agents/skills/plans/plan-quality-gate.md (readiness of a lean claim), scripts/cause_check.py lean-check (the landing measure)
added: 2026-12-14
seen: 3
level: cause
---
# A lean claim is certified without measuring the minimum change

## Observed versus expected

Observed: a plan with `Resolution: lean` and the claim "harness non-test lines <= 0" passed the readiness oracle. Its test-first implementation added 45 non-test lines to one harness file, for a path comparison and a primary-checkout lookup. The landing lean-check stopped the branch as `needs-operator`.

Expected: before a lean claim's numeric bound is certified, the authoring session probes the smallest implementation and states the measured net growth, or the bound is written from that measurement.

## Why it keeps happening

The lean claim is a prediction written when the plan is authored. The readiness oracle checks the plan's shape, not whether its numbers match a probe. The landing lean-check is the first measurement, and it runs only after the work is done.

## Remedies (for investigate)

- Authoring: before a numeric lean bound is written, probe a minimal diff and record its measured net growth in the plan.
- Readiness: when a plan states a non-test line bound, the oracle checks that the bound has a recorded basis.
- Keep the landing refusal as it is; it caught the gap. The fix belongs upstream.

## Witness

One witness, 2026-12-14, in an exec turn. The operator acknowledgment path of the lean-check was not used.

## Recurrence (2026-12-14)

A plan-authoring session in a Claude-runtime run priced a plan's net growth by dry patch on its first draft ("plus 8 lines"). Three review rounds then reshaped the rule (seven steps became six, new gates, a larger record note). The stated figure stayed on the first draft until the round 2 simplicity reviewer measured the folded text: one long bullet of about 1.5 KB, which the line count hid. The figure was measured, so the readiness oracle passed, but nothing ties the measure to the plan text that later changes. Remedy to add: a measured figure in the Gate delta carries the plan revision it was measured on, and every review fold that changes the priced text re-measures it before the next round. The same session also showed that a line count misleads for long single-line paragraphs; state bytes beside lines.


## Witness (2026-12-18, plan `2026-12-17-done-primary-visibility`)

The plan was certified with `Resolution: lean` and the claim "harness non-test lines <= 0". Its tasks add rules to three skill files, so the claim was not measured before certification. The run stopped at the lean-check question before editing. This is the third ordinal witness on this row, so the recurrence route applies: this row is the owning item for the plans-side readiness of lean claims.
