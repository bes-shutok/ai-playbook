---
asked: 2026-11-30
for: []
answer: "ok, next"
---

# Question: Should the brittle placement checks in the skill test suites be retired as the entry plans, narrowed, or kept?

## Options

1. Retire the brittle placement and source-grep checks as the entry scopes them, keeping the behavioral checks, because those checks fail honest wording edits without testing runtime behavior; cost: six test suites change again now, and a check a hidden consumer needed would have to be rebuilt later.
2. Narrow the retirement to only the checks tied to a witnessed failure in this review cycle; cost: the remaining placement checks keep failing harmless prose edits, so the churn shrinks but does not stop.
3. Keep all the placement checks unchanged; cost: every routine skill wording edit risks failing an unrelated assertion, as the repeated repair commits in this cycle show.

## What happened

On 2026-11-30 the backlog row `docs/history/backlog/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md` recorded that routine skill-text edits keep failing test assertions that pin prose shape rather than behavior. Past plan verification commits added pins that compare exact sentence spans, the neighbors of a paragraph, the position of fenced code blocks, and the source text of scripts. Examples: `367f4d7fc` added `test_work_conserving_continuation_spans_pinned` to `scripts/test_maintenance_d17_continuation_scenarios.py`, and `d3b59403a` added `test_scan_logs_body_holds_no_whole_file_read` to `agents/skills/maintenance/tests/test_friction_audit_quant.py`. The plan-lane entry `docs/history/prompts/plan/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md` plans one lean retirement: delete the redundant source-grep check, drop the paragraph-adjacency, fence-tail, and verbatim sentence-order assertions, and prune prose-echo pins, while keeping the behavioral `tracemalloc` streaming checks and the structural script-contract checks.

## Why it matters

Each routine clarification of skill text can fail an unrelated placement assertion. A session then either rewords healthy text to satisfy the pin or widens the pin, so the suites churn without catching a real defect. Six forced touches on these suites in sixty days are that churn.

## What I tried

The entry's cause pass found the cause: the pin shape (verbatim spans, adjacency, fence placement, source-body grep) was added as formal hardening, and it tests the shape of documents and source rather than runtime behavior. The planned retirement deletes checks and adds no machinery; its net change on non-test harness lines stays at or below zero, and its delete option keeps every behavioral and structural check. I recomputed the recurrence count with the repository tool (`scripts/cause_check.py` with its `seen` command): six rows and plans named the three test files in the last sixty days. Because the surface was touched more than three times in sixty days, the walk's recurrence rule sends this decision to you instead of authoring another fix.

## Examples

Option 1: a wording tweak to a maintenance sentence passes the suite because no assertion compares that sentence byte for byte, while the `tracemalloc` streaming checks still guard the real memory behavior. Option 2: the source-grep check goes, but the next paragraph reflow still fails an adjacency assertion. Option 3: the next prose clarification fails a placement assertion and the suites need another repair commit, the sixth in this cycle.

## Words used

- `docs/history/backlog/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md`: the backlog row that recorded the recurring placement-check churn.
- `docs/history/prompts/plan/2026-11-30-replace-brittle-skill-prose-and-body-grep-pins.md`: the plan-lane entry this question decides.
- `367f4d7fc`: the commit that added the verbatim continuation-span pin.
- `d3b59403a`: the commit that added the source-body grep check.
- `test_work_conserving_continuation_spans_pinned`: the verbatim sentence-span pin inside the continuation-scenarios suite.
- `test_scan_logs_body_holds_no_whole_file_read`: the source-body grep check inside the friction-audit suite.
- `scripts/test_maintenance_d17_continuation_scenarios.py`: a maintenance test suite that pins skill prose shape.
- `agents/skills/maintenance/tests/test_friction_audit_quant.py`: the friction-audit test suite holding the source-body grep check.
- `scripts/cause_check.py`: the repository's recurrence-counting tool.
- `seen`: the tool command that counts rows and plans naming a path in the last 60 days.
- `tracemalloc`: the Python memory-tracking harness the behavioral streaming checks use.
