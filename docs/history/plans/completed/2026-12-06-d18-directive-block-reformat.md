# Plan: Reformat the D-18 directive body into a bulleted structure

Backlog origin: docs/history/backlog/2026-12-05-skill-review-d18-directive-block-reformat.md
Design input: docs/history/prompts/plan/2026-12-06-d18-directive-block-reformat.md
Driving force: reliability
Surface: docs/maintenance/operator-directives.md (the D-18 record only)
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/maintenance/operator-directives.md:192, 84b29bb66, 5894df8c1, fa4bb3ffc
Lean claim: no machinery. The edit reformats one existing record's body into a bulleted structure and adds no surface, gate, validator, or schema change; the record keeps its id, status, witness, scope, and amendment lineage, and every cross-reference and binding-by-reference path survives byte-identical.
Execution budget: 1h total, largest task 30m
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-d18-directive-block-reformat-r*.md
Executed: yes (65dd5eecf)

## Terms

- **Exit-token class**: one of the seven recorded `loop-exit:*` tokens directive D-18 binds to successor arming or exemption recording: `queue-empty`, `quota-wall`, `blocked-retry`, `operator-park`, `operator-stop`, `context-wall`, `directive-cap`.
- **Reformat**: a structure-only rendering of the `directive:` value: every clause, condition, cross-reference, and binding-by-reference path moves into the new structure with its wording unchanged except connective tissue the reformat itself needs.
- **Labeled item**: a bullet whose bold lead names the duty block it carries (for example `**Composition with per-run directives:**`), replacing in-paragraph transitions.

## Why

D-18 accreted amendments in place: issued 2026-11-10 (84b29bb66), the one-unit handoff direction added (5894df8c1), the context-wall walk added (fa4bb3ffc), the directive-cap and scheduler-darkness clauses appended in the same style, because the directives home keeps one directive paragraph per record and no reformat convention exists for long directives. The result is a single block whose seven token classes and six labeled duties require per-boundary re-derivation and carry mis-read risk (seen 24 on the surface). The record's wording is a normalized rendering, not verbatim operator words, so a structure-only reformat changes no semantics.

## Gist & Examples

TLDR: The D-18 `directive:` value becomes a bulleted structure, one exit-token class per bullet plus labeled duty items, with a clause-by-clause mapping in this plan showing the result is semantics-preserving.

**Before:** one paragraph interleaves the seven exit tokens, the composition rules, the handoff direction, the population, the liveness binding, the pin, and the scheduler-darkness conjunct.

**After:** the same paragraph value rendered as bullets: one per exit-token class (its token, arming shape, and cross-references kept), then labeled items for composition, handoff, population, liveness, pin, and scheduler darkness, then the no-machinery tail.

**Edge cases:** the `scope:`, `witness:`, `status:`, `issued:`, `expiry:`, and `superseded_by:` lines are untouched; the D-17/D-6 extension sentence moves intact; no clause is re-worded beyond connective tissue.

## Outcome

A reader resolving any exit class at a session boundary finds its token, arming shape, and cross-references in one labeled bullet instead of re-deriving them from a run-on block.

## Assumptions

- The record's wording is a normalized rendering, not verbatim operator words, so restructuring violates no verbatim-wording duty.
- The directives home's format rules govern; no home-wide convention change is made, only this record's body.
- The home's other records (D-17, D-19, D-20, D-21, and the rest) are untouched.

## Standing constraints

- Semantics-preserving: every clause in the old block appears in the new structure; the clause-by-clause mapping in Task 1 is complete and each row names the old clause's anchor phrase and the new bullet's lead.
- Every cross-reference and binding-by-reference path survives byte-identical (the paths and commit tokens inside the block).
- The record's header lines (issued, status, expiry, scope, superseded_by) and the witness line are byte-untouched.
- No new file, no split into multiple records, no quick-reference surface, no machinery.
- Payment: the reformat is byte-neutral-leaning; if the bulleted structure grows the file, the growth is bounded by the budget gate ceiling (docs/maintenance is outside the blocking caps table; the gate run stays in the validation block as posture evidence).

## Evaluation Criteria

- **Completeness**: the mapping covers every clause of the old block; a clause census (old anchor phrases found in the new structure) passes.
- **Cross-reference integrity**: every path and commit token cited inside the old block appears unchanged in the new structure.
- **Posture**: em-dash, hygiene, and budget gates pass; the record's non-directive lines are byte-identical to base.

**Done when:** the reformat landed with its mapping; the validation block passes; `git diff` names only docs/maintenance/operator-directives.md.

**Ship when:** none. Repository-internal record rendering only.

## Review Scope

**Explicit must-fix:** findings on the edited record are always in scope.

**Production code:** none changed.

**Documentation:**
- `docs/maintenance/operator-directives.md` (Task 1, D-18 record only)

**Review-only contracts and tooling:**
- `docs/history/prompts/plan/2026-12-06-d18-directive-block-reformat.md` (design input, read-only)
- The D-17, D-19, D-20, D-21 records (read-only context)

**Tests:** none added.

**Plan-related extension:** a finding is in scope when it is causally related to the reformat (a clause dropped, a cross-reference broken, a duty's meaning changed by the restructuring); weak or speculative links drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Rewording D-18's semantics, splitting the record, or moving token classes to a new file.
- Changes to any other directive record or to the directives home's conventions.

## Validation Commands

Run from the execution worktree before the first review round and at closeout.

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
for tok in 'loop-exit:queue-empty' 'loop-exit:quota-wall' 'loop-exit:blocked-retry' 'loop-exit:operator-park' 'loop-exit:operator-stop' 'loop-exit:context-wall' 'loop-exit:directive-cap'; do
  rg -q -F "$tok" "$REPO/docs/maintenance/operator-directives.md" || { echo "missing $tok" >&2; exit 1; }
done
for path in 'agents/skills/maintenance/zcode-scheduling-primitives.md' 'agents/skills/maintenance/decisions.md' 'agents/skills/maintenance/zcode-dispatch-ladder.md' 'agents/skills/maintenance/zcode.md'; do
  test -e "$REPO/$path" || { echo "cross-reference target missing: $path" >&2; exit 1; }
done
BASE="$(git merge-base main HEAD)" || exit 1
test "$(git diff "$BASE"..HEAD -- docs/maintenance/operator-directives.md | grep -cE '^[+-]- (issued|status|expiry|scope|superseded_by|witness):')" = "0" || { echo "non-directive record lines changed" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$REPO/docs/maintenance/operator-directives.md" || exit 1
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files docs/maintenance/operator-directives.md || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash "$REPO/scripts/py_guard.sh" python3 "$REPO/scripts/skill_text_budget.py" --check || exit 1
```

The preserved question-file path inside the D-18 block (the 2026-11-25 carrier-handoff ask) is a disposed target (38ae03016 disposed the live file; its content survives in the completed plan record): its byte-preservation is enforced by the mapping and clause census, never by target existence.

### Task 1: Reformat the D-18 directive body with its clause-by-clause mapping

Context surface: the plan Terms and Standing constraints; referenced, never restated.

Files:
- `docs/maintenance/operator-directives.md`

- [x] Before the first edit, record the pre-edit byte census of docs/maintenance/operator-directives.md in the run log. [class: REPOSITORY_TEST]
- [x] Reformat the D-18 `directive:` value into the bulleted structure: one bullet per exit-token class (no-exit case first: continuing in-session per D-17 or the parent's cadence records no token), then labeled items for the composition with per-run directives, the one-unit handoff direction, the recorded population, the loop-liveness binding, the loop-scoped pin, the scheduler-darkness conjunct, and the no-machinery tail. Preserve every cross-reference, binding-by-reference path, commit token, and condition byte-identical. [class: IMPLEMENTATION_REQUIRED]
- [x] Record in this plan the clause-by-clause mapping (old anchor phrase to new bullet lead) and verify it complete against the old block before commit; a clause census finding drops the commit. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation block; all gates pass. [class: REPOSITORY_TEST]
- [x] Commit: `docs: reformat D-18 directive body into bulleted exit-token structure` [class: IMPLEMENTATION_REQUIRED]

## Clause-by-clause mapping (Task 1 artifact, filled at execution)

Filled at execution from the pre-edit block; each row names the old clause's anchor phrase and the new bullet lead carrying it. The mapping is the completeness proof the Evaluation Criteria read.

- [x] Mapping rows complete; the pre-edit value was carved into 20 anchored segments that reconstruct it byte-exactly (scripted census), and every segment reappears in the new structure, so the mapping below is complete by construction. [class: IMPLEMENTATION_REQUIRED]
    - opening sentence ("the operator's 2026-11-10 direction to indefinite loop operation: the loop runs until ... records its exemption.") -> the `directive:` lead prose (the value's first line), byte-kept.
    - the D-17/D-6 extension sentence ("This record extends D-17 without superseding it ... D-6's quota clauses included.") -> the `directive:` lead prose (same line, moves intact).
    - the exit-token preamble ("Exit tokens, recorded in the turn's `decision_reason` or the closing report:") -> `**Exit tokens** (recorded in the turn's ... closing report):` labeled bullet lead; the comma form became the parenthesized medium, wording inside preserved.
    - the no-exit case ("continuing in-session per D-17 or the parent's cadence is no exit and records no token;") -> first Exit tokens sub-bullet, byte-kept.
    - queue-empty (+ dry-authoring conjunct) ("the eligible queue emptying stops the loop and records `loop-exit:queue-empty`;" + "dry authoring queue-empty requires ... no monitor-investigation repeat;") -> second Exit tokens sub-bullet, both clauses byte-kept.
    - quota-wall (+ arming shape reference, the `reset_at_epoch` + standing-arming-margin computation) ("the primary 5h quota pause records `loop-exit:quota-wall` ... Reset-anchored successor bullet);") -> third Exit tokens sub-bullet, byte-kept.
    - blocked-retry (+ chaining duty reference + disk re-derivation) ("a blocked stop records `loop-exit:blocked-retry` ... its payload re-deriving the block from disk before any dispatch;") -> fourth Exit tokens sub-bullet, byte-kept.
    - operator-park (two consecutive blocked retries; ladder-terminal park included) ("after two consecutive blocked retries over the same block ... (the automation-cap ladder-terminal park included);") -> fifth Exit tokens sub-bullet, byte-kept.
    - operator-stop (explicit stop or pause order) ("an explicit current stop or pause order still stops without arming (D-17 preserved), recording `loop-exit:operator-stop` with the stop reason.") -> sixth Exit tokens sub-bullet, byte-kept.
    - context-wall (trigger condition: a completed-pick boundary with the quota, lock, guard, and dispatchable-target legs holding; re-survey, ladder walk, Blocker recovery, operator-park exemption fall-through, user-only/guards preservation, meter-absent carve-out, ladder reference) ("A completed-pick boundary whose context meter alone blocks another pick ... the walk: agents/skills/maintenance/zcode-dispatch-ladder.md (Child dispatch ladder).") -> seventh Exit tokens sub-bullet, every internal clause and both path references byte-kept.
    - directive-cap (exemption naming the directive + unit-capped remainder) ("a directive-cap exit records `loop-exit:directive-cap` ... for the capped work's remainder.") -> eighth Exit tokens sub-bullet, byte-kept.
    - composition rules + capped-create routing ("A per-run directive (run-scoping payload or ask, a unit cap included) composes with the standing exit arms unless it orders a full stop without arming;" + "a directive forbidding arming without a full-stop order routes its capped-create quota-wall exit to the ladder-terminal `operator-park` token") -> `**Composition with per-run directives:**` labeled item; the whole reformat's only connective edit: the routing clause's terminal ";" became "." because the directive-cap clause moved to Exit tokens.
    - one-unit handoff direction (question-file reference, state records named, checkpoint ladder) ("One-unit handoff direction (docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md): ... adding no meter, state field, automation primitive, or dispatch gate.") -> `**One-unit handoff direction** (docs/history/questions/2026-11-25-carrier-handoff-and-question-guard.md):` labeled item; the question-file path byte-kept.
    - recorded population ("Recorded population: the seven token classes record loop-carrier exits; ... are recorded exemptions.") -> `**Recorded population:**` labeled item, byte-kept.
    - loop-liveness binding ("Loop-liveness binding: the closing `loop-liveness:` line names the exit token, or the standing carrier for a recorded exemption, with the armed carrier's id and fire time.") -> `**Loop-liveness binding:**` labeled item, byte-kept.
    - loop-scoped pin (+ Starvation switch reference) ("Loop-scoped pin: `loop-exit:queue-empty` requires every lane input empty through switched-lane reach per the Starvation switch ... notes the residual.") -> `**Loop-scoped pin:**` labeled item, byte-kept.
    - scheduler-darkness conjunct (parent fire liveness, missed-fire shape, blocked-retry fallback, one-cadence disposition) ("Scheduler-darkness conjunct: before `loop-exit:queue-empty` is recorded, ... keeps every existing disposition unchanged.") -> `**Scheduler-darkness conjunct:**` labeled item, byte-kept.
    - no-machinery tail ("This record adds no automation primitive, schema field, or gate; every arming shape is bound by reference only.") -> final plain bullet (the tail), byte-kept.

Census note: pre-edit file 225 lines, 44432 bytes, md5 de77d0bcdd0277731882491bad5d90a2; post-edit 44627 bytes (growth +195 bytes, bounded per the Standing constraints payment row).

Byte-pin join (lesson #473): the D-18 record is byte-pinned by scripts/test_quota_wall_doctrine.py (SANCTIONED_LANDING_SHAS); the same change-set extends that constant by one entry and the same run's archive rider corrects the entry's sha to the mainline squash commit. Exec-review records: .ai-playbook/reviews/2026-12-06-plan-review-d18-directive-block-reformat-exec-r1.md and -r2.md.

## Rejected alternatives

- Rejected: rewrite D-18's semantics during the reformat; the record is a standing direction with a witnessed 2026-11-10 stand-down, and the reformat is structure-only. Evidence: docs/history/backlog/2026-12-05-skill-review-d18-directive-block-reformat.md
- Rejected: split D-18 into several records, one per token class; that splits the amendment lineage and the D-17 extension binding. Evidence: docs/maintenance/operator-directives.md
- Rejected: move the token classes to a new quick-reference file; that builds a surface with no witnessed incident for it. Evidence: AGENTS.md (Machinery admission protocol)
- Rejected: restore the operator's verbatim original wording; no verbatim original is recorded and the current normalized bytes are operative. Evidence: docs/maintenance/operator-directives.md
