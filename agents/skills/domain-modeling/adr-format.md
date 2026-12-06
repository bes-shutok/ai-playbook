# ADR format

Vendored from [mattpocock/skills `domain-modeling` `ADR-FORMAT.md`](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/ADR-FORMAT.md) (MIT). Paths aligned with `doc-hierarchy`: one file per ADR under `docs/maintenance/adr/` (`adr-NNNN-short-slug.md`), with `docs/maintenance/project-decisions.md` as the one-line index. Local deviations are recorded in the Local fork notice below.

## Location

One file per active ADR under `docs/maintenance/adr/`, named `adr-NNNN-short-slug.md` (four-digit zero-padded number, kebab-case slug from the title). `docs/maintenance/project-decisions.md` is the index: one line per active ADR (number, title, file link), no ADR bodies.

Create the `docs/maintenance/adr/` directory and the index lazily, when the first ADR is needed.

Post-adoption legacy rule: a repo keeps its existing authoritative ADR home until it migrates. An existing `docs/adr/` tree receives new ADR files there; an inline-only decisions log keeps inline entries. The lifecycle below (fold forward, then delete) applies to whichever home is authoritative.

## File structure

Each ADR is one markdown file headed `# ADR-NNNN: {Short title of the decision}`:

```md
# ADR-0001: {Short title of the decision}

{1-3 sentences: what's the context, what did we decide, and why.}
```

That's it. An ADR can be a single paragraph. The value is in recording *that* a decision was made and *why*, not in filling out sections. The index carries no bodies.

## Optional subsections

Only include these when they add genuine value. Most ADRs will not need them.

- **Status** line under the heading (`proposed | accepted`), only for in-flight decisions not yet settled; a superseded ADR has no Status line, because supersession is expressed by deletion after the fold-forward below
- **Considered options** when rejected alternatives are worth remembering
- **Consequences** when non-obvious downstream effects need to be called out

## When a decision changes

The code says _what_ the app does, and stays the source of truth for it. An ADR adds _why_. When the code moves on from an ADR, write a new ADR for the new decision, list the old approach in its Considered Options ("we did this, and dropped it, because..."), and delete the old ADR file and its index line. Git keeps it. Also delete any ADR that fails the bar below. Local refinement: before deleting a superseded ADR, fold its still-binding content into the successor ADR (or the glossary), so deletion never drops a live rule.

## Numbering

Scan `docs/maintenance/adr/` and the index for the highest existing `adr-NNNN` number and increment by one. Use four-digit zero padding (`0001`, `0002`, ...).

## When to offer an ADR

All three must be true:

1. **Hard to reverse**; the cost of changing your mind later is meaningful
2. **Surprising without context**; a future reader will look at the code and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off**; there were genuine alternatives and you picked one for specific reasons

If a decision is easy to reverse, skip it. If it is not surprising, nobody will wonder why. If there was no real alternative, there is nothing to record beyond "we did the obvious thing."

### What qualifies

- **Architectural shape.** Monorepo vs polyrepo; event-sourced write model vs CRUD.
- **Integration patterns between contexts.** Domain events vs synchronous HTTP.
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target (not every library).
- **Boundary and scope decisions.** Which context owns customer data; explicit no-s are as valuable as yes-s.
- **Deliberate deviations from the obvious path.** Manual SQL instead of an ORM because X.
- **Constraints not visible in the code.** Compliance, partner API latency contracts.
- **Rejected alternatives when the rejection is non-obvious.**

## Local fork notice

This vendored copy carries deliberate local deviations; every upstream sync must re-apply them or consciously drop them:

- Paths: ADRs live one per file under `docs/maintenance/adr/` with `docs/maintenance/project-decisions.md` as the one-line index (doc-hierarchy alignment), not upstream's bare `docs/adr/`.
- Status enum trimmed to `proposed | accepted`, used only for in-flight decisions; upstream's `deprecated | superseded by ADR-NNNN` values are dropped, because supersession is expressed by deletion after the fold-forward.
- Supersession refinement: still-binding content folds forward into the successor ADR or the glossary before the file and its index line are deleted; upstream says only "delete the old ADR", and the fold guarantees no live rule is lost.
- Language rule: ADR prose follows ASD-STE100 plain-language rules; established industry terms of art stay verbatim and are glossary-linked on first use.
- Pin: last synced from upstream `2b7ab8c`; the ADR-lifecycle adoption (2026-12-06, plan `docs/history/plans/2026-12-06-domain-modeling-adr-lifecycle-fork-adaptation.md`) advanced the recorded pin to `c31e1691`. Upstream's concurrent SKILL.md "bounded context" wording was consciously not adopted (the local SKILL.md restructures that section).
