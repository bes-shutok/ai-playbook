# Useful Agentic Skills Setup

## What This Repo Is
This repository is a skill library: first-party workflow skills live under `agents/skills/`, alongside vendored shared agent skills, Claude skills, and Codex skills mirrored from the local home directory.

For the verified runtime source-to-repository mapping used on this machine, see [projects/.ai-playbook/agent-runtime-layout.md](projects/.ai-playbook/agent-runtime-layout.md). For external skill sources to consult when extending the registry, see [projects/.ai-playbook/skill-upstream-catalog.md](projects/.ai-playbook/skill-upstream-catalog.md).

Skills can be used in two ways:
1. Skill mode: each agent loads skills from `agents/skills/` (directly or via its own registry or symlink); register or alias them per agent as needed.
2. Direct file/manual mode: pass a `SKILL.md` file's content to `codex`, `opencode`, or `claude`, or paste it manually in an interactive session.

## Repository Layout
```text
.
├── agents/
│   └── skills/
│       ├── agents-best-practices/   # vendored harness design (loops, permissions, evals, MCP)
│       ├── bootstrap-ai-playbook/   # repo .ai-playbook/ bootstrap (once per project when triggers fire)
│       ├── doc-hierarchy/
│       ├── doc-hierarchy-migrate/
│       ├── doc-hierarchy-upkeep/
│       └── i-have-adhd/             # vendored ADHD-friendly output style
├── claude/
│   └── skills/
├── codex/
│   └── skills/
│       ├── .system/
│       ├── doc/
│       ├── openai-docs/
│       ├── pdf/
│       └── security-best-practices/
├── docs/
│   ├── AGENTS.md
│   └── scan-public-hygiene.patterns.example
└── projects/
    └── .ai-playbook/
        ├── agent-runtime-layout.md
        └── *-guidelines.md
```

- `claude/skills/`: symlink to `agents/skills/`, mirroring `~/.claude/skills → ~/.agents/skills`.
- `projects/.ai-playbook/`: shared cross-project guidelines plus runtime-layout documentation; mirrored at `~/Projects/.ai-playbook/` via directory symlink.

## Agent Folder Map
- Shared skills such as `$learn` come from `~/.agents/skills` in the current setup.
- Claude Code uses `~/.claude/skills` (symlink → `~/.agents/skills`); mirrored as `claude/skills → ../agents/skills`.
- Codex manages its own skills in `~/.codex/skills` autonomously and they are not vendored here.
- OpenCode uses `~/.opencode/command` for registered command copies.
- Copilot loads skills from `~/.copilot/skills` as plain copies (no shared symlink); global instructions via `~/.copilot/copilot-instructions.md` symlink chain.
- Gemini CLI discovers skills from `~/.agents/skills` (no separate `~/.gemini/skills` symlink needed). Antigravity global skills live under `~/.gemini/config/skills/` (symlink to the shared registry). Global instructions via `~/.gemini/GEMINI.md` (`@` import of `docs/AGENTS.md`).
- See [projects/.ai-playbook/agent-runtime-layout.md](projects/.ai-playbook/agent-runtime-layout.md) for the full verified mapping and mirror rules.

## Skill Catalog
| Skill | File | What It Does | Key Behavior |
|---|---|---|---|
| `release` | `agents/skills/release/SKILL.md` | One-command release: squashes the unpushed `main` pile into a few feature commits, writes a plain-language `CHANGELOG.md` entry, and publishes to the remote. | Gated publish: a pre-rewrite backup ref (`refs/release-backup/*`), a tree-identical final-tree gate, a privacy scan over every published blob and message, and a plain fast-forward push of the verified tip, never forced; the rewrite runs in an ad-hoc worktree and `main` moves by compare-and-swap, so uncommitted work survives every run. A recovery mode publishes a lease-bound force after explicit operator authorization. |
| `jira-workflow` | `agents/skills/jira-workflow/SKILL.md` | Jira workflow: create/update Jira stories, create git branches from tickets, and build bug/incident tickets. | "Bug / Incident Ticket Format" section: strict ticket size limit (`<= 800 chars`, target 400), abbreviations clarified on first use, over-limit escalation asks the user what to trim; deep detail moves to a temporary Markdown document. |
| `root-cause` | `agents/skills/root-cause/SKILL.md` | Finds the cause of a recurring or self-made problem before a fix is framed: records the cause check, runs a six-step cause pass when a trigger fires, and asks the operator only when no lean cause fix exists. | Triggers come first (recurrence, machinery on machinery, shallow fix, scope); the why table keeps competing branches with evidence marks; helper script `scripts/cause_check.py`. |
| `answer` | `agents/skills/answer/SKILL.md` | Owns the answer side of operator questions once a question file exists for the operator: presents the question, records the answer, routes the adjudication of blocked work, and disposes the served file. | Dictionary-first presentation (one plain line per term before the question text, the full file shown in chat); faithful spelling-cleaned recording of the operator's reply in the answer field with confirmation on doubt; routing to the Question-file closeout and Answer-recording disposition duties of `agents/skills/plans/plan-lifecycle.md` without restating them; the digest residue check via `scripts/cause_check.py digest --repo .` for answered files standing in the open folder. |
| `tdd-design` | `agents/skills/tdd-design/SKILL.md` | Generates a Technical Design Document with strict completeness rules. | Fixed sections 1–11 plus completeness/closure, semantic non-collapse, required-fields enforcement, traceability, and force diff completeness gates. |
| `learn` | `agents/skills/learn/SKILL.md` | Extracts lessons from communication and applies documentation governance rules. Captures skill-usage issues as high-priority backlog items in the skills repo and commits its own learn-authored skills-repo artifacts. | Classifies lessons, enforces placement scope rules, and requires retroactive consistency checks. Invoked as a skill (`$learn`). |
| `review-confluence-doc` | `agents/skills/review-confluence-doc/SKILL.md` | Reviews RFC/TDD documents on Confluence for quality, clarity, and actionability. | Fetches Confluence page via Atlassian MCP, provides structured feedback on console, optionally posts accepted feedback as a page comment. |
| `confluence-page-sync` | `agents/skills/confluence-page-sync/SKILL.md` | Publishes and synchronizes local documents (RFCs, TDDs, design docs) to Confluence. | Full-body page updates, parent/child page creation, Mermaid diagram integrity via stored-HTML verification, and the Confluence version/source-revision ledger in the repository sync manifest. |
| `execute-plan` | `agents/skills/execute-plan/SKILL.md` | Orchestrates plan implementation one task at a time through native delegation, with parent-inline fallback. | Hard-gates every checklist item through the executable plan-task inclusion rule before implementation; retains independent parallel review panels and one fresh blocking-clean exit. |
| `plan-stack` | `agents/skills/plan-stack/SKILL.md` | Authors a single implementation plan whose ordered tasks map to a linear pull request stack. | Requires disjoint file ownership, earlier-only dependencies, and an independent validation witness for each task branch. |
| `execute-plan-stack` | `agents/skills/execute-plan-stack/SKILL.md` | Executes a stack plan as serial task branches and draft pull requests. | Verifies task-specific evidence and the target suite policy's per-task requirement against each task commit before creating a draft against its predecessor and requesting the configured team reviewer. |
| `unit-test-runner` | `agents/skills/unit-test-runner/SKILL.md` | Runs the requested test scope using the repository's matching runner instructions. | Keeps scope classification and reporting generic; Java Maven projects use the linked `maven.md` adapter for JDK, Surefire, and Failsafe details and the execution environment's auth-failure handoff. |
| `maintenance` | `agents/skills/maintenance/SKILL.md` | Unattended scheduler turn that surveys backlog, plans, and quota, then dispatches execution and authoring children fill-to-cap until the fleet cap of four or a standing hold binds. | Decision order: across `author`, `exec`, and `dual` modes, every active lane picks the most urgent eligible piece first (active blockers and broken gates, then higher urgency or priority, origin class, and recurrence signals, with age as tiebreak only). Execution (`exec` and `dual`) selects from one urgency-ordered candidate set of dispatchable plans (digest-intact preferred on equal urgency), ready exec entries (`docs/history/prompts/exec/`), and directly ad-hoc-eligible backlog items (landing plan-free under the doing-code-review panel pass); authoring (`author` and `dual`) selects from ready plan entries (`docs/history/prompts/plan/`) and uncovered backlog items in urgency order, then no-op. Per-session modes: a session binds author, exec, or dual at launch from its directive wording and never persists the mode; a starved mode switches to the other lane's work in the same session, effort following the switched work; a company-profile or undeclared project runs survey-only in every mode (the class guard). Dual lane: executions are worktree-isolated fleet members counted toward the fleet cap of four; landings serialize under the merge landing lock, and authoring children run alongside executions. Failure cap: three consecutive no-progress child outcomes stop scheduling until a human clears the alert. Runtime files: `agents/skills/maintenance/codex.md` (Codex quota adapter) and `agents/skills/maintenance/zcode.md` (ZCode runtime overlay and quota adapter). |
| `investigate` | `agents/skills/investigate/SKILL.md` | Pre-authoring investigation that turns a backlog item or group into a tracked prompt-entry file with a recommended plan-creation prompt and rejected-alternative dispositions; complements `plans` Phase 1 and the maintenance monitor step. | Runs autonomously with no user interview through four stages (group discovery, issue archaeology, possibility space, entry file emission), classifies the investigated item with the work-type verdict (plan-worthy or ad-hoc-able per the maintenance skill's eligibility test), and adds one entry file under `docs/history/prompts/plan/` (plan-worthy) or `docs/history/prompts/exec/` (ad-hoc-able). Hard gates: never executes or dispatches anything (ends at the entry file), never cited as a plan's `Backlog origin`, repo-relative paths only. |
| `session-rem` | `agents/skills/session-rem/SKILL.md` | Combines local profiles in one private report, tracks each source separately and catches up to 30 days of missed sessions; once a month it proposes repeated work patterns as skill candidates. | Coverage line per store (missing or changed stores are reported, never errors), bounded head-and-tail reading under the memory guard, digests kept outside the tracked tree, and no skill file written before the operator approves a candidate. |
| `self-heal` | `agents/skills/self-heal/SKILL.md` | Recovers authorized progress before a workflow pauses on a blocker or repeated review cycle. | Diagnoses the refusal, seeks the smallest safe workaround, and retries within existing workflow limits; unresolved blockers get a durable backlog item and `investigate` pass. Review-cycle recovery assesses convergence and may carry out one already-authorized coherent simplification. It never bypasses user decisions, authorization, hard gates, or retry budgets. |
| `plans` | `agents/skills/plans/SKILL.md` | Full plan lifecycle: create, edit, and complete implementation plans. | Applies the checklist inclusion gate: executable plan tasks only. External prerequisites stay under Ship when and are never exception-admissible. Release-gate checklist exceptions require a bound receipt, why executable now, and completion evidence. Phase 1 confidence gate routes low-confidence unclear points to `grill-with-docs`; high-confidence points are listed as `## Assumptions`. Completion archives the plan; superseded plans archive instead of deletion. |
| `review-plan` | `agents/skills/review-plan/SKILL.md` | Reviews implementation plans for correctness, completeness, and risk. | Treats checklist inclusion failures as blocking. External prerequisites never clear via exception. A release-gate exception passes only with bound receipt, why executable now, and completion evidence. Plan contradictions and stale cross-references lead with the `consistency` lens; runtime bugs, test gaps, and wiring gaps keep their lead lenses. Findings in completed history artifacts are immutable context: pointer or successor in the living SOT, never edits to the artifact body. |
| `doc-hierarchy` | `agents/skills/doc-hierarchy/SKILL.md` | Company service documentation hierarchy schema (Layer 1/2/3 layout, path resolution, migration-complete signal). | Read-only reference for where doc types belong; migration-complete signal includes `.ai-playbook/facts.md`; consumer skills read path keys from `.ai-playbook/facts.md`. Defines document states (living SOT vs completed history artifact), and the user-confirmed freeze transition. |
| `doc-hierarchy-migrate` | `agents/skills/doc-hierarchy-migrate/SKILL.md` | Execute documentation hierarchy migration (Steps 0→6): classify, git mv, scaffold, verify. | Includes `scripts/verify-doc-hierarchy.sh` gates; run from skill install with `REPO_ROOT` set to the service repo. |
| `doc-hierarchy-upkeep` | `agents/skills/doc-hierarchy-upkeep/SKILL.md` | Keep Layer 1 and Layer 2 docs current after code changes on migration-complete repos. | Requires migration-complete signal; same PR/session as behavior or contract changes; refuses edits to completed history artifacts (registry freeze; pointer or successor in the living SOT instead). |
| `bootstrap-ai-playbook` | `agents/skills/bootstrap-ai-playbook/SKILL.md` | Bootstraps the gitignored repo agent runtime dir (`.ai-playbook/`). | Gitignore gate, on-disk path discovery, `.ai-playbook/facts.md` creation or refresh; runs once per project when triggers fire (not every session); consumer skills read cached TOML keys from `.ai-playbook/facts.md`; missing run-policy surfaces route into the project-profile interview (worktree placement, project class and ownership status, priority profile). |
| `agents-best-practices` | `agents/skills/agents-best-practices/SKILL.md` | Provider-neutral agent harness design and audit reference. | MVP blueprints, tool/permission matrices, workflow orchestration theory, skills/MCP governance, evals, and launch checklists; complements `how-to-write-skills`, `learn`, `plans`, and `execute-plan`. Vendored from upstream (see `agent-runtime-layout.md`). |
| `rfc-design` | `agents/skills/rfc-design/SKILL.md` | Create, edit, or review Design RFCs in Markdown. | Mode router (create/edit/review-local), tiered review pass (default agents include architecture, simplification, documentation; concurrency when matched at any depth), staging review under `{reviews_dir}/` per `review-staging`, regression evals in `references/eval-cases.md`; section template in `references/rfc-sections.md`; Confluence pages: reviews via `review-confluence-doc`; publishing via `confluence-page-sync`. Closure freezes the RFC instead of editing its body. |
| `review-staging` | `agents/skills/review-staging/SKILL.md` | Plain-markdown review record layout and file naming under `{reviews_dir}/`. | Fixed headings, finding severity groups, one `ready=yes` or `ready=no` verdict line. Consumed by all review orchestrators. |
| `review-loop` | `agents/skills/review-loop/SKILL.md` | Repeat review-fix-done until one fresh review has zero unresolved blocking findings. | Starts with the five-worker panel, uses targeted post-fix workers, and applies fix-risk triage (backlog over fold) when fixes keep regenerating findings. |
| `cursor-agent-diagnose` | `agents/skills/cursor-agent-diagnose/SKILL.md` | Diagnose Cursor IDE agent runtime failures (shell, hooks, skills, done lock, gh account). | Ordered checklist with bundled `run.sh`; distinguishes IDE bugs from local config; minimal recovery map. |
| `grilling` | `agents/skills/grilling/SKILL.md` | One-question-at-a-time decision interview until shared understanding. | Complements `premortem` (failure modes) and `plans` Phase 1; use when the user asks to grill a plan or design. |
| `domain-modeling` | `agents/skills/domain-modeling/SKILL.md` | Active ubiquitous-language and ADR discipline. | Glossary paths plus file-per-ADR home (`docs/maintenance/adr/`) and one-line ADR index (`project-decisions.md`) aligned with doc-hierarchy; pairs with `grilling` via `grill-with-docs`. |
| `handoff` | `agents/skills/handoff/SKILL.md` | Compact the session into a handoff doc for a fresh agent. | Output under `{tmp_dir}/handoff/` when repo facts exist; format aligned with `agents-best-practices` compaction handoff. |
| `i-have-adhd` | `agents/skills/i-have-adhd/SKILL.md` | ADHD-friendly output style: lead with the next action, number steps, no preamble/closers. | Opt-in via `/i-have-adhd`; off with "stop adhd mode". Vendored from [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd); see `agent-runtime-layout.md`. |
| `transcription-cross-check` | `agents/skills/transcription-cross-check/SKILL.md` | Cross-check duty for transcription into forms, invoices, summaries, and records: dedupe, verify from source, canonical values, receipt. | Three duties in order (dedupe on the amount+date+merchant key with an equivalent-fields adaptation, re-read each field's source region at write time, reuse persisted canonical values from the facts document) and a required receipt (entries deduped with keys, fields verified with exceptions flagged, canonical values reused versus derived); near-duplicates stop the write. Behavioral acceptance measured by the follow-through friction-audit lane. |
| `agterm` | `agents/skills/agterm/SKILL.md` | Drive the agterm macOS terminal app programmatically via `agtermctl` (sessions, workspaces, windows, splits, overlays, HUD, pick, events, agent status). | Runtime-agnostic core plus `agent-runtimes.md` per agent CLI (Claude Code, Codex, Cursor, Copilot, ZCode, OpenCode, Pi): launch/resume lines, `session restore` reattach, status-hook wiring, skill install locations; bundled `scripts/show-image.sh` renders an image inline via an overlay. |

Other vendored skills (`done`, `github-pr-workflow`, `receiving-review`, `doing-code-review`, `review-plan`, `tdd-guide`, etc.) live under [`agents/skills/`](agents/skills/). Browse that directory for the full set; register or invoke by skill path the same way as the table entries above.

## Scripts
| Script | What It Does |
|---|---|
| `scripts/execute_plan_runtime.py` | Three CLI operations only: `precondition`, the carrier-liveness check, and the report-only strand-liveness consult. It owns no execute-plan claims, worker lifecycle, recovery, or wake scheduling. |
| `scripts/runtime_capabilities.py` | Plan checklist and criterion helpers plus the hook-probe inventory loader. |
| `scripts/facts_paths.py` | Facts-file key resolution and repo-anchor/project-key derivation (stdlib leaf). |
| `scripts/lessons.py` | Single CLI entry point for the lessons tool family: subcommands `index`, `adopt`, `classify`, `migrate`, `recall`, `read`, `append`, and `selftest` (`--all` or per-module) delegate to the importable `lessons_*.py` libraries, which keep no standalone dispatch of their own (`index`/`read`/`append` accept a sharded corpus root such as `docs/maintenance`). Invoke the family only through this hub; a direct module invocation is a silent no-op. Run `python3 scripts/lessons.py selftest --all` for the built-in selftests. |
| `scripts/plan_readiness.py` | Plan readiness check called by the execute-plan and done boundaries: the plan has a `### Task N` heading, is not under `rejected/`, meets the cause-gate rule when it is in Gate scope (valid header lines and a lean or answered resolution), and its latest plain-markdown review round says `ready=yes`. |
| `scripts/check_lesson_scope.py` | Lesson scope duplicate validator for the done landing posture (the commit run's lesson-scope audit): flags a full rule body near-verbatim duplicated between a project lessons corpus and the company guidelines master (exit 0 clean/cold start, 1 duplicate, 2 usage/IO error or unclosed code fence). Deployed at runtime as a per-file symlink under ~/.ai-playbook/scripts/; done warns and continues when absent. |
| `scripts/check_backlog_inbox_location.py` | Rejects files matching backlog-inbox filename shapes outside the backlog home (tracked tree plus untracked files in named hot dirs). Rule-1 hot dirs come from the optional `backlog_hot_dirs` facts key (whitespace/comma-separated repo-relative string that replaces the built-in defaults; a blank key or an empty effective set warns and falls back to the defaults, while invalid or absent entries warn and are dropped with surviving entries staying active). Run `python3 scripts/check_backlog_inbox_location.py --selftest` for the built-in selftest. |
| `scripts/rearm_on_touch.py` | Mechanical rearm-on-touch check mirroring the maintenance skill's Step 0 duty: reads the scheduler state file state-first, classifies the loop state, applies the listing-gated bookkeeping edits, and emits a verdict or an explicit skipped-reason line; never calls automation primitives itself. |

## Required Test Suite

Install mise and ensure the repository test virtual environment exists at `~/.agents/venvs/ai-playbook-test`. Run the complete, freshly inventoried Python suite with:

```bash
mise run test:required
```

The runner uses an 8-worker cap, limits each source test script to 60 seconds, and writes its complete report to its own file `docs/tmp/test-reports/<UTC time>-<pid>.json`; at run end it copies that report to `docs/tmp/test-suite-fast-feedback-runner-report.json` (the latest copy), and it deletes report files older than 7 days in that directory. The cap follows the latest exact wrapper diagnostic: all 145 cases completed in 83.6 seconds with eight workers and no per-test timeout, while previous 16-worker capped profiles stalled before collection. This is a resource-conscious default, not proof of the 60-second source or 300-second suite targets. Each gate run first takes one machine-wide slot (an exclusive `flock` on a file in `~/.ai-playbook/runtime/test-slots/`, which must be writable; if it is not, the run prints `slot dir unavailable, running without a slot` and goes on). The 270-second run clock starts after the slot is held, and the mise guard is 2150 seconds (up to 1800 seconds of slot wait plus the run). Settings: `AI_PLAYBOOK_TEST_SLOTS` (slot count, default `max(1, cpus // 8)`), `AI_PLAYBOOK_TEST_SLOT_DIR`, `AI_PLAYBOOK_TEST_SLOT_WAIT` (seconds, default and maximum 1800), `AI_PLAYBOOK_TEST_SLOT_POLL` (seconds, default 5). Runs started by the gate itself get `AI_PLAYBOOK_TEST_SLOT_HELD=1` so they skip the slot wait; exporting that variable in a shell skips the slot for that shell's runs, and also skips the delete of the old latest copy and the 7-day report sweep (a held run still copies its own report over the latest copy at its end). Set it only for nested runs, not as a standing shell export, because it defeats the machine-wide load cap. The runner exits 75 (`gate busy`) when no slot is free after the wait, and 76 when the run is a load flap (a timeout or accounting error with zero test failures and zero test errors); `scripts/land_squash.sh` retries a load flap up to 3 times, but stops early with `hanging test suspected: <suites>` when the same suite has an own-limit timeout (the runner lists it in `timed_out` on its last output line) on two runs in a row (when the summary line is missing or unusable the check is skipped and the retries run as before). For bounded diagnosis, pass runner options after `--`, for example `mise run test:required -- --suite scripts/test_example.py --workers 1 --suite-timeout 60`; a focused run is partial and does not replace full-suite acceptance.

## Usage Examples (Hybrid)
### A) Skill Invocation
```text
# Invoke via your agent's skill mechanism (by name or trigger phrase), examples:
rfc-design <PRD + architecture + service docs context>
tdd-design <TDD template + PRD + architecture + service docs context>
jira-workflow "create a bug ticket: <incident summary + impact + expected behavior + references>"
```

### B) Direct File / Manual Mode
```bash
# Codex CLI (non-interactive)
codex exec "$(cat agents/skills/rfc-design/SKILL.md)

Context:
$(cat ./context/rfc-input.md)"

# OpenCode CLI (non-interactive)
opencode run "$(cat agents/skills/tdd-design/SKILL.md)

Context:
$(cat ./context/tdd-input.md)"

# Claude Code CLI (non-interactive)
claude -p "$(cat agents/skills/jira-workflow/SKILL.md)

Context:
$(cat ./context/incident-input.md)"
```

```text
# Interactive fallback (codex / opencode / claude):
1) Start your CLI in interactive mode.
2) Paste the target SKILL.md content.
3) Append task-specific context and inputs.
4) Execute and iterate.
```

## How to Add a New Skill
1. Create `agents/skills/<name>/SKILL.md` with a kebab-case name and frontmatter (`name`, trigger-phrase `description`).
2. Copy the MIT `LICENSE.txt` from `agents/skills/plans/LICENSE.txt` into the new skill directory.
3. Add the skill to the catalog table in this README.
4. Add bidirectional Integration Points: the provider skill lists its consumers; each consumer references the provider in its workflow.
5. Run the public hygiene scan from repo root (`bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`; exit 0 required) before committing.

## Vendored Agent Assets
Refresh the mirrored agent assets from the local home directory with:

```bash
rsync -a --delete --exclude '.DS_Store' ~/.agents/skills/ ./agents/skills/
# claude/skills is a symlink to ../agents/skills; no separate sync needed
# codex/skills is managed by Codex autonomously; not vendored here
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh   # from repo root; see public_hygiene_scan_script in user facts
```

Source mapping:
- `~/.agents/skills` -> `agents/skills`
- `~/.claude/skills` -> `claude/skills`
- `~/.codex/skills` -> `codex/skills`

## Lessons Learned
1. After a series of back-and-forth iterations, invoke the `$learn` skill to capture misunderstandings, mistakes, and corrections so the same issues are less likely to repeat.
2. Use `$learn` to capture lessons and propagate them into documentation, instruction files such as `AGENTS.md`, and skill files.
3. For tool dependencies needed by commands/skills, prefer an isolated shared virtual environment over mutating system-managed Python installations.
4. Before changing host-level tooling, state execution context and impact; if a command is interrupted, verify partial side effects before continuing.

## Current Status
- All first-party workflows in this repo are exposed as skills under `agents/skills/`.
- Shared agent skills, local Claude skills, and local Codex skills are now vendored into this repository.
