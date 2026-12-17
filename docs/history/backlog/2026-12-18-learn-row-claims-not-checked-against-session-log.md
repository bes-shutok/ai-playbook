---
worth: yes
reason: a learn-authored row and an investigate entry asserted tool refusals the session never observed, and the hygiene steps before the write do not ask for a check of event claims against the run's own tool results; a review panel and a later self-check caught it only after landing
where: agents/skills/learn/step-1-extract.md (Step 1.8 and Step 1.9 hygiene)
added: 2026-12-18
seen: 13
level: cause
---
# Learn rows state observed events without a check against the session log

## Observed versus expected

Observed: on 2026-12-18 a learn run appended a Recurrence entry to a backlog row and widened an investigate entry. Both said that `git add`, `git diff`, `git commit` and `git worktree remove` were refused inside the sandbox. The session log shows one refusal: `git add`. The `git diff` call ran inside the sandbox and worked. The commit and the worktree removal ran with the sandbox already disabled, so no refusal was seen for them. The text was landed, then corrected the same day in a follow-up commit after a review panel flagged the mismatch between the row and the entry.

Expected: a claim that a tool call was refused or failed is written only when a tool result in the run shows it. A claim built from a mechanism, from a rule the sandbox text states, or from a later step that was never tried is marked as inferred.

## Evidence

The `investigate` skill already requires two-command disk re-derivation for repository-state facts before an entry write. That duty covers files and commits. It does not cover events in the session, such as which call was refused. The Step 1.8 text before the commit rule and the Step 1.9 "Hygiene before write" paragraph name the proper-noun review and the scans. None of them asks for an event check.

The review panel workers could not see the session log. They found the row and entry disagreeing and the missing observed or inferred label. They could not tell which of the four claims was false. Only the author of the text could.

## Why it keeps happening

Symptom: event claims in a row or entry go beyond what the run observed.

Mechanism: the author writes the Recurrence text from memory of the whole sequence. The later calls share one cause with the first refusal. They are filled in as if observed.

Why that mechanism produces this class of problem: the hygiene steps check form (identifiers, dashes, sentence length) and repository facts. They never check a stated event against a tool result. A reviewer without the log cannot supply that check.

## Suggested fix

Add one sentence to Step 1.8 (the paragraph before the commit rule) and to the Step 1.9 "Hygiene before write" paragraph: for each event claim in the drafted row, find the tool result in the run that shows it. Label any claim without one as inferred. An event claim is a call refused, failed, or passed. No new gate, validator, or ledger. The sentence reuses the observed or inferred labels that backlog rows already use.

Not fixed now: the correcting commit already repaired the two texts; the instruction change is a prose edit for a later authoring turn.

## Rejected alternative

A checker script that scans rows for refusal verbs: no witnessed incident of a second miss, and a script cannot read the session log.
