---
worth: yes
reason: an execution run's validation block expected a threshold checker to exit 0 on a corpus file whose baseline already exits 1; three review workers had to adjudicate the delta reading, and no plans-surface guidance pins the expectation form for baseline-failing files
where: agents/skills/plans/plan-format.md (validation-commands drafting guidance)
added: 2026-12-06
seen: 1
level: cause
plan: docs/history/plans/2026-12-06-plans-validation-threshold-baseline-expectation.md
---

Observed versus expected: an execution plan's validation block pinned a bare exit-0 for a threshold checker run against a lessons-corpus file. The checker fails a path holding any sentence over the word limit, and the corpus carries dozens, so the file's whole-file baseline already exits 1. The expectation was unsatisfiable as written. The run adjudicated a delta reading (net-new sentences within the limit, zero added) and documented the finding. Three review workers independently re-adjudicated the same gap.

Evidence: the checker's exit semantics fail the path on any over-limit sentence (scripts/check_sentence_length.py). The corpus file's baseline exit 1 was reproduced on the base commit. The executed delta was clean under the net-new reading. The block failure-class count went 4 to 2; both survivors are byte-identical retained witnesses.

Why it keeps happening: authored plans copy the exit-0 validation form mechanically. The authoring-side readiness gate validates command shape, not whether the named file's baseline can satisfy the expectation.

Suggested fix: one guidance clause in the plans validation-commands drafting guidance. A threshold-checker command against a file whose baseline already fails the threshold pins the delta expectation. The delta form is net-new violations within the limit and zero added, never a bare exit-0.
