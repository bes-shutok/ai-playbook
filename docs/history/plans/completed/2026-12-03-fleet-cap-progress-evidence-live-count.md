# Plan: fleet cap counts workers on fresh progress evidence

Backlog origin: docs/history/backlog/2026-12-03-fleet-cap-counts-nonprogressing-workers.md
Driving force: efficiency
Surface: agents/skills/maintenance/guards.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-fleet-cap-counts-nonprogressing-workers.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-fleet-cap-progress-evidence-live-count-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (5497d39db772fc376682a292b157abf857518f22)

## Terms

- corroborated live: the Fleet cap guard's test that counts a session into the cap slot count.
- fleet cap: the rule that at most 3 concurrent children run across mixed kinds.
- progress evidence: a boundary commit on the worker's claim branch or worktree, a session-manifest write, or a run telemetry record.
- recency window: one operational cadence period (2 hours), the loop's standard staleness unit.
- cadence period: the loop's 2 hour operational staleness unit; the recency window reuses it.
- quota wall: a primary-window provider quota pause record that names the worker's target or worktree (a `budget_pause` record or a quota-pause park record); report-only weekly secondary pause records are not quota walls.
- active quota wall: a quota wall whose record timestamp is strictly newer than the worker's newest progress evidence; the reading is newest-evidence-wins per worker.
- terminal evidence: the completion evidence that releases a count (an archived plan for an execution child, a certification pass for an authoring child, a registry record update for an audit child).
- binding: the match between a worker and its registered worktree or claim branch.
- binding-only fallback: counting a worker on binding alone when its kind emits none of the three evidence surfaces, bounded by that kind's existing lane horizons.
- boundary commit: a commit the worker itself made on its own claim branch or in its own worktree.
- telemetry record: a context checkpoint record the run writes (the maintenance blueprints' `context.jsonl`, the execute-plan `context-telemetry.log`), resolved inside the run worktree first, then the primary checkout's tmp home.

## Why

The Fleet cap's corroborated-live test, refined 2026-11-29, scopes the count to the deciding turn's own runtime and requires session and manifest binding, but its freshness inputs stay coarse: claim-worktree activity reads the 7-day stale-claim bar, so days-old activity still counts as fresh; manifest presence carries no recency bound; and a pending child entry counts to its horizon with no progress check. A worker that stopped consuming (an active quota wall) or went quiet keeps its slot, so a boundary's count includes workers the fleet is about to shed. The 2026-12-03 00:30Z boundary priced it: four workers counted, two landed inside 30 minutes, one quota-walled at 01:26Z, and the denied slot stayed held until a later carrier's read.

## Gist & Examples

TLDR: the fleet cap counts a worker only on fresh progress evidence, so quiet or quota-walled workers stop denying dispatch slots (efficiency).

Before: at the 2026-12-03 00:30Z boundary the count read 4, rule-consistent at that instant (no wall record existed and all four workers held fresh binding evidence); by 01:26Z the fleet held one active worker (two landed with terminal evidence, one quota-walled), but the count's coarse freshness inputs carry no rule that releases a walled or quiet worker before terminal evidence or a horizon expires, so each wall-adjacent boundary pays one stale slot.

After: at the first deciding boundary after 01:26Z, the walled worker's wall record (strictly newer than its newest progress evidence) releases its slot, the two landed workers release on terminal evidence, and the count reads at most 1, strictly below the cap of 3, so the denied dispatch admits one boundary earlier than the witnessed recovery.

Edge cases: the 00:30Z instant itself still reads 4 and stands down (this plan changes later boundaries; it never re-admits mid-flight); a worker whose kind emits no evidence surface keeps binding-only counting bounded by its kind's existing horizons; an unreadable or undecidable evidence read never adjudicates liveness; report-only weekly secondary pause records never release a slot; a resumed worker counts again the moment its newest progress evidence passes the wall record's timestamp; the 7-day stale-claim bar keeps its operator-report role outside this count; the cap number stays 3; own-runtime scoping, same-target holds, and audit and re-triage exclusivity stay unchanged.

## Outcome

Dispatchable work starts one boundary after the fleet stops consuming a slot.

- A worker at an active quota wall frees its cap slot at the next deciding boundary.
- A worker whose newest progress evidence is older than the recency window stops occupying a slot while its branch-claim target hold and its kind's lane horizons stay.
- A worker whose kind emits no evidence surface still counts through the binding-only fallback, bounded by its existing horizons.
- Freshly dispatched children keep counting through their pending entry during the initial recency window, so cold-start fleet visibility is unchanged.

Gate delta: none; no refusal class, hard gate, fence, protocol layer, schema field, or dispatch-pausing condition is added or removed. The Fleet cap count's inputs are refined in place: the activity test re-anchors from the 7-day stale-claim bar to the recency window, the wall release and pending-entry window are added as count-input rules, and the own-runtime scoping, armed-future-reservation, and fill-to-cap sentences are preserved. Net machinery unchanged; the lean claim holds net non-test harness lines at or below 0.

Follow-up disposition rule: none; the plan leaves no anticipated candidate leads. The retained-claim operator-report path (the 7-day stale bar) keeps its existing route and needs no follow-up.

## Assumptions

- assume the recency window equals one operational cadence period (2 hours); basis: the loop's existing staleness unit (probe freshness, the D-19 and D-20 decay floors in docs/maintenance/operator-directives.md, the rearm cadence all reuse it), so the count introduces no new constant
- assume the progress-evidence sources are exactly the three surfaces (boundary commit, session-manifest write, run telemetry record), resolved worktree-relative first, then the primary checkout's tmp home; basis: the origin entry's sources plus the failure-cap manifest resolution (agents/skills/maintenance/failure-cap.md), which already reads run manifests inside the recorded worktree
- assume the active-wall reading is newest-evidence-wins per worker, primary-window only, keyed to the worker's target or worktree; basis: review r1 finding F2 (the append-only `budget_pause` sink in agents/skills/plans/budget-gate.md and the report-only weekly secondary pauses there never clear on resume, so a raw carries-a-wall test undercounts resumed workers); receipt: maintenance-selected arm, 2026-12-03
- assume pending children[] entries count within the recency window from created_at or fire_at, then persist in the count only with fresh progress evidence, releasing always on terminal evidence; basis: review r1 finding F3 (the Parked-intent discharge bullet in agents/skills/maintenance/survey-arms.md relies on a freshly appended `(in-session)` entry being immediately visible to this count, so the entry leg needs a cold-start window, then progress gating); receipt: maintenance-selected arm, 2026-12-03
- assume the binding-only fallback scopes to own-runtime workers whose kind emits none of the three evidence surfaces (audit and re-triage children), bounded by their existing horizons; a claim branch or worktree always exposes the commit surface, so a zero-commit orphan past the recency window releases through the confirmed-inactive retained-claim test instead; basis: review r1 finding F3 (guards.md current text and the answered 2026-11-28 fleet-admission separation direction); receipt: maintenance-selected arm, 2026-12-03

Decision points requiring a grill: recency window reuse (2 hour cadence constant, no new constant; receipt 2026-12-03, maintenance-selected arm, Assumptions and Task 1); active-wall precedence newest-evidence-wins with primary-window-only qualification (receipt 2026-12-03, review r1 F2 fold, Terms and Task 1); pending-entry initial-window counting then progress-gated persistence (receipt 2026-12-03, review r1 F3 fold, Task 1); binding-only fallback scoped to evidence-silent kinds bounded by existing horizons (receipt 2026-12-03, review r1 F3 fold, Terms and Task 1).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the derived post-01:26Z re-read reads at most 1 and admits; the 00:30Z instant reads 4 and stands; a freshly walled worker releases; a resumed worker counts live again
- simplicity: no new machinery; net non-test harness lines on guards.md at or below 0; no new constant
- maintainability: the count reads only from sources that already exist (commits, manifests, telemetry records, park and pause records)
- observability: an evidence-backed capacity hold still names its unresolved evidence

**Done when:**
- guards.md defines the corroborated-live count from recency-bounded progress evidence, with the active-wall release, the pending-entry window, the binding-only fallback scope, and the confirmed-inactive release in the same paragraph
- the derived post-01:26Z re-read and the 00:30Z instant shape both walk through the edited text with the counts the witnesses name
- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` exits 0 with 0 blocking breaches
- the pinned lean-check command exits 0 with the lean claim holding
- the em-dash added-lines gate exits 0 against the run's base
- the public hygiene scan exits 0

**Ship when:**
- none

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/guards.md` (Task 1)

**Tests:**
- none; the gates in Validation Commands are the verification surface

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-execution.md`; the telemetry duty is cited read-only as an evidence source, no edit
- `agents/skills/maintenance/survey-arms.md`; the lane-hold arms and their 6-hour horizons are unchanged by this plan
- `scripts/quota_window_probe.py`; the meter is unchanged
- `agents/skills/plans/budget-gate.md`; the append-only `budget_pause` sink stays as-is, read-only as wall-record evidence

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-03-fleet-cap-progress-evidence-live-count.md
```

Pinned-command outcomes: recorded 2026-12-03 on the post-fold bytes (branch point 7931503bd): the em-dash added-lines gate exited 0; the public hygiene scan exited 0; `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` exited 0 (`OUTCOME: pass`); the pinned lean-check command exited 0 (`OUTCOME: pass`); the pre-round readiness check exited 0 (`OUTCOME: pass`). Working directory for every command above: the repository root.

Reservoir arithmetic for the Task 1 self-finance commitment: guards.md measured 25380 bytes at authoring time (`wc -c`, 2026-12-03, branch point 7931503bd); the two owning gates are `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` (blocking ceiling 29453 bytes per `scripts/skill_text_budget_caps.json`) and the pinned lean-check command (net non-test harness lines at or below 0); the Task 1 commitment binds to the lean-check lines claim, and no bespoke byte residual is pinned.

### Task 1: Refine the Fleet cap corroborated-live count

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/guards.md`

Primary class anchors:
- `Fleet cap` in `agents/skills/maintenance/guards.md` (the guard heading that owns the corroborated-live count)

- [x] The `Fleet cap` guard counts a worker into the slot count only when fresh progress evidence exists inside the recency window: given a worker whose newest boundary commit, session-manifest write, or telemetry record falls inside the window, expects it counted once, deduplicated per worker, inside the unchanged own-runtime scoping [class: IMPLEMENTATION_REQUIRED]
- [x] Given a worker whose newest progress evidence is older than the recency window, expects the worker to leave the count while its branch-claim target hold and its kind's lane horizons stand [class: IMPLEMENTATION_REQUIRED]
- [x] Given a worker carrying an active quota wall (a primary-window wall record naming its target or worktree, strictly newer than its newest progress evidence), expects the worker to read as a released slot [class: IMPLEMENTATION_REQUIRED]
- [x] Given a resumed worker whose newest progress evidence is strictly newer than a historical `budget_pause` record, expects the worker counted live again (the wall no longer active) [class: IMPLEMENTATION_REQUIRED]
- [x] Given a pending `children[]` entry younger than the recency window from created_at or fire_at, expects it counted immediately with no evidence on disk yet (cold-start visibility unchanged) [class: IMPLEMENTATION_REQUIRED]
- [x] Given a pending `children[]` entry older than the recency window with no completion evidence and no fresh progress evidence, expects it to leave the count while its lane-hold horizons stay unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Given a worker whose kind emits none of the three evidence surfaces (audit and re-triage children), expects binding-only counting bounded by that kind's existing horizons, unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Given a zero-commit orphan claim branch or worktree past the recency window with no pending entry and no live manifest, expects it to leave the count through the confirmed-inactive retained-claim test while its target hold stands [class: IMPLEMENTATION_REQUIRED]
- [x] Evidence resolution reads the worker's own run surfaces: the claim branch and worktree for commits, and the run manifest and telemetry records inside the run worktree first (the failure-cap manifest resolution), falling back to the primary checkout's tmp home; given evidence readable only inside the run worktree, expects the read to find it rather than classify it absent [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an unreadable or undecidable evidence read for a worker, expects the preserved fail-closed sentence to keep the worker unadjudicated; a missing read never releases a slot [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness (derived re-read with the witnessed numbers): given the 2026-12-03 fleet re-read after 01:26Z (two counted workers hold terminal evidence from landings inside 30 minutes; one carries a quota-wall record timestamped 01:26Z strictly newer than its newest progress evidence; the fourth holds progress evidence inside the window or none), expects the refined count to read at most 1, strictly below the cap of 3, and the denied dispatch to admit [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness (instant shape): given the 2026-12-03 00:30Z instant itself (no wall record exists; all four workers hold binding evidence inside the window), expects the count to read 4 and the stand-down to stand, so the plan claims no mid-flight re-admission [class: IMPLEMENTATION_REQUIRED]
- [x] The cap number stays 3; the own-runtime scoping sentence, the armed-future-reservation sentence, and the fill-to-cap sentence in the Fleet cap paragraph stay byte-unchanged; the G1e and G1a hold sentences outside this paragraph stay byte-unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Net non-test harness lines on guards.md at or below 0: the edit pays added lines by tightening the replaced sentences in the same change; the pinned lean-check command exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `feat: fleet cap counts workers on fresh progress evidence`

### Task 2: Gate walkthrough and witnessed-shape re-read

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- none; verification only

Primary class anchors:
- `Fleet cap` in `agents/skills/maintenance/guards.md` (the edited paragraph re-read for the walkthrough)

- [x] Run `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`; expect exit 0 with 0 blocking breaches [class: REPOSITORY_TEST]
- [x] Run `bash scripts/check-no-em-dash.sh added-lines --base main` (main is the facts base_branch); expect exit 0 [class: REPOSITORY_TEST]
- [x] Run `bash scripts/scan-public-hygiene.sh`; expect exit 0 [class: REPOSITORY_TEST]
- [x] Run the pinned lean-check command from the Validation Commands block; expect exit 0 with the lean claim holding [class: REPOSITORY_TEST]
- [x] Walk the derived post-01:26Z re-read and the 00:30Z instant shape through the edited paragraph; record both reads (count at most 1, dispatch admitted; count 4, stand-down stands) in the run manifest [class: REPOSITORY_TEST]
