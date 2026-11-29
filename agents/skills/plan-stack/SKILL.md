---
name: plan-stack
description: "Author one implementation plan whose ordered tasks map to a linear pull request stack. Use when the user asks for stacked pull requests, one pull request per plan task, or independently reviewable changes in a shared feature."
---

# Plan Stack

Use this skill when the user wants one plan to drive a linear series of pull requests, with each task independently reviewable and buildable alongside its ancestors. This skill defines the stack-specific plan shape; the `plans` skill owns requirements discovery, confirmation, review, the `plan/<slug>` branch claim, validation, and archival.

## Authoring contract

1. Confirm one stack plan; otherwise keep one plan per deployable phase.
2. Slice by behavior: each slice is a function grouped by coherent class or type boundary, with its tests and the documentation needed to understand or safely use it; a new class with no caller yet may be its own slice. Never slice by artifact type: a task's tests, wiring, and configuration belong to the task that owns the code they exercise, or to the consumer task they wire into, so a task whose `Files:` are all tests, wiring, or configuration for another task's code is such a split (a documentation-only task follows contract 4 instead). Test harnesses and fixtures go in the first task that uses them. Make each task one pull request and assign every path once; group shared-file edits or reshape the slices.
3. Budget each slice against the effective target resolved by `github-pr-workflow`'s PR-size policy. Split over-target slices when clean boundaries exist; otherwise record why the slice cannot be split and carry that rationale to the PR's Notes for reviewers. Do not copy policy values or lookup rules here.
4. Allow one optional documentation-only task as the first or last PR, with disjoint file ownership and honest intended/current-state descriptions.
5. Order tasks linearly: Task 1 uses the configured base; each later task depends on its immediate predecessor and uses that branch as base.
6. Give each task an independent witness: ancestors plus current task, later tasks absent, pass task-specific checks plus whatever the target's suite policy adds at a task boundary, never an unconditional suite pass. Name the observable output or assertion.
7. Use the standard single-file plan format and lifecycle from `plans`; keep stack terms and constraints in Terms and Standing constraints, without duplicating `execute-plan` or GitHub procedures.

When separate repository plans split one agreed cross-repository stack, apply this task shape in every plan; a repository contributing one PR still uses one Task 1 with `Depends on: none` and that repository's configured `Base`.

## Required task content

Each task includes:

- `PR slice`: the behavior and the code class or type that owns it, or `N/A` with owned docs for a docs-only task.
- `Depends on` and `Base`: none and configured base for Task 1; otherwise the immediate predecessor and its branch.
- One disjoint `Files:` list.
- Acceptance checks for task-specific validation and the target suite policy's per-task requirement, without descendants, plus an observable witness.
- For a task that adds or changes behavior, checklist items ordered tests first (RED), then the change (GREEN), in one pull request and one commit, as in the TDD Task Ordering of `plans`. Docs-only tasks, pure refactors (characterization checks, GREEN before and after) and config-only changes with no new code are exempt.
- A commit subject.

Child branches include ancestors and no later tasks; each file belongs to one task. Keep implementation acceptance separate from human-owned release conditions in `Ship when` prose.

## Output check

Before returning the draft, verify ownership, ordering, slice budget and any docs-only task's position and honest description. Reject duplicate paths, forward dependencies, and any task that breaks the artifact-type rule of contract 2. Confirm every task names its slice (`N/A` for docs-only), dependencies/base, owned docs, and validation witness; then continue the `plans` lifecycle.

## Integration Points

- **`plans`:** this skill supplies only the stack-specific task mapping. `plans` owns authoring decisions and the complete plan lifecycle; its ordinary plan shape remains the default without explicit stack intent.
- **`execute-plan`:** an implementation may later use stack-task execution, but authoring a stack plan does not require or invoke an execution skill.
