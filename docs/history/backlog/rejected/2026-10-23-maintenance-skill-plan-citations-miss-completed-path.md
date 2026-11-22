---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Cosmetic citation paths in decisions.md (targets exist under plans/completed); no incident
where: agents/skills/maintenance/decisions.md
added: 2026-10-22
---
# Backlog: maintenance skill plan citations resolve to pre-archive paths

- **Skill/step:** `agents/skills/maintenance/decisions.md` (and the sibling citations sharing the shape)

## Problem

Several plan citations inside `agents/skills/maintenance/decisions.md` name plans-root paths that exist only under `docs/history/plans/completed/` after the archive move (for example `docs/history/plans/2026-10-05-near-reset-defer-directive-hierarchy.md`; five more citations share the shape). A reader following the citation hits a missing path and must re-locate the dossier by basename. Witnessed 2026-10-22 in the run worktree at r3; the citation class is byte-identical to main (pre-existing), and the r2 witness-tail sheds made the retained pointer the sole in-skill anchor for its witness.

## Expected

Citations whose target lives under the completed archive resolve, or the citation names the archive path (or the convention's canonical resolution rule) so the pointer is followable; a single sweep over the file's plan citations closes the class.

## Suggested fix

One pass over `agents/skills/maintenance/decisions.md` (and any sibling file with the same citation shape): resolve each plans-root citation against the tree; where the target moved to `completed/`, cite the archive path or the canonical resolution. Byte balance per the anti-growth rules is trivial here (path prefixes only).
