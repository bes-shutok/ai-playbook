---
worth: yes
reason: rule 29 blocks round 1 on any pinned-command exit 1, so a read-only reporter failing on pre-existing bytes outside the task's edited spans either stalls the lane at execution or tempts an unrecorded outcome
where: agents/skills/plans/validation-authoring-rules.md (rule 29)
added: 2026-12-03
seen: 1
level: cause
plan: docs/history/plans/2026-12-03-rule29-pinned-reporter-disposition-arm.md
---

# Backlog: rule 29 lacks a disposition arm for pinned read-only reporters failing on pre-existing bytes

## Observed versus expected

Observed: a plan-authoring run pinned five commands in the plan's Validation Commands block. The authoring-time sweep ran and recorded the four mechanical gates but never ran the fifth, `python3 scripts/check_sentence_length.py <file>`, a read-only reporter. That command exits 1 on the branch-point bytes: three pre-existing over-25-word sentences in the target skill file, outside the paragraph the task edits, unchanged by the edit. The plan's upstream mandate line said "pass on the edited file", so the unrecorded contradiction surfaced as an r1 High blocking finding (a non-discriminating witness plus gate lines the edit cannot satisfy) instead of an authoring-time disposition line. The review record is the 2026-12-03 r1 record for the sentence-length-gate plan.

Expected: the rule's own text runs every pinned command and records each outcome, then states "Findings (exit 1, `OUTCOME: fail`) block round 1" with no exception by gate class. The em-dash rule family beside it carries exactly the missing arm: when committed bytes carry known pre-existing violations in frozen spans, the gate selects a span-scoped scan mode instead of treating the whole-file exit as an indictment of the edit. Rule 29 needs the parallel arm for read-only reporters: when a pinned reporter exits 1 on pre-existing findings outside the task's edited spans, the author records the outcome plus disposition in the Validation preamble (the branch-point exit 1 as baseline, the post-edit expectation, and the reconciliation against any upstream gate line that demands a pass), or extends the task so the whole-file gate genuinely passes. What never happens again is the observed shape: a pinned command whose outcome was neither run nor recorded while other language in the plan's orbit demanded a pass.

## Why it keeps happening

The blocking clause is written for the mechanical gates, where an exit 1 always indicts the plan's own bytes or its invocation. Read-only reporters pinned as witnesses fail on pre-existing repository state, so each authoring run that pins one re-learns the disposition shape at review time, one wasted blocking round per occurrence, instead of at authoring time where the rule lives.

## Suspected root area

`agents/skills/plans/validation-authoring-rules.md` rule 29: add the pre-existing out-of-span disposition arm for the read-only-reporter class, or split the run-and-record duty from the blocking clause by gate class so the blocking clause no longer reads as universal across every pinned command.
