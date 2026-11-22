---
asked: 2026-11-23
for:
  - docs/history/prompts/plan/2026-11-23-skill-gate-readme-repo-relative-paths.md
  - docs/history/backlog/2026-11-23-skill-gate-readme-references-not-repo-relative.md
answer: ""
---
# Question: Should the three skill files' references to the skill-gate guide be corrected to repository-relative paths now?

## Options

1. Correct the three references now: each reference is reworded to the repository-relative path and nothing else changes. Recommended: it removes the witnessed read failures today with a three-line change and adds no machinery. Risk: nothing flags the prefixed path form, so a future recipe edit can copy the form back in.
2. Correct the references and add a scan rule: the reword lands and the public-hygiene scan also denies repo-name-prefixed internal paths from then on. Cost: the scan rule is machinery with no witnessed incident outside this repository, so it needs your explicit acceptance of net growth.
3. Leave the references: sessions keep recovering by search. Cost: every verbatim read costs one refused read plus a search, on skill surfaces touched forty-seven and three times in 60 days.

## What happened

Two automation sessions followed the recipe pointer verbatim and were refused: on 2026-11-22 23:47 and 2026-11-23 19:01 WET, a whole-file read of ai-playbook/agents/hooks/skill-gate/README.md from inside a checkout failed with "File does not exist", because the runtime resolves the path against the working directory and the repository-name prefix doubles. The real file is agents/hooks/skill-gate/README.md. The same prefixed form is the recipe pointer in three runtime-read sites: agents/skills/learn/SKILL.md, agents/skills/plans/SKILL.md, and agents/skills/execute-plan/run-setup.md. agents/skills/lessons-migrate/SKILL.md also says "canonical in ai-playbook/scripts/", but that names the owning repository rather than a readable file, so it stays out of scope. The form has existed since the marker mechanism's introduction (commit 380b46fc8, 2026-07-05) and spread with each re-citation (faa3be358, b00c0b7d4, 84b29bb66). The plan-lane entry carrying the three-line reword was filed today (commit b4359f40f) and declined at the authoring walk's pre-pick vetting on the recurrence trigger, with plans/SKILL.md named by 47 rows and plans and execute-plan/run-setup.md by 3 in the last 60 days; the same routing sent the authoring-blueprint ask here earlier today (decline f6266bff9).

## Why it matters

Every session that follows a recipe verbatim pays one refused read plus a search before it finds the guide, and these skill surfaces churn heavily, so each recipe edit keeps copying the prefixed form forward; left alone, the defect class outlives every individual correction.

## What I tried

The cause pass on the entry: read failures self-heal by search, so the references themselves were never corrected; the repository style rule bans machine-absolute paths but nothing mechanically flags the repo-name-prefixed shape; each recipe edit copies the existing form forward. Level: mechanism. Self-made: yes, the harness wrote the references and keeps re-citing them. The reword passes the machinery and growth tests but leaves the nothing-flags-it mechanism standing, so it is only the immediate arm; the scan rule would fix the mechanism but adds a check with no witness outside this repository, which the admission protocol reserves for your acceptance; leaving the references leaves the witnessed defect in place. The recurrence trigger is what routes the immediate-versus-systemic choice here.

## Examples

- Correct now: the three sites read agents/hooks/skill-gate/README.md and resolve from any checkout working directory; the next recipe edit copies the corrected form forward.
- Correct plus a scan rule: a future edit that re-introduces an ai-playbook/agents/... prefixed path fails the hygiene scan before it lands.
- Leave: the next session that follows the recipe verbatim gets one refused read and searches for the guide, as the two witnessed sessions did.

## Words used

- skill-gate guide: the marker recipe document at agents/hooks/skill-gate/README.md that the three skill files point at.
- repository-relative path: a path that resolves from the repository working directory exactly as written, per the repository guideline that documented repo paths stay repository-relative.
- prefixed path form: an internal path written with the owning repository's name as a first segment, such as ai-playbook/agents/hooks/..., which doubles when resolved from inside a checkout.
- scan rule: a deny pattern in the public-hygiene scan script that fails changed files carrying the prefixed path form.
- refused read: a file-read attempt answered "File does not exist" for a path that exists under a shorter prefix.
- admission protocol: the repository guideline that new machinery needs an incident from a project other than this repository, or your explicit approval of net growth.
- recurrence trigger: three or more backlog rows and plans naming a surface within 60 days, computed by scripts/cause_check.py seen.
- pre-pick vetting: the pass every plan-prompt entry goes through before an authoring session picks it: stale, machinery, recurrence, and overlap checks.
