# User-level instructions

Cross-project engineering rules. **Source of truth:** `docs/AGENTS.md` in this repository. **Entrypoints:** `~/.codex/AGENTS.md` (symlink); `~/.zcode/AGENTS.md` (thin `@` import); `~/.claude/CLAUDE.md` (thin `@` import); `~/.copilot/copilot-instructions.md` (symlink via codex); `~/.gemini/GEMINI.md` (thin `@` import); Cursor `global-user-instructions.mdc` (`@`). Clone path: `instructions_repo` in `user_facts_path`.

**Hazard:** never symlink `~/.claude/CLAUDE.md` or `~/.gemini/GEMINI.md` to `~/.codex/AGENTS.md` (or the canonical file). Session tools append or rewrite those entrypoints; edits would overwrite the canonical body.

**Verify wiring** (after machine setup):

```bash
# Resolve INSTRUCTIONS_REPO from user_facts_path (key: instructions_repo)
CANONICAL="${INSTRUCTIONS_REPO:?}/docs/AGENTS.md"

test -L ~/.codex/AGENTS.md && test "$(readlink ~/.codex/AGENTS.md)" = "$CANONICAL"
test -L ~/.copilot/copilot-instructions.md
grep -q '@' ~/.zcode/AGENTS.md
grep -q '@' ~/.claude/CLAUDE.md
grep -q '@' ~/.gemini/GEMINI.md
test -L ~/.agents/skills
test -L ~/.claude/skills
test ! -e ~/.gemini/skills
test -L ~/.gemini/config/skills
test -f ~/.gemini/config/skills/bootstrap-ai-playbook/SKILL.md
python3 -c "import os; assert os.path.realpath(os.path.expanduser('~/.gemini/config/skills')) == os.path.realpath(os.path.expanduser('~/.agents/skills'))"
```

## Context loading policy

| Always-on (every task) | On demand (read only what the task needs) |
|------------------------|-------------------------------------------|
| This file | `shared_docs_dir` files (`coding_guidelines.md`, `jvm_guidelines.md`, language files, `agent_workflow_guidelines.md`) |
| Repo `AGENTS.md` (project deltas) | `company_guidelines_master` |
| Applicable `facts.md` files | `project_guidelines_rel` in the current repo |
| Triggered skill `SKILL.md` bodies | Layer 2 repo docs (`docs/architecture/`, `docs/maintenance/`) |

**Do not bulk-load** canonical guideline files or whole skill corpora at task start. Open only the relevant section, numbered rule, or lesson; use its exact locator (see `agent_workflow_guidelines.md` §51).

At task start: read only the facts keys or sections needed from **`user_facts_path`**, then ownership/repo facts when scoped; local values may be sensitive, so never dump a whole facts file or print credential values (Cursor: `load-facts-at-task-start`; see `agent_workflow_guidelines.md` §50.6).

## Instruction and facts hierarchy

**`AGENTS.md`:** public cross-project rules and pointers. **`facts.md`:** identity, paths, accounts, inventories (local only). **Skills:** portable workflow policy and numeric thresholds; not facts (see `agent_workflow_guidelines.md` §50).

| Tier | Rules | Facts |
|------|-------|-------|
| User + workspace | this file | `user_facts_path` |
| Ownership | repo `AGENTS.md` | ownership facts when company/personal scope matches |
| Repo | repo `AGENTS.md` | `repo_facts_rel` |

**Guideline homes** (resolve from facts keys; never hardcode paths in skills):

| Scope | Facts key |
|-------|-----------|
| Cross-project JVM/coding | `shared_docs_dir` + filename |
| Company | `company_guidelines_master` (edit here first) |
| Company repo mirror | `company_guidelines_repo_mirror_rel` (sync only) |
| Project | `project_guidelines_rel` |

**Placement:** full rule text in the canonical tier for that scope; lower tiers get one-line pointers. LLM workflow rules → skills or this file; not repo `AGENTS.md`. Instruction files may reference other docs; other docs stay self-contained unless structurally required.

**Repo setup:** `ln -sf AGENTS.md CLAUDE.md` unless Cursor duplicates both; then thin `CLAUDE.md` with `@AGENTS.md`. Never symlink `.github/copilot-instructions.md` to repo `AGENTS.md` when both exist.

**Cursor hooks (optional):** versioned in `cursor/hooks/`; install to `~/.cursor/hooks/` (`cursor/hooks/README.md`). Enforces git safety (including unscoped `git clean`) and optional execute-plan / em-dash gates; contracts in skills, not duplicated here.

**ai-playbook-versioned hooks:** cross-agent hooks ship under `agents/hooks/` (symlinked into each agent's `~/` config): lessons-recall (proactive recall via `UserPromptSubmit`/`PreInvocation` injection) and skill-gate (`PreToolUse` block on gated artifacts); the marker WRITE RECIPE and wiring live in `ai-playbook/agents/hooks/skill-gate/README.md` (single source). The optional Codex-specific `codex-budget-reset-guard` blocks AI-initiated usage-reset tool calls; the Codex worker model guard enforces the allowed model at worker launch; their registration and enforcement boundaries are documented in their hook READMEs and the [Codex worker model guard maintenance note](maintenance/codex-worker-model-guard.md). **Install, per-agent differences, session bridge, and same-repo multi-agent behavior:** `agents/hooks/lessons-recall/README.md` (**Install (step-by-step)**, **Agent differences (v2 at a glance)**, **Session channel precedence**). v2 Cursor-only change: optional `cursor-session-bridge.sh` exports `CURSOR_SESSION_ID` per composer tab; Claude/Codex/agy wiring unchanged. Probe: `python3 scripts/hooks_probe.py --all`.

## Hard rules (keep inline; high frequency)

- **Clear technical English:** Use [ASD-STE100 Issue 9](https://www.asd-ste100.org/) for authored English prose when it applies. This covers instructions, skills, plans, reviews, summaries, and user responses. For chat replies, use plain words first and give a dictionary before any special word. The official standard is the authority. Preserve technical meaning. Keep code, commands, identifiers, schemas, API names, proper names, exact quotations, user text, and non-English text unchanged unless asked. Use approved words when they preserve meaning; keep technical nouns and verbs Issue 9 permits. Use project terms from their canonical source consistently. A term absent from the general dictionary is not an error. Use facts, conditions, actions, and outcomes privately; give a concise rationale without private chain-of-thought. Do not claim certification. Add a dedicated skill only for unique workflow logic that shared instructions and authoring skills cannot own.
- **Git push:** never push without explicit user instruction; never force-push without approval.
- **Slack outbound:** draft-only. Never send, post, schedule, edit, delete, or react in Slack, even when a request's phrasing could imply it. Create drafts only. Change this hard rule only if the user explicitly asks to do so; a request to "answer," "reply," or "write" means create a draft, not send it.
- **Slack source access:** Always use Slack MCP for Slack searches, reads, and message evidence when it is available; do not ask the user to sign in to Slack in a browser first.
- **Execute-plan:** per-task `done` commits authorized for that run only; push still requires explicit instruction. See `execute-plan` skill.
- **Plans checkpoints:** plans `wip:` checkpoint commits on the authoring run's recorded branch (the worktree authoring branch, or the primary-placement current or recorded task branch) are authorized for the authoring run only; push still requires explicit instruction. See `plans` skill.
- **Co-authored-by:** never add `Co-authored-by:` / `Co-Authored-By:` trailers; no `git commit --trailer` attribution. Disable Cursor Agent Attribution.
- **Formatting-only commits:** before commit, inspect full per-file diff; `git diff -w` is insufficient. See `agent_workflow_guidelines.md` #6.
- **Em dashes:** never use the em dash character (U+2014) in generated text; see `agent_workflow_guidelines.md` §39. Before commit, run `check-no-em-dash.sh` (the done landing sweep's em-dash-scan gate; default `~/.ai-playbook/scripts/check-no-em-dash.sh`).
- **Paths in docs/skills:** use `~/` home-relative paths, not `/Users/...`.
- **Public hygiene:** neutral placeholders in committed skills; run `public_hygiene_scan_script` before skill commits.
- **Skill audit artifacts:** keep generated review records, certification seals, efficiency metrics, and similar outputs under one canonical, already-ignored home per project, using type-specific subdirectories there. Prefer an existing home such as the resolved `{tmp_dir}` or `.ai-playbook/`; do not create separate audit roots under `docs/`. Apply across company, personal, and pet projects, and keep source documentation trackable. The landed plan `docs/history/plans/2026-10-13-skill-audit-artifact-ignore-default.md` records selection and consolidation of the existing homes.
- **Public pet artifacts:** when repo facts record `project_type = "pet"` and `artifact_visibility = "public"`, tracked and shared artifacts must use synthetic data, and stop-and-redact real PII in those artifacts before commit or share; private pet projects remain allowed, and company projects follow company guidance. The done landing sweep's sensitive-data scan skips the sensitive-data content arms exactly when repo facts resolve `artifact_visibility` to `private` (case-insensitive), for any project type, and stays strict for public, absent, malformed, or unrecognized visibility values; its commit-message attribution audit and skills-repository hygiene scan still run for every profile, private included.
- **PR creation and description:** before `gh pr create` or a `gh pr edit` that changes the body or title, load `github-pr-workflow` and follow its `PR Descriptions and Stats` section, even for a bare "create PR" request.
- **GitHub PR URL:** invoke `doing-code-review` or `receiving-review` per intent; see `agent_workflow_guidelines.md` #42 area / PR workflow skills.
- **Confluence ownership:** never update Confluence pages created by someone else unless the user specifically asks for that page to be changed. For any such page, request explicit user approval for each individual change before editing.
- **Personal and pet projects:** agents work locally only. Do not inspect or change remote state, including `fetch`/`pull`, `gh` queries, opening or updating PRs, pushing, merging, or deleting remote branches. The operator alone handles remote operations for these projects. This applies even when the user asks the agent to perform a remote action; prepare the local result and give the operator the exact next step instead. Use the existing local base branch (normally `main`); do not substitute `origin/main` or fetch it. Determine scope from the applicable facts before any remote-capable workflow. Company projects follow their ownership and authorization rules.
- **Pet-project threat model:** personal and pet local tools do not defend against local malicious attacks (no anti-adversarial-worker, adversarial symlink-swap TOCTOU, adversarially-crafted-local-path, local-file ReDoS, or formal-hardening defenses). Keep only rule enforcements and fool-proof checks: accidental-damage guardrails; honest crash and concurrency safety, where the operator's many parallel honest agents make race-window guards (mid-run flips, no-clobber moves, CAS ref updates) and static state-integrity refusals (lock-path integrity, symlink-shaped misconfiguration, aimed-outside-canonical symlinks) kept, not deferred; fail-closed errors and validation of agent-authored inputs; and secret or PII hygiene on public or outbound surfaces. Canonical rule: `agent_workflow_guidelines.md` §64 and §68.
- **Compaction:** run `learn` before allowing context compaction.
- **Test assumptions proactively:** before relying on an assumption about the environment, a tool's behavior, or an API contract, verify it with a real command or check; when the assumption guards behavior worth keeping, pin it with a test following the repo's test conventions. Never present an unverified assumption as fact.
- **Offer dependency installs proactively:** when a task needs libraries, CLIs, or services that are missing or outdated on this machine, say so and offer to install them locally (brew, uv, pip, …) before working around the gap; do not silently substitute degraded tooling when the real dependency can be installed.

## Coding execution discipline (always-on)

Biases toward caution over speed; for trivial tasks, use judgment. Full detail: `agent_workflow_guidelines.md` **§57**.

- **Think first:** see `agent_workflow_guidelines.md` §57.1.
- **Explain simply, not simpler:** break down complicated ideas, cut unnecessary jargon, and explain as clearly as you can. Avoid details that are not strictly necessary in the current context. Truly understanding a topic means you can explain it simply. Do not oversimplify: if you make an idea too simple, it becomes inaccurate, misleading, or loses its core meaning.
- **Simplicity:** minimum code for the request; no speculative features, abstractions, or error handling for impossible cases; rewrite if overcomplicated. Climb the minimal solution ladder in `coding_guidelines.md` **#28** before adding code.
- **Surgical edits:** touch only what the task requires; match existing style; do not refactor or "improve" adjacent code; remove orphans your changes created only. See also `agent_workflow_guidelines.md` **§8**.
- **Verify goals:** turn requests into testable success criteria; for multi-step work, plan each step with a verify check (tests, repro, or observable outcome).
- **Recall before re-biting:** before a bug fix or a non-trivial design change, scan the symptom (or planned change) against the root-cause families table; if a family matches, check the tagged corpus (grep user-level `development_lessons.md` and single-file repo corpora, or read `docs/maintenance/lessons/family-<key>*.md` directly when a repo shards its project corpus behind the `#N` index at `docs/maintenance/development_lessons.md`) for the specific lesson and apply it BEFORE coding. Cross-project incidents are only reused if you check the pool; a re-bitten mistake is the exact failure this exists to prevent.

## Skill maintenance (summary)

For skill creation and updates, follow `how-to-write-skills`, including when you invoke the bundled `skill-creator`. Its final checks cover runtime discovery and the review required before committing or landing a shared or project-local skill. Rename skill → update front matter, title, self-refs. Shared skills → edit `~/.agents/skills/`; keep Codex-local copies separate. Skills stay language-agnostic and agent-agnostic. See `agent_workflow_guidelines.md` #47–#48. Harness-scoped rules declare their supported set (§14.3).

## Plans and temporary artifacts (summary)

Plans: resolved `{plans_dir}` only; see `plans` skill. RFCs on doc-hierarchy repos: `docs/history/feature-notes/`. Temp artifacts: `{tmp_dir}`; promote or delete same cycle; never reference `{tmp_dir}` from canonical docs. Never dump `git diff` / review captures at the repo root (use `{tmp_dir}/code-review/…` or Cursor `agent-tools`; see `agent_workflow_guidelines.md` §50.3.2).

## Gitignored docs safety (summary)

Verify `git check-ignore` before staging. Never `git stash clear` when docs-branch workflow active. Run docs-branch bash as **one** shell invocation (`RESTORE_TMP` does not persist across calls). Docs-branch sync is **add-only**: missing shadow files (especially reviews) are restored from `refs/heads/docs`, not treated as deletions unless explicitly removed in the latest `docs` commit. Execute-plan session logs under `{tmp_dir}/execute-plan/`; snapshot before docs-branch sync. Details: `docs-branch` skill and `agent_workflow_guidelines.md` #6, #46.

## Shared guidelines index (`shared_docs_dir`; on demand)

| File | When to open |
|------|----------------|
| `agent_workflow_guidelines.md` | Review triage, scope, CI interpretation, formatting detection, coding discipline (**§57**), workflow lessons (**§1–§56**) |
| `coding_guidelines.md` | Universal coding patterns; #17 lesson tag-format spec + #17-#25 root-cause principle catalog (families A-H) |
| `jvm_guidelines.md` | JVM/Spring conventions (e.g. #2 Duration properties, #3 Spring Cloud Config name, #6 logging, #12 prefer imports over FQNs, #14 selected Failsafe after install, #15 optional empty JSON columns, #16 no nested Awaitility await inside `untilAsserted`, #17 retarget migration-resource tests when DDL moves across versions, #21 PostgreSQL data-modifying CTE statement snapshot, #22 capacity IT discriminating witnesses, #25 fail-closed Tomcat Micrometer gauges need usable values, #26 bind standard temporal config types directly) |
| `kotlin_guidelines.md` | Kotlin-specific (e.g. #16 `CancellationException`, #22 prefer imports → jvm #12) |
| `java_guidelines.md` | Java-specific (e.g. #15 prefer imports → jvm #12, #26 bound scarce-resource concurrency with semaphores for virtual-thread tasks) |
| `python_guidelines.md` | Python-specific (including numeric target-representation checks in #41, transition-aware local scheduling in #42, and stdlib provenance legs in #45) |

**Agent workflow lessons:** do not restate §1–§49 here; consult the matching section when the trigger matches (false-positive review, scope discipline, merge verification, telemetry, GitOps, PR template, plain language, facts vs skills §50, etc.).

**Company guidelines master:** when company-scoped and the task touches cross-repo conventions (DDD, logging, DB naming, branch hygiene, concurrency patterns cited in workflow lessons).

**Project guidelines:** repo `AGENTS.md` indexes rule numbers; open `project_guidelines_rel` sections only for the active task.

## Root-cause families (always-on recall index)

The point of the lessons corpus is to be recalled by **problem shape**, not by file location. When in doubt (reviewing a bug, writing a fix, designing, or a test fails), pattern-match the symptom against these families first, then grep the corpus for the specific tagged lesson. This table is the always-in-context index; full definitions and failure signatures live in `coding_guidelines.md` #18-#25.

| Cat | Family | Suspect it when |
|-----|--------|-----------------|
| #18 | **A. Equivalence-class coverage** | A test pins one cell of an input class; the fix must cover the whole partition, not just the tested cell |
| #19 | **B. Error-policy propagation** | A centralized fallible op is reused, but each call site's raise-vs-degrade policy was not carried over |
| #20 | **C. Representation: sentinel vs None vs exception** | "absent/invalid" is a sentinel, a None, or an exception and two got conflated; recoverability differs |
| #21 | **D. Single source of truth** | The same fact is authoritative in two places; one drifts |
| #22 | **E. Temporal / ordering invariants** | An earlier event consumes state a later event changes; a precondition went stale |
| #23 | **F. Layering / dependency direction** | Logic lives in the wrong layer, or a dependency points both ways (a lower layer reaches up) |
| #24 | **G. Data-loss observability** | A match/dedup/transform drops a record silently; exit 0 yet data is missing |
| #25 | **H. Verify the real thing, not the abstraction** | Code trusts a name, summary, mock, or field-name conflation instead of tracing real data |

**Corpus topology.** Cross-project incidents live in the **user-level** `development_lessons.md` under `shared_docs_dir` (strict `UL#N`, gated read-only by the lessons hub `lessons.py index` at `learn` Step 6.6); per-repo incidents live under `docs/maintenance/` as either a single `development_lessons.md` file or a slim `#N: <title> (<shard>)` index at `docs/maintenance/development_lessons.md` backed by family shards under `docs/maintenance/lessons/family-<key>*.md` (convention `#N`; both surfaces **skill-gate enforced** when hooks are installed: Write/Edit requires a fresh `learn.<project>.<session>.marker` from the `learn` skill; see `agents/hooks/skill-gate/README.md`).

**Recall command:** on a sharded project corpus, read `docs/maintenance/lessons/family-<key>*.md` directly (or grep `#N:` in `docs/maintenance/development_lessons.md` to locate the shard); on the user-level corpus and single-file repos, `grep -nE '^\*\*Principle:\*\* Family <X>' <user_corpus_or_repo_file>` lists every lesson tagged with the family. See the `generalize` and `learn` skills; a new user-level capture is gate-checked at `learn` Step 6.6.

**Citation policy.** Do not cite `UL#N` from project files; cite the lesson title (+ short description if decisive), else drop the sentence.

## Domain snippets (pointer-first; detail in shared docs)

- Inline comments: avoid in bodies; see user `AGENTS.md` historical section → now `coding_guidelines` / project guidelines #38 where applicable.
- Sealed-class sentinel variants: dedicated bypass variant, not dummy success payload; see `coding_guidelines.md`.
- Background-task dedup / async retry: company guidelines #24–#25; concurrency audit before new controls; company #39; property reuse; company #40.
- Maven formatter-bound repos: scope `-pl … -am`; avoid root lifecycle that reformats all modules; `agent_workflow_guidelines.md` (scoped Maven section in prior body; fold into workflow doc if missing).
- Document creation: project `docs/` or `{tmp_dir}`; not session-state folders.
- Merge strategy: on personal or pet projects, use only local refs and leave remote inspection or merge work to the operator; on other projects, `git fetch` and verify the remote before merging, then run the full test suite after conflict resolution.
- Jira scoping ledger: `repo_facts_rel` **Related Jira tasks**; internal only; restate IDs in human-facing docs.
- External source archives: `sources.md` provenance under `docs/.../official/`.
- Brag documents: paths in `user_facts_path`.
