# Plan: Operator question frequency standing defaults

Backlog origin: docs/history/backlog/2026-12-04-operator-question-frequency-standing-defaults.md
Driving force: automation + efficiency
Surface: agents/skills/root-cause/SKILL.md, scripts/test_linked_sync_instruction_contract.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: the review series .ai-playbook/reviews/2026-12-04-plan-review-operator-question-frequency-standing-defaults-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes

## Terms

- Ask conditions: the A1 to A5 conditions in the `Ask conditions` section of `agents/skills/root-cause/SKILL.md` that decide when the agent asks the operator.
- Standing policy file: an answered question file kept under the answered folder; it settles a class of future decisions, and later work cites it.
- Repeat-offender surface: a surface named by three or more rows and plans in 60 days.
- Less-harmful option: the choice that adds no machinery, deletes nothing an earlier answer put in place, crosses no project boundary, and stays on the surfaces the work names.
- First ask condition: rule A1, the root-cause rule that asks when the fix must add machinery; it carries the binding clause.
- Small priced net growth: a fix that adds machinery and passes every admission test (witness, catch frequency, false-positive cost, review date).
- Operator-only classes: the decisions that keep asking: irreversible steps, outward-facing work, deletions of earlier answers, genuine uncertainties the files cannot settle.
- Budget payment: the skill-text anti-growth rule that a change growing skill text deletes equivalent bytes in the same change.
- Machinery: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence (the root-cause skill's definition).
- Pin: a test assertion that quotes operative bytes of a file and fails when the quoted span is dropped or changed.

## Why

Fifty-two of the fifty-four recorded operator answers approve the recommended direction, and every ask stalls an unattended lane. The ask conditions name no class-level standing default, so the same two settled classes re-ask on every repeat-offender fix and every small machinery plan. The operator's 2026-12-04 recorded directive delegates the less-harmful decision; this plan writes that delegation into the ask conditions.

## Gist & Examples

TLDR: two sentences in the root-cause ask conditions end the ask volume from the two settled classes, per the operator's recorded standing default (driving force: automation + efficiency).

Before: an authoring walk on a repeat-offender surface whose fix passes the lean tests writes a question file and stalls its lane. A small machinery plan whose every admission test passes also asks case by case, because no standing file settles the class.

After: the same walk proceeds with `Resolution: lean` and its landing report names the standing policy file. A small priced net-growth plan binds the standing policy file named in the first ask condition instead of writing a new question. The operator-only classes keep asking.

Edge cases: an operator override and a rejected ask keep their authority (the recorded 2026-11-24 override and the 2026-12-01 ask rejection stand as records). A genuine automation uncertainty still asks (the weekly-upstream precedent). The citation names the file at its landed path; the execution archive commit that disposes the question file retargets the citation and the pin span in that same commit (see Follow-up disposition), so the skill sentence and the pin keep a live path in every landed state; the archived plan's own frozen bytes keep the pre-move path as a historical record.

## Outcome

Unattended lanes proceed on the two settled ask classes without stalling on a question file.

- A repeat-offender surface with a passing lean fix lands without a per-case ask; the landing report names the standing policy file.
- A small priced net-growth plan binds the standing policy file named in the first ask condition instead of writing a new question.
- The operator keeps every override right and revokes the default by deleting the named file.

Follow-up disposition: this plan leaves no candidate lead behind. The Question-file closeout step of the execution archive (`agents/skills/plans/plan-lifecycle.md`) owns the `for:` prune, the disposal move to the answered folder, and the disposition record; the closeout's own text owns no citation or pin update. This plan declares one rider requirement on that same archive commit: because the disposal is deterministic here (landing deletes the backlog origin row and the archive empties the `for:` list), that commit also updates the pointer sentence's citation path in `agents/skills/root-cause/SKILL.md` and the matching pinned span in `scripts/test_linked_sync_instruction_contract.py` to the answered-folder path, so the skill sentence and the pin carry a live path in every landed state and the pins suite stays green on the default branch. The archived plan's frozen bytes (the header's `Operator decision:` line and the Task 2 literal) keep the pre-move path as a historical record, not a live citation. The rider work is causally plan-related (it retargets Task 2's citation and Task 1's pin) and is the plan's only declared follow-up.

Gate delta: two duty sentences added to the ask conditions (machinery: duty sentences), priced by the admission witness recorded in the origin row (the answered standing-policy file; expected catch: every repeat-offender lean walk and every small priced net-growth plan, frequent and load-bearing; false-positive cost: one landing proceeds without a per-case ask and its landing report names the file; sunset or review 2027-03-04) and paid by same-file tightening of equal or greater bytes in the same change; two pins added in a test file (test-only bytes); the runtime twin update rides the existing Vendored Asset Sync Rules and adds no new sync machinery; none removed: no refusal class, gate, validator, or scheduler state field is removed or added beyond the two sentences.

## Assumptions

- assume the standing policy file stands at `docs/history/questions/2026-12-04-operator-question-frequency-standing-defaults.md` with the operator's answer recorded; basis: verified on disk at authoring (commit 7a3c33f27 landed it; the answer field carries the verbatim directive).
- assume that file's `for:` list already names this plan's path; basis: verified on disk at authoring; the pre-review for:-add duty is already satisfied.
- assume the pointer sentence cites the file at its current landed path; the execution archive commit disposes the file to the answered folder and retargets the citation path and the matching pin span in that same commit (see Follow-up disposition); basis: the origin prompt binds "already landed by this entry's run"; the Question-file closeout (`agents/skills/plans/plan-lifecycle.md`) owns the prune, the move, and the record, and the citation and pin updates ride its commit as this plan's declared follow-up (r1 F1 fold).
- assume the tightening regions avoid every pinned byte span; basis: the pins suite (Task 1) pins the touched surfaces and must stay green.
- assume the runtime twin `~/.agents/skills/root-cause/SKILL.md` is byte-identical to the repo copy at base; basis: verified by diff at authoring (13654 bytes on both sides).

Decision points requiring a grill: pointer-sentence citation names the file at its current landed path and the execution archive commit retargets the citation and the pin span when it disposes the file (source-resolved receipt: origin prompt "already landed by this entry's run", disk verification, Question-file closeout ownership corrected by review r1 F1, 2026-12-04, affects Task 2 acceptance and the Assumptions citation bullet); budget payment lands as same-file tightening with net bytes at or below zero (source-resolved receipt: AGENTS.md skill-text anti-growth rules and the origin prompt "It pays by tightening the same file", 2026-12-04, affects Task 2); the repeat-offender sentence is worded in the skill's own Seen vocabulary with the origin term in apposition (source-resolved receipt: review r1 F2, zero operative matches for the bare term under `agents/`, 2026-12-04, affects Task 1 and Task 2); pins live in `scripts/test_linked_sync_instruction_contract.py`, the suite that already pins root-cause operative bytes (source-resolved receipt: repo survey of suites reading the skill file, 2026-12-04, affects Task 1).

## Standing constraints

- Skill-text anti-growth: every added operative byte in `agents/skills/root-cause/SKILL.md` is paid by equivalent deletion in the same change; the byte-budget gate (`scripts/skill_text_budget.py`) is advisory at the current size, and the payment duty is blocking for this plan.
- Vendored sync: the runtime twin update follows the Vendored Asset Sync Rules (repo `AGENTS.md`): diff before, update changed items only, never overwrite a local fork (`root-cause` carries none), verify byte equality after.
- Language: new text follows the hard rule "Clear technical English" (`docs/AGENTS.md`); no em dashes in new text.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the two sentences state exactly the delegation the recorded answer carries, and no operator-only class loses its ask.
- maintainability: the pins fail when either sentence is dropped; the citation path resolves on disk.
- byte discipline: net bytes on the skill file at or below the pre-change count; the byte-budget gate prints no breach line for the file.

**Done when:**
- The `Ask conditions` section carries the repeat-offender sentence and the standing-policy pointer sentence.
- The execution's archive commit retargets the pointer sentence's citation path and the matching pin span to the answered-folder path in the same commit that disposes the question file (the Follow-up disposition rider); the pins suite passes on the default branch after it.
- `scripts/test_linked_sync_instruction_contract.py` passes with the new pins and fails when either sentence is removed (the removal check runs during development against the working tree, never committed).
- `python3 scripts/skill_text_budget.py --check` exits 0 and prints no breach line for the file.
- The runtime twin is byte-identical to the landed repo copy.
- `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-04-operator-question-frequency-standing-defaults.md` exits 0 with `OUTCOME: pass`.

**Ship when:**
- none: every condition is repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/root-cause/SKILL.md` (Task 2, Task 3 sync source)
- `~/.agents/skills/root-cause/SKILL.md` (Task 3; outside the repo: the host runtime home, verified by byte comparison rather than by git diff)

**Tests:**
- `scripts/test_linked_sync_instruction_contract.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/cause_check.py`; reason: no code change; the ask conditions are prose, and the mechanical checks already pass.
- `docs/history/questions/2026-12-04-operator-question-frequency-standing-defaults.md`; reason: the standing policy file is already landed and answered; this plan only cites it, and the disposal plus the citation and pin retarget ride the execution archive commit (see Follow-up disposition).

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_linked_sync_instruction_contract.py -q
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base 7a3c33f27
bash scripts/scan-public-hygiene.sh
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-04-operator-question-frequency-standing-defaults.md
```

### Task 1: Pin the two ask-condition sentences

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_linked_sync_instruction_contract.py`

Primary class anchors:
- `LinkedSyncInstructionContractTest` in `scripts/test_linked_sync_instruction_contract.py`

- [x] Pin the repeat-offender sentence: given the landed skill text, the suite asserts the operative span in the `Ask conditions` section that states a surface with Seen 3 or more (a repeat-offender surface) never asks by itself and that a passing lean fix goes ahead with `Resolution: lean`; given the base bytes (before Task 2), expects the assertion to fail [class: REPOSITORY_TEST]
- [x] Pin the standing-policy pointer sentence: given the landed skill text, the suite asserts the operative span naming the standing policy file path beside rule A1 and the bind-instead-of-ask duty for small priced net growth; the pinned span includes the file path, so the archive commit's retarget (Follow-up disposition) updates the pin in the same commit; given the base bytes, expects the assertion to fail [class: REPOSITORY_TEST]
- [x] Run, expect RED on base bytes: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_linked_sync_instruction_contract.py -q`; record the failing assertions; leave the pins in the working tree uncommitted until Task 2 lands the sentences [class: REPOSITORY_TEST]

### Task 2: Add the two sentences and pay the bytes

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/root-cause/SKILL.md`
- `scripts/test_linked_sync_instruction_contract.py` (Task 1's pins land uncommitted in the working tree; this task's commit carries them)

Primary class anchors:
- `Ask conditions` section heading in `agents/skills/root-cause/SKILL.md`

- [x] Add the repeat-offender sentence to the `Ask conditions` section intro, worded in the skill's own vocabulary: a surface with Seen 3 or more (a repeat-offender surface) never asks by itself; a passing lean fix goes ahead with `Resolution: lean`; the sentence adds no new ask trigger and names no count threshold beyond the Seen definition [class: IMPLEMENTATION_REQUIRED]
- [x] Add the standing-policy pointer sentence beside rule A1: for small priced net growth (every admission test passes), the standing policy file `docs/history/questions/2026-12-04-operator-question-frequency-standing-defaults.md` settles the ask, and A1 binds it instead of asking again; the sentence keeps every operator-only class asking [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the recorded override (`docs/history/questions/answered/2026-11-24-same-slot-carrier-stacking.md`) and the rejected ask (`docs/history/questions/answered/2026-12-01-weekly-upstream-skill-check.md`), expects both behaviors intact: the override stays an operator decision record, and a genuine automation uncertainty still asks [class: IMPLEMENTATION_REQUIRED]
- [x] Pay the added bytes in the same change: tighten operative prose in the same file so net bytes are at or below the pre-change count (13654 bytes); keep every pinned span intact (the Task 1 pins plus the suite's existing assertions); the tightened prose carries the same contract claims as the bytes it removes; when a tightened span duplicates a claim an added sentence carries, fold the duplicate into the added sentence and record in the run report which overlapping spans were absorbed and which were kept (review r1 F3) [class: IMPLEMENTATION_REQUIRED]
- [x] Run, expect GREEN: the pins suite passes with the sentences landed [class: REPOSITORY_TEST]
- [x] Run the byte gate (`python3 scripts/skill_text_budget.py --check`) and the em-dash and hygiene scans from the Validation Commands; expect exit 0 on each and no breach line for the file; record the final byte count in the run report [class: REPOSITORY_TEST]
- [x] Commit (this commit carries Task 1's uncommitted pins and this task's sentences together): `root-cause: bind the standing less-harmful default in the ask conditions` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Sync the runtime twin

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `~/.agents/skills/root-cause/SKILL.md` (outside the repo: the host runtime home)

Primary class anchors:
- `Ask conditions` section heading in `~/.agents/skills/root-cause/SKILL.md`

- [x] Diff the repo skill directory against the runtime twin directory before the write; expect the only drift to be Task 2's change; expect `question-standard.md` and `LICENSE.txt` byte-identical [class: REPOSITORY_TEST]
- [x] Apply the landed `SKILL.md` bytes to the runtime twin: update the changed file only; delete nothing; root-cause carries no local fork to re-apply [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the twin is byte-identical to the landed repo copy with `cmp`, and record the verified byte count in the run report [class: REPOSITORY_TEST]
- [x] Host-impact record: the write targets the operator's runtime skill home on the host (not a sandbox); rollback is restoring the base bytes, byte-identical on both sides at base (13654 bytes); record the host context, impact, and rollback path in the run report [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Resolution: operator.
- Operator's answer (verbatim): "Analyze all answers so far for the patterns where I always agree to see how we can reduce the frequency of asking and delegate using the less harmful decision by AI first. Create backlog and investigate it".
- Disposal: the question file moved to `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` in this archive commit; its `for:` list is emptied (the named backlog row is deleted by this commit and this plan's path is archived above), per the Question-file closeout of `agents/skills/plans/plan-lifecycle.md`. The pointer sentence's citation and the matching pin in `scripts/test_linked_sync_instruction_contract.py` are retargeted to the answered-folder path in this same commit (the plan's Follow-up disposition rider).
- Deciding commit: this execution archive commit (its bytes land squashed; the landed commit SHA is recorded in the run manifest under `docs/tmp/execute-plan/operator-question-frequency-standing-defaults/`).
