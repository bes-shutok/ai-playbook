# Plan: Synthesize the Phase 3 review record only from authoritative worker returns

Backlog origin: docs/history/backlog/2026-12-06-execute-plan-review-record-authoritative-returns.md
Driving force: reliability (outside the five driving principles; justification: the witnessed eager-parent defect wrote the run's acceptance evidence from unverified interim verdicts, so the record gating the execution exit silently misreported the run; park-triage would not take it: the fix pins the synthesis source of an existing record paragraph, adding no machinery)
Surface: agents/skills/execute-plan/phase-3-review.md
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-execute-plan-review-record-authoritative-returns-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (4464ca6c037302e282a8c299c29c30c27b306487 pre-squash branch tip)

## Terms

- Authoritative returned JSON: the lens worker's final structured return delivered through the Review lens worker template's return contract (agents/skills/execute-plan/subagent-prompts.md).
- Interim verdict: a worker's in-flight chat-level or partial summary delivered before its authoritative return.
- Late return: an authoritative return arriving after the run's landing.
- Record addendum: a dated correction appended to the existing review record, never a rewritten verdict or a re-opened run.
- Correction-landing vehicle: a minimal follow-up correction landing on the base branch that carries a late blocking finding's fix into the landed corpus; never a re-opened run.

## Why

The Phase 3 parent synthesizes each round's review record, and nothing in the Step 3.1 text pins the synthesis source: the 2026-12-06 witnessed run wrote a "zero findings" record from early worker verdict summaries while the workers still ran; the authoritative returns arrived after the landing carrying one Medium blocking finding, and the record needed three post-landing addenda plus a one-line correction landing on main (the origin row's evidence). The clause pins the source of record so the eager-parent shape cannot recur.

## Gist & Examples

TLDR: Step 3.1 of agents/skills/execute-plan/phase-3-review.md gains one clause beside the record-output paragraph pinning review-record synthesis to the workers' authoritative returned JSON, so interim verdicts never source findings and a late return adjudicates under Step 3.2 as a record addendum (driving force: reliability).

Before: the parent writes the round record from whatever worker output is visible when it synthesizes; an early clean verdict can be recorded while a still-running worker's full return carries blocking findings.

After: in a round that dispatched lens workers, the record is synthesized only from those workers' authoritative returned JSON, and interim or chat-level verdicts never source findings; in a parent-executed fallback or recovery round the parent records its own inline analysis; a return arriving after the landing adjudicates under the Step 3.2 triage rules and lands as a record addendum, never a re-opened run; a valid blocking finding owns a correction-landing vehicle.

Edge cases: a return that never arrives keeps the existing partial-panel and timeout arms governing the round (the clause constrains the record's sources, not the panel's completeness duties); the Step 3.1 verification gate's record-existence checks are unaffected (the record still exists and stays non-empty); both parent-executed round shapes keep their own record duty for the parent's inline analysis: the recovery template and the Dispatch-blocked panel fallback round, where no worker JSON exists.

## Outcome

A Phase 3 review record can no longer report findings, or their absence, from interim verdicts; late authoritative returns keep the sanctioned post-landing correction path instead of re-opening a landed run.

- One clause beside the record-output paragraph of Step 3.1 carrying the four semantics: in a worker-dispatched round, authoritative-JSON-only synthesis (a parent-executed fallback or recovery round records the parent's inline analysis); interim and chat-level verdicts never source findings; a late return adjudicates under the Step 3.2 triage rules and lands as a record addendum, never a re-opened run; a valid blocking finding owns a correction-landing vehicle.
- The clause cites this plan's archived path under docs/history/plans/completed/ once as design input and adds no gate, validator, dispatch-model change, or worker-contract change.

Gate delta: none; the clause constrains an existing record's synthesis source beside an existing paragraph; no gate, validator, or refusal class is added.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The Step 3.1 record-output paragraph (the "Review output:" paragraph naming the `-code-review-r<N>.md` path) is the synthesis site the clause extends (basis: agents/skills/execute-plan/phase-3-review.md read 2026-12-06).
- Step 3.2 owns post-record triage; accepted-fix re-review scoping lives in the Phase 3 preamble paragraph Provisional vs accepted findings and the Verify-fix vs fresh review section; the post-landing correction vehicle is new content the clause itself introduces, witnessed by the origin row's correction landing (basis: agents/skills/execute-plan/phase-3-review.md read 2026-12-06).
- Lens workers return structured JSON through the Review lens worker template's return contract (basis: agents/skills/execute-plan/subagent-prompts.md, read 2026-12-06).
- The witnessed incident and its three record addenda plus the correction landing are the design input of record (basis: the origin row, read 2026-12-06).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the clause pins the synthesis source without changing the verification gate's existence checks, the panel completeness arms, or the Step 3.2 adjudication the late return rides.
- simplicity: one clause in one file; the worker return contract and the dispatch model untouched; net operative-text delta paid by tightening in the same file.

**Done when:**
- The clause lands beside the record-output paragraph of Step 3.1 with the four semantics named in the Outcome and this plan's archived path cited once as design input. [class: IMPLEMENTATION_REQUIRED]
- The payment receipt lands in the task log: honest tightening of verbose or duplicated operative clauses in this file applied first (for example the duplicated `dispatch_failed` bullets; never a witness or admission citation clause), then the net line delta measured with `git diff --numstat main...HEAD -- agents/skills/execute-plan/phase-3-review.md` recorded as added minus removed with the measured numbers written out (the result must be <= 0). [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree. [class: REPOSITORY_TEST]
- Commit: `docs: pin Phase 3 review-record synthesis to authoritative worker returns`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/phase-3-review.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/subagent-prompts.md`; the worker return contract stays unchanged (the origin row's `where:` field names it beside the surface for orientation only).
- `agents/skills/execute-plan/SKILL.md` and the phase files' gate machinery; no gate changes.
- The Step 3.2 adjudication rules themselves; the late return rides them unchanged.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-execute-plan-review-record-authoritative-returns.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-06-execute-plan-review-record-authoritative-returns.md
```

### Task 1: Add the authoritative-returns clause to Step 3.1

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/execute-plan/phase-3-review.md`
- `docs/history/backlog/2026-12-06-execute-plan-review-record-authoritative-returns.md` (deleted in this change; landing the clause completes the backlog item)

Primary class anchors:
- The record-output paragraph of Step 3.1 (the "Review output:" paragraph) and its neighboring verification-gate items

- [x] Baseline demonstration: the Step 3.1 text carries no synthesis-source pinning for the review record today (grep the file for authoritative-returns and synthesis-source wording before any edit). [class: REPOSITORY_TEST]
- [x] The clause lands beside the record-output paragraph: in a round that dispatched lens workers the review record is synthesized only from those workers' authoritative returned JSON, and interim or chat-level verdicts never source findings; a parent-executed fallback or recovery round records the parent's inline analysis; a return arriving after the landing adjudicates under the Step 3.2 triage rules and lands as a record addendum, never by re-opening the run; a valid blocking finding owns a correction-landing vehicle; this plan's archived path under docs/history/plans/completed/ cited once as design input. [class: IMPLEMENTATION_REQUIRED]
- [x] The origin row is deleted in this change (landing the clause completes the item; citing records point at the covering plan). [class: IMPLEMENTATION_REQUIRED]
- [x] Payment receipt lands in the task log: honest tightening of verbose or duplicated operative clauses in this file applied first (for example the duplicated `dispatch_failed` bullets; never a witness or admission citation clause), then the net line delta measured with `git diff --numstat main...HEAD -- agents/skills/execute-plan/phase-3-review.md` recorded as added minus removed with the measured numbers written out (the result must be <= 0). [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, the lean-check command printing its no-trigger skip and exiting 0 (the budget gate verifies the cap; the receipt above verifies the net-line claim). [class: REPOSITORY_TEST]
- [x] Commit: `docs: pin Phase 3 review-record synthesis to authoritative worker returns`

## Disposition of question file

None; Resolution: lean with no ask condition met and no operator decision required.
