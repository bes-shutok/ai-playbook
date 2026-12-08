# Company Project Profile

Load this module from `shared_docs_dir` only when repo facts confirm `project_type = "company"`.
Shared principles, profile schema, and cross-profile safety rules remain in their canonical owners (`docs/AGENTS.md`, `agent_workflow_guidelines.md` §64 and §68, `github-pr-workflow/SKILL.md`, `receiving-review/SKILL.md`, and `done/SKILL.md`).

## Remote and merge rules

- Follow the project's ownership and authorization rules before any remote read or write (`git fetch`, `gh` queries, PR operations, pushes, or merges).
- Before merging, run `git fetch` and verify the remote state.
- After resolving merge conflicts, run the full test suite.
- For squashed PR base resolution (`github-pr-workflow`), fetch remotes first. Prefer the local tip when a just-restacked parent has not been pushed yet; otherwise use `origin/<base>`.

## Security review posture

- Apply the full security checklist in `agents/skills/review-agents/security.md`.
- Company projects take no local-attacker or single-user threat-model deferral.

## Priority profile defaults and consultation

- Bootstrap recommends `priority_order`: `readability, security, efficiency, code quality`. Operator confirmation and override still govern; this recommendation never defines a second ranked field.
- Default `deferred_classes`: `[formal-hardening]`.
- **Cross-profile consultation:** priority conflicts that would defer a security or correctness finding on a company-profile project require user consultation each time. Never decide them silently.
- In a non-interactive run, record that surfaced disposition per `agents/skills/receiving-review/SKILL.md` (`returned-for-ask`).
- Shared profile schema, undeclared fallback, security calibration, and witnesses stay in `agent_workflow_guidelines.md` §68.

## Destination visibility

- Resolve artifact and backlog destination visibility from company documentation and project facts.
- Company destinations may resolve as private from their own documentation.
- Cross-profile landing sensitive-data sweep rules stay in `agents/skills/done/SKILL.md` Step 2.
