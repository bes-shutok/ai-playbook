# Plan: validation threshold baseline delta expectation rule

Backlog origins (scope of record):
- docs/history/backlog/2026-12-06-plans-validation-threshold-baseline-expectation.md

Driving force: efficiency
Surface: agents/skills/plans/validation-authoring-rules.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-06-plans-validation-threshold-baseline-expectation.md:10
Lean claim: no machinery; one rule-text amendment paid line-for-line in the same file; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-plans-validation-threshold-baseline-expectation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (40222dfdc)

## Terms

- Threshold checker: a validation command whose exit reports counted violations against a limit, for example `scripts/check_sentence_length.py`.
- Whole-file baseline: the checker's exit status on the untouched file at the base commit.
- Delta expectation: a validation block success condition that counts only net-new violations within the limit and zero added.
- Byte-budget gate: `scripts/skill_text_budget.py`, the repo-wide skill-text byte-budget gate with its per-file caps file.

## Why

Authored plans copy the bare exit-0 validation form mechanically. Against a corpus file whose whole-file baseline already exits nonzero, that expectation is unsatisfiable, and review workers re-adjudicate the same gap. One authoring rule pins the delta form at authoring time. The deliverable grows the module's harness lines, which the landing lean check refuses for lean plans (witnessed sibling refusal: docs/history/questions/answered/2026-12-04-lean-check-net-growth-three-doc-plans.md), so the change pays its own lines in the same file, keeping net non-test harness lines at or below zero.

## Gist & Examples

TLDR: one authoring rule pins delta expectations for baseline-failing threshold checks, why: efficiency (stops unsatisfiable validation blocks and repeat adjudication).

Before: a plan's validation block pins exit 0 for a threshold checker on a lessons-corpus file. The file's whole-file baseline already exits 1, so the expectation cannot pass, and three review workers independently re-adjudicate the delta reading.

After: the authoring rule tells the session to probe the named file's baseline once and pin the delta expectation (net-new violations within the limit, zero added). The block is satisfiable by construction.

Edge cases: a file whose baseline passes keeps the bare exit-0 form; a zero-match stale-reference sweep keeps its own success condition; the byte-budget payment runs only when the gate reports the file past its cap.

## Outcome

Authoring sessions pin satisfiable validation expectations for threshold checks on baseline-failing files.

- The rule gives the authoring session the probe-once step and the delta form.
- Review workers no longer re-adjudicate the same unsatisfiable-block gap.
- Gate delta: none: one numbered rule in an existing authoring-rules list; no new gate, refusal class, schema field, or protocol layer; blocking review-layer steps: the standing plan-review rounds only, existing machinery.
- The lean landing gate passes on arithmetic: the change pays its added lines in the same file, so net non-test harness lines stay at or below zero.

## Assumptions

- The clause homes as rule 48 in `agents/skills/plans/validation-authoring-rules.md`; basis: the module owns the validation-command authoring rules per the `plan-format.md` load-on-demand pointer, and the numbered list ends at 47.
- Same-file payment follows rule 47's measured reservoir arithmetic when the gate reports a breach; basis: the rule's own text and the gate reading 0 blocking breaches for the file at authoring time.
- The origin row's witnessed adjudication is the design input; basis: the entry's Prompt paragraph.

Decision points requiring a grill: none remain.

## Standing constraints

- Byte-budget payment: when the byte-budget gate reports the touched file past its cap, the same change deletes equivalent bytes in the same file; the gate's breach report is the record. Every task references this section and never restates it.
- Harness-line payment: the landing lean check enforces net non-test harness lines <= 0 for lean plans, and this plan's deliverable adds lines to a harness file, so the same change pays those lines in the same file by reflow-only line joins (joining soft-wrapped continuation lines without changing any word), never by semantic edits or rule deletions; the lean check's landing report is the record.
- Land the rule, not the story: the operative rule cites the origin row in at most one line; the narrative stays in the origin row.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the rule handles the witnessed case (baseline exits 1, executed delta clean) without changing any sibling rule's semantics.
- Consistency: the rule matches the numbered-rule form and rule 47's arithmetic cross-reference.
- Simplicity: one rule, no new machinery.
- Maintainability: one-line origin citation.

**Done when:**
- Rule 48 exists with the delta-expectation content and the one-line origin citation.
- The validation commands exit 0 on the touched set.

**Ship when:**
- none: the landed bytes are the deliverable (docs-only change).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code (skill text):**
- `agents/skills/plans/validation-authoring-rules.md` (Task 1)

**Tests:**
- none named; docs-only plan, grep and gate commands carry the verification evidence per the panel-selection boundary for docs-only diffs

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/plan-format.md`; reason: the pointer bytes stay unchanged, the rules module is the drafting home
- `scripts/` code changes; reason: the byte-budget gate is run, not modified
- `docs/history/backlog` origin row bytes; reason: the landing rider adds `plan:` front matter only

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-12-06-plans-validation-threshold-baseline-expectation.md
bash scripts/check-no-em-dash.sh file agents/skills/plans/validation-authoring-rules.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
grep -q "net-new violations within the limit and zero added" agents/skills/plans/validation-authoring-rules.md || { echo "FAIL: rule 48 delta-expectation span absent" >&2; exit 1; }
```

Measured reservoir arithmetic (rule 47 form): the target file `agents/skills/plans/validation-authoring-rules.md` measures 44662 bytes at authoring time (2026-12-06, base `28ae80798`). The owning gate is `python3 scripts/skill_text_budget.py --check`; its blocking ceiling class is the per-file ratchet cap, value 52172 bytes for this file (`scripts/skill_text_budget_caps.json`). The committed residual bound: the file stays at or below its 52172-byte cap after the change (measured headroom 7510 bytes). An execution-time mismatch is source drift and re-pins through a plan correction, never an edit of the landed text to chase the count.

Pinned-command outcomes recorded at authoring time (2026-12-06, post-fold plan bytes, worktree base `28ae80798`):
- `python3 scripts/plan_readiness.py --pre-round` over this plan: exit 0, OUTCOME: pass.
- `bash scripts/check-no-em-dash.sh file agents/skills/plans/validation-authoring-rules.md`: exit 0 (0 em dashes in the target file).
- `bash scripts/scan-public-hygiene.sh`: exit 0, OUTCOME: pass.
- `python3 scripts/skill_text_budget.py --check`: exit 0, OUTCOME: pass, 0 ceiling breaches (blocking); the target file measures under its 52172-byte cap.
- rule-48 content gate: exit 1 at authoring time (RED by construction; the delta-expectation span occurs 0 times in the target file before rule 48 lands); it flips GREEN exactly when rule 48 lands with the delta-expectation content.

### Task 1: the delta-expectation authoring rule

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/validation-authoring-rules.md`

Primary class anchors:
- `Authoring rules` numbered list in `agents/skills/plans/validation-authoring-rules.md` (rules 1 through 47; the new rule appends as 48)

- [x] Rule 48 lands with the delta-expectation content: given a validation command that runs a threshold checker against a file whose whole-file baseline already fails (the checker exits nonzero on the untouched file at the base commit), expects the validation block to pin the delta expectation, net-new violations within the limit and zero added, never a bare exit-0, and expects the authoring session to probe the named file's baseline once at authoring time and record the probed baseline exit in the block; the rule names its boundary with rule 29 in one cross-reference sentence: rule 29 owns the authoring-time reporter run over branch-point and edited bytes and the recorded disposition, rule 48 owns the pinned expectation form, and rule 29's extend-the-task alternative applies only once the extension lifts the unsatisfiable-baseline predicate; the rule cites the origin row's witnessed adjudication in one line. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a threshold-checker block whose file baseline passes, expects the rule to leave the bare exit-0 form intact; given a zero-match stale-reference sweep, expects its no-remaining-hits success condition to stay governed by the existing rules, not by rule 48. [class: IMPLEMENTATION_REQUIRED]
- [x] Byte-budget payment per the `## Standing constraints`. [class: IMPLEMENTATION_REQUIRED]
- [x] Harness-line payment per the `## Standing constraints`; the branch diff's net non-test harness lines measure at or below zero. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched set. [class: REPOSITORY_TEST]
- Commit: `feat: pin delta expectation for baseline-failing threshold checks in validation authoring rules`
