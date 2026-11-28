---
worth: yes
reason: ten See-also lines cite lesson numbers with no corpus heading; the grep-numbered-anchor recall path the corpus depends on silently loses those entries, and the plan validation loop's path-adjacent regex never sees them
where: docs/maintenance/development_lessons.md
added: 2026-11-29
seen: 1
level: mechanism
---
# Backlog: ten dangling See-also lesson-number citations in the lessons corpus

## Observed versus expected

- **Skill/step:** any consumer resolving `development_lessons.md #N`-style or See-also lesson references (recall, verification, the plan validation citation loop)

**Observed:** the corpus carries ten See-also references to lesson numbers with no matching `## N.` heading: #4, #5, #2581, #2685, #2925, #3793, #4151, #4913, #5007, #5519. All ten predate the 2026-11-29 read-ceiling run (identical set at the run's base) and were left untouched by it. The repository's plan-validation citation loop only checks path-adjacent references, so no gate reports this class; the run's r1 review caught it in a full-corpus loop. Following any of the ten pointers lands on nothing.

**Expected:** every See-also lesson-number reference resolves to a real heading (a live lesson, a tombstone, or a re-point to the successor), or the reference is removed with the reason recorded; repair candidates are re-pointing to the renumbered/successor lesson, or folding the line if the target content was superseded without a tombstone.

## Mechanism

Lesson renumbering and supersession events edited headings without sweeping the See-also lines that cite the old numbers. The numbered-anchor recall path (grep `## N.`) is the corpus's primary discovery mechanism, so each dangler is a silent recall hole.

## Suggested fix

One bounded sweep: resolve each of the ten numbers against the corpus's history (git log -S on the heading) to find its successor or tombstone, re-point or remove each See-also citation accordingly, and record the per-number disposition in the commit message. No new gate (the machinery-admission bar is unmet; the catch frequency is one sweep).
