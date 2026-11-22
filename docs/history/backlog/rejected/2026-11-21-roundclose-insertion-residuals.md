# Round-close insertion residuals (review-plan nonconvergence plan r1)

Status: rejected (2026-11-22; non-blocking review or certification residual with no witnessed incident; 2026-11-22 triage sweep under the Machinery admission protocol)

- Filed: 2026-11-21 (execution run of docs/history/plans/2026-11-20-review-plan-nonconvergence-self-heal-at-round-close.md, Phase 3 r1)
- Driving force: code-quality (review-loop correctness); each item below is a verified residual from staging record `.ai-playbook/reviews/2026-11-21-review-plan-nonconvergence-self-heal-at-round-close-code-review-r1.md` (findings F3-F8), deferred because every fix rewrites a plan-pinned span (inadmissible in-run under the digest bind).

## Residuals

1. `quality#ratio-arm-class-source-undefined` (F3, Medium): the fold-defect/wording ratio arm's parenthetical sources it from findings rows' pattern fields, which cannot encode root-cause classes; source the arm from the round's written convergence classification counters (`fold_defect`, `wording`) when present and define its fallback. Anchor: `agents/skills/review-plan/SKILL.md` Reconciliation gate per-arm evidence parenthetical.
2. `quality#convergence-member-set-schema-undefined` (F4, Low): the recorded member set defines values only (no key names, no fewer-than-two-comparable-rounds shape); rule 13's recording sentence shares the looseness. Anchor: gate paragraph and `agents/skills/plans/plan-quality-gate.md` rule 13.
3. `testing#unpinned-load-bearing-middle` (F5, Low): member-set values, the operative constraint list, and the fallback-read head have zero battery coverage; add exactly-once count gates. Anchor: the plan's Validation Commands block, RPS span section.
4. `testing#recorded-red-posture-stale` (F6, Low): the preamble's recorded-red pins note is stale at the execution tree (FINAL STEP pin regreened by main `e51de87dd`; emitted fail is an unbaselined Step 1.2 pin). Refresh or mark superseded at base `6ac6ad0d2`.
5. `consistency#pattern-id-contract-unnamed-owner` (F7, Low): the gate paragraph cites "the sidecar pattern-id contract", a name that exists nowhere; the home is review-staging's "Pattern id format" section. One-phrase amendment.
6. `documentation#pause-arms-forward-reference` (F8, Low): the pause-arms enumeration sentence forward-references the fresh-review pause arm; move the enumeration after its defining sentence. Flow only.
7. `quality#cross-skill-name-paraphrase-only` (r2 finding, Low): the gate trigger paragraph's added blessing sentence cites "review-reconciliation's root-issue normalization", a name that exists nowhere in review-reconciliation; its home is the "Normalize each finding to a root issue" imperative opening "Build the recurrence map". Rephrase to name that step. Anchor: gate trigger paragraph, the sentence beginning "The recurrence arm's evidence".

## Overflow (informational, no row duty)

Tail-survival presence-only pins, new-paragraph shape unpinned, budget-advisory-row drift: recorded in the staging record's overflow manifest for any future plan copying the block shape.

## Landing

Fixes ride one follow-up plan amending the two touched skill texts, the executed plan's own preamble (residual 4), and the pinning validation block; owner: next plans-family authoring slot selecting by urgency.
