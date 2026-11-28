# Repository Guidelines

## Project Structure & Module Organization
This repository is a skill library. Each skill under `agents/skills/` is an executable prompt/instruction set packaged as a `SKILL.md`.

- `agents/skills/`: first-party and vendored skills; the canonical skill layer for this repository.
- `projects/.ai-playbook/`: shared cross-project guidelines and agent runtime folder mapping (`agent-runtime-layout.md`).
- `README.md`: source-of-truth index for the skill catalog and usage.
- `.opencode/command/`: local registration target used at runtime; create it locally as needed and avoid committing generated copies.

## Build, Test, and Development Commands
There is no compile/build pipeline. Main workflows are registration and execution.

- Commands live as skills under `agents/skills/`. Each agent loads them from its skill registry or symlink; register or alias them per agent as needed.
- Run a skill in direct mode (Codex example):
```bash
codex exec "$(cat agents/skills/tdd-design/SKILL.md)

Context:
$(cat ./context/tdd-input.md)"
```
- Audit files quickly:
```bash
rg --files
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh   # from instructions repo root; see public_hygiene_scan_script in user facts
```

## Coding Style & Naming Conventions
- Use Markdown with clear section headings and concise, enforceable instructions.
- Prefer imperative language for rules (for example, “Do X”, “Do not Y”).
- Keep skill names kebab-case and descriptive (for example, `tdd-design`).
- For non-trivial specs, include a terminology/core-concepts section near the top.
- Keep examples, Markdown links, and documented repo paths repository-relative; do not commit machine-specific absolute filesystem paths such as `/Users/...`.
- Verify actual on-disk runtime source folders before documenting which agent uses which commands or skills; do not guess from folder names alone.
- Keep detailed agent runtime folder mappings in `projects/.ai-playbook/agent-runtime-layout.md` and let `README.md` summarize and link instead of duplicating the full mapping.

## Skill Design Guidelines
- A skill must provide unique workflow logic or domain knowledge; do not create skills for behavior any competent agent should exhibit by default (for example, "look at existing code before implementing" or "run tests before claiming done").
- Keep the main `SKILL.md` language-agnostic. Extract language-specific details (test runners, framework idioms, CLI commands) into separate files within the skill directory (for example, `java-kotlin.md`, `python.md`).
- **Tool-agnostic design**: Write skills to work across multiple agents (Claude, Cursor, Codex, etc.). Avoid tool-specific references such as `AskUserQuestion`, specific tool names (`Write`, `Edit`, `Bash`), or agent type names (`general-purpose`, `claude-code-guide`). Describe behaviors by intent rather than implementation; for example, use "ask the user" instead of "use AskUserQuestion", "write to a file" instead of "use the Write tool", "launch a sub-agent" instead of "via the task tool". This allows each agent to use its own capabilities while following the same workflow.
- When two skills overlap significantly, merge them; prefer one skill with sections over two skills with duplicated concepts.
- When a skill is only useful in a specific project (not cross-project), it belongs in that project's repo, not in the shared skill registry.
- When a skill is consumed by multiple other skills (cross-cutting), document the integration in both directions: the provider skill lists an "Integration Points" section describing each consumer and how it integrates; each consumer skill adds a specific step in its workflow referencing the provider. This prevents drift and keeps each skill self-contained. When an Integration Points entry describes the peer skill's behavior, verify the claim against that skill's actual steps (read its `SKILL.md`) so the entry cannot over-claim or misattribute the peer's role.
- When a skill produces substantial structured output (multi-section feedback, tables, formatted analysis), write to a temporary Markdown file and print only a summary + file path to the console; the file is the primary artifact for reading. Exception: when the user asks to see or review a document, answer with the document text in chat (see agent_workflow_guidelines.md §69).
- Never hardcode personal paths, org-specific domains, project names, ticket prefixes, or team identifiers in skill files. Externalize environment-specific values to a user facts document (e.g., `facts.md`) and reference them by key. Skills in this repository are public; they must not contain any personal or sensitive information.
- When a connected integration appears to lack an operation, inspect its capability-discovery surface before declaring it unavailable (see `docs/maintenance/development_lessons.md` #53).
- When a skill needs environment-specific configuration (paths, domains, credentials), add a "Configuration (from facts document)" section listing required keys, their purpose, and fallback defaults.
- Every new skill directory must include `LICENSE.txt` (MIT; copy from `agents/skills/plans/LICENSE.txt`). Personal email belongs only in the LICENSE copyright line, not in `SKILL.md`.

## Skill text anti-growth rules
These rules bind every session editing skill text, guidelines, or plans in this repository, and every review panel over such edits; they supersede directive D-12's meanwhile bind, docs/maintenance/operator-directives.md. No existing section absorbs them: the Skill Design Guidelines merge rule prices cross-skill duplication and its other bullets govern authoring and structuring skills, not the growth balance of existing operative text, and the Coding Style single-homing bullets fix documentation-mapping cases, not incident-dossier citation caps or per-file byte budgets, so the absence of a section whose predicate absorbs the case, named with those reasons, is the design input per the admission rule's own second sentence.
- Land the rule, not the story: the incident dossier, with its witness narrative, rejected alternatives, and dates, lives in the backlog row, the analysis document, or a changelog file; operative skill text cites it in at most one line.
- Name the home or the absence: a new top-level arm, section, or field names the existing section it extends and why that section's predicate cannot absorb the case; when no such section exists, that absence, named, is the design input.
- Pay for growth: the repo-wide byte-budget gate (scripts/skill_text_budget.py, promoted to blocking 2026-11-10) is the enforcing instrument for that duty: a change that grows a skill file past its cap deletes equivalent bytes in the same change, the gate's own breach report being the record, and no separate growth-debt note surface is added; the gate's advisory ratchet rows are growth-watch signals, never a review-time blocking input.
- Price unbalanced growth: treat operative text that grew without a deletion as a finding class, recorded as one line in the review panels' existing finding-class documentation, never a new panel duty.

## Testing Guidelines
- Validate skill changes by running the skill with realistic sample context.
- Confirm expected hard gates and required output structure still trigger.
- Ensure README skill names and paths match actual files.
- For `learn` flows, confirm lessons are placed in the correct scope and do not duplicate guidance.
- When reviewing uncommitted changes for confidential data, path leakage, or naming issues, inspect the actual changed file set from `git status --short`, including untracked files, before narrowing the review to a subset of files.
- Before committing skill or instruction changes, run the hygiene scan from `public_hygiene_scan_script` in user facts (exit 0 required; tracked hits outside agents/skills, projects report only). Deny patterns: `public_hygiene_patterns_file`. Personal contact email: only in `LICENSE.txt` copyright lines.
- Whenever a change touches `agents/skills/review-agents/`, run `python3 scripts/check_review_agent_portability.py` (exit 0 required) to keep the shared catalogs free of stack-specific tokens (mirrors the hygiene-scan mandate), and run `python3 scripts/test_review_agent_doors.py` (exit 0 required) so the door-pattern registry (typed-catalog enumeration, helper-retarget-after-door, delivery-slice-meta) keeps its required actions.
- Run the full required inventory with `mise run test:required`; it caps each source suite at 60 seconds and the full run at 300 seconds. Focused runner arguments are for partial diagnosis only. For individual `scripts/` suites, use `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_<name>.py -q` for plain or mixed functions; use unittest discovery only for class-style suites because `scripts/` is not an importable package. A collected count far below the suite file's test-definition count is a runner mismatch, not a small suite.

## Agent-Specific Runtime Safety
- Before host-level changes (package installs, shell profile edits), state execution context (host vs sandbox), expected impact, and rollback plan.
- Prefer isolated environments for Python dependencies used by commands or skills (for example, `$HOME/.agents/venvs/codex-tools`) before system-level overrides.
- Agent-initiated Python runs under the memory guard: `scripts/py_guard.sh` wraps every agent-run Python process, suite, or heredoc (default 1 GiB process-group RSS ceiling; breach kills the group and records `.ai-playbook/memory-guard/incidents.jsonl`); a cap above the default needs the operator-owned ack file (`~/.ai-playbook/memory-guard-acks.json`) plus `--operator-ack` and stays hard-capped at 4 GiB. Admission (2026-11-21, operator-directed ad-hoc): incident row `docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md` (pytest live-surface digest read the 7.5 GB session store twice; operator kill), catch frequency rare, false-positive cost bounded by the ack path, review 2027-02-21.
- Run repo-local trusted Python scripts with plain `python3`; reserve `-I` for untrusted-content reads (see `projects/.ai-playbook/python_guidelines.md` #40).
- Verify package availability in the selected package manager before proposing an install path.
- If a command is interrupted or aborted, verify partial side effects first, report the current state, then continue.
- A value quoted from conversation context is not evidence: before any precision-critical step (commit, landing, lock handling, digest verification), re-derive every digest, path, flag, or identifier from disk, and stop on a cross-check mismatch until it is resolved. The same bar binds a review fold's input: verify each folded finding's load-bearing premise against the source before writing it (docs/maintenance/development_lessons.md #423).
- When a public site's search requires an interactive challenge and the user offers to solve it, open the supplied link in the live browser and resume the lookup afterward (see `projects/.ai-playbook/development_lessons.md` #465).
- Placement resolves from the project facts' `worktree_policy` key under the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`): under the worktrees resolution the run owns a worktree on its own branch and lands with `scripts/land_squash.sh`, never committing in the primary checkout, including the direct-to-main writers (investigate entries, backlog capture, learn, plan checkpoints); under the primary resolution the primary checkout on the run's task branch is the placement root; an absent facts document or an absent key defers to the documented consumer defaults the Project worktree policy names. Ceremony-record digest requirements are pinned in docs/maintenance/development_lessons.md #82.
- Shell tool calls reset cwd to the primary checkout between calls: in ad-hoc-worktree phases re-enter the worktree in every command and verify toplevel before writes or commits (see docs/maintenance/development_lessons.md #43).

## Machinery admission protocol

- Backlog admission: only findings not related to the current feature become backlog rows; related findings are fixed in the same run or dropped as not important now. Owner: `receiving-review` Backlog capture.

- For slow, failing, missing, or ineffective gates, consult [Dev Quality Gates](https://github.com/mokevnin/dev-quality-gates) and its `docs/adopt.md`; verify current official docs and repo fit.
- Admission witness: new machinery (a gate, check, validator, receipt, seal, pin, ledger, or duty sentence) needs a witness: an incident from a project other than this repository, or an answered question file (`docs/history/questions/`) that approves it. An incident inside this repository alone never qualifies. The operator's answer counts as the explicit approval of net growth. Existing machinery is grandfathered. Every blocking addition cites its witness (link), expected catch frequency, false-positive cost, and sunset/review date.
- New machinery lands warning-only or read-only. Promote it only after a true catch, and record its sunset and promotion criteria in the commit or plan. Default to fewer blockers: name what each machinery plan removes or simplifies; a promoted blocker retires or demotes an existing blocker in the same change, unless the operator's answer approves the net growth.
- Delete before hardening: a fix to harness machinery runs the cause pass and prefers a lean option; it adds machinery only when it has a witness under the admission witness rule above. The cause check, the cause pass, and the Question standard live in the `root-cause` skill.
- Bounded repair: when a gate blocks, use a bounded retry, skip-with-report, or park-for-operator. Do not edit a gate or validator mid-lane without a plan. An explicit operator direction issued in the blocked lane's session while the block stands authorizes diagnosis, an in-authority safe workaround, rerunning the refused gate, and continuing the interrupted work only to the lane's existing completion boundary. It never authorizes editing or bypassing that gate or validator, new machinery, or work beyond that boundary. If unresolved, use the listed responses.
- Interactive operator-directed ad-hoc changes (a same-session change ordered by the operator outside the exec lane's Ad-hoc backlog arm) to machinery or operative text (gates, validators, scripts, hooks; skill files, guidelines, maintenance modules) claim done only after a focused doing-code-review panel over the full change delta with blocking findings folded first, per that arm's panel semantics (`agents/skills/maintenance/decisions.md`), never restated here, and where the interactive path lands commits each landing commit carries the arm's `Ad-hoc-panel-pass` receipt line in the arm's shape; trivial docs fixes (pure typo, wording, or formatting with no machinery or operative-text content) stay outside. Admission (2026-11-21, operator direction "We should never do ad-hoc changes without focused review panel"): incident row `docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md`, expected catch frequency every interactive machinery or operative-text ad-hoc landing (rare but load-bearing), false-positive cost one panel round on a small change bounded by the blast-radius scope, review 2027-02-21.

## Vendored Asset Sync Rules
- When syncing vendored agent assets (`agents/skills/`), apply full bidirectional sync: add new items, update changed items, and remove items that no longer exist in the source. Use `rsync --delete` semantics.
- Before syncing, diff source vs repo to identify additions, updates, and deletions explicitly.
- When a runtime source directory is itself a symlink (e.g. `~/.claude/skills → ../.agents/skills`), mirror this with a symlink in the repo (e.g. `claude/skills → ../agents/skills`) rather than a separate copy.
- After every sync or import of external files, scan all changed files for absolute paths and sensitive information (company domains, employee names, internal service names, environment names, internal URLs, credentials). Run the hygiene scan from user facts before commit. Mask sensitive content in both the repo copy and the origin source before committing.
- Do not vendor skills that are managed autonomously by an agent (e.g. `~/.codex/skills`). Only vendor skills from registries you manage directly (e.g. `~/.agents/skills`).
- A runtime-side catalog edit (per review-plan Iteration Discipline rule 5) must either land the vendored copy in the same run when the file is in the plan's scope, or leave a tracked landing path (a vendored-sync backlog item naming the changed files); never strand the vendored twin as orphan dirt.
- A run that files durable records lands them in the same run or leaves a tracked landing path; never strand them as untracked residue.
- Do not add a parallel command-file layer that duplicates a skill in `agents/skills/`; the skill is the canonical form. Remove the duplicate command copy and update all doc references to point to the skill.
- When removing or replacing a cross-cutting skill module (for example deleting a shared file under `agents/skills/_shared/` in favor of an on-demand skill), complete the migration in one pass: update every consumer skill reference, README and `agent-runtime-layout.md` catalog entries, migration templates, verify-script repo fingerprints, and bidirectional Integration Points before merge. Run `rg` for the deleted path after edits.
- `agents/skills/grilling/` and `agents/skills/grill-with-docs/` carry a deliberate local fork of their upstream sources (answer-state rule family, opt-in phrase, decision receipts, question economy, cadence rewrite, integration points; see each file's Local fork notice). An upstream sync of these directories must re-apply the fork from git history of these paths or consciously drop it with the decision recorded; never overwrite the fork silently. `agents/skills/i-have-adhd/` carries the same class of deliberate local fork (the portable `when_to_use` slash-only gate beside `disable-model-invocation`; see its Local fork notice), and the same re-apply-or-drop rule applies to an upstream sync of that directory. `agents/skills/handoff/` carries the same class of deliberate local fork (the portable `when_to_use` slash-only gate beside `disable-model-invocation`; see its Local fork notice), and the same re-apply-or-drop rule applies to an upstream sync of that directory.

## Workflow verb routing

Workflow verbs resolve to their owning skill under `agents/skills/` before improvised work: read its `SKILL.md` and follow its stages, gates, and artifact contract. Verbs without an owner use ordinary context gathering. Release-summary claims follow lesson #85 in `docs/maintenance/development_lessons.md`; cleanup reports follow lesson #424's run-scoped resource reporting guidance.

## Scheduling asks (verb contract)
- A "schedule at ..." ask schedules: list existing automations first, then create or patch one carrier (a live carrier already covering the ask's window and mandate is patched or reported, never stacked; see docs/maintenance/development_lessons.md #86), then report the automation id and its next fire time; it never executes the payload in the same turn. The contract governs any ask that names a future fire time for a payload, whatever its verb (a "resume at TIME" ask for a parked run included): the deciding turn arms or patches one carrier, reports the automation id and its next fire time, and never executes the payload in the same turn.
- When the ask's time token is a compact `H-M`/`HhMM` form or is otherwise ambiguous, read it as the single time `H:MM` with the am/pm marker applied, and confirm by asking one question whose options each name the CONCRETE resolved clock time (for example "21:17"), never a restatement of the shorthand; no carrier is armed on an inferred reading (lesson 220, docs/maintenance/development_lessons.md). When no operator can answer that confirmation question (an automation-born or otherwise unattended session), the session records the ambiguity, arms no carrier, and reports the ask as unscheduled per this section's convention.
- Satisfaction is session-owned: an ask is satisfied only by an automation record the asking session itself created, or its own record that it patched, whose id and next fire time the report carries; an automation record from another session (or any other carrier, such as a launchd job) is deconfliction context, never satisfaction; a fired carrier whose session errored with zero post-run content-bearing assistant records is never satisfaction of its ask (docs/maintenance/development_lessons.md #444): the ask is reported dropped, never silently unsatisfied.
- Deconfliction rides the created payload (re-derive from disk; skip-if-done, and report, when a parallel carrier already did the work; when the payload's work is not re-derivable from disk, the report names the overlapping carrier and the shared fire time), never a create refusal, and a session that cannot create after exhausting the scheduling fallback its runtime overlay sanctions reports the ask as unscheduled, never satisfied by reference.
- In a cap-refused bound session, the ask's fallback requires the delete-own-spawner leg exhausted first, per the operator-ordered schedule surface paragraph in agents/skills/maintenance/zcode.md, which owns this clause's ordering; a fallback armed without that leg's recorded deletion attempt or a proven-absent deletion primitive is an unscheduled ask, never satisfaction. (This clause supersedes, for exactly this clause, this section's standing sibling-span fence against delete-own-spawner and cap-refusal vocabulary; the fence still governs the section's other text.)
- At a create refusal naming the runtime's global retained-task limit, the asking session exhausts the read-only census-and-report arm in agents/skills/maintenance/zcode-scheduling-primitives.md before reporting the ask unscheduled: list the fleet, classify live versus lingered (completed or disabled) one-shots and recurring carriers, report the safe-deletion candidates, and stop; the census deletes nothing, and the ask still reports unscheduled until the operator clears room.
- A standing pending re-arm (a parked carrier-restoration record plus payload) takes precedence over a new one-shot execution ask: a user-started session holding the pending re-arm with one automation creation available restores the maintenance carrier first and spends the sole creation on it, then reports the execution ask as unscheduled, never satisfied by reference.
- An automation-born reduced-toolset session keeps session-owned satisfaction semantics: it preserves the pending record and payload for the next capable session and never treats another session's or another carrier's record as satisfaction of the ask.

## Commit & Pull Request Guidelines
Use short, clear subjects and keep each commit scoped to one logical change.

- Preferred commit style: `<area>: <concise summary>`.
- When a change completes a backlog item, delete its file from `docs/history/backlog/` in the same change. No `Status:` flip and no move. A record that cites a closed item as its witness cites the commit that deleted it or the covering plan under `docs/history/plans/completed/`.
- PRs should include changed skill files and rationale.
- PRs should call out behavior changes in skill gates/output.
- PRs should update `README.md` when skill names, paths, or usage changes.
