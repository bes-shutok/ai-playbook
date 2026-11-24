---
worth: yes
reason: the weekly-skill-review run procedure references a quarantine section that e7abdec40 removed from the file, leaving a dangling pointer in the audit lane's procedure of record
where: docs/maintenance/recurring-tasks/weekly-skill-review.md
added: 2026-11-24
---
# Backlog: weekly-skill-review.md cites a removed quarantine section

## Observed versus expected

- **Skill/step:** `docs/maintenance/recurring-tasks/weekly-skill-review.md` line 45 (Output discipline)

**Observed:** the line reads "never finalizes a quarantine disposition (the quarantine section above owns that boundary)", but the file carries no quarantine section: commit `e7abdec40` (2026-11-22) removed it when the coordination-machinery model was replaced. The live quarantine-boundary home is the Machinery admission protocol section in the repository guidelines.

**Expected:** the parenthetical names an existing section (or is dropped); the audit procedure's boundary pointer resolves.

**Witnessed cost:** an audit run reading its own procedure of record chases a pointer to nothing; the boundary still holds (the guidelines section owns it) but the file's own reference is dead.

## Root area

Pointer rot after a same-file section removal: the removal commit updated the skills layer but not this recurring-task file's inward reference.
