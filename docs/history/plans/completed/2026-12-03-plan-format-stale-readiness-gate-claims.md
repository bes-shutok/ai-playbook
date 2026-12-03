# Plan: Remove stale readiness-gate parser claims from plans format docs

Backlog origin: docs/history/backlog/2026-12-03-plan-format-stale-readiness-gate-claims.md
Driving force: code-quality
Surface: agents/skills/plans/plan-format.md, agents/skills/plans/phase-1-requirements.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/plan-format.md:61 e7abdec40
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-plan-format-stale-readiness-gate-claims-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (f05b229d3)

## Terms

- readiness script: `scripts/plan_readiness.py`, the CLI check run at `--pre-round` and final certification.
- grill trailer: the closing `Decision points requiring a grill:` line in `## Assumptions`.
- classification tag: the `[class: IMPLEMENTATION_REQUIRED]` or `[class: REPOSITORY_TEST]` tag on a task checklist item.
- `Files:-coverage`: the rule that every path a task's acceptance items require sits in `Files:` and matches `Explicit must-fix`.
- planned-deletion marker: the `*(deleted)*` suffix on a task `Files:` path that execution removes.
- plan review: the `review-plan` panel that enforces plan-format rules the readiness script does not parse.

## Why

Commit `e7abdec40` deleted four structural parsers from the readiness script but left their claims in the plans format docs. Authors run `--pre-round`, see a pass, and assume the script verified the grill trailer, classification tags, and `Files:` coverage. Missing template items then survive into full review panels and force extra rounds.

## Gist & Examples

TLDR: Remove stale readiness-gate parser claims from the plans format docs, fixing misleading code-quality guidance after `e7abdec40`.

**Before (today).** `plan-format.md` claims the readiness script parses semicolon-separated grill receipts and catches wrapped tags via `scope_classification_problem`. It also claims warning-only `Files:-coverage` and a `Files-existence` exemption for `*(deleted)*` paths. `phase-1-requirements.md` repeats the semicolon-splitting claim and says `open:` fails the mechanical readiness gate. None of those parsers exist in `scripts/plan_readiness.py`.

**After (this plan).** Both docs state accurately what the readiness script checks. It checks a task heading, non-rejected location, cause-gate headers and resolution, and latest review round `ready=yes`. They state that plan review enforces the grill trailer, `Gate delta:`, classification tag placement, `Files:-coverage`, and `*(deleted)*` usage. Both files shrink in bytes, and the readiness script stays unchanged.

**Edge cases.** `agents/skills/plans/plan-quality-gate.md` already lists the four live readiness checks accurately, so it stays untouched. Pinned lines verified by `scripts/test_plain_english_rule_lines.py` stay byte-intact. Verdict-versus-bytes pinning in `scripts/plan_readiness.py` is tracked separately. The `runtime_capabilities.py` attribution line in `agents/skills/execute-plan/invocation-and-orchestration.md:168` stays out of scope under the seam rule because an open plan edits that file.

## Outcome

Plan authors get accurate guidance on what the readiness script verifies versus what plan review enforces.

- No plans skill doc claims deleted pre-`e7abdec40` structural parsers in `scripts/plan_readiness.py`.
- Both touched format docs state clearly that plan review enforces the grill trailer, tag placement, `Files:-coverage`, and planned-deletion markers.
- Both touched skill files shrink in byte size with zero machinery added.

Gate delta: none added. No refusal class, hard gate, fence, validator, or schema field is added or changed. The change deletes stale prose claims about four parsers already removed in `e7abdec40`.

## Assumptions

- assume `scripts/plan_readiness.py` stays byte-unchanged and zero machinery is added. Basis: prompt entry `docs/history/prompts/plan/2026-12-03-plan-format-stale-readiness-gate-claims.md` declares `Resolution: lean` and rejects re-adding deleted parsers.
- assume `agents/skills/plans/phase-1-requirements.md` lines 122 and 130 belong in scope beside `plan-format.md`. Basis: a direct sweep over `agents/skills/` found those exact two lines repeating the deleted semicolon-splitting and mechanical-readiness-gate claims.
- assume `agents/skills/plans/plan-quality-gate.md` needs no edit. Basis: lines 237-241 already describe the four live checks in `scripts/plan_readiness.py`.

Decision points requiring a grill: none remain.

## Standing constraints

- Skill-file byte budgets: `scripts/skill_text_budget.py --check` must pass with net byte reduction in both touched files.
- Plain language: skill text follows "Clear technical English" (`docs/AGENTS.md`). Added lines carry no em dashes. Added sentences stay within the gate limits.
- Lean resolution: `scripts/plan_readiness.py` stays byte-identical (`git diff <base-branch> -- scripts/plan_readiness.py` is empty), and harness non-test lines stay <= 0.
- Pinned witnesses: every line asserted by `scripts/test_plain_english_rule_lines.py` stays intact.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the negated grep sweep over `agents/skills/` finds zero claims of the four deleted pre-`e7abdec40` readiness parsers.
- consistency: `plan-format.md` and `phase-1-requirements.md` match `scripts/plan_readiness.py`'s actual four checks.
- simplicity: both edited files shrink in bytes with zero new machinery.

**Done when:**
- the Task 1 negated grep sweep over `agents/skills/` exits 0.
- `git diff --exit-code <base-branch> -- scripts/plan_readiness.py` exits 0.
- both touched files have strictly fewer bytes than on `<base-branch>`.
- `test_plain_english_rule_lines.py`, `skill_text_budget.py --check`, `check-no-em-dash.sh`, the sentence-length gate on the plan and edited skill files, and `scan-public-hygiene.sh` each exit 0.

**Ship when:**
- Plan authors rely on `review-plan` rather than `--pre-round` for format elements. Human-owned observation; no repository check covers it.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/plan-format.md` (Task 1)
- `agents/skills/plans/phase-1-requirements.md` (Task 1)

**Tests:**
- `scripts/test_plain_english_rule_lines.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan. The link holds when a finding removes another stale readiness-parser claim under `agents/skills/` that the Task 1 sweep finds. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/plan_readiness.py`, `scripts/plan_shape.py`, and `scripts/cause_check.py`; reason: this lean plan fixes stale prose only and changes no scripts.
- `docs/history/backlog/2026-12-03-plan-readiness-certifies-verdict-not-bytes.md`; reason: verdict-versus-bytes pinning is a separate work item.
- `agents/skills/execute-plan/invocation-and-orchestration.md`; reason: its `runtime_capabilities.py` attribution belongs to a separate `execute-plan` surface targeted by open plan `2026-12-03-primary-resolution-landing-checkout.md` and stays out of scope under the seam rule.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh added-lines --base <base-branch>
scripts/py_guard.sh python3 scripts/check_sentence_length.py docs/history/plans/2026-12-03-plan-format-stale-readiness-gate-claims.md agents/skills/plans/plan-format.md agents/skills/plans/phase-1-requirements.md
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_plain_english_rule_lines.py -q
git diff --exit-code <base-branch> -- scripts/plan_readiness.py
! grep -rniE "scope_classification_problem|warning-only Files:-coverage|Files-existence|path-structural|readiness gate (parses|splits|accepts)|readiness parser|readiness validator.*Files|so the mechanical readiness gate fails" agents/skills --include='*.md'
```

### Task 1: Remove stale readiness-parser claims and verify plans format docs

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/plan-format.md`
- `agents/skills/plans/phase-1-requirements.md`
- `scripts/test_plain_english_rule_lines.py` (review-only)

Primary class anchors:
- `Plan Format` in `agents/skills/plans/plan-format.md`
- `Decision points requiring a grill` in `agents/skills/plans/phase-1-requirements.md`

- [x] Remove stale grill-trailer parser mechanics from `plan-format.md:61`: given line 61, expects the semicolon-separated receipt format kept. Remove claims that the readiness script parses receipts, placeholders, or fenced blocks. State that plan review enforces the trailer and `Gate delta:` [class: IMPLEMENTATION_REQUIRED]
- [x] Update `plan-format.md:127` to reflect actual readiness checks: given line 127, expects the deleted `"structural readiness validator stays path-structural"` claim removed. State that `scripts/plan_readiness.py` checks only task heading, non-rejected path, cause-gate headers and resolution, and latest review round `ready=yes` [class: IMPLEMENTATION_REQUIRED]
- [x] Remove deleted parser claims from `plan-format.md:144,167,168`: given lines 144, 167, 168, expects `scope_classification_problem`, the warning-only `Files:-coverage` validator claim, and the `Files-existence` exemption claim removed. State that plan review enforces classification tag placement, `Files:-coverage`, and `*(deleted)*` usage [class: IMPLEMENTATION_REQUIRED]
- [x] Remove repeated parser claims from `phase-1-requirements.md:122,130`: given lines 122 and 130, expects `"the readiness gate splits receipt segments on semicolons only"` and `"so the mechanical readiness gate fails"` removed. State that plan review enforces open grill receipts and link to `plan-format.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Verify net byte reduction in both files: given `wc -c` against `<base-branch>`, expects strictly fewer bytes in both `plan-format.md` and `phase-1-requirements.md` [class: REPOSITORY_TEST]
- [x] Verify the sibling sweep finds zero stale readiness-parser claims: given the negated grep in Validation Commands over `agents/skills`, expects exit 0 [class: REPOSITORY_TEST]
- [x] Verify the readiness script stays byte-identical: given `git diff --exit-code <base-branch> -- scripts/plan_readiness.py`, expects exit 0 [class: REPOSITORY_TEST]
- [x] Pin tests and gates pass: given the five Validation Commands checks (`test_plain_english_rule_lines.py`, `skill_text_budget.py`, `check-no-em-dash.sh`, `check_sentence_length.py`, `scan-public-hygiene.sh`), expects exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs: remove stale plan_readiness parser claims from plans format docs`
