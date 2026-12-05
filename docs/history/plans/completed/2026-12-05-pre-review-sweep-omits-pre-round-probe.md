# Plan: Order the pre-round structural probe in the pre-review sweep

Backlog origin: docs/history/backlog/2026-12-05-pre-review-sweep-omits-pre-round-probe.md
Driving force: efficiency
Surface: agents/skills/plans/plan-quality-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-06-pre-review-sweep-payment-arithmetic.md
Cause evidence: docs/maintenance/lessons/family-a.md:716
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-pre-review-sweep-omits-pre-round-probe-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.0h total, largest task 0.5h
Executed: yes (5f340d8ea)

## Terms

- Pre-round structural probe: `python3 scripts/plan_readiness.py --pre-round <plan>`; runs the structural readiness set review-record-independently.
- Pre-review text-policy sweep: the plan-quality-gate boundary that orders its checks after the last plan-file write and before round one.
- Fold batch: the fixes applied between two review rounds.
- needs-operator: a certification refusal class that stops the run for an operator decision.

## Why

Mechanical plan-shape defects survive review rounds because the sweep orders only the text-policy gates; the corpus directs the probe at the same boundary (lesson 386 rule (a)) and the module carries it only as an optional "may run". Ordering the probe in the sweep front-loads every structural refusal before round one, the economics lesson 386 witnessed twice (2026-11-03 and 2026-12-05).

## Gist & Examples

TLDR: The pre-review sweep orders the pre-round structural probe beside the em-dash and hygiene gates and gates round-one launch on its exit code, so mechanical shape defects die before the first review round (driving force: efficiency).

Before: a `Cause evidence:` header carrying prose tokens survives review rounds 1 and 2; the full readiness gate refuses with a needs-operator stop after the loop closes; the repair is a mechanical format commit (witnessed 2026-12-05).
After: the same header is refused by the probe at the sweep; the run fixes it as a plain pre-review edit and round one reviews clean bytes.
Edge cases: a fold batch that restructures content: lesson 386 rule (b) already orders the re-run and the re-certification; the sweep change cites that rule's home instead of restating it.

## Outcome

Authoring runs catch mechanical plan-shape defects at the sweep, before the first review round.

- A plan with a structural shape defect is refused by the probe at the sweep and fixed as a plain pre-review edit.
- Round-one launch gates on the probe's exit code beside the em-dash and hygiene exits.
- Every fold batch re-runs the probe before the next round or the certification attempt, per lesson 386 rule (b).

Gate delta: none unchanged; the sweep composes the existing `--pre-round` script at its existing boundary; it adds no gate, validator, or refusal class, and the sweep's composition line stays the admission record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The probe exists and refuses prose-token headers today (basis: `scripts/plan_readiness.py --pre-round`; the witnessed refusal is recorded on the origin row, 2026-12-05).
- Lesson 386 (`docs/maintenance/lessons/family-a.md`) stays the rule's home for both the sweep boundary (rule (a)) and the fold boundary (rule (b)); the module cites it and does not restate it (basis: lesson 386 read 2026-12-05).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the sweep's ordering matches lesson 386 rules (a) and (b) with no restatement drift; the probe line names the same command the lesson names.
- simplicity: net operative-text growth is paid by tightening in the same file (the lean claim honored).

**Done when:**
- The sweep in `agents/skills/plans/plan-quality-gate.md` orders the probe beside the em-dash and hygiene gates and gates round-one launch on all three exit codes.
- The fold-boundary sentence cites lesson 386 rule (b) as the rule's home.
- The readiness section no longer carries permissive "may run" probe wording that conflicts with the ordering.
- The probe refuses a fixture plan whose `Cause evidence:` header carries prose tokens, the witnessed defect class. [class: REPOSITORY_TEST]
- The byte-budget gate reports no blocking breach for the touched file. [class: REPOSITORY_TEST]

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/plan-quality-gate.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/lessons/family-a.md`; cited as the rule's home, never edited by this plan.
- `scripts/plan_readiness.py`; the probe script is consumed as-is.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-pre-review-sweep-omits-pre-round-probe.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Order the probe in the Pre-review text-policy sweep

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/plan-quality-gate.md`

Primary class anchors:
- `Pre-review text-policy sweep` section in `agents/skills/plans/plan-quality-gate.md`

- [x] Baseline demonstration: the probe refuses a scratch fixture whose `Cause evidence:` header carries prose tokens, before any edit. [class: REPOSITORY_TEST]
- [x] The sweep orders the probe: a line after the hygiene-scan line runs `python3 scripts/plan_readiness.py --pre-round <the plan path>` and names lesson 386 rule (a) as the order's home; given a plan with prose tokens in `Cause evidence:`, expects the probe refusal at the sweep before round one. [class: IMPLEMENTATION_REQUIRED]
- [x] Round-one launch gates on all three exit codes: the wording "exit codes of both checks" becomes "exit codes of all three checks". [class: IMPLEMENTATION_REQUIRED]
- [x] The fold boundary cites rule (b): a sentence after the gating line re-runs the probe after every fold batch, before the next round or the certification attempt, citing lesson 386 rule (b) as the rule's home, never restating it. [class: IMPLEMENTATION_REQUIRED]
- [x] Payment lands in the same file: the readiness section's permissive probe wording (the "checks the plan shape only" pair) is retargeted to the sweep ordering, and the net operative-text delta stays at or below zero bytes. [receipt: the clause is arithmetically unsatisfiable as written (mandated additions 361 B vs at most 123 B payable in the review-pinned retarget-not-delete shape; floor at or above +188 B net); the implementing worker measured +238 B net (16004 to 16242 whole file) and the operator sanctioned the carry on 2026-12-06, answer "Sanction the +238 bytes and land the reviewed shape (Recommended)", recorded cd06e3ca8; the byte-budget gate stays green at 16242 of the 23847-byte cap] [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `feat: order the pre-round structural probe in the pre-review sweep`

## Disposition of question file

Question file: docs/history/questions/answered/2026-12-06-pre-review-sweep-payment-arithmetic.md (recorded and disposed to answered/ by the deciding commit).
Resolution: operator.
Operator answer: "Sanction the +238 bytes and land the reviewed shape (Recommended)".
Deciding commit: cd06e3ca8 (answer recording landed on main 2026-12-06; the payment clause was arithmetically unsatisfiable within the review-pinned retarget-not-delete shape; the operator sanctioned the +238 B carry).
Gate note: plan_readiness --pre-round exits 0 on the executed tree with the question file's for: entry present; the ask-side disposal empties the for: list on main (cd06e3ca8), so a probe re-run on the landed tree refuses on the absent link. The landed shape mirrors budget-pause (b4c6d98b5, 18ae42327); the disposal-versus-operator-gate tension is recorded here, not repaired here.
