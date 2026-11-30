---
asked: 2026-12-01
for: []
answer: "but the ask was to make it automatic. Questions should be asked only if there are uncertainties or decisions needed from operator"
---

# Question: Should the weekly skill review try a read-only check for changes to the original skill files?

## Options

1. **Try the check for three weekly runs (recommended).** It reuses the existing review and can catch changes in supporting files, at the cost of a few network requests and possible review noise.
2. **Keep manual checks.** This adds no weekly work, but useful changes can wait until someone performs another audit.

## What happened

On 1 December 2026, a manual comparison found two changed domain-modeling references while the main skill file stayed identical. The resulting refresh adopted the glossary examples and kept local decision history. See the 1 December entry in [the source catalog](../../../../projects/.ai-playbook/skill-upstream-catalog.md). The [weekly skill review](../../../maintenance/recurring-tasks/weekly-skill-review.md) currently checks local files.

## Why it matters

Useful fixes can sit upstream for months. A weekly report would bring those changes to review while leaving the decision to adopt them in our hands.

## What I tried

I compared file identities at two fixed GitHub revisions. That comparison disproved the idea that checking the main skill file would catch every relevant change. The source catalog was updated in commit 90c058049, but catalog edits alone do not produce a weekly check. The weekly review already has advisory diagnostics and a report. A separate scheduled job would repeat that setup. Removing a local diagnostic would lose its existing coverage and still leave upstream changes unchecked.

The recurrence tool counted three earlier records about the weekly review file. They cover a stale pointer, workflow review, and retired quarantine handling. None covers upstream change detection. The weekly trial would add one reporting duty. The observed miss was in this repository, so it does not supply the external incident that the admission rule accepts. A decision is needed before that duty can be added.

## Examples

1. A glossary reference changes while the main file stays the same. The weekly review reports one update candidate. A GitHub request failure appears as unavailable. Review the trial after three weekly runs and retire it if it finds no useful change.
2. The reference change waits for the next manual comparison. The weekly review continues its local checks.

## Words used

- **Original skill files**: the published source files from which we copied or adapted a shared skill.
- **Weekly skill review**: the existing task that checks local skill and maintenance files each week.
- **File identity**: the Git value that changes when a file's contents change.
