# Plan: Indefinite operation carrier composition

Backlog origins (scope of record):
- docs/history/backlog/2026-12-04-carrier-payload-composition-defeats-indefinite-operation.md
- docs/history/backlog/2026-12-04-occupied-pick-boundary-idles-window-no-follow-on.md
Driving force: automation + efficiency
Surface: AGENTS.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/zcode-dispatch-ladder.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md
Plan review record: the review series .ai-playbook/reviews/2026-12-04-plan-review-indefinite-operation-carrier-composition-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 0.5h
Executed: yes (bf929116a)

## Terms

- arming composition: the step that turns a schedule ask into the armed payload; its operative authority is the ladder's arming-time composition duty, which this plan subordinates to the verb contract bullet.
- loop carve-out: the exception that keeps the loop's own re-arm, successor, and quota-pause duties callable under an automation-prohibition clause.
- occupied pick exit: the stop a pick takes when every reachable candidate is claim-held by a live exec/*, plan/*, or fix/* branch or worktree.
- explicit full-stop order: operator wording whose own text orders the session to stop working as a session boundary; the binding family is mechanical: ordinal stop orders and continuation-refusal wording bind.
- ordinal stop order: wording ordering a stop after a counted number of picks ("stop after the first", "stop after the Nth pick"); it binds as a session boundary.
- continuation-refusal wording: wording refusing further work ("do not continue", "do not arm successors"); it binds as a session boundary.
- completion-frame stop: wording stopping at a unit's completion ("stop when it has landed", "stop when landed"); it lands report-only at its unit boundary.
- dry-stop clause: wording stopping on an empty candidate set ("if no plan is dispatchable, stop with a report"); it lands report-only.
- counted-unit wording: an ask's phrase stating how many units the operator expects, with or without ceiling tokens (for example "exec 1 plan", "at most 1 plan"); it names a report expectation, never a session boundary.
- report expectation: the ask's stated count used as the closing report's comparison point beside the operator's original words; never a hard cap.
- claim-release horizon: the follow-on proposal's fire-time figure, the Occupied-lane chaining duty's fit-tested slot at the origin row's named release figure of about 30 minutes.
- warning-only: the machinery admission posture that records and reports a decision without performing its mutating action; promotion requires the first true catch and lands as a recorded promotion of the arm's text, never as a payload-side trigger.

## Why

Hand-armed carriers compose the operator's habitual unit counts as hard caps and carry a blanket automation prohibition, so every exit leaves the loop unable to arm its successor and five-hour windows die after one unit or none. The arming composition needs one superseded classification and the occupied pick needs one bounded follow-on.

## Gist & Examples

TLDR: schedule asks arm indefinite payloads by default and the occupied pick exit gains a warning-only follow-on, so hand-armed carriers stop dying at a stated unit count, for automation and efficiency.

Before: the ask "exec 1 plan, stop when it has landed" composes as a hard unit cap (ceiling token) beside the boilerplate prohibition "Never create, schedule, patch, or delete automations"; the 2026-12-04 08:45 carrier stood down about one minute into a fresh five-hour window with all five open plans claim-held and armed nothing.

After: the same ask arms a payload with no unit cap whose stop clauses land report-only at their unit boundaries and whose prohibition carves out the loop's own duties; an occupied pick records one proposed follow-on one-shot mirroring the Occupied-lane chaining duty's arm shape, warning-only until a landing promotes the text.

Edge cases: an explicit full-stop order (an ordinal stop order or continuation-refusal wording) still binds; the fleet cap, the reset-anchored wall successor, and the D-18 exit tokens stay unchanged; the proposal's payload re-derives claims from disk at fire and stands down when a peer landed or nothing freed; an ask carrying both a count phrase and a binding stop phrase composes by the mechanical family, never by inference.

## Outcome

Aim: hand-armed carrier sessions work the eligible set until it is empty or the five-hour wall, with every exit armed or exempted.

- A schedule ask without an explicit full-stop order arms an uncapped payload; its counted-unit wording lands in the closing report beside the operator's original words.
- The composed payload's automation prohibition scopes to non-loop automations through the loop carve-out, so re-arm, successor, and quota-pause duties stay callable.
- An occupied pick exit records a warning-only follow-on proposal naming the Occupied-lane chaining duty's fit-tested slot; promotion lands as a recorded text promotion after the first true catch.

Gate delta: +1 warning-only arming decision (the occupied-pick follow-on proposal mirroring the Occupied-lane chaining duty's arm shape; admission witness: docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md beside the two origin rows; expected catch: every occupied pick under a held parent, witnessed twice in two nights; false-positive cost: one redundant follow-on dispatch when a claim releases early; sunset or review 2027-03-04); the verb contract bullet and the ladder supersession remove two arming refusal behaviors (habitual counted-unit wording composed as a hard unit cap, ceiling tokens included; a blanket automation prohibition without a loop carve-out), each priced by the same witnessed dead-window incidents; the ladder's closed 2026-11-29 classification families are superseded for hand-armed asks by the verb contract bullet, the supersession recorded at that text; no gate, lock, ledger, scheduler state field, or quota rule added; no blocking review-layer step added; D-18 exit tokens unchanged.

## Assumptions

- assume the ladder's arming-time composition duty (agents/skills/maintenance/zcode-dispatch-ladder.md) is the operative composition authority an arming session reads, so the verb contract bullet must be reached through it; basis: the duty's own text at the pinned base and the recipe's Ask-payload normalization composing per that duty by path (agents/skills/maintenance/zcode-recurring-recipe.md), whose pointer resolves through the amended duty without a recipe edit.
- assume the claim-release horizon defers to the Occupied-lane chaining duty's fit-tested slot arithmetic, with the origin row's about-30-minutes figure as the row's named release estimate; basis: review r1 F4 (one arm shape, one slot authority) and origin row candidate directions.
- assume warning-only landing with promotion after the first true catch, recorded as a promotion of the arm's text, review 2027-03-04; basis: the entry's Admission paragraph and the repository guidelines' Machinery admission protocol.
- assume the 2026-11-29 normalize-at-arming decision's explicit at-most-N hard-cap clause is superseded for hand-armed asks by the 2026-12-04 operator answer, and the ladder duty's ceiling and unmatched-clause hard readings are superseded for the same class; basis: the later answered question names counted-unit wording report-only and is the standing answer of record; the supersession is recorded at the ladder duty's text (Task 4), never by assumption alone.
- assume the origin row's named D-18 blocked-retry arm shape is delivered as the warning-only proposal's deference to the Occupied-lane chaining duty's arm shape rather than a parallel definition; basis: review r1 F4; the shape itself is unchanged.
- assume the origin row's one-authoring-unit routing at an occupied exec lane is owned by the existing starvation-switch conversion already present in the same continuation leg; basis: the leg's existing switched-lane conversion text; this plan adds no second routing.

Decision points requiring a grill: none remain.

## Standing constraints

- Explicit full-stop orders stay binding; the fleet cap, the reset-anchored wall successor, and every D-18 exit token stay unchanged.
- Add no gate, lock, ledger, scheduler state field, or quota rule.
- Skill-text byte budgets: a task growing a capped file (the two blueprints, decisions.md, the ladder) past its cap pays with equivalent deletions in the same change; AGENTS.md sits outside the gate's capped set, so Task 1 names its own manual deletion source should the section need paying.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each pinned obligation verbatim in its named surface; every validation grep fails when its obligation is stripped or its tail is destroyed.
- minimality: no surface outside the five named files changes; the byte-budget gate passes.
- integration: the child-side arm and the decisions.md Occupied-lane chaining bullet carry the same rule on both sides without restating the duty's mechanics.

**Done when:**
- `bash scripts/check-no-em-dash.sh touched` exits 0 over the changed files.
- `bash scripts/scan-public-hygiene.sh` exits 0.
- `python3 scripts/skill_text_budget.py --check` exits 0.
- the full Validation Commands block exits 0 with every pin reading as its line states.

**Ship when:**
None; the machinery is repository-owned and warning-only at landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code (operative text):**
- `AGENTS.md` (Task 1)
- `agents/skills/maintenance/template-authoring.md` (Task 2)
- `agents/skills/maintenance/template-execution.md` (Task 3)
- `agents/skills/maintenance/decisions.md` (Task 3)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 4)

**Tests:** none; the plan adds no executable machinery.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/*`; reason: the plan adds no executable machinery and no script changes.
- `agents/skills/maintenance/zcode-recurring-recipe.md`; reason: its Ask-payload normalization pointer composes per the ladder duty by path and resolves through the amended duty without an edit; a finding that the chain breaks is plan-related.
- `docs/history/prompts/*`, `docs/history/backlog/*` content beyond the riders this plan's own landing owns; reason: routing surfaces, not the composition contract.

## Validation Commands

Validation preamble (authoring-time execution record, rule 29, r1-corrected): commands 1-3 (the gates) exit 0 at authoring over current bytes. The positive pins in commands 4 through 18 are presence pins over NEW text, so each reads RED-today (its fail branch fires; each was executed and recorded failing as expected at authoring). Command 19 pins pre-existing fence-tail bytes: GREEN-today, stays GREEN through Task 4, and fails only if the Task 4 replacement destroys the tail. Command 20 is the negative control: GREEN-today, region-scoped to the Scheduling asks section of AGENTS.md (the forbidden phrase is present elsewhere in the tree, in the origin row and the answered question, which command 20 does not scan), with its fail branch positive-controlled against the origin row at authoring. All commands run from the repository root; `REPO` is assigned in the block. Rule 22 note: pin patterns avoid possessive apostrophes by ending before the possessive span; the prescribed operative text keeps its grammatical possessives.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
fail() { echo "FAIL $1"; exit 1; }
# 1. em-dash gate over touched files
bash scripts/check-no-em-dash.sh touched || fail "em-dash gate"
# 2. public hygiene scan
bash scripts/scan-public-hygiene.sh || fail "hygiene scan"
# 3. byte-budget gate (capped skill files)
python3 scripts/skill_text_budget.py --check || fail "byte-budget gate"
flat() { tr '\n' ' ' < "$1" | tr -s ' ' | tr -d '`*'; }
# 4. AGENTS.md carries the uncapped arming default (rule 7 dedicated pins, per file)
flat AGENTS.md | grep -qF 'arms a payload with no unit cap' || fail "AGENTS.md uncapped default pin"
# 5. AGENTS.md classifies counted-unit wording with ceiling tokens as report expectation
flat AGENTS.md | grep -qF 'with or without ceiling tokens' || fail "AGENTS.md ceiling pin"
# 6. AGENTS.md carries the loop carve-out
flat AGENTS.md | grep -qF 'through the loop carve-out' || fail "AGENTS.md carve-out pin"
# 7. AGENTS.md names the binding full-stop family mechanically
flat AGENTS.md | grep -qF 'continuation-refusal wording' || fail "AGENTS.md binding-family pin"
# 8. AGENTS.md names the report-only family
flat AGENTS.md | grep -qF 'completion-frame stop' || fail "AGENTS.md report-only-family pin"
# 9. template-authoring.md carries the warning-only follow-on arm
flat agents/skills/maintenance/template-authoring.md | grep -qF 'Occupied-pick follow-on arm' || fail "authoring follow-on arm pin"
# 10. the create binds to promoted text, never the observed event
flat agents/skills/maintenance/template-authoring.md | grep -qF 'until a landing promotes this mirror' || fail "authoring promotion-text pin"
# 11. the suppression rule lives on the child side too
flat agents/skills/maintenance/template-authoring.md | grep -qF 'no proposal when a standing armed retry' || fail "authoring suppression pin"
# 12. the authoring blueprint defers the report expectation to the verb contract
flat agents/skills/maintenance/template-authoring.md | grep -qF 'never a unit cap' || fail "authoring report-expectation pin"
# 13. the execution blueprint carries the same deference
flat agents/skills/maintenance/template-execution.md | grep -qF 'never a unit cap' || fail "execution report-expectation pin"
# 14. decisions.md names the child-side mirror
flat agents/skills/maintenance/decisions.md | grep -qF 'warning-only follow-on proposal' || fail "decisions.md mirror pin"
# 15. decisions.md scopes the boundary to the mirror until promotion
flat agents/skills/maintenance/decisions.md | grep -qF 'is not taken at the blueprint all-claims-held boundary' || fail "decisions.md boundary-scope pin"
# 16. the ladder duty records the supersession
flat agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'Supersession (2026-12-04, operator answer' || fail "ladder supersession pin"
# 17. the ladder duty defers classification to the verb contract
flat agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'classification defers to the verb contract' || fail "ladder deference pin"
# 18. the ladder fence names the new boundary class
flat agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'classifies binding' || fail "ladder fence pin"
# 19. the fence tail survives the Task 4 replacement (rule 40 verbatim-tail assertion)
flat agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'never edits the operator' || fail "ladder fence-tail survival pin"
# 20. negative control: the blanket-prohibition boilerplate never enters the verb contract section (rule 10 rc split, section-scoped region)
section="$(awk '/^## Scheduling asks/{f=1;next} /^## /{f=0} f' AGENTS.md | tr '\n' ' ' | tr -s ' ' | tr -d '\`*')"
rc=0; printf '%s' "$section" | grep -qF 'Never create, schedule, patch, or delete automations' || rc=$?
if [ "$rc" -eq 0 ]; then fail "blanket prohibition leaked into the verb contract section"; fi
if [ "$rc" -ge 2 ]; then fail "negative-control grep tool error rc=$rc"; fi
```

### Task 1: AGENTS.md arming-composition bullet

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `AGENTS.md`

Insert one bullet at the end of the `Scheduling asks (verb contract)` section, after the bullet beginning `- An automation-born reduced-toolset session keeps session-owned satisfaction semantics` (verified the section's last bullet at the pinned base). Prescribed verbatim insertion:

```
- Arming composition (operator answer 2026-12-04, docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md, superseding the 2026-11-29 counted-unit hard-cap clause for hand-armed asks): a schedule ask with no explicit full-stop order arms a payload with no unit cap; the payload's stop clauses land report-only at their unit boundaries; counted-unit wording in the ask, with or without ceiling tokens (for example "exec 1 plan", "at most 1 plan"), lands as a report expectation named beside the operator's original words, never a hard cap; an automation prohibition in the composed payload scopes to non-loop automations through the loop carve-out (the loop's own re-arm, successor, and quota-pause duties stay callable); the explicit full-stop order family binds mechanically: ordinal stop orders ("stop after the first", "stop after the Nth pick") and continuation-refusal wording ("do not continue", "do not arm successors") are session boundaries, while completion-frame stops ("stop when it has landed"), dry-stop clauses ("if no plan is dispatchable, stop with a report"), and counted-unit wording land report-only.
```

Note: AGENTS.md sits outside `scripts/skill_text_budget.py`'s capped set (no caps-table entry), so the gate records no growth for this file; should the section need paying anyway, the manual deletion source is the section's own oldest narrative clauses, deleted in the same change.

- [x] Insert the prescribed bullet verbatim at the named position in `AGENTS.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Run `bash scripts/check-no-em-dash.sh touched`, expect exit 0 [class: REPOSITORY_TEST]
- [x] Run commands 4 through 8: all five pins flip GREEN; commands 9 through 18 stay RED (later tasks' surfaces, rule 21); commands 19 and 20 stay GREEN [class: REPOSITORY_TEST]
- [x] Run `python3 scripts/skill_text_budget.py --check`, expect exit 0 (AGENTS.md uncapped; the three capped skill files are untouched by this task) [class: REPOSITORY_TEST]
- [x] Commit: `feat: arm indefinite payloads by default in the scheduling verb contract`

### Task 2: template-authoring.md follow-on arm and report-expectation deference

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-authoring.md`

Two insertions in the `WORK-CONSERVATION CONTINUATION DUTY` paragraph.

Insertion A, at the true end of the paragraph's All-claims-held sentence, immediately after the sentence ending `the wall arm's populations` (the sentence runs `...the classification composes with, never replaces, the explicit operator caps, the quota probe's stop arm, and the wall arm's populations.`; the anchor quote is byte-exact including the possessive apostrophe). Prescribed verbatim insertion (one new sentence after that sentence's period):

```
Occupied-pick follow-on arm (warning-only; admission: docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md; expected catch: every occupied pick under a held parent, witnessed twice in two nights; false-positive cost: one redundant follow-on dispatch when a claim releases early; review 2027-03-04): when the re-survey still reads all-claims-held and the quota probe reads continue, the duty records one follow-on proposal beside the continuation decision: the retry arm per the Occupied-lane chaining bullet (agents/skills/maintenance/decisions.md, D-18's blocked-retry arm shape), warning-only at this boundary until a landing promotes this mirror's text to order the create (the promoted create rides the payload loop carve-out), the chaining duty's own detection shape (the children[] read plus the one-listing coverage consult) and its fit-tested slot arithmetic governing the proposal's claim-release horizon, one proposal per boundary, and no proposal when a standing armed retry for the lane already exists.
```

Insertion B, at the end of the `Cap rule:` sentence inside the same paragraph, after the words `conservation governs and this duty keeps taking units.`. Prescribed verbatim insertion:

```
A habitual count wording composes per the verb contract's arming composition (AGENTS.md, Scheduling asks (verb contract)), never a unit cap: the closing report states units completed beside the ask's original count words (the report expectation).
```

- [x] Insert prescription A verbatim at the named position in `agents/skills/maintenance/template-authoring.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Insert prescription B verbatim at the named position in the same file [class: IMPLEMENTATION_REQUIRED]
- [x] Run `bash scripts/check-no-em-dash.sh touched`, expect exit 0 [class: REPOSITORY_TEST]
- [x] Run commands 9 through 12: all four pins flip GREEN; commands 13 through 18 stay RED at this task point (command 13 is Task 3's surface, commands 16 through 18 are Task 4's surface, rule 21); commands 19 and 20 stay GREEN [class: REPOSITORY_TEST]
- [x] Run `python3 scripts/skill_text_budget.py --check`, expect exit 0; pay with equivalent deletions if a cap binds [class: REPOSITORY_TEST]
- [x] Commit: `feat: warning-only occupied-pick follow-on arm and report-expectation deference in the authoring blueprint`

### Task 3: template-execution.md deference and decisions.md boundary scoping

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/decisions.md`

Insertion A, in `template-execution.md`, in the `FINAL STEP` paragraph, immediately after the sentence ending `adding no meter, state field, automation primitive, or dispatch gate` (the sentence runs `...any in-session continuation beyond the unit observes the existing context-budget checkpoint ladder (the Context budget checkpoints policy), adding no meter, state field, automation primitive, or dispatch gate.`; the anchor quote is byte-exact). Prescribed verbatim insertion:

```
A habitual count wording composes per the verb contract's arming composition (AGENTS.md, Scheduling asks (verb contract)), never a unit cap: the exit report states units completed beside the ask's original count words (the report expectation).
```

Insertion B, in `decisions.md`, at the end of the `Occupied-lane chaining` bullet, after the sentence ending `the duty adds no new state fields (the `children[]` entry and the `pending_dispatch` park are the existing writer shapes).` (the anchor quote is byte-exact including the backticks). Prescribed verbatim insertion:

```
The carrier blueprints' all-claims-held leg carries this arm's child-side mirror as a warning-only follow-on proposal (agents/skills/maintenance/template-authoring.md, WORK-CONSERVATION CONTINUATION DUTY, the definition's one home); until a landing promotes the mirror's text, this duty's retry one-shot is not taken at the blueprint all-claims-held boundary, and the mirror never records a second proposal beside this duty's standing armed retry for the lane.
```

- [x] Insert prescription A verbatim at the named position in `agents/skills/maintenance/template-execution.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Insert prescription B verbatim at the named position in `agents/skills/maintenance/decisions.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Run `bash scripts/check-no-em-dash.sh touched`, expect exit 0 [class: REPOSITORY_TEST]
- [x] Run commands 13 through 15: all three pins flip GREEN; commands 16 through 18 stay RED (Task 4's surface, rule 21); commands 19 and 20 stay GREEN [class: REPOSITORY_TEST]
- [x] Run `python3 scripts/skill_text_budget.py --check`, expect exit 0; pay with equivalent deletions if a cap binds [class: REPOSITORY_TEST]
- [x] Commit: `feat: report-expectation deference in the execution blueprint and boundary scoping in decisions`

### Task 4: ladder composition-duty supersession

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`

Two edits inside `The arming-time composition duty` paragraph (the first paragraph under the `## Interactive dispatch template` heading).

Edit A, a supersession sentence inserted at the true end of the sentence ending `the doctrine's hard examples stay hard` (the sentence runs `...the witnessed 2026-11-29 08:05Z payload's clauses are report-only or plans-first under this vocabulary and the doctrine's hard examples stay hard.`; the anchor quote is byte-exact). Prescribed verbatim insertion:

```
Supersession (2026-12-04, operator answer docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md): for hand-armed asks the classification defers to the verb contract's arming composition bullet (AGENTS.md, Scheduling asks (verb contract)); counted-unit wording with or without ceiling tokens lands report-only as a report expectation, and only the bullet's explicit full-stop order family stays a hard boundary, superseding this duty's ceiling and unmatched-clause hard readings for that ask class.
```

Edit B, a replacement span at the fence (rule 40 boundary): replace the exact span `The fence: this duty never weakens a stated hard cap (that run still stops at its cap),` with `The fence: this duty never weakens a hard boundary the verb contract's arming composition classifies binding (that run still stops at its boundary),`. The tail following the replaced span, beginning ` never edits the operator's original wording in place`, survives verbatim (command 19 asserts it).

- [x] Apply Edit A verbatim at the named position in `agents/skills/maintenance/zcode-dispatch-ladder.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Apply Edit B, replacing the exact span and preserving the named tail verbatim [class: IMPLEMENTATION_REQUIRED]
- [x] Run `bash scripts/check-no-em-dash.sh touched`, expect exit 0 [class: REPOSITORY_TEST]
- [x] Run commands 16 through 19: pins 16 through 18 flip GREEN and pin 19 stays GREEN (the tail survived); run the full Validation Commands block, expect exit 0 [class: REPOSITORY_TEST]
- [x] Run `python3 scripts/skill_text_budget.py --check`, expect exit 0; pay with equivalent deletions if a cap binds [class: REPOSITORY_TEST]
- [x] Commit: `feat: subordinate the ladder arming composition to the verb contract with the 2026-12-04 supersession`
