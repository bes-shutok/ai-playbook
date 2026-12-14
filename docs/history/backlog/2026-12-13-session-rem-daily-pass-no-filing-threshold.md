---
worth: yes
reason: the session-rem daily pass states no threshold for filing a digest pattern, so a run applied the monthly distill evidence bar to the daily pass, left two valid candidates unfiled, and only filed one after the operator challenged it
where: agents/skills/session-rem/SKILL.md Daily remember pass Consolidate step, and the Terms entry for the evidence bar
added: 2026-12-13
seen: 1
level: cause
---
# The session-rem daily pass has no filing threshold, so the monthly evidence bar leaks into it

## Observed versus expected

Observed: in a daily pass (day folder `2026-12-13T131634Z`, this skills repository) the run listed a user correction from one session as "below the evidence bar" and did not file it. The operator asked why. The evidence bar (3 distinct sessions on 2 distinct days) is defined in the Terms only for a distill candidate, so it did not apply. The run then filed the row it had skipped. A second candidate, a recurrence of a captured lesson, was correctly left unfiled, but the reason was also only reasoned ad hoc.

Expected: the Consolidate step names what the daily pass files (any digest pattern not already covered, with `seen:` carrying the count) and what it records as seen-only, so the run does not borrow a threshold from the other pass.

## Evidence

The Consolidate step says "File the patterns the digest shows" and defers to the learn skill's capture steps. The Terms entry for the evidence bar sits among the shared definitions, so a reader can take it as a general rule. The run's summary listed three items as "seen, not filed" with mixed reasons.

## Why it keeps happening

Inferred: one Terms list serves two passes with different thresholds, and only one pass states its threshold in its own section. Seen in one run so far.

## Candidate repair

State in the Consolidate step that the daily pass files single-occurrence patterns as rows with `seen: 1`, and name the cases it may leave unfiled (already covered by an existing row or lesson, belongs to another project, or has no classified cause). Scope the evidence bar's Terms entry to the monthly pass in its own words.
