---
worth: later
reason: three external comments showed test fixtures and doc claims about third-party libraries that did not match the real library text or behavior
where: agents/skills/review-agents/testing.md
added: 2026-12-12
seen: 1
level: symptom
---

# Test fixtures and docs about third-party behavior are not checked against the pinned library

## Observed versus expected

Observed: two test fixtures used hand-written exception messages that differed from the real messages of the pinned client library. A doc described a store's eviction policy wrongly. External review found all three.

Expected: a fixture that stands in for a third-party message or exception is built from the real class or copied from the pinned version. A doc claim about third-party behavior cites the library source or its docs.

## Why it keeps happening

Symptom: green tests that would not match production input.

Mechanism: the testing worker checks that inputs are pinned, not that a pinned stand-in matches the real thing. No worker checks third-party claims in docs.

Why this class recurs: a plausible message is cheap to write and looks right in review.

## Candidate fix

Investigate one line in `testing.md` (stand-ins for third-party text are built from the real class or a quoted pinned version) and one in `documentation.md` (third-party behavior claims cite a source). Two witnesses in one stack; keep `later` until it recurs in another project.

Source: generalized account of external review on one stack. Not fixed now: low frequency. capture hygiene: scan-public-hygiene --files pass.
