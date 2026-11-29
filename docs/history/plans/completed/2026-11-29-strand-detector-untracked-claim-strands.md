# Plan: strand detector untracked claim strands (claim-level candidate net)

Backlog origin: docs/history/backlog/2026-11-29-strand-detector-misses-untracked-claim-strands.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/survey-arms.md, scripts/execute_plan_runtime.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-strand-detector-untracked-claim-strands-r*.md (the highest rN is authoritative, including any residual-findings list; `<slug>` is the plan file name without its date prefix, in lowercase).
Execution budget: 1h total, largest task 0.5h
Executed: yes (4f74035df pre-squash tip)

## Terms

- claim strand: an execution strand whose only observable presence is a live exec/* or plan/* claim branch or worktree (and its artifacts) with no nonterminal `children[]` entry covering its stem (a stem covered only by terminal-outcome entries still qualifies), because a user-directed payload wrote no entry, no park, and no successor.
- claim-level candidate: a candidate the extended detector derives from the Branch-claim consult's branch and worktree set instead of the state file's `children[]` entries.
- attribution predicate: the wall-or-pause test that admits a claim-level candidate to the stranded class; unattributed stalls stay report-only.
- wall marker: a wall or pause record carried by the strand's own artifacts or recorded state: a commit message token on the claim branch's last commit, a scheduler-state wall or pause record (the notes[] wall records or a budget_pause record) naming the strand's branch, worktree, tip, or target, a rate-limit event on a landed event surface, or a session manifest rate-limited stop line.
- probe history: the quota probe and budget-gate evidence recorded at a wall boundary (the scheduler state file's notes[] wall records, the boundary's budget_pause record where a Budget-gate-sink boundary wrote one, and the task-index ledger's terminal error rows); the witnessed stall's on-disk evidence is the ledger's terminal-failed row (the answer-skill strand, terminal 2026-11-29T02:36:15Z, 27 minutes before the named 03:03Z wall) plus the boundary-adjacent scheduler-turn notes, the budget_pause sink standing only where such a boundary actually wrote one.
- tracked strand: a strand derived from a `children[]` entry, whose pinned deadness predicate this plan leaves untouched.

## Why

Two execution strands froze at the 03:03Z wall with unlanded work and no state record, and every observer read them for seven hours as either live claims or no standing strands while quota sat fresh. The detector's candidate set enumerates only the state file's `children[]` entries of kind execute, so the most common overnight strand shape (a user-directed payload's claim with no entry) is invisible by construction. The answered operator decision approved that silent strand death gains the observer-side detector; this amendment completes the mechanism by widening the candidate net to the claim set.

## Gist & Examples

TLDR: the strand-liveness detector gains claim-level candidates admitted by a wall-or-pause attribution predicate, because an untracked claim strand that never wrote a state entry currently waits hours for a human (driving force: automation).

Before: 2026-11-29 03:03Z: two execution strands froze at the usage wall holding unlanded work in their claim worktrees with no `children[]` entry; every survey and strand read for seven hours reported either live claims (occupancy only) or no standing strands, while quota sat fresh after the reset. The wall's recorded evidence on disk: the task-index ledger's terminal-failed row for the answer-skill strand (terminal 2026-11-29T02:36:15Z) and the 08:15Z scheduler-turn note naming both strands stalled with frozen branch tips; no notes[] wall record or surviving budget_pause file exists for this incident.

After: the same claim stall is a claim-level candidate: its recorded state or probe history carries the wall (a scheduler-state record naming its target, a ledger terminal row within the recovery window, or a wall marker on its claim branch's last commit or manifest stop line), so the consult classifies it stranded through the same pinned deadness predicate's claim-side reading and dispatches the landed resume-shaped recovery; the same stall without any wall or pause attribution reports consultatively only, under the report-only fence and the 7-day stale bar.

Edge cases: a live claim with no wall or pause attribution keeps the report-only fence (never auto-resumed); a claim whose branch activity is fresher than the grace window reads live; a tracked strand's pinned deadness predicate is untouched; the dedup guard, the resume-shaped recovery, and the park-discharge guard set are reused unchanged; a probe failure reads as the consult's own blindness, never as an invented strand.

## Outcome

The strand detector sees the strand shapes that never wrote state entries, so a walled claim strand with unlanded work is dispatched for resume instead of waiting hours for a human.

- Claim-level candidates enter the detector's candidate net through the Branch-claim consult's own branch and worktree set.
- Each candidate is admitted by the wall-or-pause attribution predicate; unattributed stalls keep the report-only fence and the 7-day stale bar.
- The landed resume-shaped recovery, the consult's dedup guard, and the park-discharge guard set apply unchanged; the tracked-strand deadness predicate is untouched.

Gate delta: one candidate-set widening in the strand-liveness CLI operation plus its consult arm's matching sentence, declared machinery growth priced by the answered operator decision docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md (the operator's 2026-11-29 restatement included) and the origin row's witnessed 03:03Z stall; admission fields: expected catch frequency every walled claim strand of the untracked shape (the overnight user-directed fleet), false-positive cost one consultative report row per unattributed stall (report-only, dispatching nothing), sunset and review 2027-02-28 aligned with the conservation landing's review date; no new refusal class, hard gate, fence, protocol layer, or schema field; no removal; no dispatch-pausing condition; blocking review-layer steps: none added beyond the standard review rounds.

Follow-up disposition: none anticipated; the landing completes the approved mechanism; the origin row is the landing's pruned rider and the next normal D2 turn selects the next eligible entry.

## Assumptions

- assume the origin row's observed 03:03Z stall is accurately recorded; basis: the row's witnessed narrative and the scheduler state file's own notes for the same window.
- assume the attribution predicate's disjuncts are all existing surfaces, so the amendment adds no new state field or store; basis: the D-10 commit-marker convention on claim-branch commits, the scheduler state file's notes[] wall records and budget_pause sink, the landed `rate_limited_events` state field, the task-index ledger's terminal error rows, and the execute-plan session manifest's rate-limited stop lines are each landed machinery (the r1 H-1 fold re-anchored the disjuncts: the witnessed stall's evidence lives in the probe history and recorded state, not in commit-message wall tokens).
- assume the branch-claim take-over fence and the 7-day stale bar are untouched; basis: the entry's scope paragraph states it and the consult arm's current text already carries both.
- Shared-seam adjudication: the claimed draft plan docs/history/plans/2026-11-27-maintenance-work-conservation-indefinite-lanes.md (claim branch plan/maintenance-work-conservation-indefinite-lanes, commit fe88de070, Executed: no) scopes the author-walk overlap reading, the author unit cap, and the wall-park handover, and names no claim-level candidate net; the landed sibling plan docs/history/plans/2026-11-29-claim-held-dry-pick-window-conservation.md amended the continuation duty's dry-pick exit (a disjoint surface from this plan's consult arm and CLI operation). No Files span collision is claimed; any sibling span that lands first is re-anchored on its landed form before this plan's edit applies.

Decision points requiring a grill: attribution predicate shape: a wall-or-pause disjunction over existing artifact and recorded-state surfaces (the dispatch entry's shapes: a wall marker in the strand's last commit message or recorded state, a rate-limit event for the strand's target, a probe-history wall timestamp at the stall); receipt: the dispatch entry's prompt paragraph and origin row pin the shapes (2026-11-29, the r1 H-1 fold re-anchored the disjuncts on the entry's probe-history and recorded-state readings) and the answered operator decision owns the net growth (2026-11-28); affected section: Task 1 and Terms; candidate net source: the Branch-claim consult's branch and worktree set reused as the enumeration source; receipt: the dispatch entry's scope paragraph names it (2026-11-29); affected section: Task 1

## Standing constraints

- No em dash appears in any added line of this plan or its execution diff (scripts/check-no-em-dash.sh).
- The pinned deadness predicate for tracked strands is untouched: the amendment only widens the candidate set and adds the claim-side admission; no tracked-strand verdict shape changes.
- No new state field, store, or automation primitive: the attribution predicate reads existing surfaces only.
- The unattributed report-only fence and the 7-day stale bar are untouched: an unattributed claim stall never dispatches anything.
- The insertion into agents/skills/maintenance/survey-arms.md stays within its blocking cap headroom (69,765 of 85,706 bytes at authoring time, scripts/skill_text_budget_caps.json); no deletion debt is owed.

## Evaluation Criteria

**Quality dimensions:**
- correctness: a claim-level candidate with a wall-or-pause attribution and a standing claim classifies stranded through the claim-side reading and dispatches the landed resume-shaped recovery; the same stall without attribution reports only; tracked-strand verdicts are byte-identical to today's.
- conservation: the survey-arms.md addition stays within its blocking cap headroom; scripts/skill_text_budget.py --check exits with 0 ceiling breaches after the edit.
- compatibility: the consult stays read-only; a probe failure reads as blindness, never as an invented strand; the dedup guard and the park-discharge guard set gate every claim-level dispatch exactly as they gate tracked-strand dispatches.

**Done when:**
- The CLI operation enumerates claim-level candidates with the attribution predicate and the hermetic cases pass.
- The consult arm's text carries the widened candidate net, the report-only fence, and the citation with the sunset date.
- The pinned validation commands pass: the em-dash gate, the hygiene scan, the budget gate, the pre-round readiness check, and the strand-liveness suite including the new hermetic cases.

**Ship when:**
- None beyond the landing: the widened detector governs survey turns immediately after the landing; no deployed or cross-team condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/execute_plan_runtime.py` (Task 1)
- `agents/skills/maintenance/survey-arms.md` (Task 2)

**Tests:**
- `scripts/test_strand_liveness.py` (Task 1; the suite gains the new hermetic claim-level cases)
- `scripts/test_maintenance_d17_continuation_scenarios.py` (review-only; its placement pins on the maintenance templates are the contract this plan must not break)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it completes an amended span, fixes a regression the widened net introduced in the same file, or updates a cross-reference the amended text names. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/failure-cap.md`, and `docs/maintenance/operator-directives.md`; referenced, never edited.
- `.ai-playbook/scheduler-state.json` schema; no field changes (the attribution predicate reads existing fields).

## Validation Commands

Pinned-command outcomes recorded at authoring time (2026-11-29, worktree plan/strand-detector-untracked-claim-strands at main tip 0ef01e5ac): em-dash touched-mode pass, hygiene scan pass, budget gate pass with 0 ceiling breaches, pre-round readiness pass, strand-liveness suite pass on current bytes, both presence greps fire (the claim-level token and the unattributed reason token are each absent today, the RED-today proof for Task 1's GREEN flip).

```bash
REPO="$(git rev-parse --show-toplevel)"
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched )
( cd "$REPO" && bash scripts/scan-public-hygiene.sh )
( cd "$REPO" && python3 scripts/skill_text_budget.py --check )
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-29-strand-detector-untracked-claim-strands.md )
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_strand_liveness.py -q )
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q )
( cd "$REPO" && grep -q "claim-level" scripts/execute_plan_runtime.py || { echo "claim-level candidate enumeration absent from the CLI operation"; exit 1; } )
( cd "$REPO" && grep -q "unattributed" scripts/execute_plan_runtime.py || { echo "unattributed report-only reason token absent from the CLI operation"; exit 1; } )
```

### Task 1: claim-level candidates in the strand-liveness operation

Context surface: the plan's Terms, this task, `## Standing constraints`, and the failure-cap.md manifest convention (`agents/skills/maintenance/failure-cap.md`, read-only reference).

Files:
- `scripts/execute_plan_runtime.py`
- `scripts/test_strand_liveness.py`

Primary class anchors: none (the operation is a read-only CLI verb in an existing module; the task extends its candidate enumeration and verdict mapping).

Line ledger: the strand-liveness operation's candidate enumeration gains the claim-level class; the addition is new code within the module's existing structure (no new operation, no new state field). No deletion is claimed.

Span contract (the required behavior, in this order; the executor words the code):
1. The candidate net: besides the tracked `children[]` candidates (the tracked set: nonterminal-outcome entries whose claim stands), enumerate claim-level candidates from the Branch-claim consult's own branch and worktree set: every live `exec/*` or `plan/*` claim branch or worktree whose plan stem no tracked candidate covers (dedup by target stem; a stem covered only by terminal-outcome entries stays claim-level eligible, so a lingered completed claim is enumerated and evaluated instead of silently).
2. The attribution predicate: a claim-level candidate is admitted to the stranded class only when at least one disjunct holds: (a) the strand's own artifacts or recorded state carry a wall marker: a commit message token on the claim branch's last commit, a scheduler-state wall or pause record (the notes[] wall records or a budget_pause record) naming the strand's branch, worktree, tip, or target, or a session manifest rate-limited stop line naming the target (the manifest read resolves `execute-plan/<plan-slug>/manifest.md` by the failure-cap.md manifest convention, `agents/skills/maintenance/failure-cap.md`; referenced, never restated), (b) a rate-limit event for the strand's target exists on a landed event surface within the recovery window (the state file's `rate_limited_events` or the task-index ledger's terminal error row, the derived 24-hour window), or (c) a probe-history wall timestamp at the stall: the quota probe or budget-gate evidence recorded at the boundary falls within the stall window (the notes[] wall records, the budget_pause record, or the ledger row's terminal timestamp).
3. The claim-side deadness reading: an admitted claim-level candidate is stranded when the grace window has elapsed since the stall instant (the timestamp the admitting disjunct carries: the record's at stamp, the manifest stop line's timestamp, the event's ts, or the commit date) and the claim shows no fresh activity since that instant, the landed activity definition (a nonterminal entry stamp or a claim-branch commit strictly after the instant keeps the lineage live); the joined task-index predicate applies only where a session row exists and is never required for the claim-side class.
4. The report-only fence: an unattributed claim-level candidate reads live or unknown with the unattributed reason recorded consultatively, never stranded, and never dispatches anything; the 7-day stale bar still governs the occupancy read.
5. The dispatch: a stranded claim-level candidate dispatches the landed resume-shaped recovery (the quota-pause resume-carrier pairing) through the consult's existing dedup guard and the park-discharge guard set, unchanged; the consult's `strand-resume-recovery` token marks the recovery as today, and a claim-level strand's recognition shape keys the token beside the claim branch name and target stem (the strand's own session id is absent by construction), so a prior dispatch for the same strand still blocks the re-dispatch.
6. Blindness: a probe failure on the branch or worktree set reads as the consult's own blindness (the unevaluable count), never as an invented strand.

- [x] The candidate net includes claim-level candidates: given a live exec/* claim branch for a plan stem with no `children[]` entry, expects the operation to enumerate it as a claim-level candidate (dedup by stem against tracked candidates) [class: IMPLEMENTATION_REQUIRED]
- [x] The attribution predicate admits only wall-or-pause shapes: given a claim-level candidate whose branch commit message carries a wall marker, or whose target has a `rate_limited_events` entry, or whose manifest carries a wall or stop line, expects the candidate admitted to the stranded evaluation; given the same candidate with none of the three, expects the unattributed report-only verdict [class: IMPLEMENTATION_REQUIRED]
- [x] The claim-side stranded reading dispatches the recovery: given an admitted claim-level candidate past the grace window with no fresh activity, expects the stranded verdict carrying the resume-shaped recovery's dispatch record through the dedup and park-discharge guards (the suite asserts the verdict's dispatch fields, the consult-side dispatch itself being the survey turn's step); given fresh claim activity after the stall instant, expects live [class: IMPLEMENTATION_REQUIRED]
- [x] Tracked-strand verdicts unchanged: given the existing tracked-strand fixtures, expects every verdict identical to the pre-amendment behavior [class: REPOSITORY_TEST]
- [x] Run → expect RED: the strand-liveness suite passes on current bytes and the new hermetic cases fail (a claim strand with a wall-attributed stall and no children[] entry must dispatch the resume; the same strand without attribution must report only) [class: REPOSITORY_TEST]
- [x] Write the candidate net, the attribution predicate, and the claim-side reading per the span contract; add the two hermetic cases [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the strand-liveness suite passes including the new hermetic cases (the discriminating check: the wall-attributed case dispatches, the unattributed case reports only) and the tracked-strand fixtures are unchanged, and both greps match (the claim-level token and the unattributed reason token) [class: REPOSITORY_TEST]
- [x] Commit: `feat: enumerate claim-level strands in the strand-liveness detector` [class: IMPLEMENTATION_REQUIRED]

### Task 2: the consult arm carries the widened net

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors: none (prose-only amendment to skill text; no production behavior).

Line ledger: the Strand-liveness consult arm's candidate-enumeration sentence gains the claim-level class by reference to the operation's own span (one reference sentence, never a restatement); the unattributed report-only fence and the 7-day stale bar sentence extend the arm's existing fence text; the citation names the answered operator decision and the 2027-02-28 sunset. The addition is declared within the file's budget headroom (69,765 of 85,706 bytes at authoring time) and approved per the Operator decision file. No deletion is claimed.

Span contract (the insertion's required content, as compact arm sentences):
1. The widened net: the consult's exec-lane read covers, beside the tracked `children[]` candidates, the claim-level candidates the operation enumerates from the Branch-claim consult's branch and worktree set, each admitted by the operation's wall-or-pause attribution predicate (referenced, never restated).
2. The fence: an unattributed claim-level stall keeps the report-only fence (consultative rows only, never a dispatch) and the Branch-claim consult's 7-day stale bar.
3. The citation: the widening is the answered operator decision's approved mechanism completed (docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md), sunset and review 2027-02-28.

- [x] The arm's candidate sentence covers the claim-level class by reference: given the amended arm text, expects one reference sentence naming the operation's claim-level enumeration and attribution predicate without restating their spans [class: IMPLEMENTATION_REQUIRED]
- [x] The fence sentence names the report-only shape and the stale bar: given a claim-level stall with no attribution, expects the arm text to record the consultative-only disposition and the 7-day stale bar [class: IMPLEMENTATION_REQUIRED]
- [x] The citation carries the instrument and the sunset: given the amended arm text, expects the answered question path and the 2027-02-28 sunset named beside the widening [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the pinned validation commands pass after the amendment, including the d17 continuation scenarios suite whose line-scoped span extraction pins the amended bullet's tokens; the budget gate reports 0 ceiling breaches [class: REPOSITORY_TEST]
- [x] Commit: `docs: carry the claim-level strand net in the consult arm` [class: IMPLEMENTATION_REQUIRED]
