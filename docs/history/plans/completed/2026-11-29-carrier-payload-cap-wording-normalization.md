# Plan: carrier payload cap-wording normalization (arming-time composition)

Backlog origin: docs/history/backlog/2026-11-29-carrier-payload-stated-caps-defeat-conservation.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/zcode-recurring-recipe.md, scripts/test_quota_wall_doctrine.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-carrier-payload-cap-wording-normalization-r*.md (the highest rN is authoritative, including any residual-findings list; `<slug>` is the plan file name without its date prefix, in lowercase).
Execution budget: 1h total, largest task 0.5h
Executed: yes (449154450 pre-squash tip)

## Terms

- schedule ask: an operator ask that names a future fire time for a payload (the scheduling-ask verb contract in the repository AGENTS.md governs its resolution); the arming session turns it into the armed carrier record.
- arming step: the session or surface that turns a schedule ask into the armed carrier payload; on this runtime the ask-payload assembly surface is `agents/skills/maintenance/zcode-dispatch-ladder.md`'s Interactive dispatch template (the short-ask form paragraph), with the Recurring automation recipe serving the arming consumers that create, patch, or discharge carriers.
- stated cap: explicit unit or stop wording in the operator's ask ("at most N", "stop when it has landed", "if no plan is dispatchable, stop"), the answered question's own term.
- hard-cap wording: stated cap wording that bounds the run by its own terms; the mechanical token families are the ceiling family ("at most N", "max N", "maximum N", "no more than N") and the ordinal family ("stop after the first", "stop after the Nth pick"), and the residual arm keeps any stated stop clause matching no listed family in this class too (never silently report-only); the report-only class is the closed list the report-only clause term defines.
- report-only clause: a stated cap that lands as a report requirement instead of a work boundary: counted-unit wording without a ceiling token ("exactly one", "one plan", "1 plan"), dry-stop clauses ("if no plan is dispatchable, stop", "stop with a report", "stop on an empty candidate set"), and completion-stop clauses ("stop when it has landed", "stop when landed"); the fired session still reports the clause's boundary and its outcome.
- conservation default: the landed indefinite-operation doctrine (docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md, Option 1): the session keeps taking units from its lane's urgency-ordered selection while the eligible set, the quota probe, and the standing guards allow, until the eligible set is empty through switched-lane reach or the five-hour wall; explicit operator caps stay hard boundaries.
- normalization marking: the armed record's naming of the composition beside the operator's original ask text, which clauses landed report-only and which stated caps are hard, so the fired session reads the classification from the payload, never by inference.

## Why

Before: 2026-11-29 08:05Z: the one-shot exec carrier automation-dd10f101 fired a payload armed the previous evening with legacy stop wording ("execute exactly one plan ... stop when it has landed. Plans only: if no plan is dispatchable, stop with a report."), read the stated clauses as the hard boundaries the landed doctrine prescribes, and stood down 0/1 while the primary window sat fresh and roughly five quota hours idled beside switched-lane inputs; the same shape recurred across the fleet (the 2026-11-24 05:15Z dry pick, the 2026-11-04 00:00Z empty set, the 2026-11-27/28 night fleet's one-unit-per-slot conversions).

After: the same legacy-worded ask arms as a composed payload: the operative clauses carry the conservation default (work by urgency until the eligible set is empty through switched-lane reach or the wall), the stated stop clauses ride as report requirements (the report still names the dry boundary and the outcome), and the operator's original ask text stays visible beside the normalization marking; an ask that states explicit ceiling wording ("at most 2 plans", "stop after the first") keeps that cap as a named hard boundary, and the run stops at the cap exactly as the doctrine prescribes.

Edge cases: an ask already written in indefinite form composes to itself (nothing to normalize); a hard cap bounds that run only, and the landed machinery's own successor and handoff duties are untouched; a parked payload copy's marking travels with the copy, so a discharge session never re-classifies the clauses; the scheduler turn's own backbone prompt is not an ask payload and stays verbatim.

## Gist & Examples

The arming step composes every schedule-ask payload with the conservation default instead of copying legacy stop wording verbatim; a mechanical token list (a stated-cap vocabulary, not a judgment call) classifies each stated stop clause as hard-cap wording or report-only, and the armed record names the classification beside the operator's original wording.

- Example (report-only): "execute exactly one plan ... stop when it has landed" arms with the operative clauses carrying the conservation default and the original text visible beside the report-only marking; the dry boundary is reported, not obeyed as a work stop.
- Example (hard): "maintenance exec, at most 2 plans, stop after the 2nd pick" arms with both caps named as hard boundaries beside the original wording; the run stops at the caps.

## Outcome

Hand-armed carriers stop converting fresh five-hour windows into at most one unit: the arming step normalizes the legacy cap wording the operator's asks keep carrying, so the conservation machinery the operator approved on 2026-11-28 engages for exactly the carriers the operator arms by hand, while a deliberately stated cap still binds.

## Gate delta

Gate delta: one arming-time composition duty plus its mechanical stated-cap vocabulary in the ask-payload assembly surface, declared machinery growth priced by the answered operator question docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md (the operator's 2026-11-29 live answer, Option 1, verbatim "Normalize at arming (Recommended)") and the origin row docs/history/backlog/2026-11-29-carrier-payload-stated-caps-defeat-conservation.md's witnessed idle windows; admission fields: expected catch frequency every hand-armed schedule ask carrying legacy stop wording (the nightly one-shot fleet), false-positive cost one arming-time composition step per ask plus armed payloads that no longer match the operator's literal ask text (the original text stays visible beside the marking, so the intent stays traceable), sunset and review 2027-02-28 aligned with the conservation landing's review date (docs/history/plans/completed/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md); no new refusal class, hard gate, fence, protocol layer, or schema field; no removal; no dispatch-pausing condition; blocking review-layer steps: none added beyond the standard review rounds.

## Assumptions

- assume the answered question's Option 1 semantics are the approved direction and its hard-boundary examples ("at most N", "stop after the first") are the doctrine's own hard class; basis: the answered file's Option 1 text and Words used section, read 2026-11-29.
- Shared-seam adjudication (required disposition): the claimed draft branch plan/maintenance-work-conservation-indefinite-lanes (fe88de070, unlanded, three origin rows plus an answered net-growth question) shares this plan's theme but disjoint Files spans: its Tasks 1 and 2 amend the lane templates (template-authoring.md, template-execution.md) and its Task 3 amends quota-policy.md, and its own out-of-scope list pins "agents/skills/maintenance/zcode.md; never amended by this plan", so the draft's deciding-turn mirror (a mandate with a stated cap stops at the cap for that run) and this plan's arming-side composition compose without a shared paragraph; neither plan depends on the other's landing. The sibling plan docs/history/plans/2026-11-29-claim-held-dry-pick-window-conservation.md (plan doc landed at 0ef01e5ac, Executed: no) declares Files span template-authoring.md only (its Task 1 will amend the WORK-CONSERVATION CONTINUATION DUTY paragraph with the all-claims-held classification when an execution run takes it), disjoint from this plan's files; until it executes, the composition references the continuation duty as landed 2026-11-28, and the entry's composition sentence reads forward to the sibling's executed form keeping the composed payload working to the wall.
- The scheduling-ask verb contract (the repository AGENTS.md) is referenced, never edited: the contract governs ask resolution and deconfliction; the composition duty lands where payloads are assembled.
- The vocabulary's report-only class is grounded in the witnessed class, not a judgment call: the 08:05Z payload's three clauses and the fleet precedents are the type instances, and the question's after-example rewrites exactly that payload into the composed form.
- The peak-window, spacing, and runtime-fit checks on the dispatch ladder are untouched: the composition duty classifies clause wording, never fire times or cadence.

## Standing constraints

- The skill-text budget gate stays green at execution: the ladder addition stays within its 13,455-byte remaining headroom (53,823 of cap 67,278 at authoring time) and the recipe's single reference sentence stays within its 1,259-byte remaining headroom (20,462 of cap 21,721 at authoring time); no deletion is claimed from either file.
- No em or en dashes anywhere in the changed files; the public hygiene scan stays green.
- `agents/skills/maintenance/zcode-dispatch-ladder.md` is pinned by scripts/test_quota_wall_doctrine.py (the Dispatch discipline and loop stand-down bullet's typed-line extraction); the amendment touches the Interactive dispatch template section only and that suite stays green at execution.

## Evaluation Criteria

- correctness: the amended spans say exactly the composition duty, the mechanical vocabulary, and the marking duty; the hard-cap class matches the doctrine's own examples and the report-only class matches the witnessed class; no clause reclassification is left to judgment.
- conservation: the diff stays within the skill-text budget caps; no existing duty text is deleted or rewrapped beyond the amended paragraphs.
- compatibility: an ask with no stop wording composes to itself; a stated hard cap still stops the run at the cap; the scheduler turn's backbone prompt, the dispatch ladder's primitive legs, and the templates' lane duties are untouched.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 2)

**Tests:**
- `scripts/test_quota_wall_doctrine.py` (review-only; its pins extract the ladder's Dispatch discipline bullet, the contract this plan must not break)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it completes an amended span, fixes a regression the composition duty introduced in the same file, or updates a cross-reference the amended text names. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- the repository AGENTS.md scheduling-ask verb contract; referenced, never edited.
- `agents/skills/maintenance/decisions.md` and `docs/maintenance/operator-directives.md`; referenced, never edited.
- `agents/skills/maintenance/template-authoring.md`, `template-execution.md`, and `quota-policy.md`; the claimed draft's declared spans and the landed sibling's span, disjoint from this plan (the Assumptions disposition), and the templates' continuation duties are the composition's referenced source, never restated.

## Validation Commands

Pinned-command outcomes recorded at authoring time (2026-11-29, worktree plan/carrier-payload-cap-wording-normalization at main tip 10d6663eb): em-dash touched-mode pass, hygiene scan pass, budget gate pass with 0 ceiling breaches, pre-round readiness pass, quota-wall suite pass on current bytes, all three presence greps fire (the arming-time composition and hard-cap wording tokens are absent from the ladder and the normalization duty token is absent from the recipe today, the RED-today proof for the GREEN flip).

```bash
REPO="$(git rev-parse --show-toplevel)"
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched )
( cd "$REPO" && bash scripts/scan-public-hygiene.sh )
( cd "$REPO" && python3 scripts/skill_text_budget.py --check )
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-29-carrier-payload-cap-wording-normalization.md )
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q )
( cd "$REPO" && grep -q "arming-time composition" agents/skills/maintenance/zcode-dispatch-ladder.md || { echo "arming-time composition duty absent from the ladder"; exit 1; } )
( cd "$REPO" && grep -q "hard-cap wording" agents/skills/maintenance/zcode-dispatch-ladder.md || { echo "hard-cap wording vocabulary absent from the ladder"; exit 1; } )
( cd "$REPO" && grep -q "normalization duty" agents/skills/maintenance/zcode-recurring-recipe.md || { echo "normalization duty reference absent from the recipe"; exit 1; } )
```

### Task 1: the ladder's arming-time composition duty and stated-cap vocabulary

Context surface: the plan's Terms, this task, `## Standing constraints`, the answered question docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md (the approved direction and its Words used section), and the doctrine home docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md (the conservation default's source of record), both read-only references.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`

Primary class anchors: none (prose-only amendment to skill text; no production behavior).

Line ledger: the Interactive dispatch template's short-ask form paragraph gains the arming-time composition duty as declared additions within the file's budget headroom (53,823 of cap 67,278 bytes at authoring time), approved per the Operator decision file (the answered question). No deletion is claimed.

Span contract:

1. The composition duty: a schedule ask's issued payload composes the conservation default by reference to the template blueprints' continuation duties (the resolution rule the short-ask form already carries, never a restatement of the duty text), and the ask's stated stop clauses classify per the mechanical vocabulary: hard-cap wording stays a hard boundary for that run, named in the armed record beside the operator's original wording; every other stated stop clause lands as a report-only clause (the fired session still reports the clause's boundary and its outcome) while the work continues under the conservation default.
2. The mechanical vocabulary (a token list, not a judgment call): the hard-cap families are the ceiling family ("at most N", "max N", "maximum N", "no more than N") and the ordinal family ("stop after the first", "stop after the Nth pick"); the report-only class is the closed list of counted-unit wording without a ceiling token ("exactly one", "one plan", "1 plan"), dry-stop clauses ("if no plan is dispatchable, stop", "stop with a report", "stop on an empty candidate set"), and completion-stop clauses ("stop when it has landed", "stop when landed"); a stated stop clause matching no listed family keeps its hard reading beside the marking, never silently lands report-only; the witnessed 08:05Z payload's clauses are report-only under this vocabulary and the doctrine's own hard examples stay hard.
3. The normalization marking: the issued payload keeps the operator's original ask text visible and names the composition beside it (which clauses landed report-only, which stated caps are hard), so the fired session reads the classification from the payload, never by inference; the marking travels with any copy of the payload (a `pending_rearm` park copy and any discharge re-arm inherit it, never re-classify).
4. The fence: the duty never weakens a stated hard cap (a capped run still stops at the cap per the landed doctrine, that run only), never edits the operator's original wording in place (the classification rides beside it), never touches the dispatch ladder's primitive legs, and never restates the conservation doctrine's duty text (the templates and the doctrine file stay the sources of record).

Checkboxes:

- [x] The short-ask form paragraph carries the arming-time composition duty with the mechanical vocabulary and the normalization marking: given the 08:05Z legacy-worded ask ("execute exactly one plan ... stop when it has landed. Plans only: if no plan is dispatchable, stop with a report."), expects the armed payload to carry the conservation default as the operative clauses with the original ask text visible beside the report-only classification and the dry boundary named in the run report; given an ask stating "at most 2 plans, stop after the 2nd pick", expects the payload to name both caps as hard-cap wording beside the original wording and the run to stop at the caps [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the amendment landed and restated nothing: grep the ladder for the anchor phrases (arming-time composition, hard-cap wording) and expect both present; grep the amended paragraph for the conservation duty's own text spans (the continuation duty's opening words from the templates) and expect zero matches inside the ladder [class: REPOSITORY_TEST]

### Task 2: the recipe's by-reference composition sentence

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-recurring-recipe.md`

Primary class anchors: none (prose-only amendment to skill text; no production behavior).

Line ledger: the recipe gains one reference sentence for the arming consumers that create, patch, or discharge a carrier from a schedule ask, named within the file's budget headroom (20,462 of cap 21,721 bytes at authoring time; the sentence stays compact, no growth past the cap), approved per the Operator decision file. No deletion is claimed. The recipe's own backbone scheduler prompt is not an ask payload and stays verbatim.

Span contract:

1. The reference sentence: a carrier payload assembled from a schedule ask composes per the dispatch ladder's Interactive dispatch template arming-time composition duty (the ladder's normalization duty, referenced by path, never a restatement of the vocabulary or the marking duty), and a parked payload copy's normalization marking travels with the copy (a discharge session reads the marking, never re-classifies).
2. Placement: the sentence sits beside the recipe's payload-assembly bullets (the Prompt bullet neighborhood), as its own bullet in the recipe's bullet list, so the Step 3 arming and the re-arm duties' payload copies compose by reference.

Checkboxes:

- [x] The recipe carries the one reference sentence naming the ladder's normalization duty by path, with the copy-travel clause, and restates nothing of the vocabulary: grep the recipe for the anchor phrase (normalization duty) and expect exactly one match; grep the sentence for the vocabulary's token families (at most, stop after the first, exactly one) and expect zero matches inside the recipe [class: REPOSITORY_TEST]

Decision points requiring a grill: the mechanical vocabulary's class boundary (which token families are hard versus report-only): receipt, the answered question's Option 1 text and Words used section pin both classes' examples and the after-example rewrites the witnessed payload verbatim (2026-11-29); affected section: Task 1; the composition home (ladder duty plus recipe reference, single-homed vocabulary): receipt, the origin row names both modules as the assembly convention's serving surfaces and the repo's single-homing rule prices the restatement (2026-11-29); affected section: Tasks 1 and 2; the marking's copy-travel semantics (a discharge session reads, never re-classifies): receipt, the re-arm hygiene's payload-copy pairing paragraph is the copy surface the clause rides (2026-11-29); affected section: Tasks 1 and 2
