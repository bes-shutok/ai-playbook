---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-24-lesson-scope-gate-quadratic-runtime.md
  - docs/history/plans/2026-11-30-lesson-scope-gate-quadratic-runtime.md
answer: "Q3 ok"
---

# Question: May the lesson duplicate gate gain a faster mode that adds lines to its checker script?

## Options

1. (Recommended) Approve the incremental mode: the gate gains a documented delta-scoped run keyed on the lesson block a session just added, plus a cheaper prefilter in the pair loop; the cost is added non-test lines in the checker script and its two documentation mentions, and the already-practiced evidence shape becomes the gate's own documented mode.
2. Approve the prefilter only: extend the existing length-ratio prefilter with an identical-heading or shared-word check before any similarity comparison; the cost is smaller growth, but two genuinely similar full blocks still pay the full pair loop on a whole-corpus run.
3. Decline: keep today's behavior; the cost is that every lesson landing keeps improvising the manual delta-scoped evidence path, and the full-corpus audit stays too slow to complete.

## What happened

Backlog row docs/history/backlog/2026-11-24-lesson-scope-gate-quadratic-runtime.md (filed 2026-11-24): the full-corpus run of scripts/check_lesson_scope.py over the project lessons corpus and the company master consumed over 30 CPU-minutes at about 98 percent without completing. The corpora hold roughly 530 and 900 blocks, and the length-ratio prefilter passes enough mid-size blocks to leave tens of thousands of similarity comparisons on multi-thousand-word texts. The same algorithm scoped to the one block a landing added completed in seconds, and that manual scoped run is the evidence the landing used.

## Why it matters

The gate is the duplicate check behind the lesson-writing flow, so every landing that adds a lesson pays it. When the full run cannot complete, sessions fall back to an improvised scoped run that no gate documents, and the whole-corpus audit never actually runs, so cross-corpus duplicates can go unnoticed.

## What I tried

The fix that removes the cost sits at cause level and adds no gate or field, but it adds net non-test lines on harness surfaces: the checker script lives under scripts/, and its two documentation mentions live under agents/. The lean rule allows zero or negative net growth there without an operator answer, and no deleting option exists because the pair loop itself must stay (the comparison is the gate). The trigger census prints seen: 1, so no recurrence trigger fires; the harness-growth ask condition stands on its own. The row's admission note already records why the cross-project incident rule does not apply: the repair documents an evidence shape already practiced, it adds no new gate, field, or duty.

## Examples

Option 1 before: a lesson landing waits on a full-corpus run that never completes, then improvises a scoped run; after: the session runs the gate's documented delta mode in seconds and the suite pins it. Option 2 before and after: the full run still scans every pair, but the cheaper prefilter skips most of them; a truly similar pair still costs the full comparison. Option 3: today's improvisation stays.

## Words used

- lesson duplicate gate: scripts/check_lesson_scope.py, the script that compares lesson blocks across the project corpus and the company master to refuse duplicate lessons.
- delta-scoped run: the same algorithm run over only the block a session just added against the whole master corpus, completing in seconds.
- prefilter: the cheap check that skips a pair before the expensive similarity comparison; today it compares block lengths only.
- similarity comparison: the difflib SequenceMatcher ratio call the pair loop runs on each candidate pair.
- skip-with-report: the bounded-repair posture that lands with a recorded evidence note instead of a completed gate run.
- harness surfaces: paths under agents/ or scripts/ (test files excluded) and AGENTS.md; the lean rule limits net new non-test lines there.
- lean test: the root-cause gate's four conditions that let a fix land without an operator question; one requires zero or negative net non-test line growth on harness surfaces.
- A1: the ask condition that fires when no lean option fixes the cause because the fix must grow the harness.
- seen: 1: the trigger census count for the checker script surface; below the recurrence threshold.
