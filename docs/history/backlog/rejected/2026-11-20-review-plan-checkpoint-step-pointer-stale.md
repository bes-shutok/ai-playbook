---
worth: no
reason: declined 2026-11-23 (stale): review-plan/SKILL.md no longer carries the checkpoint duty pointer (e7abdec40)
where: agents/skills/review-plan/SKILL.md
added: 2026-11-20
---
# Backlog: review-plan's round-close seal pointer names the checkpoint duty at the pre-move step number

- **Skill/step:** `agents/skills/review-plan/SKILL.md` round-close seal duty pointer (names "authoring checkpoint duty, Phase 0 Step 0.2"); the duty now lives at `agents/skills/plans/phase-0-placement.md` Step 0.4 after the branch-choice step insertion (covering plan execution in flight)
- **Dedup probe:** searched open rows for `Step 0.2`, `review-plan` pointer drift, `checkpoint duty`; no existing row owns this pointer

## Observed versus expected

Observed: the diff moved the authoring checkpoint duty from Step 0.2 to its own Step 0.4 and repurposed Step 0.2; `review-plan/SKILL.md:195` still names Step 0.2 for the duty. Expected: the pointer names the current step (Phase 0 Step 0.4).

## Suggested correction

One-line re-aim of the parenthetical to "Phase 0 Step 0.4" in `agents/skills/review-plan/SKILL.md`; tracked landing path alongside the covering plan's landing.
