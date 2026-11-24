# Plan: Quota-pause self-resume arm

Backlog origin: docs/history/backlog/2026-11-23-quota-pause-self-resume-arm.md
Prompt entry (design input): docs/history/prompts/plan/2026-11-24-quota-pause-self-resume-arm.md
Driving force: automation
Surface: agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-23-quota-pause-self-resume.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-quota-pause-self-resume-arm-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (2c87107c2ddcf57f3ab0a213fa042908bba643e1)

## Terms

- in-session pause: a maintenance lane session stopping mid-mandate because it cannot immediately continue; a provider quota wall is the witnessed form.
- resume carrier: a one-shot scheduled task whose payload tells a fresh session to continue the parked lane.
- reload-and-re-derive preamble: the standard opening of a resume-carrier payload: reload the lane's skills and context, then re-derive the plan, claim, and loop state from disk before continuing.
- arming-actor clause: the duty sentence's rule naming who arms: the pausing session arms when its toolset holds the automation-create primitive; otherwise it parks.
- reduced toolset: a session whose automation toolset lacks the mutation primitives the arming needs (the rung's gate reads the listing primitive only; the witnessed automation-born shape holds the listing and the self-pause action).
- Reduced-toolset terminal (rung 4): the Child dispatch ladder's named rung (agents/skills/maintenance/zcode-dispatch-ladder.md), the decided action parked as an intent record with its payload copy as the sanctioned terminal; the rung keys the intent kind to the decision type (pending_rearm for a re-arm decision, pending_dispatch for a dispatch decision).
- pending_rearm: the state file's parked restore intent, written with its payload copy under the park-path pairing rule.
- pending_dispatch: the state file's parked dispatch intent (a decided dispatch action parked for a later capable turn), written with its payload copy under the park-path pairing rule's dispatch kind.
- ENABLED recognition-match verification: the recipe's match test (title plus prompt opening, the prompt containing the resolved repository root) run against the automation listing before an already-exists create refusal counts as success.
- stop-before-exhaustion arm: the execution blueprint's boundary-probe arm that parks the remaining mandate at a primary-binding used_percent at or above 95; its pending_dispatch park is the surface that run owns.
- d17 and quota-wall suites: the focused regression suites scripts/test_maintenance_d17_continuation_scenarios.py and scripts/test_quota_wall_doctrine.py, which pin the blueprint spans and the quota-wall continuation behavior.
- Reset-anchored successor: the occupied-lane chaining duty's 5h-wall arm (agents/skills/maintenance/zcode-scheduling-primitives.md), armed at the probe's reset_at_epoch plus the standing 10-minute arming margin.
- quota probe: scripts/quota_window_probe.py, whose report carries reset_at_epoch.
- mid-mandate stop: any stop a lane cannot immediately continue; broader than quota walls per the entry's scope decision.
- D-17 / D-18: the operator directives on continuation and dark exits (docs/maintenance/operator-directives.md); referenced, never edited.
- QUOTA-PAUSE RESUME-ARM DUTY: the duty paragraph this plan adds to the authoring blueprint (definition home) and defers into the execution blueprint.
- scoped dry-exit paragraph: the SCOPED DRY-EXIT REPORT DUTY paragraph the scoped-dry-exit plan prescribes for the execution blueprint; a sibling insertion at the same anchor.

## Why

A lane that pauses itself mid-run leaves no continuation, so the operator resumes it by hand; on 2026-11-23 four in-session lanes stopped at quota walls and the operator typed bare resume more than twenty times. The dispatch legs already pair parks with armed carriers; the session-facing blueprints never named self-resume, so in-session pause continuity stayed discretionary. The operator answered the routed question: arm a resume always.

## Gist & Examples

TLDR: in-session lane pauses arm their own resume carrier or record a sanctioned park, so a quota wall never strands the fleet's continuation, automation force.

Before: an authoring session stops at the wall and its report says "paused, review round 3 pending"; nothing is armed, and the lane waits until a human types resume. A reduced-toolset session that wants to arm cannot, and no park records the intent either.

After: the same session arms a one-shot resume carrier at the projected reset time whose payload opens with the reload-and-re-derive preamble, or, when its toolset cannot arm, parks the decided action under the ladder's Reduced-toolset terminal (rung 4) with its payload copy, the intent kind keyed to the decision; every pause pairs with a carrier or a recorded park.

Edge cases: an explicit current operator stop still wins and is preserved per D-17 and recorded per D-18 (the carve-out lives in the definition home); in the execution lane, a stop the boundary probe's stop-before-exhaustion arm already parked satisfies the recorded-park arm, so no second park and no second carrier is written for the same stop; the arming shape reuses the Reset-anchored successor bullet (reset_at_epoch plus the standing 10-minute arming margin, an already-exists refusal treated as success only after the ENABLED recognition-match verification); the duty is duty-text only and adds no automation primitive, schema field, or gate.

## Outcome

Every in-session pause of a maintenance lane leaves a durable continuation instead of a bare stop.

- A create-capable session arms its own one-shot resume carrier at the projected reset time.
- A reduced-toolset session records the sanctioned park, so the intent survives for a later primitive-capable actor.
- The requirement is stated once in the authoring blueprint as the definition paragraph inside the dispatched payload; the execution and unblock lanes follow it by reference, each deferring directly to the authoring blueprint's paragraph.

Gate delta: added two duty-sentence paragraphs (the QUOTA-PAUSE RESUME-ARM DUTY definition and its by-reference deferral), their chaining-guard exception enumerations in both blueprints' guard sentences, the unblock blueprint's by-reference deferral with its scoped-guard exception, the resume park's keying and discharge carve-outs across the survey arm and the closing-park duties, and the pending_dispatch writer-enumeration extension in agents/skills/maintenance/state-file.md with its child-rearm writer-class extension, the exit-hybrid address round's additions (the occupied-slot supersession discipline, the discharge guard set at the survey arm and the definition home, the Step 1 pending-dispatch reader's retain-and-honor token arm, the wall classifier sentence, the already-exists verification object, the rung-4 park-route deferral with its memory-index line, the stop-before-exhaustion exclusions in the authoring and unblock closing-park duties, and the d17 suite's quota_pause_resume_arm scenario row), and deviation-ledger entries (agents/skills/maintenance/templates-CHANGELOG.md) on blueprint stand-down shapes; machinery priced by the answered operator question docs/history/questions/2026-11-23-quota-pause-self-resume.md (admission witness: the origin row's 2026-11-23 window, four lanes stopped and about 26 bare resume inputs in one day; expected catch: every in-session quota pause or reduced-toolset mid-mandate stop; false-positive cost: one armed carrier that fires into a healthy tree and dry-exits, bounded and self-cleaning; review 2027-02-21). Removed: none (no existing gate, check, refusal, or field is deleted; the discretionary pause is missing duty text, not an existing mechanism). Task conditions that pause dispatch or later work: none.

Follow-up disposition: none. The reduced-toolset create-primitive gap itself is owned by the sibling loop-parent-indefinite-backbone plan (the standing backbone carrier and verify-first re-arm), which references this entry as its own landing; no follow-up plan work is anticipated, and the origin row is deleted by this landing's riders.

## Assumptions

- assume the definition home is a new paragraph in the authoring blueprint and the execution blueprint defers by reference; basis: the entry's Prompt paragraph and the landed scoped-dry-exit precedent.
- assume agents/skills/maintenance/SKILL.md and agents/skills/maintenance/decisions.md stay unedited; basis: the backbone plan's out-of-scope note names SKILL.md beyond its Task 1 bullet as this sibling entry's surface, the router already routes exits through D-18 by reference, and a grep over both files found no per-session pause arm (2026-11-24).
- assume the plan rebases as a union against the unexecuted loop-parent-indefinite-backbone plan, which edits the same blueprint files; basis: that plan's Follow-up disposition explicitly routes this entry as its own plan; this plan's insertions are separate paragraphs with unique anchor spans and never touch the backbone's prescribed spans.
- assume ordering against the scoped dry-exit paragraph in the execution blueprint is immaterial: both plans pin only their own span's presence and a before-FINAL-STEP position, never sibling order; basis: the scoped-dry-exit plan's Validation Commands (checked 2026-11-24).
- assume reduced-toolset arming routes through the ladder's Reduced-toolset terminal (rung 4) with the intent record keyed to the decided action's type: a resume-carrier arming is a dispatch decision and parks pending_dispatch; a parent re-arm decision parks pending_rearm; basis: the rung's decision-type keying and the sibling precedents (the Occupied-lane chaining bullet in decisions.md, the quota-policy Mid-run wall arm, the dispatch ladder's Cron-tool boundary reduced-toolset inheritance note); the design-input entry's pending_rearm wording described the origin row's parent-restoration witnesses, which are re-arm decisions and keep pending_rearm.
- assume the execution lane's boundary composition: a stop the boundary probe's stop-before-exhaustion arm already parked satisfies the duty's recorded-park arm; basis: the execution blueprint's boundary arm text (its pending_dispatch park with payload copy is the run-owned surface), verified 2026-11-24.
- assume the reset time source is the quota probe's reset_at_epoch plus the standing 10-minute arming margin with the recognition-match verification on an already-exists refusal; basis: the Reset-anchored successor bullet, agents/skills/maintenance/zcode-scheduling-primitives.md.
- assume no new state-file field and no schema change; basis: pending_dispatch and pending_rearm (both existing fields) with the park-path pairing rule cover the park.
- assume the reload-and-re-derive preamble is prescribed by this plan's duty text itself; basis: a grep over agents/skills/maintenance/ found no existing reload span (2026-11-24), and the question file and origin row use it as the operator-visible payload shape.

Decision points requiring a grill: none remain.

## Standing constraints

- Blueprint insertions are separate new paragraphs; the d17 fixture pins in template-authoring.md (the "FIRST ACTION" and "re-arm per the recipe" tokens) stay byte-present, and no pinned span moves between contracts.
- No new state-file field and no schema change; D-17, D-18, and the dispatch ladder are referenced, never restated or edited.
- Every edited file stays em-dash-free in its added lines; the public hygiene scan passes before landing.
- Skill-text byte budget: if an insertion trips a blocking budget breach, pay it with same-change deletions per the anti-growth rules, never by weakening the duty.
- Verbatim prescription: the Task 1 and Task 2 paragraphs insert exactly as quoted below; wording changes ride review folds, never execution improvisation.

## Evaluation Criteria

**Quality dimensions:**
- correctness: given an authoring session pausing at a quota wall with a create-capable toolset, the blueprint duty yields an armed one-shot resume carrier at reset_at_epoch plus the arming margin whose payload opens with the reload-and-re-derive preamble; given a reduced toolset, it yields the rung's keyed park (pending_dispatch for the resume-carrier arming decision) with payload copy and never emits a create attempt.
- consistency: all three blueprints carry the duty or its deferral; the execution blueprint defers the shape by reference; the D-18 arm and D-17 quota clauses are referenced, never restated.
- maintainability: no new state-file field; the d17 and quota-wall suites stay green, the d17 suite pinning the landed duty's operative spans (the quota_pause_resume_arm scenario row); the byte-budget gate stays at 0 blocking breaches.

**Done when:**
- both blueprint paragraphs exist exactly once at their prescribed positions with the pinned spans.
- the Validation Commands battery exits 0 as a whole on the landing.

**Ship when:**
- none; repository-internal change effective at the first in-session pause after landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-authoring.md` (Task 1)
- `agents/skills/maintenance/template-execution.md` (Task 2)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (review-only; must stay green; the exit-hybrid address round extends it with the quota_pause_resume_arm scenario row pinning the landed duty's operative spans, so deleting a duty span fails the suite)
- `scripts/test_quota_wall_doctrine.py` (review-only; must stay green, not edited by this plan)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/SKILL.md`; reason: runtime-agnostic router, routes exits through D-18 by reference, verified to carry no per-session pause arm (grep, 2026-11-24).
- `agents/skills/maintenance/decisions.md`; reason: the dispatch park-with-carrier leg keeps its own text; this plan defers to it, never edits it.
- `docs/maintenance/operator-directives.md`; reason: D-17/D-18 records are operator-owned and only referenced here.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; reason: the Reduced-toolset terminal (rung 4) is referenced as the park terminal, not edited.

## Validation Commands

Authoring-time record (2026-11-24, re-derived after the r1 folds): the pinned structural gates executed against current bytes, template-authoring.md and template-execution.md at 5c8ff23d2: the authoring count gate is RED today (grep -oF counts 0 occurrences) and flips GREEN at Task 1; the execution count gate is line-anchored (grep -c counts lines starting with the duty token, so the in-paragraph by-reference span never double-counts) and is RED today (0 matching lines) and flips GREEN at Task 2; the order gate is RED today (the deferral span is absent) and flips GREEN at Task 2; the four span gates are RED today and flip GREEN at Tasks 1 and 2; the DRY-EXIT guard is GREEN today (exactly 1 occurrence in the authoring blueprint) and must stay 1; the polarity sweep is GREEN today (zero pre-existing hits for the literal token loop-exit:quota-wall in either blueprint) and must stay GREEN. Em-dash baseline: both blueprints carry 0 em dashes at 5c8ff23d2, so the added-lines mode is valid. Battery shell syntax and pin audit ran at authoring and re-run after the r1 folds: each pinned span verified against the quoted paragraph bytes, the line-anchored gate simulated against the Task 2 paragraph (exactly 1 matching line), and no pinned span contains an apostrophe.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
test "$(grep -oF 'QUOTA-PAUSE RESUME-ARM DUTY' agents/skills/maintenance/template-authoring.md | wc -l | tr -d ' ')" -eq 1 || { echo 'authoring duty paragraph missing or duplicated'; exit 1; }
test "$(grep -c '^QUOTA-PAUSE RESUME-ARM DUTY' agents/skills/maintenance/template-execution.md)" -eq 1 || { echo 'execution deferral paragraph missing or duplicated'; exit 1; }
test "$(grep -n 'QUOTA-PAUSE RESUME-ARM DUTY' agents/skills/maintenance/template-execution.md | cut -d: -f1)" -lt "$(grep -n '^FINAL STEP, after the report:' agents/skills/maintenance/template-execution.md | cut -d: -f1)" || { echo 'deferral not placed before FINAL STEP'; exit 1; }
grep -qF 'reload-and-re-derive preamble' agents/skills/maintenance/template-authoring.md || { echo 'payload preamble missing in authoring blueprint'; exit 1; }
grep -qF 'Reduced-toolset terminal (rung 4)' agents/skills/maintenance/template-authoring.md || { echo 'reduced-toolset terminal missing in authoring blueprint'; exit 1; }
grep -qF 'reset_at_epoch plus the standing 10-minute arming margin' agents/skills/maintenance/template-authoring.md || { echo 'reset anchoring missing in authoring blueprint'; exit 1; }
grep -qF 'QUOTA-PAUSE RESUME-ARM DUTY paragraph (agents/skills/maintenance/template-authoring.md)' agents/skills/maintenance/template-execution.md || { echo 'missing by-reference deferral to the authoring blueprint'; exit 1; }
test "$(grep -oF 'DRY-EXIT SELF-SERVE DUTY' agents/skills/maintenance/template-authoring.md | wc -l | tr -d ' ')" -eq 1 || { echo 'authoring blueprint definition span drifted'; exit 1; }
if grep -qF 'loop-exit:quota-wall' agents/skills/maintenance/template-authoring.md agents/skills/maintenance/template-execution.md; then echo 'D-18 token restated in blueprint'; exit 1; fi
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

### Task 1: add the quota-pause resume-arm duty to the authoring blueprint

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-authoring.md`

Primary class anchors:
- `QUOTA-PAUSE RESUME-ARM DUTY` in `agents/skills/maintenance/template-authoring.md` *(new)*
- `DRY-EXIT SELF-SERVE DUTY` in `agents/skills/maintenance/template-authoring.md`

Insert the following paragraph verbatim as a new paragraph immediately after the paragraph beginning `DRY-EXIT SELF-SERVE DUTY`:

```
QUOTA-PAUSE RESUME-ARM DUTY (apply at every mid-mandate stop this session cannot immediately continue, a provider quota wall included, before standing down or exiting; an explicit current operator stop still wins and is preserved per D-17 and recorded per D-18, docs/maintenance/operator-directives.md): arm a one-shot resume carrier at the projected reset time, reading the reset time from the quota probe's reset_at_epoch plus the standing 10-minute arming margin (the Reset-anchored successor bullet's arming shape, agents/skills/maintenance/zcode-scheduling-primitives.md), with the carrier payload opening on the standard reload-and-re-derive preamble (reload the lane's skills and context, then re-derive the plan, claim, and loop state from disk before continuing) and carrying the repository's resolved root beside the preamble and the lane's identity (agents/skills/maintenance/zcode-scheduling-primitives.md, the Child classification markers bullet, by reference, plus this session's id), the carrier title naming the lane marker and this session's id beside them, or, when the arming create is refused (the automation-born cap included; an already-exists refusal is treated as success only after the ENABLED recognition-match verification that the existing record is this lane's own live resume carrier (its payload carrying the quota-pause-resume token and this lane's identity; the standing parent matching the recognition shape is not this verification; a payload not visible in full is verified only by a recognition title naming this lane's marker and this session's id (the arming shape above titles each resume carrier with both), the visible prompt portion containing the repository's resolved root and the quota-pause-resume token, and the recorded fire time at the projected reset minute; a record failing that containment is a failed verification, parking per the cited bullet)), take the dispatch ladder's park-with-payload route (the resume-carrier pairing), parking the decided action's pending_dispatch with its payload copy and recording the refusal reason beside it (the resume park's entry: kind and target keyed to the lane's paused decided work, payload_slug naming the parked blueprint, the park's note carrying the reason token quota-pause-resume; when pending_dispatch already holds a retained entry, this park supersedes it per the stop arm's displaced-park discipline (the supersession consumes the state-file entry, never the displaced park's on-disk payload copy; the superseding park's note names the displaced copy's path and target beside the displacement record in decision_reason; a consult-backed displaced park re-parks per the cited discipline, a tokened displaced park without a consult is discharged by its own paired carrier or re-derived from its on-disk copy at a later boundary, the copy never orphaned); its discharge is resume-shaped: the paired payload copy is delivered to the reload-and-re-derivation path so the parked lineage resumes in place, never a fresh dispatch into the still-held claim; the survey's park-discharge arm and every closing-park discharge honor the token under that arm's guard set (agents/skills/maintenance/survey-arms.md, the park-discharge duty: the discharge never fires into a standing wall, fires only at a probe-fresh boundary with no fresh activity in the parked lineage since the park and the park's target still valid on disk, never in the park's own session); the park pairs with the mandatory out-of-session launchd resume carrier per the dispatch ladder's Launchd resume carrier bullet, agents/skills/maintenance/zcode-dispatch-ladder.md, at the same reset-anchored minute when the reset source is usable); when the quota probe's output is unusable, read the reset from the wall refusal's displayed time as GMT+8 per the standing operator note, a past conversion never arming (the sibling mid-run wall arm's conversion sentence, agents/skills/maintenance/quota-policy.md), and when no reset source exists at all, take the same park-with-payload route directly (the park needs no reset time; the discharge fires at the first session boundary whose quota probe reads fresh, per the survey arm's guard set) with the absence reason recorded beside the park; the arming actor is this session when its toolset holds the automation-create primitive, and a reduced-toolset session takes the Child dispatch ladder's Reduced-toolset terminal (rung 4) in agents/skills/maintenance/zcode-dispatch-ladder.md as its sanctioned terminal, parking per the park-with-payload route defined above (a resume-carrier arming parks pending_dispatch with its payload copy; a parent re-arm decision parks pending_rearm) and appending the memory index's append-first one-line entry for its dispatch-kind park (naming the park, the refused create, and the discharge carrier or rule), so every pause pairs with either a carrier or a recorded park; a stop the boundary probe's stop-before-exhaustion arm already parked (its pending_dispatch park with its payload copy) satisfies this duty's recorded-park arm, so no second park and no second carrier is written for the same stop; the quota-policy mid-run wall arm (agents/skills/maintenance/quota-policy.md), the D-13 Quota-wall dispatch doctrine, and the Occupied-lane chaining 5h-wall arm (agents/skills/maintenance/decisions.md) keep the wall populations they own (the walling boundary's immediate arm, the in-flight execution child's wall), and this duty arms the mid-mandate lane pause those arms do not own, one arming answer per wall (the classifier: a mid-mandate lane pause is any quota-wall stop that is not at a maintenance-owned dispatch boundary and not an in-flight child's own wall; a wall at either boundary belongs to the arm that owns it); this duty carries the D-18 quota-wall exit arm for in-session lanes and references it without restating it (the D-17 preserved quota clauses stand unchanged, docs/maintenance/operator-directives.md).
```

- [x] Insert the quoted paragraph verbatim at the prescribed position: given the authoring blueprint at the task start, expects the paragraph present exactly once directly after the DRY-EXIT SELF-SERVE DUTY paragraph with the reference spans naming the scheduling-primitives bullet and the ladder rung [class: IMPLEMENTATION_REQUIRED] (receipt: cmp byte-identical to plan quote, 1611 bytes; count gate=1; inserted at line 24 directly after DRY-EXIT at line 22 inside the fenced block; re-verified after the Phase 3 fold: cmp byte-identical to the folded plan quote, 1922 bytes; re-verified after the Phase 3 r2 fold: cmp byte-identical to the folded plan quote, 2813 bytes; re-verified after the Phase 3 r3 fold: cmp byte-identical to the folded plan quote, 3177 bytes; re-verified after the Phase 3 final-pass fold: cmp byte-identical to the folded plan quote, 3986 bytes; re-verified after the Phase 3 exit-hybrid address fold (10 findings: occupied-slot discipline, discharge guard set, Step 1 reader token arm, wall classifier, already-exists verification object, rung-4 park-route deferral with memory-index line, stop-before-exhaustion closing exclusions, compact-copy mirrors): cmp byte-identical to the folded plan quote, 4985 bytes; re-verified after the exit2 address fold (2 blocking: discharge-guard liveness reworked to an activity probe with a validity conjunct and a no-carrier trigger, the unpinned exit-hybrid spans pinned in the d17 row; related in-run: supersession faithfulness, tokened-entry clearing, rung-4 re-point, already-exists visibility branch, deferral restatement deletions, guard-set citation collapse, state-file unreachable clause deletion, changelog compression, mirror sync): cmp byte-identical to the folded plan quote, 5599 bytes; re-verified after the exit3 fold (verification-containment rework, Task 2 quote structural sync, compact-mirror deletion from the authoring payload): cmp byte-identical to the folded plan quote, 6122 bytes; re-verified after the exit4 address fold (1 blocking: the discharge arm's children[] liveness conjunct bound by the park's decided_at; related in-run: mirror-orphaned record claims deleted, dangling occupied-lane retry-arm binding deleted, Outcome bullet reworded, citation slips fixed): cmp byte-identical to the folded plan quote, 5962 bytes; re-verified after the exit5 address fold (1 blocking: the state-file writer-enumeration extension pinned by a dedicated child-rearm writer-class site with the Gate delta's home name reconciled; related in-run: the pairing citation renamed to the ladder's actual bullet, the offset-bearing qualifier mirrored onto the state-file instant reads, the closing-park guard-set glosses shrunk to their citation): cmp byte-identical to the folded plan quote, 5970 bytes)
- [x] Safety witness: given a reduced-toolset session pausing at a quota wall, expects the duty text to route the session to the Reduced-toolset terminal park with the intent record keyed to the decided action's type (pending_dispatch for the resume-carrier dispatch decision) and to name no create emission for that session [class: IMPLEMENTATION_REQUIRED] (receipt: rung 4 keying verified on disk at agents/skills/maintenance/zcode-dispatch-ladder.md:30; inter-review workers contract-docs + correctness-completeness both clean)
- [x] Safety witness: given the d17 fixture pins in the same file, expects the "FIRST ACTION" and "re-arm per the recipe" tokens byte-present after the insertion [class: REPOSITORY_TEST] (receipt: pins byte-present, occurrence counts unchanged vs HEAD; d17 suite 13 passed + 15 subtests)
- [x] Run the Task 1 grep gates from Validation Commands against the edited file; expect the authoring count gate and the three span gates GREEN and the polarity sweep GREEN [class: REPOSITORY_TEST] (receipt: count=1, three span gates present, DRY-EXIT guard=1, polarity sweep no hits; parent re-run + both review workers re-ran)
- [x] Run the em-dash added-lines gate and the byte-budget gate; expect exit 0 on both [class: REPOSITORY_TEST] (receipt: check-no-em-dash.sh added-lines --base main exit 0; skill_text_budget.py --check OUTCOME: pass, 0 blocking breaches)
- [x] Commit: `plans: add quota-pause resume-arm duty to the authoring blueprint` (receipt: Step 1.4 light boundary commit of this task's paths; sha recorded in the manifest task_boundary row)

### Task 2: defer the duty into the execution blueprint and run the battery

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-execution.md`

Primary class anchors:
- `QUOTA-PAUSE RESUME-ARM DUTY` in `agents/skills/maintenance/template-execution.md` *(new)*
- `FINAL STEP, after the report:` in `agents/skills/maintenance/template-execution.md`

Insert the following paragraph verbatim as a new paragraph immediately before the paragraph beginning `FINAL STEP, after the report:`:

```
QUOTA-PAUSE RESUME-ARM DUTY: this lane's pause resume-arm duty is the authoring blueprint's QUOTA-PAUSE RESUME-ARM DUTY paragraph (agents/skills/maintenance/template-authoring.md), the definition's one home, applied by reference with nothing restated beyond the lane mapping stated here; the lane mapping: the arming actor and the reduced-toolset terminal follow that paragraph exactly.
```

- [x] Insert the quoted paragraph verbatim at the prescribed position: given the execution blueprint at the task start, expects the paragraph present exactly once before the FINAL STEP paragraph with the reference span naming the authoring blueprint's paragraph [class: IMPLEMENTATION_REQUIRED] (receipt: cmp byte-identical to plan quote, 622 bytes; re-verified after the exit2+exit3 folds: cmp byte-identical to the landed deferral, 386 bytes); count gate=1; inserted at line 156 directly before FINAL STEP at line 158 inside the fenced block; parent re-verified)
- [x] Polarity witness: given the inserted deferral, expects no restatement of the arming shape beyond the lane mapping and no literal D-18 exit token in either blueprint (the polarity sweep stays green) [class: REPOSITORY_TEST] (receipt: no loop-exit:quota-wall hits in either blueprint, parent + both inter-review workers re-ran; no arming-shape restatement beyond the lane mapping verified semantically by the correctness worker)
- [x] Structural gates: given the edited blueprint, expects the Validation Commands block's count, order, and reference-span gates each passing individually, and the authoring-home definition span still exactly once [class: REPOSITORY_TEST] (receipt: count=1, order gate 156<158, reference span present, authoring-home definition span exactly once; parent + both workers re-ran)
- [x] Suite battery: given the branch delta, expects the d17 continuation scenarios suite and the quota-wall doctrine suite green [class: REPOSITORY_TEST] (receipt: d17 continuation scenarios 14 passed + 16 subtests after the exit-hybrid address round's quota_pause_resume_arm scenario row; quota-wall doctrine 27 passed, correctness worker fresh runs on the working tree; the exit-hybrid address round re-runs both suites fresh; Phase 2 battery re-runs fresh)
- [x] Text-policy battery: given the branch delta, expects the em-dash added-lines scan against main, the public-hygiene scan, and the byte-budget gate all clean [class: REPOSITORY_TEST] (receipt: check-no-em-dash.sh added-lines --base main exit 0; scan-public-hygiene.sh PASS; skill_text_budget.py --check OUTCOME: pass, 0 blocking breaches, all three contract-docs worker fresh runs; Phase 2 battery re-runs fresh)
- [x] Commit: `plans: defer the quota-pause resume-arm duty into the execution blueprint` (receipt: Step 1.4 light boundary commit of this task's paths; sha recorded in the manifest task_boundary row)

## Documentation Impact Assessment

No docs/ surface changes: the operative homes are the blueprint, state-file, and ledger surfaces this plan edits; docs/maintenance/development_lessons.md is not a routed home for design content and docs/history/ is append-only peer record space. README.md catalogs skills, not duty text.

## Disposition of question file

- Question file: docs/history/questions/2026-11-23-quota-pause-self-resume.md (this plan removed from its `for:` list in this archive commit; the list's other entry names the origin backlog row, which the authoring run already deleted when it filed this plan, so the entry stays as recorded and the file remains the answer's witness)
- Resolution: executed as recommended (option 1, arm a resume always); the operator's answer, verbatim: "Arm a resume always"
- Deciding evidence: the plan's execution ran end to end on branch exec/quota-pause-self-resume-arm-t1 (Phase 3 exit head 86c09740c; exit coverage exit4-exit7 closed blocking-clean, records under .ai-playbook/reviews/); the record-only and no-change options were priced in the question file and declined by the answer.
