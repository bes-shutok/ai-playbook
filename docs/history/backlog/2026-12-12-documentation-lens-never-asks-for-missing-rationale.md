---
worth: yes
reason: the operator asked four times in one session for a why-comment on a non-obvious mechanism, and the documentation worker ran on two of those diffs without asking
where: agents/skills/review-agents/documentation.md
added: 2026-12-12
seen: 4
level: mechanism
---

# The documentation lens removes prose but never asks for a missing rationale

## Observed versus expected

Observed: the operator asked for a one-sentence rationale in three places. The first was a compare-and-set script where sibling classes use a plain delete. The second was two consumer batch settings, and the third was log-context code in try and finally. The operator also asked for a shorter class doc that names the full state cycle. The documentation worker ran on two of those diffs and passed them.

Expected: a changed non-obvious mechanism with no stated reason is a finding. Examples are a script, a setting that differs from the default or from sibling code, a lifecycle hook, and a deviation from a sibling pattern. A new class doc that is long but unclear is also a finding.

## Why it keeps happening

Symptom: repeated operator asks for "add a sentence explaining why".

Mechanism: the mandate in `documentation.md` is "reduce documentation to the minimum required". Phase 1 looks for missing user-visible and architectural docs, and phase 2 judges prose that exists. No gate asks whether code that differs from its neighbors states why.

Why this class recurs: the lens is built to delete, so the reverse question is never asked.

## Candidate fix

Investigate one phase-2 gate: a changed non-obvious mechanism with no nearby rationale is a Low finding, silent when the reason is already in a comment or obvious from names. Pair it with a readability check on new class docs (one lifecycle line, then only the non-obvious notes). Keep the delete bias for restating comments.

Source: generalized account of one session. Not fixed now: the gate wording needs a plan. capture hygiene: scan-public-hygiene --files pass.
