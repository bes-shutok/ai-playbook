---
driving_force: correctness
where: agents/skills/review-agents/severity-calibration.md
added: 2026-12-07
seen: 1
level: mechanism
plan: docs/history/plans/completed/2026-12-07-review-panel-misses-design-config-readability.md
---
# The Finding budget section's overflow manifest pointer names review-staging, which defines no manifest

## Problem

The Finding budget section of `agents/skills/review-agents/severity-calibration.md` (lines 117-126) says "Additional credible non-blocking candidates use the compact overflow manifest defined by `review-staging`", but `agents/skills/review-staging/SKILL.md` defines no overflow manifest (grep over manifest/overflow/budget returns nothing; the directory holds only SKILL.md and LICENSE.txt). severity-calibration's section is the true definition home; its own pointer dangles. The drift predates the covering plan (it inherited the stale attribution in its Terms block until r1's F5 re-pointed the plan at severity-calibration), and the covering plan's landed Step 4.4 fallback now directs executors at this section, so the dangling pointer sits on a live consumer path.

## Exact location

`agents/skills/review-agents/severity-calibration.md` line 126, last sentence of `## Finding budget`.

## Suggested fix

Reword the pointer to declare the manifest inline (or point at the section that owns it after a cause pass): "Additional credible non-blocking candidates use the compact overflow manifest: the compact list of credible non-blocking findings beyond the worker budget, recorded in the staging doc." One sentence, no new machinery.

## Why not fixed now

Pre-existing drift outside the covering plan's surfaces (severity-calibration.md is not among its four named skill files); filed per its follow-up disposition rule at the archive transition.

## Source reference

Covering plan `docs/history/plans/completed/2026-12-07-review-panel-misses-design-config-readability.md` Terms block and follow-up disposition rule; phase-3 r1 finding F5 (.ai-playbook/reviews/2026-12-07-review-panel-misses-design-config-readability-code-review-r1.md).
