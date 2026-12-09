---
asked: 2026-12-07
for:
  - docs/history/backlog/2026-12-07-runtime-manifest-plan-scope-gap.md
  - docs/history/plans/2026-12-09-runtime-manifest-plan-scope-gap.md
answer: "1"
---

# Question: Should plan tasks include runtime manifest entries when a new imported sibling must ship in the runtime home?

## Words used

- `scripts/runtime-scripts.list`: the explicit list of scripts copied into the runtime home.
- `scripts/lessons_shard.py`: the new sibling module added by the lessons family-shard plan.
- `scripts/lessons_adopt.py` and `scripts/lessons.py`: deployed lessons tools that import or dispatch through the new sibling.
- `scripts/deploy_runtime_helpers.sh`: the deployer that copies the manifest entries into the runtime home.
- `scripts/verify_runtime_deployment.py`: the verifier that checks manifest import closure and deployed imports.
- `agents/skills/plans/task-design.md`: the shared task-design guidance used as the possible prevention point.
- `domain extraction`: moving related domain types from a large file into a dedicated module.
- `family-shard plan`: the plan that moved lesson bodies into family modules and added a runner.
- `docs/history/plans/completed/2026-12-03-lessons-corpus-family-shard-completed.md`: the completed plan that added the sibling module.
- `docs/history/plans/completed/2026-10-18-review-runtime-sibling-module-deployment.md`: the plan that established the import-closure verifier and manifest contract.
- `docs/history/questions/answered/2026-12-07-runtime-scripts-manifest-admission-net-growth.md`: the answered incident record for the missing manifest line.
- `docs/history/backlog/2026-12-07-repo-local-fixture-git-identity-override.md`: an unrelated backlog row that mentions the sibling's name in a fixture example.
- `Surface:` the plan header field that lists the paths a plan expects to change.
- `Files:` the plan task field that lists paths a task expects to change.
- `runtime home`: the directory where runtime helper scripts are deployed.
- `lean check`: the landing check that refuses positive net growth in non-test harness lines for a lean-declared plan.
- `task-design`: the shared plan skill module that guides how implementation tasks define their scope.
- `Seen`: the root-cause counter for plans and backlog rows naming a surface in the previous 60 days.
- `import closure`: the admitted runtime entries and all local sibling modules they import.
- `machinery`: a gate, check, validator, receipt, seal, pin, ledger, or required duty sentence.
- `machinery-admission witness`: the external incident or answered operator question that permits new machinery.
- `Family D`: the root-cause family for two authoritative copies of one fact that drift apart.
- `A1`: the root-cause ask condition for a cause fix that has no lean option.
- `A3`: the root-cause ask condition for a fix that crosses the item's scope and changes behavior other projects see.
- `T1`: the recurrence trigger, which fires when Seen is 3 or more for a surface.
- `T2`: the trigger when the harness built the failing behavior and the fix adds machinery.
- `T3`: the trigger when the proposed fix is shallower than the deepest cause in the why chain.
- `T4`: the trigger for a fix that needs work outside the item's scope.

## Options

Recommended: Option 1, add the narrow shared task-design requirement.
Why: it closes the missing planning link with less machinery than automatic manifest generation. It also makes the cross-project effect explicit for approval.

1. Add a task-design requirement. When a task adds a runtime-imported sibling, include the manifest and deploy verification. Evidence: `agents/skills/plans/task-design.md` covers import-path updates for domain extraction. The manifest contract lives in `scripts/runtime-scripts.list`. Cost: this adds a shared duty that affects other projects. It needs your answer as its machinery-admission witness.
2. Keep the planning guidance unchanged. Rely on the existing verifier to catch omissions after landing. Evidence: the 2026-10-18 deployment plan established the closure scan and next-deploy catch. Cost: the omission can recur. A positive-growth repair can again wait on an operator decision.
3. Generate or validate manifest entries from source imports. Evidence: the 2026-10-18 deployment plan considered derivation and kept the explicit manifest as the auditable inventory. Cost: this adds machinery and changes that contract. It is broader than this single incident supports.

## What happened

On 2026-12-07, verification found an imported sibling missing from `scripts/runtime-scripts.list`.
It then reported import failures for `lessons_adopt.py` and `lessons.py`.
The landed plan names `scripts/lessons_shard.py` in `Surface:` and Task 2 `Files:`.
It does not name the runtime manifest or run the deploy verifier.
The manifest header says each admitted entry must include every local sibling it imports.
The lean check held the one-line repair until the operator selected the growth option.
That repair has landed; this question asks how to prevent the planning omission.

## Why it matters

Runtime-side lessons commands were broken until deployment caught up. The verifier found the defect after landing.
A repair that adds a manifest line can also stop at the lean check. That turns a missing companion file into a user-visible workflow hold.

## What I tried

The investigation roster contains one origin: this backlog row. The eligible backlog search found no sibling with the same defect.
`docs/history/backlog/2026-12-07-repo-local-fixture-git-identity-override.md` mentions the module in a fixture example.
That row concerns git identity, so it is unrelated.

Cause check: Seen is 9 for `scripts/runtime-scripts.list`. The why chain starts with a missing runtime sibling.
The manifest lacked its name. The shard plan omitted the manifest and deploy check from its scope.
Current task-design guidance does not connect code extraction to runtime deployment. Level is cause.
Self-made: yes. The planning harness allowed task scope to miss this companion. A shared duty would add machinery.
Removing the manifest closure check would suppress the deploy failure but leave deployed callers broken.
The 2026-10-18 deployment plan requires self-contained runtime imports; deletion would hide the gap, not repair it (`docs/history/plans/completed/2026-10-18-review-runtime-sibling-module-deployment.md:45`).
Family D (single source of truth) does not fit. The manifest declares deployment; source imports define code dependencies.
These are related facts, but not duplicate authoritative copies.

Why table:

| Link or branch | Evidence and result |
|---|---|
| Expected runtime behavior versus observed break | The verifier reported the missing closure member and import failures; the answered incident record documents all three violations. Observed: docs/history/questions/answered/2026-12-07-runtime-scripts-manifest-admission-net-growth.md:35. |
| Deployer failure branch | Disproved: the deployer reads the manifest, and the verifier names the unlisted sibling. Deployment passed after the repair. Observed: scripts/deploy_runtime_helpers.sh:15, scripts/verify_runtime_deployment.py:94, commit e7d15d1. |
| False-positive verifier branch | Disproved: scripts/lessons_adopt.py directly imports `lessons_shard`; the CLI hub hit the same missing module. Observed: scripts/lessons_adopt.py:42, incident record at line 35. |
| Plan-scope cause | The shard plan names the new module but omits the manifest and deploy verification. Observed: docs/history/plans/completed/2026-12-03-lessons-corpus-family-shard-completed.md:5, :124, :159. |
| Why the omission was possible | Task-design guidance covers import updates for domain extraction, not runtime deployment. This gap is inferred from agents/skills/plans/task-design.md:30, :35, and the completed shard plan. |

The 2026-10-18 deployment plan established the closure contract. It promised detection on the next deploy.
It did not stop the later plan from omitting the complement. The lean-check approval plan covers positive-growth approval, not this scope gap.
Option 2 keeps the post-landing catch but does not prevent recurrence. Option 3 widens deployment machinery.
Option 1 is the narrowest cause-level remedy. It is not lean because it adds a shared duty and affects other projects.
T1 and T2 fire. T3 is no because the proposed fix reaches the cause-level planning gap.
T4 applies to the shared-skill change. A1 and A3 require an operator decision.
Backward check: Option 1 would have prevented the 2026-12-03 omission. Option 2 would not.
Option 3 would also prevent it, but widens machinery beyond the witnessed cost. No lean cause fix is accepted.

## Examples

- Option 1: before, a module-splitting task lists source files only. After, it lists the manifest and deploy check when the module enters runtime import closure. Cost: shared machinery and cross-project behavior change.
- Option 2: before and after, a task can omit the manifest. The verifier catches the gap after landing. Cost: the repair may wait at the lean check, and recurrence remains possible.
- Option 3: before, an operator adds each runtime name. After, generated or validated import closure supplies names automatically. Cost: new machinery and a wider contract change.
