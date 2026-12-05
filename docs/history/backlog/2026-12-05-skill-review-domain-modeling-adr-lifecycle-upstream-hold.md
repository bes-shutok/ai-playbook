---
worth: yes
reason: weekly-skill-review run 3 upstream arm held the vendored domain-modeling skill on its first substantive upstream delta; the new ADR lifecycle section assumes a file-per-ADR home the local fork does not have, and reconciling needs a fork decision outside the existing notices
where: agents/skills/domain-modeling/adr-format.md
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: domain-modeling upstream ADR lifecycle section held pending fork decision

## Observed versus expected

- **Skill/step:** `agents/skills/domain-modeling/adr-format.md` vs upstream `mattpocock/skills` main (`f72828b1963140a33111a18bb3c4c64ebac305bc`), pin `2b7ab8c9471fad3fca0a9c0c9e1f52153408172b`

**Observed:** upstream added a "When a decision changes" section (write a new ADR for the new decision, list the old approach in its Considered Options, delete the old ADR, git keeps it) and removed the optional **Status** frontmatter bullet. The local fork inlines ADRs into `docs/maintenance/project-decisions.md` (its own numbering section reads that file, not a `docs/adr/` directory), so the upstream deletion guidance ("delete the old ADR. Git keeps it") has no direct local home: a deleted ADR entry in a running decisions log is a different operation than deleting an ADR file under `docs/adr/`. The local fork notice and the catalog note ("preserves local decision history (`adr-format.md`)") do not cover this reconciliation. Upstream also removed the Status bullet the local text still carries; whether to follow that removal is part of the same fork decision.

**Expected:** per the upstream-change arm's genuine-uncertainties leg, this per-skill hold routes to the operator: either record the local-home adaptation rules (how the lifecycle maps onto `project-decisions.md` entries) in the fork notice and adopt, or consciously keep the current local text and re-pin with the delta dropped. Question file: `docs/history/questions/2026-12-05-domain-modeling-adr-lifecycle-fork-adaptation.md`.

**Witnessed cost:** adopting the section verbatim would import an instruction that misdirects in the local home (delete an entry from a running log as if it were a file under `docs/adr/`), and the pin cannot advance while the disposition is open.

## Root area

Upstream sync: the vendored skill's first substantive upstream delta since the pin landed inside the fork's preserved region; the arm's hold path exists for exactly this shape.

## Update 2026-12-06: fork decision settled

The operator answered the question file and settled the four design sub-decisions (adr/ directory plus index, fold-forward-then-delete supersession, near-verbatim upstream adoption with an enum trim recorded in the fork notice, ASD-STE prose with industry terms of art glossary-linked); see the question file's Design decisions section. The authoring target is one plan: the ADR migration plus the vendored-skill fork adoption.
