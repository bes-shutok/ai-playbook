---
worth: yes
reason: an initial panel verdict can be carried into closeout after prose changes that the panel did not see
where: agents/skills/how-to-write-skills/SKILL.md
added: 2026-12-08
seen: 6
level: cause
---

# Backlog: tie focused approval to the final skill diff

## Observed versus expected

Two focused reviewers reviewed a skill wording change. The author then folded suggestions into the change. A local comparison checked the staged diff against a copy made after those edits, and closeout reported a focused review pass. The panel only saw the initial diff. A later panel checked the landed diff.

The skill already requires a panel to review the resulting changes. The closeout missed that handoff. A local file comparison verifies identity with its input. It cannot prove who reviewed that input.

## Cause check

Seen: 6. The prior focused-review timing plan covered the same surface.
Why chain: a stale verdict survived edits because the local comparison used a refreshed copy with no panel verdict tied to it.
Level: cause.
Self-made: yes. The record and comparison stood in for panel provenance.
Delete option: removing the identity check would also permit accidental drift between review and landing.

## Candidate fix

Replace the existing final-review comparison wording with an explicit reference to the review record's reviewed-source identity. After editing a reviewed diff, have the affected focused reviewers check the revised diff before carrying the verdict forward. Reuse the existing review source digest convention and compare to the panel-reviewed source. Do not add a new gate or receipt.
