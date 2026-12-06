---
asked: 2026-12-05
for:
  - docs/history/backlog/2026-12-05-skill-review-domain-modeling-adr-lifecycle-upstream-hold.md
  - docs/history/plans/2026-12-06-domain-modeling-adr-lifecycle-fork-adaptation.md
answer: "I like the idea of keeping ADRs as separate files as in origin and removing superseded ones. It's a bad idea to force agent analyze the history of change each time when it only needs the specific relevant active ADR. Maybe we should plan migration to that system. But not necessarily verbatim (e.g. I still want ASD-STE to be prevailing and at the same time use domain language if is widely spread and de facto standard in the industry). You can use grilling with docs skill if we need to discuss details"
---

# Question: how should the vendored domain-modeling skill take upstream's new ADR lifecycle section?

## Words used

- **ADR**: an architecture decision record; locally these are entries in `docs/maintenance/project-decisions.md`, not separate files.
- **Upstream**: the `mattpocock/skills` repository the local `domain-modeling` skill was vendored from.
- **Lifecycle section**: the upstream text saying: when a decision changes, write a new ADR, list the old approach under Considered Options, delete the old ADR, and let git keep the history.
- **Fork notice**: the note in a vendored skill naming its deliberate local deviations, which every upstream sync must preserve or consciously drop.
- **Pin**: the recorded upstream commit the local copy was last synced from (`2b7ab8c`); a new sync advances it.

## Options

1. **Adapt and adopt (Recommended).** Take the upstream lifecycle section, rewritten for the local home: a changed decision gets a new dated entry in `project-decisions.md` that names the old entry in its context, and the old entry gains a short "superseded by ADR-NNNN" marker rather than being deleted, so the running log keeps its history. Also drop the optional Status bullet to match upstream's simplification, or keep it if the marker above makes it redundant. Record the mapping in the fork notice, advance the pin.
   Cost: a few edited lines plus a standing rule the fork notice must carry forward.
2. **Keep local text, drop the delta.** Do not adopt the lifecycle section; the local "When to offer an ADR" and numbering rules stay as they are. Advance nothing; the pin stays and future diffs re-show the delta.
   Cost: the local skill never learns the upstream lifecycle guidance, and the delta re-surfaces at every future upstream check.
3. **Adopt verbatim.** Take the upstream text as written, including "delete the old ADR. Git keeps it."
   Cost: the text instructs deleting an entry from the running decisions log as if it were a file under `docs/adr/`, which does not match the local home and would misdirect a session following it.

## What happened

On 2026-12-05 the weekly-skill-review run 3 upstream arm diffed the vendored `domain-modeling` skill against upstream main and found the first substantive delta since the pin: the new lifecycle section and the Status-bullet removal. The local fork inlines ADRs into `project-decisions.md`, so the deletion guidance has no direct local operation, and no existing fork notice or catalog note covers the mapping. The arm held the skill and filed the origin row named above.

## Design decisions (2026-12-06, operator chat, this session)

1. ADR home: one file per ADR under `docs/maintenance/adr/` (doc-hierarchy-aligned); `project-decisions.md` becomes a one-line-per-ADR index.
2. Supersession: fold forward, then delete; before deleting a superseded ADR its still-binding content is folded into the successor ADR (or glossary), so ADR-0002's surviving two-class backlog default moves into ADR-0006/glossary before its file is removed.
3. Upstream sync shape: adopt the upstream lifecycle section nearly verbatim (it matches the adopted file-per-ADR school); keep a Status bullet only for proposed/accepted in-flight states; record the enum trim in the fork notice; advance the pin.
4. Language rule: ADR prose follows ASD-STE100; established industry terms of art stay verbatim and are glossary-linked on first use.

These four settle the fork decision; the remaining work (the migration itself and the vendored-skill adoption) routes to the plan lane as one authoring target on the origin row.
