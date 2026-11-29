# Plan: claim-held dry pick window conservation (bounded recheck and lane conversion)

Backlog origin: docs/history/backlog/2026-11-29-claim-held-dry-pick-idles-until-parent-cadence.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/template-authoring.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-claim-held-dry-pick-window-conservation-r*.md (the highest rN is authoritative, including any residual-findings list; `<slug>` is the plan file name without its date prefix, in lowercase).
Execution budget: 1h total, largest task 0.5h
Executed: yes (8dada4d49 pre-squash branch tip)

## Terms

- all-claims-held pick: a continuation-leg selection pass whose every reachable candidate is claim-held (a live exec/*, plan/*, or fix/* branch or worktree), so the lane's selection rule returns an empty set through the branch-claim skip.
- bounded recheck cycle: one wait with a named ceiling followed by one fresh disk re-survey; a peer landing inside the cycle is picked up immediately by the re-survey.
- switched-lane conversion: the starvation switch's lane lift (the Loop modes Starvation switch paragraph in agents/skills/maintenance/SKILL.md), applied to the continuation leg at the still-all-claimed boundary.
- genuinely empty reachable set: no dispatchable candidate after the recheck and the switched-lane conversion; the duty's only empty exit.
- definition home: the WORK-CONSERVATION CONTINUATION DUTY paragraph in agents/skills/maintenance/template-authoring.md, which agents/skills/maintenance/template-execution.md applies by reference.

## Why

The work-conservation continuation duty classifies an all-claims-held pick as an empty reachable set and exits, so a fresh five-hour window idles until the parent cadence even when a peer is one landing away (witnessed 2026-11-29 08:05Z). The coordination policy requires bounded waits on foreign holds (D-9) and the exit pin requires every lane input empty through switched-lane reach (D-18's Loop-scoped pin), but no text connects them at the carrier's continuation boundary. The answered operator decision owns the net growth this amendment adds.

## Gist & Examples

TLDR: the carrier continuation duty waits one bounded cycle and converts lanes at an all-claims-held pick instead of exiting dry, because idle paid window time is the costliest waste (driving force: automation).

Before: 2026-11-29 08:05Z, carrier automation-dd10f101: both open plans claim-held by live peer exec sessions, the pick classified the candidate set empty through the branch-claim skip, the session exited 0/1 on the standing-parent exemption, and the fresh five-hour window idled until the parent fire ten minutes later; the answer-skill peer landed shortly after the exit.

After: the same pick runs one bounded recheck cycle (wait up to 10 minutes, one fresh disk re-survey; a peer landing inside the cycle is picked up immediately), then the switched-lane conversion per the starvation switch when the re-survey still reads all-claims-held, and exits only on a genuinely empty reachable set: the reset-anchored successor at a wall, the standing-carrier exemption otherwise.

Edge cases: a peer landing inside the wait is picked up by the re-survey; a claim that stays held past the cycle still blocks and the take-over fence stays untouched; an unbounded poll is never armed (one cycle, named ceiling); the wall arm, the quota stop arm, and explicit operator caps keep their own populations.

## Outcome

Carrier continuation legs stop classifying claim-held work as an empty set, so a fresh window spends its quota on fleet work instead of idling.

- At an all-claims-held pick the duty runs one bounded recheck cycle before any dry classification.
- After a still-claimed re-survey the duty converts lanes per the starvation switch before any empty exit.
- The exit happens only when every lane input is genuinely empty, with the wall arm and the standing-carrier exemption keeping their recorded shapes.

Gate delta: one duty-sentence addition on a harness-internal surface (the WORK-CONSERVATION CONTINUATION DUTY paragraph in agents/skills/maintenance/template-authoring.md), declared machinery growth priced by the answered operator decision docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md plus the origin row's witnessed 2026-11-29 08:05Z idle window; admission fields: expected catch frequency every carrier boundary whose reachable set is claim-held (recurring nightly under the one-shot fleet), false-positive cost one bounded wait cycle plus one fresh re-survey per dry pick, sunset and review 2027-02-28 aligned with the conservation landing's review date (docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md); no new refusal class, hard gate, fence, protocol layer, or schema field; no removal; no dispatch-pausing condition; blocking review-layer steps: none added beyond the standard review rounds.

Follow-up disposition: none anticipated; the landing completes the amendment, the origin row and the dispatch entry are the landing's riders, and the next normal D2 turn selects the next eligible entry.

## Assumptions

- assume the origin row's observation (2026-11-29 08:05Z idle window) is accurate; basis: the row's recorded evidence and the scheduler state file's own stand-down record.
- assume the 10-minute wait ceiling is evidence-grounded; basis: the origin row's witnessed case measured the next natural surface look (the parent carrier) at ten minutes out; the ceiling is the duty's own bound, never a replacement for the wall arm or the parent cadence.
- assume agents/skills/maintenance/template-execution.md needs no edit; basis: its WORK-CONSERVATION CONTINUATION DUTY line applies the definition home by reference ("the definition's one home, applied by reference with nothing restated beyond the lane mapping"), so the amended definition governs both lanes.
- assume the corpus contract test's placement pins survive an in-paragraph insertion; basis: scripts/test_maintenance_d17_continuation_scenarios.py pins the duty paragraph's start line, its position immediately after the QUOTA-PAUSE RESUME-ARM DUTY paragraph, and its tail position before the closing fence, all preserved by an insertion inside the paragraph's own text.
- Shared-seam adjudication: the claimed draft plan docs/history/plans/2026-11-27-maintenance-work-conservation-indefinite-lanes.md (claim branch plan/maintenance-work-conservation-indefinite-lanes, commit fe88de070, Executed: no) shares agents/skills/maintenance/template-authoring.md with this plan on a different paragraph (the draft's continuation-default sentence in the Schedule-at paragraph and its BRANCH CLAIM overlap definition versus this plan's WORK-CONSERVATION CONTINUATION DUTY paragraph); the dispatch entry's roster names the claim-held recheck absent from that scope. This plan does not claim paragraph-distinctness beyond that reading; the edit lands through the merge landing lock in landing order, and any span the draft's landed form rewrites first is re-anchored on that landed form before this plan's edit applies.

Decision points requiring a grill: recheck cycle count and wait ceiling: single recheck with a 10-minute ceiling; receipt: operator decision docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md owns the work-conservation direction (2026-11-28) and the origin row's expected paragraph prescribes one bounded cycle (2026-11-29); affected section: Task 1 and Terms; conversion order: wait, re-survey, switched-lane conversion, exit; receipt: the origin row's expected paragraph fixes the order (2026-11-29); affected section: Task 1

## Standing constraints

- No em dash appears in any added line of this plan or its execution diff (scripts/check-no-em-dash.sh).
- The skill-text budget gate stays green: the Task 1 addition stays within agents/skills/maintenance/template-authoring.md's cap headroom (35,090 of 42,066 bytes measured at authoring time, 0 blocking breaches, scripts/skill_text_budget_caps.json); no deletion debt is owed.
- The amendment references standing machinery (D-9's bounded-wait policy at docs/maintenance/operator-directives.md, the starvation switch at agents/skills/maintenance/SKILL.md, D-18's Loop-scoped pin at the same home, the QUOTA-PAUSE RESUME-ARM DUTY in the same blueprint) by name and path; it never restates their text beyond the one reference sentence per reference.
- The insertion stays inside the duty paragraph's own text: no new paragraph may appear between the QUOTA-PAUSE RESUME-ARM DUTY paragraph and the closing fence (the corpus contract test's placement pins).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the amended paragraph classifies an all-claims-held pick as an occupied-lane state, orders the bounded recheck before the conversion and the conversion before the empty exit, and keeps the take-over fence sentence intact; the paragraph contains no unbounded-poll wording.
- conservation: the added bytes stay within template-authoring.md's cap headroom; scripts/skill_text_budget.py --check exits with 0 ceiling breaches after the edit.
- compatibility: explicit operator caps still stop at the cap; a wall still arms the reset-anchored successor; the survey's own stop set is untouched.

**Done when:**
- The amended paragraph carries the stop-set classification with the recheck, conversion, and exit order.
- The pinned validation commands pass: the em-dash gate, the public-hygiene scan, the budget gate, the pre-round readiness check, and the corpus contract test file.

**Ship when:**
- None beyond the landing: the amended duty text governs carrier fires immediately after the landing; no deployed or cross-team condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-authoring.md` (Task 1)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (review-only; its placement pins and scenario fixtures are the contract this amendment must not break)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it completes an amended span, fixes a contradiction the rewording introduced in the same file, or updates a cross-reference the amended text names. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-execution.md`; the defer applies the definition home by reference, so no edit is needed (a finding may re-open it only when the reference semantics break).
- `docs/maintenance/operator-directives.md`; the directive records are referenced, never edited.
- `agents/skills/maintenance/decisions.md` and `agents/skills/maintenance/guards.md`; the starvation switch and the D-9 and D-18 records are referenced, never edited.

## Validation Commands

Pinned-command outcomes recorded at authoring time (2026-11-29, worktree plan/claim-held-dry-pick-window-conservation at main tip 83407b8e1): em-dash gate touched-mode pass, hygiene scan pass, budget gate pass with 0 ceiling breaches, pre-round readiness pass, corpus contract test file pass, anchor-phrase grep fires (the anchor is absent today, the RED-today proof for Task 1's GREEN flip).

```bash
REPO="$(git rev-parse --show-toplevel)"
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched )
( cd "$REPO" && bash scripts/scan-public-hygiene.sh )
( cd "$REPO" && python3 scripts/skill_text_budget.py --check )
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-29-claim-held-dry-pick-window-conservation.md )
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q )
( cd "$REPO" && grep -q "all-claims-held pick" agents/skills/maintenance/template-authoring.md || { echo "all-claims-held classification absent from the duty paragraph"; exit 1; } )
```

### Task 1: classify an all-claims-held pick as occupied in the continuation duty

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-authoring.md`

Primary class anchors: none (prose-only amendment to skill text; no production behavior).

Line ledger: the WORK-CONSERVATION CONTINUATION DUTY paragraph (the definition home) gains the all-claims-held stop-set classification as one insertion inside the paragraph's own text; the addition is declared within the file's budget headroom (35,090 of 42,066 bytes at authoring time) and approved per the Operator decision file. No deletion is claimed: the paragraph carries no superseded span for this classification (verified by the authoring-time grep: the anchor phrase is absent today). The insertion must keep the paragraph's start line, its position immediately after the QUOTA-PAUSE RESUME-ARM DUTY paragraph, and its tail position before the closing fence (the corpus contract test's placement pins).

Span contract (the insertion's required content, in this order, as compact duty sentences; the executor words the prose):
1. The classification: an all-claims-held pick is an occupied-lane state, never an empty eligible set; the branch-claim skip reading as set-empty does not end the continuation.
2. The bounded recheck cycle: before any dry classification at that boundary, the duty runs one recheck cycle: wait up to 10 minutes (the named ceiling; the witnessed case measured the next natural surface look at ten minutes out), then one fresh disk re-survey that re-derives claims and candidates from disk; a peer landing inside the cycle is picked up immediately by the re-survey.
3. The conversion order: when the re-survey still reads all-claims-held, the duty runs the switched-lane conversion per the starvation switch (agents/skills/maintenance/SKILL.md, the Loop modes Starvation switch paragraph) before any empty exit; the by-reference application records the lift beside the continuation decision using the starvation switch's own mode-starved-bypass:<lane> record shape, so the conversion's disposition stays machine-visible to the next reader.
4. The exit: only a genuinely empty reachable set exits, recording the reset-anchored successor at a wall (the QUOTA-PAUSE RESUME-ARM DUTY's arming shape, referenced) or the standing-carrier exemption naming the carrier (D-18's Loop-scoped pin, docs/maintenance/operator-directives.md, referenced).
5. The fence sentence: the recheck observes and re-surveys only; the branch-claim take-over fence is untouched (a stale or unknown claim is still reported to the operator, never taken over).
6. The bound sentence: one recheck cycle with the named ceiling, never an unbounded poll.
7. The composition sentence: the classification composes with, never replaces, the explicit operator caps, the quota probe's stop arm, and the wall arm's populations.

- [x] The paragraph classifies the all-claims-held shape: given a continuation-leg selection pass whose every reachable candidate is claim-held by live claim branches or worktrees, expects the duty to run the bounded recheck cycle before any empty-set classification [class: IMPLEMENTATION_REQUIRED]
- [x] The cycle is bounded: given the recheck cycle, expects exactly one wait of up to 10 minutes followed by one fresh disk re-survey, and no wording that polls or repeats the cycle [class: IMPLEMENTATION_REQUIRED]
- [x] The conversion order and the exit: given a still-all-claimed re-survey, expects the switched-lane conversion per the starvation switch to run before any empty exit, with the lift recorded beside the continuation decision using the mode-starved-bypass:<lane> record shape; given a genuinely empty reachable set after the conversion, expects the exit as the reset-anchored successor at a wall or the standing-carrier exemption naming the carrier [class: IMPLEMENTATION_REQUIRED]
- [x] The take-over fence is untouched: given a claim that stays held past the cycle, expects the recheck to observe and re-survey only, with the branch-claim report-and-never-take-over behavior unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the corpus contract test file passes on the current bytes (the placement pins hold) and a grep for the anchor phrase "all-claims-held pick" in agents/skills/maintenance/template-authoring.md finds no match (the classification is absent today) [class: REPOSITORY_TEST]
- [x] Write the insertion per the span contract inside the duty paragraph's own text; run the em-dash gate and the budget gate on the touched file [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the corpus contract test file passes with the placement pins intact, the em-dash gate reports 0 on the touched file, the budget gate reports 0 ceiling breaches, and the anchor-phrase grep matches [class: REPOSITORY_TEST]
- [x] Commit: `feat: classify an all-claims-held pick as occupied in the continuation duty` [class: IMPLEMENTATION_REQUIRED]
