# Plan: Separate configuration-specific instructions into conditional load-on-dispatch modules

Backlog origin: docs/history/backlog/2026-12-08-config-specific-instructions-pollute-session-context.md
Driving force: token-usage + efficiency
Surface: AGENTS.md, docs/AGENTS.md, projects/.ai-playbook/agent_workflow_guidelines.md, projects/.ai-playbook/profile-pet.md, projects/.ai-playbook/profile-company.md, agents/skills/execute-plan/worktree-first.md, agents/skills/execute-plan/placement-worktrees.md, agents/skills/execute-plan/placement-primary.md, agents/skills/execute-plan/SKILL.md, agents/skills/execute-plan/invocation-and-orchestration.md, agents/skills/execute-plan/run-setup.md, agents/skills/execute-plan/suite-policy-focused-never-full.md, agents/skills/execute-plan/suite-policy-full-before-final.md, agents/skills/execute-plan/implementation-loop.md, agents/skills/execute-plan/archive-and-cleanup.md, agents/skills/execute-plan/runtime-contract.md, agents/skills/plans/SKILL.md, agents/skills/plans/phase-0-placement.md, agents/skills/plans/handoff-and-done.md, agents/skills/done/SKILL.md, agents/skills/receiving-review/SKILL.md, agents/skills/receiving-review/capture-hygiene-scan.md, agents/skills/review-agents/security.md, agents/skills/github-pr-workflow/SKILL.md, agents/skills/doing-code-review/SKILL.md, scripts/skill_text_budget_caps.json, scripts/test_execute_plan_worktree_bootstrap.py, scripts/test_linked_sync_instruction_contract.py, scripts/test_harness_policy_contract.py, scripts/test_quota_wall_doctrine.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md
Cause evidence: docs/history/backlog/2026-12-08-config-specific-instructions-pollute-session-context.md
Plan review record: the review series .ai-playbook/reviews/2026-12-08-plan-review-config-specific-instruction-loading-r*.md
Execution budget: 5.0h total, largest task 1.0h
Executed: yes (ac64c3d6c023342de2a9f62597092e6ca7501d5b)

## Terms

- **Configuration choice**: a project setting in `.ai-playbook/facts.md` whose value selects one of several supported behavior branches.
- **Generic session guidance**: root instructions loaded for every session (`AGENTS.md` and `docs/AGENTS.md`), regardless of task or project setting.
- **Workflow entry module**: a skill router or phase module loaded for every target setting before configuration branching.
- **Choice-neutral resolver**: a short shared rule that reads a setting, applies absent-key defaults, and dispatches to the matching conditional module without carrying unselected branch prose.
- **Conditional detail module**: a Markdown file loaded on demand only after a session resolves the matching setting value.
- **Load-on-dispatch**: the existing pattern in `execute-plan/SKILL.md` and `plans/SKILL.md` that loads a sibling module only when its step fires.
- **Absent-key default**: the documented fallback behavior when `.ai-playbook/facts.md` or a specific setting key is missing.
- **Shared safety requirement**: an invariant that guards against destructive or unauthorized actions regardless of the chosen setting value.
- **Pin suite**: a test under `scripts/test_*.py` that asserts exact prose spans, headings, or recipes in skill and instruction files.
- **Caps table**: `scripts/skill_text_budget_caps.json`, which records byte-budget caps for every Markdown file under `agents/skills/`.
- **Shared docs directory**: `projects/.ai-playbook/` (resolved via `shared_docs_dir` from `user_facts_path`), the on-demand directory for cross-project engineering guidelines and profile modules.
- **Held-root witness**: a live-run record (execution manifest, authoring branch or checkpoint commit, recent requirements buffer, or maintenance child entry) proving another session currently owns the primary checkout.
- **Plan lane**: a `plans` authoring workflow or `execute-plan` execution workflow, whose absent-key placement default is `worktrees`.
- **Survey-only**: the fail-closed `maintenance` posture when `project_type` is absent or unconfirmed, surveying backlog state without dispatching work lanes.
- **Owning repository**: the repository where a defect or backlog finding originated and where its project-specific identifiers remain actionable.
- **Foreign-origin**: a finding or backlog item recorded into a repository other than its owning repository, requiring identifier scrubbing before capture.
- **Active-plan referral**: a request from an in-flight `execute-plan` run to amend its active plan inside that run's existing branch and placement root.
- **Learn-blocked recovery**: the `done/SKILL.md` Step 1 stop-and-remediate instructions triggered when the user lessons corpus fails its validator.
- **Guideline Pack**: the per-worker list of shared guideline paths and section hints assembled by `doing-code-review` Step 2.5 for review workers.
- **Standing maintenance authorization**: pre-approved unattended decision-making under the maintenance directive, used when no operator is present for interactive decision questions.
- **Fail closed**: stopping or taking the safer conservative posture when a required setting, file, or check is missing, unreadable, or ambiguous, instead of skipping the protection.
- **Layer 2**: a repository's durable architecture and design documentation layer maintained alongside code changes.

## Why

Every session today loads instructions for unselected configuration values alongside active rules in `AGENTS.md`, `docs/AGENTS.md`, `worktree-first.md`, and workflow entry modules.
The cause is structural: existing load-on-dispatch modules split by workflow phase, not by resolved project configuration values.
Separating choice-specific branches into conditional detail modules removes unrelated context while preserving one canonical home for shared resolvers and safety rules.

## Gist & Examples

TLDR: separate configuration-specific instructions into conditional load-on-dispatch modules so sessions load only the branch matching their resolved project settings (driving force: token-usage + efficiency).

**Before (today):** a session in a `worktree_policy = "primary"`, `test_suite_policy = "full-before-final"`, `project_type = "company"` project loads `AGENTS.md`, `docs/AGENTS.md`, and `worktree-first.md`.
Every turn reads `worktrees` lifecycle recipes, `focused-never-full` runner prose, pet-project threat deferrals, and public-pet artifact rules that do not apply.
Likewise, a session in this repository (`worktree_policy = "worktrees"`, `test_suite_policy = "focused-never-full"`, `project_type = "pet"`, `artifact_visibility = "private"`) loads `primary` held-root witnesses, Step 0.2 persisted-primary branch choice, `full-before-final` suite timing, and the five-step public capture-hygiene scan procedure on every workflow entry.

**After (this plan):** `AGENTS.md`, `docs/AGENTS.md`, and workflow entry modules carry only shared safety requirements and choice-neutral resolvers.
After reading `.ai-playbook/facts.md` and project guidance, the session loads only the conditional detail module for each resolved setting.
A `worktrees` session loads `placement-worktrees.md` and never loads `placement-primary.md`.
A `focused-never-full` run loads `suite-policy-focused-never-full.md` and never loads `suite-policy-full-before-final.md`.
A `company` session loads `{shared_docs_dir}/profile-company.md` and skips `profile-pet.md`.
A `private` owning-repository backlog capture records the skip verdict without loading `capture-hygiene-scan.md`.

**Edge cases:**
- Missing `.ai-playbook/facts.md` or absent `worktree_policy`: resolver keeps documented consumer defaults (ordinary work loads `placement-primary.md`; plan lanes load `placement-worktrees.md`).
- Absent `test_suite_policy`: `run-setup.md` falls back to target-attributed test guidance; absent, conflicting, or unrecognized values stand down unresolvable without loading either suite module.
- Absent or unconfirmed `project_type`: fails closed without loading `profile-pet.md` or `profile-company.md` (unless a non-`company` personal-profile project explicitly declares `security-hardening` in `deferred_classes`, which loads `profile-pet.md` in `security.md` and `doing-code-review`); local-only remote safety, full security checks, and `done` sensitive-data sweep rules remain active, while `maintenance` stays `survey-only`.
- Unset or unreadable `shared_docs_dir` (or missing resolved `profile-pet.md` or `profile-company.md`) in a consumer repository: skills fail closed to local-only remote posture and full security checks without inventing paths; in `receiving-review/SKILL.md`, a confirmed `company` or `pet` project whose profile file cannot be resolved fails closed by surfacing security or correctness deferral or fold dispositions to the user (recording `returned-for-ask (held pending until the user decides)` in non-interactive runs) rather than falling back to `undeclared` (missing, invalid, or unconfirmed `project_type` still resolves to `undeclared` with neither consultation).
- Absent, malformed, or foreign-origin `artifact_visibility`: fails closed to strict scanning by loading `capture-hygiene-scan.md`; only a confirmed `private` owning repository skips backlog capture scanning, while `done` landing sweep rules live in `done/SKILL.md` Step 2 for every project type.
- Non-ai-playbook consumer project structures: conditional modules preserve path-key resolution from target `.ai-playbook/facts.md` and `user_facts_path` (`shared_docs_dir`) and never infer behavior from a setting name or this repository's layout.

### Configuration-choice migration map

| Configuration key | Supported values | Absent-key default | Choice-neutral resolver home | Conditional detail modules | Other consumers / disposition |
|---|---|---|---|---|---|
| `worktree_policy` (+ `worktree_root`) | `worktrees`, `primary` | Ordinary work: `primary`; plan lanes: `worktrees` (`worktree_root` falls back to sibling of primary checkout) | `agents/skills/execute-plan/worktree-first.md` (including moved-section index) | `agents/skills/execute-plan/placement-worktrees.md` *(new)*, `agents/skills/execute-plan/placement-primary.md` *(new)* | `AGENTS.md`, `docs/AGENTS.md:73`, `execute-plan/{SKILL.md,invocation-and-orchestration.md,run-setup.md,archive-and-cleanup.md,runtime-contract.md}`, `plans/{SKILL.md,phase-0-placement.md,handoff-and-done.md}`, `done/SKILL.md`, `receiving-review/SKILL.md:456` slimmed; `docs-branch` stays policy-agnostic; `bootstrap-ai-playbook` keeps interview options; `read-only-verification-lane.md` and `maintenance/*.md` resolve moved headings via `worktree-first.md`; short inline summaries in `execute-plan/{launch-rules-and-gates.md,recovery-and-integration.md}`, `execute-plan-stack/SKILL.md`, `plans/{plan-lifecycle.md,integration-points.md}`, `learn/SKILL.md:60`, `learn/step-1-extract.md`, `investigate/SKILL.md`, `doing-code-review/SKILL.md:771` deferred out of scope |
| `test_suite_policy` | `focused-never-full`, `full-before-final` | Target-attributed test-guidance fallback; missing/conflicting/unrecognized stops unresolvable | `agents/skills/execute-plan/run-setup.md` (`Suite policy resolution`) | `agents/skills/execute-plan/suite-policy-focused-never-full.md` *(new)*, `agents/skills/execute-plan/suite-policy-full-before-final.md` *(new)* | `AGENTS.md:65` (keeping `README.md` / `mise.toml` as repo-local runner owners), `execute-plan/{SKILL.md,implementation-loop.md,runtime-contract.md}` slimmed; `coding_guidelines.md` §44 stays on-demand reference; `tdd-guide/SKILL.md:84` already choice-neutral; short inline references in `execute-plan-stack/SKILL.md`, `execute-plan/agent-logs.md`, `execute-plan/subagent-prompts.md` deferred out of scope |
| `project_type` (+ `priority_order`, `deferred_classes`) | `pet`, `company` (`priority_order` ranked list; `deferred_classes` slug list) | `undeclared`: §64 ordering, `[formal-hardening]`, fail-closed remote & security posture, `maintenance` `survey-only` | `docs/AGENTS.md` (Context loading policy, Shared guidelines index, shared safety guards), `agents/skills/receiving-review/SKILL.md` (`Triage class (real vs formal)`), `agents/skills/doing-code-review/SKILL.md` (Step 2.5 Guideline Pack) | `projects/.ai-playbook/profile-pet.md` *(new)*, `projects/.ai-playbook/profile-company.md` *(new)* (resolved via `shared_docs_dir`) | `projects/.ai-playbook/agent_workflow_guidelines.md` §64/§68 operational bodies moved to profile modules (leaving one-line pointers + schema/principles/witnesses); `review-agents/security.md:5-7` & `github-pr-workflow/SKILL.md:17-23,245` slimmed; `maintenance/SKILL.md:36` keeps shared fail-closed guard; `implementation-loop.md:124-131` (company Layer 2 upkeep checkpoint) and `execute-plan-stack/SKILL.md:14` deferred out of scope |
| `artifact_visibility` | `public`, `private` (case-insensitive; pet-only interview surface) | Strict scan for `public`, absent, malformed, or unrecognized; company uses company docs | `agents/skills/done/SKILL.md` (Step 2 cross-profile landing-sweep contract), `agents/skills/receiving-review/SKILL.md` (`Backlog capture for valid findings not fixed in scope` visibility resolver), `docs/AGENTS.md:80` (pointer) | `agents/skills/receiving-review/capture-hygiene-scan.md` *(new)* (loaded for every non-private-owner destination); `projects/.ai-playbook/profile-pet.md` (pet `public` synthetic-data/PII rule) | `docs/AGENTS.md:80` slimmed to pointer; `done/SKILL.md` Step 2 item 3 owns the cross-profile sensitive-data sweep contract for every project type; `bootstrap-ai-playbook` keeps pet-only interview ask |
| `budget_probe_runtime` | `auto` or probe runtime ID | `auto` (omit `--runtime`; `plans/budget-gate.md` takes `budget_skip` on `harness: none`) | `agents/skills/execute-plan/run-setup.md`, `agents/skills/plans/budget-gate.md` | None needed (already inside load-on-dispatch phase modules; scalar override) | Inventoried clean; no always-on pollution |
| `recurring_tasks_dir` | Path or absent | Absent: Step 1 registry consult and Step 7 measurement task are inert | `agents/skills/maintenance/SKILL.md`, `agents/skills/maintenance/survey-arms.md` | None needed (already inside maintenance-only modules; binary presence toggle) | Inventoried clean; no always-on pollution |
| Path, list & scalar keys (`base_branch`, `*_dir`, `*_path`, `github_review_team`, `budget_pause_*`, `context_budget_tokens`, `docs_tmp_drain_arms`, `review_large_diff_bytes`, `pr_size_*`, `session_rem_window_hours`, `*_days`, `*_hours`) | Project path, branch, slug, list, or number | Documented per-key fallback or bootstrap interview | `agents/skills/bootstrap-ai-playbook/SKILL.md` & owning skill Configuration tables | None needed (value substitution or threshold tuning, not multi-branch prose) | Inventoried clean; out of extraction scope |

## Outcome

Sessions load only shared safety rules, choice-neutral resolvers, and the detail modules that match the active project's resolved configuration settings.

- Always-on files (`AGENTS.md`, `docs/AGENTS.md`) drop unselected prose for `worktree_policy`, `test_suite_policy`, `project_type`, and `artifact_visibility`.
- Workflow entry modules (`worktree-first.md`, `run-setup.md`, `implementation-loop.md`, `archive-and-cleanup.md`, `runtime-contract.md`, `phase-0-placement.md`, `handoff-and-done.md`, `done/SKILL.md`, `receiving-review/SKILL.md`, `review-agents/security.md`, `github-pr-workflow/SKILL.md`, `doing-code-review/SKILL.md`) dispatch to seven conditional detail modules with zero duplicated branch prose (and `done/SKILL.md` Step 2 owns the cross-profile sensitive-data sweep contract).
- Every supported setting value, absent-key default, pinned safety contract, and non-ai-playbook project layout preserves its existing behavior.

Gate delta: adds conditional module-loading routing sentences across the listed resolvers (no new parser, validator, runtime gate, or blocking check); witness is the operator-answered scope approval `docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md`; expected catch frequency is every session loading an inapplicable configuration branch (one operator-reported witness); false-positive cost is a selected module omitting a required rule, bounded by the migration map and per-branch reachability checks; review date 2027-03-08.

Follow-up disposition: if execution uncovers an unlisted configuration branch outside the declared Review Scope, capture it as a durable backlog row under `docs/history/backlog/` with a ready-to-dispatch prompt or record a rejected disposition with ruling evidence in the archived plan's disposition section before archive.

## Assumptions

- assume `agents/skills/execute-plan/worktree-first.md` remains the single canonical entry point for all referencing files across `AGENTS.md`, `agents/`, and `scripts/`, dispatching to sibling `placement-worktrees.md` and `placement-primary.md` and listing moved section names in its dispatch table; basis: simpler-design comparison against renaming `worktree-first.md` (zero churn across out-of-scope templates while removing unselected branch prose).
- assume `project_type` profile branches live once in `projects/.ai-playbook/profile-pet.md` and `projects/.ai-playbook/profile-company.md` resolved via `shared_docs_dir` (with `agent_workflow_guidelines.md` §64/§68 pointing there and `doing-code-review/SKILL.md` Step 2.5 attaching the matching profile module to the Guideline Pack), while `receiving-review`'s five-step public/foreign scan procedure lives in `agents/skills/receiving-review/capture-hygiene-scan.md` and `done`'s cross-profile sensitive-data sweep contract lives in `agents/skills/done/SKILL.md` Step 2 item 3; basis: single-source-of-truth rule, `docs/AGENTS.md` Guideline homes (`shared_docs_dir`), and cross-profile reachability for `company` and `undeclared` sessions.
- assume `test_suite_policy` conditional modules live beside `execute-plan/run-setup.md` as runner-agnostic `suite-policy-focused-never-full.md` and `suite-policy-full-before-final.md`; basis: `run-setup.md` already owns `Suite policy resolution`, `execute-plan` uses sibling load-on-dispatch modules, and the operator prompt explicitly requires separating `test_suite_policy` branches out of generic and workflow entry modules (`README.md` and `mise.toml` remain sole owners of `ai-playbook`'s local `mise run test:required` timeouts).
- assume `agents/skills/done/SKILL.md` stays a single file with no sibling module files under `agents/skills/done/` and keeps its canonical `land_squash.sh land` + `--test-cmd` spine reference; basis: `scripts/test_done_router_dispatch.py` forbids `step-*.md` modules under `done/` and pins `SPINE_INVOCATIONS`.
- assume `scripts/skill_text_budget_caps.json` seeds caps for all five new Markdown files under `agents/skills/` (`placement-worktrees.md`, `placement-primary.md`, `suite-policy-focused-never-full.md`, `suite-policy-full-before-final.md`, `capture-hygiene-scan.md`), while `projects/.ai-playbook/profile-*.md` sits outside `agents/skills/`; basis: `scripts/skill_text_budget.py` walks `agents/skills/*/[A-Za-z]*.md`.
- assume the sibling overlap with `2026-12-08-main-checkout-placement-clarification.md` is re-anchored on its landed form (`539fce943` on `main@db8f44108`), keeping both newly landed choice-neutral guards inline (`AGENTS.md:76`'s `## Informed overrides` placement waiver clause and `worktree-first.md:22`'s three-sentence ambiguous-location clarification and `## Informed overrides` guard); basis: verified via `git diff 3475defe4..db8f44108` across all 30 scoped files (only `AGENTS.md` and `worktree-first.md` changed; zero new pin suites added).

Decision points requiring a grill: module boundary for `project_type` and `artifact_visibility` set to single-source `projects/.ai-playbook/profile-pet.md` plus `profile-company.md` (resolved via `shared_docs_dir`, wired in `doing-code-review` Step 2.5, with `agent_workflow_guidelines.md` §64/§68 pointing there), `agents/skills/done/SKILL.md` Step 2 for the cross-profile sensitive-data sweep contract, and `agents/skills/receiving-review/capture-hygiene-scan.md` for backlog capture scanning, standing maintenance authorization, 2026-12-08, Task 4; placement and whole-skill pin-suite updates retarget worktrees-only pins in `scripts/test_execute_plan_worktree_bootstrap.py` and `scripts/test_linked_sync_instruction_contract.py` to `placement-worktrees.md` and register the four new `execute-plan` modules in `scripts/test_harness_policy_contract.py` (`REPO_SKILL_SURFACES`) and `scripts/test_quota_wall_doctrine.py` (`EXEC_CORPUS`), standing maintenance authorization, 2026-12-08, Tasks 1 through 3; migration map lives in this plan rather than adding a new `docs/maintenance/` file, standing maintenance authorization, 2026-12-08, Gist & Examples.

## Standing constraints

- Add no parser, validator, runtime gate, or tagged-block filter (forbidden by `docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md`).
- Preserve every supported setting value, every absent-key default, and compatibility with consumer repositories whose layout differs from this repository; never infer behavior from a setting name alone and never leak repo-local runner commands (`mise run test:required`) into shared skills.
- Keep shared safety requirements inline in their canonical homes, including the `## Informed overrides` placement waiver clause in `AGENTS.md:76` and the three-sentence ambiguous-location clarification and `## Informed overrides` guard in `worktree-first.md:22` (landed in `539fce943`), `"agents work locally only"` in `docs/AGENTS.md` (`test_harness_policy_contract.py`), `"still requires explicit user instruction"` in `invocation-and-orchestration.md`, active-plan referral sentences in `phase-0-placement.md` (`test_execute_plan_referral_contract.py`), Step 1 learn-blocked recovery in `done/SKILL.md` (`test_lessons_recovery_contract.py`), `SPINE_INVOCATIONS` in `done/SKILL.md` (`test_done_router_dispatch.py`), and `Shared-skill consumer defects` in `receiving-review/SKILL.md`.
- Every new file under `agents/skills/` gets a cap entry in `scripts/skill_text_budget_caps.json` in the same task commit so `scripts/skill_text_budget.py --check` reports `0 caps gap(s)` and `0 ceiling breach(es)`.
- Every new and edited file must remain free of em dashes (U+2014), pass `bash scripts/scan-public-hygiene.sh`, and keep `agents/skills/review-agents/` free of stack tokens (`scripts/check_review_agent_portability.py`).
- Every newly created Markdown module must pass `scripts/check_sentence_length.py` with exit 0 (plain technical English, sentences at most 25 words).

## Evaluation Criteria

**Quality dimensions:**
- Context isolation (token-usage): generic files (`AGENTS.md`, `docs/AGENTS.md`) and scoped workflow entry modules contain zero inline unselected branch procedures for `worktree_policy`, `test_suite_policy`, `project_type`, or `artifact_visibility`.
- Reachability and completeness (correctness): every resolver explicitly names and links every supported conditional module (including `shared_docs_dir` resolution and `doing-code-review` Guideline Pack attachment), every absent-key default stays documented in its resolver, and the cross-profile `done` sensitive-data sweep contract remains reachable for every project type.
- Contract safety (regression): all affected pin suites, portability checks, tests in `scripts/test_review_agent_doors.py`, byte-budget checks, description-length checks, instruction-size checks, em-dash scans, and public-hygiene scans pass.
- Non-duplication and readability (maintainability): moved rules exist in one canonical module without duplicate copies in resolvers or `agent_workflow_guidelines.md` §64/§68, and all seven new modules pass `scripts/check_sentence_length.py` cleanly.

**Done when:**
- All seven conditional modules exist on disk, are reachable from their resolvers (including `shared_docs_dir` + Guideline Pack wiring), satisfy every moved-content invariant check, and pass `scripts/check_sentence_length.py` with exit 0.
- Whitespace-normalized negative sweeps in `## Validation Commands` confirm unselected branch procedures are removed from `AGENTS.md`, `docs/AGENTS.md`, `projects/.ai-playbook/agent_workflow_guidelines.md`, `worktree-first.md`, `phase-0-placement.md`, `implementation-loop.md`, `runtime-contract.md`, `done/SKILL.md`, `receiving-review/SKILL.md`, `review-agents/security.md`, `github-pr-workflow/SKILL.md`, and `doing-code-review/SKILL.md`.
- All 10 focused pin suites (`test_execute_plan_worktree_bootstrap.py`, `test_linked_sync_instruction_contract.py`, `test_execute_plan_referral_contract.py`, `test_harness_policy_contract.py`, `test_done_router_dispatch.py`, `test_lessons_recovery_contract.py`, `test_quota_wall_doctrine.py`, `test_docs_branch_sync.py`, `test_review_agent_doors.py`, `test_check_review_agent_portability.py`) pass with fresh output.
- `scripts/check_review_agent_portability.py`, `scripts/skill_text_budget.py --check` (`0 caps gap(s)`, `0 ceiling breach(es)`), `scripts/check_skill_description_length.py` (including trimmed `github-pr-workflow/SKILL.md`), `INSTRUCTION_FILES="AGENTS.md docs/AGENTS.md" bash scripts/check-instruction-size.sh`, `CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file <all 30 scoped files>`, `bash scripts/scan-public-hygiene.sh`, and `scripts/skill_text_duplication.py --top 500 <all 25 scoped Markdown files>` all pass.

**Ship when:**
- Routine repository completion (`none`): evidence owner is the executing session; closure condition is all Done-when checks passing on the landed commit, evidenced by Tasks 1 through 5 validation outputs.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `AGENTS.md` (Task 2, Task 3, Task 5)
- `docs/AGENTS.md` (Task 2, Task 4, Task 5)
- `projects/.ai-playbook/agent_workflow_guidelines.md` (Task 4)
- `projects/.ai-playbook/profile-pet.md` (Task 4) *(new)*
- `projects/.ai-playbook/profile-company.md` (Task 4) *(new)*
- `agents/skills/execute-plan/worktree-first.md` (Task 1, Task 5)
- `agents/skills/execute-plan/placement-worktrees.md` (Task 1) *(new)*
- `agents/skills/execute-plan/placement-primary.md` (Task 1) *(new)*
- `agents/skills/execute-plan/SKILL.md` (Task 1, Task 3)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 1)
- `agents/skills/execute-plan/run-setup.md` (Task 2, Task 3, Task 5)
- `agents/skills/execute-plan/suite-policy-focused-never-full.md` (Task 3) *(new)*
- `agents/skills/execute-plan/suite-policy-full-before-final.md` (Task 3) *(new)*
- `agents/skills/execute-plan/implementation-loop.md` (Task 3)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 2)
- `agents/skills/execute-plan/runtime-contract.md` (Task 2, Task 3)
- `agents/skills/plans/SKILL.md` (Task 2)
- `agents/skills/plans/phase-0-placement.md` (Task 2)
- `agents/skills/plans/handoff-and-done.md` (Task 2)
- `agents/skills/done/SKILL.md` (Task 2, Task 4)
- `agents/skills/receiving-review/SKILL.md` (Task 4, Task 5)
- `agents/skills/receiving-review/capture-hygiene-scan.md` (Task 4) *(new)*
- `agents/skills/review-agents/security.md` (Task 4)
- `agents/skills/github-pr-workflow/SKILL.md` (Task 4)
- `agents/skills/doing-code-review/SKILL.md` (Task 4)
- `scripts/skill_text_budget_caps.json` (Task 1, Task 3, Task 4)

**Tests:**
- `scripts/test_execute_plan_worktree_bootstrap.py` (Task 1)
- `scripts/test_linked_sync_instruction_contract.py` (Task 1, Task 2)
- `scripts/test_harness_policy_contract.py` (Task 1, Task 3)
- `scripts/test_quota_wall_doctrine.py` (Task 1, Task 3)
- `scripts/test_execute_plan_referral_contract.py` (review-only)
- `scripts/test_done_router_dispatch.py` (review-only)
- `scripts/test_lessons_recovery_contract.py` (review-only)
- `scripts/test_docs_branch_sync.py` (review-only)
- `scripts/test_review_agent_doors.py` (review-only)
- `scripts/test_check_review_agent_portability.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above when causally related to this plan (fixing a stale heading reference or broken pointer caused by moving a branch section, or reconciling a pin test that reads a moved line). Drop unrelated findings with a one-line reason.

**Documentation:** doc-closure in Task 5 sweeps references to moved section headings across `AGENTS.md`, `docs/AGENTS.md`, `projects/.ai-playbook/`, and `agents/skills/` (treating out-of-scope templates whose legacy section names are explicitly indexed in `worktree-first.md`'s dispatch table as resolved in one hop).

**Out of scope; reject unless plan-related:**
- `agents/skills/bootstrap-ai-playbook/SKILL.md`; one-time interactive profile interview must show all choices to the operator (legacy `fallback location rule` reference resolves via `worktree-first.md`'s dispatch table).
- `agents/skills/maintenance/*.md` (including `SKILL.md`, `survey-arms.md`, `decisions.md`, `failure-cap.md`, `guards.md`, and `template-*.md`); `Project-class guard` is a shared fail-closed gate and maintenance payloads stay self-contained (moved `worktree-first.md` section names resolve via `worktree-first.md`'s dispatch table).
- `agents/skills/docs-branch/SKILL.md`; explicitly policy-agnostic and pinned by `scripts/test_docs_branch_sync.py`.
- `agents/skills/execute-plan/read-only-verification-lane.md`; already loaded only when a plan has zero `Files:` entries (moved `worktree-first.md` section names resolve via `worktree-first.md`'s dispatch table).
- `projects/.ai-playbook/coding_guidelines.md` and non-§64/§68 sections of `projects/.ai-playbook/agent_workflow_guidelines.md`; already on-demand reference docs.
- Residual short inline configuration summaries in secondary consumers (`agents/skills/execute-plan-stack/SKILL.md`, `agents/skills/execute-plan/agent-logs.md`, `agents/skills/execute-plan/subagent-prompts.md`, `agents/skills/execute-plan/launch-rules-and-gates.md`, `agents/skills/execute-plan/recovery-and-integration.md`, `agents/skills/plans/plan-lifecycle.md`, `agents/skills/plans/integration-points.md`, `agents/skills/learn/SKILL.md:60`, `agents/skills/learn/step-1-extract.md`, `agents/skills/investigate/SKILL.md`, `agents/skills/doing-code-review/SKILL.md:771`, and `agents/skills/execute-plan/implementation-loop.md:124-131` Layer 2 company upkeep checkpoint); cataloged in the Migration Map and intentionally deferred from this extraction pass.

## Design Invariants (CR Guard)

- **Single canonical owner (2026-09-28 consolidation invariant):** shared rules live once in the choice-neutral resolver (`worktree-first.md` including the ambiguous-location clarification and `## Informed overrides` guard from `539fce943` plus the shared unlanded-plan `cherry-pick` remedy and `operator-provided input` contract, `run-setup.md`, choice-neutral intermediate stack-task whole-inventory surfacing in `implementation-loop.md`/`runtime-contract.md`, `AGENTS.md:76` keeping the `## Informed overrides` placement waiver clause, `docs/AGENTS.md`, `done/SKILL.md` Step 2, `receiving-review/SKILL.md`); each branch rule lives once in its conditional module with zero duplicated procedures across levels (including `agent_workflow_guidelines.md` §64/§68 delegating per-profile operational lists to `profile-pet.md` and `profile-company.md`).
- **Worktrees placement completeness:** `placement-worktrees.md` preserves `## Lifecycle` steps 1 through 6, `## Provisioned-worktree adoption`, worktrees-only gitignored `## Transfer-in implementation` (`worktree-first.md:36-46`), `## Transfer-out-and-deletion implementation`, all three worktrees-only fail-closed stand-downs (`worktree creation failure`, transfer-out verification failure keeping the worktree and its branch, and `stopped landing`), Phase 4 `Park-time record filing` pause-committed follow-up disposition (`archive-and-cleanup.md:5`), and `done` Step 3 worktrees landing and merge-lock rules.
- **Primary placement completeness (2026-10-10 and current on-disk policy):** `placement-primary.md` preserves the clean-tree precondition, all four live-run held-root witnesses (`execute-plan` manifest without stamp decay, `plans` `children[]`/2h `wip:`, `plans` `{tmp_dir}/plan-requirements-<slug>.md` two-hour recency before non-`wip:` closeout, `maintenance` `children[]`), the `not done-lock.sh` boundary, claimed-branch checkout and pre-proceed HEAD verification, Phase 4 `parked-run filing note` materialization obligation before `pre_archive_receipt` refresh (`archive-and-cleanup.md:5`), commit-and-report kept-branch closeout, no `land_squash.sh` invocation, `--skip-worktree-checks` continuity probe flag, and plans Step 0.2 persisted-primary branch choice.
- **Cross-profile safety reachability:** `done` landing sweep sensitive-data scan rules live in `agents/skills/done/SKILL.md` Step 2 item 3 so `pet`, `company`, and `undeclared` repositories all retain both the `artifact_visibility = "private"` content-arm skip and the always-on commit-attribution and skills-repo hygiene scans; skills resolve `profile-pet.md` and `profile-company.md` via `shared_docs_dir` from `user_facts_path` and fail closed if unset or unreadable (including `receiving-review` surfacing confirmed-profile security or correctness dispositions instead of falling back to `undeclared`); `doing-code-review` Step 2.5 attaches the matching profile module to the Guideline Pack and §4.9.1 scans for `profile-pet|profile-company` before posting PR comments.
- **Pinned safety and router contracts:** `"The operator may waive this placement default only through Informed overrides."` stays in `AGENTS.md:76` and the three-sentence ambiguous-location clarification / `Informed overrides` guard stays in `worktree-first.md:22`; `"agents work locally only"` stays in `docs/AGENTS.md` (`test_harness_policy_contract.py`); active-plan referral clauses stay in `phase-0-placement.md` (`test_execute_plan_referral_contract.py`); `done/SKILL.md` stays a single file under 400 lines keeping `land_squash.sh land`, `--test-cmd`, and Step 1 learn-blocked recovery (`test_done_router_dispatch.py`, `test_lessons_recovery_contract.py`); `REPO_SKILL_SURFACES` and `EXEC_CORPUS` include all four newly split `execute-plan` modules.
- **No added enforcement machinery:** no new parser, validator, hook, or gate script is introduced; conditional loading reuses existing Markdown load-on-dispatch conventions.

## Validation Commands

Validation preamble (baseline provenance re-measured 2026-12-08 on `main@db8f44108`, after `539fce943`):
- Focused pin suites baseline (10 suites, 156 passed, 58 subtests passed): 61 passed, 26 subtests passed across `test_execute_plan_worktree_bootstrap.py`, `test_linked_sync_instruction_contract.py`, `test_execute_plan_referral_contract.py`, `test_harness_policy_contract.py`, `test_review_agent_doors.py`, `test_check_review_agent_portability.py`; 90 passed, 32 subtests passed across `test_lessons_recovery_contract.py`, `test_quota_wall_doctrine.py`, `test_docs_branch_sync.py`; 5 passed in `test_done_router_dispatch.py`.
- Skill description-length baseline: `scripts/check_skill_description_length.py` exits 1 on `main@db8f44108` because `agents/skills/github-pr-workflow/SKILL.md` has folded description `1056 > 1024`; Task 2 scopes its check to Task 2's touched `SKILL.md` files, and Task 4 trims `github-pr-workflow/SKILL.md` to `<= 950` chars so repo-wide validation flips GREEN at Tasks 4 and 5.
- Em-dash baseline: exit 0 on every pre-existing scoped edited file.
- Sentence-length baseline: all pre-existing scoped edited Markdown files except `handoff-and-done.md` exit 1 on pre-existing sentences over 25 words; therefore `check_sentence_length.py` gates exit 0 on the 7 newly created modules only (pre-existing edited files introduce zero net-new >25-word sentences).
- Negative sweeps below fire RED on `main@db8f44108` before implementation and flip GREEN once Tasks 1 through 4 land.

```bash
REPO="$(git rev-parse --show-toplevel)"
(
  cd "$REPO"

  expect_no_match() {
    local pat="$1"; shift
    local f norm
    for f in "$@"; do
      test -f "$f" || { echo "MISSING FILE FOR NEGATIVE SWEEP: $f" >&2; exit 1; }
      norm="$(tr '\n' ' ' < "$f" | tr -s ' ')"
      if printf '%s\n' "$norm" | grep -qF -- "$pat"; then
        echo "FORBIDDEN MATCH ($pat) IN $f" >&2
        exit 1
      fi
    done
  }

  NEW_MODULES=(
    "agents/skills/execute-plan/placement-worktrees.md"
    "agents/skills/execute-plan/placement-primary.md"
    "agents/skills/execute-plan/suite-policy-focused-never-full.md"
    "agents/skills/execute-plan/suite-policy-full-before-final.md"
    "projects/.ai-playbook/profile-pet.md"
    "projects/.ai-playbook/profile-company.md"
    "agents/skills/receiving-review/capture-hygiene-scan.md"
  )

  # 1. Every new conditional module exists and passes sentence-length check.
  for f in "${NEW_MODULES[@]}"; do
    test -f "$f" || { echo "missing module: $f" >&2; exit 1; }
  done
  scripts/py_guard.sh python3 scripts/check_sentence_length.py "${NEW_MODULES[@]}" || exit 1

  # 2. Reachability: every canonical resolver names every supported conditional branch module.
  grep -qF "placement-worktrees.md" agents/skills/execute-plan/worktree-first.md || { echo "worktree-first missing placement-worktrees link" >&2; exit 1; }
  grep -qF "placement-primary.md" agents/skills/execute-plan/worktree-first.md || { echo "worktree-first missing placement-primary link" >&2; exit 1; }
  grep -qF "placement-primary.md" agents/skills/plans/phase-0-placement.md || { echo "phase-0-placement missing placement-primary link" >&2; exit 1; }
  grep -qF "run-setup.md" AGENTS.md || { echo "AGENTS.md missing run-setup link" >&2; exit 1; }
  grep -qF "suite-policy-focused-never-full.md" agents/skills/execute-plan/run-setup.md || { echo "run-setup missing focused-never-full link" >&2; exit 1; }
  grep -qF "suite-policy-full-before-final.md" agents/skills/execute-plan/run-setup.md || { echo "run-setup missing full-before-final link" >&2; exit 1; }
  grep -qF "run-setup.md" agents/skills/execute-plan/runtime-contract.md || { echo "runtime-contract missing run-setup link" >&2; exit 1; }
  grep -qF "done/SKILL.md" docs/AGENTS.md || { echo "docs/AGENTS.md missing done/SKILL.md pointer" >&2; exit 1; }
  grep -qF "profile-pet.md" docs/AGENTS.md || { echo "docs/AGENTS.md missing profile-pet link" >&2; exit 1; }
  grep -qF "profile-company.md" docs/AGENTS.md || { echo "docs/AGENTS.md missing profile-company link" >&2; exit 1; }
  grep -qF "profile-pet.md" projects/.ai-playbook/agent_workflow_guidelines.md || { echo "agent_workflow_guidelines missing profile-pet link" >&2; exit 1; }
  grep -qF "profile-company.md" projects/.ai-playbook/agent_workflow_guidelines.md || { echo "agent_workflow_guidelines missing profile-company link" >&2; exit 1; }
  grep -qF "capture-hygiene-scan.md" agents/skills/receiving-review/SKILL.md || { echo "receiving-review missing capture-hygiene-scan link" >&2; exit 1; }
  grep -qF "profile-pet.md" agents/skills/receiving-review/SKILL.md || { echo "receiving-review missing profile-pet link" >&2; exit 1; }
  grep -qF "profile-company.md" agents/skills/receiving-review/SKILL.md || { echo "receiving-review missing profile-company link" >&2; exit 1; }
  grep -qF "shared_docs_dir" agents/skills/receiving-review/SKILL.md || { echo "receiving-review missing shared_docs_dir resolution" >&2; exit 1; }
  grep -qF "profile-pet.md" agents/skills/review-agents/security.md || { echo "security.md missing profile-pet link" >&2; exit 1; }
  grep -qF "shared_docs_dir" agents/skills/review-agents/security.md || { echo "security.md missing shared_docs_dir resolution" >&2; exit 1; }
  grep -qF "profile-pet.md" agents/skills/github-pr-workflow/SKILL.md || { echo "github-pr-workflow missing profile-pet link" >&2; exit 1; }
  grep -qF "profile-company.md" agents/skills/github-pr-workflow/SKILL.md || { echo "github-pr-workflow missing profile-company link" >&2; exit 1; }
  grep -qF "shared_docs_dir" agents/skills/github-pr-workflow/SKILL.md || { echo "github-pr-workflow missing shared_docs_dir resolution" >&2; exit 1; }
  grep -qF "profile-pet.md" agents/skills/doing-code-review/SKILL.md || { echo "doing-code-review missing profile-pet link" >&2; exit 1; }
  grep -qF "profile-company.md" agents/skills/doing-code-review/SKILL.md || { echo "doing-code-review missing profile-company link" >&2; exit 1; }
  grep -qF "security-hardening" agents/skills/doing-code-review/SKILL.md || { echo "doing-code-review missing personal-profile security-hardening trigger" >&2; exit 1; }

  # 3. Unselected branch prose removed from generic and entry modules (all verified RED on base).
  expect_no_match "mise run test:required" AGENTS.md agents/skills/execute-plan/suite-policy-full-before-final.md
  expect_no_match "runs the full inventory at the final boundary" AGENTS.md
  expect_no_match "worktrees is the default (own worktree and branch" AGENTS.md
  expect_no_match "primary uses the primary checkout on the run's task branch" AGENTS.md
  expect_no_match "## Lifecycle" agents/skills/execute-plan/worktree-first.md
  expect_no_match "## Provisioned-worktree adoption" agents/skills/execute-plan/worktree-first.md
  expect_no_match "## Transfer-in implementation" agents/skills/execute-plan/worktree-first.md
  expect_no_match "## Transfer-out-and-deletion implementation" agents/skills/execute-plan/worktree-first.md
  expect_no_match "Held-root test (claim step, primary resolution):" agents/skills/execute-plan/worktree-first.md
  expect_no_match "### Step 0.2: Persisted-primary branch choice" agents/skills/plans/phase-0-placement.md
  expect_no_match "LAND_SQUASH_SCRIPT" agents/skills/done/SKILL.md
  expect_no_match "Under the primary resolution, Step 3 follows the commit-and-report closeout" agents/skills/done/SKILL.md
  expect_no_match "A failed run deletes its worktree under the worktrees resolution only after" agents/skills/done/SKILL.md
  expect_no_match 'Under `full-before-final`, run the complete repository-standard suite once' agents/skills/execute-plan/implementation-loop.md
  expect_no_match 'Under `focused-never-full`, run the plan'\''s validation commands' agents/skills/execute-plan/implementation-loop.md
  expect_no_match 'carries the policy'\''s final-boundary obligation under `full-before-final`' agents/skills/execute-plan/implementation-loop.md agents/skills/execute-plan/runtime-contract.md
  expect_no_match 'Suite policy resolution paragraph of `agents/skills/execute-plan/SKILL.md`' agents/skills/execute-plan/runtime-contract.md
  expect_no_match "tracked and shared artifacts must use synthetic data" docs/AGENTS.md
  expect_no_match "skips the sensitive-data content arms exactly when repo facts resolve" docs/AGENTS.md
  expect_no_match "adversarial symlink-swap TOCTOU" docs/AGENTS.md
  expect_no_match "then run the full test suite after conflict resolution" docs/AGENTS.md
  expect_no_match "adversarial symlink-swap TOCTOU races" projects/.ai-playbook/agent_workflow_guidelines.md
  expect_no_match 'Company: `readability, security, efficiency, code quality`.' projects/.ai-playbook/agent_workflow_guidelines.md
  expect_no_match "priority conflicts that would defer security or correctness findings are consulted with the user each time" projects/.ai-playbook/agent_workflow_guidelines.md
  expect_no_match "bash scripts/scan-public-hygiene.sh --files" agents/skills/receiving-review/SKILL.md
  expect_no_match "deferring a security or correctness finding on a company-profile project, or folding one on a personal-profile project" agents/skills/receiving-review/SKILL.md
  expect_no_match "under the worktrees resolution the branch lands with" agents/skills/receiving-review/SKILL.md
  expect_no_match "adversarial TOCTOU symlink swaps" agents/skills/review-agents/security.md
  expect_no_match "fetching needed base/head refs into temporary local refs" agents/skills/github-pr-workflow/SKILL.md
  expect_no_match "For a personal or pet project, use only the checked-out local" agents/skills/github-pr-workflow/SKILL.md
  expect_no_match "remote writes remain operator-only for personal and pet projects" agents/skills/doing-code-review/SKILL.md

  # 4. Moved content and decisive invariants landed in their single canonical conditional modules (and choice-neutral homes).
  grep -qF "waive this placement default only through Informed overrides" AGENTS.md || { echo "AGENTS.md missing Informed overrides placement waiver clause" >&2; exit 1; }
  grep -qF "When user location wording is ambiguous" agents/skills/execute-plan/worktree-first.md || { echo "worktree-first missing ambiguous-location clarification guard" >&2; exit 1; }
  grep -qF "Informed overrides" agents/skills/execute-plan/worktree-first.md || { echo "worktree-first missing Informed overrides guard" >&2; exit 1; }
  grep -qF "cherry-pick" agents/skills/execute-plan/worktree-first.md || { echo "worktree-first missing shared unlanded-plan cherry-pick remedy" >&2; exit 1; }
  grep -qF "operator-provided input" agents/skills/execute-plan/worktree-first.md || { echo "worktree-first missing shared operator-provided input contract" >&2; exit 1; }
  grep -qF "## Lifecycle" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing Lifecycle heading" >&2; exit 1; }
  grep -qF "## Provisioned-worktree adoption" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing Provisioned-worktree adoption" >&2; exit 1; }
  grep -qF "## Transfer-in implementation" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing Transfer-in" >&2; exit 1; }
  grep -qF "## Transfer-out-and-deletion implementation" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing Transfer-out" >&2; exit 1; }
  grep -qF "worktree creation failure" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing creation-failure stand-down" >&2; exit 1; }
  grep -qF "keeps the worktree and its branch" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing transfer-out-failure stand-down" >&2; exit 1; }
  grep -qF "stopped landing" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing stopped-landing stand-down" >&2; exit 1; }
  grep -qF "Park-time record filing" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing Phase 4 pause-committed filing arm" >&2; exit 1; }
  grep -qF "merge-lock" agents/skills/execute-plan/placement-worktrees.md || { echo "placement-worktrees missing merge-lock rule" >&2; exit 1; }
  grep -qF "Held-root test" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing Held-root test" >&2; exit 1; }
  grep -qF "manifest.md" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing execute-plan manifest witness" >&2; exit 1; }
  grep -qF "children[]" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing children[] witness" >&2; exit 1; }
  grep -qF "plan-requirements-" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing plan-requirements 2h recency witness" >&2; exit 1; }
  grep -qF "done-lock.sh" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing non-done-lock.sh boundary" >&2; exit 1; }
  grep -qF "parked-run filing note" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing Phase 4 parked-run filing obligation" >&2; exit 1; }
  grep -qF "pre_archive_receipt" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing pre_archive_receipt refresh timing" >&2; exit 1; }
  grep -qF "land_squash.sh" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing land_squash.sh prohibition" >&2; exit 1; }
  grep -qF "Persisted-primary branch choice" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing Step 0.2 branch choice" >&2; exit 1; }
  grep -qF -- "--skip-worktree-checks" agents/skills/execute-plan/placement-primary.md || { echo "placement-primary missing continuity flag" >&2; exit 1; }
  grep -qF "focused-never-full" agents/skills/execute-plan/suite-policy-focused-never-full.md || { echo "focused suite module missing policy name" >&2; exit 1; }
  grep -qF "full test inventory" agents/skills/execute-plan/suite-policy-focused-never-full.md || { echo "focused suite module missing no-full-inventory rule" >&2; exit 1; }
  grep -qF "full-before-final" agents/skills/execute-plan/suite-policy-full-before-final.md || { echo "full suite module missing policy name" >&2; exit 1; }
  grep -qF "complete repository-standard suite" agents/skills/execute-plan/suite-policy-full-before-final.md || { echo "full suite module missing complete-suite rule" >&2; exit 1; }
  grep -qF "final stack-task" agents/skills/execute-plan/suite-policy-full-before-final.md || { echo "full suite module missing final stack-task boundary rule" >&2; exit 1; }
  grep -qF "incomplete" agents/skills/execute-plan/suite-policy-full-before-final.md || { echo "full suite module missing incomplete-boundary stop rule" >&2; exit 1; }
  grep -qF "artifact_visibility" projects/.ai-playbook/profile-pet.md || { echo "profile-pet missing artifact_visibility" >&2; exit 1; }
  grep -qF "security-hardening" projects/.ai-playbook/profile-pet.md || { echo "profile-pet missing security-hardening deferral" >&2; exit 1; }
  grep -qF "TOCTOU" projects/.ai-playbook/profile-pet.md || { echo "profile-pet missing threat-model boundary" >&2; exit 1; }
  grep -qF "temporary local refs" projects/.ai-playbook/profile-pet.md || { echo "profile-pet missing active-PR stale-ref exception" >&2; exit 1; }
  grep -qF "git fetch" projects/.ai-playbook/profile-company.md || { echo "profile-company missing remote merge rule" >&2; exit 1; }
  grep -qF "formal-hardening" projects/.ai-playbook/profile-company.md || { echo "profile-company missing deferred_classes default" >&2; exit 1; }
  grep -qF "consultation" projects/.ai-playbook/profile-company.md || { echo "profile-company missing consultation rule" >&2; exit 1; }
  grep -qF "scan-public-hygiene.sh --files" agents/skills/receiving-review/capture-hygiene-scan.md || { echo "capture-hygiene-scan missing scan command" >&2; exit 1; }
  grep -qF "OUTCOME: tool_error" agents/skills/receiving-review/capture-hygiene-scan.md || { echo "capture-hygiene-scan missing outcome contract" >&2; exit 1; }
  grep -qF "bootstrap-ai-playbook" agents/skills/receiving-review/capture-hygiene-scan.md || { echo "capture-hygiene-scan missing recovery pass" >&2; exit 1; }
  grep -qF "foreign-origin" agents/skills/receiving-review/capture-hygiene-scan.md || { echo "capture-hygiene-scan missing step-5 scrub" >&2; exit 1; }
  grep -qF "artifact_visibility" agents/skills/done/SKILL.md || { echo "done/SKILL.md missing artifact_visibility sweep clause" >&2; exit 1; }
  grep -qF "any project type" agents/skills/done/SKILL.md || { echo "done/SKILL.md missing cross-profile any-project-type clause" >&2; exit 1; }
  grep -qF "unrecognized" agents/skills/done/SKILL.md || { echo "done/SKILL.md missing strict fallback for unrecognized visibility" >&2; exit 1; }
  grep -qF "commit-message attribution" agents/skills/done/SKILL.md || { echo "done/SKILL.md missing commit-message attribution scan" >&2; exit 1; }
  grep -qF "skills-repository hygiene" agents/skills/done/SKILL.md || { echo "done/SKILL.md missing skills-repository hygiene scan" >&2; exit 1; }
  grep -qF "private included" agents/skills/done/SKILL.md || { echo "done/SKILL.md missing private-included always-on clause" >&2; exit 1; }
  grep -qF "profile-pet|profile-company" agents/skills/doing-code-review/SKILL.md || { echo "doing-code-review §4.9.1 missing profile-pet|profile-company leak scan" >&2; exit 1; }

  # 5. Focused pin suites, portability, doors, byte budget, description cap, instruction size, em-dash, and hygiene.
  PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest \
    scripts/test_execute_plan_worktree_bootstrap.py \
    scripts/test_linked_sync_instruction_contract.py \
    scripts/test_execute_plan_referral_contract.py \
    scripts/test_harness_policy_contract.py \
    scripts/test_done_router_dispatch.py \
    scripts/test_lessons_recovery_contract.py \
    scripts/test_quota_wall_doctrine.py \
    scripts/test_docs_branch_sync.py \
    scripts/test_review_agent_doors.py \
    scripts/test_check_review_agent_portability.py -q || exit 1

  scripts/py_guard.sh python3 scripts/check_review_agent_portability.py || exit 1
  BUDGET_OUT="$(scripts/py_guard.sh python3 scripts/skill_text_budget.py --check)" || { printf '%s\n' "$BUDGET_OUT" >&2; exit 1; }
  printf '%s\n' "$BUDGET_OUT" | grep -qF "0 caps gap(s)" || { printf '%s\n' "$BUDGET_OUT" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/check_skill_description_length.py || exit 1
  INSTRUCTION_FILES="AGENTS.md docs/AGENTS.md" bash scripts/check-instruction-size.sh || exit 1

  ALL_SCOPED=(
    AGENTS.md
    docs/AGENTS.md
    projects/.ai-playbook/agent_workflow_guidelines.md
    projects/.ai-playbook/profile-pet.md
    projects/.ai-playbook/profile-company.md
    agents/skills/execute-plan/worktree-first.md
    agents/skills/execute-plan/placement-worktrees.md
    agents/skills/execute-plan/placement-primary.md
    agents/skills/execute-plan/SKILL.md
    agents/skills/execute-plan/invocation-and-orchestration.md
    agents/skills/execute-plan/run-setup.md
    agents/skills/execute-plan/suite-policy-focused-never-full.md
    agents/skills/execute-plan/suite-policy-full-before-final.md
    agents/skills/execute-plan/implementation-loop.md
    agents/skills/execute-plan/archive-and-cleanup.md
    agents/skills/execute-plan/runtime-contract.md
    agents/skills/plans/SKILL.md
    agents/skills/plans/phase-0-placement.md
    agents/skills/plans/handoff-and-done.md
    agents/skills/done/SKILL.md
    agents/skills/receiving-review/SKILL.md
    agents/skills/receiving-review/capture-hygiene-scan.md
    agents/skills/review-agents/security.md
    agents/skills/github-pr-workflow/SKILL.md
    agents/skills/doing-code-review/SKILL.md
    scripts/skill_text_budget_caps.json
    scripts/test_execute_plan_worktree_bootstrap.py
    scripts/test_linked_sync_instruction_contract.py
    scripts/test_harness_policy_contract.py
    scripts/test_quota_wall_doctrine.py
  )
  CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file "${ALL_SCOPED[@]}" || exit 1
  bash scripts/scan-public-hygiene.sh || exit 1
)
```

### Task 1: Split `worktree_policy` out of `worktree-first.md` into conditional placement modules and update placement and whole-skill pin suites

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/placement-worktrees.md` *(new)*
- `agents/skills/execute-plan/placement-primary.md` *(new)*
- `agents/skills/execute-plan/SKILL.md`
- `agents/skills/execute-plan/invocation-and-orchestration.md`
- `scripts/skill_text_budget_caps.json`
- `scripts/test_execute_plan_worktree_bootstrap.py`
- `scripts/test_linked_sync_instruction_contract.py`
- `scripts/test_harness_policy_contract.py`
- `scripts/test_quota_wall_doctrine.py`

Primary class anchors:
- `WorktreeBootstrapTest` in `scripts/test_execute_plan_worktree_bootstrap.py`
- `LinkedSyncInstructionContractTest` in `scripts/test_linked_sync_instruction_contract.py`

- [x] Create `agents/skills/execute-plan/placement-worktrees.md` carrying all `worktrees`-only rules moved from `worktree-first.md`, `done/SKILL.md`, `run-setup.md`, `archive-and-cleanup.md` (line 5), and `handoff-and-done.md`: `## Lifecycle` steps 1 through 6 (preserving `"The helper's dirty-path refusal still stands at landing."`, `"Transfer the artifacts out and verify"`, and `"after step 5 passes for its artifacts"`), `## Provisioned-worktree adoption`, `## Transfer-in implementation` (worktrees-only gitignored input copy and fenced bash recipe from `worktree-first.md:36-46`; keep lines 48 and 50 in choice-neutral `worktree-first.md`), `## Transfer-out-and-deletion implementation`, the `worktree_root` location rule, all three existing worktrees-only fail-closed stand-downs from `worktree-first.md:60-62` (`worktree creation failure`, transfer-out verification failure that `keeps the worktree and its branch`, and `stopped landing`), Phase 4 worktrees `Park-time record filing` pause-committed follow-up disposition with its `tracked landing path` (`archive-and-cleanup.md:5`), manifest `run_worktree` consultation before creating a second worktree (`run-setup.md:21`), pre-first-write empty worktree and branch removal (`handoff-and-done.md:29`), and the `done` Step 3 worktrees landing rules (`LAND_SQUASH_SCRIPT` override, never hand-releasing another process's merge-lock hold, admission witness `docs/history/questions/answered/2026-11-29-done-landing-run-tail-retirement.md`, and failed-run transfer-verified worktree-removal preserving `"deletes its worktree under the worktrees resolution only after the run's gitignored artifacts are transferred out and verified"` and `"when that transfer cannot be verified, the worktree remains alongside the kept branch"` in `<= 25`-word sentences). Given a session whose resolved `worktree_policy` is `worktrees` (or absent for a plan lane), expects `placement-worktrees.md` to supply the full worktree lifecycle without requiring `placement-primary.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Create `agents/skills/execute-plan/placement-primary.md` carrying all `primary`-only rules moved from `worktree-first.md`, `run-setup.md`, `archive-and-cleanup.md` (line 5), and `phase-0-placement.md`: `Held-root test` with the clean-tree precondition, all four live-run witnesses (`execute-plan` `manifest.md` / `workflow_state` witness without stamp decay, `plans` `children[]` / two-hour `wip:` witness, `plans` `{tmp_dir}/plan-requirements-<slug>.md` two-hour recency witness before any non-`wip:` closeout commit, `maintenance` `children[]` / `failure-cap.md` witness), and the `not done-lock.sh` boundary (`worktree-first.md:22`); claimed-branch checkout in the primary checkout and pre-proceed HEAD branch verification (`run-setup.md:17,19,75`; `phase-0-placement.md:15`); Phase 4 primary `parked-run filing note` materialization obligation before `pre_archive_receipt` refresh (`archive-and-cleanup.md:5`); commit-and-report closeout (keep task branch checked out, report it as normal success, never check out base branch, never invoke `land_squash.sh`, never delete the task branch); continuity probe `--skip-worktree-checks` flag (`run-setup.md:145`); and `Persisted-primary branch choice` (the plans authoring Step 0.2 rule). Given a session whose resolved `worktree_policy` is `primary` (or absent for ordinary work), expects `placement-primary.md` to supply the full primary lifecycle without requiring `placement-worktrees.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim `agents/skills/execute-plan/worktree-first.md` into the choice-neutral canonical resolver keeping `## Terms`, `## Project worktree policy` (read `worktree_policy` from `.ai-playbook/facts.md`; absent-key defaults: ordinary work resolves to `primary`, plan lanes resolve to `worktrees`; keep the three-sentence ambiguous-location clarification and `Informed overrides` guard from `worktree-first.md:22` verbatim: `"When user location wording is ambiguous..."` and `"apply the Informed overrides rule in AGENTS.md"`; direct-to-base writers non-exemption invariant covering investigate entries, backlog capture, learn, and plan checkpoints; conditional dispatch table loading ONLY `agents/skills/execute-plan/placement-worktrees.md` or ONLY `agents/skills/execute-plan/placement-primary.md` and mapping every moved section name: `Lifecycle`, `Provisioned-worktree adoption`, `Transfer-in implementation`, `Transfer-out-and-deletion implementation`, `worktree_root` location rule / `fallback location rule` -> `placement-worktrees.md`, and `Held-root test`, `commit-and-report closeout`, `Persisted-primary branch choice` -> `placement-primary.md`), shared run-input remedies kept inline for both placements (unlanded-plan `cherry-pick` remedy from line 48 and `operator-provided input` contract from line 50), `## Branch naming`, `## Base-branch resolution rule`, shared fail-closed `## Stand-downs (fail closed)` (placement setup failure, branch-claim refusal, unresolvable `base_branch`), and `## Reference contract`. Update `agents/skills/execute-plan/invocation-and-orchestration.md` (`## Worktree-first standard`) and `agents/skills/execute-plan/SKILL.md` to name the conditional dispatch through `worktree-first.md`. Given any caller referencing `worktree-first.md`, expects the resolver to contain zero inline worktrees-only or primary-only procedures while keeping the ambiguous-location / `Informed overrides` guard and shared run-input remedies reachable under both placements and resolving every moved section name in one hop. [class: IMPLEMENTATION_REQUIRED]
- [x] Retarget `WorktreeBootstrapTest` in `scripts/test_execute_plan_worktree_bootstrap.py` to read `agents/skills/execute-plan/placement-worktrees.md` (with a dated `# Re-aimed` comment naming this plan) and tighten `BOOTSTRAP_LEAD_IN` to `"## Transfer-in implementation"` so earlier bash fences (such as `LAND_SQUASH_SCRIPT`) cannot hijack `extract_transfer_in_recipe()`; retarget `LinkedSyncInstructionContractTest` in `scripts/test_linked_sync_instruction_contract.py` so worktrees-lifecycle positive assertions read `placement-worktrees.md` while retired linked-sync negative assertions sweep BOTH `worktree-first.md` and `placement-worktrees.md` (keeping `done/SKILL.md`'s assertion intact until Task 2). Register `agents/skills/execute-plan/placement-worktrees.md` and `agents/skills/execute-plan/placement-primary.md` in `REPO_SKILL_SURFACES` (`scripts/test_harness_policy_contract.py`) and `EXEC_CORPUS` (`scripts/test_quota_wall_doctrine.py`) to keep whole-skill absence sweeps covering the split modules. Given the split placement modules, expects all four suites to fail if a required worktrees rule is dropped or a forbidden clause enters any split file. [class: REPOSITORY_TEST]
- [x] Seed cap entries for `agents/skills/execute-plan/placement-worktrees.md` and `agents/skills/execute-plan/placement-primary.md` in `scripts/skill_text_budget_caps.json` and run focused validation (`test_execute_plan_worktree_bootstrap.py`, `test_linked_sync_instruction_contract.py`, `test_harness_policy_contract.py`, `test_quota_wall_doctrine.py`, `skill_text_budget.py --check` confirming `0 caps gap(s)`, `check_sentence_length.py` on both new modules, em-dash file scan on all Task 1 files, and `scan-public-hygiene.sh`) → expect GREEN. [class: REPOSITORY_TEST]

### Task 2: Slim `worktree_policy` consumers (`AGENTS.md`, `docs/AGENTS.md`, `execute-plan`, `plans`, `done`) to choice-neutral resolvers

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `AGENTS.md`
- `docs/AGENTS.md`
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/plans/SKILL.md`
- `agents/skills/plans/phase-0-placement.md`
- `agents/skills/plans/handoff-and-done.md`
- `agents/skills/done/SKILL.md`
- `scripts/test_linked_sync_instruction_contract.py`

Primary class anchors:
- `LinkedSyncInstructionContractTest` in `scripts/test_linked_sync_instruction_contract.py`

- [x] Slim `AGENTS.md` line 76 and `docs/AGENTS.md` line 73 (`Plans checkpoints`) to choice-neutral placement pointers referencing `agents/skills/execute-plan/worktree-first.md` (load only the matching conditional placement module after resolving `worktree_policy`; absent facts or key keeps consumer defaults; preserve `"The operator may waive this placement default only through Informed overrides."` and the ceremony-record digest citation `development_lessons.md #82` in `AGENTS.md:76`, and preserve the push-authorization sentence in `docs/AGENTS.md:73`). Given a session reading root instructions, expects zero inline descriptions of unselected placement branches while preserving the `Informed overrides` placement waiver clause. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim `agents/skills/execute-plan/run-setup.md` (Phase 0 intro, Step 0.1, Step 0.4 Transfer-in delegating gitignored copy to `placement-worktrees.md` while pointing the missing-plan remedy to `worktree-first.md`'s shared unlanded-plan `cherry-pick` rule, Task branch claim, Configuration `worktree_policy` and `worktree_root` rows, line 128 `lifecycle step 1` pointer, line 145 `--skip-worktree-checks` delegated to `placement-primary.md`, and line 157 `lifecycle step 5` transfer-out pointer), `agents/skills/execute-plan/archive-and-cleanup.md` (Phase 4 line 5 parked-run filing disposition arms delegated to `placement-worktrees.md` and `placement-primary.md`, Phase 5 Success checklist item 6, line 56 `Transfer-out implementation` pointer, line 62 `transfer-out-and-deletion` cross-reference, Worktree closeout, completion report, Queue-drain closeout), and `agents/skills/execute-plan/runtime-contract.md` (Run-level ownership placement and Stack-task registered placement) to choice-neutral steps delegating placement-specific setup, transfer, and closeout mechanics to the loaded placement module (`placement-worktrees.md` or `placement-primary.md` via `worktree-first.md`). Given an `execute-plan` run under either placement, expects entry modules to carry zero duplicated branch prose or stale moved-section citations while keeping every hard gate and manifest identity obligation intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim `agents/skills/plans/phase-0-placement.md` (Phase 0 intro, Step 0.1, Step 0.3 keeping choice-neutral `--cwd <resolved placement root>` plus the session-workspace runtime exception inline, Step 0.4; replace the inline `### Step 0.2: Persisted-primary branch choice` subsection (heading and body) with a one-line conditional pointer to `placement-primary.md` under Step 0.1 while keeping `Active-plan referral placement` byte-compatible with `test_execute_plan_referral_contract.py`), update the Phase 0 router summary in `agents/skills/plans/SKILL.md` line 59, and slim `agents/skills/plans/handoff-and-done.md` (lines 24, 29, 37) to delegate placement-specific landing, empty-worktree stand-down removal, and branch-retention rules to the loaded placement module. Given a `plans` authoring run under either placement, expects zero inline primary-only Step 0.2 prose during a `worktrees` run and all `test_execute_plan_referral_contract.py` assertions green. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim `agents/skills/done/SKILL.md` (keeping one file under 400 lines, slimming its frontmatter `description` parenthetical to `"closing out per the Project worktree policy"`, keeping Step 1 learn-blocked recovery untouched, keeping Step 2 commit discipline and the subagent/worker no-commit boundary from line 50, and keeping Step 3 shared rules including the canonical `land_squash.sh land <task-branch> --test-cmd "<test command>"` reference, choice-neutral `needs-operator: lean-check` A5 `q/<slug>-<date>-<n>` branch handling, directive-join, and docs-branch handoff) so placement-specific landing, transfer-out, worktree removal, and primary commit-and-report closeout delegate to `placement-worktrees.md` or `placement-primary.md` via `worktree-first.md`. Update `LinkedSyncInstructionContractTest.test_done_skill_conditions_failed_run_removal_on_verified_transfer` in `scripts/test_linked_sync_instruction_contract.py` to assert the failed-run transfer-verified deletion sentences in `placement-worktrees.md` alongside `done/SKILL.md`'s delegation to `worktree-first.md` / `placement-worktrees.md`. Given a `done` closeout under either placement, expects `test_done_router_dispatch.py`, `test_lessons_recovery_contract.py`, and `test_linked_sync_instruction_contract.py` all green. [class: IMPLEMENTATION_REQUIRED]
- [x] Run Task 2 focused validation (`test_execute_plan_worktree_bootstrap.py`, `test_linked_sync_instruction_contract.py`, `test_execute_plan_referral_contract.py`, `test_harness_policy_contract.py`, `test_done_router_dispatch.py`, `test_lessons_recovery_contract.py`, `test_quota_wall_doctrine.py`, `scripts/py_guard.sh python3 scripts/check_skill_description_length.py agents/skills/done/SKILL.md agents/skills/plans/SKILL.md`, `INSTRUCTION_FILES="AGENTS.md docs/AGENTS.md" bash scripts/check-instruction-size.sh`, `skill_text_budget.py --check`, em-dash file scan on all Task 2 files, and `scan-public-hygiene.sh`) → expect GREEN. [class: REPOSITORY_TEST]

### Task 3: Separate `test_suite_policy` branches from `AGENTS.md` and `execute-plan` into conditional suite-policy modules

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `AGENTS.md`
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/execute-plan/suite-policy-focused-never-full.md` *(new)*
- `agents/skills/execute-plan/suite-policy-full-before-final.md` *(new)*
- `agents/skills/execute-plan/implementation-loop.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan/SKILL.md`
- `scripts/skill_text_budget_caps.json`
- `scripts/test_harness_policy_contract.py`
- `scripts/test_quota_wall_doctrine.py`

- [x] Create `agents/skills/execute-plan/suite-policy-focused-never-full.md` carrying all `focused-never-full` validation rules moved from `implementation-loop.md` and `runtime-contract.md`: Phase 2 and a stack plan's final boundary run plan validation commands, relevant focused regression suites, and named repository gates resolved from authoritative test-guidance documents; never run the full test inventory; surface any plan command invoking the whole test inventory to the operator before running at Phase 2 or the final boundary (intermediate stack-task conflict surfacing remains owned solely in `implementation-loop.md` and `runtime-contract.md`). Given an execution run in a `focused-never-full` repository, expects this module alone to govern final-boundary suite scope without loading `suite-policy-full-before-final.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Create runner-agnostic `agents/skills/execute-plan/suite-policy-full-before-final.md` carrying all `full-before-final` final-boundary validation rules moved from `implementation-loop.md:26,187` and `runtime-contract.md:89,91`: Phase 2 and a stack plan's `final stack-task` boundary run the `complete repository-standard suite` once (never at intermediate boundaries, respecting timeout caps documented in the target repository's test guidance or README, with zero mention of repo-local `mise run test:required`), recording every command and fresh result; missing guidance, incomplete inventory, unavailable commands, or failures leave the boundary `incomplete` until repair (intermediate stack-task conflict surfacing remains owned solely in `implementation-loop.md` and `runtime-contract.md` with zero duplicate copy here). Given an execution run in a `full-before-final` repository, expects this module alone to govern final-boundary suite scope without loading `suite-policy-focused-never-full.md` or repo-local runner metadata. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the choice-neutral `Suite policy resolution` paragraph and Configuration row in `agents/skills/execute-plan/run-setup.md` (explicit key wins over target-attributed guidance; missing, conflicting, or unrecognized values stand down unresolvable before task work), adding the conditional dispatch instruction to load ONLY `agents/skills/execute-plan/suite-policy-focused-never-full.md` or ONLY `agents/skills/execute-plan/suite-policy-full-before-final.md` after resolution. Update `agents/skills/execute-plan/SKILL.md` (run-setup router summary) to mention the conditional suite-policy modules. Given an unrecognized or absent unattributed policy, expects the resolver to stand down without loading either module. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim `AGENTS.md` line 65 to point to `test_suite_policy` resolution in `agents/skills/execute-plan/run-setup.md` while keeping this repository's local `scripts/` pytest and unittest invocation notes (removing the unselected `full-before-final` and `mise run test:required` prose from always-on root guidance; `README.md` and `mise.toml` remain sole owners of `ai-playbook`'s `test:required` task). Slim `agents/skills/execute-plan/implementation-loop.md` (lines 26 and 187) and `agents/skills/execute-plan/runtime-contract.md` (lines 89 and 91, also fixing the stale `SKILL.md` resolver pointer to `run-setup.md`) to load the resolved `suite-policy-*.md` module while keeping the shared choice-neutral intermediate stack-task whole-suite conflict surfacing rule intact. Given a session in this repository, expects `AGENTS.md`, `implementation-loop.md`, and `runtime-contract.md` to contain zero inline `full-before-final` or `focused-never-full` procedure prose while keeping the unresolvable-policy stop intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Register `agents/skills/execute-plan/suite-policy-focused-never-full.md` and `agents/skills/execute-plan/suite-policy-full-before-final.md` in `REPO_SKILL_SURFACES` (`scripts/test_harness_policy_contract.py`) and `EXEC_CORPUS` (`scripts/test_quota_wall_doctrine.py`), seed cap entries for both new files in `scripts/skill_text_budget_caps.json`, and run Task 3 validation (`check_sentence_length.py` on both new modules, `skill_text_budget.py --check` confirming `0 caps gap(s)`, `INSTRUCTION_FILES="AGENTS.md docs/AGENTS.md" bash scripts/check-instruction-size.sh`, `test_harness_policy_contract.py`, `test_quota_wall_doctrine.py`, `test_linked_sync_instruction_contract.py`, em-dash file scan on all Task 3 files, and `scan-public-hygiene.sh`) → expect GREEN. [class: REPOSITORY_TEST]

### Task 4: Separate `project_type`, `artifact_visibility`, and priority-profile branch prose into conditional profile, sweep, and hygiene modules

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/AGENTS.md`
- `projects/.ai-playbook/agent_workflow_guidelines.md`
- `projects/.ai-playbook/profile-pet.md` *(new)*
- `projects/.ai-playbook/profile-company.md` *(new)*
- `agents/skills/done/SKILL.md`
- `agents/skills/receiving-review/SKILL.md`
- `agents/skills/receiving-review/capture-hygiene-scan.md` *(new)*
- `agents/skills/review-agents/security.md`
- `agents/skills/github-pr-workflow/SKILL.md`
- `agents/skills/doing-code-review/SKILL.md`
- `scripts/skill_text_budget_caps.json`

- [x] Create `projects/.ai-playbook/profile-pet.md` carrying all `project_type = "pet"` (personal/pet) operational branch details moved from `docs/AGENTS.md` (lines 80, 85, 158), `projects/.ai-playbook/agent_workflow_guidelines.md` (§64/§68 pet-specific operational bodies), `agents/skills/receiving-review/SKILL.md` (line 224 pet consultation arm), `agents/skills/review-agents/security.md` (line 7), and `agents/skills/github-pr-workflow/SKILL.md` (lines 19, 23, 245): local-only remote and local-only merge details; the explicit-request active-PR stale-ref read-only recovery exception (`temporary local refs` only, never `origin/<base>` or a local branch, excluded from passive `receiving-review`); pet-project threat model (full list of skipped local-malicious-attacker checks including adversarial TOCTOU symlink swaps and kept fool-proof, honest-parallel-agent concurrency, crash, and PII checks); pet `artifact_visibility = "public"` synthetic-data and stop-and-redact PII duties (noting private pet projects remain allowed); pet `priority_order` (`automation, simplicity, efficiency, token usage, code quality`) and `deferred_classes` (`[formal-hardening, security-hardening]`) defaults; and personal-profile cross-profile consultation rule (folding a security or correctness finding on a personal-profile project). Given a session on a confirmed `pet` project (or non-`company` personal-profile project declaring `security-hardening` deferral), expects `profile-pet.md` to supply all pet-specific rules without loading `profile-company.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Create `projects/.ai-playbook/profile-company.md` carrying all `project_type = "company"` operational branch details: company ownership and authorization remote and merge strategy (`git fetch`, verify remote, run full suite after conflict resolution); full security checklist posture with no local-attacker deferral; company `priority_order` (`readability, security, efficiency, code quality`) and `deferred_classes` (`[formal-hardening]`) defaults; company-profile cross-profile consultation rule (deferring a security or correctness finding on a company-profile project); and company destination visibility resolution from company documentation. Given a session on a confirmed `company` project, expects `profile-company.md` to supply all company-specific rules without loading `profile-pet.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Create `agents/skills/receiving-review/capture-hygiene-scan.md` carrying the full five-step `bash scripts/scan-public-hygiene.sh --files <draft-path>` procedure, four-outcome contract handling (`OUTCOME: fail`, `OUTCOME: tool_error`, missing `OUTCOME:` line), missing-scanner `bootstrap-ai-playbook` recovery pass, and step-5 foreign-origin identifier-scrubbing suitability review moved from `agents/skills/receiving-review/SKILL.md` lines 446 through 450 (rewording step 5's `"apply the ownership resolution above"` to explicitly cite `agents/skills/receiving-review/SKILL.md`'s Backlog-capture ownership resolution). Given a backlog capture targeting a public, shared, foreign-origin, absent, malformed, or unrecognized destination, expects `capture-hygiene-scan.md` to supply the full scan procedure while a confirmed private owning-repository capture never loads it. [class: IMPLEMENTATION_REQUIRED]
- [x] Move the cross-profile `done` landing sweep sensitive-data scan contract from `docs/AGENTS.md:80` into `agents/skills/done/SKILL.md` Step 2 item 3 (preserving the `artifact_visibility = "private"` case-insensitive content-arm skip for `any project type`, strict fallback for public, absent, malformed, or `unrecognized` values, and always-run `commit-message attribution` audit and `skills-repository hygiene` scan for every profile, `private included`, keeping `done/SKILL.md` under 400 lines). Surgically update `projects/.ai-playbook/agent_workflow_guidelines.md` §64 and §68 only so the duplicated per-profile operational skip/keep lists, type-recommendation lists, and cross-profile consultation details delegate via one-line pointers to `profile-pet.md` and `profile-company.md` while keeping §64's driving-principles ranking, prove-first metric, and fail-loud posture and §68's schema, default undeclared profile, security rule, and witnesses intact. Given `company`, `pet`, or `undeclared` runs of `done`, expects the sensitive-data sweep contract to stay reachable for every project type with zero profile duplication in `projects/.ai-playbook/`. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim `docs/AGENTS.md`: add `profile-pet.md` and `profile-company.md` (load only the matching confirmed `project_type` file from `shared_docs_dir`) to BOTH `## Context loading policy` and `## Shared guidelines index`; keep the concise shared safety guard in `Personal and pet projects` preserving the exact phrase `"agents work locally only"` (`test_harness_policy_contract.py`) and fail-closed unknown-scope posture; replace the verbose `Public pet artifacts` (line 80), `Pet-project threat model` (line 85), and `Merge strategy` (line 158) paragraphs with concise choice-neutral pointers to `agents/skills/done/SKILL.md` Step 2 (for landing-sweep rules) and `{shared_docs_dir}/profile-pet.md` or `{shared_docs_dir}/profile-company.md`. Given any session reading `docs/AGENTS.md`, expects `test_harness_policy_contract.py` to pass while unselected profile details stay out of always-on context. [class: IMPLEMENTATION_REQUIRED]
- [x] Slim and wire the four skill consumers: (1) `agents/skills/receiving-review/SKILL.md`: in `## Triage class (real vs formal)`, keep `Shared-skill consumer defects` (line 218) and the shared non-interactive `returned-for-ask (held pending until the user decides)` rule (line 224) inline so line 220's `(previous paragraph)` link and undeclared skills-repo override stay intact, while delegating profile-specific consultation conditions to `{shared_docs_dir}/profile-pet.md` and `{shared_docs_dir}/profile-company.md` (resolved via `shared_docs_dir` from `user_facts_path`: missing, invalid, or unconfirmed `project_type` still resolves to `undeclared` with neither consultation, whereas a confirmed `company` or `pet` project whose `shared_docs_dir` is unset or whose resolved profile file is unreadable or missing fails closed by surfacing security or correctness deferral or fold dispositions to the user, recording `returned-for-ask (held pending until the user decides)` in non-interactive runs); in `## Backlog capture for valid findings not fixed in scope`, keep the destination-visibility resolver and private-owner skip verdict `capture hygiene: scan not applicable (private owning repository)` while loading `agents/skills/receiving-review/capture-hygiene-scan.md` for every other visibility, and slim line 456's dual-branch placement/closeout prose to a choice-neutral `worktree-first.md` pointer; (2) `agents/skills/review-agents/security.md`: in `## Single-user and pet-project boundary` (lines 5-7), preserve both trigger conditions (`project_type = "pet"`, or a non-`company` personal-profile project declaring `security-hardening` in `deferred_classes`), resolve `{shared_docs_dir}/profile-pet.md` via `shared_docs_dir` (failing closed to full security checks when unset/unreadable), and keep zero stack-specific tokens; (3) `agents/skills/github-pr-workflow/SKILL.md`: tighten its frontmatter `description:` to `<= 950` characters (preserving routing intent and trigger phrases), keep the shared fail-closed project-scope safety gate (lines 17-23) and the squashed-PR just-restacked-parent local-tip rule (line 245) inline, and delegate profile-specific remote/merge mechanics to `{shared_docs_dir}/profile-pet.md` and `{shared_docs_dir}/profile-company.md` via `shared_docs_dir`; (4) `agents/skills/doing-code-review/SKILL.md`: trim Step 1 line 59's pet-only stale-ref summary to a choice-neutral pointer (`"This step inherits the github-pr-workflow project-scope and remote-operation gate."`), update Step 2.5 (`Guideline Pack`) to attach `{shared_docs_dir}/profile-pet.md` (for `project_type = "pet"` or personal-profile `security-hardening` deferral) or `{shared_docs_dir}/profile-company.md` (for `project_type = "company"`) when resolved so `risk` and review workers in consumer repositories receive their matching profile module, and update §4.9.1 (lines 414 and 420) to list `profile-pet.md` and `profile-company.md` among gitignored `shared_docs_dir` files and add `profile-pet|profile-company` to the pre-post `grep -nE` leak-prevention scan regex. Seed cap for `agents/skills/receiving-review/capture-hygiene-scan.md` in `scripts/skill_text_budget_caps.json`. [class: IMPLEMENTATION_REQUIRED]
- [x] Run Task 4 validation (`check_sentence_length.py` on `profile-pet.md`, `profile-company.md`, and `capture-hygiene-scan.md`; `check_review_agent_portability.py`; `test_review_agent_doors.py`; `test_check_review_agent_portability.py`; `test_harness_policy_contract.py`; `test_done_router_dispatch.py`; `test_lessons_recovery_contract.py`; `test_linked_sync_instruction_contract.py`; repo-wide `scripts/check_skill_description_length.py`; `INSTRUCTION_FILES="AGENTS.md docs/AGENTS.md" bash scripts/check-instruction-size.sh`; `skill_text_budget.py --check` confirming `0 caps gap(s)`; em-dash file scan on all Task 4 files; and `scan-public-hygiene.sh`) → expect GREEN. [class: REPOSITORY_TEST]

### Task 5: Cross-surface reference sweep, duplication audit, and full plan validation battery

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `AGENTS.md`
- `docs/AGENTS.md`
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/receiving-review/SKILL.md`

- [x] Sweep `AGENTS.md`, `docs/AGENTS.md`, `projects/.ai-playbook/`, and `agents/skills/` for broken heading links or stale pointers to sections moved out of `worktree-first.md`, `phase-0-placement.md`, `implementation-loop.md`, `agent_workflow_guidelines.md`, or `receiving-review/SKILL.md`; verify every supported setting value in the Migration Map remains reachable from its canonical resolver (including one-hop resolution of legacy moved section names in `worktree-first.md`'s dispatch table for out-of-scope templates) and record the sweep evidence. Given any caller citing a moved heading, expects the reference to resolve through the choice-neutral resolver's moved-section index or directly to the owning conditional module with zero broken anchors. [class: REPOSITORY_TEST]
- [x] Run `scripts/py_guard.sh python3 scripts/skill_text_duplication.py --top 500` passing all 25 scoped Markdown files explicitly (`AGENTS.md`, `docs/AGENTS.md`, `projects/.ai-playbook/agent_workflow_guidelines.md`, `projects/.ai-playbook/profile-pet.md`, `projects/.ai-playbook/profile-company.md`, and all 20 scoped `agents/skills/**/*.md` files) and inspect the full pair output to confirm no moved branch procedure remains duplicated in its resolver, generic parent, or `agent_workflow_guidelines.md` §64/§68; record the summary in task evidence. Given the completed extraction, expects all scoped pairs inspected with zero truncation and zero duplicated branch blocks between generic/entry modules and the seven new conditional modules. [class: REPOSITORY_TEST]
- [x] Run the entire `## Validation Commands` block verbatim from the repository root and confirm exit 0 across all existence checks, reachability checks, whitespace-normalized negative sweeps, multi-invariant moved-content checks, all 10 focused pin suites, portability check, byte-budget check (`0 caps gap(s)`, `0 ceiling breach(es)`), repo-wide description-length check, instruction-size check (`AGENTS.md` and `docs/AGENTS.md`), em-dash scan over all 30 scoped files, and public-hygiene scan → expect GREEN. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- Promoted and completed: `docs/history/backlog/2026-12-08-config-specific-instructions-pollute-session-context.md` (deleted in the archive commit, 2026-12-08).

## Disposition of question file

- Resolution: operator.
- Question file: `docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md` (both `for:` entries removed in the archive commit leaving `for: []`; file kept under `docs/history/questions/answered/` as the standing policy approval for separating configuration-specific instructions via load-on-dispatch modules without added parser or validator machinery).
- Answer: Option 1 (2026-12-08 verbatim operator answer: "Create corresponding backlog (not just about that policy but about extracting all instructions that are specific to one of the config choices and avoiding polluting generic instructions loaded in each session with specific ones) and investigate it.").
- Deciding commit: operator answer recorded in `docs/history/questions/answered/2026-12-08-config-specific-instruction-loading.md` (2026-12-08); closeout landed in this archive commit, 2026-12-08.
