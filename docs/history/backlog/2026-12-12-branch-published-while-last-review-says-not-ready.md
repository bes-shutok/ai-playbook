---
worth: later
reason: a redaction fix was pushed for external review while the last internal review record said the fix was not reviewed and the branch was not ready, and external review then needed seven rounds on that code
where: agents/skills/doing-code-review/SKILL.md
added: 2026-12-12
seen: 13
level: symptom
---

# A branch is published while its last review record says it is not ready

## Observed versus expected

Observed: the tenth internal review round on a log-redaction change recorded that the latest fix commit was not reviewed and set ready to no. The branch was pushed and a PR opened. External review then raised seven findings on that parser, and the parser was finally replaced by an allowlist design that the security worker already prescribes.

Expected: when the latest review record says ready is no, or names an unreviewed commit, publishing waits for one more round, at least for security-sensitive code.

## Why it keeps happening

Symptom: external review rounds on code the internal review flagged as unreviewed.

Mechanism: the review record's ready field is advisory. No publish step reads it.

Why this class recurs: the push is a separate step from the review, often in a later turn, and the record is not consulted.

## Candidate fix

Investigate one line in the PR-creation or push step: read the last review record for the branch and stop when it says not ready or names an unreviewed head. Single witness, and the run used a different agent runtime; keep `later`.

Source: generalized account of one branch. Not fixed now: one witness. capture hygiene: scan-public-hygiene --files pass.
