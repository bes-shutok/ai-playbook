---
worth: yes
reason: neither skill-writing guide says where a skill's own unit tests live or who runs them, so a plan defaulted to the repository's test-suite wiring and the operator had to correct it twice
where: agents/skills/how-to-write-skills/SKILL.md
added: 2026-11-25
seen: 4
level: cause
---
# Backlog: the skill-writing guides say where a skill's scripts go but not where its tests go, so a plan wired them into the required suite until the operator stopped it

- **Skill/step:** the sections "Skill with Utility Scripts" and "Testing Your Skills" of `agents/skills/how-to-write-skills/SKILL.md`; the runtime's own skill-creation guide carries the same silence (not vendored here)

## Observed versus expected

Observed (2026-11-25, playbook repo, authoring the session-rem skill plan): both guides prescribe a `scripts/` folder inside the skill, and the plan put the reader there. For the reader's tests the plan proposed a test file under the top-level `scripts/` folder, then a bridge file, then teaching the required suite to inventory `agents/skills/*/tests/`. The operator rejected each shape in turn: "The test only needs to be run by the skill itself nothing else", then "absolutely no. skill's tests should be run by this skill only", clarified as "the skill knows when to run it and does it when needed".

Expected: the guides state the convention beside their scripts rule: a skill's tests live in the skill's own `tests` folder, the skill's instructions say when to run them and name the command, and they are not added to the repository's required suite or bridged into the top-level scripts folder.

## Why it keeps happening

Why chain: three proposal shapes were rejected in a row (symptom); the plan author defaulted to the only test wiring the repository documents, the required suite over the top-level scripts folder (mechanism); no guide names the owner and the runner of a skill's tests, so every new plan derives its own answer (cause). Two skills already keep their own tests outside the automatic run, with no written rule to copy.

## Suggested direction

One paragraph under "Skill with Utility Scripts" carrying the convention recorded in `docs/maintenance/development_lessons.md` #536. The guide is vendored and carries local commits, so the plan decides whether the paragraph is a recorded local fork or rides an upstream change.
