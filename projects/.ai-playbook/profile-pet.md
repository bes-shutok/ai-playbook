# Personal and Pet Project Profile

Load this module from `shared_docs_dir` only when repo facts confirm `project_type = "pet"`.
Also load it for security review when a non-`company` personal-profile project declares `security-hardening` in `deferred_classes`.
Shared principles, profile schema, and cross-profile safety rules remain in their canonical owners (`docs/AGENTS.md`, `agent_workflow_guidelines.md` §64 and §68, `github-pr-workflow/SKILL.md`, `receiving-review/SKILL.md`, and `done/SKILL.md`).

## Remote and merge rules

- Agents work locally only.
- Do not inspect or change remote state. This forbids `git fetch`, `git pull`, `gh` queries, PR writes, pushes, merges, and remote-branch deletion.
- The operator alone handles remote operations, even when a prompt asks the agent to run one. Prepare the local result and give the operator the exact next step instead.
- Use the existing checked-out local base branch (normally `main`), never `origin/<base>` or a remote fetch.
- For squashed PR base resolution (`github-pr-workflow`), use only the checked-out local `<base>`. Stop if it is unavailable and leave remote refresh to the operator.
- **Explicit-request active-PR stale-ref exception:** an explicit user request in this session to recover stale refs for an active PR review permits read-only PR queries. It also permits fetching needed base and head refs into temporary local refs.
- That exception writes only temporary local refs, never `origin/<base>` or any local branch.
- That exception does not apply to passive review (`receiving-review`). It never authorizes pushing, creating or merging a PR, or deleting a remote branch.
- Without that explicit request, stay local-only.

## Threat model and security review boundary

Personal and pet single-operator tooling does not defend against local malicious attacks or a malicious same-user worker.
Do not design, prescribe in plans, or fold in review any control whose sole purpose resists local malicious tampering under the user's permissions.

Deferred local-attacker checks:
- Out-of-tree tamper-digest anchors and anti-spoof seed tokens.
- Adversarial symlink-swap TOCTOU races where a malicious attacker deliberately swaps paths between check and use.
- Adversarially crafted local directory or file names and local path non-disclosure.
- Adversarial local-file ReDoS, forged local CLI flags, and multi-tenant input length limits.
- Launch-path garbage collection of security state and migration fences against mid-upgrade forgery.

Disposition rules for deferred threat-model checks:
- Collect deferred items in backlog rows with a concrete trigger condition (a witnessed incident or multi-user deployment). Revisit only when that condition fires.
- Disposition review findings premised on a malicious same-user worker as `deferred (threat-model)` or drop them. Do not mark them blocking.

Kept local protections:
- **Rule enforcements:** protocol contracts, CLI contracts, state-machine invariants, and hermeticity.
- **Fool-proof checks:** accidental-damage guardrails, crash-safe ordering, and fail-closed handling of errors and agent-authored inputs. Also keep secret or PII hygiene on public or outbound surfaces.
- **Honest parallel-agent concurrency safety:** the operator runs many honest agents in parallel. Shared-state race windows are an honest hazard, not an attacker premise.
- Keep race-window guards on shared state written by parallel honest sessions (mid-run file state flips, no-clobber moves, and CAS ref updates).
- Keep static state-integrity refusals (lock-path integrity, symlink-shaped misconfiguration refusal, and aimed-outside-canonical symlink refusal) because they stop honest misconfiguration.
- Skip a race-window guard only when its modeled actor deliberately swaps paths between check and use.

Shared driving principles, the prove-first metric, and the fail-loud guard posture stay in `agent_workflow_guidelines.md` §64.

## Public pet artifacts

- When repo facts record `project_type = "pet"` and `artifact_visibility = "public"`, tracked and shared artifacts must use synthetic data.
- Stop and redact real PII in those artifacts before commit or share.
- Private pet projects (`artifact_visibility = "private"`) remain allowed.
- Cross-profile landing sensitive-data sweep rules stay in `agents/skills/done/SKILL.md` Step 2.

## Priority profile defaults and consultation

- Bootstrap recommends `priority_order`: `automation, simplicity, efficiency, token usage, code quality`. Operator confirmation and override still govern; this recommendation never defines a second ranked field.
- Default `deferred_classes`: `[formal-hardening, security-hardening]`.
- **Cross-profile consultation:** folding a security or correctness finding on a personal-profile project must be surfaced to the user instead of decided silently.
- In a non-interactive run, record that surfaced disposition per `agents/skills/receiving-review/SKILL.md` (`returned-for-ask`).
- Shared profile schema, undeclared fallback, security calibration, and witnesses stay in `agent_workflow_guidelines.md` §68.
