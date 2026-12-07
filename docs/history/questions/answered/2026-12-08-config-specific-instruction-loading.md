---
asked: 2026-12-08
for:
  - docs/history/backlog/2026-12-08-config-specific-instructions-pollute-session-context.md
  - docs/history/plans/2026-12-08-config-specific-instruction-loading.md
answer: "Create corresponding backlog (not just about that policy but about extracting all instructions that are specific to one of the config choices and avoiding polluting generic instructions loaded in each session with specific ones) and investigate it."
---
# Question: Should we separate instructions for unselected configuration choices from guidance loaded for every session?

## Words used

- `configuration choice`: a project setting whose value selects one of several supported behaviors.
- `generic session guidance`: instructions loaded for every session, regardless of task or project setting.
- `worktree_policy`: the project setting that selects primary-checkout or worktree placement.
- `test_suite_policy`: the project setting that selects focused or full-suite validation.
- `project_type`: the project setting used by some shared workflows to select company or personal rules.
- `artifact_visibility`: the project setting that describes whether project artifacts are private or shared.
- `load-on-dispatch`: the existing pattern that loads a workflow module when its step runs.
- `conditional module`: an instruction file loaded only when its matching configuration value applies.
- `progressive disclosure`: keeping general guidance short and loading detailed instructions only when needed.
- `T1`: the recurrence cause trigger for a surface seen at least three times.
- `T2`: the trigger for a harness-made failure whose fix adds machinery.
- `T3`: the trigger for a fix below the deepest cause in the why chain.
- `T4`: the trigger for work outside the item's recorded scope.
- `AGENTS.md`: the repository's root instructions, loaded into each session.
- `agents/skills/execute-plan/worktree-first.md`: the shared worktree placement policy paragraph.
- `agents/skills/execute-plan/SKILL.md`: the execute-plan workflow router and its module loading rules.
- `agents/skills/execute-plan/run-setup.md`: the execute-plan run setup module.
- `agents/skills/plans/phase-0-placement.md`: the plan authoring setup module.
- `agents/skills/receiving-review/SKILL.md`: the review reception workflow, including project visibility rules.
- `agents/skills/how-to-write-skills/references/progressive-disclosure.md`: existing guidance for loading skill details on demand.
- `docs/history/plans/completed/2026-09-28-worktree-first-standard-only-mode.md`: the plan that consolidated the worktree lifecycle.
- `docs/history/plans/completed/2026-10-10-execute-plan-primary-placement-resolution.md`: the plan that added primary placement to the shared policy.

## Options

Recommended: Option 1, separate choice-specific details using existing module loading.
Why: it reduces unrelated context while preserving one shared home for rules that apply to every choice.

1. Inventory config-specific instructions in generic guidance and workflow entry modules. Move each branch into a module selected after reading project facts. Keep shared rules and safeguards common. Cost: many references need updates, and a missed branch could omit a needed instruction.
2. Keep the current combined modules and ask agents to ignore branches for other values. Cost: the unrelated details remain in context, with the risk of confusion.
3. Build a parser that filters tagged instruction blocks from project facts. Cost: this adds software, tests, and failure handling when existing modules can carry the details.

## What happened

The operator first identified both `worktree_policy` branches in loaded instructions.
The operator then asked to cover all configuration choices.
Choice-specific instructions should not pollute generic guidance loaded each session.

`AGENTS.md` always loads and names both worktree placements and both suite policies. The shared worktree policy paragraph also describes both placement values. The execute-plan and plans routers load placement setup for either value. Other skill instructions branch on `project_type` and `artifact_visibility` when those workflows run.

The repository already uses load-on-dispatch modules. The execute-plan router loads modules by workflow phase, while the plans router loads the module for its active phase. Neither router selects configuration-specific detail by the target project's resolved value.

## Why it matters

Every session that reads generic guidance carries detail for choices that may not apply. This uses context and can distract from the selected behavior. A project may also give a configuration key local meaning that shared instructions cannot safely infer from its name.

## What I tried

The fresh backlog survey found eight live work items, including this origin.
The learn-tail and lean-check items have different causes.
Five review items share their existing design-coverage plan.
The configuration review item concerns matching code changes to project rules.
It does not concern loading instructions by configuration value.
No open plan prescribes this extraction.

History shows a real design trade-off. The 2026-09-28 plan consolidated worktree instructions to prevent drift. The 2026-10-10 plan added primary placement to the same policy home. These plans intentionally preserve one canonical source.

Cause check: Seen is 28 for `agents/skills/execute-plan/worktree-first.md`.
The session loads a whole module, and that module contains several configuration branches.
The shared layout has no disclosure boundary based on the resolved setting.
Level is cause. Self-made: yes; the shared system controls which instructions load.
A behavior-preserving split can reuse `load-on-dispatch` without a parser or validator.
Removing the placement resolver would make placement ambiguous and weaken protections.

Why table:

| Candidate explanation | Check and result |
|---|---|
| The runtime selects only the matching policy branch. | Disproved: the execute-plan router loads its run-setup module, and that module points to the shared policy paragraph containing both values. The plans placement module also points to that whole paragraph. Observed: `agents/skills/execute-plan/SKILL.md:32`, `agents/skills/execute-plan/run-setup.md:119`, and `agents/skills/plans/phase-0-placement.md:5`. |
| The combined paragraph is obsolete. | Disproved: the current routers still reference it, and both policy values remain documented in `agents/skills/execute-plan/worktree-first.md:22`. |
| A single canonical source requires every consumer to load every branch. | Not supported: `load-on-dispatch` already separates workflow phases. The progressive-disclosure guidance recommends loading detailed references only when needed. The missing boundary is the configuration value. Evidence: `agents/skills/execute-plan/SKILL.md:29` and `agents/skills/how-to-write-skills/references/progressive-disclosure.md`. |

Option 2 leaves the reported context cost in place. Option 3 adds a parser and wider machinery than the existing module pattern requires. Option 1 must preserve the shared source's consistency benefit by keeping common rules in one place. The operator's instruction explicitly asks for configuration-wide extraction and investigation.

T1 fires with Seen 28. T2 fires because conditional loading adds a shared duty.
T3 is no; the remedy reaches the instruction-layout cause.
T4 is yes because shared skill consumers see the routing change.
The operator authorized the broad planning scope in this answer.
The conditional-loading duty fails the no-machinery lean test.
The parser option adds even broader machinery.
The unchanged option is lean but does not address the cause.

## Examples

- Option 1: before, a primary-placement session reads worktree setup too. After, it reads the shared resolver and primary module. A worktrees session reads the shared resolver and worktrees module. The cost is a broad reference migration.
- Option 2: before and after, every session reads both policy branches. The cost is the same context burden and confusion risk.
- Option 3: before, instruction files contain prose branches. After, a parser selects tagged blocks from project facts. The cost is parser and test maintenance.
