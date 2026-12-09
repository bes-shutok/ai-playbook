---
worth: yes
reason: the operator had to ask for an enum for a closed set of metric tag strings, for a hardcoded TTL to be configurable, and a later focused review found a missing check between two dependent TTL properties
where: agents/skills/review-agents/simplification.md:105
added: 2026-12-12
seen: 1
level: mechanism
---

# Closed sets of string constants, hardcoded tunables, and dependent properties pass review

## Observed versus expected

Observed: a class used four string constants as metric operation tags. Review passed them, and the operator asked why they were not an enum. A retention TTL was a private constant until the operator asked for a property. A focused review then found that the new property had to be greater than or equal to an existing one, and nothing checked it.

Expected: review flags three shapes. First, a closed set of operation, tag, or outcome strings that should be an enum, even a private one. Second, a hardcoded duration, size, or limit that an operator may tune. Third, two dependent properties with no startup check.

## Why it keeps happening

Symptom: operator asks for enums, properties, and cross-checks after review passed.

Mechanism: `simplification.md:105` flags raw literals only when they come from an API contract or an existing enum. `architecture.md` flags strings only at a transport boundary or where a domain enum exists. No catalog line covers a new closed set, a tunable constant, or a cross-property invariant.

Why this class recurs: each rule is scoped to a source of truth that already exists, and new code has none yet.

## Candidate fix

Investigate three short lines in one worker (simplification or implementation): closed string sets become an enum; tunable constants become properties with a safe default; dependent properties get a startup check. Keep them stack-neutral, with Spring detail left to the overlay.

Source: generalized account of one session. Not fixed now: needs a choice of owning worker. capture hygiene: scan-public-hygiene --files pass.
