## runtime-manifest-plan-scope-gap

Added: 2026-12-09

Terms: The runtime home is the deployed copy of this repository's scripts. The manifest is scripts/runtime-scripts.list, which names the deployed files. The deployer and the verifier read the manifest. A runtime-imported sibling is a new or split script module that deployed entry scripts import.

Work-type verdict: Plan-worthy. The maintenance Ad-hoc backlog arm admits a body-named single-surface fix. This remedy adds a shared task-design requirement to the plans skill, so the test's single-surface clause excludes it. T1 fired, and a fired trigger never routes to the exec lane.

Origins: docs/history/backlog/2026-12-07-runtime-manifest-plan-scope-gap.md

Roster: one origin. No open sibling row shares the manifest scope surfaces.

Cause check: Seen is 9 for the manifest surfaces with the origin row excluded (scripts/cause_check.py seen). Triggers: T1 yes, T2 yes, T3 no, T4 no. Why chain: source imports and the deploy manifest are two contracts. A plan scope that lists the source change but not the manifest leaves the sibling undeployed. The verifier reports the gap after landing. The lean gate then prices the one-line repair as growth. Level: cause. Self-made: yes, the two contracts are this repository's own harness. Delete option: removing the manifest removes the deployer's file list and the verifier's gap check. Resolution: operator. Operator decision: docs/history/questions/answered/2026-12-07-runtime-manifest-sibling-question.md. The operator approved Option 1 on 2026-12-08, the shared task-design requirement. Implementation remains pending.

Cause evidence follows.
The 2026-12-03 family-shard plan added scripts/lessons_shard.py without the manifest entry.
Post-landing verification reported import failures in lessons_adopt.py and lessons.py.
The repair needed one manifest line. It hit the lean-growth refusal first.
scripts/runtime-scripts.list controls which files the runtime home deploys.

Machinery admission: witness docs/history/questions/answered/2026-12-07-runtime-manifest-sibling-question.md. That answer approves the added machinery under the admission protocol. Expected catch frequency: each plan task that adds or splits a runtime-imported sibling. False-positive cost: one manifest line and one deploy verification command on an affected plan. Review date: 2027-03-08.

Prompt: Author a plan that adds the shared task-design requirement the operator approved. First, add the requirement to agents/skills/plans/task-design.md. When a plan task adds or splits a script that deployed entry scripts import, the task's scope includes the scripts/runtime-scripts.list manifest entry. The task's validation runs the runtime deployer and verifier. Second, keep the requirement narrow so the byte-budget gate stays satisfied. Third, change no deployer or verifier behavior. The plan's validation arms include focused review, the skill-text byte-budget gate, and the hygiene scan.

Rejected alternatives:
- Keep the planning guidance unchanged; the row rejects it because the omission stays possible and repairs stay costly docs/history/backlog/2026-12-07-runtime-manifest-plan-scope-gap.md
- Derive manifest entries from source imports; the row rejects that generator on one incident docs/history/backlog/2026-12-07-runtime-manifest-plan-scope-gap.md
- Remove the runtime manifest; the deployer and verifier depend on it and worked as designed scripts/runtime-scripts.list
