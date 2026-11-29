# Plan: reset wake one-time fallback (verify, reuse, then one verified wake)

Backlog origin: docs/history/backlog/2026-11-28-maintenance-primary-reset-handoff-gap.md
Driving force: automation + reliability
Surface: agents/skills/maintenance/scheduling.md, agents/skills/maintenance/codex.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-maintenance-reset-wake-fallback.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-reset-wake-one-time-fallback-r*.md (the highest rN is authoritative, including any residual-findings list; `<slug>` is the plan file name without its date prefix, in lowercase).
Execution budget: 1h total, largest task 0.5h
Executed: yes (46b8c8016 pre-squash tip)

## Terms

- primary quota: the runtime's five-hour usage allowance and its reported reset time (the answered question's term).
- near-reset fit deferral: the allowance permits work, but no eligible safe unit fits before the reset; a classification distinct from a primary pause, secondary-only quota, fleet holds, and genuine queue exhaustion.
- verified scheduler: a scheduler creation surface whose create response is read back and shows an enabled record whose fire time covers the first post-reset slot (the automation primitive verification duties' read-back shape); a surface without a timed create (an immediate-delivery queue command) is not a verified scheduler.
- verified wall: a stop at a five-hour wall whose record names a reset timestamp (the mid-run wall arm's admission class) or a near-reset fit deferral whose record preserves the lane, target when selected, and checkpoint.
- one-time wake fallback: the small fallback the answered question authorizes: a single one-time scheduled handoff, armed only when no verified scheduler covers the first post-reset slot and the runtime holds a verified timed-create surface; it fires once, and its fired session re-probes the runtime's own primary quota and rechecks target, claims, user stops, and both authorized queues through the ordinary guard path before resuming anything.
- one-wake state: the fallback's intent and fired-or-not reading living in existing park records only: the retained lane and target in `pending_dispatch` (the existing single-valued park object), the checkpoint preserved using the existing records it already lives in (the schema-neutral reading; the field's schema carries no checkpoint member and the plan's no-new-schema-key fence holds), the classification beside it in the existing note surfaces; no new state field, no new schema key.
- uncovered reset: a reset boundary no verified scheduler covers and no verified timed-create surface exists to arm the fallback for; the retain-and-report leg's object.

## Why

Before: 2026-11-28 18:41Z: the Codex maintenance run deferred with 13 minutes left before its reported 18:54:21Z reset (the probe still said continue; no comparable authoring job fit), left both park fields empty, and cited the recurring 20:15Z fire; the operator had to reissue resume by hand while the window idled 80 minutes past the reset. The decision text and the adapter disagree about who wakes a stopped run: the shared Step 5 still titles a Codex reset wake, commit e7abdec40 deleted the timed-delivery owner and changed the adapter to park until the next scheduled turn, and the reset-anchored successor arm can only fire where the runtime can create a verified carrier.

After: the same deferral classifies as a near-reset fit, preserves the lane, target, and checkpoint using the existing park records, verifies whether an armed carrier already covers the first post-reset slot (reusing it only after the timing and payload verify), and where the runtime holds a verified timed-create surface, arms the one-time wake fallback inside the answer's bounds; where none exists (the Codex adapter's standing verdict today), the session retains the intent and reports the exact unsupported or refused operation, so the uncovered reset is a named report instead of a silent idle. An armed carrier is never double-armed, and the stale claim fence, the 7-day bar, and the never-take-over rule stay unchanged.

Edge cases: an armed carrier already covering the first post-reset slot is reused, never duplicated; the fallback fires once and its fired session's ordinary guards may still stop the run (an empty queue, a hold, an explicit stop); a primary pause, a secondary-only report, a fleet hold, and genuine queue exhaustion keep their existing dispositions and never route through the fallback; a runtime whose create exists but is refused reports the refusal verbatim and retains the intent.

## Gist & Examples

At a verified wall or a near-reset fit deferral, the session verifies the existing schedulers first, reuses a covering carrier only after verifying its timing and payload, arms the one-time wake fallback only when no covering carrier exists and a verified timed-create surface exists, and otherwise retains the intent in the existing park records and reports the exact unsupported operation.

- Example (reuse): a ZCode walling session's listing shows the recurring backbone's next fire 9 minutes after the reset: the session records the reuse (the carrier verified by timing and payload) and arms nothing new.
- Example (fallback): a runtime with a verified timed-create and no covering carrier arms one one-shot wake at the first post-reset slot; its fired session re-probes quota and rechecks the guards before resuming.
- Example (uncovered): the Codex adapter holds no timed-create surface today: the deferral preserves lane and target in `pending_dispatch`, reports the uncovered reset naming the absent operation (a timed arm), and the next scheduled turn's ordinary read of the park record resumes the work.

## Outcome

A healthy run that stops near the reset no longer idles silently until a much later routine turn: the post-reset coverage duty verifies, reuses, arms one fallback where supported, and otherwise reports exactly what is unsupported with the work retained, so the operator's continuous-work direction engages without restoring the deleted wake subsystem.

## Gate delta

Gate delta: one post-reset coverage duty in the shared Step 5 (the verify-reuse-fallback-report shape with its classification vocabulary) plus its adapter verdict in codex.md, declared machinery growth priced by the answered operator question docs/history/questions/answered/2026-11-28-maintenance-reset-wake-fallback.md (the operator's 2026-11-29 live answer, Option 1, verbatim "Existing scheduler + one-time wake fallback (Recommended)", which releases the root-cause ask condition A1 the origin row's cause pass raised) and the origin row docs/history/backlog/2026-11-28-maintenance-primary-reset-handoff-gap.md's witnessed 18:41Z idle; admission fields: expected catch frequency every uncovered post-reset wall (recurring nightly under the one-shot fleet), false-positive cost one redundant verified wake refused by the double-arm guard, sunset and review 2027-02-28 aligned with the conservation landing's review date (docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md); no new refusal class, hard gate, fence, protocol layer, or schema field (the one-wake state lives in existing park records); no removal (the stale Step 5 bullet's body is rewritten to the machinery it now names, the park behavior it describes is kept and re-homed under the shared duty); no dispatch-pausing condition beyond the retained park the duty already writes; blocking review-layer steps: none added beyond the standard review rounds.

## Assumptions

- assume the answered question's Option 1 is the approved direction and its bounds (one verified wake, existing park records, ordinary guard rechecks) bind the fallback's shape; basis: the answered file's Option 1 text, What I tried section (the A1 release), and Words used section, read 2026-11-29.
- The origin row's three acceptance criteria are carried verbatim into the amended spans' requirements (preserve-and-verify, the near-reset classification distinctness, verify-before-reuse and never double-arm); the stale-claim fence, the 7-day bar, and the never-take-over rule are unchanged by this plan.
- Shared-seam adjudication (required disposition): the ZCode-side machinery this duty composes with lives in quota-policy.md's mid-run wall arm and zcode-scheduling-primitives.md's Reset-anchored successor; both are referenced, never restated, and this plan's Files spans (scheduling.md, codex.md) are disjoint from theirs. The claimed draft branch plan/maintenance-work-conservation-indefinite-lanes (fe88de070, unlanded) declares Task 3 on quota-policy.md (the wall handover verification), also disjoint from this plan's files; a same-instant wall on a verified-surface runtime arms the existing successor and never reaches this duty's fallback leg. The conservation plans landed 2026-11-29 (0ef01e5ac plan doc, 71e6ce2cd plan doc, both Executed: no) declare template-authoring.md and the zcode dispatch surfaces, disjoint from this plan's files.
- The verified-scheduler definition reuses the automation primitive verification duties' read-back shape by reference (an armed record is verified by listing read-back, never by create-time optimism); the plan defines no new verification machinery.
- The stale Step 5 bullet's operative content (not a maintenance child, no `children[]` slot, the pending_dispatch preservation, resume through the normal selection and guard path) is kept inside the rewritten bullet; only the wake title and the arms-only-for-a-verified-pause reading are superseded.

## Standing constraints

- The skill-text budget gate stays green at execution: the scheduling.md rewrite stays within its 3,188-byte remaining headroom (13,135 of cap 16,323 at authoring time) and the codex.md addition stays within its 8,192-byte remaining headroom (3,237 of cap 11,429 at authoring time); the scheduling.md bullet rewrite is priced by the same edit's removal of the superseded wake title and arms-only reading.
- No em or en dashes anywhere in the changed files; the public hygiene scan stays green.
- No test suite reads either target file (verified by grep over scripts/test_*.py at authoring time); the repository required inventory is the regression net and runs at landing.

## Evaluation Criteria

- correctness: the amended spans say exactly the classification vocabulary, the verify-reuse step, the fallback arm's bounds, and the retain-and-report leg; the acceptance criteria's three bullets are each observable in the amended text; the stale wake title is gone and the superseded arms-only reading is re-homed.
- conservation: the diff stays within the skill-text budget caps; no existing duty text outside the amended bullet and section is deleted or rewrapped.
- compatibility: a ZCode walling session's existing successor arming is untouched (the duty references it); a Codex park keeps its not-a-child, no-slot shape; no existing guard, fence, or bar is weakened.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/scheduling.md` (Task 1)
- `agents/skills/maintenance/codex.md` (Task 2)

**Tests:**
- none: prose-only amendments; no suite reads either file (verified at authoring time); the repository required inventory is the regression net at landing.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it completes an amended span, fixes a contradiction the rewrite introduced in the same file, or updates a cross-reference the amended text names. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/operator-directives.md` (D-18); referenced, never edited.
- `agents/skills/maintenance/quota-policy.md` and `zcode-scheduling-primitives.md`; the ZCode-side machinery is referenced, never restated or edited.
- `agents/skills/maintenance/decisions.md`; referenced, never edited.
- `.ai-playbook/scheduler-state.json` schema; no field changes (the one-wake state lives in existing park records).

## Validation Commands

Pinned-command outcomes recorded at authoring time (2026-11-29, worktree plan/reset-wake-one-time-fallback at main tip 71e6ce2cd): em-dash touched-mode pass, hygiene scan pass, budget gate pass with 0 ceiling breaches, pre-round readiness pass, all four presence greps fire (one-time wake fallback, verified scheduler, near-reset fit, uncovered reset are each absent from both target files today, the RED-today proof for the GREEN flip).

```bash
REPO="$(git rev-parse --show-toplevel)"
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched )
( cd "$REPO" && bash scripts/scan-public-hygiene.sh )
( cd "$REPO" && python3 scripts/skill_text_budget.py --check )
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-29-reset-wake-one-time-fallback.md )
( cd "$REPO" && grep -q "one-time wake fallback" agents/skills/maintenance/scheduling.md || { echo "one-time wake fallback absent from the shared Step 5"; exit 1; } )
( cd "$REPO" && grep -q "near-reset fit" agents/skills/maintenance/scheduling.md || { echo "near-reset fit classification absent from the shared Step 5"; exit 1; } )
( cd "$REPO" && grep -q "verified scheduler" agents/skills/maintenance/codex.md || { echo "verified scheduler verdict absent from the codex adapter"; exit 1; } )
( cd "$REPO" && grep -q "uncovered reset" agents/skills/maintenance/codex.md || { echo "uncovered reset report leg absent from the codex adapter"; exit 1; } )
( cd "$REPO" && ! grep -q "Codex primary-quota reset wake" agents/skills/maintenance/scheduling.md || { echo "stale wake title still present in the shared Step 5"; exit 1; } )
```

### Task 1: the shared Step 5 post-reset coverage duty

Context surface: the plan's Terms, this task, `## Standing constraints`, the answered question docs/history/questions/answered/2026-11-28-maintenance-reset-wake-fallback.md (read-only), and the origin row docs/history/backlog/2026-11-28-maintenance-primary-reset-handoff-gap.md (the acceptance criteria, read-only).

Files:
- `agents/skills/maintenance/scheduling.md`

Primary class anchors: none (prose-only amendment to skill text; no production behavior).

Line ledger: the Step 5 bullet titled "Codex primary-quota reset wake" is rewritten in place to the runtime-neutral post-reset coverage duty (the bullet keeps its position and its not-a-child, no-`children[]`-slot opening), a declared addition within the file's budget headroom (13,135 of cap 16,323 bytes at authoring time) priced by the superseded title and arms-only reading it removes, approved per the Operator decision file. No other bullet is touched.

Span contract:

1. The classification: the duty opens by classifying the stop: a verified wall (a five-hour wall record naming a reset timestamp, or a near-reset fit deferral whose record preserves the lane, target when selected, and checkpoint) routes through this duty's coverage steps; a primary pause, a secondary-only report, a fleet hold, and genuine queue exhaustion keep their existing dispositions and never route through the fallback.
2. The verify-reuse step: before arming anything, the session verifies whether an armed carrier already covers the first post-reset slot (the automation listing and state reads), and reuses that carrier only after verifying its timing and payload; a verified covering carrier is never double-armed.
3. The fallback arm: when no covering carrier exists and the runtime holds a verified timed-create surface (a create whose response read-back shows an enabled record covering the first post-reset slot), the session arms the one-time wake fallback: one one-shot at the first supported post-reset slot, whose payload instructs the fired session to re-probe the runtime's own primary quota and recheck target, claims, user stops, and both authorized queues through the ordinary guard path before resuming anything; the ZCode-side wall arm remains the successor machinery on that runtime and this bullet references it, never restates it.
4. The retain-and-report leg: when no covering carrier exists and no verified timed-create surface exists (or the create is refused), the session retains the intent in the existing park records (the lane and target in `pending_dispatch`, the checkpoint in the records it already lives in, the classification beside it in the existing note surfaces), and reports the exact unsupported or refused operation in the turn output; the next scheduled turn's ordinary read of the park record resumes the work through the normal selection and guard path.
5. The fence: the duty never clears gates, never uses unverified queue or steer operations, never claims another runtime's carrier, and never restores the deleted same-session wake subsystem; the stale-claim fence, the 7-day bar, and the never-take-over rule are unchanged.

Checkboxes:

- [x] The rewritten Step 5 bullet carries the classification, the verify-reuse step, the fallback arm's bounds, and the retain-and-report leg: given a near-reset fit deferral with no covering carrier on a runtime without a verified timed-create surface, expects the existing park records to preserve lane, target, and checkpoint with the uncovered reset classification beside it and the turn output naming the exact unsupported operation (a timed arm); given the same deferral on a runtime with a verified timed-create surface, expects one one-shot wake armed at the first supported post-reset slot whose payload carries the re-probe and guard-recheck instructions; given an armed carrier already covering the first post-reset slot, expects reuse recorded and nothing new armed [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the rewrite landed and the stale text is gone: grep scheduling.md for the anchor phrases (one-time wake fallback, near-reset fit) and expect both present; grep for the stale title (Codex primary-quota reset wake) and expect zero matches; grep the rewritten bullet for the wall arm's and the successor arm's own duty text spans and expect zero matches inside scheduling.md [class: REPOSITORY_TEST]

### Task 2: the codex adapter's standing verdict

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/codex.md`

Primary class anchors: none (prose-only amendment to skill text; no production behavior).

Line ledger: the Primary quota pause section gains the adapter's standing verdict under the shared duty (declared addition within the file's budget headroom, 3,237 of cap 11,429 bytes at authoring time), approved per the Operator decision file. No deletion is claimed; the section's existing park behavior stays.

Span contract:

1. The standing verdict: the Codex toolset holds no verified timed-create surface today (the installed queue command exposes immediate delivery with an optional resume and no timed arm), so at a verified wall or a near-reset fit deferral the adapter's session takes the retain-and-report leg: the existing `pending_dispatch` preservation, the uncovered reset classification beside it, and the exact unsupported operation (a timed arm) named in the turn output.
2. The composition: the section names the shared Step 5 post-reset coverage duty as the classification's and the legs' source of record (referenced by path, never a restatement); the existing not-a-child, no-`children[]`-slot, resume-through-the-normal-selection-and-guard-path behavior stays; the queued immediate delivery stays governed by its existing continuation bullet and is never claimed as a timed wake.

Checkboxes:

- [x] The Primary quota pause section carries the standing verdict and the composition reference: given a near-reset fit deferral on Codex, expects the session to preserve lane, target, and checkpoint in the existing park record, classify the uncovered reset beside it, and report the exact unsupported operation instead of idling silently; grep codex.md for the anchor phrases (verified scheduler, uncovered reset) and expect both present; grep for a restatement of the shared duty's token families (one-time wake fallback arming steps) and expect the section to reference rather than restate [class: IMPLEMENTATION_REQUIRED]

Decision points requiring a grill: the verified-scheduler surface test (read-back of an enabled record covering the first post-reset slot; immediate-delivery queues excluded): receipt, the answered question's Option 1 bounds and the automation primitive verification duties' read-back shape pin it (2026-11-29); affected section: Task 1; the one-wake state home (existing park records only, no new field): receipt, the answered question's bounds sentence names existing park records and the state schema stays untouched (2026-11-29); affected section: Task 1; the adapter verdict's standing form (a dated verdict naming the absent operation rather than a per-run re-derivation): receipt, the answered question's What happened section records the inspected Codex tool surface and the origin row's acceptance criteria name the exact-operation report (2026-11-29); affected section: Task 2
