# Plan: Retired Authoring Referents

Backlog origins (scope of record):
- docs/history/backlog/2026-11-30-self-heal-points-to-retired-authoring-rule.md
- docs/history/backlog/2026-11-28-rule-40-origin-item-path-dangles.md
Driving force: code-quality
Surface: agents/skills/self-heal/SKILL.md, agents/skills/plans/integration-points.md, agents/skills/plans/validation-authoring-rules.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40832c06fd68407f9a568278f064ed8f6, docs/history/plans/completed/2026-11-06-authoring-continuation-owner-attribution.md, docs/history/plans/completed/2026-11-22-simple-concurrency-model-completed.md, docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the staging series .ai-playbook/reviews/2026-11-30-plan-review-retired-authoring-referents-r*.md (the highest rN is authoritative, including any residual-findings list)
Executed: yes (restored executed state; the pre-squash tip recorded below at re-landing)

## Terms

- Authoring branch claim: the `plan/<slug>` branch that Phase 0 uses to reserve one plan author's work.
- Phase 0: the plans skill's authoring placement setup; its live rule says the branch is the claim.
- Retired continuation rule: the deleted Phase 0 section that the stale self-heal and Integration Points references still name.
- Rule 40: the replacement-span boundary guidance in `agents/skills/plans/validation-authoring-rules.md`.
- Integration Points: reciprocal provider and consumer descriptions in the self-heal and plans skills.

## Why

The two backlog origins describe the dangling-reference classes and propose narrow pointer repairs. Self-heal and both Integration Points entries still name a removed continuation rule, while Rule 40 points to a backlog row absent from the tree. This is a cause-level code-quality repair: source changes left their consumers stale, and updating the three existing passages resolves that drift without new machinery.

## Gist & Examples

TLDR: update three stale skill references and preserve their existing safeguards, because code quality requires live sources of authority.

Before (today): given a maintainer handling an authoring continuation or checking Rule 40's example, expects to find the cited procedure or witness. The continuation rule is absent from Phase 0, and the cited backlog row is absent from the tree, so those pointers end at missing records.

After (this plan): given the same reader, expects self-heal to point to the live Phase 0 branch-claim procedure while retaining its generic recovery stops, and expects Rule 40 to cite the completed plan that records its origin's closure.

Edge cases: a continuation with genuinely ambiguous ownership, missing authority, or an unsafe target remains preserved and routed through self-heal's existing response; Rule 40's replacement-span requirements and three-review-round witness remain intact; completed plans stay read-only.

## Outcome

The self-heal and plans guidance will point to live authoring authority and a durable Rule 40 closure witness.

- Self-heal's continuation path resolves to the current branch-claim contract and keeps the generic recovery protections.
- Both Integration Points entries describe the live contract and their reciprocal responsibilities.
- Rule 40 cites the completed plan that records closure of its origin item.

Gate delta: removes the stale rule-specific check; retains the existing ambiguity, missing-authority, and unsafe-target stops; adds no refusal, gate, field, fence, protocol layer, validator, marker, ledger, or duty sentence.

## Assumptions

- assume Phase 0's `plan/<slug>` branch is the current authoring claim and does not by itself prove a session's identity; basis: Phase 0 says the branch is the claim and instructs not to create another claim record.
- assume self-heal's general ambiguous-ownership, missing-authority, and unsafe-target stops remain the owner-protection path; basis: current Recovery step 5 and the preserve-and-route outcome in the 2026-11-06 completed plan.
- assume the completed 2026-09-27 plan is the correct Rule 40 witness; basis: its Task 5 and disposition record state that this origin was closed there.
- assume the selected scope has no documentation changes beyond the three named skill files; basis: the investigation prompt's scope and the documentation impact scan.
- assume Recovery step 5 keeps its existing `continuation ownership rule` phrase with a placement-only meaning; basis: the existing source-text pin and the selected three-skill-file scope.
- assume each edited skill file must stay no larger than its base-branch version; basis: the selected investigation prompt.

Decision points requiring a grill: Retarget stale pointers to the live Phase 0 branch-claim contract, keep the existing Recovery step 5 phrase only for plan placement, and retain generic safeguards; basis: current Phase 0 text, the source-text pin, selected scope, and operator direction on 2026-11-30; affects Tasks 1-2.

## Standing constraints

- Keep each edited skill file at or below its byte count on the execution branch's base before edits.
- Preserve the generic stops for ambiguous ownership, missing authority, and unsafe targets.
- Add no new authoring claim record, validator, gate, or other machinery.
- Do not edit completed plans or restore the deleted continuation rule.
- Keep the existing Recovery step 5 text pin satisfied without editing test files.

## Evaluation Criteria

**Quality dimensions:**
- correctness: all consumer and witness pointers resolve to current source text or a completed closure record, and the preserved recovery outcomes remain explicit
- maintainability: each source-of-truth relationship is described in its current owning skill without restoring a second authority
- simplicity: only the three selected skill files change, each remains within its base byte count, and no machinery is added

**Done when:**
- self-heal and both Integration Points entries no longer point to the removed Phase 0 continuation rule
- Rule 40 cites the existing completed plan that records closure of its origin
- every cited live or completed path exists, the old Rule 40 origin citation is gone, and all three changed files meet their byte caps
- plan readiness, em-dash, hygiene, reference, and whitespace checks pass

**Ship when:** the changes are merged to the repository base branch and downstream consumers receive them through their normal skill synchronization paths.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope:

**Documentation and skills:**
- `agents/skills/self-heal/SKILL.md` (Task 1)
- `agents/skills/plans/integration-points.md` (Task 2)
- `agents/skills/plans/validation-authoring-rules.md` (Task 3)

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/phase-0-placement.md`; reason: its current branch-claim contract is the cited source and is unchanged
- `docs/history/plans/completed/2026-11-06-authoring-continuation-owner-attribution.md`; reason: read-only history for the generic owner-protection behavior
- `docs/history/plans/completed/2026-11-22-simple-concurrency-model-completed.md`; reason: read-only history for the no-shared-files branch claim
- `docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md`; reason: read-only closure witness for Rule 40's origin
- `agents/skills/execute-plan/**`; reason: execution continuation uses a separate contract
- `README.md`; reason: the catalog and skill usage do not change
- `scripts/test_authoring_continuation_ownership.py`; reason: the Recovery step 5 text pin remains satisfied by retargeting its phrase, so the test file stays read-only

## Validation Commands

```bash
bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-30-retired-authoring-referents.md
bash scripts/check-no-em-dash.sh file agents/skills/self-heal/SKILL.md agents/skills/plans/integration-points.md agents/skills/plans/validation-authoring-rules.md
test -f docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md
rg -n 'Standing witness:.*docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates[.]md' agents/skills/plans/validation-authoring-rules.md
rg -n -F '2026-09-18-plans-replacement-span-boundary-must-name-its-tail.md`: CLOSED by Task 5' docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md
if rg -n -F '2026-09-18-plans-replacement-span-boundary-must-name-its-tail.md' agents/skills/plans/validation-authoring-rules.md; then exit 1; fi
if rg -ni -F 'Phase 0 authoring-run continuation ownership' agents/skills/self-heal/SKILL.md agents/skills/plans/integration-points.md; then exit 1; fi
rg -n -F 'live Phase 0 branch-claim contract is the current continuation ownership rule for plan placement' agents/skills/self-heal/SKILL.md
rg -n -F 'Phase 0 owns the live branch-claim contract' agents/skills/self-heal/SKILL.md
rg -n -F 'Phase 0 owns the live branch-claim contract' agents/skills/plans/integration-points.md
rg -n '5[.] If no safe action is possible.*authoring-run continuation.*continuation ownership rule' agents/skills/self-heal/SKILL.md
bash scripts/scan-public-hygiene.sh
git diff --check
```

### Task 1: Retarget self-heal recovery references

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/self-heal/SKILL.md`

- [x] Replace the retired Recovery step 5 reference with the live Phase 0 branch-claim contract. State that the live Phase 0 branch-claim contract is the current continuation ownership rule for plan placement, retain `authoring-run continuation` and `continuation ownership rule` only as placement terms, and clarify that the branch does not prove session identity.
- [x] Update self-heal's Integration Points entry to state that `Phase 0 owns the live branch-claim contract` and that Recovery step 5 retains the generic response to ambiguous ownership, missing authority, and unsafe targets.
- [x] Given an authoring continuation still has ambiguous ownership, missing authority, or an unsafe target, expects self-heal to preserve the work and report or ask through its existing path; no retired-rule check is required.
- [x] Verify the file is no larger than its base-branch byte count.
- [x] Commit: `docs: retarget self-heal continuation references`

### Task 2: Synchronize plans Integration Points

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/integration-points.md`

- [x] Update the plans skill's self-heal Integration Points entry to state that `Phase 0 owns the live branch-claim contract` and that self-heal Recovery step 5 owns the generic ambiguity response.
- [x] Given a reader follows either skill's Integration Points entry, expects both descriptions to agree on the current claim source and the existing self-heal stop, without citing the deleted rule.
- [x] Verify the file is no larger than its base-branch byte count.
- [x] Commit: `docs: sync plans recovery integration point`

### Task 3: Repair Rule 40's closure witness

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/validation-authoring-rules.md`
- `docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md` (read-only witness)

- [x] Replace Rule 40's missing backlog witness with `Standing witness: docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md.`; leave the rule's operative requirements and three-review-round evidence intact.
- [x] Given a reader follows Rule 40's witness, expects that exact citation in the rule and the completed plan's basename closure line for this origin to say `CLOSED by Task 5`; do not recreate the removed backlog row.
- [x] Verify the file is no larger than its base-branch byte count.
- [x] Commit: `docs: point rule 40 at its closure record`
