---
worth: yes
reason: a claim service treated a null read after a failed set-if-absent as a finished state, so a redelivered message was acknowledged unsent; the race matrix covers this only in SQL wording
where: agents/skills/review-agents/concurrency.md:93
added: 2026-12-12
seen: 1
level: mechanism
---

# The race matrix does not name the key-value re-read race

## Observed versus expected

Observed: after a failed set-if-absent, the code read the key to learn the owner. When the key had expired between the two calls, the read returned null, and the code treated that as "already done". External review found it.

Expected: the concurrency worker flags any read after a failed conditional write and asks what a missing value means there.

## Why it keeps happening

Symptom: a lost message on a rare timing window.

Mechanism: the persistent state-machine race matrix in `concurrency.md` states the re-read-after-conflict case in SQL terms (row, update count). A reviewer of key-value code does not map it.

Why this class recurs: the rule is right but written for one store type.

## Candidate fix

Investigate a store-neutral rewording of the re-read item, with one key-value example: "after a failed set-if-absent, an absent key on re-read is a race, not a state". No new gate.

Source: generalized account of external review on one stack. Not fixed now: wording change needs the matrix owner. capture hygiene: scan-public-hygiene --files pass.
