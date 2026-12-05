---
asked: 2026-12-05
for: []
answer: "Separate evidence, latest for monthly (Recommended)"
---

# Question: Should distinct daily review windows keep their own evidence while the monthly review uses one window per day?

## Words used

- **Session-rem** is the review that extracts recent agent activity into local files.
- **Window** means the start and end times used for one review.
- **Daily evidence** means the written report, session records, and coverage counts for one window.
- **Monthly review** means the analysis that reads one saved set of daily evidence per date.

## Options

Recommended: Keep separate evidence for each window and use the latest window per day in the monthly review.
Why: Each run can cite its own evidence and the monthly review still uses one window per day.

1. Keep each distinct window and use the latest for the monthly review. Extra runs use more local disk space.
2. Keep the first default window each day and reuse it for later calls. This saves disk space but excludes new activity from later default reviews.
3. Keep the current replacement behavior. A later run can erase the evidence an earlier summary or issue cites.

## What happened

On December 5, two default reviews saved windows ending at 14:38:03 and 14:40:00 UTC.
The header in the shared December 5 folder moved to the second window during the first review.
The linked backlog item records both session identifiers and the recovery location.

## Why it matters

A reader who follows the date in a summary can find a different set of sessions from the ones reviewed.
The monthly review also needs a defined choice so overlapping windows do not increase its daily evidence count.

## What I tried

The two observed headers and the reader's date-based output rule explain the replacement.
The separate recovery folder held the first window alongside the second.
The earlier manual-window fix prevents that class of overwrite while keeping the default date-only key.
Keeping separate windows requires choosing how much evidence to retain and how the monthly review selects it.
Removing the shared default path without choosing a replacement would take away the existing monthly input.
Reusing the first window would avoid collisions but changes what a later request for recent activity returns.

## Examples

- With separate evidence, both December 5 windows remain available and the monthly review uses the later one.
- With first-window reuse, both requests review the window ending at 14:38:03 UTC.
- With replacement, the day folder moves to the window ending at 14:40:00 UTC and earlier citations can lead to different evidence.
