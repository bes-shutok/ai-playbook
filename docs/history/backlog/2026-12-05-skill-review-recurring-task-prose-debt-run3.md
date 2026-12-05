---
worth: yes
reason: weekly-skill-review run 3 semantic pass found four prose-shape defects in the recurring-task bodies (a duplicated cost-question rule, a 150-word sentence chain, a twice-enumerated store schema, and a triply-negated filing-rule sentence)
where: docs/maintenance/recurring-tasks/
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: recurring-task prose debt (run 3)

## Observed versus expected

- **Skill/step:** `docs/maintenance/recurring-tasks/friction-audit.md`, `weekly-measurement-rider.md`, `memory-index-audit.md`

**Observed:** (a) the cost-question rule (per-landing cost questions answer from `landing-costs.jsonl`, never store-wide mining) is stated in both `friction-audit.md:16` and `weekly-measurement-rider.md:13`; single-home it in friction-audit.md, which also owns the monthly review, and reduce the rider's copy to a one-line named pointer. (b) `friction-audit.md:16` packs the monthly machinery review contract into one roughly 150-word sentence chain carrying two telemetry inputs, two sunset predicates, and a prune duty; split it into a bulleted monthly-review block, one duty per line. (c) the ZCode store's `session`/`message` tables are enumerated twice in one file (the audit Data map at line 23 versus the transcript-census paragraph at line 31); merge into one schema block and let the census paragraph list only its deltas (`parent_id`, `task_type`, `part`). (d) `memory-index-audit.md:43`'s filing-rule final sentence stacks three prohibitions behind a doubly-scoped negation ("outside an operator-approved consolidation run where the marker's durable signal is captured..., never delete...") that resists parsing; split it into separate positively-scoped rule bullets.

**Expected:** each body states each rule once in parseable prose; pointers replace restatements; the globish rule (39.2) is the bar.

**Witnessed cost:** an unattended run following the 150-word chain or the negated sentence can mis-order the duties; the duplicated schema block drifts when the store schema changes.

## Root area

Task-body prose: the bodies accreted duties across registry migrations; no single-homing pass has run over them since.
