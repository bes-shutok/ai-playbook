> Rejected 2026-11-23 before execution, operator decision: the answer on the question file docs/history/questions/2026-11-23-per-cycle-harvest-duty-skip-compliance.md (closed with this archive, its for: list empty) is "Remove the per-cycle duty and rely on the end-of-session lesson step provided they are not lost", which chose the question's option 3 over this plan's keep-arm approach (the question's option 2); the duty removal and this archive landed in the same change. Deciding commit: the commit that archives this plan, whose message carries the same record. Revival is a new decision through the normal lifecycle.

# Plan: pin the harvest-state member as the per-cycle harvest duty's compliance record
Surface: agents/skills/maintenance/SKILL.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/duties-core.md, agents/skills/maintenance/template-authoring.md, docs/maintenance/operator-directives.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-23-per-cycle-harvest-duty-skip-compliance.md

Backlog origin: docs/history/backlog/2026-11-22-per-cycle-harvest-duty-skip-compliance.md
Driving force: code-quality
Plan review record: the review series .ai-playbook/reviews/2026-11-23-plan-review-per-cycle-harvest-duty-skip-compliance-r*.md (the highest rN is authoritative, including any residual-findings list; `<slug>` is the plan file name without its date prefix, in lowercase).
Execution budget: 0.5h total, largest task 0.25h
Executed: no

## Terms

- harvest-state member: the closing report's statement of the cycle's harvest state, "ran, or owed with the cycle id", carried on the closing report's loop-liveness line.
- loop-liveness line: the closing report's `loop-liveness:` line that D-18 orders every maintenance session exit to carry.
- pinned compliance record: the artifact the per-cycle harvest duty points at as its record of compliance; absence of the record is itself the reportable defect.
- reportable defect: an omission recorded like any closing-report defect at audit and later harvest passes; nothing mechanical refuses or gates on it.
- per-cycle harvest duty: the Step 3 duty (agents/skills/maintenance/decisions.md) that runs learn and investigate before the next cycle's selection under a live standing directive.
- keep arm: the row's first candidate: pin the existing harvest-state line as the compliance surface.
- amend arm: the row's second candidate: rewrite the duty text so a recorded session-memory harvest counts as compliant for one-shot carriers.
- duty cycle: a cycle a session closes under the per-cycle harvest duty's own binding (a live standing directive); exits that close no such cycle are outside the defect condition.

## Why

The per-cycle harvest duty is how session lessons reach the corpus, but it is text-contract only: the row's window tallied 6 of 9 carrier cycles closing without any harvest statement, and the substitutes (memory records or silence) passed unnoticed while peers re-derived the same mechanics three times in one morning. The D-18 line already names a harvest-state member, yet nothing pins that member as the duty's compliance record.

## Gist & Examples

TLDR: Pin the closing report's harvest-state line as the per-cycle harvest duty's compliance record, so silent skips become visible reportable defects instead of unnoticed substitutes (driving force: code-quality).

**Before (today):** A one-shot carrier closes its cycle without running the learn harvest, its closing report carries no harvest statement, and nothing records the omission: the duty's text does not point at any record, the D-18 record's binding sentence omits the harvest member entirely, and the child-facing duty twins (the dispatched children's duties core and the authoring template's final step) restate the loop-liveness line without the member, so the loop of record keeps closing member-less reports; the row's window tallied 6 of 9 cycles closing silent.

**After (this plan):** The same carrier closes with its report naming the harvest state (ran, or owed with the cycle id) on the loop-liveness line; the duty paragraph names that member as its compliance record; the D-18 record and both child-facing duty twins carry the same member; and a duty cycle's closing report missing the member is itself the reportable defect at audit. No gate, validator, or closeout refusal is added; an honest-empty harvest still records its state honestly.

**Edge cases:** a quota-deferred harvest keeps recording the deferral in `decision_reason` per the existing duty text, unchanged; a cycle whose harvest genuinely ran nothing still records "owed with the cycle id"; the pinned record never forces a learn run, it makes the state visible.

## Outcome

Make the harvest duty's compliance visible: every carrier cycle's closing report states the harvest state, and silent skips become named defects instead of unnoticed substitutes.

- Closing reports carry the harvest-state member as pinned vocabulary on the loop-liveness line.
- The duty paragraph, the SKILL invariant bullet, the D-18 record, and the child-facing duty twins agree on the same compliance record, closing today's citation drift and covering the dispatched children that are the loop of record.
- No new machinery: no gate, validator, ledger, or refusal; the existing stop classes keep their bytes.

Gate delta: one prose-only reporting requirement added (the closing report's harvest-state member becomes the per-cycle harvest duty's pinned compliance record, scoped to duty cycles, pinned across the parent surfaces and the child-facing duty twins; its absence is the reportable defect), priced by the completed-integrity-failure witness the origin row's 6-of-9 tally records; no refusal class, hard gate, fence, protocol layer, schema field, or validator is added or removed; the D-18 exit-token stop classes stay byte-intact.

## Assumptions

- assume the keep arm over the amend arm; basis: maintenance-selected decision receipt: the tally's witnessed cost (late corpus arrival, three peer re-derivations in one morning) is the exact harm the amend arm legitimizes for one-shot carriers, the loop's dominant shape, while the keep arm is a pointer placement over the already-existing D-18 member (the entry's Orientation prices it as "a pointer placement, not new text"); the simpler shape is also the evidence-backed one.
- assume the duty paragraph's operative home is the decisions.md module body; basis: the maintenance SKILL's Step 3 dispatch entry names decisions.md as the module of record, and the row's "SKILL.md Step 3" pointer predates the module dispatch split.
- assume the harvest-state vocabulary's operative byte-home is the SKILL invariant bullet, and the D-18 record gains the matching member clause so the SKILL citation ("the duty's record: docs/maintenance/operator-directives.md") stays true; basis: disk probe 2026-11-23 found no harvest clause in the directives record's D-18 entry while the SKILL bullet carries it.
- assume no shared-body forbidden-term gate covers the maintenance skill bodies in this repository; basis: scripts/ probe 2026-11-23 (only review-agents portability, byte budget, duplication, and description-length gates exist).
- assume the byte-budget gate headroom absorbs the additions without offsetting deletions; basis: measured 2026-11-23 against scripts/skill_text_budget_caps.json: decisions.md 72273/92132 bytes, SKILL.md 34328/44233 bytes, duties-core.md 10500/16599 bytes, template-authoring.md 19379/42066 bytes (r2 F6 corrected the earlier no-cap misread; the headroom conclusion is unchanged).
- assume the child-facing duty twins carry the same loop-liveness line contract and must receive the member clause with the parent surfaces; basis: review r1 finding F1 (blocking): duties-core.md's closing-report duty sentence and template-authoring.md's final step both restate the line without the harvest member, and dispatched children are the loop of record the origin row names.

Decision points requiring a grill: none remain.

## Standing constraints

- No existing clause is deleted or reworded: edits append sentences or extend the one named span with its named tail surviving byte-intact; the named clauses keep their current bytes (the D-18 exit-token recording clauses in the SKILL invariant bullet and the directives record, the harvest duty's quota-leg sentence, and every other pre-existing anchor span), the artifacts around them growing only by the prescribed appends and the one named span extension.
- All edited skill bodies stay within their byte-budget caps (scripts/skill_text_budget.py); the measured headroom in Assumptions prices the additions.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each prescribed insertion lands at exactly one pinned anchor, region-scoped and occurrence-gated (count 1 per surface).
- consistency: the five surfaces state the same compliance rule in substance: the harvest-state member is the duty's pinned compliance record and its absence from a duty cycle's closing report is the reportable defect.
- restraint: no gate, validator, refusal, or new machinery; every pre-existing anchor span keeps its count and bytes.

**Done when:**
- The five prescribed sentences exist at their pinned anchors, one occurrence each (occurrence-gated greps pass).
- The pre-existing anchor spans keep count 1 (byte-intact stop classes).
- `bash scripts/check-no-em-dash.sh added-lines --base main` exits 0.
- `bash scripts/scan-public-hygiene.sh` exits 0.
- `python3 scripts/skill_text_budget.py --check` exits 0.

**Ship when:**
- none (no external or human-owned condition; the change is repository text).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/maintenance/SKILL.md` (Task 2)
- `docs/maintenance/operator-directives.md` (Task 2)
- `agents/skills/maintenance/duties-core.md` (Task 3)
- `agents/skills/maintenance/template-authoring.md` (Task 3)

**Tests:**
- none (text-only plan; the Validation Commands block is the check surface)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/learn/**`; reason: the learn skill is untouched; the duty invokes it unchanged.
- `docs/history/prompts/**`; reason: the dispatch surface is out of this plan's scope.
- any amend-arm wording anywhere; reason: the row priced the arms and the keep arm landed; the amend disposition is recorded, not implemented.

## Validation Commands

Preamble (authoring-time execution record, 2026-11-23 against main 32bde6274, re-recorded after the r1 and r2 folds): the ten pre-existing anchor pins ran GREEN-today, each present exactly once (counts: decisions.md "never a silent skip." = 1, "Per-cycle harvest duty" = 1; SKILL.md citation span = 1, "`loop-exit:<class>`" = 1, "plus the cycle" = 1; directives "records `loop-exit:queue-empty`" = 1, "Loop-scoped pin:" = 1, "together with the armed carrier" = 1, "Loop-liveness binding" = 1; duties-core "so the no-dark-exit recording duty reaches dispatched children." = 1; template-authoring "preserve explicit stop, quota pause, context handling, and the five-hour reset successor." = 1); the block pins all ten anchors at execution time (the r2 fold added the three previously unpinned anchor counts, the two Task 2 primary-anchor presence greps, and the Task 3b old-span-absence pin, whose asserted count 0 is RED-today at count 1 and flips GREEN exactly when Task 3b lands); the six new-sentence pins are RED-today by design (each new phrase verified count 0 in its target today) and flip GREEN exactly when their tasks land; new-sentence pins use occurrence counts (`grep -oF | wc -l`), not line counts, so a same-line duplication fails the gate; the no-em-dash gate in added-lines mode is expected-vacuous until the first task commit and green after; `bash scripts/scan-public-hygiene.sh` and `python3 scripts/skill_text_budget.py --check` ran green on the current tree. Shared-body forbidden-term gate: none exists for these bodies (see Assumptions). Plan-specific validation only; the repository suite policy (focused-never-full, .ai-playbook/facts.md) owns final-boundary validation separately.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
fail() { echo "VALIDATION FAIL: $1"; exit 1; }
occ() { grep -oF -- "$2" "$1" | wc -l; }
# Task 1 pins (decisions.md duty paragraph)
grep -qF 'never a silent skip.' agents/skills/maintenance/decisions.md || fail "quota-leg tail anchor missing"
test "$(occ agents/skills/maintenance/decisions.md "The duty's pinned compliance record is the closing report's harvest-state member")" -eq 1 || fail "compliance-pointer sentence count"
test "$(occ agents/skills/maintenance/decisions.md "a duty cycle's closing report without that member is itself the reportable defect")" -eq 1 || fail "reportable-defect clause count"
# Task 2a pins (SKILL.md invariant bullet)
test "$(occ agents/skills/maintenance/SKILL.md 'pinned compliance record')" -eq 1 || fail "SKILL pin sentence count"
grep -qF "(the duty's record: docs/maintenance/operator-directives.md)" agents/skills/maintenance/SKILL.md || fail "citation span drifted"
# Task 2b pins (directives record)
test "$(occ docs/maintenance/operator-directives.md 'The line also names the cycle')" -eq 1 || fail "harvest-member sentence count"
grep -qF 'owed with the cycle id' docs/maintenance/operator-directives.md || fail "owed vocabulary missing"
# Task 3 pins (child-facing duty twins)
test "$(occ agents/skills/maintenance/duties-core.md "The line's harvest-state member")" -eq 1 || fail "duties-core member sentence count"
test "$(occ agents/skills/maintenance/duties-core.md 'pinned compliance record')" -eq 1 || fail "duties-core pin phrase count"
test "$(occ agents/skills/maintenance/template-authoring.md "with the cycle's harvest state (ran, or owed with the cycle id)")" -eq 1 || fail "template member extension count"
test "$(occ agents/skills/maintenance/template-authoring.md 'pinned compliance record')" -eq 1 || fail "template pin phrase count"
grep -qF 'Report D-18 token, exemption, and loop-liveness' agents/skills/maintenance/template-authoring.md || fail "template report-duty anchor missing"
test "$(occ agents/skills/maintenance/template-authoring.md 'Report D-18 token, exemption, and loop-liveness;')" -eq 0 || fail "member-less old span survived the Task 3b replace"
# Task 2 anchor presence (primary class anchors pinned)
grep -qF 'No dark exit (D-18)' agents/skills/maintenance/SKILL.md || fail "SKILL D-18 bullet anchor missing"
grep -qF 'Loop-liveness binding' docs/maintenance/operator-directives.md || fail "directives binding-sentence anchor missing"
# byte-intact stop classes (pre-existing anchors keep count 1)
test "$(occ agents/skills/maintenance/decisions.md 'Per-cycle harvest duty')" -eq 1 || fail "duty heading anchor drifted"
test "$(occ agents/skills/maintenance/SKILL.md 'plus the cycle')" -eq 1 || fail "SKILL harvest-state span drifted"
test "$(occ docs/maintenance/operator-directives.md 'together with the armed carrier')" -eq 1 || fail "directives carrier span drifted"
test "$(occ agents/skills/maintenance/SKILL.md '`loop-exit:<class>`')" -eq 1 || fail "SKILL exit-token span drifted"
test "$(occ docs/maintenance/operator-directives.md 'records `loop-exit:queue-empty`')" -eq 1 || fail "directives queue-empty span drifted"
test "$(occ docs/maintenance/operator-directives.md 'Loop-scoped pin:')" -eq 1 || fail "directives loop-scoped anchor drifted"
test "$(occ agents/skills/maintenance/decisions.md 'never a silent skip.')" -eq 1 || fail "quota-leg tail count drifted"
grep -qF 'so the no-dark-exit recording duty reaches dispatched children.' agents/skills/maintenance/duties-core.md || fail "duties-core closing-duty anchor drifted"
grep -qF 'preserve explicit stop, quota pause, context handling, and the five-hour reset successor.' agents/skills/maintenance/template-authoring.md || fail "template final-step tail drifted"
bash scripts/check-no-em-dash.sh added-lines --base main || fail "em-dash gate"
bash scripts/scan-public-hygiene.sh || fail "hygiene gate"
python3 scripts/skill_text_budget.py --check || fail "byte-budget gate"
```

### Task 1: pin the compliance record in the harvest duty paragraph

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `Per-cycle harvest duty` in `agents/skills/maintenance/decisions.md`

- [ ] Insert exactly one sentence after the anchor tail "the deferral recorded in `decision_reason`, never a silent skip." inside the `Per-cycle harvest duty` bullet, the quoted tail surviving byte-intact (insertion sits after the sentence terminator): " The duty's pinned compliance record is the closing report's harvest-state member (carried on the loop-liveness line: ran, or owed with the cycle id, per the maintenance SKILL's no-dark-exit invariant); a duty cycle's closing report without that member is itself the reportable defect, recorded like any closing-report defect; no gate, validator, or closeout refusal is added." [class: IMPLEMENTATION_REQUIRED]
- [ ] Verify this file's validation pins pass: the two new phrases one occurrence each; the quota-leg tail anchor keeps count 1. [class: REPOSITORY_TEST]
- [ ] Commit: `docs: pin the harvest-state member as the harvest duty's compliance record`

### Task 2: pin the member in the SKILL invariant bullet and the D-18 record

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/SKILL.md`
- `docs/maintenance/operator-directives.md`

Primary class anchors:
- `No dark exit (D-18)` in `agents/skills/maintenance/SKILL.md`
- `Loop-liveness binding` in `docs/maintenance/operator-directives.md`

- [ ] In the SKILL.md `No dark exit (D-18)` invariant bullet, insert exactly one sentence after the span "(the duty's record: docs/maintenance/operator-directives.md).": " The harvest-state member is the per-cycle harvest duty's pinned compliance record (agents/skills/maintenance/decisions.md, the Per-cycle harvest duty); a duty cycle's closing report without it is the reportable defect." [class: IMPLEMENTATION_REQUIRED]
- [ ] In the directives record's D-18 `Loop-liveness binding` sentence, insert exactly one sentence after the span "together with the armed carrier's id and fire time." and before the existing tail "Loop-scoped pin:", the named tail surviving byte-intact: " The line also names the cycle's harvest state (ran, or owed with the cycle id), the per-cycle harvest duty's pinned compliance record whose absence from a duty cycle's closing report is the reportable defect." [class: IMPLEMENTATION_REQUIRED]
- [ ] Verify both files' validation pins pass: the new phrases one occurrence each; the pre-existing anchors (`plus the cycle`, the citation span, `records \`loop-exit:queue-empty\``, `Loop-scoped pin:`, `together with the armed carrier`) keep their counts. [class: REPOSITORY_TEST]
- [ ] Commit: `docs: pin the harvest-state member in the D-18 line vocabulary`

### Task 3: pin the member in the child-facing duty twins

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/duties-core.md`
- `agents/skills/maintenance/template-authoring.md`

Primary class anchors:
- the closing-report duty sentence in `agents/skills/maintenance/duties-core.md` (the paragraph ending "so the no-dark-exit recording duty reaches dispatched children.")
- the FINAL STEP paragraph in `agents/skills/maintenance/template-authoring.md`

- [ ] In the duties-core.md closing-report duty sentence's paragraph, append exactly one sentence after the anchor tail "so the no-dark-exit recording duty reaches dispatched children.", the quoted tail surviving byte-intact: " The line's harvest-state member, ran, or owed with the cycle id, is the per-cycle harvest duty's pinned compliance record; a duty cycle's closing report without it is the reportable defect." [class: IMPLEMENTATION_REQUIRED]
- [ ] In the template-authoring.md FINAL STEP paragraph, replace the exact span "Report D-18 token, exemption, and loop-liveness;" with "Report D-18 token, exemption, and loop-liveness with the cycle's harvest state (ran, or owed with the cycle id), the per-cycle harvest duty's pinned compliance record;" and the exact tail "preserve explicit stop, quota pause, context handling, and the five-hour reset successor." survives byte-intact after it. [class: IMPLEMENTATION_REQUIRED]
- [ ] Verify both files' validation pins pass: the new phrases one occurrence each; the anchors `so the no-dark-exit recording duty reaches dispatched children.` and `preserve explicit stop, quota pause, context handling, and the five-hour reset successor.` keep count 1; `Report D-18 token, exemption, and loop-liveness` remains present. [class: REPOSITORY_TEST]
- [ ] Commit: `docs: pin the harvest-state member in the child duty twins`
