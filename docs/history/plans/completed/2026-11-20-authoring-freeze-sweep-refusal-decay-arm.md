# Plan: authoring-freeze-sweep-refusal-decay-arm

Backlog origin: docs/history/backlog/2026-11-19-authoring-freeze-checkout-state-refusal-no-decay-arm.md
Driving force: efficiency
Plan review record: the staging series .ai-playbook/reviews/2026-11-20-plan-review-authoring-freeze-sweep-refusal-decay-arm-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list; a series in which no round carries a source-plan identity resolves to its highest rN lexically)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (landing 2026-11-21)

## Terms

- Landing sweep: the gate set the rolling-log transaction (scripts/done_run.sh commit) runs over the declared staged paths and primary-checkout record state, implemented by scripts/done_sweep_gates_lib.py.
- Checkout-state sweep gates: the sweep gates that scan primary-checkout record state rather than the declared staged delta; the witnessed members are plans-archive-twin and doc-registry.
- plans-archive-twin: the sweep gate refusing a dated plan basename present at both the living plans root and the completed archive.
- doc-registry: the sweep gate refusing an immutable completed path inconsistent with the parsed document registry.
- Decay conditions: D-20's five fail-closed conditions named in Task 1 (non-log paths; no live claim or session attribution with any recorded holder verifiably dead; age at least one cadence period; canonical bytes documented in a filed row; blob-preserving application).
- Cadence period: 2 hours, the loop's freshness constant.
- Ownership-checked cleanup: the AUTHORING CLAIM procedure's re-read-before-mutation cleanup: unstage the session's own declared delta, revert the session's own edit, and touch the claim file only while its session line still names this session.
- Transaction shell: the shell invocation that runs the done_run.sh commit transaction while holding the caller-acquired done lock environment.
- D-19: the standing operator direction pre-giving the Write boundary rule's per-path operator direction for decayed foreign staged log residue (docs/maintenance/operator-directives.md).
- D-20: the new standing operator direction this plan lands, pre-giving the operator-gated repair of decayed checkout record state refused by the checkout-state sweep gates when the decay conditions hold.
- Write boundary rule: the Standing rules block's log-write contract in docs/history/backlog/PLAN-PROMPTS.md (lock order, owned-path staging, ref-bound captured-tree transaction).
- Bounded deferral: the recorded disposition naming the refusing gates and the failing decay conditions, keeping the item dispatchable, instead of a bare stop.

## Why

An authoring session's Phase 0 entry freeze is refused by the landing sweep over foreign record state in the primary checkout (a plan basename at two roots, an unregistered completed path). The freeze refusal arms cover lock refusals only, so the carrier strands with the done lock orphaned or burns a whole run: three 2026-11-19 author carriers stopped 0/1 on this shape, and the clearances were interactive operator round-trips an unattended carrier cannot perform. The stop is walk-invariant: every entry-keyed authoring run needs the same freeze write.

## Gist & Examples

TLDR: the freeze's sweep-refusal stop gains a conditionally recoverable decay path (D-20) and a defined release-then-cleanup stand-down, so one foreign record-state refusal stops burning whole authoring carriers; efficiency.

Before: an authoring carrier hits a plans-archive-twin or doc-registry refusal at the Phase 0 freeze; no refusal arm covers sweep refusals; the shell exits with the done lock held, the owned staged delta in the index, and the frozen-line edit in the working tree; the carrier reports 0/1 and the item stays blocked until an operator clears the state interactively (witnessed three times on 2026-11-19, plus the 2026-11-10 arc).

After: the same refusal routes through two landed arms. When D-20's five decay conditions hold, each checked fail-closed from disk, the session applies the pre-given blob-preserving repair for exactly the refused record state and re-runs the refused transaction. When any condition fails, the stand-down arm runs inside the transaction shell before it exits: the ownership-checked cleanup of the session's own delta and edit runs first under the held done lock (the Write boundary rule's hold-through-recovery contract), then the arm releases or finalizes the done lock, the claim follows the existing refusal-retention rule, and the report records a bounded deferral naming the refusing gates and the failing conditions, keeping the item dispatchable for the next carrier or the operator.

Edge cases: the repair never touches a rolling prompt log path (D-19 keeps that class byte-unchanged); a staged deletion stays outside D-20 (priced exclusion recorded in the record); the sweep gates' refusal semantics are byte-intact (frozen out of scope); a fresh foreign claim on the refused state keeps the operator gate.

## Outcome

An unattended authoring session recovers from a decayed foreign checkout-record-state sweep refusal on its own when the decay conditions hold, and stands down cleanly (lock released, own delta cleaned, deferral recorded) when they do not.

- The walk-invariant stop class stops burning whole carriers on the decayed shape: the three witnessed 2026-11-19 stand-downs become recoverable or cleanly deferred.
- The refusal path has a defined cleanup-then-release duty: the session's own delta is cleaned under the held done lock before release, so a sweep refusal no longer strands an orphaned done lock (the development lesson 109 third-witness class closes at its source).
- The staged-deletion sub-class and every non-decayed shape keep their operator gates, recorded as explicit exclusions rather than silent gaps.

Gate delta: no new gate, validator, fence, lock, ledger, or schema field; no refusal, check, or field removed; the two checkout-state sweep gates' refusal semantics stay byte-intact (frozen out of scope, pinned by Task 3); one stop class narrows conditionally (the sweep-refusal stop becomes recoverable under D-20's five fail-closed decay conditions and cleanly deferred otherwise), the checked-condition set D-20 adds being priced by the origin row's witnessed incidents (the three 2026-11-19 carrier stand-downs and the 2026-11-10 arc, the row's Evidence section; the same witness class D-19 itself landed on), and the skill-text stand-down arm being a fix-class sanctioned-exit addition priced by the origin row's recorded alternatives (the rejected-alternatives list and the Expected paragraph: the standing-operator-ask route rejected on the witnessed carrier cost, the unconditioned self-repair rejected on the lane boundary, the gate-narrowing routes rejected as protection removals); no gate or fence is added, so the guard liveness ledger citation does not apply.

Follow-up disposition: the priced-out staged-deletion sub-class is recorded as an explicit exclusion inside the D-20 record, never a separate backlog row; a second independent witnessed incident for that sub-class revives it through a new origin row under the existing dedup probe, never by silently widening D-20's condition set. If execution finds the decay conditions underspecified for a shape the witnessed evidence does not cover, the gap is reported in the run record and routed to the origin row's cluster sibling (docs/history/backlog/2026-11-19-stale-capture-record-commit-peer-clobber.md owns the record-commit preflight), not absorbed as a condition edit.

## Assumptions

- assume the either/or resolves to the D-19-analog scope extension (D-20) as the landed unattended-decay arm, with the stand-down arm landed beside it for every shape the decay conditions do not cover; basis: the origin row's Expected paragraph names the extension as the unattended-decay treatment, and a skip-with-report arm alone leaves the walk-invariant stop in place (every carrier stops 0/1 with a report instead of without one), so the extension is the only arm that changes the witnessed outcome; the stand-down arm is landed regardless per the origin row's scope arm (2).
- assume the staged-deletion sub-class of the log-path class stays outside D-20's condition set and keeps its operator gate; basis: the origin row's Evidence section (the 62209adf9 landing needed explicit per-path operator direction) and D-19's adds-lines-only condition (2), left byte-unchanged.
- assume no guard-bearing change: the sweep gates' refusal semantics stay byte-intact and D-20 widens an operator-direction pre-give, the non-machinery class under the Machinery admission protocol; basis: the origin row's Machinery admission paragraph and scope arms (4)-(5).
- assume the directive lands as D-20 (the next number after D-19); basis: docs/maintenance/operator-directives.md ordering at authoring time (D-19 is the highest).
- assume duties-core.md needs no edit: it carries no freeze or sweep-refusal text; basis: a grep over agents/skills/maintenance/duties-core.md for lock refusal, landing-sweep, and freeze returned no hits, and the blueprint's shared-copy note scopes to the AUTHORING CLAIM paragraph, which this plan does not edit.
- assume the entry freeze's existing lock-refusal arm (agents/skills/plans/phase-0-placement.md, Entry freeze) is the anchor the sweep-refusal arm extends; basis: that paragraph already owns the release-plus-claim-delete stand-down shape for lock refusals.
- assume the pins suite carries one recorded pre-existing red for the whole run (`PIN FAIL: Step 1.2 pre-prompt task-scope digest record (region-scoped)`), recorded as a plan-level dependency because the identical failing line verifies at the primary checkout's main tip and the repair row docs/history/backlog/2026-11-20-pins-red-step12-digest-probe.md owns the fix; every pins criterion in this plan reads as no failing pin beyond that recorded red, and repairing that red is out of scope; basis: the pins run at the primary tip and in this worktree (identical line), the repair row landed at e51de87dd, and the known-red baseline file not yet listing this line (verified at fold time), so the posture rests on the direct disk verification, never on a baseline classification.
- filing-class note: the origin row's Class: line declares fence-class while the body records a witnessed availability defect whose remedy adds sanctioned exits and adds no fence; recorded as a declared-versus-body disagreement, arms shaped to the stricter reading (no fence added, no refusal surface grown, every addition priced in the Gate delta line); basis: the row's Class: line and Observed versus Expected paragraphs.

Decision points requiring a grill: none remain.

## Standing constraints

- The checkout-state sweep gates' refusal semantics are byte-intact: no task edits scripts/done_run.sh or scripts/done_sweep_gates_lib.py; a finding proposing gate edits is out of scope.
- No new gate, validator, hook, lock, ledger, or required ceremony; D-20 is an operator-direction pre-give (the D-19 class), and the stand-down arm is skill text.
- Skill-text anti-growth rules bind every insertion: operative text cites the incident in at most one line, names the home or the absence, and the byte-budget gate stays clean; if an insertion crosses a blocking ceiling, equivalent bytes are deleted in the same change; the gate's advisory ratchet rows are growth-watch signals, never a blocking input, and this plan's insertions are sized to keep both edited skill files under their blocking ceilings (measured at authoring: agents/skills/maintenance/template-authoring.md 56593 bytes, agents/skills/plans/phase-0-placement.md 18352 bytes, zero blocking breaches).
- The pins suite carries one recorded pre-existing red for the whole run (`PIN FAIL: Step 1.2 pre-prompt task-scope digest record (region-scoped)`): every pins criterion in this plan reads as no failing pin beyond that recorded red, and repairing that red is out of scope (the repair row owns it). The red's pre-existence is verified directly from disk (the identical failing line at the primary checkout's main tip; the repair row landed at e51de87dd), not through the known-red baseline file, which does not list this line yet; when a baseline entry for it appears, the classification clause's pointer applies on top of this recorded dependency.
- Skill text stays tool-agnostic and repository-relative: no tool names, no personal paths; the hygiene scan must pass over the touched set.
- D-19's text is byte-unchanged: the decayed log-residue class and its adds-lines-only condition are not touched.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the pins suite reports no failing pin beyond the recorded pre-existing red after the change, and any pin the new text trips is reconciled beside its provenance comment in the same change.
- fail-closed safety: every decay condition is worded as checked fail-closed from disk, and the fresh-claim and staged-deletion exclusions are explicit in the D-20 record.
- anti-growth compliance: the byte-budget gate reports 0 blocking ceiling breaches after the change.
- hygiene: the public hygiene scan exits 0 over the touched set.

**Done when:**
- D-20 exists in docs/maintenance/operator-directives.md with the five decay conditions, the fail-closed clause, the staged-deletion exclusion, the witness citation, and the no-machinery clause.
- agents/skills/plans/phase-0-placement.md Entry freeze carries the landing-sweep arm (release or finalize inside the transaction shell before exit, ownership-checked cleanup, recorded bounded deferral naming the refusing gates and the failing conditions).
- agents/skills/maintenance/template-authoring.md Phase 0 carries the same arm beside its pre-work gate sentence, citing the plans-side paragraph by reference.
- The pins suite reports no failing pin beyond the recorded pre-existing red; the byte-budget gate and the hygiene scan exit 0.

**Ship when:** none; the work is repository-verifiable locally and no external release condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:** (this plan changes directives and skill text only; no runtime code)
- docs/maintenance/operator-directives.md (Task 1)
- agents/skills/plans/phase-0-placement.md (Task 2)
- agents/skills/maintenance/template-authoring.md (Task 2)

**Tests:**
- scripts/check_maintenance_pins.sh (Task 3) *(new pin cells inside the existing suite)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront. A doc-closure task should include search/grep for stale references, not only pre-listed paths.

**Out of scope; reject unless plan-related:**
- scripts/done_run.sh; reason: the transaction code is frozen (the sweep gates' refusal semantics stay byte-intact per the Standing constraints).
- scripts/done_sweep_gates_lib.py; reason: the same freeze; the gates' checked sets are unchanged.
- docs/maintenance/development_lessons.md; reason: lessons 109 and 45 are cited read-only; a new lesson is the learn tail's capture, not this plan's deliverable.
- docs/history/backlog/PLAN-PROMPTS.md; reason: the rolling log; this plan touches it only through the existing landing rider duties.

## Validation Commands

Authoring-time record (rule 29 of the validation authoring rules): the pinned commands were executed over the plan bytes before the first review round; the byte-budget gate and the hygiene scan passed (baseline green; they are regression guards), the em-dash scan over the touched plan bytes passed, the structural pre-round gate passed, and the pins suite exited 1 on exactly the single recorded pre-existing red named in the Standing constraints (the block's pins arm tolerates that one line and fails on any other failing pin), so the first actionable failing gate in the block below is the first D-20 span probe (exit 1: the D-20 heading is absent from docs/maintenance/operator-directives.md until Task 1 lands), with the later span probes vacuous on that exit; the rule 22 authoring-time mechanical audit (pinned spans present exactly once in the prescribed snippets, bash -n over this block) ran clean. Red-today evidence: each D-20 and skill-home span probe fails against the current tree and flips green exactly when its task lands (rule 19).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
TMPD="$(mktemp -d)"; trap 'rm -rf "$TMPD"' EXIT
RED='PIN FAIL: Step 1.2 pre-prompt task-scope digest record (region-scoped)'
PINS_OUT="$(bash scripts/check_maintenance_pins.sh 2>&1)"; PINS_RC=$?
printf '%s\n' "$PINS_OUT" | grep -F 'PIN FAIL' | grep -vxF "$RED" > "$TMPD/unrecorded.txt" || true
if [ -s "$TMPD/unrecorded.txt" ]; then echo "FAIL: unrecorded pin failure:"; cat "$TMPD/unrecorded.txt"; exit 1; fi
if [ "$PINS_RC" -ne 0 ] && ! printf '%s\n' "$PINS_OUT" | grep -qxF "$RED"; then echo "FAIL: pins rc $PINS_RC without the recorded red"; exit 1; fi
if [ "$PINS_RC" -ge 2 ]; then echo "TOOL ERROR: pins suite rc $PINS_RC"; exit 3; fi
python3 scripts/skill_text_budget.py --check || { echo "FAIL: byte-budget gate"; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "FAIL: hygiene scan"; exit 1; }
probe() {
  grep -qF "$2" "$1"
  rc=$?
  if [ "$rc" -eq 1 ]; then echo "FAIL: missing pin span in $1: $2"; exit 1
  elif [ "$rc" -ge 2 ]; then echo "TOOL ERROR: grep rc $rc on $1"; exit 3
  fi
}
probe docs/maintenance/operator-directives.md '## D-20: decayed checkout record state'
probe docs/maintenance/operator-directives.md 'each checked fail-closed from disk before any repair'
probe docs/maintenance/operator-directives.md 'staged-deletion sub-class stays outside this record condition set'
probe docs/maintenance/operator-directives.md 'adds no automation primitive, schema field, validator, or gate'
probe agents/skills/plans/phase-0-placement.md 'landing-sweep refusal'
probe agents/skills/plans/phase-0-placement.md 'releases or finalizes'
probe agents/skills/maintenance/template-authoring.md 'transaction shell'
echo "ALL VALIDATION PASSED"
```

### Task 1: Land D-20, the decayed checkout-record-state pre-give

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- docs/maintenance/operator-directives.md

- [x] Append the D-20 record to docs/maintenance/operator-directives.md after the D-19 record with the record family's fixed line set (issued, status, expiry, scope, directive, superseded_by, witness). [class: IMPLEMENTATION_REQUIRED]
- [x] The record heading reads `## D-20: decayed checkout record state` and carries the verbatim fail-closed clause `each checked fail-closed from disk before any repair`. [class: IMPLEMENTATION_REQUIRED]
- [x] The record carries the verbatim exclusion `staged-deletion sub-class stays outside this record condition set` and the verbatim no-machinery clause `adds no automation primitive, schema field, validator, or gate`. [class: IMPLEMENTATION_REQUIRED]
- [x] Condition set (1)-(2): every refused path is checkout record state with no rolling prompt log path in the refused set; no live claim or session attributes the state (the claims-directory fresh-updated conjunct and the Frozen-line conjunct, mirroring D-19's condition 5) with any recorded holder verifiably dead. [class: IMPLEMENTATION_REQUIRED]
- [x] Pre-give frame and condition (3): the directive pre-gives the operator-gated repair when all five decay conditions hold, each checked from disk; condition (3) reads the record state's age is at least one cadence period (2 hours), measured over the refused record state's on-disk mtime, and for a multi-path refused state such as a plans-archive-twin pair the age floor reads over the youngest refused path's mtime so a fresh copy never passes. [class: IMPLEMENTATION_REQUIRED]
- [x] Condition set (4)-(5): the canonical bytes are documented in a filed row or lesson, the repair applying that documented form and never an improvised shape; the application is blob-preserving with pre-image blob shas recorded before mutation, no byte destroyed, the repair landed through the done-lock and ref-bound transaction discipline, and the refused transaction re-run green after. [class: IMPLEMENTATION_REQUIRED]
- [x] The record names its witness (the three 2026-11-19 author carrier stand-downs via the origin row and the 2026-11-10 arc), states that it extends D-19 without superseding it, and carries superseded_by none; the record cites the incident in at most one line per the anti-growth rules. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness, pinned by Task 3: given a refusal whose refused state is attributed by a fresh foreign claim (a claims-directory file whose fresh `updated:` matches the refused state), expects condition (2) to fail and the Task 2 stand-down arm to run with no repair applied. [class: REPOSITORY_TEST]
- [x] Run → expect: the D-20 span probes pass in the Validation Commands block; the block still exits 1 at the phase-0-placement span probes (the landing-sweep arm is not yet landed); the pins suite reports no failing pin beyond the recorded pre-existing red, and the byte-budget gate and hygiene scan stay green. [class: REPOSITORY_TEST]
- [x] Commit: `feat: pre-give the decayed checkout-record-state sweep-refusal repair (D-20)` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Land the freeze stand-down arm in the two skill homes

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/plans/phase-0-placement.md
- agents/skills/maintenance/template-authoring.md

- [x] Extend the Entry freeze refusal arm in agents/skills/plans/phase-0-placement.md from lock refusals to lock and landing-sweep refusals, keeping the existing lock-refusal behavior verbatim; the arm runs inside the transaction shell before it exits. [class: IMPLEMENTATION_REQUIRED]
- [x] The arm's ownership-checked cleanup (unstage the session's own declared delta, revert the session's own frozen-line edit) runs first under the held done lock, matching the Write boundary rule's hold-through-recovery contract, because a sweep refusal leaves the owned staged delta in the index. [class: IMPLEMENTATION_REQUIRED]
- [x] The arm releases or finalizes the done lock only after the owned delta is cleaned: the env-token release; on lost exports the hold's own records are the recovery source per development lesson 109, the orphaned-release arm after holder-death verification. [class: IMPLEMENTATION_REQUIRED]
- [x] The arm then records the disposition: the claim follows the existing refusal-retention rule, and the report records a bounded deferral naming the refusing gates and the failing decay conditions instead of a bare stop. [class: IMPLEMENTATION_REQUIRED]
- [x] Mirror the same arm in agents/skills/maintenance/template-authoring.md beside its pre-work gate paragraph (the blueprint's Phase 0 home), citing the plans-side paragraph by reference for its steps while the citation line itself names the transaction shell release-then-cleanup shape, so the pinned span lands in the mirror home and the two homes stay single-sourced. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect: every span probe passes; the pins suite reports no failing pin beyond the recorded pre-existing red, the byte-budget gate and hygiene scan exit 0; the block prints ALL VALIDATION PASSED. [class: REPOSITORY_TEST]
- [x] Commit: `feat: give the Phase 0 freeze a release-then-cleanup arm for landing-sweep refusals` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Pin the arms and regreen the gates

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- scripts/check_maintenance_pins.sh

- [x] Add pin cells joining the existing warning-only placement-pins family in scripts/check_maintenance_pins.sh, one dedicated cell per file per span, quoting the distinctive multi-word span from the owning task. [class: REPOSITORY_TEST]
- [x] The covered set: each Task 1 verbatim span in docs/maintenance/operator-directives.md (the D-20 heading, the fail-closed clause, the exclusion, the no-machinery clause). [class: REPOSITORY_TEST]
- [x] The covered set continued: one cell per decay condition's distinctive wording (the non-log-path set, the fresh-claim conjunct, the two-hour age floor over the refused record state's on-disk mtime, the documented-canonical-bytes requirement, the blob-preserving application), and each Task 2 verbatim span in its skill home. [class: REPOSITORY_TEST]
- [x] The decay-condition cells and the fresh-claim safety-witness cell double as the fail-closed routing pin: the cell asserting the D-20 condition (2) wording carries the claims-directory fresh-updated conjunct, so the fail-closed routing is pinned rather than prose. [class: REPOSITORY_TEST]
- [x] Run the pins suite and reconcile every pin the new text trips beside its provenance comment in the same change, including any operator-directives.md literal or scope note the suite carries (the D-20 append touches that file); sweep the suite for touched literals per the validation authoring rules before rewording any gated prose. [class: REPOSITORY_TEST]
- [x] Run → expect: the pins suite reports no failing pin beyond the recorded pre-existing red, the byte-budget gate and the hygiene scan exit 0, and the full Validation Commands block exits 0. [class: REPOSITORY_TEST]
- [x] Commit: `test: pin the D-20 record and the freeze stand-down arm spans` [class: IMPLEMENTATION_REQUIRED]
