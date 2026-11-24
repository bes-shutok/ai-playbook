# Plan: em-dash policy residue operative sweep

Prompt entry: docs/history/prompts/plan/2026-11-24-em-dash-policy-residue-operative-sweep.md

Backlog origin: none
Driving force: code-quality
Surface: agents/hooks/budget-guard/budget_guard_core.py, agents/hooks/pr-skill-reminder/README.md, agents/hooks/pr-skill-reminder/pr-skill-reminder.sh, agents/hooks/skill-gate/README.md, agents/skills/agterm/reference-windows.md, agents/skills/agterm/scripts/show-image.sh, agents/skills/agterm/tests/run-tests.sh, agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh, projects/.ai-playbook/jvm_guidelines.md, projects/.ai-playbook/kotlin_guidelines.md, projects/.ai-playbook/python_guidelines.md, docs/maintenance/development_lessons.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: projects/.ai-playbook/agent_workflow_guidelines.md:592 6f228dec0 380b46fc8
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-em-dash-policy-residue-operative-sweep-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.75h total, largest task 1h
Executed: yes (b54ff3446)

## Terms

- operative set: the eleven tracked paths with em-dash hits at HEAD (verified 2026-11-24) plus `docs/maintenance/development_lessons.md` as the corpus-note home; the surfaces this plan sweeps or annotates.
- §39.1: the no-em-dash policy clause (`projects/.ai-playbook/agent_workflow_guidelines.md`): no U+2014; replace per sentence with a colon, a comma, a semicolon, a period, or a sentence rewrite.
- prose hit: an em dash inside a comment, string literal, heading, code-span prose, or document text.
- functional byte: an em dash whose replacement would change code semantics (a regex, glob, or load-bearing fixture assertion); none found by the authoring probe.
- file mode: `check-no-em-dash.sh file <paths>`; exits 1 when any named file contains U+2014. With `CHECK_NO_EM_DASH_ALL=1` it scans all extensions; the default covers markdown and instruction entrypoints only (§39.5).
- added-lines mode: `check-no-em-dash.sh added-lines --base <ref>`; scans only the lines a branch adds.
- pre-gate residue: em-dash lines in files untouched since the policy or its gate landed; the bulk sits under `docs/history/` and stays out of scope.
- corpus note: a lessons-corpus entry at the next number in `docs/maintenance/development_lessons.md`.
- hygiene scan: `scan-public-hygiene.sh` (path in user facts); exit 0 required before commit.
- byte budget: the skill-text byte-budget gate (`scripts/skill_text_budget.py --check`); its blocking ceiling must not breach.

## Why

The no-em-dash policy bound generation only (adopted 2026-06-05, commit 6f228dec0), its gate enforces authoring-time added lines per landing whose test-cmd chooses to run it (added 2026-07-05, commit 380b46fc8), and no migration sweep ran at adoption, so tracked operative prose untouched since adoption still violates §39.1. Sixty-nine hit lines across the eleven operative files remain at HEAD, and any whole-file em-dash check over them fails on lines the landing did not touch. The sweep removes the standing residue at its only never-treated link while the enforcement-wiring link stays dispositioned as rejected (no qualifying admission witness).

## Gist & Examples

TLDR: one mechanical em-dash replacement pass over the eleven operative files that still carry them, plus a corpus note pinning the landing test-cmd convention, removes the standing §39.1 violations without new machinery, per the code-quality force.

Before: 69 hit lines across the operative set (hooks comments and output strings, agterm docs, scripts and test runner, the doc-hierarchy verify script's header, echo, and fixture prose, and three guideline docs whose section headings and body text carry the character); a whole-file em-dash check over any of them stops on prose the landing did not touch.

After: zero U+2014 hits over the operative set, every replacement chosen per sentence among §39.1's options, the touched scripts' own tests green, and the corpus carrying the convention that a landing check over corpora with pre-gate residue scopes to added-lines mode against the base.

Edge cases: a hit that is a functional byte is not a punctuation violation; the authoring probe found none, and the executor's per-hit classification records any exception with evidence instead of replacing it.

## Outcome

The tracked operative prose carries zero standing em-dash violations and the corpus records how a landing validates em-dash state over surfaces with pre-gate residue.

- The eleven operative files pass the gate's all-extensions file mode with zero U+2014 hits.
- Every touched script keeps its own tests green (the verify script's self-test, the agterm suite, the budget-guard hook suite).
- The corpus note pins the added-lines convention with its adoption and gate commits as evidence.

Gate delta: none; no gate, check, refusal class, fence, schema field, or dispatch-pausing condition is added or removed (the corpus note is corpus-side discoverability in the lesson form, not operative duty text), and no existing refusal is removed. Follow-up disposition: a functional-byte exception found at execution stays unswept and is recorded in the run report with its evidence; a standing prose violation that cannot be mechanically replaced routes to a backlog row instead of a silent skip.

## Assumptions

- assume replacements follow §39.1's options exactly; basis: `projects/.ai-playbook/agent_workflow_guidelines.md:592` plus the §39 anti-pattern (a hyphen substitution produced output that still violated the rule).
- assume the origin entry's "corpus's spaced-hyphen convention" clause is dropped as unevidenced; basis: authoring-time sample of `projects/.ai-playbook/jvm_guidelines.md` shows no spaced-hyphen dash usage.
- assume the corpus's lesson-#468 lines the entry cites are already clean at HEAD; basis: git grep re-derived 2026-11-24 (zero U+2014 hits in `docs/maintenance/development_lessons.md`); the corpus path stays in scope through the corpus note.
- assume the entry's corpus totals ("276 occurrences over 61 tracked markdown files") are survey context, not landing-time facts; basis: the entry's own prompt mandates deriving the hit list per file with git grep at execution.
- assume every current hit context is prose; basis: the authoring probe classified every hit line in the five script files on 2026-11-24 (comments, echo strings, fixture-doc content, heading text, code-span prose).
- assume the zero-hit proof needs `CHECK_NO_EM_DASH_ALL=1`; basis: the §39.5 default scan covers markdown and instruction entrypoints only, and the review probe showed the default file-mode run skipping all five script paths while the all-extensions run reported them.

Decision points requiring a grill: none remain.

## Standing constraints

- No machinery change: the gate script, its modes, and every validator stay byte-identical; the change is prose replacement plus a corpus note. Mandatory pre-commit or landing enforcement and a `docs/history/` sweep are rejected alternatives (no qualifying admission witness; frozen peer records).
- §39.1 replacement discipline: never substitute a bare hyphen for an em dash; choose per sentence among the policy's options and rewrite the sentence when punctuation alone cannot carry it.
- Derive hits at execution: the hit list comes from git grep over the operative set at work start, never from this plan's counts; a file with zero hits records a verified no-op.
- Fixture-aware edits: `verify-doc-hierarchy.sh` fixture content edits keep the self-test green; run the self-test in the same task.
- All-extensions verification: the gate's default scan covers markdown and instruction entrypoints only; every zero-hit proof in this plan runs with `CHECK_NO_EM_DASH_ALL=1` so the `.sh` and `.py` paths in the operative set are scanned, never silently skipped.
- Skill-text byte budget: replacements are byte-negative on net; any cap breach is paid by same-change deletions per the anti-growth rules.

## Evaluation Criteria

**Quality dimensions:**
- correctness: zero U+2014 over the operative set (the gate's all-extensions file mode); meaning preserved per sentence; no code semantics touched (all three touched-script suites green).
- simplicity: no machinery added or removed; the diff is character-level replacements plus one corpus lesson; byte budget not breached.

**Done when:**
- `CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file <the eleven paths>` exits 0 (all extensions scanned).
- `verify-doc-hierarchy.sh self-test`, `agents/skills/agterm/tests/run-tests.sh`, and `scripts/test_budget_guard_hooks.py` pass after their files' edits.
- The corpus note lands under `docs/maintenance/development_lessons.md` at the next lesson number.
- The Validation Commands battery exits 0 as a whole.

**Ship when:**
- none; repository-internal change.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/hooks/budget-guard/budget_guard_core.py` (Task 1)
- `agents/hooks/pr-skill-reminder/README.md` (Task 1)
- `agents/hooks/pr-skill-reminder/pr-skill-reminder.sh` (Task 1)
- `agents/hooks/skill-gate/README.md` (Task 1)
- `agents/skills/agterm/reference-windows.md` (Task 1)
- `agents/skills/agterm/scripts/show-image.sh` (Task 1)
- `agents/skills/agterm/tests/run-tests.sh` (Task 1)
- `agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh` (Task 1)
- `projects/.ai-playbook/jvm_guidelines.md` (Task 2)
- `projects/.ai-playbook/kotlin_guidelines.md` (Task 2)
- `projects/.ai-playbook/python_guidelines.md` (Task 2)
- `docs/maintenance/development_lessons.md` (Task 3)

**Tests:**
- `scripts/test_budget_guard_hooks.py` (review-only; must stay green, not edited by this plan)
- `agents/skills/agterm/tests/run-tests.sh` (Task 1 edits a comment line only; the suite is the verification)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront. A doc-closure task should include search/grep for stale references, not only pre-listed paths.

**Out of scope; reject unless plan-related:**
- `docs/history/**`; frozen peer records: the full-history sweep is a rejected alternative (retro-edits append-only records for a consumer-less residue).
- `scripts/check-no-em-dash.sh`; the gate stays byte-identical: enforcement wiring is a rejected alternative (no qualifying admission witness).
- Any new validator, CI wiring, or policy field; rejected: the existing §39.1 setting already expresses the policy, and no witnessed failure requires more machinery.

## Validation Commands

```bash
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file agents/hooks/budget-guard/budget_guard_core.py agents/hooks/pr-skill-reminder/README.md agents/hooks/pr-skill-reminder/pr-skill-reminder.sh agents/hooks/skill-gate/README.md agents/skills/agterm/reference-windows.md agents/skills/agterm/scripts/show-image.sh agents/skills/agterm/tests/run-tests.sh agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh projects/.ai-playbook/jvm_guidelines.md projects/.ai-playbook/kotlin_guidelines.md projects/.ai-playbook/python_guidelines.md
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh touched
python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
bash agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh self-test
bash agents/skills/agterm/tests/run-tests.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_budget_guard_hooks.py -q
```

### Task 1: hooks and skills operative sweep

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/hooks/budget-guard/budget_guard_core.py`
- `agents/hooks/pr-skill-reminder/README.md`
- `agents/hooks/pr-skill-reminder/pr-skill-reminder.sh`
- `agents/hooks/skill-gate/README.md`
- `agents/skills/agterm/reference-windows.md`
- `agents/skills/agterm/scripts/show-image.sh`
- `agents/skills/agterm/tests/run-tests.sh`
- `agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh`

Primary class anchors:
- `_decide` in `agents/hooks/budget-guard/budget_guard_core.py`
- `Consult-path load measurement` in `agents/hooks/skill-gate/README.md`
- `show-image.sh` in `agents/skills/agterm/scripts/show-image.sh`
- `FIXTURE-1` in `agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh`

- [x] Derive the hit list at work start with git grep over the eight paths; classify each hit as a prose hit or a functional byte before editing; a functional byte stays unswept and is recorded with evidence in the run report [class: IMPLEMENTATION_REQUIRED]
- [x] Replace every prose hit per §39.1, chosen per sentence: given each hit line, expects the line read naturally after replacement with no bare hyphen substitution and no meaning change; heading and code-span text keep their structure [class: IMPLEMENTATION_REQUIRED]
- [x] Heading-edit safety: given the `Consult-path load measurement` heading edit in the skill-gate README, expects a repo-wide grep for the old heading text to return no pinned reference before the edit lands; a found reference is updated in the same commit [class: REPOSITORY_TEST]
- [x] Touched-script verification: given the edits to the verify script, the agterm files, and the budget-guard module, expects `verify-doc-hierarchy.sh self-test`, `agents/skills/agterm/tests/run-tests.sh`, and `scripts/test_budget_guard_hooks.py` green in the same task [class: REPOSITORY_TEST]
- [x] Commit: `sweep: replace standing em-dash residue in hooks and skill operative prose per §39.1`

### Task 2: project guidelines operative sweep

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `projects/.ai-playbook/jvm_guidelines.md`
- `projects/.ai-playbook/kotlin_guidelines.md`
- `projects/.ai-playbook/python_guidelines.md`

Primary class anchors:
- `JVM Development Guidelines` in `projects/.ai-playbook/jvm_guidelines.md`

- [x] Derive the hit list at work start with git grep over the three paths and replace every prose hit per §39.1: given each hit line (numbered section headings and body prose), expects the line read naturally after replacement with no bare hyphen substitution, heading numbering and anchors unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Cross-reference safety: given guideline sections that sibling documents or skills may quote by heading text, expects a repo-wide grep for each edited heading to return no stale reference; a found reference is updated in the same commit [class: REPOSITORY_TEST]
- [x] Commit: `sweep: replace standing em-dash residue in project guideline prose per §39.1`

### Task 3: corpus landing-convention note and final battery

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/maintenance/development_lessons.md`

Primary class anchors:
- `514. Load the Gated Artifact's Owning Spec Before Its First Submission` in `docs/maintenance/development_lessons.md`

- [x] Land the corpus note at the next lesson number in the lesson form (Principle, Trigger, Rule, Why, See also): given a landing whose em-dash validation runs the gate's file mode over an append-only corpus or any surface with pre-gate residue, expects the note's rule to scope that check to added-lines mode against the base; the Why cites the policy adoption commit (6f228dec0) and the gate commit (380b46fc8) as the never-treated links; corpus-side discoverability only, no instruction-file citation line [class: IMPLEMENTATION_REQUIRED]
- [x] Corpus edit hygiene: given the append-only corpus, expects the note appended with strictly increasing numbering, no existing entry edited, and the lessons-gate marker duty honored before the write [class: REPOSITORY_TEST]
- [x] Final battery: given the completed sweep, expects every command in Validation Commands to exit 0 on the landing [class: REPOSITORY_TEST]
- [x] Commit: `sweep: record the landing em-dash check convention in the lessons corpus`

## Disposition of question file

No question file under `docs/history/questions/` names this plan (verified 2026-11-24 by repo grep over the questions directory), so there is no `for:` list entry to remove and no file to delete. Resolution: lean. Deciding commit: b54ff3446, the branch tip carrying the executed sweep and the Phase 3 review fixes at archive time.
