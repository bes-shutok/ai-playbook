# Plan: Claim stall release arm

Dispatched from prompt entry docs/history/prompts/plan/2026-12-07-claim-stall-release-arm.md.

Backlog origin: docs/history/backlog/2026-12-07-stalled-session-claims-hold-plans-no-release-arm.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/guards.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/template-execution.md, agents/skills/plans/phase-0-placement.md, agents/skills/maintenance/SKILL.md, agents/skills/execute-plan/run-setup.md, agents/skills/maintenance/scheduling.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-07-claim-stall-release-approval.md
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-claim-stall-release-arm-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 0.5h
Executed: yes (6d1e20e6d)

## Terms

- Branch claim: the claim is the branch, with its worktree; a session creates it before working a plan
- Stall: a claim whose holder shows no activity per the claim consult's own measure (the newer of its last own commit and its reflog creation) for six hours and whose bound holder evidence is positively dead
- Live holder record: any exact session-status verdict that is not terminal (live, paused, or unresolved), any unknown read, or own-commit activity inside the stall horizon; the stall classification requires every bound session id to read an exact terminal verdict
- Holder binding: a `children[]` entry in the scheduler state file whose outcome reads nonterminal (pending, progress, or in_progress) or the terminal failure-class value `failed` and whose target or recorded worktree names the claim's plan path or branch; the entry's `session_id` is the bound holder session id; an empty binding set reads unknown (no live holder record is neither proved nor inferred)
- Stall horizon: six hours of no own-commit activity
- Stall/stale precedence: a current stall classification supersedes the stale rule for admission; a stalled claim of any age is takeable, while the stale report remains the operator-visibility backstop for claims whose stall cannot be classified (unknown provider or binding evidence)
- Takeover-by-re-derivation: a fresh session claims the plan on a new takeover branch and completes only the uncovered remainder, checked from disk (lesson 250)
- Takeover branch: for execution claims the next free task ordinal (`exec/<plan-slug>-t<N+1>`, N+1 = one past the highest existing `-t<N>` for the slug); for single-name authoring or fix claims (`plan/<slug>`, `fix/<slug>`) the name gains the suffix `-takeover` (further collisions append an ordinal: `-takeover2`)
- Release: deleting the stalled claim's branch and removing its worktree in the takeover session's landing, under the release precondition and its fail-closed branch
- Release precondition: before deletion, at least one proof holds: (a) the stalled branch carries zero own commits over the default branch; (b) the stalled branch's tip tree equals an ancestor tree of the new landing (lesson 252's tree-equality proof; ancestry alone never verifies a squash landing); or (c) the takeover session's landing commit body carries the carried-work record naming the stalled branch tip and the work it inspected, re-verified, or carried
- Stale threshold: the no-activity age after which a claim reads stale; this plan changes it from 7 days to 1 day at every site that states or restates the bar (Tasks 1-4 enumerate them)

## Why

A holder that dies mid-run walls its dispatchable plan until the stale threshold passes, while the loop idles; the claim contract records existence, not holder liveness. The operator answered: detect stalled claims at the survey, let selection take the target over, release the dead claim at the takeover landing, self-heal when the old holder returns, and shorten the stale threshold to 1 day.

## Gist & Examples

TLDR: the survey flags six-hour-dead claims and selection may take their targets over, releasing the dead branch at landing, because dead holders must not wall dispatchable plans (automation + efficiency).

Before: claim `exec/dual-wait-window-authoring-interleave-t1` sat parked while its holder stayed dark; every scheduler fire through 2026-12-07 morning read 0 eligible of 2 open plans, both claim-held, and the only exit was 7 days of inactivity. After: the same survey that reads claims records a stalled classification for a six-hour-dead, holder-less claim; the next execution or authoring selection may claim that target on a fresh takeover branch, re-deriving coverage from disk and completing only the uncovered remainder; the takeover landing deletes the stalled branch and worktree in the same change once a release proof holds; if the old holder wakes and commits, the next survey's re-derivation clears the classification and full occupancy returns without any actor deleting anything.

## Outcome

Claims with dead holders stop walling their plans: the survey detects the stall, selection takes over the target, and the landing releases the dead claim.

- A claim with six hours of no own-commit activity, no live holder record over its bound sessions, and a non-empty holder binding is recorded stalled in the survey output, report-only, nothing deleted.
- Selection may claim a stalled target on a fresh takeover branch and complete only the uncovered remainder, verified from disk per lesson 250.
- The takeover landing deletes the stalled claim's branch and worktree in the same change when a release precondition proof holds, and deletes nothing when none does (fail-closed, reported to the operator).
- The old holder's next own commit clears the stall classification on the next survey re-derivation (self-heal), the stale threshold reads 1 day at every site that states or restates the bar, and the precedence rule keeps the two claim ages from contradicting each other.

Gate delta: +1 report-only survey detection arm (stall classification inside the existing Branch-claim consult), +1 conditional mutating release duty (takeover landing deletes the stalled claim), +1 takeover carve-out set across the executor claim step's four stand-down sites (naming rule, refusal disposition, coverage predicate, recovery sentence), threshold tightened 7 days to 1 day at the definition sites and every restatement (enumerated in Tasks 1-4, including amending scheduling.md's unchanged pin); net priced by the operator's answered question (admission witness: one unresolved wall witnessed, one holder self-resolution witnessed; expected catch every mid-run holder death; false-positive cost one bounded takeover re-derivation pass; sunset and review 2027-03-07).

## Assumptions

- assume stall detection is stateless per-survey re-derivation with no new scheduler state field; basis: the entry's self-heal clause (the old holder's next own commit clears the classification) and the repository's single-homing rules
- assume a live holder record reads the session-status evidence rule over session ids bound by the Holder binding definition; provider absent, refused, or ambiguous, or an empty binding set, records unknown and never flags a stall (fail-closed); basis: the entry's Terms plus the existing scripts/session_status.py provider
- assume the SOT placement correction: the entry names decisions.md for the detection arm, but the survey's claim read lives in the Branch-claim consult bullet of survey-arms.md; detection lands there, selection effects in decisions.md D1 and D2, occupancy effect in guards.md branch arms, executor-side threshold and takeover duty in template-execution.md; basis: source placement verification on the current files
- assume the four threshold-restating skill files outside the maintenance survey surface join this plan's scope as one-clause edits (Task 4), because the plan's threshold change would otherwise leave the restated bars divergent on the normal selection path; basis: the r1 contract-consumer sweep (F4) and the causal-link test

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each answered element (detection, takeover, release-at-landing, self-heal, 1-day threshold) is present and mechanically checkable in its named surface, and the stall/stale precedence is stated once with its subordinate note
- minimality: no new state field, gate script, validator, or payload kind; the arm reuses the existing claim-activity measure, the session-status provider, and the scheduler state's pending entries
- single-homing: the threshold is stated at each file's own definition site and referenced, never restated, elsewhere

**Done when:**
- the Branch-claim consult records the stall classification with its fail-closed provider rule, the holder-binding join with its empty-set unknown reading, the self-heal clearing, and the stall/stale precedence
- D1 and D2 carry the takeover leg for stalled targets (including the D2 definition literal) and the release-at-landing duty
- the guards branch arms stop occupying a stalled target for a takeover candidate and read the 1-day threshold (execution arm literal; authoring arm by reference), with the Fleet-cap 7-day-bar parenthetical updated
- template-execution.md's stale claim definition reads 1 day, the takeover branch naming rule and the three stand-down carve-outs exist, and the delete-only-own sentence carries the stalled-release carve-out
- the four threshold-restating skill files read 1 day, with scheduling.md's unchanged pin amended
- the budget gate, em-dash gate, and public hygiene scan exit 0

**Ship when:**
- not applicable; repository-internal machinery with no external release surface

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/survey-arms.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 2)
- `agents/skills/maintenance/template-execution.md` (Task 2)
- `agents/skills/maintenance/guards.md` (Task 3)
- `agents/skills/plans/phase-0-placement.md` (Task 4)
- `agents/skills/maintenance/SKILL.md` (Task 4)
- `agents/skills/execute-plan/run-setup.md` (Task 4)
- `agents/skills/maintenance/scheduling.md` (Task 4)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/` changes; the plan adds no script and no validator
- scheduler state schema fields; the plan adds none
- other skill files beyond the eight listed; the threshold sites are enumerated in Tasks 1-4

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
grep -rEn "7 days|7-day" agents/skills/maintenance/ agents/skills/plans/phase-0-placement.md agents/skills/execute-plan/run-setup.md
```

The grep command is the threshold-sweep verifier: after Tasks 1-4, every surviving `7 days` or `7-day` literal in the listed surfaces must be either a historical citation (a changelog, witness, or admission line naming the old value) or an unrelated non-claim-bar usage (for example unrelated retention or expiry wording in other files the grep crosses); the enumerated site list in Tasks 1-4 is the authoritative judgment set, and the reviewer compares survivors against it.

### Task 1: Survey stall detection, precedence, and 1-day threshold in the claim consult

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors:
- `Branch-claim consult` in `agents/skills/maintenance/survey-arms.md`

- [x] The Branch-claim consult bullet records a stalled classification, report-only: given a claim branch (exec/*, plan/*, or fix/*) whose activity per the bullet's own measure (the newer of its last own commit and its reflog creation) is older than six hours, whose Holder binding is non-empty, and whose bound holder session ids all read an exact terminal verdict under the session-status evidence rule, expects the survey output to record the claim as stalled with the activity age and the provider evidence, deleting nothing [class: IMPLEMENTATION_REQUIRED]
- [x] Holder binding and empty-set rule: given no `children[]` entry whose target or recorded worktree names the claim, expects no stall classification and an unknown-evidence note (an empty binding set is unknown, never vacuous truth) [class: IMPLEMENTATION_REQUIRED]
- [x] Fail-closed provider rule: given any session-status read that is refused, missing, or ambiguous, or any bound id reading live, paused, or unresolved, expects no stall classification and an unknown-evidence note instead (terminal-only deadness; a quota-paused holder is never stalled) [class: IMPLEMENTATION_REQUIRED]
- [x] Precedence witness: given a claim satisfying both the stalled predicate and the stale definition (activity past 1 day), expects the stall classification to win for admission (the claim stays takeable at any age) while the stale report remains recorded as the operator-visibility backstop; given unknown stall evidence on an aged claim, expects only the stale rule to apply [class: IMPLEMENTATION_REQUIRED]
- [x] Self-heal witness: given the old holder's fresh own commit or an exact live verdict on the next survey, expects the stall classification cleared and full occupancy restored, with no delete performed by the detection [class: IMPLEMENTATION_REQUIRED]
- [x] The bullet's stale-claim definition and its report duty read 1 day where they read 7 days, and the bullet's detached-draft parenthetical reporting window for exec/* and fix/* reads the same 1-day bar [class: IMPLEMENTATION_REQUIRED]
- [x] The strand-liveness consult's citation of the Branch-claim consult's stale bar reads the updated value [class: IMPLEMENTATION_REQUIRED]
- [x] Run the budget gate and em-dash gate over the touched file → expect exit 0 [class: REPOSITORY_TEST]

### Task 2: Takeover leg in selection and executor claim step

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/template-execution.md`

Primary class anchors:
- `D1 (execute)` in `agents/skills/maintenance/decisions.md`
- `D2 (author)` in `agents/skills/maintenance/decisions.md`
- `EXECUTION CLAIM` in `agents/skills/maintenance/template-execution.md`

- [x] D1 and D2 branch-claim skips gain the stalled carve-out: given a target whose only claim is a claim the survey recorded stalled, expects selection to admit the target instead of skipping it, with the takeover recorded in decision_reason; D2's inline stale-claim definition literal reads 1 day [class: IMPLEMENTATION_REQUIRED]
- [x] Takeover branch naming: given a takeover claim, expects the session to claim the Takeover branch name from Terms (next task ordinal for exec claims, `-takeover` suffix for single-name claims), never the stalled branch's exact name [class: IMPLEMENTATION_REQUIRED]
- [x] Claim-refusal carve-out: given a `git branch` refusal whose existing branch is a survey-recorded stalled claim, expects the session to route to takeover under the Takeover branch name instead of the raced-claim stand-down [class: IMPLEMENTATION_REQUIRED]
- [x] Coverage-predicate carve-out: given the pick-time coverage re-derivation (lesson 250's no-peer-claim conjunct), expects a stalled claim to read as not coverage (it is the remainder source), so the takeover session proceeds [class: IMPLEMENTATION_REQUIRED]
- [x] Recovery carve-out: given the recovery procedure's existing branch of another run is never taken over sentence, expects the stalled classification to carve out the takeover path [class: IMPLEMENTATION_REQUIRED]
- [x] Takeover duty: given a session that claimed a stalled target on a takeover branch, expects it to inspect the stalled worktree first, carry over or re-verify landed or reusable work, and complete only the uncovered remainder per the lesson 250 evidence rule [class: IMPLEMENTATION_REQUIRED]
- [x] Release witness: given the takeover session's landing, expects the stalled classification re-derived at landing time (a cleared classification keeps the branch and reports the overlap to the operator instead of deleting), and when the classification stands, the stalled branch deleted and its worktree removed in the same landing only after a Release precondition proof holds (zero own commits, tree-equality per lesson 252, or the carried-work record in the landing commit body); when no proof holds, expects nothing deleted, the branch kept, and the operator report [class: IMPLEMENTATION_REQUIRED]
- [x] Delete-fence carve-out: given the EXECUTION CLAIM paragraph's delete-only-a-branch-this-session-created sentence, expects it to gain the stalled-release carve-out (the landing run additionally deletes the verified stalled claim's branch and removes its worktree, per the release witness's preconditions) [class: IMPLEMENTATION_REQUIRED]
- [x] The EXECUTION CLAIM stale-claim definition reads 1 day where it reads 7 days [class: IMPLEMENTATION_REQUIRED]
- [x] Run the budget gate and em-dash gate over the touched files → expect exit 0 [class: REPOSITORY_TEST]

### Task 3: Guards occupancy release for stalled targets

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `agents/skills/maintenance/guards.md`

Primary class anchors:
- `G1e (execution lane)` in `agents/skills/maintenance/guards.md`
- `G1a (authoring lane)` in `agents/skills/maintenance/guards.md`

- [x] Branch-arm occupancy: given a target whose claim branch carries a fresh stalled classification, expects the branch arm to stop occupying that target for a takeover candidate while the classification stands, with a distinct unclaimed target unaffected [class: IMPLEMENTATION_REQUIRED]
- [x] Occupancy restore witness: given the old holder's fresh own commit re-derived at the next guard read, expects full occupancy restored without any actor deleting the branch [class: IMPLEMENTATION_REQUIRED]
- [x] The execution branch arm's stale-claim definition reads 1 day; the authoring branch arm's same-rules-by-reference clause follows it (no separate literal exists there) [class: IMPLEMENTATION_REQUIRED]
- [x] The Fleet-cap bullet's activity measure parenthetical reading over the 7-day bar reads the updated 1-day bar [class: IMPLEMENTATION_REQUIRED]
- [x] Run the budget gate and em-dash gate over the touched file → expect exit 0 [class: REPOSITORY_TEST]

### Task 4: Threshold restatement sweep outside the survey surface

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `agents/skills/plans/phase-0-placement.md`
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/execute-plan/run-setup.md`
- `agents/skills/maintenance/scheduling.md`

Primary class anchors:
- `stale claim` definition lines in each listed file

- [x] Each listed file's stale-claim or stale-bar restatement reads 1 day (phase-0-placement.md's plan-branch stale definition, SKILL.md's stale-or-unknown-claims line, run-setup.md's stale-claim sentence) [class: IMPLEMENTATION_REQUIRED]
- [x] scheduling.md's unchanged pin naming the stale-claim fence, the 7-day bar, and the never-take-over rule is amended to name the 1-day bar and the stalled carve-outs as the recorded exceptions, with the pin's date noted [class: IMPLEMENTATION_REQUIRED]
- [x] Run the threshold-sweep grep from Validation Commands over the listed surfaces → expect every survivor in the enumerated sites to be a historical citation or an unrelated non-claim-bar usage, judged against the Tasks 1-4 site list [class: REPOSITORY_TEST]
- [x] Run the budget gate and em-dash gate over the touched files → expect exit 0 [class: REPOSITORY_TEST]
