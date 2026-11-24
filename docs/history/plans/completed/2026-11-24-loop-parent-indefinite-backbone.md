# Plan: Loop parent indefinite backbone

Backlog origin: docs/history/backlog/2026-11-24-loop-parent-indefinite-backbone.md
Driving force: automation + simplicity
Surface: agents/skills/maintenance/zcode-recurring-recipe.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/duties-core.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/state-file.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/CHANGELOG.md, agents/skills/maintenance/templates-CHANGELOG.md, scripts/test_maintenance_d17_continuation_scenarios.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-loop-parent-indefinite-backbone-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3.5h total, largest task 1h
Executed: yes (8372a0510)

## Terms

- backbone carrier: the standing recurring parent automation (the recipe's fallback cadence `15 */2 * * *`) armed once from any create-capable surface and left armed; the loop's steady-state continuation form.
- create-capable surface: any session or page that holds the automation-create primitive: a fresh chat, an interactive session, or the operator's automation page.
- verify-first re-arm: the re-arm discipline where a fired or touching session verifies the parent by the recognition rule before any mutation, mutates only on the create-needed path, and parks with named discharge actors when its toolset cannot arm.
- recognition rule: title plus prompt opening with the resolved repository root in the prompt, the recipe's ENABLED-match test.
- reduced toolset: a session whose automation primitives are the listing and the self-pause action only (the witnessed automation-born shape on this runtime).
- self-pause action: the one automation mutation an automation-born session still holds: pausing the task that started it.
- discharge actor: the operator's automation page and any fresh chat; the named parties able to discharge a parked restore intent.
- parent-fired session: a session whose own spawner record is the recognition-matched parent carrier.
- empty-queue termination: the loop's own exit: a parent-fired session with every eligible queue empty pauses the parent and records the pause, so "until no tasks" is a deliberate stop rather than a lost carrier.
- standing-parent carve-out: the dispatch-ladder fence that never deletes a live recurring recognition match recorded as `parent_automation_id` to make dispatch room.
- automation-born cap: the runtime refusal binding a session to one armed created automation; deleting the bound armed record lifts it in the same session.
- pending_rearm / rearm_note: the state file's parked restore intent and refusal record, per the state-file field paragraphs.
- park-path pairing rule: the intent record and its payload copy written as one paired write, always before the memory note.
- HOST CAVEAT: the recipe's verifiable-echo discipline; a recycling mutation whose echo is not verifiably the intended form is a refusal.
- ownership allowlist: the recipe's delete fence; only ids the session's own lineage state file records are deletable.
- decision-first recording / one-recorded-mutation carve-out: the dispatch-discipline recording and bounded-emission rules (agents/skills/maintenance/zcode-dispatch-ladder.md).
- D-17 / D-18: the operator directives on continuation and dark exits (docs/maintenance/operator-directives.md); referenced, never edited here.

## Why

The scheduler loop's continuation assumes every fired session holds automation-create primitives, but this runtime's automation-born sessions hold the listing and the self-pause action only, so every named restoration form fails silently and the loop runs only while operator-asked one-shots keep arriving. The operator directed the indefinite-continuation design (answered question file), and this plan lands it: one standing recurring carrier, verify-first re-arm, named discharge actors, and an empty-queue self-pause exit.

## Gist & Examples

TLDR: the loop's continuation stops depending on which session happens to hold automation-create primitives, replaced by one standing recurring parent carrier, verify-first re-arm, named discharge actors on every park, and an empty-queue self-pause exit, per the operator's indefinite-operation direction.

Before: the parent went absent 2026-11-23T04:55Z; two restore parks stood undischarged because no session in the window held create primitives; two plan-lane and seven exec-lane entries queued with no owning carrier; twin 00:14Z author sessions dry-exited with hours of allowance left; the recipe sentence "no arming path may end with the loop dark" had no satisfiable path for any session the loop itself fires.

After: a create-capable surface (a fresh chat or the operator's automation page) arms the recurring backbone once; every fired session verifies it by the recognition rule and mutates nothing while it lives; a dark parent parks the restore intent with its payload copy and a park note naming the discharge actors; the update-primitive route documents its unavailable-primitive disposition; an empty-queue parent-fired session pauses the parent itself, so the loop ends when the work ends; quota-wall lane continuation stays with the answered sibling entry, referenced not restated.

Removals and simplifications (the entry's payload requirement, per design arm): (a) removes the per-turn create-armed one-shot chain as the loop-continuation backbone and its silent create-first failure modes; (b) removes the create, update, and delete attempts a reduced-toolset session cannot perform, replacing them with verify-and-park as the sanctioned terminal; (c) removes the implied-primitive assumption in the lingered-spawner reactivation route; (d) removes the lost-carrier-at-empty-queue shape (the loop now ends itself deliberately); the dispatch-ladder standing-parent carve-out removes the surrender delete that recreated the witnessed dark chain whenever the surrendered parent's child could not re-arm.

Edge cases: a paused parent record left present (disabled, recurring) is the deliberate-pause shape, distinct from the gone-record darkness that D-18 routes, and its re-arm-after-pause consumes the paused record (delete per the ownership allowlist, already-gone is success, or a verified in-place re-enable under the HOST CAVEAT) so the pause/re-arm cycle stays slot-neutral against the runtime's retained-task limit; pausing is refused when a live pending child or an armed child needs the parent as its re-arm spawner; a fresh chat that must dispatch a clocked child keeps the existing direct-create path (never bound, never capped); the occupied-lane retry one-shot and reset-anchored successor keep their pinned one-shot shapes; the launchd resume carrier recipe and the watchdog backstop are unchanged.

## Outcome

The maintenance loop runs indefinitely without operator asks: continuation no longer depends on per-session create primitives.

- A create-capable surface arms one recurring backbone carrier once, and every later fired session verifies rather than re-creates it.
- A reduced-toolset session's park names the parties able to discharge it, so a standing park is mechanically recoverable instead of stranded.
- The loop ends itself at empty queues by pausing the parent with the recorded reason, instead of dying silently when a carrier is lost.
- Gate delta: adds the verify-first re-arm arm, the discharge-actor naming requirement on park notes, the empty-queue self-pause arm with its `parent-paused-empty-queue` notes[] record class, and the standing-parent dispatch fence; removes the turn-start duty's unconditional spawner delete, the reduced-toolset create-first attempts, and the per-turn one-shot successor as the continuation backbone. Net growth is priced by the operator's answered question (docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md), the admission witness per the Machinery admission protocol; review 2027-02-21.

Follow-up disposition: the two standing parks (docs/tmp/future-plan-prompts-2026-11-23-rearm.md and docs/tmp/future-plan-prompts-2026-11-24-rearm.md) discharge through the named actors at runtime, never as repo text; the sibling quota-wall lane continuation lands through docs/history/prompts/plan/2026-11-24-quota-pause-self-resume-arm.md as its own plan.

## Assumptions

- assume the backbone form is the recurring fallback cadence; basis: the entry's design content (a) and the operator's answer.
- assume the empty-queue pause record rides the existing notes[] incident-record shape with a structured prefix, following the `one-shot-fire-outcome|` precedent; basis: state-file.md, no schema-version change.
- assume the discharge actors are the operator's automation page and any fresh chat; basis: the answered question file's option 1 wording and the entry's design content (b).
- assume the dispatch ladder keeps the delete-plus-create path for the create-needed re-arm leg and its own lingered-spawner deletes while never deleting a live recurring recognition match for dispatch room; basis: the witnessed chain in the origin row.
- assume agents/skills/maintenance/SKILL.md takes one minimal alignment edit only: the Step 0 turn-start bullet's delete-first mechanics restatement is reworded to by-name delegation of the restructured overlay duty, with every other SKILL.md paragraph untouched (the sibling quota-pause entry's surface stays theirs); basis: the r1 review verified the Step 0 restatement matches the retired recipe wording, and within the edited bullet the d17 fixture's STEP_ZERO pin carries only the "turn-start carrier re-arm" anchor token (the pin's six other STEP_ZERO tokens live in the frozen Capability gap bullet, which the edit leaves untouched), so the rewording stays fixture-safe.
- assume docs/tmp rearm payload copies under docs/tmp/ are gitignored scratch; basis: the origin row's record of the parks as untracked scratch.

Decision points requiring a grill: backbone carrier form: resolved by the operator's 2026-11-24 answer in docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md (affects the recipe cadence bullet); park discharge actor naming: same answer, design content (b) of the plan-lane entry (affects duties-core.md, zcode-dispatch-ladder.md rung 4, state-file.md field paragraphs); empty-queue termination arm: same answer pricing the bounded repeating-fire cost (affects zcode-recurring-recipe.md, both templates, state-file.md notes[] record).

## Standing constraints

- Runtime overlay files carry byte-verbatim module contracts: rewrites stay inside the named bullets and never move clauses between contracts.
- Frozen-span fixtures gate these files: any reworded span a fixture quotes is reconciled beside its provenance comment in the same change, never silently reworded (user-level lessons #453 and #454).
- No new state-file field and no schema-version change; additive notes[] records only.
- Every edited file stays em-dash-free in its added lines; the public hygiene scan passes before landing.
- Ownership allowlist, HOST CAVEAT, loop guard, decision-first recording, and the one-recorded-mutation carve-out keep their semantics; edits reference, never restate, them.

## Evaluation Criteria

**Quality dimensions:**
- correctness: given a reduced-toolset session (listing and self-pause only), the recipe, duties-core, ladder, and both templates each name its sanctioned path (verify, park with named discharge actors, or self-pause at empty queues) with no step implying an absent primitive
- consistency: every park write site (duties-core step 4, ladder rung 4, recipe loop guard) names the discharge actors; no stale reference to the retired unconditional spawner delete remains in the overlay
- maintainability: no new state field; the pause record rides notes[]; the d17 fixture's pinned spans survive or are reconciled beside their provenance comment

**Done when:**
- the edited surfaces carry the five design arms, each verified by its Validation Commands grep
- the three focused suites pass: test_maintenance_d17_continuation_scenarios.py, test_quota_wall_doctrine.py, test_rearm_on_touch.py
- the em-dash added-lines gate over the touched files passes against main
- the public hygiene scan passes (exit 0)

**Ship when:**
- the operator or any fresh chat arms the backbone carrier once per the recipe (operations follow-up, evidence owner: the operator; closure: an ENABLED recognition match listed)
- the two standing parks discharge through the named actors (operations follow-up)
- admission review 2027-02-21 re-reads the net-growth pricing (operations follow-up)

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 1, Task 4)
- `agents/skills/maintenance/duties-core.md` (Task 2)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 3)
- `agents/skills/maintenance/template-authoring.md` (Task 4)
- `agents/skills/maintenance/template-execution.md` (Task 4)
- `agents/skills/maintenance/state-file.md` (Task 5)
- `agents/skills/maintenance/SKILL.md` (Task 1, the Step 0 turn-start bullet only; all other paragraphs frozen)
- `agents/skills/maintenance/CHANGELOG.md` (Task 6, ledger entry)
- `agents/skills/maintenance/templates-CHANGELOG.md` (Task 6, ledger entry)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (Task 6, reconcile-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/SKILL.md` beyond the Task 1 Step 0 turn-start bullet; reason: runtime-agnostic router whose other references stay accurate, and it is the sibling quota-pause entry's surface
- `docs/maintenance/operator-directives.md`; reason: D-17/D-18 records are operator-owned and only referenced here

## Validation Commands

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# Task 1: backbone form and verify-first re-arm in the recipe (each obligation its own dedicated grep)
grep -qF "armed once from any create-capable surface" agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: backbone arming surface missing"; exit 1; }
grep -qF "verify-first re-arm" agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: verify-first re-arm missing in recipe"; exit 1; }
grep -qF "documented unavailable-primitive disposition" agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: reactivation route disposition missing"; exit 1; }
if grep -qF "deletes its own spawner record whatever its form" agents/skills/maintenance/zcode-recurring-recipe.md; then echo "FAIL: retired unconditional spawner delete still present in recipe"; exit 1; fi
grep -qF "automation page and any fresh chat" agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: discharge actors missing in recipe"; exit 1; }

# Task 2: duties-core verify-first and named actors
grep -qF "verify-first re-arm" agents/skills/maintenance/duties-core.md || { echo "FAIL: verify-first re-arm missing in duties-core"; exit 1; }
grep -qF "automation page and any fresh chat" agents/skills/maintenance/duties-core.md || { echo "FAIL: discharge actors missing in duties-core"; exit 1; }

# Task 3: ladder standing-parent carve-out and named actors
grep -qF "never deleted by a dispatch leg" agents/skills/maintenance/zcode-dispatch-ladder.md || { echo "FAIL: standing-parent carve-out missing"; exit 1; }
grep -qF "automation page and any fresh chat" agents/skills/maintenance/zcode-dispatch-ladder.md || { echo "FAIL: discharge actors missing in ladder"; exit 1; }

# Task 4: empty-queue self-pause arm in recipe and both templates
for f in agents/skills/maintenance/zcode-recurring-recipe.md agents/skills/maintenance/template-authoring.md agents/skills/maintenance/template-execution.md; do
  test -f "$f" || { echo "FAIL: missing $f"; exit 1; }
  grep -qF "parent-paused-empty-queue" "$f" || { echo "FAIL: self-pause record missing in $f"; exit 1; }
done

# Task 5: state-file pause record and field-paragraph alignment
grep -qF "parent-paused-empty-queue" agents/skills/maintenance/state-file.md || { echo "FAIL: pause record shape missing in state-file"; exit 1; }
grep -qF "automation page and any fresh chat" agents/skills/maintenance/state-file.md || { echo "FAIL: discharge actors missing in state-file"; exit 1; }

# Focused suites (the repository's focused-never-full policy; interpreter per extension)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_rearm_on_touch.py -q

# Text gates
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

Authoring-time outcomes (rule 29 record, re-run at execution): the 13 obligation greps are RED-today by design (each pins a phrase its task introduces; all 13 verified zero-occurrence in their target files at authoring time by the r1 panel). The single forbidden-form check is RED-today: the retired phrase occurs once today in the recipe, and the check flips GREEN exactly when Task 1 removes it. Task 6's stale-shape sweep has no forbidden forms until the shapes are retired. The byte-budget gate is blocking (promoted 2026-11-10): any file this plan grows past its ceiling requires same-change equivalent-byte deletions; state-file.md already prints advisory pilot-over lines, so the gate watches Tasks 4 and 5 growth. The suites, text gates, and the pre-round check run after the last plan write and their outcomes are recorded in the execution manifest, not predicted here. The pinned phrases deliberately avoid possessive apostrophes so single-quoted shell patterns stay syntax-safe (rule 22).

### Task 1: Backbone form and verify-first re-arm in the recipe

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-recurring-recipe.md`
- `agents/skills/maintenance/SKILL.md`

Primary class anchors:
- `Recurring automation recipe` in `agents/skills/maintenance/zcode-recurring-recipe.md`
- `turn-start carrier re-arm` in `agents/skills/maintenance/SKILL.md`

- [x] Cadence bullet: name the backbone carrier as the steady-state loop carrier: the recurring fallback carrier armed once from any create-capable surface (a fresh chat or the operator's automation page), recorded in the state file with the recurring form; retire the per-turn quota-aligned one-shot successor as the loop-continuation mechanism (the quota leg keeps governing the turn's own work; the one-shot shape itself survives for clocked children from fresh chats and the pinned occupied-lane retry and reset-anchored successor duties) [class: IMPLEMENTATION_REQUIRED] [receipt: pins present in recipe post-fix; HEAD 7a7f98c37]
- [x] Cadence bullet: give the binding sentence its satisfiable path: verify-first re-arm, named discharge actors, and the empty-queue self-pause, so "no arming path may end with the loop dark" holds for a listing-and-self-pause toolset [class: IMPLEMENTATION_REQUIRED] [receipt: satisfiable-path sentence landed; grep pins green]
- [x] Turn-start carrier re-arm duty: restructure to verify-first: verify the parent by the recognition rule with the listing the session holds; a live ENABLED match records or adopts the id beside the recurring form and the next fire time, clears `parent_absent_since` and stale parks per the existing clearer lists, and stops without mutating the live parent; the spawner delete shrinks to the create-needed path (parent dark, session create-capable, cap-bound), removing the unconditional delete-first shape [class: IMPLEMENTATION_REQUIRED] [receipt: verify-first restructure in recipe turn-start bullet; r2 clean]
- [x] Turn-start carrier re-arm duty: on a dark parent and a reduced toolset, park `pending_rearm` with its payload copy per the park-path pairing rule and write a `rearm_note` naming the discharge actors (the operator's automation page and any fresh chat), the sanctioned terminal instead of a failed create attempt [class: IMPLEMENTATION_REQUIRED] [receipt: park terminal + discharge actors named; safety witness 2 argued in implement log]
- [x] Re-arm hygiene bullet: retire the surrender sentence's model text ("The parent may also be intentionally absent while a child is in flight: the dispatch ladder surrenders the parent slot to the child"), replacing it with the standing-parent framing: the parent stays armed beside children; a dark parent beside a live child is darkness per D-18, not expected oscillation (the duties-core step 1 child-form arm keeps its date-tagged migration-compat status and stays as historical-compat text) [class: IMPLEMENTATION_REQUIRED] [receipt: standing-parent framing landed; r1 F2 + r2 F1 folded]
- [x] Lingered-spawner reactivation re-arm: add the documented unavailable-primitive disposition: the update primitive is prechecked first and its absence routes to verify-first and the park path, never to an emitted update call [class: IMPLEMENTATION_REQUIRED] [receipt: precheck + unavailable-primitive disposition landed]
- [x] Escalation-note recovery duty: park and memory notes name the discharge actors beside the payload copy path and the recipe pointer [class: IMPLEMENTATION_REQUIRED] [receipt: discharge actors in escalation-note duty]
- [x] SKILL.md Step 0 turn-start bullet only: replace the delete-first mechanics restatement with by-name delegation to the restructured overlay duty (the overlay owns the verify-first ordering, the create-needed delete path, the cadence rule, and the ownership allowlist for every automation delete here), keeping the classified-darkness arming sentence byte-intact; within the edited bullet the d17 fixture's STEP_ZERO pin carries only the "turn-start carrier re-arm" anchor token (its other six tokens live in the frozen Capability gap bullet), so the rewording stays fixture-safe [class: IMPLEMENTATION_REQUIRED] [receipt: single-hunk bullet delegation; anchor token kept; classified-darkness sentence byte-identical]
- [x] Safety witness: given a live recurring recognition match recorded as `parent_automation_id`, expects the turn-start duty to emit no delete and no create against it (the verify path stops after the recording edit) [class: IMPLEMENTATION_REQUIRED] [receipt: witness argued in implement log (verify path stops after recording edit)]
- [x] Safety witness: given a dark parent and a listing-and-self-pause toolset, expects the duty to end with a standing `pending_rearm` whose note names the discharge actors, never with a failed create emission [class: IMPLEMENTATION_REQUIRED] [receipt: witness argued in implement log (park terminal, no create emission)]
- [x] Run the Task 1 grep set from Validation Commands against the edited file; expect the backbone pins GREEN and the retired-shape forbidden check GREEN after the edit [class: REPOSITORY_TEST] [receipt: grep set 5/5 GREEN post-fix (parent re-run); forbidden phrase absent]
- [x] Commit: `skills: loop parent backbone form and verify-first re-arm in the recipe` [receipt: boundary commit executed at Step 1.4 (this tick lands inside it)]

### Task 2: duties-core FIRST ACTION verify-first restructure

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/duties-core.md`

Primary class anchors:
- `FIRST ACTION` in `agents/skills/maintenance/duties-core.md`

- [x] Restructure the FIRST ACTION steps to verify-first: the recognition-rule verification (the listing the session holds) precedes any create, update, or delete decision; a live parent is recorded or adopted beside the recurring form and never deleted or reshaped by this duty; keep the HOST CAVEAT, ownership allowlist, prechecks, decision-first recording, loop guard, one-recorded-mutation carve-out, and the `pending_rearm` pairing exactly [class: IMPLEMENTATION_REQUIRED] [receipt: verify-first restructure landed, 7 frozen clause families byte-identical; r1 F2/F3 carve-outs folded]
- [x] A reduced-toolset session with a dark parent parks `pending_rearm` plus its payload copy and writes the `rearm_note` naming the discharge actors (the operator's automation page and any fresh chat) as the sanctioned terminal; the create and recycle legs keep their prechecks so no step emits a call the toolset lacks [class: IMPLEMENTATION_REQUIRED] [receipt: park terminal + discharge-actor rearm_note landed; safety witness argued in implement log]
- [x] Keep the phrase "re-arm per the recipe" and the FIRST ACTION anchor byte-present in duties-core.md as prose hygiene; note the d17 fixture pins those two tokens in template-authoring.md (its `authoring_child_rearm` site reads the AUTHORING file), so the fixture-relevant surface is Task 4's edit, whose FINAL STEP and DRY-EXIT changes leave the pinned template line untouched [class: IMPLEMENTATION_REQUIRED] [receipt: both tokens byte-present (parent re-run); fixture reads template-authoring.md only]
- [x] Safety witness: given the witnessed reduced toolset, expects no step in the duty to name a create, update, or delete emission before its precheck, and the park terminal to be reachable without any mutation [class: IMPLEMENTATION_REQUIRED] [receipt: witness argued in implement log (no emission before precheck; park reachable with zero mutations)]
- [x] Run the Task 2 grep set from Validation Commands; expect GREEN [class: REPOSITORY_TEST] [receipt: grep set 2/2 GREEN post-fix (parent re-run)]
- [x] Commit: `skills: duties-core first action verifies the loop parent before any mutation` [receipt: boundary commit executed at Step 1.4 (this tick lands inside it)]

### Task 3: dispatch ladder standing-parent carve-out and named parks

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`

Primary class anchors:
- `Child dispatch ladder` in `agents/skills/maintenance/zcode-dispatch-ladder.md`

- [x] Ladder step 2: add the standing-parent carve-out: a live recurring recognition match recorded as `parent_automation_id` is never deleted by a dispatch leg; an automation-born session bound to it dispatches children through the cap-free legs (the idle-time `OffPeakCreate` leg, the in-session leg) or parks with the resume-carrier pairing, and the delete-plus-create path keeps serving the create-needed re-arm leg and the session's own lingered-record deletes only [class: IMPLEMENTATION_REQUIRED] [receipt: carve-out landed; r1 F1 operator-surface fence folded; r2 F3 pointer fixed]
- [x] Rung 4 (reduced-toolset terminal): the park note names the discharge actors (the operator's automation page and any fresh chat) beside the missing primitives; the memory-index line carries the same naming [class: IMPLEMENTATION_REQUIRED] [receipt: discharge actors in rung 4 park note + memory-index line]
- [x] Safety witness: given the standing backbone and a bound session needing to dispatch a child, expects no ladder leg to emit a delete against the live parent record (the idle and in-session legs serve the dispatch) [class: IMPLEMENTATION_REQUIRED] [receipt: witness argued in implement log; r2 re-review verified no leg deletes the live parent]
- [x] Run the Task 3 grep set from Validation Commands; expect GREEN; confirm the `Dispatch discipline and loop stand-down` bullet head the quota-wall fixture pins stays byte-present [class: REPOSITORY_TEST] [receipt: grep set 2/2 GREEN post-fix (parent re-run); bullet head count 1; quota-wall fixture suite 27 passed (r2 worker)]
- [x] Commit: `skills: dispatch ladder never surrenders the standing loop parent` [receipt: boundary commit executed at Step 1.4 (this tick lands inside it)]

### Task 4: empty-queue self-pause arm in recipe and templates

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-recurring-recipe.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`

Primary class anchors:
- `Recurring automation recipe` in `agents/skills/maintenance/zcode-recurring-recipe.md`
- `FINAL STEP` in `agents/skills/maintenance/template-authoring.md`
- `FINAL STEP` in `agents/skills/maintenance/template-execution.md`

- [x] Recipe: add the empty-queue termination bullet: a parent-fired session whose eligible queues are all empty at its dry boundary, holding the self-pause action with no live pending `children[]` entry and no armed child in the checked child sets (the automation listing plus the idle-task listing via `OffPeakList` when the session holds it; a session holding only the automation listing relies on the entry conjunct, which the fleet's six-hour stalled-child model bounds), pauses the parent with the self-pause action and records the pause as a `parent-paused-empty-queue` notes[] entry (automation id, timestamp, queue depths) in the same targeted-edit discipline; a touching session reads the pause record as the absence explanation rather than unexplained darkness and, on observing dispatchable work, re-arms per the recipe while consuming the paused record as part of the re-arm (delete the state-recorded paused id per the ownership allowlist, already-gone is success, or re-enable it in place through a verified update under the HOST CAVEAT), recording the disposition beside the pause note so the pause/re-arm cycle is slot-neutral against the retained-task limit; a touching session that cannot arm parks with the named discharge actors; a paused record left present awaiting work is distinct from the gone-record darkness D-18 routes [class: IMPLEMENTATION_REQUIRED] [receipt: additive bullet landed (pause conditions, notes[] record, consume semantics, slot-neutrality, cannot-arm park, darkness distinction); r1 F2 gloss folded]
- [x] template-authoring.md FINAL STEP and DRY-EXIT SELF-SERVE DUTY: the empty-queue stop gains the self-pause arm scoped exactly as the recipe bullet (parent-fired, self-pause held, no live child); the dark-scheduler D-18 routing and the D-17 quota-pause preservation stay byte-unchanged [class: IMPLEMENTATION_REQUIRED] [receipt: self-pause arm landed scoped as the recipe bullet; D-18 routing + D-17 preservation byte-unchanged (verified by review)]
- [x] template-execution.md FINAL STEP: the same arm, scoped identically; the existing sentence "The empty-queue stop fires only when the scheduler parent's listing is healthy" gains the paused-record distinction without losing its D-18 dark routing [class: IMPLEMENTATION_REQUIRED] [receipt: arm + paused-record distinction landed; arm sentence byte-identical to authoring (review-verified)]
- [x] template-execution.md ZCODE SUCCESSOR DISPATCH: scope the reshape and fallback legs to the session's own lingered workload record (child one-shot, lingered completed), binding the live recurring standing parent out per Task 3's carve-out vocabulary: a bound standing parent is never reshaped or deleted to chain; the successor arms through the cap-free legs or parks with the resume-carrier pairing, mirroring rung 4; the "the re-armed parent this session created" span is retired with the surrender model [class: IMPLEMENTATION_REQUIRED] [receipt: legs rescoped to own lingered workload record; standing parent bound out; retired span deleted (review-verified unreachable)]
- [x] Safety witness: given a live pending child entry or an armed child in the listing, expects the self-pause arm to refuse the pause (the fleet keeps its re-arm spawner) [class: IMPLEMENTATION_REQUIRED] [receipt: witness argued in implement log (refusal conjuncts checkable by the named actor)]
- [x] Run the Task 4 loop from Validation Commands over the three files; expect GREEN [class: REPOSITORY_TEST] [receipt: validation loop GREEN over 3 files (parent re-run)]
- [x] Commit: `skills: empty-queue dry exits pause the loop parent with a recorded reason` [receipt: boundary commit executed at Step 1.4 (this tick lands inside it)]

### Task 5: state-file field paragraphs

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/state-file.md`

Primary class anchors:
- `pending_rearm` in `agents/skills/maintenance/state-file.md`
- `rearm_note` in `agents/skills/maintenance/state-file.md`

- [x] `pending_rearm` paragraph: the note member names the discharge actors (the operator's automation page and any fresh chat) when the park stands on primitive absence; writer and clearer lists unchanged [class: IMPLEMENTATION_REQUIRED] [receipt: note-member sentence landed; writers/clearers byte-unchanged (review-verified)]
- [x] `notes[]` documentation: the `parent-paused-empty-queue` structured record shape (automation id, timestamp, queue depths, and the later disposition suffix recording the consuming re-arm's delete-or-re-enable outcome), additive record class, no new field, no schema bump [class: IMPLEMENTATION_REQUIRED] [receipt: record shape landed byte-identical to the recipe producer bullet; additive, no schema bump]
- [x] `parent_automation_form` and `next_turn_at` paragraphs: the verify path's recording edit (id beside the recurring form and the next fire time) joins the writers lists [class: IMPLEMENTATION_REQUIRED] [receipt: both writers lists joined; r1 F-2 antecedent re-anchored]
- [x] `parent_absent_since` paragraph: relabel the absence explanation "expected surrender (record oscillation child form)" to the standing-parent model: a live pending entry still explains the absence while it lives; the surrender label is retired, and a dark parent beside a live child classifies per D-18 with the pause record as the deliberate-pause witness [class: IMPLEMENTATION_REQUIRED] [receipt: surrender label retired via negation; D-18 + pause-record witness landed]
- [x] Human check paragraph: reword the sentence teaching that the dispatch ladder intentionally leaves the parent absent while a child is armed to the standing-parent model: the backbone stays armed beside children; absent-beside-child classifies per D-18 and the pause record, with the automated finders and the six-hour bound unchanged [class: IMPLEMENTATION_REQUIRED] [receipt: standing-parent model landed; finders + six-hour bound byte-unchanged (review-verified)]
- [x] Run the Task 5 grep set from Validation Commands; expect GREEN [class: REPOSITORY_TEST] [receipt: grep set 2/2 GREEN post-fix (parent re-run)]
- [x] Commit: `skills: state file carries the pause record and named discharge actors` [receipt: boundary commit executed at Step 1.4 (this tick lands inside it)]

### Task 6: pin reconciliation and validation battery

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_maintenance_d17_continuation_scenarios.py` (reconcile-only)
- `agents/skills/maintenance/CHANGELOG.md`
- `agents/skills/maintenance/templates-CHANGELOG.md`

Primary class anchors:
- `authoring_child_rearm` in `scripts/test_maintenance_d17_continuation_scenarios.py`

- [x] Grep every focused fixture for literals the Tasks 1-5 edits touch (known pins: the d17 fixture's `("FIRST ACTION", "re-arm per the recipe")` sites in template-authoring.md and its STEP_ZERO "turn-start carrier re-arm" token in SKILL.md, and the quota-wall fixture's `Dispatch discipline and loop stand-down` bullet head in the ladder); reconcile each beside its provenance comment in the same change, never silently [class: REPOSITORY_TEST] [receipt: zero fixture edits needed (all pins byte-present, verified by r1 review); d17/quota-wall suites green]
- [x] Append the revision entry to agents/skills/maintenance/CHANGELOG.md (newest-first under `## Revisions`, the per-plan entry shape) naming this plan and the backbone restructure; append the matching deviation entry to agents/skills/maintenance/templates-CHANGELOG.md for the two blueprint FINAL STEP changes [class: IMPLEMENTATION_REQUIRED] [receipt: entry landed (+ compressed 3 old entries same-change for the ceiling, facts home-verified); F1 clause folded]
- [x] Run the three focused suites from Validation Commands; expect GREEN [class: REPOSITORY_TEST] [receipt: d17 12+14subtests, quota-wall 27, rearm-on-touch 26 - all GREEN (worker battery + review re-run of d17)]
- [x] Run the em-dash added-lines gate, the public hygiene scan, and the byte-budget gate; expect exit 0 on all three [class: REPOSITORY_TEST] [receipt: all three exit 0 (parent re-run of budget gate; worker battery for the other two)]
- [x] Sweep the overlay for stale references to the retired shapes: the unconditional turn-start spawner delete, the per-turn one-shot continuation backbone, and the dispatch-time surrender delete of the standing parent; expect zero hits outside historical prose and the date-tagged migration-compat arm [class: REPOSITORY_TEST] [receipt: zero live hits; 2 out-of-sweep scripts/ observations reported, adjudicated not causally tied]
- [x] Commit: `test: reconcile maintenance continuation fixtures with the backbone re-arm` [receipt: boundary commit executed at Step 1.4 (this tick lands inside it)]

## Documentation Impact Assessment

No docs/ surface changes: the operative homes are the overlay and template files this plan edits; docs/maintenance/development_lessons.md is not a routed home for design content and docs/history/ is append-only peer record space. README.md catalogs skills, not duty text.

## Disposition of question file

Resolution: operator. The operator answered docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md (option 1: the loop ends exactly when the work ends - one standing recurring backbone carrier armed once from a create-capable surface, verify-first re-arm, named discharge actors on every park, and the empty-queue self-pause exit). The question file's `for:` list is emptied and the file deleted in this archive commit; the executed work's pre-squash branch tip is 8372a0510 (exec/loop-parent-indefinite-backbone-t1).
