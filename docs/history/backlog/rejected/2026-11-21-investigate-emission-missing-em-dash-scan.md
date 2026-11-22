---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Adds a pre-write scan duty sentence to investigate Stage 4; em-dash gate already catches hits; no other-project witness
where: agents/skills/investigate/SKILL.md
added: 2026-11-21
---
# Backlog: investigate Stage 4's entry-write discipline lacks the em-dash and hygiene pre-write scan its sibling learn Step 1.8 carries

- **Skill/step:** `agents/skills/investigate/SKILL.md` Stage 4 (log entry emission), whose write-duties list carries drift handling, own-edit checks, and record re-derivation but no em-dash or hygiene scan over the staged entry bytes; learn's Step 1.8 and Step 1.9 both carry "run the public hygiene scan and the em-dash scan over the drafted item text" before writing

## Observed versus expected

Observed: the investigate emission this session wrote two PLAN-PROMPTS entries containing four em-dashes (the log corpora otherwise scrupulously use spaced hyphens); the repo's added-lines em-dash gate surfaced them only when a later ad-hoc branch's diff re-rendered those lines as additions, and the repair could not run while the entries were frozen (the freeze's no-rewrite clause) - the self-repair only completed when the covering authoring landings pruned the entries. Expected: the emission turn scans its drafted entry bytes (em-dash added-lines scan against the pre-write base plus the public hygiene scan) before the commit, the same discipline learn's capture steps enforce, so the defect never reaches a frozen entry.

## Suggested direction

One clause in investigate Stage 4's write duties: before the same-turn entry commit, run `scripts/check-no-em-dash.sh` (file mode over the log path, or added-lines against the pre-edit base) and the public hygiene scan over the staged entry bytes; fix hits before staging. No new machinery: the scanners exist.
