---
asked: 2026-12-04
for:
  - docs/history/plans/completed/2026-12-06-session-rem-claude-duplicate-session-id.md
answer: "Merge shared history (Recommended)"
---
# Question: Should the daily report count shared session history once and keep each distinct ending visible?

## Words used

- **Session ID**: the identifier the reader receives for a Claude Code session.
- **Transcript**: a file holding the conversation and tool activity for a run.
- **Record**: one block the reader prints per qualifying transcript file. Some text calls a record a card.
- **Coverage count**: the number of sessions the digest reports for each agent.
- **Friction tally**: the count of tool failures reported in the digest.
- **Reader**: the script at `agents/skills/session-rem/scripts/session_digest.py` that creates the daily digest.
- **Day folder**: `.ai-playbook/metrics/session-rem/2026-12-04/`, which holds the saved digest and coverage for the observed run.

## Options

Recommended: Count shared history once and keep distinct endings.
Why: The daily report can then show both the number of sessions and how each continuation ended.

1. Count shared history once and keep distinct endings. This requires comparing the overlapping evidence so independent failures with similar wording still count separately.
2. Keep only the most recent record for each session. This is simpler, but earlier endings and failures unique to them would disappear from the daily report.
3. Keep the current daily report. All endings stay visible, but duplicated history continues to inflate the coverage and failure counts.

## What happened

On December 4, the day folder listed three Claude Code records under the
same session ID. Their opening messages matched and 63 distinct failure
entries appeared in all three, but each record ended at a different
time. The reader lists one record per qualifying transcript file.

## Why it matters

A daily review can mistake one session's shared history for repeated
friction across several sessions. Discarding whole records would also
hide evidence from the separate endings.

## What I tried

The saved records rule out a display-only issue because they already
contain all three cards. They also rule out identical copies because
the end times differ. The reader's file loop explains why all three
reach the report. The initial implementation and subsequent timestamp,
failure-class, and coverage fixes did not add reconciliation by session
ID. The repository history count returned nine earlier items touching
the reader, though those items address other defects.

Removing Claude Code coverage would erase all of its evidence. Choosing
only the latest record would remove genuine differences along with the
repeated history. Keeping every ending while reconciling shared events
needs reader logic beyond the existing append-and-sort loop. The
investigation found no no-growth change that preserves both kinds of
evidence and corrects both counts.

## Examples

- With the first option, the three cards count as one session, the shared failures count once, and the report still shows the three endings.
- With the second option, the report shows only the card ending latest.
- With the third option, the report continues to list three sessions for this single ID.
