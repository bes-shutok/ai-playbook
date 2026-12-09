---
worth: yes
reason: external review found two places where a fail-open or cleanup path caught only Exception, so an Error such as NotImplementedError or a linkage error escaped and skipped the release step
where: agents/skills/review-agents/implementation.md
added: 2026-12-12
seen: 1
level: mechanism
---

# Catch boundaries on fail-open and cleanup paths are not reviewed

## Observed versus expected

Observed: a logging hook meant to fail open caught `Exception`, and a second linkage error escaped it. A consumer released its claim only on `Exception`, so a `NotImplementedError` from one branch skipped the release. External review found both; no internal worker did.

Expected: some paths must always run, such as a release, an unlock, or a context reset. Others must never throw, such as a fail-open hook. On these paths the reviewer checks that the catch or `finally` covers every throwable type the runtime can raise.

## Why it keeps happening

Symptom: cleanup skipped on rare error types.

Mechanism: no worker file mentions the catch type on these paths. Reviewers read "catch Exception" as complete.

Why this class recurs: the gap shows only on rare runtime errors, which tests seldom raise.

## Candidate fix

Investigate one pattern line in `implementation.md`: on fail-open and must-run cleanup paths, prefer `finally` or a catch of the root throwable type, and flag a narrower catch. Put the JVM names in the language overlay.

Source: generalized account of external review on one stack. Not fixed now: small, but the pattern home needs a check. capture hygiene: scan-public-hygiene --files pass.
