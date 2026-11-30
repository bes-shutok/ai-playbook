## duties-core-carveout-locator-retarget
Added: 2026-12-02

Work-type verdict: Plan-worthy because root-cause trigger T1 fired (Seen 3 on agents/skills/maintenance/duties-core.md); per investigate Stage 4, a fired trigger never produces an exec-lane entry and routes instead to the plan lane with a lean resolution.

Origins: docs/history/backlog/2026-12-02-duties-core-carveout-locator-stale.md

Cause check: Symptom, FIRST ACTION's one-recorded-mutation carve-out locator points the child at agents/skills/maintenance/zcode.md for the Dispatch discipline and loop stand-down rule, and that file no longer carries the bullet (moved during the maintenance skill split to agents/skills/maintenance/zcode-dispatch-ladder.md). Mechanism, the split updated the router dispatch table while leaving inline path locators inside duties-core.md pointing at the pre-split file. Cause, module extraction did not sweep inline duty locators. Seen 3 over agents/skills/maintenance/duties-core.md in 60 days (scripts/cause_check.py seen, excluding the origin row; T1 yes, T2 no, T3 no, T4 no). Level: cause. Self-made: yes, this repository's own skill corpus. Re-derivation: the stale locator matches once in duties-core.md and the rule heading is absent from zcode.md, confirmed by working-tree grep and tip-commit git grep (2026-12-02). Delete option: deleting the locator strips the carve-out pointer the child's loop-guard path depends on; retargeting fixes the address with zero line growth. Resolution: lean. Cause evidence: agents/skills/maintenance/duties-core.md:5. Lean claim: no machinery; harness non-test lines <= 0.

Prompt: Author a lean single-task plan per the plans skill (Fix level: cause, Triggers: T1 yes, T2 no, T3 no, T4 no, Resolution: lean): in agents/skills/maintenance/duties-core.md line 5, retarget the one-recorded-mutation carve-out locator from agents/skills/maintenance/zcode.md to agents/skills/maintenance/zcode-dispatch-ladder.md (matching the bullet's live home), keeping surrounding text and line count unchanged; validate with scripts/skill_text_budget.py --check, em-dash, hygiene, and a grep check proving zero zcode.md carve-out locators remain in duties-core.md. Never reword the rule body or touch unrelated files.

Rejected alternatives:
- Leave the locator and rely on the router hop. A child following the pointer lands on zcode.md's dispatch table one hop late, and the witnessed panel confirmed the mismatch without finding the rule there (agents/skills/maintenance/zcode.md).
- Reword the rule body while retargeting. The rule's bytes are pinned by execution-run replay scenarios that read this surface; an in-run reword strands pins for zero fix value per lesson 560 (docs/maintenance/development_lessons.md).
