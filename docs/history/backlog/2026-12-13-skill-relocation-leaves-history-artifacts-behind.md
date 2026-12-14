---
worth: yes
reason: slack and incident skills were moved to another repository, but their history artifacts (a question file, plans, a backlog row) stayed here until the user asked for them to be moved
where: no skill owns skill relocation; candidate homes are the maintenance skill or a short relocation checklist next to the skills README
added: 2026-12-13
seen: 2
level: cause
---
# Moving a skill to another repository leaves its history artifacts behind

## Observed versus expected

Observed: claude-code session a3e40720-1685-4fd0-8dc6-047bfad609ef (day folder `2026-12-13T131634Z`, project ai-playbook). The user wrote that the slack and incident skills had moved to another repository but artifacts such as `docs/history/questions/2026-12-11-slack-draft-headless-route.md` were left, and asked for an analysis of what remained and a move of it. The session then moved the question file, two completed plans and one backlog row.

Expected: the relocation itself finds and moves or re-points every artifact keyed to the skill (questions, plans, completed plans, backlog rows, references), so no follow-up request is needed.

## Why it keeps happening

Inferred: no skill or checklist covers relocating a skill, so the move covers the skill directory and nothing that names it. Seen in one session so far.

## Candidate repair

Add a relocation checklist: search the history folders and docs for the skill name, move or re-point each hit, and run the hygiene scan in both repositories. Related: the dangling-origin-path row in `rejected/` (2026-11-10) covers a different cause.

## Witness 2026-12-15 (second session)

A Claude-runtime session in this repository was asked to move the `jira-workflow` skill to another repository "with all relevant artefacts except historical". The first pass moved only the skill directory and its answer. The operator then had to ask three times: whether the question, backlog row and plans were moved too, whether the new repository's own records (its README and facts) were updated, and why the question file stayed. Each ask found a real gap. The operator then asked for a full rollback, and the move was reverted with `git checkout` in both repositories. Cost: one full move, three correction turns and a rollback. Same cause as the first witness: no checklist names the artifacts keyed to a skill, so the move covers the directory and nothing that names it.
