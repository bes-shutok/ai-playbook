---
name: how-to-write-skills
description: Comprehensive guide for creating effective agent skills. Use when writing new skills, restructuring existing skills, or understanding skill patterns and best practices.
---

# How to Write Agent Skills

Master creating effective, discoverable, well-structured agent skills that work across AI coding environments.

## Quick Start

This example creates a shared skill. For a project skill, use the [project path](#4-wrong-location) in both commands.

```bash
# 1. Create the skill directory from the skills repository root
mkdir -p agents/skills/my-skill

# 2. Create SKILL.md with frontmatter
cat > agents/skills/my-skill/SKILL.md << 'EOF'
---
name: my-skill
description: What this skill does. Use when [trigger contexts like specific keywords, tasks, or scenarios].
---

# My Skill

Brief description of what this skill does.

## When to Use

- Specific scenario 1
- Specific scenario 2

## How It Works

Step-by-step explanation...

EOF
```

**With optional fields:**

```text
---
name: my-skill
description: Read and analyze code. Use when reviewing code quality or searching for patterns.
allowed-tools: Read, Grep, Glob  # Restrict to read-only tools
model: haiku                     # Use faster model for simple tasks
---
```

Finish with [discovery and review](#testing-your-skills).

## Core Principles

### 1. Progressive Disclosure

Skills use a three-level context loading system:

**Level 1: Metadata** (always loaded)
- Frontmatter with `name` and `description`
- Determines when to trigger the skill

**Level 2: SKILL.md Body** (loaded when triggered)
- Core instructions and guidance
- Should be focused and essential

**Level 3: References** (loaded as needed)
- Detailed documentation in `references/`
- Examples, templates in `assets/`
- Loaded only when specifically referenced

### 2. Conciseness is Key

Keep SKILL.md focused:
- **Essentials only** in main file
- **Details** in references/
- **Examples** in assets/
- Follow the shared ASD-STE100 Issue 9 policy in [docs/AGENTS.md](../../../docs/AGENTS.md); keep the full policy there. Check each file before you finish: run `python3 scripts/check_sentence_length.py <file>` and make its report pass. Then check the words. A word that is not everyday English must have a home. The home is a name (a file, a command, a tool), an entry in `docs/maintenance/glossary.md`, or a term section of the same file.
- **Domain gates only:** do not add lengthy tool-choice, retry-loop, or verification guardrails to compensate for default agent behavior (wrong tool, unverified edits, confirmation loops). State format, scope, and workflow gates; keep procedural "how to edit" rules to one short paragraph when needed.

### 3. Model-Invoked Design

Skills are automatically triggered based on:
- User request content
- Description keywords
- Context relevance

You don't invoke skills directly - the model decides when to use them.

### 4. Repository documentation paths (skills that read/write `docs/`)

Do **not** hardcode `docs/plans/`, `docs/reviews/`, `docs/examples/`, or module-split trees in skill bodies. Read path keys from the opening TOML block in `.ai-playbook/facts.md` (see `using-skills` Step 0):

- Read `{plans_dir}`, `{reviews_dir}`, `{tmp_dir}`, etc. from `.ai-playbook/facts.md` (see `using-skills` Step 0).
- Use session placeholders (`{plans_dir}/…`) in examples and templates; not legacy paths as defaults.
- **Public example placeholders:** In committed skill and instruction files, use neutral fictitious values only; `PROJ-1234`, `PROJ-1234-feature-name`, `your-org.atlassian.net`, `acme.example.com`. Never real Jira keys, employer ticket prefixes, internal feature slugs, org domains, or session-specific identifiers. Resolve real prefixes from the user's facts document at runtime (`jira_ticket_prefix`, `atlassian_domain`), not in skill bodies. Before commit, run `public_hygiene_scan_script` from user facts.
- **`doc-hierarchy-migrate`** applies the company three-layer schema when the user explicitly runs a migration; it writes resolved paths into the repo for other skills to read. **`doc-hierarchy`** is schema reference; **`doc-hierarchy-upkeep`** is post-migration Layer 1/2 sync.

### 5. Auditing skill quality

When tightening or reviewing an existing skill (not first-time authoring), read:

- [skill-design-principles.md](references/skill-design-principles.md): predictability, leading words, completion criteria, pruning, failure modes
- [skill-design-vocabulary.md](references/skill-design-vocabulary.md): full term definitions (premature completion, sediment, context load, etc.)

Apply changes using the conventions in this skill (LICENSE, facts keys, tool-agnostic wording, progressive disclosure layout).

## Skill Structure Patterns

### LICENSE.txt (required for every new skill)

Every skill directory must include `LICENSE.txt`; do not create a skill without it.

**First-party skills** (authored in this registry):

- Copy from `plans/LICENSE.txt` or `done/LICENSE.txt`.
- **License:** MIT
- **Copyright line:** copy verbatim from `plans/LICENSE.txt` (update year if needed). Personal email stays in `LICENSE.txt` only; never repeat it in `SKILL.md` or other skill body text.

**Vendored skills** (copied or adapted from an upstream repo):

- Copy the upstream root `LICENSE` verbatim into `LICENSE.txt` in the skill directory. Do **not** substitute the first-party copyright from `plans/LICENSE.txt`.
- Example: [mattpocock/skills LICENSE](https://github.com/mattpocock/skills/blob/main/LICENSE) → `Copyright (c) 2026 Matt Pocock` for vendored Matt Pocock skills (`grilling`, `handoff`, `domain-modeling`, `grill-with-docs`, etc.).
- Record upstream in `metadata.upstream` in `SKILL.md` frontmatter.

When syncing or vendoring skills, copy the full directory (`SKILL.md`, `LICENSE.txt`, and all support files); never sync `SKILL.md` alone.

### Simple Skill (Single File)

Everything in a single SKILL.md file - ideal for focused guidance.

```
my-skill/
├── SKILL.md
└── LICENSE.txt          # Required; MIT; copy from plans/LICENSE.txt
```

**Example**: Simple utilities, straightforward workflows

**Use case**: When guidance fits comfortably without overwhelming context.

### Standard Multi-File Skill (Recommended)

Flat structure with supporting files directly in skill root.

```
my-skill/
├── SKILL.md              # Required: Overview and navigation
├── LICENSE.txt           # Required: MIT license with personal copyright email
├── REFERENCE.md          # Optional: Detailed API docs
├── EXAMPLES.md           # Optional: Usage examples
└── FORMS.md              # Optional: Form field mappings
```

**Example**: Domain-specific guidance, standard workflows

**Use case**: When you need both quick reference and detailed documentation.

**Note:** Agents load supporting files through links in `SKILL.md`. Files are loaded only when referenced.

### Skill with Utility Scripts

```
my-skill/
├── SKILL.md              # Overview and instructions
├── scripts/              # Executed, not loaded
│   └── helper.py
└── tests/                # Script unit tests
    └── test_helper.py
```

**Key Point**: Scripts in `scripts/` are **executed without reading** into context. Use them for validation, data processing, or consistent operations.

**Skill tests**: Put unit tests for bundled scripts in the skill's `tests/` folder. Name the test command and when to run it in `SKILL.md` (for example, after script edits). Do not add skill tests to the required test suite or bridge them into top-level `scripts/`.

### Organized Skill with Subdirectories

For complex skills, use subdirectories for organization.

```
my-skill/
├── SKILL.md              # Essentials only
├── references/           # Detailed docs
│   ├── architecture.md
│   ├── implementation.md
│   └── edge-cases.md
└── scripts/              # Utility scripts
    └── helper.py
```

**Example**: Complex frameworks, comprehensive guides

**Use case**: When covering extensive topics with many reference files.

### Shared Library Skill (Sub-Agent Pool)

For pattern catalogs or reference content used by multiple orchestrating skills with different execution contexts.

```
review-agents/          # Library skill; not invoked directly
├── SKILL.md            # Documents the pool; says "do not invoke directly"
├── quality.md          # Pattern catalog only; no execution instructions
├── architecture.md
└── premortem.md

doing-code-review/      # Orchestrating skill; reads from review-agents/
└── SKILL.md            # Wraps each catalog file with code-review framing

review-plan/            # Orchestrating skill; reads from review-agents/
rfc-design/             # Orchestrating skill; Step 2 review pass reads from review-agents/
└── SKILL.md            # Wraps each catalog file with plan-review framing
```

**Key design rules:**
- Library skill `SKILL.md` frontmatter description must say "not meant to be invoked directly"
- Agent files contain **only pattern catalogs** (what to detect); no execution instructions, no output format. Place each check under the phase or lens section whose run condition admits the changes it targets, and give it its pattern tag there: a comment-clarity check goes in the prose phase (`documentation#prose-class-doc-unclear`), not in the missing-documentation phase that skips comment-only changes
- Execution framing (what to read, how to analyze) and output format (`{path, line, side}` vs `{location_in_plan, fix}`) live in each orchestrating skill's sub-agent prompt
- Adding a new agent = drop one `.md` file in the library **and** update **every** orchestrating skill that should launch it: Step 3 (or equivalent) launch table, parallel agent count in frontmatter/description, output template agent lists, and bidirectional Integration Points. Cataloging the agent in `review-agents/SKILL.md` alone does **not** wire it into `doing-code-review`, `review-plan`, `rfc-design`, or `review-confluence-doc`.

**When to use:**
- Two or more skills launch sub-agents with overlapping pattern catalogs
- The same patterns need different output formats or execution contexts in different skills
- You want a single place to add new review dimensions and have them appear everywhere

**Before writing inline analysis phases**, check whether equivalent pattern catalogs already exist in another skill. If yes, extract to a shared library skill rather than duplicating.

### Sub-Agent Adapter Pattern

When a standalone skill has deep domain logic (personas, process phases, synthesis rules, anti-patterns) and you need it as a sub-agent inside another skill's workflow, make the sub-agent a **thin adapter** rather than duplicating the source skill's content.

```
premortem/           # Standalone skill; full logic, all 6 personas, synthesis matrix
└── SKILL.md

review-agents/
└── premortem.md     # Adapter; reads standalone skill, adds only sub-agent overrides
```

**Adapter structure:**
1. **Step 1: Read the source skill.** Run `cat ~/.agents/skills/<skill>/SKILL.md` at the top of the agent file, before any instructions.
2. **Step 2: Apply overrides:** add only what differs in this subagent context: input selection (which personas for which change type), output format, scope limits.
3. **Nothing else:** rules, anti-patterns, and process steps already present in the source skill are inherited. Never re-state them in the adapter.

**Anti-patterns:**
- ❌ Copy-pasting persona definitions or anti-patterns from the standalone skill (creates drift when the source is updated)
- ❌ Restating the shared finding budget in every adapter instead of referencing `severity-calibration.md`
- ✅ Only add what is context-specific: change-type → persona selection, sub-agent output format, and scope limits unique to this workflow

**When to use:**
- A standalone skill has rich domain logic you want in a review sub-agent, but the two contexts need different output shapes or persona selection.
- Keeping the standalone skill as the single source of truth is more important than avoiding the extra file-read step.

### Sequential Workflow Orchestration

For multi-phase workflows that chain existing skills (for example implement → commit → review → fix), use a dedicated orchestrating skill. See `execute-plan` as the reference implementation.

**Design rules:**
- Main agent orchestrates only: select work item, launch subagents, verify exit-criteria, update tracking artifacts (plan checkboxes).
- Put sub-agent launch prompts in `subagent-prompts.md`; the orchestrator skill references templates, not inline walls of text.
- Each sub-agent reads the consumed skill from `~/.agents/skills/`; do not duplicate `done`, `doing-code-review`, or similar logic inline.
- Define hard gates and explicit exit criteria per phase (tests pass before checkboxes; zero unresolved blocking findings before final archive).
- Add bidirectional **Integration Points** on every consumed skill.

### Orchestrator / Sub-Agent Boundary

**Goal:** keep the orchestrator's context clean. Subagents do the heavy analysis, implementation, and verification; the orchestrator coordinates and gates; it does not redo subagent work inline.

| Orchestrator owns | Subagent owns |
| --- | --- |
| Launch prompts, exit-criteria checks, dedup/synthesis, artifact paths | Reading diffs/plans/source, analysis, findings detail, implementation, tests |
| Short summaries for the user (counts, SHAs, paths, pass/fail) | Self-contained return payloads (JSON findings, staging docs, worker logs) |
| Spot-checking claims when evidence is missing or contradictory | Evidence, quotes, code paths, severity rationale, fix options in the return payload |
| Relaunching a focused subagent when output is incomplete | Meeting output-depth requirements before returning |

**Anti-patterns:**
- ❌ Orchestrator re-reads diff/source files to write finding detail a sub-agent should have returned
- ❌ Orchestrator copies full sub-agent JSON or log bodies into its working context when a path + count suffices
- ❌ Orchestrator runs inline analysis "while waiting" for sub-agents (except documented fallback when a sub-agent times out)
- ❌ Sub-agent returns stubs ("see OpenAPI mismatch") expecting the parent to expand
- ✅ Subagent returns §4.12-depth findings (or equivalent for that workflow); orchestrator verifies, deduplicates, formats, posts
- ✅ Incomplete sub-agent output → relaunch that agent with a focused prompt; do not silently take over its job

**Return-payload rule:** every sub-agent return must let the orchestrator advance without re-doing the same reads. Include file paths, line anchors, quoted contract text, verification notes, and fix suggestions in the sub-agent artifact; not in orchestrator chat context.

### Optional IDE / CLI enforcement (outside skills)

Skills define **agent-agnostic contracts** (files to create, gates, forbidden actions). Optional hooks, shell wrappers, or IDE policies may enforce those contracts locally; document them in user `AGENTS.md` or IDE config, **not** inside shared skills.

| Worth optional local enforcement | Usually not worth hooks |
| --- | --- |
| Execute-plan bootstrap (`manifest.md` before plan-scoped edits when session dir exists) | `plans`, `learn`, `tdd-guide`, review triage; need judgment, not deterministic block |
| Git safety (`git reset --hard`, coauthor trailers, force-push prompts) | Orchestration skills (`done`, `execute-plan` subagent launches); hooks cannot replace workflow |
| Secrets in prompts (if IDE supports it) | `unit-test-runner`, `systematic-debugging`; must run freely |

Do not reference hook filenames, MCP wire names, or vendor UI tools inside skill bodies.

Reference implementations: `doing-code-review` (§ Orchestrator Boundary), `execute-plan` (worker logs + orchestrator duties), `review-plan` (Step 3 synthesis), `rfc-design` (Step 2 review pass + fold into RFC).

## When to Use Reference Files

Move content to `references/` when:

- **Detailed API documentation** (> 50 lines of API specs)
- **Complex examples** (> 100 lines of code)
- **Alternative approaches** (multiple valid solutions)
- **Historical context** (background information)
- **Database schemas** (large data models)
- **Edge case handling** (extensive error scenarios)

Keep in SKILL.md:

- Quick start guide
- Core principles
- Common usage patterns
- Navigation to references

## Frontmatter Requirements

### Required Fields

```text
---
name: skill-name              # Required: lowercase-with-hyphens, max 64 chars
description: What + When      # Required: max 1024 chars
---
```

**Validation Rules:**
- `name` must use lowercase letters, numbers, and hyphens only (max 64 chars)
- `name` should match the directory name
- `description` must answer two questions: (1) What does it do? (2) When should an agent use it?
- Frontmatter must start with `---` on line 1 (no blank lines before)
- Frontmatter must end with `---` before the Markdown content
- Use spaces for indentation, not tabs
- File must be named `SKILL.md` (case-sensitive)
- **Quote `description` in double quotes whenever its value contains a colon followed by a space** (for example `Trigger phrases: "do X", "do Y"`). An unquoted plain YAML scalar treats any `: ` inside the value as a new mapping key, so the frontmatter fails to parse and the skill silently fails to load (`copilot skill list` reports it under "failed to load"). Escape embedded double quotes as `\"`. Run `copilot skill list` after adding or editing a description to confirm it still loads.
- **Keep the folded `description` under 1024 characters**; a registry that enforces the cap drops an over-limit skill from the skill list silently, with no error, so the only symptom is the skill vanishing. Descriptions grow incrementally across edits, so re-measure the folded length after every description edit. Keep long trigger-phrase enumerations in the body's invocation/trigger section (the authoritative copy read at load time) and summarize them in the description instead of enumerating them there. Verify with the runtime's skill list after editing.

### Description Best Practices

**Pattern**: [WHAT it does] + [WHEN to use it]

**Bad Examples:**
- "Helps with testing" ❌ (too vague, no triggers)
- "API design guide" ❌ (missing when to use)
- "Code formatter" ❌ (no context)

**Good Examples:**
- "Run pytest tests after code changes. Use when modifying source code, before committing, or when user mentions running tests." ✅
- "Design REST and GraphQL APIs. Use when creating new APIs, reviewing API specifications, or establishing API design standards." ✅
- "Format Python code with Ruff. Use when user mentions formatting, linting, or code style." ✅

### Optional Fields

```text
---
name: skill-name
description: What + When
allowed-tools: Read, Grep, Glob  # Optional: Restrict tool access
model: haiku                     # Optional: Use specific model (haiku, opus, sonnet)
---
```

**Optional Fields Explained:**

- **`allowed-tools`**: Restricts which tools the skill can access. Useful for:
  - Security: Limit skills that only need to read files
  - Performance: Prevent unnecessary tool loading
  - Focus: Ensure skills stay in their lane
  - Common values: `Read`, `Grep`, `Glob`, `Edit`, `Write`, `Bash`
  - **Tool-specific syntax**: `Bash(python:*)` allows only Python commands via Bash

- **`model`**: Specifies which model to use for the skill. Useful for:
  - Cost optimization: Use `haiku` for simple, deterministic tasks
  - Quality: Use `opus` for complex reasoning
  - Speed: Use `haiku` for quick reference lookups
  - Default: Inherits from parent session if not specified

- **Runtime-specific gating keys**: pair a loader-specific gating key (for example `disable-model-invocation: true`) with portable `when_to_use` wording stating the skill is used only when the user explicitly invokes it by name, because other loaders ignore unknown top-level keys and surface `when_to_use` beside the description as the only portable gate there.

## Common Mistakes to Avoid

### 1. Vague Descriptions

**Problem**: Skill never triggers because description lacks keywords.

**Solution**: Include specific trigger contexts:
```text
# Bad
description: Helps with documentation

# Good
description: Generate technical documentation from code. Use when user mentions docs, API reference, or documentation generation.
```

### 2. Excessive Length

**Problem**: SKILL.md is 1000+ lines, overwhelming context.

**Solution**: Use progressive disclosure:
- Keep main file under 400 lines
- Move details to `references/`
- Use examples in `assets/`

### 3. Missing Navigation

**Problem**: Users can't find related information.

**Solution**: Always include resource links:
```markdown
## Additional Resources

- **Detailed Guide**: See `references/<topic>.md` in the skill directory
- **Quick Reference**: See `references/<quick-ref>.md` in the skill directory
```

### 4. Wrong Location

Choose the intended scope before creating a skill. Resolve machine-specific catalog and mirror paths from `user_facts_path`.

- **Shared catalog:** `skills_repo_path` → `agents/skills/<name>/` (canonical source to edit first)
- **Local mirrors:** sync to agent-specific install paths (Cursor, Claude Code, Codex, etc.) after editing the catalog
- **Project-local skills:** use the project path that the target agent scans.

#### Tracked project-local skills

Codex scans `.agents/skills/<name>/` from the working directory up to the repository root. To make a skill available throughout the project, track it at the repository root under `.agents/skills/`. For a subproject, put its skill under that subproject's `.agents/skills/`. Check the target agent's discovery paths before using either layout. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

**Ignore narrowing:** a project that ignores `.agents/` wholesale must narrow the rule, because the bare directory form cannot re-include children. Ignore the directory's contents, then re-include the skill subtree:

```text
.agents/*
!.agents/skills/
```

Under these two lines, unrelated `.agents/` runtime state (caches, scratch files, tool state) stays ignored; only `.agents/skills/` becomes tracked.

**Migration from the shared-catalog-style path:** when a package is already tracked at `agents/skills/<name>/`, create the destination directory first, then move the package, then apply the ignore narrowing, all in one change:

```bash
mkdir -p .agents/skills
git mv agents/skills/<name> .agents/skills/<name>
```

`git mv` moves the tracked package without creating a second copy.

### 5. Duplicate Content

**Problem**: Same information in SKILL.md and references.

**Solution**: 
- SKILL.md: Essentials and summaries
- References: Deep dives and details
- Never copy-paste content between files

### 6. IDE lint noise in SKILL.md

**Problem**: JetBrains and similar editors flag tables, YAML frontmatter, JSON examples, and spell-check compounds inside skill files.

**Solution**:
- Use `description: >` when the description line contains colons (for example `Trigger phrases:`).
- Fence **example** frontmatter as ` ```text ` `, not ` ```yaml ` `, so inspectors do not treat sample `description:` keys as duplicate real frontmatter.
- Table separators: `| --- | --- |`; avoid `<` and `>` in cells (write `under 300 lines`, not `< 300`).
- JSON examples must be valid JSON (`[]` placeholders, not `[...]`).
- Prefer `deduplicate` / `subagent` / `coauthor` over informal verb forms and hyphenated compounds spell-checkers reject.

### 7. Embedded fence strings inside code blocks

**Problem**: A code block contains a literal triple-backtick sequence (for example an awk or grep pattern that matches Markdown fences). Any tool or agent that extracts fenced blocks from the SKILL.md, by regex or by line scanning, terminates the block early and script assembly breaks.

**Solution**: Construct fence-matching strings at runtime instead of embedding them literally:
```bash
awk 'BEGIN{F3=sprintf("%c%c%c",96,96,96)} $0 ~ "^"F3"toml"{f=1;next} f && $0 ~ "^"F3{exit} f && /^key/{print; exit}' file.md
```
Rule: inside any fenced code block, never write a literal triple backtick; triple backticks appear only on actual fence lines. Verify with a scan that every triple-backtick occurrence in the file sits alone on a fence line.

## Skill Size Guidelines

Based on analysis of 50+ production skills:

| Size Range | Line Count | Recommendation |
| --- | --- | --- |
| Small | under 300 lines | Single SKILL.md |
| Medium | 300-600 lines | SKILL.md + references/ |
| Large | over 600 lines | Heavy progressive disclosure |

**Real-world examples**:
- `temporal-python-testing`: 146 lines (small, focused)
- `api-design-principles`: 527 lines (medium, uses references/)
- `python-testing-patterns`: 907 lines (large, comprehensive)
- `javascript-testing-patterns`: 1025 lines (large, extensive)

## Testing Your Skills

For bundled-script unit tests, see [Skill with Utility Scripts](#skill-with-utility-scripts).

### 1. Test Discovery

In the target agent, open its skill picker or query its runtime inventory from the intended project directory. Verify the exact skill name, source path, scope, and enabled state where shown. Check for same-name entries that could mask a placement error. In Codex, use the picker or call app-server `skills/list` with that directory in `cwds` and `forceReload: true`. For a tracked package, check that Git includes the files needed to load and use it. A validator pass or an answer generated from a supplied path does not verify discovery.

### 2. Test Triggering
```
Ask: [Task matching your description]
Expected: Skill is automatically invoked
```

### 3. Test Execution
```
Ask: [Specific question the skill should answer]
Expected: Accurate, helpful response
```

### 4. Test Navigation
```
Ask: "Tell me more about [topic in references]"
Expected: Reference files are loaded and used
```

### 5. Finish with Review

Before committing a skill package, select reviewers with the [review panel policy](../review-agents/review-panel-selection.md). Give them the exact Git diff, including staged and unstaged changes and new package files. Resolve blocking findings and return the revised diff to the affected panel lenses; record the final verdict only after those lenses have checked the revised bytes. Keep the final review record in the resolved review directory, and identify the exact reviewed diff in the record with its `Source digest` line. Stage reviewed edits and new files by path and repeat affected checks. Immediately before committing, compare the staged skill diff with the reviewed diff the final record's `Source digest` identifies.

Before landing on the base branch, check that the final Git tree for the reviewed packages still matches the reviewed files, including additions and deletions. Run this check after any squash or rebase; rebasing onto a moved base alone does not make the reviewed content changed. This comparison is parent verification of byte identity, never panel approval; approval comes only from the lenses' verdict on the exact reviewed bytes. At closeout, apply the path that matches:

- The staged diff matches the record's `Source digest` (nothing was edited after review): the recorded verdict carries.
- The diff changed after review (a folded suggestion edit), or the landing tree check finds changed files: the revised diff returns to the affected lenses before the verdict carries.
- A lens check cannot be completed (a lens worker died): the closeout reports exactly which changes remain unreviewed, and the verdict does not carry for them.

## Directory Organization

### Standard Structure

```
skill-name/
├── SKILL.md        # Required: Main skill file
├── LICENSE.txt     # Required: MIT + copyright email
├── references/     # Optional: Detailed docs
└── assets/         # Optional: Templates, examples
```

### File Naming

- Main file: `SKILL.md`; references and assets: `kebab-case.md`.

### When to Add Subdirectories

- **scripts/**: Executable scripts
- **tests/**: Unit tests for bundled scripts
- **templates/**: Code templates

## Real Examples from Production Skills

### Example 1: Simple Skill (Official Pattern)

**generating-commit-messages** (from official docs)
- Single SKILL.md file
- Clear trigger: "writing commit messages or reviewing staged changes"
- Step-by-step instructions with best practices

**Structure:**
```
commit-helper/
└── SKILL.md
```

### Example 2: Standard Multi-File Skill (Official Pattern)

**pdf-processing** (from official docs)
- SKILL.md with quick start
- FORMS.md for form field mappings
- REFERENCE.md for detailed API docs
- scripts/ for utility scripts (fill_form.py, validate.py)

**Structure:**
```
pdf-processing/
├── SKILL.md              # Overview and quick start
├── FORMS.md              # Form field mappings and filling instructions
├── REFERENCE.md          # API details for pypdf and pdfplumber
└── scripts/
    ├── fill_form.py      # Utility to populate form fields
    └── validate.py       # Checks PDFs for required fields
```

**Frontmatter:**
```text
---
name: pdf-processing
description: Extract text, fill forms, merge PDFs. Use when working with PDF files, forms, or document extraction. Requires pypdf and pdfplumber packages.
allowed-tools: Read, Bash(python:*)
---
```

**Note**: `Bash(python:*)` restricts Bash to only run Python commands.

### Example 3: Organized Skill with Subdirectories

**api-design-principles**
- Main SKILL.md with core patterns
- references/ for detailed guides:
  - `rest-best-practices.md`
  - `graphql-schema-design.md`

**Structure:**
```
api-design-principles/
├── SKILL.md              # Core instructions (~527 lines)
└── references/
    ├── rest-best-practices.md
    └── graphql-schema-design.md
```

### Example 4: Project-Specific Skill

**run-project-tests** (this project)
- Single SKILL.md
- Project-specific testing guidance
- UV and pytest commands
- No references needed

## Best Practices Summary

### DO:
- ✅ Include WHAT + WHEN in description
- ✅ Keep SKILL.md under 400 lines when possible
- ✅ Use progressive disclosure for complex topics
- ✅ Link to references and assets
- ✅ Test skill discovery and triggering
- ✅ Use lowercase-with-hyphens for names
- ✅ Use the [skill location](#4-wrong-location) for the intended scope
- ✅ Write agent-agnostic skills; describe required capabilities (WHAT) without prescribing specific tool implementations (HOW)
- ✅ When a rule family only implements a subset of harnesses, declare the supported set and skip outside it (`agent_workflow_guidelines.md` §14.3); do not hardcode product-specific exceptions

### DON'T:
- ❌ Write vague descriptions without triggers
- ❌ Create 1000+ line SKILL.md files
- ❌ Duplicate content between files
- ❌ Put skills in wrong locations
- ❌ Forget to test the skill
- ❌ Use camelCase or spaces in names
- ❌ Mix details with essentials
- ❌ Hardcode tool references; describe capabilities instead (sub-agent execution, draft-save integration, structured user choice)
- ❌ Name vendor-specific tools or UI (`AskQuestion`, `Task`, MCP wire names, IDE hook paths) inside skills; optional enforcement belongs in user `AGENTS.md` / IDE config, not skill bodies
- ❌ Special-case one unsupported harness in skill or backlog prose when the real rule is "not in the supported set"

## Security Considerations

### Using `allowed-tools` for Security

The `allowed-tools` field is an important security feature that helps:

**1. Principle of Least Privilege**
- Only grant tools that are absolutely necessary
- Read-only skills should use `allowed-tools: Read, Grep, Glob`
- Prevents accidental modifications

**2. Skill Isolation**
- Skills that analyze code shouldn't write files
- Documentation skills shouldn't execute bash commands
- Keeps skills focused and safe

**3. Common Patterns**

```text
# Documentation skill (read-only)
---
name: api-docs
description: Generate API documentation. Use when user asks for docs.
allowed-tools: Read, Grep, Glob
---

# Code review skill (read-only)
---
name: code-reviewer
description: Review code for quality and security. Use when user mentions review.
allowed-tools: Read, Grep, Glob
---

# Python processing skill (Bash restricted to Python only)
---
name: pdf-processing
description: Extract text, fill forms, merge PDFs. Use when working with PDF files.
allowed-tools: Read, Bash(python:*)
---

# Testing skill (needs execution)
---
name: test-runner
description: Run tests and report results. Use when user mentions testing.
allowed-tools: Bash, Read, Grep
---

# Full development skill (all tools)
---
name: developer
description: Complete development workflow. Use for feature implementation.
# No allowed-tools restriction = all tools available
---
```

**4. Tool-Specific Syntax**

You can restrict tools to specific operations:
- `Bash(python:*)` - Only allow Python commands via Bash
- `Bash(node:*)` - Only allow Node.js commands via Bash
- `Read, Grep, Glob` - Multiple tools (comma-separated)

**5. When to Restrict Tools**

Restrict tools when:
- Skill is for analysis/review only
- Skill should never modify files
- Skill provides reference information
- Skill is used in sensitive contexts

Don't restrict when:
- Skill's primary purpose is file modification
- Skill needs full development capabilities
- User expects complete functionality


## Troubleshooting

### Skill Not Discovered

**Symptoms**: Skill doesn't appear in available skills list

**Solutions**:
1. Check the [skill location](#4-wrong-location) for the intended scope and working directory.
2. Verify frontmatter syntax (valid YAML); run `copilot skill list` to surface parse errors directly (reported as "failed to load" with a file path and line/column)
3. Check `description` for an unquoted colon-space (for example `Trigger phrases: "..."`); quote the whole value if present (see Frontmatter Requirements)
4. Check file name is `SKILL.md` (uppercase)
5. Reload skills per your agent environment (restart session or refresh skill index)

### Skill Not Triggering

**Symptoms**: Skill exists but doesn't invoke automatically

**Solutions**:
1. Improve description with trigger keywords
2. Check if keywords match user requests
3. Test with explicit trigger phrases
4. Review similar skills' descriptions

### Context Overflow

**Symptoms**: Skill response is cut off or incomplete

**Solutions**:
1. Move details to `references/`
2. Reduce SKILL.md line-count
3. Use more concise language
4. Split into multiple focused skills

## Integration Points

### With `agents-best-practices` skill (provider skill)

`agents-best-practices` covers harness design (loops, permissions, MVP blueprints, evals, MCP connector safety). This skill covers **authoring** skills in the shared registry. Scopes do not overlap; use both when building a new harness that includes custom skills.

**When authoring a skill, read from `agents-best-practices`:**

- `references/skills-and-connectors.md`: skill governance (supply-chain review, version pinning), activation/output eval sets, MCP connector attachment and permission boundaries
- `references/agent-legibility-feedback-loops.md`: when a skill should encode recurring guidance as validators or policies instead of prompt repetition

**When designing a harness, `agents-best-practices` should reference this skill:**

- Point skill authors to `how-to-write-skills` for repo-specific conventions: `LICENSE.txt`, facts-key externalization, `public_hygiene_scan_script`, tool-agnostic wording, and progressive disclosure layout under `agents/skills/`

Do not duplicate progressive-disclosure or frontmatter guidance from `skills-and-connectors.md` in this file; link to it when governance or eval depth is needed.

Skill predictability vocabulary (vendored from [mattpocock/skills](https://github.com/mattpocock/skills)): [skill-design-principles.md](references/skill-design-principles.md) and [skill-design-vocabulary.md](references/skill-design-vocabulary.md).

## Additional Resources

### Detailed Guides
- **Skill Structure**: See [skill-structure.md](references/skill-structure.md)
- **Harness skill governance and evals**: See `agents-best-practices/references/skills-and-connectors.md`
- **Frontmatter Guide**: See [frontmatter-guide.md](references/frontmatter-guide.md)
- **Progressive Disclosure**: See [progressive-disclosure.md](references/progressive-disclosure.md)
- **Size Guidelines**: See [skill-sizes.md](references/skill-sizes.md)
- **Skill design principles and vocabulary** (leading words, premature completion, pruning): See [skill-design-principles.md](references/skill-design-principles.md) and [skill-design-vocabulary.md](references/skill-design-vocabulary.md)
- **External upstream catalogs** (sources to check before importing or refreshing skills): See [skill-upstream-catalog.md](../../../projects/.ai-playbook/skill-upstream-catalog.md)

## Quick Reference

| Task | Command or action |
| --- | --- |
| Create skill | `mkdir -p agents/skills/my-skill` (under `skills_repo_path`) |
| Create project-local skill in Codex | `mkdir -p .agents/skills/my-skill` from the intended project directory |
| Test discovery | Verify the exact entry in the target agent's picker or inventory |
| Test triggering | Ask task matching description |
| Check size | `wc -l agents/skills/my-skill/SKILL.md` |
| Add references | Create `references/` directory |
| Add assets | Create `assets/` directory |

## Key Takeaways

1. **Description matters**: Include WHAT + WHEN with trigger keywords
2. **Size matters**: Keep SKILL.md focused, use references for details
3. **Location matters**: choose a shared or project-local path before writing the skill
4. **Structure matters**: Follow progressive disclosure pattern
5. **Finish with verification**: Test discovery and review tracked changes before commit and landing

Write skills that enhance AI capabilities without overwhelming context. The best skills are concise, well-structured, and automatically discoverable.
