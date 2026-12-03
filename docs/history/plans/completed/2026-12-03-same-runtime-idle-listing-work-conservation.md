# Plan: unavailable idle listing holds same-target only

Backlog origin: docs/history/backlog/2026-12-03-same-runtime-idle-listing-blocks-independent-work.md
Driving force: efficiency
Surface: agents/skills/maintenance/guards.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-same-runtime-idle-listing-blocks-independent-work.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-same-runtime-idle-listing-work-conservation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (653431f32)

## Terms

- idle-time child: a maintenance child dispatched without a scheduled fire time (null `fire_at`), tracked by the runtime's idle queue.
- idle-task listing: the runtime read that shows idle tasks queued or running (the overlay-named primitive).
- unavailable listing: an idle-task listing that is refused, unreadable, ambiguously omits the child, or leaves the drain bound undecidable.
- target-scoped hold: a lane hold that names only the child's own recorded target, letting a distinct-target candidate proceed.
- independent target: a candidate whose target differs from the held child's recorded target.
- recorded target: the (idle)-marked target recorded on the child's entry, the same span the queue-position release already compares.
- attribution rule: the overlay rule that decides whether an idle entry belongs to this session's lineage.
- same-target protection: the existing hold that keeps a candidate matching the held child's target from dispatching.

## Why

The idle clause treats an unavailable idle-task listing as a lane-wide hold: "with the idle listing unavailable, the hold stands unchanged". Without a listing the guard cannot distinguish running from queued work, and it has no target-scoped fallback for independent authoring, so missing evidence blocks every candidate in the lane. The foreign-listing sentence narrows only the past-six-hours same-target case and does not cover this one. The 2026-12-03 08:17Z boundary priced it: an idle author child recorded at 06:23Z targeting the required-suite accounting row, a same-runtime session with no usable listing, 1 percent quota used, 283 minutes to reset, an abundant governor reading, and no candidate authored.

## Gist & Examples

TLDR: an unlistable idle child holds only its own recorded target, so independent authoring proceeds through the existing guards during listing gaps (efficiency).

Before: 2026-12-03 08:17Z: a pending idle author child (recorded 06:23Z) targeted `docs/history/backlog/2026-11-30-required-suite-accounting-error-under-load.md`; the session's idle listing was unavailable; G1a held lane-wide; no candidate was authored despite 1 percent quota used, 283 minutes to reset, and an abundant governor reading.

After: the same snapshot reads the hold target-scoped: the idle child stays pending with its recorded target protected, and the distinct eligible authoring target proceeds through the existing worktree, merge-lock, fleet-cap, and lane guards.

Edge cases: a candidate matching the held child's recorded target still blocks (same-target protection); audit-kind and re-triage-kind holds keep their lane-wide exclusivity byte-intact; an entry with no recorded target keeps the lane-wide fail-closed hold; the child's outcome stays pending and its six-hour horizon backstop stands; the foreign-listing sentence stays byte-unchanged; the child stays fleet-counted while held.

## Outcome

Independent authoring no longer idles for an entire listing gap.

- A pending idle child with a recorded target holds only that target while the listing is unavailable.
- A distinct eligible target proceeds through the existing guard set with no override.
- The held child keeps its pending outcome, its fleet count, and its six-hour horizon backstop.

Gate delta: none; no refusal class, hard gate, fence, protocol layer, schema field, or dispatch-pausing condition is added or removed. The idle clause's unavailable case narrows from a lane-wide hold to a target-scoped hold keyed on the recorded target; the audit and re-triage exclusivity sentences, the foreign-listing sentence, and the six-hour horizon stay byte-unchanged. Net machinery unchanged; the lean claim holds net non-test harness lines at or below 0.

Follow-up disposition rule: none; the plan leaves no anticipated candidate leads. The listing-integration direction stays rejected in the origin row and needs no follow-up filing.

## Assumptions

- assume the unavailable case keys on the entry's recorded target, the same (idle)-marked span the queue-position release already compares; basis: the existing comparison text in the guards.md idle clause, reusing it adds no new span
- assume a proceeding independent target still passes the full guard set (worktree, merge-lock, fleet cap, lane guards); basis: the origin row's expected shape and the queue-position release precedent
- assume the decisions.md change is one aligning sentence in the D2 queued-idle clause, no predicate rewrite; basis: the origin entry's wire-to instruction and the fallback clause's own basis-reading rule

Decision points requiring a grill: fallback scope keyed on the recorded target with no-target entries keeping lane-wide (receipt 2026-12-03, maintenance-selected arm, Terms and Task 1).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the 08:17Z snapshot re-reads admitted; same-target, audit, and re-triage holds still block; a no-target entry keeps the lane-wide hold
- simplicity: no new machinery; net non-test harness lines at or below 0
- maintainability: the fix reuses the recorded-target comparison span and the existing guard set
- observability: the lane decision_reason records the release reason with the unavailable-listing basis

**Done when:**
- guards.md defines the unavailable-listing target-scoped arm inside the idle clause
- the decisions.md queued-idle clause aligns with the narrowed hold
- the 08:17Z witnessed snapshot walkthrough re-reads with the child pending and the distinct target proceeding
- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` exits 0
- the pinned lean-check command exits 0 with the lean claim holding
- the em-dash added-lines gate and the public hygiene scan exit 0

**Ship when:**
- none

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/guards.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 1)

**Tests:**
- none; the gates in Validation Commands are the verification surface

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/zcode-scheduling-primitives.md`; the attribution rule and overlay primitives are read-only here
- `agents/skills/maintenance/state-file.md`; the `children[]` entry schema and idle markers are unchanged
- any idle-queue listing integration; rejected in the origin row, machinery without an outside-project witness

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-03-same-runtime-idle-listing-work-conservation.md
```

Pinned-command outcomes: recorded 2026-12-03 on the authored bytes at branch point 97bbfeee4: the pre-round readiness check exited 0 (`OUTCOME: pass`); the sweep commands are re-run and recorded after the last plan write before the first review round. Working directory for every command above: the repository root.

Reservoir arithmetic for the Task 1 self-finance commitment: guards.md measured 25380 bytes and decisions.md measured 74264 bytes at authoring time (`wc -c`, 2026-12-03, branch point 97bbfeee4); the owning gates are `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` (guards.md blocking ceiling 29453 bytes per `scripts/skill_text_budget_caps.json`) and the pinned lean-check command (net non-test harness lines at or below 0 across the changed files); both edits stay inside existing single-line bullets, so the lean-check lines claim holds with no net line growth.

### Task 1: Narrow the unavailable-listing idle hold to the recorded target

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/guards.md`
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `G1e` in `agents/skills/maintenance/guards.md` (the state-file arm's idle clause, mirrored to `G1a` authoring children)
- `D2 (author)` in `agents/skills/maintenance/decisions.md` (the queued-idle scoped fallback clause, one aligning sentence)

- [x] Given an idle-time child with a recorded target and an unavailable listing, expects the hold to read target-scoped: only a candidate matching the recorded target blocks [class: IMPLEMENTATION_REQUIRED]
- [x] Given a distinct eligible target and the same unavailable listing, expects the candidate to proceed through the existing worktree, merge-lock, fleet-cap, and lane guards with no override, the release reason recorded with the unavailable-listing basis [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the 2026-12-03 08:17Z witnessed snapshot (idle author child recorded 06:23Z targeting the required-suite accounting row; unavailable listing; 1 percent quota used; 283 minutes to reset; abundant governor reading), expects the re-read to keep the child pending with its target protected and to admit the distinct authoring target [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a candidate matching the held child's recorded target, expects the same-target hold to keep blocking it [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an audit-kind or re-triage-kind idle-held child with an unavailable listing, expects its lane-wide exclusivity hold byte-intact; a dispatched candidate never releases it [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an idle-time child whose entry carries no recorded target and an unavailable listing, expects the lane-wide fail-closed hold to stand unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Given the unavailable listing, expects the held child's outcome to stay pending (no vanish inference) and its six-hour horizon backstop to stand unchanged, the child staying fleet-counted while held [class: IMPLEMENTATION_REQUIRED]
- [x] The foreign-listing sentence, the queue-position release, the attribution-rule references, and the audit and re-triage exclusivity sentences stay byte-unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] The decisions.md queued-idle clause gains one aligning sentence: the unavailable-listing arm resolves the hold at the guard for distinct targets, so the fallback's basis-reading sees the narrowed hold for the held child's own target only [class: IMPLEMENTATION_REQUIRED]
- [x] Net non-test harness lines across guards.md and decisions.md at or below 0: both edits stay inside existing single-line bullets; the pinned lean-check command exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `feat: unavailable idle listing holds same-target only`

### Task 2: Gate walkthrough and witnessed-shape re-read

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- none; verification only

Primary class anchors:
- `G1e` in `agents/skills/maintenance/guards.md` (the edited idle clause re-read for the walkthrough)

- [x] Run `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`; expect exit 0 with 0 blocking breaches [class: REPOSITORY_TEST]
- [x] Run `bash scripts/check-no-em-dash.sh added-lines --base main` (main is the facts base_branch); expect exit 0 [class: REPOSITORY_TEST]
- [x] Run `bash scripts/scan-public-hygiene.sh`; expect exit 0 [class: REPOSITORY_TEST]
- [x] Run the pinned lean-check command from the Validation Commands block; expect exit 0 with the lean claim holding [class: REPOSITORY_TEST]
- [x] Walk the 08:17Z witnessed snapshot and the three safety shapes (same-target block, audit exclusivity, no-target lane-wide) through the edited clause; record all four reads in the run manifest [class: REPOSITORY_TEST]
