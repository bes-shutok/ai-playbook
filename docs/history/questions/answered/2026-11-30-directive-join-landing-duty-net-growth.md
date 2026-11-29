---
asked: 2026-11-30
for:
  - docs/history/backlog/2026-11-30-directive-constant-join-missed-at-landing.md
  - docs/history/prompts/plan/2026-11-30-directive-constant-join-landing-duty.md
answer: "can't we fix it now?"
---
# Question: Approve adding the landing-time join and full-inventory duty sentences to the landing skill as approved net growth?

## Options

1. **Approve both duty sentences (recommended).** The done skill's landing step states the join duty (a landing that rewrites a pinned record extends the pinning constant in the same change) and makes the full required inventory the landing default with narrowing as the recorded exception; recommended because the miss class is witnessed three times in five days with each repair made post-hoc by a different session than the landing that caused it; the cost is net operative-text growth in the done skill, and this approval is the admission witness the protocol requires for it.
2. **Warning-only first landing.** A non-blocking warning about a missed join arms first and promotes only after a true catch; the cost is that the warning adds nothing the witness red does not already report after the fact, so the next rewrite lands with the miss standing and the repair still lands on a later session.
3. **Decline.** The duty stays corpus-side only; the next directive-record rewrite repeats the miss and the fleet pays the blocked-landing cost again.

## What happened

- Three sanctioned landings rewrote the directive record D-18 without extending the witness constant that pins it: 685c49d54, 5894df8c1, fa4bb3ffc (the last on 2026-11-30). Each miss surfaced as a red on main that blocked every fleet landing until an unrelated session adjudicated and repaired it; the fa4bb3ffc repair (55f0b2ece) consumed an operator sanction inside another plan's landing.
- The join duty existed only as lesson 473 in the lessons corpus; a sweep over the operative text returned zero hits. The landing test command was narrowable ("required tests for the changed paths"), and landing-window arithmetic proves two landings (fa4bb3ffc, a975f84f2) passed without any full-inventory run while the red stood on main.
- The investigation landed as a backlog row and a plan-lane entry on 2026-11-30 (commit e68e77786); both files are deleted by the landing that adds this file, and their content returns from git history as design input.
- The operator's session direction ordering the investigation: "Create backlog and investigate how to prevent those kind of agent errors in future"; the operator then approved landing the fix immediately, verbatim: "can't we fix it now?"

## Why it matters

Every missed join turns one landing's bookkeeping into a fleet-wide landing blocker on main, and the repair cost lands on a session that never wrote the rewrite, with landing-time attribution already lost.

## What I tried

The cause pass found two layers: the duty had no landing-time home (corpus-only), and the landing test command was narrowable past a witness surface. The plan-lane entry routed the design to authoring because the duty-sentence arm is operative-text growth (the sibling decline abfd5c985 prices a harness duty sentence as needing a consumer-project witness); the operator then directed the immediate fix in the interactive session, which under the Machinery admission protocol counts as the explicit approval of net growth and is recorded in this file's answer field. Rejected alternatives: a blocking validator refusing an unjoined rewrite (new machinery; same-repo witness insufficient; warning-only first landing is the sanctioned route, offered as option 2); removing the witness (rejected on witnessed protective value: the completeness leg caught all three misses by name).

## Examples

Before: a landing rewrites D-18, lands with a narrowed test command, and the missed join surfaces days later as a red that blocks an unrelated landing. After: the same rewrite lands with the constant extended in the same change under a full-inventory run, and a session facing a host-load failure attributes it (timeout with a green standalone delta) rather than narrowing past a witness surface.

## Words used

- constant join: extending the witness suite's sanctioned-landing constant in the same change that rewrites a pinned record.
- witness-pinned surface: a file whose bytes a test pins against a named constant or history anchor.
- the done skill: agents/skills/done/SKILL.md, whose Step 3 owns the landing helper invocation.
- directive record: a numbered standing directive in docs/maintenance/operator-directives.md.
- admission witness: the incident or operator approval the Machinery admission protocol requires before net machinery or operative-text growth.
