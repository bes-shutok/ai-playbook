---
worth: yes
reason: the plans SKILL.md dispatch prose names a readiness loud-finish gate that no module text uses; the name dangles
plan: none yet (a plans-skill maintenance plan or batch 6 adjacent)
where: agents/skills/plans/SKILL.md
added: 2026-11-28
seen: 39
level: cause
---
# Backlog: fix the dangling loud-finish-gate name in the plans router dispatch

## Problem

`agents/skills/plans/SKILL.md` Plan Quality Gate dispatch entry ends with "It also holds the readiness loud-finish gate." No module text (old or rewritten) names a loud-finish gate. The name dangles. The defect predates this run's rewrites (byte-carried through Task 4).

Addendum 2026-11-28 (review r1): three sibling dispatch claims at the same file dangle the same way. The Phase 0 entry claims "the freeze and lock procedure" (line 59). The Plan Quality Gate entry claims "the round budgets and convergence policy" (line 63). The Plan Lifecycle entry claims "At a coverage-gate refusal, run the template's landing pre-check" (line 65). No module text names any of the three referents (rg-verified 2026-11-28). The same plan that repairs the loud-finish name takes all four.

## Suggested fix

In a plans-skill plan: either name the real mechanism the dispatch means or drop the sentence. The likely referent is the readiness pre-round loud refusal path. Verify the intended referent in the plan-readiness machinery first.
