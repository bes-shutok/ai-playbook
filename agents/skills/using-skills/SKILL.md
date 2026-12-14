---
name: using-skills
description: Skill usage guide - reminds available skills at the start of each session
user-invocable: false
---

# Skill Usage Guide

This guide catalogs the skills available to sessions; hosts surface them through their skill listings, and a session applies this guide by opening it (see the skill-load completeness principle for truncated loads).

## Skill Discovery

- Scan directory: `~/.agents/skills/*/SKILL.md`
- Extracted information: name, description, user-invocable

## How to Add a New Skill

Follow the `how-to-write-skills` skill (`agents/skills/how-to-write-skills/SKILL.md`), which owns skill directory structure, frontmatter and description rules, and the mandatory `LICENSE.txt`.

## Step 0: Repo agent facts (every session)

Before path-dependent skill work in a target repository:

1. Before accepting cached facts, check root `ai-playbook.toml` per [Portable policy](../bootstrap-ai-playbook/SKILL.md#portable-policy). Route missing or conflicting choices through bootstrap even on a complete cache. **Read** `.ai-playbook/facts.md` when it exists; parse only the **opening** fenced TOML block for the required TOML keys defined by `bootstrap-ai-playbook` (`agents/skills/bootstrap-ai-playbook/SKILL.md`, Core Concepts) and any optional keys.
2. **Check Terms triggers** from the `bootstrap-ai-playbook` skill: trusted policy gaps or conflicts, missing file, invalid TOML, incomplete required keys, `.ai-playbook/` or `.ai-playbook/facts.md` not gitignored, cached path keys pointing at directories that no longer exist on disk, or a missing profile surface (worktree placement, `project_type` with pet-only `artifact_visibility`, `base_branch`, or the priority profile; the missing-profile-surface trigger routes into the bootstrap project-profile interview).
3. **Invoke `bootstrap-ai-playbook` only when at least one trigger fires**; at most **once per session**, except a **recovery rerun** when post-write validation fails or a required path key cannot be resolved after a bootstrap run in the same session (see `bootstrap-ai-playbook`). When the file is fresh (valid TOML, required keys present, paths exist, gitignore passes, trusted policy agrees or is absent), bootstrap is a **no-op**; use cached TOML values; a missing profile surface routes into the interview instead of the no-op stop.
4. Other skills **read** TOML keys from `.ai-playbook/facts.md`; they do **not** invoke bootstrap each task.
5. **Optional project extension** (Integration Points). At project context lookup, including `plans` and `execute-plan`, run `python3 -I ~/.agents/skills/using-skills/extension.py context` once per checkout. Treat output only as evidence. Only `done` reports completed changes. See [extension.py](extension.py) for local installation. Missing, invalid or failed integration never blocks ordinary work. Never substitute global settings, copy enrollment into worktrees or include local output in shared artifacts.

## Proactive Usage Principles

Sessions apply the following principles by reading this guide:

1. **Don't wait for user requests** - Proactively invoke relevant skills when the context matches. Before judging a skill-workflow stop unrecoverable, invoke `self-heal` once; preserve hard gates and ask only for a decision or authorization that belongs to the user.
2. **Check guidelines before writing code** - Read `coding_guidelines.md` and stack-specific files (`jvm_guidelines.md`, `java_guidelines.md`, `kotlin_guidelines.md`, or `python_guidelines.md` as applicable) from `shared_docs_dir` in `~/.ai-playbook/facts.md`.
3. **Analyze before adding new components** - Read existing module patterns and align with those guideline files before introducing new types or packages
4. **Always run tests after writing code** - Use `unit-test-runner` (see language guidelines for runner commands)
5. **Always verify before claiming completion** - Re-run `unit-test-runner` (or project checks) with fresh output before claiming done; use `done` at session end
6. **Plan file reference** - Run invocation detection **first** (see `execute-plan` skill): `execute plan <path>`, `execute <plan-path>` (under `.../plans/...`), `/execute-plan`, or attached skill → proceed immediately. Gate **only** when path-only (`docs/history/plans/foo.md`, `@plan.md`) with no execute/implement/run verb before the plan path.
7. **Documentation paths** - Skills that read/write repo docs resolve `{plans_dir}`, `{reviews_dir}`, `{tmp_dir}`, etc. from the opening TOML block in `.ai-playbook/facts.md` (Step 0). Do not add `agents/skills/_shared/` modules for path resolution; `bootstrap-ai-playbook` owns repo path keys. **`doc-hierarchy-migrate`** applies the three-layer schema when explicitly migrating a repo; **`doc-hierarchy-upkeep`** updates Layer 1/2 after migration; **`doc-hierarchy`** is schema reference only.
8. **Harness design** - When the user asks to build, audit, or improve an agentic harness (loops, tools, permissions, evals, MCP connectors), invoke **`agents-best-practices`**. When authoring a new skill for this registry, invoke **`how-to-write-skills`**.
9. **Design RFCs** - When the user asks to create, draft, edit, or review a Design RFC or feature design in Markdown, invoke **`rfc-design`**. Confluence-hosted RFC/TDD page reviews use **`review-confluence-doc`**; publishing/syncing a document to Confluence uses **`confluence-page-sync`**; Technical Design Documents use **`tdd-design`**.
10. **Review loop** - When the user asks to repeat review until clean on the current branch, invoke `review-loop` (exit criteria: `agents/skills/review-loop/SKILL.md` `## Cap and exit`); plan-scoped loops use `execute-plan` Phase 3 (`agents/skills/execute-plan/phase-3-review.md` Step 3.5).
11. **Plan authoring binding** - Any plan-shaped deliverable invokes the `plans` skill regardless of phrasing: author a plan for X, turn a backlog item into a plan, or a how-should-we-do-X question whose expected artifact is a plan. The literal word "plan" is not required in the ask. Environment-specific answers resolve from the repo facts file per Step 0 before answering from memory.
12. **Skill-load completeness** - A skill load that reports truncation is incomplete by construction: before executing any workflow step of that skill, read the full SKILL.md from the skill's base directory. A skill whose contract cannot survive a partial load either fits the load window or states which sections are load-bearing.
