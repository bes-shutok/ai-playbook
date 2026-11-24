# Plan: Exec Pick Full Candidate Enumeration and Count Report

Authoring claim: 2026-11-19-exec-pick-survey-under-vetting.md (session sess_a4be3d9a-bf8c-4977-9049-9bd25c208556)

Backlog origin: docs/history/backlog/2026-11-19-exec-pick-survey-under-vetting.md

Driving force: code-quality
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-exec-pick-survey-under-vetting-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (branch tip f84d4e6bea; squash-landed via land_squash)

## Terms

- exec pick: the selection step that chooses one execution target from the candidate set, run by an interactive exec turn or a deciding scheduler turn before any claim, worktree, or dispatch.
- candidate set: the full set the Exec-mode selection rule builds before ordering: dispatchable open plans, ready unfrozen `EXEC-PROMPTS.md` entries, and directly ad-hoc-eligible open items.
- plans segment: the candidate-set segment whose inputs are the dispatchable open plans.
- per-plan vetting: the per-plan record of claim state, dependency block, and admission verdict captured for every enumerated open plan during the pick.
- count report: the selection report line naming eligible candidates out of enumerated open plans in the form `N eligible of M open`.
- proxy ordering: an applied ordering that stands in for the ordering contract, such as recency, date order, origin-row priority, or backlog driving force.
- selection report: the pick's operator-facing and `decision_reason` record: the enumeration, per-plan vetting, counts, applied ordering, and the selected member or stand-down.
- Executed-field semantics: the field-reading rules owned by the Executed-field dispatch input bullet, where only a literal `yes (<recorded tip>)` excludes.
- byte payment: the anti-growth rule that a same-change growth of a skill file past its budget cap deletes equivalent bytes in the same change, verified by the repo-wide byte-budget gate.
- pinned literal: an exact text span the maintenance pins suite greps for in `decisions.md`; a trim or edit that removes one refuses.

## Why

An interactive exec pick vetted only the two newest plans and reported "only two candidates" while 22 open plans carried a pending Executed field. The wrong exclusion claim suppressed the queue verification the pick exists to perform and silently deprioritized plans by recency. The selection rule already demands a full candidate set, so the miss was application; the fix prices the enumeration, vetting record, and count report as explicit duties at the rule's one home, with no new machinery.

## Gist & Examples

TLDR: the exec pick enumerates the whole plans-root candidate set with per-plan vetting recorded and reports "N eligible of M open", and proxy orderings are disclosed as proxies, so a wrong exclusion claim cannot masquerade as a completed survey.

Before: the witnessed turn grepped the two newest dated plans, reported "only two Executed: no candidates from the urgency-ordered survey", and stood down; a two-command re-derivation showed 22 open plans with pending Executed fields that no claim, dependency, or admission evidence excluded.

After: the same turn enumerates all 22, records per-plan claim, dependency, and admission evidence, reports "2 eligible of 22 open" (whatever the vetting yields), names the applied ordering as a proxy when it is one, and only then selects or stands down.

## Outcome

The exec pick's candidate survey is complete and auditable every time, so its exclusion claims are true reports.

- Every exec pick enumerates every open plan in the plans root and records per-plan vetting evidence before ordering.
- Every exec pick's selection report carries the eligible-versus-open counts, so an operator can re-derive the queue depth with one grep.
- An ordering that reduces to a proxy is named as a proxy in the selection report, never presented as the ordering contract's urgency.
- No gate, validator, lock, ledger, registry row, or schema field is added; the duty is skill text at the selection rule's one home.

Gate delta: none; the change adds a reporting and application duty inside the existing Exec-mode selection rule, adds no refusal class, hard gate, fence, protocol layer, schema field, or condition that pauses dispatch or later work, and removes none; blocking review-layer duties: none.

## Assumptions

- assume homing in the decisions.md Exec-mode selection rule bullet rather than the one-shot execution payload or a survey-arms clause; basis: the bullet is the exec lane's one home for the unified ordering, the one-shot payload receives a pre-picked plan and owns no pick step, and the survey's queue-depth token is corpus-level Step 1 state read before selection, not the pick's report.
- assume the new duty composes with, and never restates, the Executed-field dispatch input bullet's field semantics and its stand-down per-candidate evidence duty; basis: that adjacent bullet already owns the derivation inputs (the plans root plus execution claims plus the Executed field) and the no-gate posture.
- assume byte payment lands as same-commit trims of unpinned narrative prose in decisions.md, keeping the file's net byte delta at or below zero; basis: decisions.md is already past its advisory ratchet cap in the byte-budget gate, the repository's skill-text anti-growth rules price growth with same-change deletions, and the pins suite freezes exact literals that trims must avoid.
- assume no test or suite change ships with this plan; basis: the origin's machinery admission rejects a validator for a witnessed misreport, the duty is skill text, and the selection stays a filter input with no refusal path.

Decision points requiring a grill: exec-pick duty homing: maintenance-selected resolution recorded 2026-11-21, the decisions.md Exec-mode selection rule bullet, basis in the first assumption's evidence, affects Task 1 and Assumptions.

## Standing constraints

- Skill-text anti-growth rules bind this change: the rule lands without the incident story, growth past the cap is paid by same-change deletions in the same file, and the byte-budget gate's report is the record.
- The maintenance pins suite must stay green; no pinned literal may be removed or reworded, and the enforced decision order (D1 before D4 before D2 before D3 in the decisions module) is preserved.
- Add no gate, validator, lock, ledger, registry row, or schema field; the selection stays a filter input with no refusal path.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the clause requires enumeration of every open top-level plan in the plans root before ordering, a per-plan vetting record, and the eligible-versus-open counts in the selection report.
- completeness: the clause requires an applied proxy ordering to be disclosed as a proxy in the selection report.
- maintainability: the duty lives at the selection rule's one home, composes with the Executed-field dispatch input bullet by reference, and the file's byte delta is paid in the same change.

**Done when:**
- the pins suite's failing-pin set stays a subset of the named base-known-red pin (zero failures also passes, a repaired base set included), with no failure naming decisions.md (the pins gate in Validation Commands).
- the byte-budget gate exits pass and decisions.md's advisory breach line carries a byte count at or below its pre-change count (99855 bytes measured 2026-11-21 at main c1f6163f5), so the advisory delta does not grow.
- the em-dash added-lines scan over the change and the public hygiene scan both exit 0.
- the clause names the count form, the per-plan vetting record, and the proxy disclosure, and adds no machinery.

**Ship when:**
- none; the change is repository-verifiable only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)

**Tests:**
- none; no test file changes are planned or permitted by this plan.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/survey-arms.md`; reason: rejected homing, the survey arm owns Step 1 corpus state, not the pick's report.
- `agents/skills/maintenance/template-execution.md`; reason: rejected homing, the one-shot payload receives a pre-picked plan and owns no pick step.
- `scripts/`; reason: no machinery is admitted; the duty is skill text with no gate, validator, or registry surface.

## Validation Commands

Measured reservoir arithmetic for the compression pay (rule 39 provenance): decisions.md measured 99855 bytes at authoring time, 2026-11-21, with `wc -c`, identical at main c1f6163f5 and at the peer-moved tip main ae404c936; the owning gate is `scripts/skill_text_budget.py --check`, whose decisions.md row is an advisory ratchet breach (99855 bytes against cap 92132) in a currently passing run (zero blocking ceiling breaches); the committed residual bound is decisions.md at or below 99855 bytes after the change. An execution-time mismatch re-derives the count and re-pins through a plan correction, never an edit of the landed text to chase the count.

Known-red pins tolerance (rule 39 provenance, recorded 2026-11-21 at main c1f6163f5 and at main ae404c936): the pins suite exits 1 at base over one unrelated stale pin, `Step 1.2 pre-prompt task-scope digest record (region-scoped)`, whose pinned span no longer matches the Step 1.2 region wording in `agents/skills/execute-plan/implementation-loop.md` (the region now reads "before dispatch, the parent records"; the pinned span reads "before a new worker receives its prompt"); the register `scripts/gate_liveness_ledger.json` records no red for it, and the surface sits outside this plan's Review Scope, so this plan repairs nothing there and reports the discovery. The pins gate below passes only when the failing-pin set equals that one named pin and no failure names decisions.md.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
# duty clause spans present exactly once each (count gates; fixed-string)
test "$(grep -cF 'N eligible of M open' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: count-report form absent or duplicated"; exit 1; }
test "$(grep -cF 'disclosed as a proxy in the selection report' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: proxy disclosure absent or duplicated"; exit 1; }
test "$(grep -cF 'covers every open top-level plan in the plans root' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: enumeration duty absent or duplicated"; exit 1; }
test "$(grep -cF 'claim state, dependency block, and admission verdict' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: vetting record absent or duplicated"; exit 1; }
# composition-by-reference: no restatement of the Executed-field bullet's derivation literal
if grep -qF 'plans root plus execution claims plus the plan-header `Executed:` field, never from landing-commit surface (a landing-commit grep is the witnessed misread' agents/skills/maintenance/decisions.md; then
  test "$(grep -cF 'plans root plus execution claims plus the plan-header `Executed:` field, never from landing-commit surface (a landing-commit grep is the witnessed misread' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: Executed-field derivation literal duplicated (restatement suspected)"; exit 1; }
fi
# composition-by-reference: the field-semantics and stand-down spans stay exactly-once too
test "$(grep -cF 'a plans-root plan with no `Executed:` line selects as pending (missing = not executed; only a literal `yes (<recorded tip>)` excludes)' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: Executed-field field-semantics span duplicated or missing (restatement suspected)"; exit 1; }
test "$(grep -cF 'A stand-down of the execution lane names per-candidate evidence' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: Executed-field stand-down head span duplicated or missing (restatement suspected)"; exit 1; }
test "$(grep -cF 'read and its selection verdict), never a landing-commit scan.' agents/skills/maintenance/decisions.md)" -eq 1 || { echo "FAIL: Executed-field stand-down tail span duplicated or missing (restatement suspected)"; exit 1; }
# machinery ban: no new gate or validator wording in the inserted duty
if tr '\n' ' ' < agents/skills/maintenance/decisions.md | tr -s ' ' | grep -qF 'enumeration gate'; then echo "FAIL: machinery wording leaked into the duty"; exit 1; fi
# compression pay held: post-change byte count within the measured reservoir bound
test "$(wc -c < agents/skills/maintenance/decisions.md)" -le 99855 || { echo "FAIL: decisions.md grew past the 99855-byte pre-change count; byte payment missing"; exit 1; }
# pins suite: the suite must actually run (its OUTCOME summary line present), and the failing-pin set
# must be a subset of the one named base-known-red pin (zero failures also passes: a repaired base
# set passes; any new failing pin, including any decisions.md-pinned literal, fails the gate)
PIN_OUT="$(bash scripts/check_maintenance_pins.sh 2>&1 || true)"
echo "$PIN_OUT" | grep -q '^OUTCOME:' || { echo "FAIL: pins suite produced no OUTCOME line (did not run)"; exit 1; }
if echo "$PIN_OUT" | grep -q '^PIN FAIL'; then
  test "$(echo "$PIN_OUT" | grep -c '^PIN FAIL')" -eq 1 || { echo "FAIL: multiple failing pins"; exit 1; }
  echo "$PIN_OUT" | grep '^PIN FAIL' | grep -qvF 'Step 1.2 pre-prompt task-scope digest record (region-scoped)' && { echo "FAIL: pin failure outside the named base-known-red"; exit 1; }
fi
# byte-budget gate green (advisory ratchet rows must not worsen; ceiling posture stays zero blocking)
python3 scripts/skill_text_budget.py --check || exit 1
# em-dash added-lines gate over the change with an explicit base (facts base_branch = main)
BASE="$(git rev-parse main)"; bash scripts/check-no-em-dash.sh added-lines --base "$BASE" || exit 1
# public hygiene scan
bash scripts/scan-public-hygiene.sh || exit 1
```

### Task 1: Selection-rule enumeration, count-report, and proxy-disclosure duty with same-change byte payment

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/decisions.md`

- [x] Insert at the end of the Exec-mode selection rule bullet (the urgency-first bullet) the enumeration duty: before ordering, the plans segment's enumeration covers every open top-level plan in the plans root and records per-plan claim state, dependency block, and admission verdict, reading each plan's Executed state per the Executed-field dispatch input bullet [class: IMPLEMENTATION_REQUIRED]
- [x] Insert beside it the report duties: the pick's selection report states the eligible-versus-open counts in the form `N eligible of M open`, and an ordering applied within any segment that reduces to a proxy is disclosed as a proxy in the selection report, never presented as this ordering contract [class: IMPLEMENTATION_REQUIRED]
- [x] The clause composes with the Executed-field dispatch input bullet by reference and never restates its field semantics, derivation inputs, or stand-down evidence duty [class: IMPLEMENTATION_REQUIRED]
- [x] The clause adds no gate, validator, lock, ledger, registry row, or schema field, and no refusal path; the selection stays a filter input per the Executed-field bullet's posture [class: IMPLEMENTATION_REQUIRED]
- [x] Same-commit byte payment: delete unpinned narrative prose in the same file and the same commit (candidate pool: dated incident narrations, superseded-design narrations, and redundant cross-references; each candidate span is grep-checked against the maintenance pins suite's pinned literals before deletion, and a span the suite pins is refused), so the post-change byte count does not exceed 99855 bytes; record the pre and post counts in the task log [class: IMPLEMENTATION_REQUIRED]
- [x] RED witness: run the Validation Commands' duty-clause count gates before insertion; each fails today because the spans are absent [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the duty-clause count gates pass exactly once each, the machinery-ban grep stays clean, the byte-count gate holds at or below 99855, the pins gate holds (failing-pin set exactly the named base-known-red, none naming decisions.md), the byte-budget gate exits pass with the decisions.md advisory row at or below its pre-change count, the em-dash added-lines gate is clean over the change, and the hygiene scan exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: exec pick enumerates the full candidate set and reports counts` [class: IMPLEMENTATION_REQUIRED]
### Execution-time correction (2026-11-23, exec run)

- The pins-suite gate leg (`scripts/check_maintenance_pins.sh`) is vacuous on disk truth: the pins machinery was retired by commit e7abdec40 (the simple-concurrency-model landing, "replace coordination machinery with a no-shared-files model"), so no pinned-literal surface exists to grep. The leg runs as a recorded no-op; the surviving gates (duty-clause count gates, machinery-ban grep, byte-budget gate, em-dash added-lines gate, hygiene scan) all pass. No landing text was edited to chase the removed gate.

- Byte reservoir: decisions.md measured 71665 bytes at the worktree base (main 924ed4138), far under the plan-pinned 99855 reservoir; post-change count 72273 bytes (wc -c). The same-commit byte-payment deletion clause is satisfied with headroom (no breach, no deletion required); pre and post counts recorded per the task log duty.

## Disposition

Work landed at branch tip f84d4e6bea (squash-landed via land_squash); the
flip-plus-origin-cover commit caacd6403 landed 2026-11-23 with no archive move;
no residual work remains.
