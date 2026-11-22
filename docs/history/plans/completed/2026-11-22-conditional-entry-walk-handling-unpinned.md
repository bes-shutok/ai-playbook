# Plan: Conditional-entry resolution pin for the rolling-log walk

Authoring claim: 2026-11-22-conditional-entry-walk-handling-unpinned.md (session sess_f31f5199-99a7-4893-8093-64c97b59e86a)

Backlog origins (scope of record):
- docs/history/backlog/2026-11-22-conditional-entry-walk-handling-unpinned.md

Driving force: automation
Plan review record: the staging series .ai-playbook/reviews/2026-11-22-plan-review-conditional-entry-walk-handling-unpinned-p055b5113-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (db4875feb3ea9f398d438c1417bfaf9eae927955)

## Terms

- Walk: the maintenance scheduler turn's rolling-log pass that reads the prompt logs top-down and dispatches, skips, or holds entries.
- Conditional entry: a prompt-log entry whose own prompt gates its action on a recorded trigger that the walk re-derives from repository state when it reaches the entry.
- Recorded trigger: the condition named in a conditional entry's prompt whose evidence the walk checks against HEAD.
- Resolved: the terminal state of a conditional entry whose recorded trigger is absent at HEAD; the entry needs no further action, never blocks selecting later entries, and never authors.
- Resolved-skip: the walk behavior for a resolved entry of proceeding past it (selecting later entries, never authoring it) instead of holding or parking it.
- Discharge: a walk's recorded resolution of a conditional entry's trigger check (for example a fresh re-confirm commit or a receipt line).
- Byte-identical re-confirm: a discharge whose evidence restates what HEAD already carries, adding no fresh evidence.
- Receipt vocabulary: the receipt line formats pinned by the prompt log's Standing rules block.
- Carrier: a scheduled maintenance session dispatched to run the walk; twin carriers are two sessions fired on the same slot.
- Zero picks: a walk ending having selected no entry.
- Sequential-trace entry: the conditional PLAN-PROMPTS.md harness entry whose no-driver arm gates authoring ahead of a consumer.
- Freeze and prune rules: the prompt log preamble's Standing rules entries governing entry freezes and removals.
- Run range: the commits between the execution run's recorded base and its tip.

## Why

The walk contract takes the first available entry but pins nothing for an entry whose own condition is already absent at HEAD, so each walk re-derives a resolution under time pressure. One night produced four resolutions of the same conditional entry, including a lost discharge redone hours later and twin carriers diverging on the same slot (one stopped at zero picks, one authored).

## Gist & Examples

TLDR: one clause in the walk's dispatch duty pins conditional-entry resolution (resolved-skip plus byte-identical discharge refusal), so every walk resolves the same entry identically, for the automation force.

Before: five night walks (2026-11-22 00:35-01:38Z) resolved the sequential-trace conditional entry four ways: one parked it recording nothing; one discharged it with a fresh no-driver re-confirm after the first discharging session died and a successor redid the lost work 3.5 hours later; two stopped with zero picks citing it; one continued past it and authored the next entry. A later walk refused a byte-identical second re-confirm because landed HEAD already carried it.

After: the dispatch duty in `agents/skills/maintenance/decisions.md` carries one conditional-entry-resolution sentence: an entry whose recorded trigger is absent at HEAD counts as resolved (never blocks selection, never authors), and a discharge is legitimate only when HEAD lacks the evidence, a byte-identical re-confirm refused, recorded under the existing receipt vocabulary. Every walk reads the same rule at the same surface.

## Outcome

Pin conditional-entry resolution in the rolling-log walk's dispatch duty so resolution no longer depends on per-walk judgment.

- A walk reaching a conditional entry whose recorded trigger is absent at HEAD counts it resolved: the entry never blocks selecting later entries and never authors, so the walk proceeds to the next entry instead of parking it or stopping at zero picks.
- A discharge lands only when it carries evidence HEAD lacks; a byte-identical re-confirm is refused and the trigger record stops burning carrier slots.
- The log preamble's freeze and prune rules are untouched; the operative change is one insertion in `agents/skills/maintenance/decisions.md`.

Gate delta: none. The clause codifies two already-witnessed walk behaviors and relaxes one unwritten blocking condition (a resolved conditional entry never blocks selection); it adds no gate, refusal class, fence, protocol layer, or schema field, and the log preamble's freeze and prune rules are byte-unchanged.

## Assumptions

- assume the clause lands inside duty (c) of the Rolling prompt log duties bullet in `agents/skills/maintenance/decisions.md`; basis: the origin row's Skill/step pointer names the Rolling prompt log duties' pick text, duty (c) is that selection text ("the top surviving unfrozen PLAN-PROMPTS.md entry is ready ... author the top entry in-session"), and repo grep finds the first-available-entry wording nowhere in skill text (its occurrences are confined to history narrative rows).
- assume one clause with no new bullet and no SKILL.md edit; basis: the origin row's Suggested correction is one clause placed beside the existing selection text; a new bullet duplicates the duty structure, and SKILL.md defers selection mechanics to decisions.md.
- assume no machinery, gate, validator, pins, or schema changes; basis: the origin row's Rejected alternatives record the entry-state-field alternative as rejected ("no schema change is needed") and the repository guidelines' Machinery admission protocol admits no new blocker without a witnessed incident; the plan adds none.
- assume the execution edits only `agents/skills/maintenance/decisions.md`, keeping `docs/history/backlog/PLAN-PROMPTS.md` byte-intact in the run range; basis: the entry prompt's constraint ("keep the log preamble's freeze and prune rules byte-intact") and the prompt log preamble's Standing rules block itself.
- assume the discharge recording leg defers to the receipt vocabulary as witnessed: the sanctioned discharge form is a landing commit plus witness row (aa8d3c463 and 748c5b8a6); basis: the origin row's Evidence section.
- assume Driving force automation fits without a non-principle justification; basis: the clause lets the nightly loop resolve conditional entries itself, uniformly, removing recurring per-walk judgment re-derivation.

Decision points requiring a grill: none remain.

## Standing constraints

- Keep `docs/history/backlog/PLAN-PROMPTS.md` byte-identical in the run range; the operative change is single-file: the clause insertion plus same-bullet restatement compressions in `agents/skills/maintenance/decisions.md` (V1 pins the changed set; V7 pins the budget gate).
- Byte posture (Pay for growth): the insertion (sentence plus seam space) is paid by the same-bullet pure-restatement compressions to byte-neutrality: the r2 fold simulation applies the full prescribed edit set and measures post-change 99856 bytes (net +1, 144 bytes of ceiling headroom; V7 re-derives the posture at execution); the file remains past its advisory ratchet cap (92132), whose gate row stays the growth-watch record; no separate growth-debt surface is added.
- Land the rule, not the story: the divergence narrative stays in the origin row; the clause cites its witness in one line.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the clause states both rules exactly as the origin row's Expected section pins them, pricing the witnessed discharge (fresh evidence) and the witnessed refusal (byte-identical) instead of banning either.
- byte-safety: the run-range changed set outside docs/history/plans/ and docs/history/backlog/ is exactly `agents/skills/maintenance/decisions.md`, single-file, with the budget gate clean over the post-change bytes (V7).

**Done when:**
- the dispatch duty of the Rolling prompt log duties bullet names the resolved-skip rule and the byte-identical discharge refusal beside the top-entry selection text.
- the em-dash added-lines gate and the public hygiene scan pass over the run's added lines.

**Ship when:**
- none; repository-internal prose change.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)

**Tests:**
- none; the change is operative prose with no executable surface, validated by the diff and sweep commands below.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/SKILL.md`; reason: the selection mechanics' canonical home is decisions.md per the origin row's pointer, and no SKILL.md text carries the selection wording.
- `docs/history/backlog/PLAN-PROMPTS.md`; reason: the prompt log preamble's freeze and prune rules stay byte-intact per the entry prompt's constraint, pinned by this plan's Standing constraints and V4.
- `scripts/` paths; reason: the origin row's Rejected alternatives reject machinery additions and the repository guidelines' Machinery admission protocol admits no new blocker without a witnessed incident; this plan adds none.

## Validation Commands

Preamble (rule 29 authoring-time record): the authoring-time mechanical subset of the commands below (the em-dash scan over the plan bytes, the hygiene scan, and the pre-round readiness gate) executed before round 1 and re-executed after every fold batch, its outcomes recorded beside each round's launch and in the round records' fold-prevalidation lines; V1 through V4 are execution-time gates over the run range and first run at Task 1's validation step. V2 and V3 count occurrences, not lines (r1 F2: the insertion surface is one physical line, so a line count cannot detect a doubled inline insertion); both greps return zero on decisions.md before Task 1 lands, the intended RED-today state, and exactly one occurrence after. V5 is scoped to added-lines mode with explicit path operands because decisions.md's committed baseline carries legacy prose in frozen spans (rule 28); V6 uses the standing hygiene-scan invocation form (rule 46); V7 pins the byte-budget gate so the ceiling posture is re-derived at execution, never asserted (r1 F1).

```bash
BASE="<base tip sha recorded at execution Phase 0, before the first task commit>"
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO" || { echo "not a repo" >&2; exit 1; }

# V1 scope containment: outside plans and backlog history, the run range changes exactly one file (working-tree form; passes pre- and post-commit)
CHANGED="$(git diff --name-only "$BASE" | grep -v '^docs/history/plans/' | grep -v '^docs/history/backlog/')"
test "$CHANGED" = "agents/skills/maintenance/decisions.md" || { echo "V1 FAIL: unexpected changed set: $CHANGED" >&2; exit 1; }

# V2 resolved-skip span present exactly once, counted by occurrence (distinctive span quoted from the Task 1 prescription)
test "$(grep -oF 'counts as resolved: it never blocks selection of later entries and never authors' agents/skills/maintenance/decisions.md | wc -l | tr -d ' ')" -eq 1 || { echo "V2 FAIL: resolved-skip span missing or duplicated" >&2; exit 1; }

# V3 discharge-refusal span present exactly once, counted by occurrence
test "$(grep -oF 'a byte-identical re-confirm is refused' agents/skills/maintenance/decisions.md | wc -l | tr -d ' ')" -eq 1 || { echo "V3 FAIL: discharge-refusal span missing or duplicated" >&2; exit 1; }

# V4 log preamble byte-intact in the run range (working-tree form; passes pre- and post-commit)
git diff --quiet "$BASE" -- docs/history/backlog/PLAN-PROMPTS.md || { echo "V4 FAIL: PLAN-PROMPTS.md moved in the run range" >&2; exit 1; }

# V5 typography over the run's added lines only
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/maintenance/decisions.md || { echo "V5 FAIL: em-dash in added lines" >&2; exit 1; }

# V6 public hygiene
bash scripts/scan-public-hygiene.sh || { echo "V6 FAIL: hygiene scan" >&2; exit 1; }

# V7 byte-budget gate: the ceiling class stays clear over the post-change bytes
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo "V7 FAIL: byte-budget gate" >&2; exit 1; }
```

### Task 1: Land the conditional-entry-resolution clause in the walk's dispatch duty

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `Rolling prompt log duties` in `agents/skills/maintenance/decisions.md`

Prescribed insertion (copy verbatim; one sentence inserted inline into the duty (c) text):

```
 Conditional-entry resolution (added 2026-11-22, the conditional-entry-walk-handling plan): a conditional entry whose recorded trigger is absent at HEAD counts as resolved: it never blocks selection of later entries and never authors; discharge of the recorded trigger check is legitimate only when HEAD's evidence does not already carry it, a byte-identical re-confirm is refused, and the discharge records under the existing receipt vocabulary;
```

Prescribed compressions (same bullet, pure-restatement deletions paying the insertion's byte growth per the Standing constraints' byte posture; verify each search span occurs exactly once before deleting, and delete or replace byte-identically):

1. Delete " (a same-turn investigate output is not a dispatch candidate until a later turn)" (pure restatement of the preceding "not appended in the same scheduler turn" clause).
2. In the quota-scarce parenthetical, replace "is never routed through the scheduled-child payload path, whose template stays unmodified and log-blind" with "is never a scheduled-child payload route" (the deleted descriptive tail has no other operative home in the repo; the removal consciously narrows to the prohibition form, which survives in the Ad-hoc backlog arm; the completed plan's citation of the sentence goes stale in the same change, the landing being its witness).
3. Delete " (the re-run's stop reason recorded there when the condition does not hold)" (cross-reference detail owned by the re-run rule's own text).
4. Delete ", so one turn never authors both a backlog item and a log entry" (pure summary of the two preceding legs).
5. Delete " (not a backlog item)" (the log preamble's byte-pinned not-a-backlog-item rule owns it).
6. Delete ", no occupancy test restated here" (pure meta-note; the G1a reference itself stays).
7. Delete " (a same-target peer holds the lane)" (restates "matches a live claim" beside it).
8. In duty (d), replace "the pre-work stand-down gates are restated as the entry is still present in the log and no plan file for its origins exists in the plans root" with "the pre-work stand-down gates apply, the body-side gate paragraph's covered/gone classification included (the in-session legs duty (g) re-checks)"; replace "under the restated gates" with "under the covered/gone classification"; replace "(no marker file; the payload-side stand-down marker is a scheduled-child surface this monitor never writes)" with "(no marker file)" (the gates' home is the body-side gate paragraph mirrored by the PRE-WORK STAND-DOWN GATES block, and the covered/gone scoping keeps the covered-stand-down token keyed to its own class, never to merge or done-lock stand-downs; the record duty and the outcome_reason token stay byte-intact; the deleted contrast half of the no-marker parenthetical has no other operative home and its removal is conscious).

Tail ledger (each entry's quoted continuation bytes must sit immediately after its compression's span, contiguous, before the edit, and survive byte-identical after): 1 ", author the top entry in-session"; 2 "); chaining leg"; 3 "; (d) machinery mapping:"; 4 "; on quota-scarce"; 5 " as the prompt source"; 6 "), the top surviving"; 7 ", the turn evaluates"; 8a "; an in-session log-entry run standing down"; 8b " records `outcome_reason: covered-stand-down`"; 8c "; on a slug collision".

- [x] Apply the Prescribed compressions byte-identically: verify each search span occurs exactly once and together with its Tail ledger entry forms one contiguous string before the edit, and the tail survives byte-identical after [class: IMPLEMENTATION_REQUIRED]
- [x] Insert the Prescribed insertion block's sentence, byte-identical with its leading space, into duty (c) of the Rolling prompt log duties bullet in `agents/skills/maintenance/decisions.md`, immediately before the " (d) machinery mapping:" continuation, so the head seam reads "landing; Conditional-entry resolution" and the tail seam reads "receipt vocabulary; (d) machinery mapping:" [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the anchor tail survives byte-identical: the bytes " (d) machinery mapping:" still follow the inserted sentence directly, chained as "receipt vocabulary; (d) machinery mapping:" [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block; expect V1 through V7 all passing [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: pin conditional-entry resolution in the walk's dispatch duty` [class: IMPLEMENTATION_REQUIRED] (receipt: db4875feb)
