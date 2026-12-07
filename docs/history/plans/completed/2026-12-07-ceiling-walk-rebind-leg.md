# Plan: Ceiling boundary re-bind leg

Backlog origins (scope of record):
- docs/history/backlog/2026-12-06-parent-ceiling-reads-cumulative-transcript-loop-stands-down.md
- docs/history/backlog/2026-12-06-answered-questions-sit-unconsumed-no-consumption-duty.md

Driving force: efficiency + automation
Surface: agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/zcode-recurring-recipe.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-06-parent-ceiling-rebind-shape.md
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-ceiling-walk-rebind-leg-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (pre-squash branch tip 6ed036a7c3a01be4ee6e23d73f5c8cf5d6aa1420)

## Terms

- Ceiling boundary: a completed-pick boundary where the cumulative context estimate blocks a new unit pick while the turn still serves its compact state-first duties.
- Walled session: a session whose cumulative transcript passed the context ceiling.
- Re-bind: retire the carrier bound to the walled session and arm the equivalent recurring carrier, so later fires deliver into fresh context.
- Ceiling clause: the carrier payload paragraph in the Recurring automation recipe that turns a ceiling into a served boundary instead of a turn refusal.
- Boundary walk: the context-wall exit's walk the ceiling clause runs: re-survey, fresh-context dispatch ladder, reset-anchored successor, verified standing carrier.
- Ownership allowlist: the Re-arm hygiene rule that a session deletes only automation ids its own lineage's state file records.
- Same-message order: the delete and the create emitted as calls of one assistant message, delete first, so the loop is never dark between them.
- reload-and-re-derive: the fresh session's reopen step: reload skills and context, then re-derive plan, claim, and loop state from disk.
- Consumption arm: the survey reader that consumes answered question files, routes their work, and disposes the files to answered/.
- Backbone carrier: the loop's recurring 20-minute parent automation, titled `Maintenance scheduler turn`.

## Why

At a ceiling boundary the loop's only recurring surface serves bookkeeping and dispatches nothing while quota remains: every walk route ends at a carrier still bound to the walled session, so the next fire lands back in the same transcript. About twenty consecutive boundary fires on 2026-12-07 recorded `compact-served-ceiling-boundary` with nothing dispatched. The operator answered the rebind-shape question: retire the bound carrier and arm the equivalent one from the boundary session, so fires deliver into fresh context.

## Gist & Examples

TLDR: Adds the re-bind leg to the ceiling boundary walk, so the loop hands off to a fresh session instead of idling at the wall, per the operator's answered shape (efficiency + automation).

Before: the parent carrier fires every 20 minutes into a walled session; each fire serves the compact duties, records the boundary, walks the dispatch ladder and reset-anchored successor, finds nothing it can arm from the walled session, and names the standing carrier that is itself bound to the walled session. The next fire repeats the same dead outcome.

After: the same boundary, after the walk legs record their outcomes, retires the state-recorded carrier and arms the equivalent recurring carrier in the same message; the state binds the fresh id with the handoff recorded beside it. The next fire lands in a fresh session that re-enters through reload-and-re-derive, runs full duties, and dispatches while quota remains.

## Outcome

A ceiling boundary ends with the loop's carrier re-bound to fresh context instead of a dead-end idle.

- The boundary walk's legs keep their order and outcomes; the leg composes only after they record.
- The session retires only its own lineage carrier and arms the equivalent backbone carrier; every other Ownership allowlist rule stays unchanged.
- The fresh carrier's first fire re-enters with full duties and consumes pending answers through the landed consumption arm, which disposes the answered rebind-shape question on that path.

Gate delta: net machinery is one duty arm added (the Ceiling-boundary re-bind leg, Child dispatch ladder) and one fenced exception added to the Ownership allowlist's live-parent delete ban (the re-bind's own-record delete; every other record still never a delete target); the addition is the fix-class boundary arm whose origin records the alternatives and why each is impossible (the entry's rejected-alternatives block: fresh-session-per-fire delivery needs a host change, the working-set meter needs a runtime meter the store cannot provide, keeping the walk unchanged is the witnessed twenty-dead-fire outcome, dropping the ceiling clause removes the witnessed whole-turn-refusal protection), so the origin-cited no-exit justification prices it, with the operator's answered question as the admission witness (expected catch: every ceiling boundary with eligible work remaining; false-positive cost: one fresh session and one carrier retirement per boundary, fenced by the Ownership allowlist; sunset and review 2027-03-07). Named removals: one completed operations follow-up sentence (the Turn-start carrier re-arm duty's Live-record prompt ask, retired on the listing-verified closure recorded in Assumptions) and one naming phrase in the clause's closing liveness sentence (rewritten from the standing parent to the re-bound fresh carrier, reconciling the clause with the leg); the ceiling clause's protective wording byte-intact; no new state field, meter, primitive, queue, or refusal class beyond the named arm. Blocking review-layer steps are the existing review-plan rounds, unchanged.

Follow-up disposition: the roster's adjacent rows (idle-quota exhaustion, truncated fleet listings, fixed per-turn load) keep their existing backlog rows and the wait-window interleave keeps its open plan; this plan creates no follow-up item for them, and the answered starved-work-alarm question's option-1 wording fix routes through the survey's consumption arm, not this plan.

## Design invariants (CR guard)

- The ceiling clause's protective wording (the never-refuses sentence and the compact state-first duties sentence) is the witnessed protection from three overnight windows of whole-turn refusal; it stays byte-intact.
- The boundary walk's route order is unchanged; the re-bind runs only after the walk legs record.
- The Ownership allowlist and the ladder's standing-parent carve-out keep every rule for every record except the single ceiling-boundary exception the leg names; the leg's precedence sentence scopes the ladder's serve-only and never-re-created phrasings at that boundary; foreign and unrelated records are never delete targets.

## Assumptions

- assume the leg body lands in `agents/skills/maintenance/zcode-dispatch-ladder.md` beside the Context-wall successor walk bullet, with a one-sentence citation in the ceiling clause; basis: the context-wall walk's home is that ladder (the D-18 pin), and `agents/skills/maintenance/zcode-recurring-recipe.md` sits at 21709 of its 21721 budget-gate cap bytes, so the blocking gate admits no un-paid growth at the leg's size there; the origin entry's full-in-clause wording is rewritten to this placement per the plans skill's origin-acceptance rule, its other constraints (byte-intact protective wording, composition order, runtime scope, byte payments, focused suites, origin citations) preserved.
- assume the Turn-start carrier re-arm duty's Live-record prompt ask sentence is completed work and its retirement is this change's byte payment; basis: the ask's own closure condition (a listing or state-attested read shows that wording) is met by the automation listing read of 2026-12-07 ~09:25 WET, which renders the parent record automation-8714ad41's full stored prompt carrying the ceiling clause wording verbatim (the state's carrier-liveness notes rows 07:30Z through 09:10Z record the matching `compact-served-ceiling-boundary` behavior).
- assume the handoff record is a `notes[]` entry beside the bind-at-create `parent_automation_id` write, no new schema field; basis: the recipe's existing targeted-edit discipline and the boundary text's no-new-field rule.

Decision points requiring a grill: leg placement (full text in clause vs walk-home with citation): decided walk-home with citation; source: budget-gate byte arithmetic and the D-18 walk home; 2026-12-07; affected: Tasks 1-2; Live-record ask retirement: retired as completed work; source: automation listing read 2026-12-07 showing the parent record's stored clause wording; 2026-12-07; affected: Task 2; handoff record shape: notes[] entry beside the bind-at-create write; source: recipe targeted-edit discipline; 2026-12-07; affected: Task 1.

## Standing constraints

- Byte payments: a change that grows a skill file past its budget-gate cap deletes equivalent bytes in the same change, the blocking gate (`scripts/skill_text_budget.py --check`) being the record (repository guidelines, Skill text anti-growth rules); this plan additionally holds the recipe file net non-positive in the same change, its cap headroom being 12 bytes, while the ladder's growth stays within its cap.
- Plan prose follows the hard rule Clear technical English (`docs/AGENTS.md`); landed text carries no em dashes.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the leg composes only after the walk legs record, and the clause's protective sentences stay byte-identical.
- growth discipline: both touched files pass the budget gate, and the recipe file lands net non-positive.
- admission: the leg's bullet cites the answered question, the expected catch, the false-positive cost, and the 2027-03-07 review date, once.
- scope: the leg names the ZCode runtime only, per the answered question.

**Done when:**
- The `Ceiling-boundary re-bind leg` bullet exists in the Child dispatch ladder after the Context-wall successor walk bullet.
- The clause citation and the Ownership allowlist carve-out exist in the Recurring automation recipe, and the Live-record prompt ask sentence is gone.
- The budget gate, the em-dash gate, the public hygiene scan, and the scoped doctrine suite exit 0.

**Ship when:**
- none; the change is repository-internal operative text with no deploy surface.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 2)

**Tests:**
- `scripts/test_quota_wall_doctrine.py` (review-only; reads the dispatch ladder by its line-initial marker and asserts that bullet's content, which Task 1 does not touch; run in Validation Commands scoped to its two ladder-anchored witnesses). The full suite file is red at base on a directives-history record this plan does not touch, so the scoped selection is the plan's binding set. No other script test references the touched files.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/survey-arms.md`; the Question-answer consumption arm is already landed and already disposes the rebind-shape question on the fresh-session path; edits there are a separate defect class.
- `docs/maintenance/operator-directives.md`; no directive change rides this plan.
- `agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/template-execution.md`; the child blueprints are unchanged.

## Validation Commands

Run from the placement root against the changed tree before the first review round and at closeout.

The doctrine suite runs scoped to its two ladder-anchored witnesses (`-k "maintenance_bullet"`). The full suite file is red at base: record D-11's sanctioned landing (`8d6157eb4`) rewrote `docs/maintenance/operator-directives.md` without joining `SANCTIONED_LANDING_SHAS`, a completeness-arm catch owned by a separate change outside this plan's scope.

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
L="$REPO/agents/skills/maintenance/zcode-dispatch-ladder.md"
R="$REPO/agents/skills/maintenance/zcode-recurring-recipe.md"
test "$(rg -c -F 'Ceiling-boundary re-bind leg' "$L")" -ge 1 || { echo "re-bind leg bullet missing" >&2; exit 1; }
test "$(rg -c -F 'Ceiling-boundary re-bind leg' "$R")" = "1" || { echo "clause citation missing or duplicated" >&2; exit 1; }
test -z "$(rg -l -F 'Ceiling-boundary re-bind leg' "$REPO/agents/skills" --glob '!zcode-dispatch-ladder.md' --glob '!zcode-recurring-recipe.md')" || { echo "leg token duplicated outside its homes" >&2; exit 1; }
rg -q -F 'single sanctioned live-parent delete' "$R" || { echo "ownership carve-out missing" >&2; exit 1; }
test -z "$(rg -F 'Live-record prompt ask' "$REPO/agents/skills")" || { echo "completed ask not retired" >&2; exit 1; }
BASE="$(git merge-base main HEAD)" || exit 1
rg -q -F 'never refuses the turn' "$R" || { echo "protective clause wording missing" >&2; exit 1; }
rg -q -F 'compact state-first duties' "$R" || { echo "protective clause wording missing" >&2; exit 1; }
git diff "$BASE"..HEAD -- agents/skills/maintenance/zcode-recurring-recipe.md | grep '^+' | grep -q -F 'never refuses the turn' || { echo "clause line rewritten without the protective wording" >&2; exit 1; }
git diff "$BASE"..HEAD -- agents/skills/maintenance/zcode-recurring-recipe.md | grep '^+' | grep -q -F 'compact state-first duties' || { echo "clause line rewritten without the protective wording" >&2; exit 1; }
BEFORE=$(git show "$BASE":agents/skills/maintenance/zcode-recurring-recipe.md | wc -c | tr -d ' ')
AFTER=$(wc -c < "$R" | tr -d ' ')
test "$AFTER" -le "$BEFORE" || { echo "recipe file grew; byte payment missing" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$L" || exit 1
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$R" || exit 1
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/zcode-recurring-recipe.md || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash "$REPO/scripts/py_guard.sh" python3 "$REPO/scripts/skill_text_budget.py" --check || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash "$REPO/scripts/py_guard.sh" python3 -m pytest scripts/test_quota_wall_doctrine.py -q -k "maintenance_bullet" || exit 1
```

### Task 1: Add the Ceiling-boundary re-bind leg to the Child dispatch ladder

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`

Primary class anchors:
- `Ceiling-boundary re-bind leg` in `agents/skills/maintenance/zcode-dispatch-ladder.md`

- [x] Insert one `Ceiling-boundary re-bind leg` bullet line immediately after the `Context-wall successor walk` bullet under `## Child dispatch ladder` [class: IMPLEMENTATION_REQUIRED]
- [x] The bullet opens with the leg token, this plan's citation (file `2026-12-07-ceiling-walk-rebind-leg.md` under `docs/history/plans/`, archived under `completed/` on execution), the ZCode-only scope naming the answered question file `2026-12-06-parent-ceiling-rebind-shape.md` under `docs/history/questions/` with its consumption disposal to `answered/` named beside it (both citations disposal-aware so they survive the plan's own designed moves), and the machinery admission fields (the answered question as witness, expected catch every ceiling boundary with eligible work remaining, false-positive cost one fresh session and one carrier retirement per boundary fenced by the Ownership allowlist, sunset and review 2027-03-07), all cited once on the bullet [class: IMPLEMENTATION_REQUIRED]
- [x] The bullet's duty orders: the walk legs record their outcomes first; then delete the state-recorded `parent_automation_id` (already-gone is success; never a foreign record; the Ownership allowlist's single sanctioned live-parent delete); then arm the equivalent recurring carrier (recipe title, the canonical prompt template with `{REPO_ROOT}` resolved at creation, the canonical 20-minute cadence, recurring true) as the same-message create per the Re-arm hygiene's own-spawner path; bind the returned id as `parent_automation_id` and append the handoff note `rebind-handoff|from=<old-id>|to=<new-id>|at=<iso>` in the same targeted edit; on a create refusal, park `pending_rearm` with its paired payload copy per the Re-arm hygiene's park path before any report [class: IMPLEMENTATION_REQUIRED]
- [x] The bullet closes with: the boundary's closing loop-liveness line names the fresh carrier's id and fire time; the fresh carrier's next fire delivers into fresh context and re-enters through reload-and-re-derive with full duties, its first surveys consuming pending answers per the Question-answer consumption arm (`agents/skills/maintenance/survey-arms.md`) and disposing the answered rebind-shape question file on that path; the no-new-state-field sentence [class: IMPLEMENTATION_REQUIRED]
- [x] The bullet carries one precedence sentence: this leg's delete-plus-create is the Ownership allowlist's single sanctioned live-parent delete (the recipe's ceiling carve-out is the canonical statement) and takes precedence at this boundary over the standing-parent carve-out's serve-only list and the walk's never-re-created phrasing [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a create refusal at the boundary, expects the `pending_rearm` park with its paired payload copy recorded before the report, so the loop is never dark between the delete and the park [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a foreign or unrelated automation id in the listing, expects no delete of it; the re-bind deletes only the lineage's own state-recorded id [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands' ladder witnesses pass (bullet present, token not duplicated outside its two homes) [class: REPOSITORY_TEST]
- [x] Commit: `skills: add ceiling-boundary re-bind leg bullet to the dispatch ladder` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Ceiling clause citation, ownership carve-out, and the byte payment

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-recurring-recipe.md`

Primary class anchors:
- `Context ceiling` in `agents/skills/maintenance/zcode-recurring-recipe.md`
- `Re-arm hygiene` in `agents/skills/maintenance/zcode-recurring-recipe.md`

- [x] Append one citation sentence to the ceiling clause immediately after the sentence ending `homes stay byte-intact.`, with every existing clause sentence byte-preserved except the closing liveness sentence's naming phrase that the next item rewrites: `At such a boundary the walk closes with the Ceiling-boundary re-bind leg per the Child dispatch ladder's bullet.` (113 bytes with its leading space) [class: IMPLEMENTATION_REQUIRED]
- [x] Rewrite the ceiling clause's closing liveness naming phrase from `and the closing loop-liveness line names the standing parent.` to `and the closing loop-liveness line names the re-bound fresh carrier.`; the sentence's other clauses stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] Insert one carve-out sentence into the `Re-arm hygiene` bullet directly after the own-record-deletes sentence, byte-exact: `The single sanctioned live-parent delete is the ceiling clause's re-bind leg: it deletes the state-recorded live parent as the delete-first target of the same-message equivalent create.` (186 bytes with its leading space; it carries the `single sanctioned live-parent delete` witness token and avoids the leg's literal token, so the citation's token-count gate stays at exactly one) [class: IMPLEMENTATION_REQUIRED]
- [x] Delete the completed `Live-record prompt ask` sentence at the tail of the Turn-start carrier re-arm duty bullet as this change's byte payment; its own closure condition (a listing or state-attested read shows that wording) is met by the automation listing read of 2026-12-07 that renders the parent record automation-8714ad41's full stored prompt carrying the ceiling clause wording verbatim [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the changed tree, expects both protective phrases present in the recipe bytes and on the added side of the clause line's diff, with the citation append and the naming-phrase rewrite the only changes to that line [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the recipe file lands net non-positive (post-change byte count at or below the pre-change count) and the budget gate exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `skills: cite the re-bind leg from the ceiling clause and carve the ownership exception` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Resolution: operator.
- Operator answer: "Option 1, but it is only valid for ZCode. Other agents should not use this."
- Deciding commit: this archive commit, 2026-12-07.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-06-parent-ceiling-reads-cumulative-transcript-loop-stands-down.md` — addressed by this plan's implementation; closed in the archive commit.
- `docs/history/backlog/2026-12-06-answered-questions-sit-unconsumed-no-consumption-duty.md` — addressed by this plan's implementation; closed in the archive commit.
