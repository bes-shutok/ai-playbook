# Plan: scoped dry-exit adjacent-queue depth report

Prompt entry: docs/history/prompts/plan/2026-11-24-scoped-dry-exit-adjacent-queue-report.md

Backlog origin: docs/history/backlog/2026-11-24-scoped-dry-exit-adjacent-queues-unreported.md
Driving force: automation
Surface: agents/skills/maintenance/template-execution.md, agents/skills/maintenance/template-authoring.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-scoped-dry-exit-adjacent-queue-report.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-scoped-dry-exit-adjacent-queue-report-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (164a39ff79ee2404cfc0923e675a6fb56903f534)

## Terms

- scoped-lane dry exit: a session standing down because its own payload-scoped candidate set is exhausted (its dispatch source dry, covered, or gone), not because the repository is out of work.
- prompt directories: `docs/history/prompts/plan/` and `docs/history/prompts/exec/`, the two dispatch queues the loop reads.
- dispatchable depth: the count of entries in a prompt directory available to pick (not declined, not covered by an open plan or a live claim).
- stand-down report: the final report a session writes before ending on a stop or exit.
- duty sentence: a binding must-do instruction in skill text; the repository counts it as machinery.
- dry boundary: the point where a session has exhausted its scoped candidate set and is about to stand down or exit.
- DRY-EXIT SELF-SERVE DUTY: the authoring blueprint's paragraph (agents/skills/maintenance/template-authoring.md) that owns the dry-boundary report shape, including the adjacent prompt-directory depths.
- SCOPED DRY-EXIT REPORT DUTY: the execution blueprint's paragraph (agents/skills/maintenance/template-execution.md) this plan adds; it reports the depths at the dry boundary and defers the report shape by reference.
- authoring blueprint: agents/skills/maintenance/template-authoring.md, the authoring child payload template.
- execution blueprint: agents/skills/maintenance/template-execution.md, the execution child payload template.
- arming actor: whoever composes the next fleet or carrier ask from a session's stand-down report.
- loop-exit:queue-empty: the loop's exit token for a stop caused by an empty eligible queue.

## Why

A scoped-lane dry exit stands down naming only its own candidate set, so neither the report's reader nor the arming actor sees the adjacent prompt directory's dispatchable depth; on 2026-11-24 two execution sessions stood down with the candidate set empty while 2 plan and 7 exec entries sat dispatchable and quota was abundant. The only machinery that reads both directories, the scheduler turn's mode binding plus starvation switch, runs exclusively in scheduler turns, and with the parent carrier dark no member of a child-only fleet owns the cross-lane read. The authoring blueprint's dry-boundary duty already names both depths; the execution blueprint's stand-down shape does not, and both witnessed blind exits ended there.

## Gist & Examples

TLDR: scoped-lane dry-exit stand-downs name the adjacent prompt directories' dispatchable depths, so the arming actor can lane the next fleet from both queues; automation force.

Before: a refilled prompt queue idles while an execution session reports only its own empty scoped candidate set; the fleet repeats the wrong lane mix until a human reads the directories by hand (witnessed twice on 2026-11-24).

After: the same stand-down report reads "scoped candidate set empty; adjacent queues: plan 2, exec 7 entries" (depth counts from one directory listing per dry exit), and the arming actor re-lanes without a manual read.

Edge cases: a reduced-toolset session still reports (one directory listing needs no automation primitive); a raced-pick stand-down is not a dry exit and the duty does not apply to it; an explicit current operator stop or a low 5h reading at the dry boundary still wins, carrying the depth report in the stand-down report.

## Outcome

A scoped-lane dry exit in the execution blueprint ends with a stand-down report that names the adjacent prompt directories' dispatchable depths.

- The arming actor sees ready work in the other queue without a manual directory read, so a refilled queue no longer idles abundant allowance for hours.
- The report shape stays defined once: the execution blueprint defers by reference to the authoring blueprint's DRY-EXIT SELF-SERVE DUTY paragraph and never restates it beyond the lane mapping.
- The duty is report-only: the execution lane gains no investigate conversion and no in-session authoring.

Gate delta: added one duty-sentence paragraph (SCOPED DRY-EXIT REPORT DUTY) on the execution blueprint's stand-down shape; machinery priced by the answered operator question docs/history/questions/2026-11-24-scoped-dry-exit-adjacent-queue-report.md (admission witness: the origin row's two blind stand-downs on 2026-11-24; expected catch: every scoped-lane dry exit; false-positive cost: one directory listing per dry exit; review 2027-02-21). Removed: none (no existing gate, check, refusal, or field is deleted; the blindness removed is missing report content, not an existing mechanism). Task conditions that pause dispatch or later work: none.

Follow-up disposition: none. The origin row's fleet-ask-wording arm is outside repo text by the question file's pricing, and its scheduler-turn-conversion arm is existing scheduler-turn machinery, so no follow-up plan work is anticipated; the origin row stays in place covered by this plan until execution closeout deletes it.

## Assumptions

- assume the report-shape definition owner is the authoring blueprint's DRY-EXIT SELF-SERVE DUTY paragraph; basis: present in agents/skills/maintenance/template-authoring.md (landed 2026-11-24, 3ab389f55) naming both prompt directories; the entry's design content directs deferral by reference so neither home restates the other.
- assume report-only scope for the execution lane (no investigate conversion, no in-session authoring); basis: the operator's answered question selected option 1, "Report duty (duty sentence) is fine", over the priced alternatives (docs/history/questions/2026-11-24-scoped-dry-exit-adjacent-queue-report.md, answered 2026-11-24).
- assume agents/skills/maintenance/SKILL.md needs no edit and the entry's named surface narrows to the two blueprint files; basis: grep over SKILL.md for candidate-set and stand-down-report shapes returns nothing (checked 2026-11-24); the scheduler turn's queue-depth token already lists both prompt directories.
- assume template-execution.md is the only edited file; basis: both witnessed blind stand-downs (03:00Z and 05:15Z on 2026-11-24) were execution-blueprint sessions, and the authoring blueprint already carries the duty (disk-verified 2026-11-24).
- Decision points requiring a grill: duty home: by-reference deferral to the authoring blueprint's paragraph (selected) over a shared paragraph in duties-core.md (a third file of churn) or a duplicated paragraph (restates the definition); receipt: maintenance-selected arm simpler-design comparison, 2026-11-24, affects Task 1; scope: report-only over full self-serve mirroring; receipt: operator answer selects option 1, 2026-11-24, affects Task 1 and Gate delta; placement: own paragraph immediately before the FINAL STEP paragraph over extending the external-gate stand-down duty (a different refusal class, gate-unsatisfied rather than a dry exit); receipt: maintenance-selected arm, 2026-11-24, affects Task 1.

## Standing constraints

- Skill-text byte budget: the insertion grows the blueprint by roughly 0.9 KB; if the byte-budget gate reports a blocking breach, pay it with same-change deletions per the anti-growth rules, never by weakening the duty.
- Verbatim prescription: Task 1 inserts the paragraph text exactly as quoted below; wording changes ride review folds, never execution improvisation.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the duty fires at the dry boundary in the execution blueprint and names both prompt directories with the execution lane's mapping (adjacent `docs/history/prompts/plan/`, scoped `docs/history/prompts/exec/`).
- minimal growth: one paragraph deferring by reference; the byte-budget gate stays at 0 blocking breaches after the edit.
- non-duplication: the depth-report shape stays defined once (authoring blueprint); the execution blueprint gains no census or investigate-conversion prose.
- suite compatibility: the pins suites reading the edited blueprint stay green.

**Done when:**
- agents/skills/maintenance/template-execution.md carries the SCOPED DRY-EXIT REPORT DUTY paragraph exactly once, placed before the FINAL STEP paragraph.
- The paragraph defers the report shape to the authoring blueprint's DRY-EXIT SELF-SERVE DUTY paragraph by the pinned reference span.
- The Validation Commands battery exits 0 as a whole on the landing.

**Ship when:**
- none; repository-internal change effective at the first scoped dry exit after landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-execution.md` (Task 1)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (review-only; must stay green, not edited by this plan)
- `scripts/test_execute_plan_referral_contract.py` (review-only; must stay green, not edited by this plan)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront. A doc-closure task should include search/grep for stale references, not only pre-listed paths.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`; the definition owner, referenced not edited; content findings route to its own machinery.
- `agents/skills/maintenance/SKILL.md`; verified to carry no scoped-lane stand-down report shape (grep, 2026-11-24); the scheduler turn already reads both prompt directories.
- `docs/history/backlog/2026-11-23-quota-pause-self-resume-arm.md`; the lane-conversion residual is owned by its own answered entry and live plan branch.

## Validation Commands

Authoring-time record (2026-11-24): the pinned structural gates executed against current bytes, template-execution.md at 6c7e19c56: the count gate is RED today (SCOPED DRY-EXIT REPORT DUTY occurs 0 times) and flips GREEN at Task 1; the order gate is RED today (the duty span is absent) and flips GREEN at Task 1; the reference-span gate is RED today in the execution blueprint (DRY-EXIT occurs 0 times) and GREEN in the authoring blueprint (occurs exactly once; regression guard checked against current bytes); the polarity sweep is GREEN today (zero pre-existing hits for investigate Stage, full-corpus, Author in-session in the execution blueprint) and must stay GREEN. Em-dash baseline: template-execution.md carries 0 em dashes at 6c7e19c56, so both added-lines and file modes are valid; the battery pins added-lines against main. Battery shell syntax and pin audit (rule 22) ran at authoring: bash -n clean, each pinned span verified unique in its target.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
test "$(grep -oF 'SCOPED DRY-EXIT REPORT DUTY' agents/skills/maintenance/template-execution.md | wc -l | tr -d ' ')" -eq 1 || { echo 'duty paragraph missing or duplicated'; exit 1; }
test "$(grep -n 'SCOPED DRY-EXIT REPORT DUTY' agents/skills/maintenance/template-execution.md | cut -d: -f1)" -lt "$(grep -n '^FINAL STEP, after the report:' agents/skills/maintenance/template-execution.md | cut -d: -f1)" || { echo 'duty paragraph not placed before FINAL STEP'; exit 1; }
grep -qF 'DRY-EXIT SELF-SERVE DUTY paragraph (agents/skills/maintenance/template-authoring.md)' agents/skills/maintenance/template-execution.md || { echo 'missing by-reference deferral to the authoring blueprint'; exit 1; }
test "$(grep -oF 'DRY-EXIT SELF-SERVE DUTY' agents/skills/maintenance/template-authoring.md | wc -l | tr -d ' ')" -eq 1 || { echo 'authoring blueprint definition span drifted'; exit 1; }
if grep -qiE 'investigate Stage|full-corpus|Author in-session' agents/skills/maintenance/template-execution.md; then echo 'self-serve conversion leg leaked into the execution blueprint'; exit 1; fi
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py scripts/test_execute_plan_referral_contract.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
```

### Task 1: add the scoped dry-exit report duty to the execution blueprint

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-execution.md`

Primary class anchors:
- `SCOPED DRY-EXIT REPORT DUTY` in `agents/skills/maintenance/template-execution.md`
- `DRY-EXIT SELF-SERVE DUTY` in `agents/skills/maintenance/template-authoring.md`

Insert the following paragraph verbatim as a new paragraph immediately before the paragraph beginning `FINAL STEP, after the report:`:

```
SCOPED DRY-EXIT REPORT DUTY (apply at the dry boundary, when this session's own scoped candidate set is exhausted (its dispatch source dry, covered, or gone) even when other queues hold work, before any dry stand-down or `loop-exit:queue-empty` exit): the stand-down report names the source-queue depth and the adjacent prompt-directory depths, each depth a count of entries still available to pick (not declined, not covered by an open plan or a live claim), for this lane `docs/history/prompts/plan/` beside the scoped `docs/history/prompts/exec/`; the report shape defers by reference to the authoring blueprint's DRY-EXIT SELF-SERVE DUTY paragraph (agents/skills/maintenance/template-authoring.md), the definition's one home, which this duty never restates beyond the lane mapping stated here; this duty is report-only: it adds no investigate conversion and no in-session authoring to the execution lane, and an explicit current operator stop or a low 5h reading at the dry boundary still wins with the depth report in the stand-down report.
```

- [x] Insert the quoted paragraph verbatim at the prescribed position: given the execution blueprint at the task start, expects the paragraph present exactly once before the FINAL STEP paragraph with the reference span naming the authoring blueprint's paragraph [class: IMPLEMENTATION_REQUIRED]
- [x] Polarity witness: given the inserted paragraph, expects no census or investigate-conversion prose in the execution blueprint (the polarity sweep stays green) and the execution lane's mapping stated as adjacent plan, scoped exec [class: REPOSITORY_TEST]
- [x] Structural gates: given the edited blueprint, expects the Validation Commands block's first five gates each passing individually (count 1, order before FINAL STEP, reference span present, authoring-home definition span still exactly once, polarity sweep clean) [class: REPOSITORY_TEST]
- [x] Suite and budget battery: given the edited blueprint, expects scripts/test_maintenance_d17_continuation_scenarios.py and scripts/test_execute_plan_referral_contract.py green and the byte-budget gate at 0 blocking breaches in the same task [class: REPOSITORY_TEST]
- [x] Text-policy battery: given the branch delta, expects the em-dash added-lines scan against main and the public-hygiene scan both clean [class: REPOSITORY_TEST]
- [x] Commit: `plans: add scoped dry-exit adjacent-queue depth report duty to the execution blueprint`

## Disposition of question file

- Question file: docs/history/questions/2026-11-24-scoped-dry-exit-adjacent-queue-report.md (this plan removed from its `for:` list in this archive commit; the list's remaining entry names the origin backlog row, which this same archive commit deletes, so the entry stays as recorded and the file remains the operator answer's witness)
- Resolution: operator (answered 2026-11-24); the operator's answer, verbatim: "for the question you posed 'Report duty (duty sentence)' is fine" (option 1, the duty-sentence route over the priced alternatives)
- Deciding evidence: the plan's execution ran end to end on branch exec/scoped-dry-exit-adjacent-queue-report-t1 (Phase 3 exit head 164a39ff7; r1 3 workers 0 blocking with one docs-record fold, r2 coverage 3 workers 0 findings, records under .ai-playbook/reviews/); the record-only and no-change options were priced in the question file and declined by the answer.
