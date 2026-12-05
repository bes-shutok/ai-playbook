---
worth: yes
reason: weekly-skill-review run 3 upstream arm found the vendored i-have-adhd copy carrying an unrecorded local divergence in its section 9 and a catalog re-sync recipe that would clobber the recorded fork on the next sync
where: agents/skills/i-have-adhd/SKILL.md, projects/.ai-playbook/skill-upstream-catalog.md
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: i-have-adhd fork-record drift and clobbering re-sync recipe

## Observed versus expected

- **Skill/step:** `agents/skills/i-have-adhd/SKILL.md` section 9 (lines 109-112 local); `projects/.ai-playbook/skill-upstream-catalog.md` row ayghri/i-have-adhd

**Observed:** (a) the local copy's section 9 reads "Group long lists" with local body text, while both the recorded pin (`5a9244e0`) and upstream main carry "Cap lists to 5 items" with a "Never omit relevant items when completeness matters. This rule shapes presentation only; it must not limit analysis, search, tool results, candidate generation, or retained information" caveat. The divergence predates this run, is deliberate-looking, and is recorded nowhere: the file's Local fork notice names only the `when_to_use` frontmatter gate, and the catalog note names no section-9 deviation. The pin-to-main delta this run (one example line) was already applied locally, so the pin was advanced to `f53642f` with the divergence left standing, unrecorded. (b) the catalog row's Re-sync recipe is `rsync -a --delete` of the upstream directory over the local one, which would delete the local fork notice, the `when_to_use` gate, and the section-9 divergence on the next mechanical sync, against the Vendored Asset Sync Rules' re-apply-or-drop requirement.

**Expected:** the section-9 divergence is either recorded in the file's Local fork notice (keeping the local text as a deliberate deviation) or reconciled to upstream's section 9; the catalog Re-sync recipe is corrected to the fork-preserving shape the sync rules direct (apply upstream delta, re-apply the recorded fork from git history, never `rsync --delete` over a forked vendored skill).

**Witnessed cost:** the next re-sync per the recorded recipe silently destroys the portable invocation gate the fork notice exists to protect; the unrecorded section-9 drift reads as vendored-copy corruption to any future auditor diffing local against the pin.

## Root area

Catalog hygiene: the row's recipe predates the fork-notice convention, and the section-9 edit landed without a notice amendment; the run 3 upstream arm recorded the pin advance and files the reconciliation here rather than editing the fork beyond the sanctioned delta adoption.
