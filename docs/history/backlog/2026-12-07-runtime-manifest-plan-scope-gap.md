---
worth: yes
reason: the lessons family-shard plan added an imported runtime sibling without its explicit manifest entry or deployment verification, and the one-line repair then hit the lean-growth refusal
where: docs/history/plans/completed/2026-12-03-lessons-corpus-family-shard-completed.md; scripts/runtime-scripts.list; agents/skills/plans/task-design.md
added: 2026-12-07
seen: 9
level: cause
plan: docs/history/plans/2026-12-11-runtime-manifest-plan-scope-gap.md
---
# Backlog: plan scope missed the runtime manifest companion to a new sibling module

## Observed versus expected

The 2026-12-03 family-shard plan added `scripts/lessons_shard.py`.
Deployed lessons tools import that module. The plan omitted `scripts/runtime-scripts.list` from its `Surface:` and task `Files:` lists.
Its validation commands omitted the runtime deployer and verifier.
After landing, verification found the sibling was not admitted. It also reported import failures in `lessons_adopt.py` and `lessons.py`.
The repair needed one manifest line. The lean check held that positive harness growth until the operator chose a resolution.

Expected: when a plan adds or splits a script for the runtime home, its scope includes the manifest entry.
Its validation also runs deployment verification. The plan closes the source change and its runtime complement together.

## Why it keeps happening

The repository has two related contracts. Source imports define which siblings a runtime entry needs.
`scripts/runtime-scripts.list` controls which files are deployed.
The verifier checks for gaps after the fact. The family-shard plan omitted the manifest and deploy check from its scope.
The lean gate made the repair costly because it added one harness line.
The plan boundary missed a runtime companion. The verifier and deployer worked as designed.

Seen is 9 for `scripts/runtime-scripts.list` in the 60-day window.
Cause-level prevention would change shared plan task-design guidance. That adds a duty sentence and affects other projects.
This repository's incident alone cannot admit that machinery. An answered operator question can.

## Operator decision

On 2026-12-08, the operator approved Option 1 in `docs/history/questions/answered/2026-12-07-runtime-manifest-sibling-question.md`: add a shared task-design requirement to include the runtime manifest and deployment verification when a task adds a runtime-imported sibling. This approves the added machinery under the admission protocol. Implementation remains pending.

## Candidate directions (Option 1 selected)

- Add a narrow plan-design requirement. Include the manifest and deploy verification when a task adds a runtime-imported sibling. This addresses the missed complement, but adds shared machinery and needs an operator answer as its witness.
- Keep the planning guidance unchanged. Rely on the post-landing verifier and an operator decision for positive-growth repairs. This adds no machinery but leaves the omission possible.
- Derive runtime deployment entries from source imports. This removes the manual complement but adds a generator or validator. It changes the explicit manifest contract based on this one incident.
