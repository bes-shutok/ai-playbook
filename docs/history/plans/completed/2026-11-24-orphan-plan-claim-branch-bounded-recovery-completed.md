# Plan: Bounded recovery for an orphaned plan claim branch

Backlog origin: docs/history/backlog/2026-11-24-orphan-plan-claim-branch-blocks-queue-entry.md
Driving force: automation
Surface: agents/skills/maintenance/template-authoring.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-orphan-plan-claim-branch-recovery.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-orphan-plan-claim-branch-bounded-recovery-r*.md (the highest rN is authoritative, including any residual-findings list; the slug is the plan file name without its date prefix, in lowercase)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (121883971)

## Terms

- claim branch: the `plan/<slug>` branch a session creates before plan work; its existence is the claim that the item is taken (the BRANCH CLAIM paragraph of `agents/skills/maintenance/template-authoring.md`).
- orphaned claim: a foreign claim branch for an item whose four liveness checks all read empty (the arm this plan lands).
- claim record: the scratch manifest or telemetry a claiming session writes for its item; under the branch-as-claim model the branch is the claim, so the check reads the authoring telemetry directory kept for the slug.
- staleness arm: the paragraph's existing recovery rule, a foreign claim branch with no activity for 7 days, reported to the operator, never taken over.
- never-take-over fence: the paragraph's rule that a session reports a stale or unknown foreign claim and never takes it over.
- delete fence: the paragraph's rule that a session deletes only a branch it created.
- reflog creation: the branch's creation entry in `git reflog show <branch>`, the paragraph's existing staleness-age source.

## Why

A claim branch from a dead session carries zero commits, no worktree, and no record, but every availability check reads only its existence, so one bare ref froze the plan lane's only entry for about 7.5 hours on 2026-11-24 while six exec entries sat dispatchable. The branch-as-claim model removed the claim directories that carried liveness signals and never landed a replacement, so dead-session residue is distinguishable from live work only by the 7-day staleness timeout. The operator answered the routed question (docs/history/questions/2026-11-24-orphan-plan-claim-branch-recovery.md, "Clear after ~6h wait (Recommended)"): a provably empty claim recovers in hours through a bounded, evidence-gated arm instead of days.

## Gist & Examples

TLDR: the claim contract gains a bounded evidence-gated orphan arm that frees the queue entry of a provably empty claim branch in hours instead of seven days (driving force: automation).

**Before (today):** a session creates `plan/quota-pause-self-resume-arm` at 08:10 and dies before any plan work. The branch holds zero own commits, has no worktree, and no telemetry exists for the slug. The paragraph's only recovery arm is staleness: 7 days of no activity, reported to the operator, never taken over. The item's prompt entry stays unavailable for up to seven days; the plan lane dry-exits with its time budget unspent and the operator must clear the branch by hand.

**After (this plan):** the same dead branch meets the orphan arm at about 14:10 the same day: zero own commits over the default-branch range, no worktree in the worktree listing, no claim record or telemetry directory for the slug, and age since the reflog creation over about six hours. A later session records that evidence in its stand-down report and reports the branch for clearing by the operator or a fresh chat; the branch is cleared outside the claiming lineage, and the entry is available again at the next availability pass.

**Edge cases:**
- A live session that pauses bare between claim and first commit (quota wall, context stop) keeps every protection it has today. Before about six hours the arm does not fire; after it, a session that in fact still works would need to re-claim after an outside clearing, a cost the operator priced as rare in the answered question.
- A claim branch with any own commit, an existing worktree, existing telemetry for the slug, or age under the wait is not an orphan: the staleness arm and the never-take-over fence keep their exact semantics.
- A missing reflog is reported as unknown by the existing rule; the arm's age check cannot fire, so the arm does not fire.

## Outcome

A provably empty foreign claim branch is recognized as an orphaned claim after a bounded wait, recorded and reported with its evidence, and cleared by an actor outside the claiming lineage, so its blocked queue entry frees itself the same day.

- The authoring lane recovers from dead-session claim residue in hours instead of seven days; the blocked entry frees itself the same day once the outside clearing actor acts.
- Every claim that does not meet all four checks keeps today's semantics byte-unchanged: the staleness arm, the never-take-over fence, and the delete fence.
- The discovering session stays bound by the delete fence: it records and reports, it never clears or takes over the orphan itself.

Gate delta: +1 duty sentence on the claim contract (the bounded evidence-gated orphan arm: the four-check recognition, the record-and-report duty, the clearing-actor naming, the fence-reach reconciliation with the unchanged delete fence, and the discovering-session prohibition), priced by the answered operator question docs/history/questions/2026-11-24-orphan-plan-claim-branch-recovery.md, the Machinery admission protocol's explicit net-growth approval (admission fields: witness the answered question file plus the 2026-11-24 lane freeze on the origin row; catch frequency every session death between claim and first commit; false-positive cost one live bare-stalled session losing its claim after the wait; review 2027-02-21); nothing removed; the staleness arm, the never-take-over fence, and the delete fence keep their bytes.

## Assumptions

- assume the arm lands as one in-place extension of the BRANCH CLAIM paragraph without changing the file's line count or line order; basis: scripts/test_execute_plan_referral_contract.py addresses the file by fixed line indexes (splitlines()[12] and [14]), verified 2026-11-24 against the current bytes.
- assume no fixture reconciliation edit is required; basis: no fixture quotes or pins BRANCH CLAIM paragraph text (rg over scripts/test_*.py, 2026-11-24); the two fixtures reading the file pin tokens and indexes the in-place edit preserves.
- assume the discovering-session prohibition clause (never clears or takes over the branch itself) and the fence-reach reconciliation clause (the sanctioned orphan clearing rests on this arm and not on the delete fence) are part of the approved arm; basis: the origin entry's "the existing delete fence stays untouched, the clearing actors standing outside the claiming lineage by design"; the two clauses together keep the fence bytes unchanged while naming the arm as the fresh-chat clearing authority, so the report-for-clearing sentence cannot be read as self-clearing permission and the clearing cannot be read as a fence violation.
- assume the wait length is about six hours; basis: the operator's answer "Clear after ~6h wait (Recommended)" recorded verbatim in docs/history/questions/2026-11-24-orphan-plan-claim-branch-recovery.md, answered 2026-11-24.
- assume the clearing actors are the operator or a fresh chat, acting outside the claiming lineage; basis: the same answered question, option 1 as written.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the arm fires exactly when all four checks read empty; each check names its probe (commit range, worktree listing, record directory, reflog age) in the paragraph's own vocabulary.
- preservation: the paragraph's existing sentences keep their bytes, and the file's line count and the fixture-addressed line indexes are unchanged.
- maintainability: the arm reads as one continuation of the paragraph's voice, imperative and tool-agnostic, with no runtime-specific names.

**Done when:**
- `agents/skills/maintenance/template-authoring.md` carries the arm inside the BRANCH CLAIM paragraph as a single-line in-place extension, the arm's spans verbatim per Task 1.
- The two fixture suites reading the file pass: scripts/test_maintenance_d17_continuation_scenarios.py and scripts/test_execute_plan_referral_contract.py.
- The Validation Commands block exits 0.

**Ship when:**
- none; the change is repository text with no external release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-authoring.md` (Task 1)

**Tests:**
- none planned; the change is skill text verified by existing fixtures and validation greps.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** the change is skill text itself; no separate docs surface carries the claim contract.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/zcode-scheduling-primitives.md`; its BRANCH CLAIM mention is a classification cross-reference whose claim-lifecycle pointer already names the authoring payload paragraph as the home, and the arm changes no classification.
- any fixture file under `scripts/`; no fixture quotes the paragraph (see Assumptions), and the in-place edit keeps the addressed indexes stable; a fixture break is a regression to fix inside Task 1's edit, not a fixture redesign.

## Validation Commands

Authoring-time execution record (2026-11-24, against the unedited target bytes): the block passes `bash -n`; commands 1 to 5 and 3b, 7, and 8 fire RED today by design (arm-bearing spans absent; the block exits non-zero at command 1 with `orphan recognition sentence missing or duplicated`), commands 6 and 9 are green against today's bytes, both fixture suites in command 10 pass (23 passed, 40 subtests), and a GREEN simulation applying the Task 1 prescribed replacement to a temp copy satisfies every pin with its expected count, the character-order check, and the fixture line-index contract, with the file's line count unchanged. Pre-round structural check: `plan_readiness.py --pre-round` exit 0.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
F="agents/skills/maintenance/template-authoring.md"
# 1. The arm landed: the recognition sentence, exactly once.
test "$(grep -oF 'An orphaned claim is a foreign claim branch for this item' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'orphan recognition sentence missing or duplicated'; exit 1; }
# 2. The record-and-report duty with the clearing actors, exactly once.
test "$(grep -oF 'reports the branch for clearing by the operator or a fresh chat' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'clearing-actor sentence missing or duplicated'; exit 1; }
# 3. The discovering-session prohibition, exactly once.
test "$(grep -oF 'never clears or takes over the branch itself' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'discovering-session prohibition missing or duplicated'; exit 1; }
# 3b. The fence-reach reconciliation clause, exactly once.
test "$(grep -oF 'rests on this arm and not on the delete fence' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'fence-reach reconciliation clause missing or duplicated'; exit 1; }
# 4. The freeing semantics and the preservation clause, exactly once.
test "$(grep -oF 'A cleared orphan frees its entry for the next availability pass' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'freeing sentence missing or duplicated'; exit 1; }
test "$(grep -oF 'keep their semantics for every claim that does not meet all four checks' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'preservation clause missing or duplicated'; exit 1; }
# 5. The four checks are named in the arm.
grep -qF 'zero own commits over the default-branch range' "$F" || { echo 'commit-range check missing'; exit 1; }
grep -qF 'no worktree in the worktree listing' "$F" || { echo 'worktree check missing'; exit 1; }
grep -qF 'no claim record or telemetry directory for the slug' "$F" || { echo 'record check missing'; exit 1; }
grep -qF 'age since the reflog creation over about six hours' "$F" || { echo 'age check missing'; exit 1; }
# 6. The paragraph's existing neighbors survived: the staleness report sentence and the full delete fence, each exactly once.
test "$(grep -oF 'Report a stale or unknown claim to the operator and never take it over.' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'staleness report sentence lost'; exit 1; }
test "$(grep -oF 'Delete only a branch this session created, at the verified closeout-success boundary or on a stand-down this session owns; the landing run deletes its own branch after the merge.' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'delete fence lost'; exit 1; }
# 7. Replacement-span boundary: the arm's tail and the delete fence head sit as one contiguous span, exactly once.
test "$(grep -oF 'does not meet all four checks. Delete only a branch this session created' "$F" | wc -l | tr -d ' ')" -eq 1 || { echo 'arm-to-fence boundary broken'; exit 1; }
# 8. The arm sits between the staleness report sentence and the delete fence (character order in the single-line paragraph).
python3 - "$F" <<'PYEOF' || { echo 'arm placement broken'; exit 1; }
import sys
text = open(sys.argv[1], encoding="utf-8").read()
a = text.find("never take it over.")
b = text.find("An orphaned claim is a foreign claim branch")
c = text.find("Delete only a branch this session created")
assert 0 <= a < b < c, "arm placement broken: %d %d %d" % (a, b, c)
PYEOF
# 9. The fixture-addressed line contract holds: the fixed indexes still carry the gate and payload lines.
python3 - "$F" <<'PYEOF' || { echo 'fixture line-index contract broken'; exit 1; }
import sys
lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
assert lines[12].startswith("Before writing anything:"), "index 12 drifted: %r" % lines[12][:40]
assert lines[14].startswith("Schedule at"), "index 14 drifted: %r" % lines[14][:40]
PYEOF
# 10. The two fixture suites that read the file stay green (focused-never-full policy).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q || { echo 'd17 fixture red'; exit 1; }
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_execute_plan_referral_contract.py -q || { echo 'referral fixture red'; exit 1; }
```

### Task 1: Extend the BRANCH CLAIM paragraph with the bounded evidence-gated orphan arm

Context surface: the plan's Terms, this task, and the Operator decision line in the header.

Files:
- `agents/skills/maintenance/template-authoring.md`

Primary class anchors:
- `BRANCH CLAIM` in `agents/skills/maintenance/template-authoring.md`

- [x] Extend the BRANCH CLAIM paragraph in place: replace the exact span `never take it over. Delete only a branch this session created` with `never take it over. An orphaned claim is a foreign claim branch for this item when all four checks read empty: zero own commits over the default-branch range, no worktree in the worktree listing, no claim record or telemetry directory for the slug, and age since the reflog creation over about six hours. A session that finds one records that evidence (the reflog creation entry, the empty commit range, the worktree-listing absence, the record-directory absence) in its stand-down report and reports the branch for clearing by the operator or a fresh chat; the sanctioned orphan clearing rests on this arm and not on the delete fence, and the discovering session never clears or takes over the branch itself. A cleared orphan frees its entry for the next availability pass. The seven-day staleness arm and the never-take-over fence keep their semantics for every claim that does not meet all four checks. Delete only a branch this session created`, keeping every other byte of the file and its line count unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED (verified 2026-11-25: block exited rc 1 with `orphan recognition sentence missing or duplicated` against the unedited bytes) before the edit: the Validation Commands block exits non-zero at command 1 with `orphan recognition sentence missing or duplicated` against the unedited file [class: REPOSITORY_TEST]
- [x] Run → expect GREEN (verified 2026-11-25: full block rc 0, d17 12 passed + 14 subtests, referral 11 passed + 26 subtests) after the edit: the whole Validation Commands block exits 0, including the line-index contract and the two fixture suites [class: REPOSITORY_TEST]
- [x] Safety witness (verified 2026-11-25: commands 6 and 7 green within the block - staleness report sentence and delete fence each exactly once, arm-to-fence boundary contiguous): given a foreign claim branch that fails any one of the four checks (any own commit, an existing worktree, an existing telemetry directory for the slug, or age under about six hours), expects the arm to leave the claim untouched: the paragraph's staleness arm, never-take-over fence, and delete fence keep their bytes, verified by validation commands 6 and 7 [class: IMPLEMENTATION_REQUIRED]
- [x] Commit (121883971): `skills: bounded evidence-gated orphan arm for the claim contract`

## Disposition

Executed 2026-11-25 by the idle execution child offpeak-b827a2aa (sess_52619038): Task 1 landed as 121883971 on exec/orphan-plan-claim-branch-bounded-recovery-t1 and squash-landed on main; RED-first proof (rc 1, predicted message), full validation block rc 0 including both fixture suites (23 passed, 40 subtests), line count 29 unchanged, protected neighbors byte-identical (panel-verified: focused 3-lens solo-pass panel r1 ready=yes 0 findings, staging record .ai-playbook/reviews/2026-11-25-branch-review-orphan-plan-claim-branch-bounded-recovery-t1-r1.md, source digest 8d8612b055a28d31e36ef42634118224f1605e90c68fa25420b373a4f76f1984). Origin row deleted in this change per the closing rule; the answered question file (docs/history/questions/2026-11-24-orphan-plan-claim-branch-recovery.md) stays untouched.

## Disposition of question file

- Question file: docs/history/questions/2026-11-24-orphan-plan-claim-branch-recovery.md
- Resolution: operator (answered 2026-11-24); the operator's answer, verbatim: "Clear after ~6h wait (Recommended)" (option 1, the bounded evidence-gated recovery arm over the priced alternatives)
- Deciding evidence: the operator's answer was recorded by commit 5c8ff23d2 (2026-11-24 16:08, which filed the origin row, the answered question, and the bounded-recovery plan entry); the plan was archived with its origin row deleted by commit 58b65c9be (2026-11-25 18:05), which consumed both members of the question file's `for:` list without running the question-file closeout duty, so the settled file stood past its value.
- This section is a retroactive record dated 2026-11-28, appended by the operator-directed residue sweep (docs/history/backlog/2026-11-28-answered-question-residue-census-adjudication.md, group 1) that deletes the question file in the same change (the duty's created-when-absent arm).
