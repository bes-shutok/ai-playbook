---
worth: later
reason: the promoted-commit subcase covers an operator-applied commit; an independently authored trunk fix that conflicts with a stack commit is not stated, so the restack outcome rests on judgment
where: agents/skills/update-stacked-branches/SKILL.md
added: 2026-11-27
seen: 1
level: mechanism
---
# Backlog: restack skill does not say how to treat a stack commit that trunk already fixed independently

## Problem

`agents/skills/update-stacked-branches/SKILL.md` has a "Promoted-commit subcase" for a child commit the operator already applied to the updated parent. A different case is not stated: trunk gains an independently authored fix for the same defect as one stack commit, with a different hash and a different diff. The replay then conflicts on that commit. The skill does not say to compare the two versions, which one wins when they differ, or that the stack's tests must be re-run after skipping the commit.

## Evidence

- Observed 2026-11-27: a three-branch stack was replayed onto a trunk that had gained 7 commits. One stack test commit conflicted because trunk already contained a fix for the same race in the same test, with a stricter assertion set. The run kept trunk's version and ran `git rebase --skip` for the stack commit, then ran the full verify on the stack tip. The outcome was correct but rested on judgment.
- Skill text: the Promoted-commit subcase at about line 167 names operator-applied commits only.

## Suggested fix

Extend the subcase with the trunk-authored equivalent: compare the conflicting hunks, keep the trunk version when it is equal or stricter, skip the stack commit, record the skipped commit and the reason in the push report, and re-run the stack's validation on the final tip before any push.

## Why not fixed now

Found during a different task; one witness only, so it is recorded at `seen: 1` for the recurrence rule.

## Why it keeps happening

Trunk and a stack branch can independently fix one flaky test or defect, and the skill's only named duplicate case starts from an operator action.
