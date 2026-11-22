Status: rejected (2026-11-22; non-blocking review or certification residual with no witnessed incident; 2026-11-22 triage sweep under the Machinery admission protocol)
Priority: normal
Class: fix-class
Origin class: session witness (r2 certification round of plan docs/history/plans/2026-11-20-release-intermediate-tree-excluded-path-audit.md; non-blocking residuals, durable copy per the certification-residual routing)

## Certification residuals F7-F10 of the excluded-path audit plan

The r2 certification round staged four non-blocking findings (full records in the gitignored
staging series `.ai-playbook/reviews/2026-11-20-plan-review-release-intermediate-tree-excluded-path-audit-p0dbf00ac-r2.md`);
this row is their durable copy.

- F7 (Medium): the Evaluation Criteria "regression safety" quality bullet still reads "the
  machinery inventory suite stay green" while the scoped Done-when and Task 4 run item expect
  the suite's three pre-existing unrelated red rows to stand; align the bullet's wording at the
  plan's next natural edit.
- F8 (Low): the Validation Commands' `--first-parent` needle lacks the self-match immunity
  escape its sibling greps carry (the plan's own tracked bytes quote the probe value); bracket
  or otherwise escape one literal at the next natural edit.
- F9 (Low): the Done-when "structural pins hold" enumeration lags the folded edit set (missing
  the Step 2 mirror and the checker-entry paths registration); refresh at the next natural edit.
- F10 (Low): the Task 1 fixture pins the root `.ai-playbook/` positive match but not a root-level
  component-boundary non-match (the checker selftest's arm shape); add when the suite is next touched.

Execution may fold these at its own review boundary; none blocks certification (r2 ready=yes
zero blocking, seal .ai-playbook/review-certs/release-intermediate-tree-excluded-path-audit.md).
