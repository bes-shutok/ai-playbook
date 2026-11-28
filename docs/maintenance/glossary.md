# AI playbook

Ubiquitous language for agent workflow and planning in this repository.

## Language

**Single-operator setup**:
An agent work environment where one person controls the local machine, project checkouts, and configured tools.
_Avoid_: shared-agent workstation

**Rejected plan or backlog item**:
A proposed change explicitly decided against; retain its record under the repository's rejected archive instead of deleting it.
_Avoid_: completed item

**Executable plan task**:
A checklist item the default executor can finish now from the target repo and local tooling, without a blocked shared environment or another team's deploy.
_Avoid_: release gate (as a checkbox), rollout step, staging verification task

**Repository implementation**:
Work in the target repository that the default executor can complete and verify now with available local tooling. It becomes an executable plan task by default.
_Avoid_: external prerequisite, release gate

**External prerequisite**:
Work owned outside the current repo or ticket that must exist before a Ship-when condition can be met (another service, ticket, or team).
_Avoid_: implementation task, local verify

**Release gate**:
A Ship-when condition that needs deployed, cross-team, or human-owned evidence. It may appear in plan prose; it must not become a checklist item unless the user confirms an exception. An admitted exception must record a bound receipt (exact confirmation text or stable message reference, specific checklist item, target or environment, confirmation time or session), a meaningful `why executable now`, and observable `completion evidence` in the plan file. External prerequisites are never exception-admissible.
_Avoid_: Done-when check, executable plan task

**Done when**:
The executable success criteria for the implementation phase (local quality dimensions and repo-verifiable checks).
_Avoid_: Ship when, release complete

**Ship when**:
Narrative release dependencies that remain after the implementation phase. No checkboxes; optional Jira tracking only after the user confirms ticket creation.
_Avoid_: Done when, plan archive meaning production-ready

**Completed history artifact**:
A finished plan under `{plans_completed_dir}`, a completed review digest, or non-mirror docs under `docs/history/context/` (and legacy `docs/context/`). Treat as immutable historical context of considerations at the time.
_Avoid_: living guideline, editable draft

**Confluence mirror**:
A wiki snapshot under `docs/history/context/confluence/` that may refresh to match the external page. Not a process-outcome reinterpretation of a completed plan.
_Avoid_: completed history artifact (for immutability rules)

**Review iteration cap**:
The configured review-round interval at which the loop records its trajectory and assesses convergence and whether scope or complexity calls for simplification. Every interval triggers reflection; coincident total-round and full-panel intervals share one reflection. Cap alone does not trigger reconciliation. With no active mechanical-churn or recurrence trigger, a falling blocking count or zero open blockers means convergence and continuation without asking for direction. Any active trigger means non-convergence, reconciliation, and a simplify/refactor search before another review.
_Avoid_: full-panel cap (counts only all-five-worker rounds), `max_full_panel_rounds`

**Sibling-doc restatement**:
A living document that restates a cross-cutting rule whose canonical home already states it correctly. During execute-plan Phase 3 addressing, a peer on a shipped doc surface converts to a pointer on the canonical home in the same pass; only a non-shipped or legacy peer defers as one pointer-cleanup backlog item instead of being fixed as a new finding that extends the loop (see `receiving-review`).
_Avoid_: independent contract bug, per-surface docs drift

**Duplicate unit witness**:
A test finding that demands an assertion for a production-path invariant another test demonstrably pins (the pinning test is named and fails when the invariant is violated; for example call order asserted on one unit, now demanded of a sibling unit). During execute-plan Phase 3 addressing, it is deferred to backlog as one family-completeness item instead of being fixed round after round. A pin that cannot be reproduced as a failure under a violated-invariant mutation disqualifies the class and reverts the finding to the fix-everything default (see `receiving-review`).
_Avoid_: per-test always-passes fix

**Document identity**:
A stable capability or concept identifier naming what a document owns, independent of any ticket, branch, or implementation task. Tickets and session ids may appear as provenance, never as the durable key.
_Avoid_: ticket-id-keyed doc name, branch-scoped identity

**Living SOT**:
The one document or wire/schema source that owns the current normative rule for an idea. May change freely while its owning work is active; on completion or supersession the rule's home becomes a completed history artifact plus a pointer to its successor.
_Avoid_: historical artifact (for a living doc), frozen context (a completed history artifact under `docs/history/context/`, not a separate state)

**Release (run)**:
One invocation of the `release` skill: squash the unpushed `main` commits into a few feature commits, write a dated `CHANGELOG.md` entry, and publish to the remote after the safety and privacy gates. A publishing action owned by the release workflow, not a plans-domain checkpoint; the plans-domain `Release gate` term keeps its own meaning.
_Avoid_: release gate

**Project type**:
The confirmed project profile value `pet` or `company`; it selects applicable privacy guidance, not review strictness.
_Avoid_: project class, ownership status

**Required agent type**:
An optional canonical runtime ID on a backlog origin, carried into its plan, that limits which agent runtime may start the work; when absent, the work is runtime-neutral.
_Avoid_: creator agent type

**Artifact visibility**:
For a pet project, the confirmed value `public` or `private` describing whether project artifacts are publicly visible.
_Avoid_: ownership-derived visibility, repo-wide visibility

**Base branch**:
The explicitly confirmed branch used for worktree creation and plan integration, stored in project facts.
_Avoid_: derived default branch, project-class fallback

**Direct commit**:
A tiny, self-contained edit landed on the branch selected by the applicable project workflow without creating a task branch or worktree. It has no behavior, API, or schema change; needs no multi-step plan or review cycle; has a quick verification path; and its exact paths are separable from unrelated existing changes under path-limited landing.
_Avoid_: primitive change, trivial change, direct-main change

**Company-project root**:
A configured user-facts path that may suggest `company` when the repository is under that root; bootstrap still asks the operator to confirm.
_Avoid_: silent company classification, path-ownership inference

**Review scope and complexity policy**:
Defines review effort from scope and complexity signals in the plan and changed work. Affected components/contracts, interactions, behavior/state transitions, concurrency/safety boundaries, and reasoning effort are signals; plan size is one signal and does not decide effort alone. The shared panel-selection policy is the single source of truth, with one shared default absent justification for adjustment.

**Stacked pull request**:
A pull request whose branch is based on an unmerged predecessor pull request. The child branch includes the dependency chain, while its pull request diff shows only the changes added after its immediate parent.
_Avoid_: separate pull requests that all target the base branch

**Stack plan**:
One implementation plan whose ordered tasks each define a pull request in a linear stack. It keeps file ownership disjoint and dependencies pointed only to earlier tasks.
_Avoid_: several unrelated plans joined only by a shared feature name

**PR slice**:
The files, primary class or type anchors, and documentation owned by one task and its pull request.
_Avoid_: overlapping task ownership

**Independent task branch**:
A branch containing its predecessor chain and current task, with later tasks absent, that passes task-specific validation.
_Avoid_: branch that needs a descendant task to build or pass validation

**Landing closeout**:
The named step of the plan lifecycle that makes the archive and completion commits of a landing on the run's own branch.
_Avoid_: the last steps, landing wrap-up

**Question-file closeout**:
The named step of the plan lifecycle that settles the archived plan's question file. It removes the plan from the file's `for:` list, clears dead entries, and disposes the emptied file by the disposition rule.
The keep arm moves the emptied file to `docs/history/questions/answered/`.
The remove arm deletes it only when its answer stands verbatim in the archived plan.
It never deletes a file that approves machinery or that a surviving document cites.
When unsure, keep.
_Avoid_: question file cleanup, the last steps

**Answer-recording disposition**:
The ask-side arm of the question-file disposition. The asking plan records the operator's answer in its question file. That same commit clears dead entries and settles the emptied file by the Question-file closeout's disposition rule.
_Avoid_: answer filing, question answer archive

**indeterminate-recording duty**:
A field of a plan's missing-input fallback declaration. It states how the run records its work while the declared input stays missing.
_Avoid_: unknown-input handling, uncertainty recording

**disclosure duty**:
A field of a plan's missing-input fallback declaration. It states what the run must tell the operator about the missing input and its effect.
_Avoid_: transparency requirement, reporting obligation

**plain-globish**:
The bar for a plan's Why and Outcome sections: plain sentences in everyday words. The Outcome holds one aim sentence plus two to four result bullets.
_Avoid_: simplified English, globish alone

**5h-wall arm**:
The reset-anchored arm of the maintenance Occupied-lane chaining duty. When a quota-leg-unfit stop or an evidence-recorded wall has no standing carrier to resume it, it arms a one-shot carrier at the reset-anchored minute.
_Avoid_: the reset-anchored successor, quota reset retry

**Quota leg**:
The quota-pressure leg of the maintenance continue-loop condition. It consults the usage window and decides whether another run fits before it continues.
_Avoid_: quota check, quota guard

**Mid-run wall arm**:
The quota leg's arm for a usage-limit refusal that hits a run mid-flight. It arms a one-shot resume carrier at the reset-anchored minute, records the wall on the boundary's pause surface, and ends the turn.
_Avoid_: wall resume duty, quota restart

**Arm (guard flag)**:
The contract verbs `arm` and `armed` of the budget-guard flag state. To arm is to write the guard flag for a window at its canonical path; armed means the flag stands with a future epoch.
_Avoid_: enable the flag, activate the flag

**grill**:
The question round with the operator that removes doubt before a plan is written. Its word survives in frozen Step 1.4 output-contract literals, skill names, and the plan-prescribed carriers part 3 of the findings record names.
_Avoid_: question round (in prose)

**maintenance-selected arm**:
The dispatch choice where the maintenance loop asks a plans authoring session to select one item under its standing authorization. `agents/skills/maintenance/SKILL.md` and `agents/skills/grill-with-docs/SKILL.md` cite it by name.
_Avoid_: the authoring arm alone

**house word**:
A word that this repository gave a special meaning. The plain-words-first rule replaces one that has a plain equivalent.
_Avoid_: term of art alone (unqualified)

**kept word**:
A house word that stays because it names a file, a script, a field, a check, or a cited label. Each one gets a glossary entry.
_Avoid_: frozen word

**pinned-phrase test**:
A test that requires a phrase word for word in a skill file. It changes in the same change as the phrase.
_Avoid_: snapshot test

**freeze list**:
The list of the text that must stay word for word, each literal with its reader. Part 5 of the findings record holds the pilot's list.
_Avoid_: frozen list
