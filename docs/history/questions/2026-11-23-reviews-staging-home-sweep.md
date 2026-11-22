---
asked: 2026-11-23
for:
  - docs/history/prompts/plan/2026-11-22-reviews-staging-home-unbounded-accumulation.md
  - docs/history/backlog/2026-11-22-reviews-staging-home-unbounded-accumulation.md
  - docs/history/plans/2026-11-23-reviews-staging-home-unbounded-accumulation.md
answer: "Author the cleanup plan (Recommended)."
---
# Question: Should the old review-staging records be swept now with an age bound, or left for a staging-home redesign first?

## Options

1. Sweep now: delete records with no activity past a stated bound plus the two retired-layout residue trees, and write a one-time report of what left. Recommended: the accumulation is witnessed live at 228 MB and 24,658 files, and the sweep removes bytes instead of adding machinery. Risk: it is another point fix on a surface nine recorded work items touched in 60 days.
2. Redesign first: decide a systemic home for review staging (rotation, outside the repo tree, or per-run isolation) before deleting anything. Cost: the 228 MB corpus and its per-run tax stay in place until the redesign lands.
3. Leave it: no sweep and no redesign now. Cost: growth stays unbounded and every run that classifies or copies the corpus keeps paying it.

## What happened

On 2026-11-22 a backlog row priced the staging home at 228 MB and 24,618 files after a closeout run bulk-declared 24,516 of the records foreign and sat through multi-hundred-KB tool-output walls. Re-measured 2026-11-23: 228 MB, 24,658 files, including a double-nested reviews/reviews mirror tree and a quarantined-peer-2026-11-04 tree left by retired layouts. The computed recurrence count on the surface is 9 rows and plans in 60 days. The plan entry for the sweep was declined on that trigger (commit 1f9261b65) and this question stands in its place.

## Why it matters

The staging home only ever accumulates: records land on every run and nothing deletes them, and the directory is gitignored so no gate watches its growth. Every run that transfers or classifies the corpus pays a growing tax, and the two residue trees are pure dead weight.

## What I tried

The standard pre-pick vetting cleared the entry: the origin row stands, the fix deletes bytes rather than adding machinery, and no open plan changes the surface (the adjacent executed plan changed the transfer-in recipe instead, a disjoint leg). The recurrence trigger then fired at 9, and the authoring rule routes a firing recurrence to you instead of authoring another point fix. A recurring scheduled sweep was already rejected in the declined entry for lacking a witnessed recurring incident; the one-time sweep arm and the redesign arm are both open for your call.

## Examples

- Sweep now: before, 24,658 files spanning months; after, only records with recent activity, a report naming what left, and the residue trees gone.
- Redesign first: the corpus stays at 228 MB until the new home lands, then one migration deletes or moves the old records.
- Leave it: the next measurement reads larger than 228 MB and the next bulk-declare takes longer than the witnessed one.

## Words used

- staging home: the gitignored directory under .ai-playbook/reviews/ where review-staging records accumulate.
- age bound: a rule that deletes records with no activity newer than a stated duration; the declined entry proposed using the repository's 7-day stale-claim horizon as the precedent.
- residue trees: the reviews/reviews and quarantined-peer-2026-11-04 directories left behind by retired layouts.
- closeout: a run's end-of-run setup and verification phase.
- transfer-in: the recipe that copies gitignored inputs into a fresh run worktree.
- recurrence count: the number of backlog rows and plans under docs/history that name a surface within 60 days; 3 or more is the repository's recurrence trigger.
- bulk-declared: declared many records foreign in a single pass.
- gitignored: excluded from version control, so no tracked gate can watch the directory's growth.
