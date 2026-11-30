---
asked: 2026-11-30
for:
  - docs/history/backlog/2026-11-30-maintenance-strand-live-label-capacity-confusion.md
  - docs/history/prompts/plan/2026-11-30-maintenance-strand-live-label-capacity-confusion.md
answer: "Wait for fleet plan (Recommended)"
---

# Question: Should the misleading fleet status word be renamed as planned, should it wait until the in-flight fleet plan lands, or should it drop?

## Options

1. Wait for the in-flight fleet plan to land, then apply the rename on a fresh base, because the rename touches a survey file that plan is editing right now; cost: the ambiguous word keeps misleading readers for a few more days.
2. Apply the rename now and rebase onto whatever the fleet plan lands; cost: a possible rebase retry on the shared survey file, but readers see the clearer word sooner.
3. Drop the rename and keep the single status word; cost: claim rows without a session id keep reading as live workers, so the capacity confusion can repeat.

## What happened

On 2026-11-30 a maintenance consult mistook five strand rows that carry the `live` verdict with no session id for proof that the three-worker fleet cap was full (`docs/history/prompts/plan/2026-11-30-maintenance-strand-live-label-capacity-confusion.md` carries that consult record, and its origin row is `docs/history/backlog/2026-11-30-maintenance-strand-live-label-capacity-confusion.md`). The runtime script prints that verdict for claim rows it cannot attribute, and the survey reads the word `live` as worker evidence. The entry plans one narrow rename of that verdict to a precise report-only word, with existing test pins updated and no new machinery.

## Why it matters

A reader who trusts the word `live` can stall dispatching work because the fleet looks full when the rows are only retained claims, which is the exact confusion this consult recorded.

## What I tried

The entry's cause pass found the cause: one status label carries two different evidence meanings, so a claim-level summary can stand in for runtime proof. The planned rename fixes that at the source and adds no machinery. The authoring walk recomputed the recurrence count with the repository tool (`scripts/cause_check.py` with its `seen` command): 21 rows and plans named the runtime script in the last 60 days. Because the surface was touched more than three times in 60 days, the walk's recurrence rule sends this decision to you instead of authoring another fix. An unmerged fleet branch (`exec/dispatch-threshold-work-to-wall-t1`) is editing the same survey file right now, which shapes the wait option above.

## Examples

Option 1: the fleet plan lands first, then the rename lands on a fresh base; readers see the new word within days. Option 2: the rename lands first and rebases onto the fleet plan's landing; readers see it sooner, with a rebase retry possible. Option 3: the word stays `live` for claim rows without a session id, and the next consult can repeat the capacity mistake.

## Words used

- `live`: the status word the runtime script prints for strand rows it cannot tie to a running session.
- `docs/history/backlog/2026-11-30-maintenance-strand-live-label-capacity-confusion.md`: the backlog row that recorded the capacity confusion.
- `docs/history/prompts/plan/2026-11-30-maintenance-strand-live-label-capacity-confusion.md`: the plan-lane entry this question decides.
- `exec/dispatch-threshold-work-to-wall-t1`: the unmerged execution branch of the in-flight fleet plan.
- `scripts/cause_check.py`: the repository's recurrence-counting tool.
- `seen`: the tool command that counts rows and plans naming a path in the last 60 days.
