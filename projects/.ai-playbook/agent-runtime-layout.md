# Agent Runtime Layout

## Core Concepts
- Runtime source: the home-directory folder an agent actually reads for reusable commands, skills, or registration copies.
- Mirror target: the repository folder that vendors a runtime source for documentation, review, or reuse.
- Shared registry: a reusable instruction source that is not tied to a single agent vendor, such as `~/.agents/skills`.
- Agent-local state: config, logs, caches, and session files that describe a tool installation but are not a reusable command or skill library.

## Purpose
This document is the canonical source of truth for how agent-specific instruction folders on this machine map into this repository.

Use it when:
- deciding where a skill like `$learn` actually comes from,
- mirroring local agent assets into this repository,
- documenting how Claude Code, Codex, Copilot, Gemini CLI, or OpenCode load reusable instructions.

## Execute-plan runtime profiles

The execute-plan skill has one shared source: `agents/skills/execute-plan/` in
this repository, exposed through the host's configured skill registry or
loader. Select a runtime by canonical ID or normalized alias from
`projects/.ai-playbook/execute-plan-runtime-inventory.toml`; do not infer a
profile from a display name or duplicate the capability matrix in a probe.
Shared workflow policy owns authorization, durable state, retry budgets,
continuation, and commit boundaries. A host adapter owns only its local launch,
wait, resume, and event translation protocol.

Within that skill, authority is split by artifact. The registry
(`projects/.ai-playbook/execute-plan-runtime-inventory.toml`) remains the
capability source of truth: canonical IDs, aliases, eligibility, the
adapter entrypoint, the launch, wait, and resume operations, the approval
policy, capability states, the retry budget, and fallback values are
owned there and nowhere else. The adapter profile under
`agents/skills/execute-plan/runtime-adapters/` is the host-specific
source of launch and lifecycle mechanics: command shapes, event
envelopes, session formats, cancellation and deadlines, worker identity,
lifecycle receipt schemas, terminal/timeout/shutdown hooks, the capacity
witness, handoff receipts, evidence verification, and interruption
reconciliation. A profile is a non-authoritative projection: it
references the registry path plus the canonical runtime ID and never
restates a registry-owned value, so there is never a second capability
matrix. Each eligible runtime has at most one profile; deferred runtimes
have none. The eligible `codex` runtime's profile is
`agents/skills/execute-plan/runtime-adapters/codex.md`.

The registry currently defines one eligible profile and eight deferred
runtimes (seven no-adapter runtimes plus Pi). The paths and command families
below are verified against the current repository inventory and the runtime
catalog under `agents/skills/agterm/agent-runtimes.md`:

| ID | Display name | Adapter boundary | Eligibility |
| --- | --- | --- | --- |
| `codex` | Codex | `execute_plan_runtime_codex:CodexAdapter` | eligible |
| `claude` | Claude Code | none (no verified adapter) | deferred |
| `cursor` | Cursor | none (no verified adapter) | deferred |
| `zcode` | ZCode | none (no verified adapter) | deferred |
| `opencode` | OpenCode | none (no verified adapter) | deferred |
| `copilot` | Copilot | none (no verified adapter) | deferred |
| `gemini` | Gemini CLI | none (no verified adapter) | deferred |
| `antigravity` | Antigravity | none (no verified adapter) | deferred |
| `pi` | Pi | none (resume not verified) | deferred |

The seven no-adapter runtimes are deferred with reason "no verified adapter";
they remain canonical-but-deferred in the registry. Pi is explicitly deferred
with its own reason ("Execute-plan resume behavior is not documented or
verified for Pi."). Its `pi` runtime entry remains in the registry's deferred
set until a verified resume contract and repeatable session identity are
available; no deferred runtime is silently treated as an eligible profile.

## Agent-type affinity contract

This section extends Execute-plan runtime profiles above: that section owns
runtime identity and the inventory reference; this section adds the one shared
compatibility rule that the four workflow entry surfaces apply by reference
(maintenance D1/D2 selection in `agents/skills/maintenance/decisions.md`, the
direct plan authoring entry in `agents/skills/plans/SKILL.md`, and the
execute-plan entry and Phase 0 in `agents/skills/execute-plan/SKILL.md`). A
consumer surface references this section by name or path and never restates
the rule.

- **Required agent type:** an optional metadata line
  `Required agent type: <canonical runtime id>` on a backlog origin or a
  prompt entry (`docs/history/prompts/plan/` or `docs/history/prompts/exec/`),
  taken from the work's explicit environment context and never inferred from
  the creating session's identity; when a plan is authored for such an origin
  or entry, the same line is carried into the plan's metadata block
  (`Required agent type: <id>`). Work without the line, at the origin, entry,
  or plan stage, is runtime-neutral: every surface treats it as eligible
  in any supported runtime and performs no comparison.
- **Prose fallback:** when the line is absent, a surface may infer a required
  runtime only from explicit runtime-specific tool names in the prompt text,
  a tool name the runtime inventory maps to exactly one supported runtime;
  an explicit line controls on any conflict, and prose never overrides it.
  Work with no runtime-specific requirement stays runtime-neutral and
  eligible everywhere.
- **Normalization:** the declared target and the invoking agent's supplied
  active identity are both normalized through the existing runtime inventory
  (`projects/.ai-playbook/execute-plan-runtime-inventory.toml`): a value equal
  to a `canonical_ids` entry or an `aliases` member resolves to its canonical
  ID. The inventory is an identity vocabulary, never an active-session
  detector; the invoking agent, not the inventory, supplies the active
  identity.
- **Unrecognized declared target:** a declared value that resolves to no
  canonical ID is invalid metadata: the surface holds only that origin,
  entry, or plan open and reports the invalid ID; it is never treated as runtime-neutral and
  never dispatched anywhere.
- **Absent or unknown active identity:** for explicitly targeted work (an
  origin or plan declaring the field), an invoking agent whose active identity
  is absent or resolves to no canonical ID holds only that work open and
  reports the required runtime; an identity is never guessed.
- **Compatibility and mismatch:** with both identities resolvable, each
  surface reports compatibility or mismatch before any setup or authoring
  work. A mismatch names both identities, and the work is never dispatched
  automatically to another runtime; the sanctioned exit is to leave the origin,
  entry, or plan open for a later compatible session to select.
- **Enforcement mode:** mismatch runs as a blocking hold at every consumer
  surface (report both identities and leave the origin,
  entry, or plan open before
  setup or authoring, never auto-dispatching across runtimes; promoted in
  `docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md`);
  unrecognized-target and absent/unknown-identity holds remain binding.

## Verified Runtime Sources
### Shared Agent Skill Registry
- Runtime source: `~/.agents/skills`
- Mirror target: `agents/skills/`
- Notes: shared skills such as `$learn` come from this registry in the current setup.
- Home anchor: `~/.ai-playbook/agents` symlinks to this repository's `agents/` tree (est. 2026-11-24), so skill-text references to the skill-gate recipe README (`~/.ai-playbook/agents/hooks/skill-gate/README.md`) resolve from any project and worktree, not only from a checkout working directory.

### Repo agent bootstrap (`agents/skills/bootstrap-ai-playbook/`)
- `bootstrap-ai-playbook`: bootstraps the gitignored `.ai-playbook/` runtime dir on a target project (gitignore gate, on-disk path discovery, `.ai-playbook/facts.md` creation or refresh). Runs once per project when triggers fire (missing file, invalid TOML, incomplete keys, not gitignored, stale paths); not every session. Consumer skills read TOML keys from `.ai-playbook/facts.md` via `using-skills` Step 0.
- Audit subdirs: `.ai-playbook/reviews/`, `.ai-playbook/review-certs/`, and `.ai-playbook/metrics/` are the type-specific audit homes under the wholesale-ignored runtime dir (review records, certification seals, efficiency metrics; selection record: `docs/history/plans/2026-10-13-skill-audit-artifact-ignore-default.md`).

### Doc-hierarchy skill family (`agents/skills/doc-hierarchy*/`)
- `doc-hierarchy`: schema reference (Layer 1/2/3 layout, migration-complete signal).
- `doc-hierarchy-migrate`: migration workflow and `scripts/verify-doc-hierarchy.sh` gates.
- `doc-hierarchy-upkeep`: post-migration Layer 1/2 upkeep.
- Vendored with the shared registry; not a separate runtime source.

### Pre-authoring investigation (`agents/skills/investigate/`)
- `investigate` (`agents/skills/investigate/SKILL.md`): pre-authoring investigation that turns a backlog item or group into a tracked rolling-log entry with a recommended plan-creation prompt and rejected-alternative dispositions; complements `plans` Phase 1 and the maintenance monitor step.

### Stacked plan workflows (`agents/skills/plan-stack/`, `agents/skills/execute-plan-stack/`)
- `plan-stack` (`agents/skills/plan-stack/SKILL.md`): defines the stack-specific plan shape, with one pull request per ordered task, disjoint file ownership, and ancestor-only dependencies; delegates the ordinary plan lifecycle to `plans`.
- `execute-plan-stack` (`agents/skills/execute-plan-stack/SKILL.md`): owns stack branch ordering, evidence verification, draft pull request creation, and run records; consumes the task-only execution boundary from `execute-plan`.

### Maintenance scheduler (`agents/skills/maintenance/`)
- `maintenance`: unattended scheduler turn (surveys backlog, plans, and quota); its monitor step prunes and authors a ready entry from docs/history/prompts/plan/ in-session when the authoring lane is free.

### Agent harness design (`agents/skills/agents-best-practices/`)
- `agents-best-practices`: vendored from [DenisSergeevitch/agents-best-practices](https://github.com/DenisSergeevitch/agents-best-practices) (MIT; upstream `metadata.version` in `SKILL.md` frontmatter, currently `1.2.0`).
- Scope: provider-neutral harness design (loops, permissions, MVP blueprints, evals, MCP/skills governance). Complements first-party workflow skills (`plans`, `execute-plan`, `learn`, `how-to-write-skills`).
- Re-sync: `git clone --depth 1` or `rsync` from upstream; preserve upstream `LICENSE` copyright in `LICENSE.txt`; run `public_hygiene_scan_script` before commit.

### ADHD-friendly output style (`agents/skills/i-have-adhd/`)
- `i-have-adhd`: vendored from [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT; `metadata.upstream` set).
- Scope: shape replies for ADHD-friendly actionability (lead with next action, numbered steps, no preamble/closers). Opt-in: `/i-have-adhd`; off with "stop adhd mode".
- Runtime: shared registry covers Cursor, Claude skills path, Gemini/Antigravity skills symlink. Claude Code / Codex / Antigravity also use their native plugin installs when configured on the host.
- Re-sync (fork-preserving; this row is the pointer, the recipe is single-homed): follow the ayghri/i-have-adhd Re-sync recipe in `projects/.ai-playbook/skill-upstream-catalog.md` (never `rsync --delete` over this forked skill; re-apply the recorded fork from git history or record the drop decision); refresh `LICENSE.txt` from upstream `LICENSE`; run `public_hygiene_scan_script` before commit.

### Productivity and domain skills (vendored from [mattpocock/skills](https://github.com/mattpocock/skills))
- **License:** copy [upstream LICENSE](https://github.com/mattpocock/skills/blob/main/LICENSE) verbatim into each skill's `LICENSE.txt` (`Copyright (c) 2026 Matt Pocock`). Do not use the first-party `plans/LICENSE.txt` copyright for vendored copies.
- `grilling`: one-question-at-a-time decision interview before acting; complements `premortem` (failure modes) and `plans` Phase 1.
- `grill-with-docs`: combo of `grilling` + inline `domain-modeling` (glossary and ADRs during the interview); user-invoked, and invoked by the `plans` Phase 1 confidence gate for low-confidence unclear points.
- `domain-modeling`: active ubiquitous-language and ADR discipline; paths aligned with doc-hierarchy (`docs/maintenance/glossary.md`, `docs/maintenance/project-decisions.md` as the one-line ADR index with one file per ADR under `docs/maintenance/adr/`, `docs/architecture/domain-model.md`); a repo keeps its existing authoritative ADR home until it migrates (an existing `docs/adr/` tree receives new ADR files there; an inline-only log keeps inline entries).
- `handoff`: user-invoked session handoff doc for fresh agents; output under `{tmp_dir}/handoff/` when repo facts exist; aligned with `agents-best-practices` compaction handoff format.
- **Skill design vocabulary** (formerly `writing-great-skills`): merged into `how-to-write-skills/references/skill-design-principles.md` and `skill-design-vocabulary.md`; do not re-vendor as a separate skill.
- Re-sync: sparse-clone upstream skill folders; refresh `LICENSE.txt` from upstream root `LICENSE`; drop vendor `agents/` folders (Codex-specific); run `public_hygiene_scan_script` before commit.

### External upstream catalog (`projects/.ai-playbook/skill-upstream-catalog.md`)
- Canonical list of external skill, plugin, and harness sources to consult when extending or refreshing `agents/skills/`.
- Includes vendored status, local overlap notes, and refresh checklist.
- Vendored skills still record `metadata.upstream` per skill; this catalog is the registry-level index.

### Review staging and panel (`agents/skills/review-staging/`, `review-agents/`, consumers)
- `review-staging`: gold source for grouped severity output, worker/lens launch accounting, descendant declarations, blocking-aware findings, overflow, and compatible sidecars.
- `review-agents`: shared lens catalogs bundled into the recommended five workers. `review-panel-selection.md` owns full/focused panels, escalation, conditional risk lenses, and tiered ownership; `severity-calibration.md` owns tangible consequence tiers and finding budgets.
- Consumers: `doing-code-review`, `review-plan`, `review-loop`, `receiving-review`, `rfc-design`, `review-confluence-doc`, `execute-plan` Phase 3, `done` (the landing sweep's review-staging gate). Staging docs are gitignored on consumer repos; sync to orphan `docs` branch via `docs-branch`.

### Claude Code
- Runtime source: `~/.claude/skills` (symlink → `~/.agents/skills`)
- Mirror target: `claude/skills/` (symlink → `../agents/skills`)
- Notes: `~/.claude/skills` is a symlink to `~/.agents/skills`; the repo mirrors this with `claude/skills -> ../agents/skills`. Only skills are active; `~/.claude/commands` does not exist on this machine.

### Cursor (skills)
- Runtime source: `~/.cursor/skills` (symlink → shared registry or this repo's `agents/skills/` depending on machine setup)
- Mirror target: `agents/skills/` (canonical tracked copy)
- Notes: Cursor also loads global instructions via `~/.cursor/rules/` (see Cursor global instructions below). Do not assume `~/.cursor/skills` equals `~/.agents/skills` without verifying the symlink target.

### Codex
- Runtime source: `~/.codex/skills`
- Mirror target: none; Codex manages its own skills autonomously and they are not vendored into this repository.

### OpenCode
- Runtime source: `~/.opencode/command`
- Repository-local registration target: `.opencode/command/`
- Notes: this machine currently uses OpenCode command registration copies rather than a separate skill tree.

### Copilot
- Runtime source (global instructions): `~/.copilot/copilot-instructions.md` (symlink → `~/.codex/AGENTS.md` → `docs/AGENTS.md` in `instructions_repo`; see `~/.ai-playbook/facts.md`)
- Runtime source (skills): `~/.copilot/skills/<skill>/`: a real directory of plain copies (no shared symlink); deploy per skill (observed: `graphify`, `agterm`).
- Observed local folder: `~/.copilot/`
- Notes: config, logs, and session state live here; reusable global instructions use the symlink chain above, not a separate prose copy.

### Codex (global instructions)
- Canonical source: `docs/AGENTS.md` in this repository (`instructions_repo` in `~/.ai-playbook/facts.md`)
- Runtime entrypoint: `~/.codex/AGENTS.md` (symlink to canonical)

### Claude Code (global instructions)
- Canonical source: same as Codex
- Runtime entrypoint: `~/.claude/CLAUDE.md` (regular file with `@<instructions-repo>/docs/AGENTS.md`; not a symlink)

### Cursor (global instructions)
- Canonical source: same as Codex
- Runtime entrypoint: `~/.cursor/rules/global-user-instructions.mdc` (`@` reference)
- Optional hooks: versioned under `cursor/hooks/` in this repo; install to `~/.cursor/hooks/` per `cursor/hooks/README.md`

### Gemini CLI and Antigravity (Google)
- Canonical skill source: `~/.agents/skills` (shared registry; symlink to `instructions_repo/agents/skills`).
- **Gemini CLI** discovers `~/.agents/skills/` natively. Do **not** add a redundant `~/.gemini/skills` symlink; it duplicates the same registry with no benefit.
- **Antigravity** global skills: `~/.gemini/config/skills/` ([official docs](https://antigravity.google/docs/skills)). Antigravity does **not** scan `~/.agents/skills/` on its own.
- **Wire Antigravity with one whole-directory symlink** to the shared registry (edit skills once):

```bash
ln -sfn ~/.agents/skills ~/.gemini/config/skills
```

- **Whole folder vs per-skill symlinks:** symlink the **directory**, not each skill inside it. Per-skill symlinks under Antigravity paths are silently ignored ([vercel-labs/skills#633](https://github.com/vercel-labs/skills/issues/633)). A single directory symlink exposes real skill subfolders through normal path traversal.
- **Fallback if Antigravity still misses skills:** Settings → Customizations → Skill Custom Paths → add the **absolute** path to `~/.agents/skills` (tilde may not expand). Restart IDE; open a fresh conversation.
- Runtime entrypoint (global instructions): `~/.gemini/GEMINI.md` (regular file with `@<instructions-repo>/docs/AGENTS.md`; supports `@` imports). **Not** a symlink: `/memory add` appends to the global file.
- Observed local folder: `~/.gemini/` (`config/` for Antigravity skills + MCP; session state under `antigravity/`)

### Facts files (local, not in public AGENTS.md)
- User + workspace: `user_facts_path` facts key → `~/.ai-playbook/facts.md`; identity, GitHub accounts, workspace roots, **guideline canonical keys**, skill **path** keys, brag paths, instruction entrypoints. **Not** portable workflow policy or numeric thresholds (those live in skill `SKILL.md`; see `agent_workflow_guidelines.md` §50). **Load first every task** (Cursor: `load-facts-at-task-start.mdc`).
- Ownership: personal-projects and company-work trees (`personal_ownership_docs_dir`, `company_ownership_docs_dir` keys): each scope's `facts.md`, `dictionary.md`, and **`company_guidelines_master`** / runbooks where applicable
- Repo: `repo_facts_rel` in the current repository (typically `.ai-playbook/facts.md`; see `bootstrap-ai-playbook` skill for format)

### Guideline masters vs repo mirrors (facts keys)
- Cross-project: `shared_docs_dir`; canonical JVM/coding guideline files
- Company: `company_guidelines_master`; canonical; repo `company_guidelines_repo_mirror_rel` is sync-only
- Project: `project_guidelines_rel` in the current repo; canonical for that repo

## Entrypoint verification

Canonical user rules live in `<instructions_repo>/docs/AGENTS.md`. Codex, Claude Code, Copilot, and Gemini CLI load that file through home-directory entrypoints (`~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, `~/.copilot/copilot-instructions.md`, `~/.gemini/GEMINI.md`), not by reading the repo path during a normal session.

**Run the bash checks in `docs/AGENTS.md` (Verify wiring)** after migration or machine setup. That section is the source of truth because it ships in the same document agents actually consume via the symlinks above.

### Wire Gemini CLI and Antigravity (instructions + skills)

```bash
# Set INSTRUCTIONS_REPO from ~/.ai-playbook/facts.md (key: instructions_repo)
CANONICAL="${INSTRUCTIONS_REPO:?}/docs/AGENTS.md"

# Shared skill registry (canonical edit path)
test -L ~/.agents/skills || ln -sfn "${INSTRUCTIONS_REPO}/agents/skills" ~/.agents/skills

# Antigravity vendor folder: whole-directory symlink (NOT per-skill links inside)
ln -sfn ~/.agents/skills ~/.gemini/config/skills        # Antigravity global

# Global instructions: thin @ import (do NOT symlink; /memory add appends here)
cat > ~/.gemini/GEMINI.md <<EOF
# User instructions (Gemini CLI)

Canonical cross-project rules: \`${CANONICAL}\` (edit there; version-controlled).

@${CANONICAL}
EOF

# Verify
grep -q '@' ~/.gemini/GEMINI.md
test -L ~/.agents/skills
test ! -e ~/.gemini/skills
test -L ~/.gemini/config/skills
test -f ~/.gemini/config/skills/bootstrap-ai-playbook/SKILL.md
python3 -c "import os; assert os.path.realpath(os.path.expanduser('~/.gemini/config/skills')) == os.path.realpath(os.path.expanduser('~/.agents/skills'))"
```

## Mirror Rules
- Verify the actual on-disk runtime source before documenting an agent import path.
- Distinguish shared registries from vendor-specific folders instead of assuming everything comes from the current agent's home directory.
- Mirror reusable commands and skills into repository folders that preserve the source tree shape.
- Document home-directory runtime sources with `~`-based paths and repository targets with repository-relative paths; do not commit absolute local filesystem paths such as ``$HOME/...` (absolute home paths)`.
- Do not treat config, logs, caches, or session-state folders as reusable instruction libraries.
- Keep detailed runtime mapping here and let overview documents reference this file instead of duplicating the full mapping.

## Local agent config (`~/.ai-playbook/`)

- **`facts.md`:** identity, workspace roots, `shared_docs_dir`, skill keys, brag paths, entrypoints, MCP auth **path keys** (never commit).
- **`credentials/`:** local OAuth backups for Slack/Atlassian MCP (`mcp-cursor.json`, `mcp-atlassian-mcp-remote/`). Mode `700`/`600`. Never commit.
- **`scripts/`:** runtime copies of tracked scripts. durable symlink or installer management is a later telemetry phase.
- **`README.md`:** overview of facts + guideline symlink layout (never commit).

## Shared project guidelines (`projects/.ai-playbook/`)

- **Canonical source:** this directory in `instructions_repo` (version-controlled): coding/JVM/language guidelines, agent workflow rules, and this runtime-layout doc.
- **Runtime:** `~/Projects/.ai-playbook/` is a **directory symlink** to `instructions_repo/projects/.ai-playbook/` on this machine.
- **Not in this directory:** `facts.md` and `README.md` live under `~/.ai-playbook/` only (local, never committed here).

### Wire the runtime directory symlink

```bash
# Set INSTRUCTIONS_REPO from ~/.ai-playbook/facts.md (key: instructions_repo)
SHARED_DOCS=~/Projects/.ai-playbook   # default; override if shared_docs_dir differs in facts

# WARNING: if SHARED_DOCS is a plain directory (not already a symlink), the step below
# deletes it. Back up first when it may contain local-only files:
#   [ -d "$SHARED_DOCS" ] && [ ! -L "$SHARED_DOCS" ] && mv "$SHARED_DOCS" "${SHARED_DOCS}.bak.$(date +%Y%m%d)"

if [ -d "$SHARED_DOCS" ] && [ ! -L "$SHARED_DOCS" ]; then rm -rf "$SHARED_DOCS"; fi
ln -sfn "${INSTRUCTIONS_REPO:?}/projects/.ai-playbook" "$SHARED_DOCS"
```

Day-to-day: edit files under `projects/.ai-playbook/` in the repo; agents read the same paths via `~/Projects/.ai-playbook/` (or `shared_docs_dir` in `~/.ai-playbook/facts.md`).

Before committing changes under `projects/.ai-playbook/`, scan for sensitive content:

```bash
# Add employer-specific domain patterns from local facts if needed; keep committed examples neutral
rg -n -i 'absolute-home-path|<employer-domain>|api[_-]?key|password|secret' projects/.ai-playbook/
```

## Refresh Commands
```bash
rsync -a --delete --exclude '.DS_Store' ~/.agents/skills/ ./agents/skills/
# claude/skills is a symlink to ../agents/skills; no separate sync needed
# codex/skills is managed by Codex autonomously; not vendored here

# Company ownership docs mirror (optional; resolve company_projects_root from ~/.ai-playbook/facts.md)
# rsync -a --exclude '.DS_Store' --exclude 'tmp/' <company-projects-root>/.ai-playbook/ ./projects/.ai-playbook/company/
```

## Related Files
- `README.md`: overview and usage index for this repository.
- `skill-upstream-catalog.md`: external skill/plugin/harness sources for vendoring and periodic refresh (this directory).
- `AGENTS.md` (repo root): guidance for maintaining **this** skill-library repository only.
- `docs/AGENTS.md`: version-controlled **user-level** cross-project instructions (canonical source for Codex, Claude Code, Copilot CLI, Gemini CLI, Cursor).
- `bootstrap-ai-playbook` skill: creates/updates repo `.ai-playbook/facts.md` (`repo_facts_rel`; no machine paths in repo).
- `projects/.ai-playbook/`: canonical shared cross-project guidelines and this runtime-layout doc; runtime directory symlink at `~/Projects/.ai-playbook/`.
