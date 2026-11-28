---
asked: 2026-11-23
for:
answer: "Row fixes now, redesign later (Recommended): hold the consumption redesign for a later session; the reading-path choice below stays open until then."
---
# Question: How should agents read the oversized lessons corpus now that it no longer fits a single read?

## Options

1. Index first: wire the lessons hub's index subcommand into the learn skill's fresh-read and recall duties so corpus lookups go through the index. Recommended: it reuses landed tooling (scripts/lessons.py) and no indexed-consumption failure has been witnessed yet, only whole-file read failures. Cost: skill operative text grows by the wiring steps.
2. Split by era: divide the corpus into era files behind a numbered index. Cost: it restructures five hundred numbered headings and every reference that cites the corpus file path.
3. Locator recipe only: document a ranged-read recipe in the learn skill and change nothing structural. Cost: the smallest change, but nothing restores whole-file duties for bytes already past the cap.

## What happened

The lessons corpus measured 913,559 bytes on 2026-11-23, past the runtime's whole-file read cap of 256 KB, with two whole-file read refusals witnessed inside one 24-hour window (the two origin rows, filed 2026-11-23). The companion gap: the memory-recall hook that should proactively surface corpus text is not registered in this fleet runtime, so neither the direct read nor the proactive recall path reaches the corpus at need. The corpus's recurrence count is 27 rows and plans in 60 days; the consumption-design entry covering both gaps was declined on that trigger (commit 369753edf).

## Why it matters

Lessons keep landing in a corpus the working runtime cannot surface at need: the read cap makes whole-file duties fail, and the missing recall means even the indexed or ranged paths have no proactive surfacing, so each gap makes the other costlier.

## What I tried

The standard pre-pick vetting cleared the entry: the fix is a consumption design rather than new machinery, and no open plan overlaps the corpus or the learn skill. The recurrence trigger then fired at 27, routing the design decision here. The declined entry rejected deleting the corpus (it is the designated lesson home with five hundred numbered headings), fixing recall alone (the cap keeps degrading whatever the recall injects), and tightening growth gates alone (no growth bound restores whole-file duties for bytes already past the ceiling). The index, era-split, and locator arms below are the open choices, and the recall disposition (a fleet-runtime adapter versus a recorded native-recall designation) rides with whichever arm you pick.

## Examples

- Index first: a lesson lookup asks the hub's index, reads the ranged span it names, and the learn skill's fresh-read duty points there instead of at the whole file.
- Split by era: the corpus becomes several era files; readers open the era the index names and whole-file reads work again per era.
- Locator recipe only: the learn skill gains a documented recipe for reading a numbered span; whole-file reads keep failing past the cap.

## Words used

- lessons corpus: the maintenance lessons file at docs/maintenance/development_lessons.md.
- read cap: the runtime limit (256 KB) above which a whole-file read is refused.
- recall: the proactive path that injects corpus text when a session's context makes it relevant; the hook core exists but is unregistered in this fleet runtime.
- fleet runtime: the agent runtime this repository's scheduled children run on, as opposed to the interactive one.
- lessons hub: the landed lessons tooling (scripts/lessons.py) with its index dispatch.
- index subcommand: the hub's existing command that lists corpus sections without reading them whole.
- learn skill: the skill whose duties fresh-read the corpus at session start and re-read it on capture.
- ranged read: reading a numbered line or section span instead of the whole file.
- era split: dividing the corpus into per-era files behind a numbered index.
- locator recipe: a documented recipe naming how to locate and read a specific lesson without a whole-file read.
- recurrence count: the number of backlog rows and plans under docs/history that name a surface within 60 days; 3 or more is the repository's recurrence trigger.
- Pruned for-list members on 2026-11-24 (plan task 3): docs/history/prompts/plan/2026-11-23-lessons-corpus-consumption-pipeline.md, docs/history/backlog/2026-11-23-lessons-corpus-past-whole-read-cap.md, docs/history/backlog/2026-11-23-lessons-recall-unwired-in-fleet-runtime.md.
