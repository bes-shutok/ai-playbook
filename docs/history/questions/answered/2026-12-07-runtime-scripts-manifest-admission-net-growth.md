---
asked: 2026-12-07
for: []
answer: "1"
---

# Question: The manifest admission line cannot pass the lean check: sanction it, fold the sibling back, or widen the manifest grammar?

## Words used

- lessons_shard.py: the lessons-corpus sibling module under `scripts/` that the corpus family-shard split added.
- scripts/runtime-scripts.list: the deploy manifest listing each script the runtime deployment copies, one path per line.
- scripts/deploy_runtime_helpers.sh: the deploy tool that copies manifest entries to the runtime scripts home and verifies the copies import cleanly.
- lessons_adopt.py: the manual lessons classification tool; it imports lessons_shard directly.
- lessons.py: the lessons CLI hub; its verification probe failed on the same missing module through its dispatch path.
- lean check: the landing gate that fails a lean-declared plan whose diff adds net non-test harness lines; `scripts/` paths count as harness.
- A1: the root-cause ask condition that fires when no lean option fixes the cause because the fix must grow the harness.
- T1: the recurrence trigger, counted by the Seen command over the touched surfaces.
- Resolution: operator: the plan header resolution backed by an answered question file listing the plan.
- docs/history/backlog/2026-12-07-runtime-scripts-manifest-missing-lessons-shard.md: the backlog row this question decides.
- docs/history/plans/2026-12-03-lessons-corpus-family-shard.md: the landed plan that split the lessons corpus into family shards and added lessons_shard.py.
- fold-back: deleting the sibling module and moving its code back into the hub, reversing the shard split.

## Options

Recommended: Option 1, sanction the one-line manifest admission.
Why: the line is the smallest arm that completes an existing mechanism, since the manifest already holds sibling entries alongside entrypoints, the cost is one line on a file with no blocking ceiling, and the family-shard design stays intact.

1. Sanction the +1 and route the fix as Resolution: operator bound to this answer: admit lessons_shard.py as the manifest's next entry, redeploy through scripts/deploy_runtime_helpers.sh, and expect the verification to exit 0. Cost: one line of net harness growth with no byte payment, and another citable precedent for harness-line growth asks.
2. Fold-back: delete the sibling and move its code into the hub so the fix lands net-negative and passes the lean check. Cost: reverses the landed family-shard design that the corpus growth work depends on, and a later re-split pays the cost twice.
3. Widen the manifest grammar to admit a directory or pattern so future siblings ride one line. Cost: new manifest machinery, a grammar change to a landed contract, with this single missed sibling as its only witness; the machinery admission tests are not met.

## What happened

On 2026-12-07 the lessons-corpus family-shard landing (commit 335f9da0d, which landed docs/history/plans/2026-12-03-lessons-corpus-family-shard.md) added scripts/lessons_shard.py without a manifest admission. The next deploy verification returned 3 violations: the closure gap naming lessons_shard.py as an imported sibling that is not admitted, and probe failures on lessons_adopt.py and lessons.py, each with a missing-module import error. Two-command re-derivation on this tip confirms both halves: the manifest holds no lessons_shard line (working-tree grep and the git probe at HEAD are both absent), and scripts/lessons_adopt.py line 42 imports it directly. The row docs/history/backlog/2026-12-07-runtime-scripts-manifest-missing-lessons-shard.md records the defect. Every runtime-side lessons CLI call over the deployed copies fails until the manifest is amended and the helpers are redeployed.

## Why it matters

The runtime-side lessons tooling is how the corpus gates and the adopt workflow run outside a repo checkout, so the broken twins degrade those flows to warn-only evidence. The admission step also re-bites for the next script that joins an admitted entry's import graph unless this decision sets the standing shape.

## What I tried

The cause pass: the family-shard landing added the script and no manifest admission rode it; the manifest machinery verifies that admitted entries import cleanly and names the missing-sibling remedy itself. Seen over the three surfaces reads 7, so T1 fires. The fix must grow the harness: one added line in scripts/runtime-scripts.list, a non-test scripts path that the lean check counts, so no lean option fixes the cause and A1 fires. The standing net-growth default file does not bind this case, because its own definitions limit net growth to machinery additions and a manifest line is not machinery, so the ask is live. The measured lean-check value for the honest lean attempt is net non-test harness lines +1 by construction, the same classifier that refused the sanctioned operative-bullet landing earlier this day.

## Examples

Option 1: the manifest gains one line, the deploy verification exits 0, and the runtime twins of the hub and the adopt tool import cleanly. Option 2: the hub grows back to one file, the lean check passes, and the family-shard index reads over a single-module corpus again. Option 3: future siblings auto-admit, and the next unwanted file in the scripts home ships to the runtime silently.
