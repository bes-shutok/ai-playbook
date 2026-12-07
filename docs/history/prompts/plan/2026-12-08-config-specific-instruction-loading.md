## config-specific-instruction-loading
Added: 2026-12-08

Terms: A configuration-specific instruction applies only when a project setting has a matching value. A generic instruction is loaded regardless of the session's task or that setting. `load-on-dispatch` is the existing pattern for loading a workflow module when its step runs.

Work-type verdict: plan-worthy. The maintenance Ad-hoc backlog arm eligibility test excludes this multi-surface design. It also has open module-boundary choices. It is not a body-named single-surface fix.

Origins:
- `docs/history/backlog/2026-12-08-config-specific-instructions-pollute-session-context.md`

Roster: One origin, `docs/history/backlog/2026-12-08-config-specific-instructions-pollute-session-context.md`. The survey found no sibling with this disclosure cause.

Cause check: Seen is 28 for `agents/skills/execute-plan/worktree-first.md`.
Why chain: generic modules combine configuration branches.
Routers load these modules without selecting by the resolved project settings.
Level: cause. Self-made: yes; the shared instruction layout determines what enters context.
The no-new-parser option reuses existing load-on-dispatch.
Delete option: removing project resolvers makes placement and test scope ambiguous.
It also removes current protections. Family D does not fit; this concerns instruction placement.
Triggers: T1 yes, T2 yes, T3 no, T4 yes. Resolution: operator.
The operator's answer is recorded in `docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md`.

Scope: Audit configuration-specific instructions in root guidance, skill routers, and their modules.
Inventory settings and defaults from project facts and project documentation.
Start with `worktree_policy` and `test_suite_policy` in `AGENTS.md` and placement modules.
Also inspect `project_type` and `artifact_visibility` rules in `receiving-review`.
Add other configuration choices found by the inventory.
Move only choice-specific details out of generic or choice-neutral modules.
Keep common principles, safety rules, and the shared resolver in their canonical homes.
Use the existing module-loading pattern where it fits.
Preserve consumer-specific meanings and absent-key defaults.
Do not infer behavior from a setting's name or from this repository's layout.
The answered question is the approval witness for this shared instruction change.
Expected catch frequency: each session that loads an inapplicable configuration branch.
One operator-reported instance establishes the current witness.
False-positive cost: a selected module could omit a required instruction.
Bound this risk by mapping every current branch and checking every supported value.
Also check absent-value defaults and project-specific consumers before moving text.
Review by 2027-03-08.

Prompt:
Author a plan to inventory and separate configuration-specific details from generic guidance and workflow entry modules.
Trace each setting to its supported values, absent-key default, resolver, and consumer meaning.
Prioritize instructions read by every session, then workflow modules loaded for all target settings.
Inspect `AGENTS.md`, execute-plan placement and suite setup, plans placement, and receiving-review rules.
Add every other configuration choice found by the inventory.
Reuse existing load-on-dispatch and progressive-disclosure patterns where suitable.
Keep shared safety requirements and resolvers in canonical modules.
After resolving project facts and project guidance, load only the matching detail module.
Preserve behavior for every value, absent key, and consumer with another project structure.
Do not add a parser, validator, or gate without a separate approved scope and witness.
Include a migration map, reference updates, and checks for missing or duplicated branches.
Also check that every supported branch remains reachable.
Record the source backlog and the answered scope approval in the plan.

Rejected alternatives:
- Keep every configuration branch in generic modules: this preserves one-file maintenance but leaves the reported context cost in place; `docs/history/plans/completed/2026-10-10-execute-plan-primary-placement-resolution.md`.
- Remove one policy branch to shorten the shared instructions: this breaks behavior for projects that select that policy; `docs/history/plans/completed/2026-10-04-execute-plan-primary-checkout-mode.md`.
- Add a parser: it adds software and failure paths. Evidence: `agents/skills/how-to-write-skills/references/progressive-disclosure.md`.
