# Plan: Promote Task 2 learn captures to their shared canonical homes

Backlog origin: docs/history/backlog/2026-10-21-learn-captures-shared-corpus-promotion.md
Driving force: code-quality
Surface: docs/maintenance/development_lessons.md, projects/.ai-playbook/python_guidelines.md, projects/.ai-playbook/development_lessons.md, docs/AGENTS.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-10-21-learn-captures-shared-corpus-promotion.md:13
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-learn-captures-shared-corpus-promotion-r*.md
Execution budget: 1h total, largest task 0.5h
Executed: yes (fb49b67e4)

## Terms

- Canonical home: the one shared document that owns the complete rule.
- Project witness: local incident evidence that points to a canonical home without repeating the full rule.
- UL number: the next sequential heading number in the shared user-level development lessons corpus.
- Mutation matrix: a review record of plausible wrong implementations and whether the targeted tests reject each one.
- Stdlib directory provenance: treating a module as standard library when its resolved file path falls under the running interpreter's standard-library directory.
- Family H: the lesson family for verifying real behavior instead of trusting a name, summary, or abstraction.

## Why

The project corpus contains the full text of two rules whose canonical shared homes are empty. That leaves the Python provenance rule and the review mutation-matrix rule unavailable from their intended shared documents.

## Gist & Examples

TLDR: Move two lessons to their canonical homes and keep project evidence local, improving code quality through discoverable, non-duplicated guidance.

Before (today): The project corpus holds the complete stdlib provenance and mutation-matrix rules. The shared Python guidelines and shared user-level lessons corpus do not contain them, so a reader in another project will not find the rules in their canonical homes.

After (this plan): The Python rule lives in the shared Python guidelines and is indexed from docs/AGENTS.md. The review rule lives as a new Family H user-level lesson. The project corpus keeps the Homebrew CPython witness and the five-mutant review witness, each with a pointer to its canonical rule.

## Outcome

Both captured rules are complete in their shared canonical homes while the project corpus retains only its local incident evidence.

- A Python import-provenance rule covers the name set, builtins, and interpreter-directory legs, with clean-environment checks across supported interpreters.
- A user-level review lesson measures pin strength by running plausible wrong implementations and recording the caught-to-total tally.
- Project-specific evidence remains available without creating a second full copy of either rule.

Gate delta: none; no machinery, refusal, check, fence, protocol, schema field, task condition, or blocking review duty changes.

## Assumptions

- The new Python guideline number is derived from a fresh read of the destination's numbered headings at execution time; basis: learn placement requires re-reading the destination before each corpus write.
- The new UL number is derived from a fresh read of the user corpus at execution time; basis: learn's numbered-lesson write rule.
- UL#71, UL#330, and UL#405 overlap in test discrimination or mutation verification but do not contain this reviewer's mutation-matrix rule; basis: direct comparison of those entries.
- docs/AGENTS.md's Shared guidelines index is the existing instruction index for the Python-specific locator; basis: its current Python-specific row.

Decision points requiring a grill: none remain.

## Standing constraints

- Keep the complete normative text in its canonical shared home and preserve only project-specific evidence plus a canonical pointer in the project corpus.
- Keep the two lessons distinct from nearby guidance; do not broaden this content promotion into a corpus redesign.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each canonical rule preserves its trigger, action, and evidence requirements.
- Placement: the local entries retain the incident evidence and point to the assigned canonical rule; the shared-guidelines index points to the Python rule.
- Deduplication: the new user-level lesson adds a distinct review procedure alongside UL#71, UL#330, and UL#405.

**Done when:** both canonical rules exist, the user-level lessons validator passes, the Python index and both project pointers resolve, and the local project entries no longer carry the full normative rule text.

**Ship when:** no external release condition; the documentation change is complete when it lands.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation:**
- docs/AGENTS.md (Task 1)
- projects/.ai-playbook/python_guidelines.md (Task 1)
- docs/maintenance/development_lessons.md (Tasks 1 and 2; only lessons #161 and #162 are open)
- projects/.ai-playbook/development_lessons.md (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it completes a plan task, fixes a regression introduced by plan work, closes wiring or documentation implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to this plan is weak or speculative, drop it with a one-line reason.

**Out of scope; reject unless plan-related:**
- agents/skills/learn/step-2-placement.md; the placement workflow is already explicit and is not changing.
- projects/.ai-playbook/coding_guidelines.md; Family H already exists and does not need a taxonomy change.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/lessons.py index projects/.ai-playbook/development_lessons.md
git diff --check
```

### Task 1: Promote the stdlib provenance rule

Context surface: Terms, this task, and Standing constraints.

Files:
- docs/AGENTS.md
- projects/.ai-playbook/python_guidelines.md
- docs/maintenance/development_lessons.md

Primary class anchors:
- Python-specific row in the Shared guidelines index in docs/AGENTS.md
- Project lesson #161 in docs/maintenance/development_lessons.md

- [x] Shared Python guidelines contain the complete stdlib rule: classify a module when its name is in sys.stdlib_module_names, its name is in sys.builtin_module_names, or its resolved file is beneath the running interpreter's stdlib directory; require a clean-environment preview on every interpreter the tool supports. [class: IMPLEMENTATION_REQUIRED]
- [x] docs/AGENTS.md's Python-specific index row points to the new guideline number, derived from the destination's current headings. [class: IMPLEMENTATION_REQUIRED]
- [x] Project lesson #161 is reduced to the playbook incident witness: Homebrew CPython 3.15's unittest imported _missing_stdlib_info, the module was absent from sys.stdlib_module_names, and the directory-provenance leg restored clean probes under CPython 3.14 and 3.15; include a See also pointer to the canonical rule. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Promote the mutation-matrix review rule

Context surface: Terms, this task, and Standing constraints.

Files:
- projects/.ai-playbook/development_lessons.md
- docs/maintenance/development_lessons.md

Primary class anchors:
- User-level lessons UL#71, UL#330, and UL#405 in projects/.ai-playbook/development_lessons.md
- Project lesson #162 in docs/maintenance/development_lessons.md

- [x] The user-level corpus gains the next available numbered lesson with exactly one Family H tag and the complete mutation-matrix review rule: plant each hypothesized wrong implementation, run the targeted tests, record caught or passed, restore, report caught/total, and let survivors define pin-gap findings. [class: IMPLEMENTATION_REQUIRED]
- [x] The new lesson is distinct from UL#71's discriminating-test rule, UL#330's one-witness-per-guard-conjunct rule, and UL#405's negative-content-pin mutation check; include See also pointers where they clarify the boundary. [class: IMPLEMENTATION_REQUIRED]
- [x] Project lesson #162 is reduced to the playbook witness: four of five mutants were caught and removing the probe child's -S flag survived; include a See also pointer to the assigned user-level lesson. [class: IMPLEMENTATION_REQUIRED]
- [x] The user-level lessons validator accepts the new lesson, and the project corpus keeps the incident evidence without repeating the complete mutation-matrix procedure. [class: REPOSITORY_TEST]

## Disposition of question file

No question file binds this plan: the plan's Resolution is `lean`, no operator decision was recorded, and no file under `docs/history/questions/` lists this plan in its `for:` list. The deciding commits are the landing riders on the executed branch (Executed flip 166f1147d; origin backlog row deletion 884224b76), squashed into the landing commit.
