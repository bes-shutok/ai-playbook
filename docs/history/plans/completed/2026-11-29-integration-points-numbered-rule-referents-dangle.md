# Plan: Repair four dangling numbered-rule referents in plans integration points

Backlog origin: docs/history/backlog/2026-11-28-integration-points-numbered-rule-referents-dangle.md
Driving force: code-quality + maintainability
Surface: agents/skills/plans/integration-points.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/integration-points.md:27
Lean claim: no machinery; net non-test harness lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-integration-points-numbered-rule-referents-dangle-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (77f8399fb pre-squash branch tip)

## Terms

- With-review-plan entry: the `### With review-plan skill` subsection of `agents/skills/plans/integration-points.md` (lines 18-29).
- dangling numbered-rule referents: the four citations on lines 27-28 that exist in no live file: `Review-plan Step 5 rule 12` (`fold-gate-dispatch ordering`), `Plan Quality Gate rule 12` (`prevalidation outcome lines`), `Plan Quality Gate rule 14` (`fold-receipts audit`), and `the Pre-review text-policy sweep's pins member`.
- live fold rules: `agents/skills/review-plan/SKILL.md` Step 5 (6 numbered rules, rule 4 verifying every accepted fix landed in the plan text) and `agents/skills/plans/plan-quality-gate.md` (9 numbered rules, rule 2 verifying every accepted fix landed in the plan text).
- Pre-review text-policy sweep: the named step in `agents/skills/plans/plan-quality-gate.md` (lines 17-24) that runs `check-no-em-dash.sh` and `scan-public-hygiene.sh` (no pins member).
- Validation rules 22 and 29: the two live numbered rules in `agents/skills/plans/validation-authoring-rules.md` (lines 198 and 290) that remain present on disk.

## Why

Lines 27-28 of `agents/skills/plans/integration-points.md` carry pre-split rule numbers and retired mechanism names (`Review-plan Step 5 rule 12`, `Plan Quality Gate rule 12`, `Plan Quality Gate rule 14`, `fold-gate-dispatch ordering`, `prevalidation outcome lines`, `fold-receipts audit`, and `the Pre-review text-policy sweep's pins member`). None of those referents exists in `agents/skills/review-plan/SKILL.md` (6 rules in Step 5), `agents/skills/plans/plan-quality-gate.md` (9 rules, sweep runs em-dash and hygiene only), or anywhere else in the repository. A reader following those citations finds nothing.

## Gist & Examples

TLDR: replace lines 27-28 of `agents/skills/plans/integration-points.md` with two concise sentences citing only the live fold rules, Validation rules 22 and 29, and the Pre-review text-policy sweep, eliminating all four dangling referents at net-negative lines and bytes (code-quality + maintainability).

Before: lines 27-28 state `Review-plan Step 5 rule 12 owns the fold-gate-dispatch ordering. This loop's Plan Quality Gate rule 14 mirrors it on every authoring-loop fold batch. Review-plan's prevalidation outcome lines are the reflection input plans Plan Quality Gate rule 12 reads (provider: review-plan; consumer: plans).` followed by `The ordering consumes plans Validation rules 22 and 29 by reference. It also consumes the Pre-review text-policy sweep's pins member. And it consumes plans Plan Quality Gate rule 14's fold-receipts audit (provider: plans; consumer: review-plan).`

After: one paragraph of two sentences: `Review-plan Step 5 and Plan Quality Gate's fold rules verify every accepted fix landed in the plan text. That verification composes Validation rules 22 and 29 with the Pre-review text-policy sweep (provider: review-plan; consumer: plans).`

Edge cases: `scripts/check_sentence_length.py` enforces a 20-word maximum per sentence on `agents/skills/plans/integration-points.md` (currently 115 sentences, 0 over 20 words), and the two replacement sentences are 18 words and 17 words; `scripts/skill_text_budget.py --check` stays green as the file shrinks by over 300 bytes and 1 line; no test pins any of the removed phrases (verified via repo-wide grep across `scripts/` and `agents/skills/`).

## Outcome

The `With review-plan skill` integration entry in `agents/skills/plans/integration-points.md` cites only live rules and sections, with zero dangling numbered-rule or retired-mechanism referents and net-negative harness lines and bytes.

- All four dangling citations (`rule 12`, `rule 14`, `fold-receipts audit`, `pins member`, plus the retired `fold-gate-dispatch` and `prevalidation outcome` names) are removed from lines 27-28.
- Surviving references (`Review-plan Step 5`, `Plan Quality Gate's fold rules`, `Validation rules 22 and 29`, `Pre-review text-policy sweep`) each resolve on disk.
- Every sentence in `agents/skills/plans/integration-points.md` remains at or under 20 words.

Gate delta: zero new machinery; pure prose replacement collapsing two stale lines into one shorter line (net -1 non-test harness line, strictly fewer bytes); no new gate, validator, schema field, or blocking review step.

## Assumptions

- assume `agents/skills/review-plan/SKILL.md`, `agents/skills/plans/plan-quality-gate.md`, and `agents/skills/plans/validation-authoring-rules.md` are authoritative and stay byte-unchanged; basis: verified on disk (`review-plan/SKILL.md:88-95` has 6 Step 5 rules and `### With plans` at line 127 carries none of the retired names; `plan-quality-gate.md:17-24` and `83-108` have 9 rules and no pins member; `validation-authoring-rules.md:198,290` carry rules 22 and 29).
- assume no required test pins lines 27-28 or any of the removed phrases; basis: verified via repo-wide grep across `scripts/` and `agents/skills/`.

Decision points requiring a grill: none remain; every retired referent and every surviving live home was verified directly on disk, and the fix is a lean net-deletion prose alignment.

## Standing constraints

- Clear technical English per `docs/AGENTS.md`; new lines carry no em dash.
- Every sentence in `agents/skills/plans/integration-points.md` stays at or under 20 words (`scripts/check_sentence_length.py`).
- Net non-test harness lines <= 0 and net file bytes <= 0 (satisfies `Resolution: lean` and the anti-growth pay-for-growth rule).
- Every Python gate or test invocation runs under `scripts/py_guard.sh`.
- `agents/skills/review-plan/SKILL.md`, `agents/skills/plans/plan-quality-gate.md`, and `agents/skills/plans/validation-authoring-rules.md` stay byte-unchanged.

## Evaluation Criteria

**Quality dimensions:**
- accuracy: zero grep hits in `agents/skills/plans/integration-points.md` for `rule 12`, `rule 14`, `fold-gate-dispatch`, `fold-receipts`, `prevalidation outcome`, or `pins member`; every surviving citation on the replacement line resolves on disk.
- plain-English compliance: `scripts/check_sentence_length.py agents/skills/plans/integration-points.md` reports 0 sentences over 20 words and exits 0.
- lean / anti-growth compliance: `git diff --numstat` shows net non-test harness lines <= 0 (specifically -1 line) and strictly fewer bytes; `scripts/skill_text_budget.py --check` exits 0.
- compatibility: `scripts/check-no-em-dash.sh touched`, `scan-public-hygiene.sh`, and `mise run test:required` all exit 0.

**Done when:**
- Lines 27-28 are replaced as prescribed and every validation command below exits 0.

**Ship when:**
- None; repository local. The next session reading `integration-points.md` follows only live references.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation / skill text:**
- `agents/skills/plans/integration-points.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/review-plan/SKILL.md`, `agents/skills/plans/plan-quality-gate.md`, and `agents/skills/plans/validation-authoring-rules.md`; authoritative target files read for verification only, frozen for this plan.

## Validation Commands

```bash
! grep -En "rule 12|rule 14|fold-gate-dispatch|fold-receipts|prevalidation outcome|pins member" agents/skills/plans/integration-points.md
scripts/py_guard.sh python3 scripts/check_sentence_length.py agents/skills/plans/integration-points.md
bash scripts/check-no-em-dash.sh touched
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
mise run test:required
```

### Task 1: Replace the four dangling numbered-rule referents on lines 27-28 of integration-points.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/integration-points.md`

Primary class anchors:
- `### With review-plan skill` in `agents/skills/plans/integration-points.md` (lines 27-28)

- [x] Confirm RED: run `grep -En "rule 12|rule 14|fold-gate-dispatch|fold-receipts|prevalidation outcome|pins member" agents/skills/plans/integration-points.md` and observe hits on lines 27-28 [class: REPOSITORY_TEST]
- [x] Replace lines 27-28 of `agents/skills/plans/integration-points.md` verbatim with the single paragraph `Review-plan Step 5 and Plan Quality Gate's fold rules verify every accepted fix landed in the plan text. That verification composes Validation rules 22 and 29 with the Pre-review text-policy sweep (provider: review-plan; consumer: plans).`, touching no other line of the file: given the edited file, expects all four dangling referents removed, every surviving citation to resolve on disk, sentence count under 20 words per sentence, and net -1 line with strictly fewer bytes [class: IMPLEMENTATION_REQUIRED]
- [x] Confirm GREEN: run all commands in `## Validation Commands` and verify `git diff --numstat` shows net non-test harness lines <= 0 with strictly fewer bytes [class: REPOSITORY_TEST]
- [x] Commit: `docs: repair four dangling numbered-rule referents in plans integration points`
