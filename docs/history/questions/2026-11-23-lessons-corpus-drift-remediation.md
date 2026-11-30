---
asked: 2026-11-23
for:
  - docs/history/backlog/2026-11-23-landing-mechanics-corpus-drift.md
  - docs/history/plans/2026-11-30-landing-mechanics-corpus-drift.md
answer: "Row fixes now, redesign later (Recommended): amend the nine rows now."
---
# Question: Should the nine outdated lesson rows be amended now, or should a corpus-wide drift policy be decided first?

## Options

1. Amend now: fix the nine rows so every flag and subcommand they name exists at the current script tip, reframing the stale spans as history. Recommended: the drift is witnessed live, with one documented invocation failing outright today. Risk: it is another point amendment to a corpus with 27 recorded work items in 60 days.
2. Policy first: adopt a corpus-wide rule (for example, amend or reframe within the same landing that removes a mechanism), then sweep all drifted rows under it in one pass. Cost: the live failures keep firing until the policy and the sweep both land.
3. Leave stale: treat the drifted rows as history only and change nothing. Cost: readers keep hitting the unknown-argument refusal and improvising around it.

## What happened

On 2026-11-22 commit e7abdec40 reduced scripts/land_squash.sh from 1572 to 111 lines and left the lessons corpus untouched. The current contract is one land command with a test command and no message flag, no land-worktree or probe subcommands, and no landing-claim grammar check. Nine rows (lesson numbers 14, 34, 50, 54, 61, 99, 264, 378, and 500) still teach the removed contract: re-counted 2026-11-23, 44 retired-token references remain. Row 264's documented invocation now fails outright with an unknown-argument refusal, and two same-day landings carried payload-commit subjects as landing claims because the surviving script composes the landing subject from the branch tip commit. The corpus's recurrence count is 27 rows and plans in 60 days; the amendment entry was declined on that trigger (commit db81a8026).

## Why it matters

Every session that consults those rows before landing pays the drift: one rule ends in a usage error today and another directs reading a guard constant that no longer exists on disk. The new subject-composition mechanic is undocumented, so landing claims drift without anyone noticing.

## What I tried

The standard pre-pick vetting cleared the entry: the fix amends rows rather than adding machinery, and no open plan overlaps the corpus. The recurrence trigger then fired at 27, routing the decision here. The declined entry already priced and rejected three arms: restoring the grammar guard or a message flag (machinery re-addition after a deliberate panel-passed removal), deleting the drifted rows wholesale (several rows carry surviving cores and witnessed history the corpus keeps deliberately), and a mechanical drift-detector script (new machinery with no witnessed recurring catch). Row-by-row amendment and a corpus-wide policy are the arms left for your call.

## Examples

- Amend now: each of the nine rows names only flags that exist at the current script tip or reads as dated history; the surviving practice of authoring the tip commit with the intended landing subject gets written down once.
- Policy first: the corpus gains a standing rule binding amendments to the landing that removes a mechanism, and all nine rows are swept in the same pass.
- Leave stale: the next reader of row 264 hits the same usage error and improvises.

## Words used

- lessons corpus: the maintenance lessons file at docs/maintenance/development_lessons.md.
- drifted rows: corpus rows whose operative text teaches mechanics a landed change removed.
- landing claim: the subject line a landing commit carries as its record of what landed.
- branch tip commit: the last commit on a landed task branch; the current script composes the landing subject from it.
- payload-commit subject: a tip subject describing a work commit rather than the landing itself.
- grammar check: the removed duty that validated landing-claim subjects against a required form.
- script tip: the current checked-in state of scripts/land_squash.sh.
- recurrence count: the number of backlog rows and plans under docs/history that name a surface within 60 days; 3 or more is the repository's recurrence trigger.
- Pruned for-list members on 2026-11-24 (plan task 3): docs/history/prompts/plan/2026-11-23-landing-mechanics-corpus-drift.md.
